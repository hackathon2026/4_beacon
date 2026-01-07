"""
Optimal Settings Management for BEACON Benchmark.

This module is called from within SLURM jobs to update the settings cache.
The cache file (settings.cache) is read by pure bash scripts for job submission.

NOTE: Do NOT run this on the login node. Only run inside SLURM jobs.
"""

import fcntl
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import yaml


class OptimalSettings:
    """
    Manages optimal settings for benchmark experiments.

    Settings are looked up with cascade priority:
    1. overrides[model.dataset.task] - Manual overrides (never auto-updated)
    2. experiments[model.dataset.task] - Auto-learned from experiments
    3. models[model] - Model-level defaults
    4. defaults - Global defaults

    Usage:
        settings = OptimalSettings()
        config = settings.get("swift", "lepetitprince", "sex")
        # Returns: {'batch_size': 2, 'time_limit': '00:30:00', ...}
    """

    DEFAULT_CONFIG_PATH = "configs/optimal/settings.yaml"
    DEFAULT_SUGGESTIONS_PATH = "configs/optimal/suggestions.yaml"
    DEFAULT_CACHE_PATH = "configs/optimal/settings.cache"

    # RTX A5000 GPU memory
    GPU_MEMORY_GB = 24.0

    # Thresholds for batch size suggestions
    GPU_UTILIZATION_LOW = 0.5  # Suggest increase if < 50%
    GPU_UTILIZATION_HIGH = 0.85  # Warn if > 85%

    def __init__(
        self,
        config_path: Optional[Union[str, Path]] = None,
        suggestions_path: Optional[Union[str, Path]] = None,
        cache_path: Optional[Union[str, Path]] = None,
        project_root: Optional[Union[str, Path]] = None,
    ):
        """
        Initialize OptimalSettings.

        Args:
            config_path: Path to settings.yaml (relative or absolute)
            suggestions_path: Path to suggestions.yaml (relative or absolute)
            cache_path: Path to settings.cache (shell-readable format)
            project_root: Project root directory for relative paths
        """
        if project_root is None:
            # Try to find project root
            project_root = self._find_project_root()

        self.project_root = Path(project_root)

        if config_path is None:
            config_path = self.project_root / self.DEFAULT_CONFIG_PATH
        self.config_path = Path(config_path)

        if suggestions_path is None:
            suggestions_path = self.project_root / self.DEFAULT_SUGGESTIONS_PATH
        self.suggestions_path = Path(suggestions_path)

        if cache_path is None:
            cache_path = self.project_root / self.DEFAULT_CACHE_PATH
        self.cache_path = Path(cache_path)

        self.config = self._load_config(self.config_path)
        self.suggestions = self._load_config(self.suggestions_path)

    def _find_project_root(self) -> Path:
        """Find project root by looking for beacon/ directory."""
        current = Path(__file__).resolve()
        for parent in current.parents:
            if (parent / "beacon").is_dir() and (parent / "scripts").is_dir():
                return parent
        # Fallback
        return Path("/scratch/connectome/kimbo/beacon-benchmark")

    def _load_config(self, path: Path) -> Dict[str, Any]:
        """Load YAML config file."""
        if not path.exists():
            return {}
        with open(path, "r") as f:
            return yaml.safe_load(f) or {}

    def _save_config(self, config: Dict[str, Any], path: Path) -> None:
        """Save config with file locking for concurrent access safety."""
        # Ensure directory exists
        path.parent.mkdir(parents=True, exist_ok=True)

        # Write to temp file first, then atomic rename
        temp_path = path.with_suffix(".yaml.tmp")

        with open(temp_path, "w") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                yaml.dump(config, f, default_flow_style=False, sort_keys=False)
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)

        # Atomic rename
        os.rename(temp_path, path)

    def get(
        self,
        model: str,
        dataset: str,
        task: str,
        include_observed: bool = False,
    ) -> Dict[str, Any]:
        """
        Get optimal settings for a (model, dataset, task) combination.

        Cascade lookup:
        1. overrides[key] - Manual overrides
        2. experiments[key] - Auto-learned settings
        3. models[model] - Model defaults
        4. defaults - Global defaults

        Args:
            model: Model name (e.g., "swift", "neuromamba")
            dataset: Dataset name (e.g., "lepetitprince", "song")
            task: Task name (e.g., "sex", "age", "f0")
            include_observed: Include observed metrics in output

        Returns:
            Dict with batch_size, time_limit, epochs, etc.
        """
        key = f"{model}.{dataset}.{task}"

        # Start with global defaults
        result = dict(self.config.get("defaults", {}))
        result["source"] = "defaults"

        # Layer model defaults
        model_config = self.config.get("models", {}).get(model, {})
        if model_config:
            result.update({k: v for k, v in model_config.items() if k != "observed"})
            result["source"] = "model"

        # Layer experiment-specific settings
        exp_config = self.config.get("experiments", {}).get(key, {})
        if exp_config:
            for k, v in exp_config.items():
                if k != "observed" or include_observed:
                    result[k] = v
            result["source"] = "experiment"

        # Layer manual overrides (highest priority)
        override_config = self.config.get("overrides", {}).get(key, {})
        if override_config:
            for k, v in override_config.items():
                if k != "reason":  # Keep reason separate
                    result[k] = v
            result["source"] = "override"
            result["override_reason"] = override_config.get("reason", "")

        return result

    def get_shell_vars(self, model: str, dataset: str, task: str) -> str:
        """
        Get settings as shell variable assignments.

        Usage in bash:
            eval $(python -c "from beacon.core.optimal_settings import OptimalSettings; \\
                   print(OptimalSettings().get_shell_vars('swift', 'lepetitprince', 'sex'))")

        Returns:
            String like "BATCH_SIZE=2\nTIME_LIMIT=00:30:00\n..."
        """
        config = self.get(model, dataset, task)

        lines = []

        # Map config keys to shell variable names
        mapping = {
            "batch_size": "BATCH_SIZE",
            "time_limit": "TIME_LIMIT",
            "mem_limit": "MEM_LIMIT",
            "epochs": "EPOCHS",
            "gpu": "GPU",
            "node_preference": "NODE",
            "python_env": "PYTHON",
        }

        for config_key, shell_var in mapping.items():
            if config_key in config:
                value = config[config_key]
                if config_key == "node_preference":
                    # Take first preferred node
                    value = value[0] if isinstance(value, list) else value
                elif config_key == "gpu":
                    value = "true" if value else "false"
                lines.append(f'{shell_var}="{value}"')

        # Add source for debugging
        lines.append(f'SETTINGS_SOURCE="{config.get("source", "unknown")}"')

        return "\n".join(lines)

    def update_from_result(
        self,
        model: str,
        dataset: str,
        task: str,
        gpu_memory_peak_gb: Optional[float] = None,
        one_epoch_time_seconds: Optional[float] = None,
        train_time_seconds: Optional[float] = None,
        batch_size: Optional[int] = None,
        experiment_id: Optional[str] = None,
    ) -> None:
        """
        Update optimal settings from experiment results.

        Does NOT update if there's a manual override for this combination.

        Args:
            model: Model name
            dataset: Dataset name
            task: Task name
            gpu_memory_peak_gb: Peak GPU memory usage
            one_epoch_time_seconds: Time for one epoch
            train_time_seconds: Total training time
            batch_size: Batch size used
            experiment_id: Experiment identifier
        """
        key = f"{model}.{dataset}.{task}"

        # Check for manual override - never update those
        if key in self.config.get("overrides", {}):
            print(f"[OptimalSettings] Skipping update for {key} - has manual override")
            return

        # Initialize experiments dict if needed
        if "experiments" not in self.config:
            self.config["experiments"] = {}

        # Get existing or create new entry
        if key not in self.config["experiments"]:
            self.config["experiments"][key] = {}

        exp = self.config["experiments"][key]

        # Update batch_size only if bigger (bigger = better GPU utilization)
        if batch_size is not None:
            current_batch = exp.get("batch_size", 0)
            if batch_size > current_batch:
                exp["batch_size"] = batch_size
                print(f"[OptimalSettings] Updated batch_size: {current_batch} -> {batch_size}")
                # Remove any pending suggestion for this combination (user applied it)
                self._remove_suggestion(model, dataset, task)
            elif batch_size < current_batch:
                print(f"[OptimalSettings] Keeping larger batch_size: {current_batch} (new: {batch_size})")

        # Calculate recommended time_limit based on train_time
        if train_time_seconds is not None:
            # Add 50% buffer and round up to nearest 15 min
            buffered_seconds = train_time_seconds * 1.5
            minutes = int(buffered_seconds / 60) + 1
            rounded_minutes = ((minutes // 15) + 1) * 15
            hours = rounded_minutes // 60
            mins = rounded_minutes % 60
            exp["time_limit"] = f"{hours:02d}:{mins:02d}:00"

        # Update observed metrics
        if "observed" not in exp:
            exp["observed"] = {}

        if gpu_memory_peak_gb is not None:
            exp["observed"]["gpu_memory_peak_gb"] = round(gpu_memory_peak_gb, 2)
        if one_epoch_time_seconds is not None:
            exp["observed"]["one_epoch_time_seconds"] = round(one_epoch_time_seconds, 2)
        if train_time_seconds is not None:
            exp["observed"]["train_time_seconds"] = round(train_time_seconds, 2)
        if experiment_id is not None:
            exp["observed"]["last_experiment_id"] = experiment_id

        exp["observed"]["last_run_date"] = datetime.now().strftime("%Y-%m-%d")

        # Update last_updated timestamp
        self.config["last_updated"] = datetime.now().isoformat()

        # Save config
        self._save_config(self.config, self.config_path)

        print(f"[OptimalSettings] Updated settings for {key}")

        # Update shell-readable cache file
        self._update_cache_entry(
            model, dataset, task,
            batch_size=batch_size,
            time_limit=exp.get("time_limit"),
            gpu_memory_peak_gb=gpu_memory_peak_gb,
        )

        # Check for batch size optimization opportunity
        if gpu_memory_peak_gb is not None:
            self._check_batch_suggestion(
                model, dataset, task,
                gpu_memory_peak_gb,
                batch_size or exp.get("batch_size", 2),
                experiment_id
            )

    def _update_cache_entry(
        self,
        model: str,
        dataset: str,
        task: str,
        batch_size: Optional[int] = None,
        time_limit: Optional[str] = None,
        gpu_memory_peak_gb: Optional[float] = None,
    ) -> None:
        """
        Update a single entry in the shell-readable cache file.

        The cache file is a shell-sourceable format that bash can read directly.
        """
        if not self.cache_path.exists():
            print(f"[OptimalSettings] Warning: Cache file not found: {self.cache_path}")
            return

        # Read current cache
        with open(self.cache_path, "r") as f:
            lines = f.readlines()

        # Prepare new entries
        new_entries = {}
        if batch_size is not None:
            new_entries[f"BATCH_SIZE__{model}__{dataset}__{task}"] = str(batch_size)
        if time_limit is not None:
            new_entries[f"TIME_LIMIT__{model}__{dataset}__{task}"] = time_limit
        if gpu_memory_peak_gb is not None:
            new_entries[f"GPU_MEMORY__{model}__{dataset}__{task}"] = str(round(gpu_memory_peak_gb, 2))

        # Update or append entries
        updated_keys = set()
        new_lines = []
        for line in lines:
            line_stripped = line.strip()
            if "=" in line_stripped and not line_stripped.startswith("#"):
                key = line_stripped.split("=")[0]
                if key in new_entries:
                    new_lines.append(f"{key}={new_entries[key]}\n")
                    updated_keys.add(key)
                else:
                    new_lines.append(line)
            else:
                new_lines.append(line)

        # Append new entries that weren't updated
        for key, value in new_entries.items():
            if key not in updated_keys:
                new_lines.append(f"{key}={value}\n")

        # Update timestamp comment
        timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        for i, line in enumerate(new_lines):
            if line.startswith("# Last updated:"):
                new_lines[i] = f"# Last updated: {timestamp}\n"
                break

        # Write back with locking
        with open(self.cache_path, "w") as f:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
            try:
                f.writelines(new_lines)
            finally:
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)

        print(f"[OptimalSettings] Updated cache: {model}.{dataset}.{task}")

    def _check_batch_suggestion(
        self,
        model: str,
        dataset: str,
        task: str,
        gpu_memory_gb: float,
        current_batch_size: int,
        experiment_id: Optional[str] = None,
    ) -> None:
        """Check if batch size can be increased and add suggestion."""
        utilization = gpu_memory_gb / self.GPU_MEMORY_GB

        if utilization < self.GPU_UTILIZATION_LOW:
            # GPU underutilized - suggest increase
            suggested_batch = current_batch_size * 2

            suggestion = {
                "model": model,
                "dataset": dataset,
                "task": task,
                "current_batch_size": current_batch_size,
                "suggested_batch_size": suggested_batch,
                "gpu_memory_used_gb": round(gpu_memory_gb, 2),
                "gpu_memory_total_gb": self.GPU_MEMORY_GB,
                "gpu_utilization_pct": round(utilization * 100, 1),
                "reason": f"GPU utilization {utilization*100:.1f}% - can safely double batch_size",
                "created_date": datetime.now().strftime("%Y-%m-%d"),
                "experiment_id": experiment_id or "unknown",
            }

            self._add_suggestion(suggestion)

            # Log to stdout
            print(f"\n[SUGGESTION] {model}.{dataset}.{task}: GPU {utilization*100:.1f}% 사용 중")
            print(f"  현재 batch_size={current_batch_size} → 권장 batch_size={suggested_batch}")
            print(f"  적용하려면: 다음 Claude 세션에서 확인하거나")
            print(f"  수동: vi configs/optimal/settings.yaml\n")

    def _add_suggestion(self, suggestion: Dict[str, Any]) -> None:
        """Add a suggestion to suggestions.yaml."""
        if "pending_suggestions" not in self.suggestions:
            self.suggestions["pending_suggestions"] = []

        # Check if suggestion already exists
        key = f"{suggestion['model']}.{suggestion['dataset']}.{suggestion['task']}"
        for existing in self.suggestions["pending_suggestions"]:
            existing_key = f"{existing['model']}.{existing['dataset']}.{existing['task']}"
            if existing_key == key:
                # Update existing suggestion
                existing.update(suggestion)
                break
        else:
            # Add new suggestion
            self.suggestions["pending_suggestions"].append(suggestion)

        self.suggestions["last_updated"] = datetime.now().isoformat()
        self._save_config(self.suggestions, self.suggestions_path)

    def get_pending_suggestions(self) -> List[Dict[str, Any]]:
        """Get all pending batch size suggestions."""
        return self.suggestions.get("pending_suggestions", [])

    def apply_suggestion(self, model: str, dataset: str, task: str) -> bool:
        """
        Apply a pending suggestion to settings.yaml.

        Returns:
            True if suggestion was found and applied, False otherwise
        """
        key = f"{model}.{dataset}.{task}"
        pending = self.suggestions.get("pending_suggestions", [])

        for i, suggestion in enumerate(pending):
            suggestion_key = f"{suggestion['model']}.{suggestion['dataset']}.{suggestion['task']}"
            if suggestion_key == key:
                # Apply to settings
                new_batch_size = suggestion["suggested_batch_size"]

                if "experiments" not in self.config:
                    self.config["experiments"] = {}
                if key not in self.config["experiments"]:
                    self.config["experiments"][key] = {}

                self.config["experiments"][key]["batch_size"] = new_batch_size
                self.config["last_updated"] = datetime.now().isoformat()
                self._save_config(self.config, self.config_path)

                # Move to applied
                if "applied_suggestions" not in self.suggestions:
                    self.suggestions["applied_suggestions"] = []
                suggestion["applied_date"] = datetime.now().strftime("%Y-%m-%d")
                self.suggestions["applied_suggestions"].append(suggestion)

                # Remove from pending
                pending.pop(i)
                self.suggestions["last_updated"] = datetime.now().isoformat()
                self._save_config(self.suggestions, self.suggestions_path)

                print(f"[OptimalSettings] Applied suggestion: {key} batch_size={new_batch_size}")
                return True

        return False

    def print_suggestions_reminder(self) -> None:
        """Print reminder about pending suggestions (for Claude)."""
        pending = self.get_pending_suggestions()
        if not pending:
            return

        print("\n" + "=" * 60)
        print("[Batch Size 제안] 다음 설정 변경을 고려해보세요:")
        print("=" * 60)

        for s in pending:
            key = f"{s['model']}.{s['dataset']}.{s['task']}"
            current = s['current_batch_size']
            suggested = s['suggested_batch_size']
            util = s['gpu_utilization_pct']
            print(f"  - {key}: batch_size {current}→{suggested} (GPU 사용률 {util}%)")

        print("\n적용하려면: settings.apply_suggestion('model', 'dataset', 'task')")
        print("또는 'batch 제안 적용'이라고 말해주세요.")
        print("=" * 60 + "\n")

    def _remove_suggestion(self, model: str, dataset: str, task: str) -> bool:
        """
        Remove a suggestion from pending (user applied bigger batch).

        Returns:
            True if suggestion was found and removed, False otherwise
        """
        key = f"{model}.{dataset}.{task}"
        pending = self.suggestions.get("pending_suggestions", [])

        for i, suggestion in enumerate(pending):
            suggestion_key = f"{suggestion['model']}.{suggestion['dataset']}.{suggestion['task']}"
            if suggestion_key == key:
                # Move to applied
                if "applied_suggestions" not in self.suggestions:
                    self.suggestions["applied_suggestions"] = []
                suggestion["applied_date"] = datetime.now().strftime("%Y-%m-%d")
                suggestion["applied_reason"] = "auto - bigger batch used"
                self.suggestions["applied_suggestions"].append(suggestion)

                # Remove from pending
                pending.pop(i)
                self.suggestions["last_updated"] = datetime.now().isoformat()
                self._save_config(self.suggestions, self.suggestions_path)

                print(f"[OptimalSettings] Removed suggestion (applied): {key}")
                return True

        return False


# Convenience function for shell script integration
def get_optimal_settings_cli():
    """CLI entry point for get_optimal_settings.sh."""
    import argparse

    parser = argparse.ArgumentParser(description="Get optimal settings for benchmark")
    parser.add_argument("--model", required=True, help="Model name")
    parser.add_argument("--dataset", required=True, help="Dataset name")
    parser.add_argument("--task", required=True, help="Task name")
    parser.add_argument("--field", help="Get specific field only")
    parser.add_argument("--shell", action="store_true", help="Output as shell variables")

    args = parser.parse_args()

    settings = OptimalSettings()

    if args.shell:
        print(settings.get_shell_vars(args.model, args.dataset, args.task))
    elif args.field:
        config = settings.get(args.model, args.dataset, args.task)
        value = config.get(args.field, "")
        print(value)
    else:
        config = settings.get(args.model, args.dataset, args.task)
        print(yaml.dump(config, default_flow_style=False))


if __name__ == "__main__":
    get_optimal_settings_cli()
