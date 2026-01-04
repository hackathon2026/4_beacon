"""Result management for BEACON.

Wandb-inspired experiment tracking for reproducible and fair benchmarking.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
import subprocess
import platform
import sys
import time

import yaml


def get_git_info() -> Dict[str, Any]:
    """Get current git repository information for reproducibility."""
    try:
        git_commit = subprocess.getoutput('git rev-parse --short HEAD').strip()
        git_branch = subprocess.getoutput('git rev-parse --abbrev-ref HEAD').strip()
        git_dirty = subprocess.getoutput('git status --porcelain').strip() != ''
        git_remote = subprocess.getoutput('git remote get-url origin 2>/dev/null').strip()

        return {
            'commit': git_commit,
            'branch': git_branch,
            'dirty': git_dirty,  # True if uncommitted changes exist
            'remote': git_remote if git_remote else None,
        }
    except Exception:
        return {'commit': None, 'branch': None, 'dirty': None, 'remote': None}


def get_environment_info() -> Dict[str, Any]:
    """Get environment information for reproducibility."""
    env_info = {
        'python_version': sys.version.split()[0],
        'platform': platform.platform(),
        'hostname': platform.node(),
    }

    # Get key package versions
    try:
        import torch
        env_info['torch_version'] = torch.__version__
        if torch.cuda.is_available():
            env_info['cuda_version'] = torch.version.cuda
            env_info['gpu_name'] = torch.cuda.get_device_name(0)
            env_info['gpu_count'] = torch.cuda.device_count()
    except ImportError:
        pass

    try:
        import numpy as np
        env_info['numpy_version'] = np.__version__
    except ImportError:
        pass

    return env_info


class TrainingLogger:
    """Wandb-style training logger for epoch-by-epoch tracking.

    Usage:
        logger = TrainingLogger()
        for epoch in range(num_epochs):
            train_loss = train_one_epoch(...)
            val_loss, val_acc = validate(...)
            logger.log(epoch, train_loss=train_loss, val_loss=val_loss, val_acc=val_acc)

        history = logger.get_history()  # Add to EvalResult.training_history
    """

    def __init__(self):
        self.history: List[Dict[str, Any]] = []
        self.start_time = time.time()
        self._best_metric = None
        self._best_epoch = None

    def log(self, epoch: int, **metrics):
        """Log metrics for an epoch."""
        entry = {
            'epoch': epoch,
            'timestamp': time.time() - self.start_time,
            **metrics
        }
        self.history.append(entry)

    def log_best(self, metric_name: str, mode: str = 'max'):
        """Track best epoch based on a metric."""
        if not self.history:
            return

        values = [(h['epoch'], h.get(metric_name)) for h in self.history if metric_name in h]
        if not values:
            return

        if mode == 'max':
            self._best_epoch, self._best_metric = max(values, key=lambda x: x[1])
        else:
            self._best_epoch, self._best_metric = min(values, key=lambda x: x[1])

    def get_history(self) -> Dict[str, Any]:
        """Get training history for EvalResult."""
        return {
            'epochs': self.history,
            'best_epoch': self._best_epoch,
            'best_metric': self._best_metric,
            'total_time_seconds': time.time() - self.start_time,
        }

    def get_curve(self, metric_name: str) -> List[float]:
        """Extract a single metric as a list (for simple plotting)."""
        return [h.get(metric_name) for h in self.history if metric_name in h]


@dataclass
class EvalResult:
    """Evaluation result container.

    Compatible with AI4H Hub eval.yaml format.
    Extended with reproducibility and fairness tracking (wandb-inspired).

    Schema v1.2 adds:
    - hyperparameters: Full model/training config
    - resources: Compute budget (time, memory, params)
    - data_version: Dataset/preprocessing versions
    - training_history: Epoch-by-epoch metrics (wandb-style)
    - leaderboard: Verification status
    """

    # === Required fields ===
    experiment_id: str
    benchmark_id: str
    model_id: str
    metrics: Dict[str, float]

    # === Basic metadata ===
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    schema_version: str = "1.2"
    dataset_id: Optional[str] = None
    status: str = "completed"  # completed, failed, running
    error_message: Optional[str] = None

    # === Reproducibility ===
    git: Optional[Dict[str, Any]] = field(default_factory=get_git_info)
    environment: Optional[Dict[str, Any]] = field(default_factory=get_environment_info)

    # === Hyperparameters (full config) ===
    hyperparameters: Optional[Dict[str, Any]] = None
    # Example:
    # {
    #   'model': {'name': 'swin4d_small', 'pretrained': '/path/to/ckpt'},
    #   'training': {'lr': 0.0001, 'batch_size': 2, 'epochs': 50, 'optimizer': 'AdamW'},
    #   'regularization': {'dropout': 0.1, 'weight_decay': 0.01},
    #   'data': {'sequence_length': 20, 'augmentation': ['temporal_crop']},
    # }

    # === Resources (compute budget) ===
    resources: Optional[Dict[str, Any]] = None
    # Example:
    # {
    #   'train_time_seconds': 399.87,
    #   'gpu_memory_peak_gb': 12.4,
    #   'total_params': 2988026,
    #   'trainable_params': 710065,
    # }

    # === Data versioning ===
    data_version: Optional[Dict[str, Any]] = None
    # Example:
    # {
    #   'fmriprep_version': '23.2.1',
    #   'atlas': 'Schaefer2018_400Parcels',
    #   'preprocessing_commit': 'abc123',
    # }

    # === Data split (for fair comparison) ===
    data_split: Optional[Dict[str, Any]] = None
    # Example:
    # {
    #   'seed': 42,
    #   'method': 'stratified',
    #   'train_subjects': ['sub-01', ...],
    #   'test_subjects': ['sub-10', ...],
    # }

    # === CV Results (detailed) ===
    cv_results: Optional[Dict[str, Any]] = None
    # Example:
    # {
    #   'n_folds': 5,
    #   'mean': {'balanced_accuracy': 0.633},
    #   'std': {'balanced_accuracy': 0.232},
    #   'fold_details': [
    #     {'fold': 0, 'train_subjects': [...], 'val_subjects': [...],
    #      'metrics': {...}, 'train_loss_final': 0.23},
    #     ...
    #   ],
    # }

    # === Training history (epoch-by-epoch, wandb-style) ===
    training_history: Optional[Dict[str, Any]] = None
    # Example:
    # {
    #   'epochs': [
    #     {'epoch': 0, 'train_loss': 0.9, 'val_loss': 0.85, 'val_acc': 0.52},
    #     {'epoch': 1, 'train_loss': 0.7, 'val_loss': 0.75, 'val_acc': 0.58},
    #     ...
    #   ],
    #   'best_epoch': 15,
    #   'best_metric': 0.65,
    #   'total_time_seconds': 399.87,
    # }

    # === Legacy field (for backward compatibility) ===
    training_curve: Optional[Dict[str, List[float]]] = None
    metadata: Optional[Dict[str, Any]] = None

    # === Leaderboard status ===
    leaderboard: Optional[Dict[str, Any]] = None
    # Example:
    # {
    #   'submitted': False,
    #   'verified': False,  # 재현 검증됨?
    #   'public': False,    # 공개 리더보드에 표시?
    # }

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary, removing None values."""
        result = asdict(self)
        return {k: v for k, v in result.items() if v is not None}

    def to_yaml(self, path: Union[Path, str]) -> None:
        """Save to YAML file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w") as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, sort_keys=False)

    @classmethod
    def from_yaml(cls, path: Union[Path, str]) -> "EvalResult":
        """Load from YAML file."""
        path = Path(path)
        with open(path, "r") as f:
            data = yaml.safe_load(f)

        # Handle schema version compatibility
        known_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered_data = {k: v for k, v in data.items() if k in known_fields}

        return cls(**filtered_data)

    def __str__(self) -> str:
        """Pretty print result."""
        lines = [
            f"Experiment: {self.experiment_id}",
            f"Benchmark: {self.benchmark_id}",
            f"Model: {self.model_id}",
            f"Git: {self.git.get('commit', 'N/A')} {'(dirty)' if self.git.get('dirty') else ''}",
            "Metrics:",
        ]
        for metric, value in self.metrics.items():
            if isinstance(value, float):
                lines.append(f"  {metric}: {value:.4f}")
            else:
                lines.append(f"  {metric}: {value}")
        return "\n".join(lines)


def create_result_with_logging(
    experiment_id: str,
    benchmark_id: str,
    model_id: str,
    metrics: Dict[str, float],
    hyperparameters: Dict[str, Any],
    training_logger: Optional[TrainingLogger] = None,
    **kwargs
) -> EvalResult:
    """Convenience function to create EvalResult with all tracking info.

    Example:
        logger = TrainingLogger()
        # ... training loop with logger.log(epoch, ...) ...

        result = create_result_with_logging(
            experiment_id="swift_sex_001",
            benchmark_id="BM-SEX",
            model_id="swift",
            metrics={"balanced_accuracy": 0.65},
            hyperparameters={
                'model': {'name': 'swin4d_small'},
                'training': {'lr': 0.0001, 'epochs': 50},
            },
            training_logger=logger,
            data_split={'seed': 42, 'train_subjects': [...], 'test_subjects': [...]},
        )
        result.to_yaml("results/swift_sex_001.yaml")
    """
    return EvalResult(
        experiment_id=experiment_id,
        benchmark_id=benchmark_id,
        model_id=model_id,
        metrics=metrics,
        hyperparameters=hyperparameters,
        training_history=training_logger.get_history() if training_logger else None,
        **kwargs
    )
