"""Base task interface for BEACON."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Tuple

try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

import numpy as np

from beacon.datasets.base import BaseDataset


OutputType = Literal["scalar", "timeseries", "event"]
TargetComplexity = Literal["demographic", "perceptual", "semantic", "affective", "narrative"]


class BaseTask(ABC):
    """Abstract base class for all BEACON tasks.

    Tasks define what to predict from brain data. Each task specifies:
    - Output type (scalar, timeseries, event)
    - Target complexity level (demographic → narrative)
    - How to prepare data (X, y pairs)
    - How to evaluate predictions

    Preprocessor can be applied to fMRI data before feature extraction:
        Dataset → [Preprocessor] → Task → Model → Metrics
    """

    def __init__(
        self,
        dataset: BaseDataset,
        preprocessor: Optional["BasePreprocessor"] = None,
        **kwargs,
    ):
        """Initialize task.

        Args:
            dataset: Dataset instance to use
            preprocessor: Optional preprocessor to apply to fMRI data
            **kwargs: Task-specific arguments
        """
        self.dataset = dataset
        self.preprocessor = preprocessor

    @abstractmethod
    def prepare_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for training/evaluation.

        Returns:
            Tuple of (X, y):
            - For scalar: X (N, features), y (N,)
            - For timeseries: X (N, T, features), y (N, T) or (N, T, output_dim)
            - For event: X (N, T, features), y (N, n_events, 2) for (onset, offset)
        """
        pass

    @abstractmethod
    def evaluate(self, predictions: np.ndarray, targets: np.ndarray) -> Dict[str, float]:
        """Evaluate predictions against targets.

        Args:
            predictions: Model predictions
            targets: Ground truth targets

        Returns:
            Dictionary of metric_name -> value
        """
        pass

    @property
    @abstractmethod
    def output_type(self) -> OutputType:
        """Return output type: 'scalar', 'timeseries', or 'event'."""
        pass

    @property
    @abstractmethod
    def target_complexity(self) -> TargetComplexity:
        """Return target complexity level."""
        pass

    @property
    @abstractmethod
    def primary_metric(self) -> str:
        """Return name of primary evaluation metric."""
        pass

    @property
    def task_name(self) -> str:
        """Return human-readable task name."""
        return self.__class__.__name__

    def get_config(self) -> Dict[str, Any]:
        """Return task configuration."""
        config = {
            "task_name": self.task_name,
            "output_type": self.output_type,
            "target_complexity": self.target_complexity,
            "primary_metric": self.primary_metric,
        }
        if self.preprocessor is not None:
            config["preprocessor"] = {
                "name": self.preprocessor.name,
                "params": self.preprocessor.get_params(),
            }
        return config
