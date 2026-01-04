"""Result loading and caching for BEACON web platform."""

import time
from datetime import datetime
from pathlib import Path
from threading import Lock
from typing import Dict, List, Optional, Any

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False

import yaml

from beacon.web.data.schemas import (
    BenchmarkResult,
    LeaderboardEntry,
    get_model_type,
    get_primary_metric,
)


class ResultCache:
    """In-memory cache for YAML results with auto-refresh."""

    def __init__(
        self,
        results_dir: str = "results",
        refresh_interval: int = 300,  # 5 minutes
    ):
        self.results_dir = Path(results_dir)
        self.refresh_interval = refresh_interval
        self._cache: Dict[str, BenchmarkResult] = {}
        self._last_refresh: float = 0
        self._lock = Lock()

    def _should_refresh(self) -> bool:
        """Check if cache should be refreshed."""
        return time.time() - self._last_refresh > self.refresh_interval

    def _clean_value(self, value: Any) -> Any:
        """Clean numpy and other special values."""
        if value is None:
            return None
        # Handle numpy scalars
        if hasattr(value, "item"):
            return float(value.item())
        # Handle numpy arrays
        if hasattr(value, "tolist"):
            return value.tolist()
        # Handle regular values
        if isinstance(value, (int, float)):
            return float(value)
        return value

    def _clean_metrics(self, metrics: Dict) -> Dict[str, float]:
        """Convert metrics dict, handling numpy artifacts."""
        if not metrics:
            return {}

        cleaned = {}
        for key, value in metrics.items():
            cleaned_value = self._clean_value(value)
            if cleaned_value is not None:
                cleaned[key] = cleaned_value
        return cleaned

    def _parse_yaml(self, path: Path) -> Optional[BenchmarkResult]:
        """Parse eval.yaml into BenchmarkResult.

        Supports both v1.0 and v1.2 schema formats.
        """
        try:
            with open(path) as f:
                # Use unsafe_load to handle numpy objects in YAML
                # This is safe because we only load our own result files
                data = yaml.unsafe_load(f)

            if not data:
                return None

            # Extract fields with fallbacks
            experiment_id = data.get("experiment_id", path.stem)
            benchmark_id = data.get("benchmark_id", "unknown")
            model_id = data.get("model_id", "unknown")
            dataset_id = data.get("dataset_id", "unknown")
            schema_version = data.get("schema_version", "1.0")
            status = data.get("status", "completed")

            # Parse timestamp
            timestamp_str = data.get("timestamp", "")
            try:
                timestamp = datetime.fromisoformat(timestamp_str.replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                timestamp = datetime.now()

            # Clean metrics
            raw_metrics = data.get("metrics", {})
            metrics = self._clean_metrics(raw_metrics)

            # CV results
            cv_results = data.get("cv_results", {})
            cv_mean = self._clean_metrics(cv_results.get("mean", {}))
            cv_std = self._clean_metrics(cv_results.get("std", {}))
            cv_folds = cv_results.get("n_folds", 5)
            cv_fold_details = cv_results.get("fold_details", [])

            # Metadata (legacy format)
            metadata = data.get("metadata", {})
            n_train = metadata.get("n_train", 0)
            n_test = metadata.get("n_test", 0)
            train_time = metadata.get("train_time_seconds")
            model_config = metadata.get("model_config")

            # Get primary metric
            primary_metric = get_primary_metric(benchmark_id)

            # === v1.2 fields ===
            # Git tracking
            git_info = data.get("git", {})
            git_commit = git_info.get("commit") if git_info else None
            git_branch = git_info.get("branch") if git_info else None
            git_dirty = git_info.get("dirty") if git_info else None

            # Environment
            env_info = data.get("environment", {})
            python_version = env_info.get("python_version") if env_info else None
            torch_version = env_info.get("torch_version") if env_info else None
            gpu_name = env_info.get("gpu_name") if env_info else None

            # Hyperparameters, resources, training_history, data_version
            hyperparameters = data.get("hyperparameters")
            resources = data.get("resources")
            training_history = data.get("training_history")
            data_version = data.get("data_version")

            # If resources has train_time, use that over metadata
            if resources and resources.get("train_time_seconds"):
                train_time = resources.get("train_time_seconds")

            return BenchmarkResult(
                experiment_id=experiment_id,
                benchmark_id=benchmark_id,
                model_id=model_id,
                dataset_id=dataset_id,
                timestamp=timestamp,
                metrics=metrics,
                primary_metric=primary_metric,
                cv_folds=cv_folds,
                cv_mean=cv_mean,
                cv_std=cv_std,
                cv_fold_details=cv_fold_details,
                n_train=n_train,
                n_test=n_test,
                train_time_seconds=self._clean_value(train_time),
                model_config=model_config,
                # v1.2 fields
                schema_version=schema_version,
                status=status,
                git_commit=git_commit,
                git_branch=git_branch,
                git_dirty=git_dirty,
                python_version=python_version,
                torch_version=torch_version,
                gpu_name=gpu_name,
                hyperparameters=hyperparameters,
                resources=resources,
                training_history=training_history,
                data_version=data_version,
            )
        except Exception as e:
            print(f"Warning: Failed to parse {path}: {e}")
            return None

    def _load_all_results(self) -> Dict[str, BenchmarkResult]:
        """Load all YAML files from results directory."""
        results = {}

        if not self.results_dir.exists():
            return results

        for yaml_path in self.results_dir.glob("*.yaml"):
            # Skip QC and config files
            if yaml_path.name.startswith(("qc", "config")):
                continue

            result = self._parse_yaml(yaml_path)
            if result:
                results[result.experiment_id] = result

        return results

    def get_results(self, force_refresh: bool = False) -> Dict[str, BenchmarkResult]:
        """Get all results with optional cache refresh."""
        with self._lock:
            if force_refresh or self._should_refresh():
                self._cache = self._load_all_results()
                self._last_refresh = time.time()
            return self._cache.copy()

    def get_benchmarks(self) -> List[str]:
        """Get list of available benchmarks."""
        results = self.get_results()
        benchmarks = set(r.benchmark_id for r in results.values())
        return sorted(benchmarks)

    def get_models(self) -> List[str]:
        """Get list of available models."""
        results = self.get_results()
        models = set(r.model_id for r in results.values())
        return sorted(models)

    def get_leaderboard(
        self,
        benchmark_id: str,
        metric: Optional[str] = None,
    ) -> List[LeaderboardEntry]:
        """Get ranked leaderboard for a specific benchmark."""
        results = self.get_results()

        # Filter by benchmark
        benchmark_results = [
            r for r in results.values()
            if r.benchmark_id == benchmark_id
        ]

        if not benchmark_results:
            return []

        # Determine metric to use
        if metric is None:
            metric = get_primary_metric(benchmark_id)

        # Group by model (use best result per model)
        model_best: Dict[str, BenchmarkResult] = {}
        for r in benchmark_results:
            score = r.metrics.get(metric, 0)
            existing = model_best.get(r.model_id)
            if existing is None or score > existing.metrics.get(metric, 0):
                model_best[r.model_id] = r

        # Sort by metric (descending for accuracy-like, varies for others)
        sorted_results = sorted(
            model_best.values(),
            key=lambda r: r.metrics.get(metric, 0),
            reverse=True,
        )

        # Create leaderboard entries
        entries = []
        for rank, result in enumerate(sorted_results, 1):
            score = result.metrics.get(metric, 0)
            std = result.cv_std.get(metric)

            entries.append(LeaderboardEntry(
                rank=rank,
                model_id=result.model_id,
                model_type=get_model_type(result.model_id),
                score=score,
                std=std,
                n_subjects=result.n_train + result.n_test,
                timestamp=result.timestamp,
                experiment_id=result.experiment_id,
            ))

        return entries

    def get_model_results(self, model_id: str) -> List[BenchmarkResult]:
        """Get all results for a specific model."""
        results = self.get_results()
        return [r for r in results.values() if r.model_id == model_id]

    def add_result(self, yaml_path: Path) -> bool:
        """Add a new result to the cache."""
        result = self._parse_yaml(yaml_path)
        if result:
            with self._lock:
                self._cache[result.experiment_id] = result
            return True
        return False
