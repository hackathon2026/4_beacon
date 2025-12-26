"""Scalar prediction tasks for BEACON.

Scalar tasks predict a single value per subject:
- Classification: sex, language, etc.
- Regression: age, quiz score, etc.
"""

from typing import Any, Dict, List, Optional, Tuple

try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

import numpy as np

from beacon.core.registry import Registry
from beacon.datasets.base import BaseDataset
from beacon.tasks.base import BaseTask, OutputType, TargetComplexity
from beacon.evaluation.metrics import classification_metrics, regression_metrics


# Known classification targets
CLASSIFICATION_TARGETS = {'sex', 'language'}
# Known regression targets
REGRESSION_TARGETS = {'age', 'quiz_score'}


@Registry.register_task("scalar")
class ScalarTask(BaseTask):
    """Scalar prediction task (classification or regression).

    Predicts a single value per subject from fMRI data.

    Args:
        dataset: Dataset instance to use
        target: Target variable name ('sex', 'age', etc.)
        task_type: 'classification' or 'regression' (auto-inferred if None)
        feature_method: How to extract features from 4D fMRI ('mean', 'flatten')
    """

    def __init__(
        self,
        dataset: BaseDataset,
        target: str = 'sex',
        task_type: Optional[Literal['classification', 'regression']] = None,
        feature_method: str = 'mean',
        **kwargs,
    ):
        super().__init__(dataset, **kwargs)

        self.target = target
        self.feature_method = feature_method

        # Auto-infer task type if not provided
        if task_type is None:
            if target in CLASSIFICATION_TARGETS:
                task_type = 'classification'
            elif target in REGRESSION_TARGETS:
                task_type = 'regression'
            else:
                raise ValueError(
                    f"Cannot infer task_type for target '{target}'. "
                    f"Please specify task_type='classification' or 'regression'."
                )

        self.task_type = task_type

        # Label encoding for classification
        self._label_encoder = None
        self._label_classes = None

    def prepare_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare X (features) and y (targets) from dataset.

        If preprocessor is set, applies it to fMRI data before feature extraction.

        Returns:
            Tuple of (X, y):
            - X: (N_subjects, N_features) feature matrix
            - y: (N_subjects,) target vector
        """
        X_list = []
        y_list = []
        valid_indices = []

        for i in range(len(self.dataset)):
            fmri, meta = self.dataset[i]

            # Get target value
            target_value = meta.get(self.target)
            if target_value is None:
                continue  # Skip subjects without target

            # Apply preprocessor if set (e.g., spatial smoothing)
            if self.preprocessor is not None:
                fmri = self.preprocessor.transform(fmri)

            # Extract features from fMRI
            features = self._extract_features(fmri)

            X_list.append(features)
            y_list.append(target_value)
            valid_indices.append(i)

        if len(X_list) == 0:
            raise ValueError(f"No valid samples found for target '{self.target}'")

        X = np.array(X_list)
        y = np.array(y_list)

        # Encode labels for classification
        if self.task_type == 'classification':
            y = self._encode_labels(y)

        return X, y

    def _extract_features(self, fmri: np.ndarray) -> np.ndarray:
        """Extract feature vector from 4D fMRI data.

        Args:
            fmri: 4D array of shape (T, X, Y, Z)

        Returns:
            1D feature vector
        """
        if self.feature_method == 'mean':
            # Average over time, then flatten
            fmri_mean = fmri.mean(axis=0)  # (X, Y, Z)
            return fmri_mean.flatten()
        elif self.feature_method == 'flatten':
            # Just flatten everything
            return fmri.flatten()
        else:
            raise ValueError(f"Unknown feature_method: {self.feature_method}")

    def _encode_labels(self, y: np.ndarray) -> np.ndarray:
        """Encode string labels to integers for classification.

        Args:
            y: Array of string labels

        Returns:
            Array of integer labels (0, 1, ...)
        """
        self._label_classes = np.unique(y)
        self._label_encoder = {label: i for i, label in enumerate(self._label_classes)}
        return np.array([self._label_encoder[label] for label in y])

    def decode_labels(self, y_encoded: np.ndarray) -> np.ndarray:
        """Decode integer labels back to original strings.

        Args:
            y_encoded: Array of integer labels

        Returns:
            Array of original string labels
        """
        if self._label_classes is None:
            raise ValueError("Labels not encoded yet. Call prepare_data() first.")
        return self._label_classes[y_encoded]

    def evaluate(
        self,
        predictions: np.ndarray,
        targets: np.ndarray,
        probabilities: Optional[np.ndarray] = None,
    ) -> Dict[str, float]:
        """Evaluate predictions against targets.

        Args:
            predictions: Model predictions (class labels for cls, values for reg)
            targets: Ground truth targets
            probabilities: Predicted probabilities for positive class (cls only)

        Returns:
            Dictionary of metric_name -> value
        """
        if self.task_type == 'classification':
            if probabilities is not None:
                # Use probabilities for threshold-based metrics
                return classification_metrics(targets, probabilities)
            else:
                # Use predictions directly (assume already thresholded)
                from beacon.evaluation.metrics import accuracy, balanced_accuracy
                return {
                    'accuracy': accuracy(targets, predictions),
                    'balanced_accuracy': balanced_accuracy(targets, predictions),
                }
        else:
            return regression_metrics(targets, predictions)

    @property
    def output_type(self) -> OutputType:
        """Return output type."""
        return 'scalar'

    @property
    def target_complexity(self) -> TargetComplexity:
        """Return target complexity level."""
        # Most scalar tasks are demographic level
        if self.target in {'sex', 'age'}:
            return 'demographic'
        elif self.target in {'language'}:
            return 'demographic'  # Still subject-level trait
        else:
            return 'demographic'  # Default

    @property
    def primary_metric(self) -> str:
        """Return primary evaluation metric."""
        if self.task_type == 'classification':
            return 'balanced_accuracy'
        else:
            return 'correlation'

    @property
    def task_name(self) -> str:
        """Return human-readable task name."""
        task_suffix = 'Classification' if self.task_type == 'classification' else 'Regression'
        return f"{self.target.title()}{task_suffix}"

    def get_config(self) -> Dict[str, Any]:
        """Return task configuration."""
        config = super().get_config()
        config.update({
            'target': self.target,
            'task_type': self.task_type,
            'feature_method': self.feature_method,
            'label_classes': list(self._label_classes) if self._label_classes is not None else None,
        })
        return config
