"""Scalar prediction tasks for BEACON.

Scalar tasks predict a single value per subject from their fMRI data.

Two types of scalar tasks:
1. Classification: Predict a category (e.g., sex: M/F, diagnosis: healthy/patient)
2. Regression: Predict a continuous value (e.g., age: 25.5, IQ: 110)

How it works:
1. Load fMRI data for each subject (T, X, Y, Z)
2. Extract features (default: average over time, then flatten)
3. Collect target values from metadata
4. Return (X, y) for training models

Example:
    >>> from beacon.datasets import LePetitPrinceDataset
    >>> from beacon.tasks import ScalarTask
    >>>
    >>> dataset = LePetitPrinceDataset(data_dir='/path/to/data')
    >>> task = ScalarTask(dataset, target='sex')  # Classification
    >>> X, y = task.prepare_data()
    >>> print(X.shape)  # (n_subjects, n_features)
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


# These targets are automatically recognized as classification tasks
CLASSIFICATION_TARGETS = {'sex', 'language'}

# These targets are automatically recognized as regression tasks
REGRESSION_TARGETS = {'age', 'quiz_score'}


@Registry.register_task("scalar")
class ScalarTask(BaseTask):
    """Scalar prediction task (classification or regression).

    Predicts a single value per subject from their fMRI data.

    Pipeline:
    1. For each subject: load fMRI → (optional) preprocess → extract features
    2. Collect all features into X matrix, targets into y vector
    3. For classification: encode string labels to integers

    Args:
        dataset: Dataset to use (must implement BaseDataset)

        target: Which metadata field to predict
            - 'sex': Predict biological sex (M/F) → classification
            - 'age': Predict age in years → regression
            - Other: Must specify task_type

        task_type: Type of prediction task
            - 'classification': Discrete categories
            - 'regression': Continuous values
            - None: Auto-detect based on target name

        feature_method: How to convert 4D fMRI to feature vector
            - 'mean': Average over time, then flatten (default)
                      (T, X, Y, Z) → mean → (X, Y, Z) → flatten → (X*Y*Z,)
            - 'flatten': Just flatten everything
                         (T, X, Y, Z) → (T*X*Y*Z,)

        preprocessor: Optional preprocessor to apply before feature extraction
            - SpatialSmoother: Apply Gaussian smoothing

    Example:
        >>> # Sex classification
        >>> task = ScalarTask(dataset, target='sex')
        >>> X, y = task.prepare_data()  # y is [0, 1, 0, 1, ...]
        >>>
        >>> # Age regression
        >>> task = ScalarTask(dataset, target='age')
        >>> X, y = task.prepare_data()  # y is [25.5, 30.2, ...]
        >>>
        >>> # With preprocessing
        >>> from beacon.preprocessing import SpatialSmoother
        >>> smoother = SpatialSmoother(fwhm=6.0)
        >>> task = ScalarTask(dataset, target='sex', preprocessor=smoother)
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

        # Auto-detect task type from target name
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

        # For classification: maps string labels to integers
        self._label_encoder = None
        self._label_classes = None

    def prepare_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare feature matrix X and target vector y.

        This is the main method that loads data and prepares it for training.

        Process:
        1. Loop through all subjects in the dataset
        2. Load fMRI data and metadata for each subject
        3. Apply preprocessor if set (e.g., spatial smoothing)
        4. Extract features from fMRI
        5. Collect target value from metadata
        6. Stack into matrices

        Returns:
            Tuple of (X, y):
            - X: Feature matrix, shape (n_subjects, n_features)
            - y: Target vector, shape (n_subjects,)
                 For classification: integers [0, 1, 0, ...]
                 For regression: floats [25.5, 30.2, ...]
        """
        X_list = []
        y_list = []
        valid_indices = []

        # Process each subject
        for i in range(len(self.dataset)):
            # Load fMRI data and metadata
            fmri, meta = self.dataset[i]

            # Get target value from metadata
            target_value = meta.get(self.target)
            if target_value is None:
                continue  # Skip subjects without this target

            # Apply preprocessor if set (e.g., smoothing)
            if self.preprocessor is not None:
                fmri = self.preprocessor.transform(fmri)

            # Convert 4D fMRI to 1D feature vector
            features = self._extract_features(fmri)

            X_list.append(features)
            y_list.append(target_value)
            valid_indices.append(i)

        if len(X_list) == 0:
            raise ValueError(f"No valid samples found for target '{self.target}'")

        # Stack into arrays
        X = np.array(X_list)
        y = np.array(y_list)

        # For classification: convert string labels to integers
        if self.task_type == 'classification':
            y = self._encode_labels(y)

        return X, y

    def _extract_features(self, fmri: np.ndarray) -> np.ndarray:
        """Extract feature vector from 4D fMRI data.

        Converts (T, X, Y, Z) data to a 1D feature vector.

        Args:
            fmri: 4D fMRI data, shape (T, X, Y, Z)
                  T = number of timepoints
                  X, Y, Z = spatial dimensions

        Returns:
            1D feature vector

        Methods:
        - 'mean': Average over time, then flatten
                  Good for capturing stable patterns
        - 'flatten': Just flatten everything
                     Preserves temporal information but very high-dimensional
        """
        if self.feature_method == 'mean':
            # Average over time: (T, X, Y, Z) → (X, Y, Z)
            fmri_mean = fmri.mean(axis=0)
            # Flatten to 1D: (X, Y, Z) → (X*Y*Z,)
            return fmri_mean.flatten()

        elif self.feature_method == 'flatten':
            # Just flatten everything
            return fmri.flatten()

        else:
            raise ValueError(f"Unknown feature_method: {self.feature_method}")

    def _encode_labels(self, y: np.ndarray) -> np.ndarray:
        """Convert string labels to integer labels for classification.

        Example: ['M', 'F', 'M', 'F'] → [1, 0, 1, 0]

        The mapping is stored so we can decode later if needed.

        Args:
            y: Array of string labels

        Returns:
            Array of integer labels (0, 1, 2, ...)
        """
        # Get unique labels in sorted order
        self._label_classes = np.unique(y)

        # Create mapping: label → integer
        self._label_encoder = {label: i for i, label in enumerate(self._label_classes)}

        # Apply encoding
        return np.array([self._label_encoder[label] for label in y])

    def decode_labels(self, y_encoded: np.ndarray) -> np.ndarray:
        """Convert integer labels back to original string labels.

        Useful for interpreting predictions.

        Example: [1, 0, 1, 0] → ['M', 'F', 'M', 'F']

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
        """Evaluate model predictions against ground truth.

        Automatically selects appropriate metrics based on task type.

        Classification metrics:
        - accuracy: Proportion correct
        - balanced_accuracy: Average of per-class accuracy (handles imbalance)
        - auroc: Area under ROC curve (requires probabilities)
        - auprc: Area under Precision-Recall curve

        Regression metrics:
        - mse: Mean Squared Error
        - mae: Mean Absolute Error
        - correlation: Pearson correlation

        Args:
            predictions: Model predictions
                - Classification: class labels [0, 1, 0, ...]
                - Regression: values [25.5, 30.2, ...]
            targets: Ground truth values
            probabilities: Predicted probabilities (classification only)
                           Required for AUROC/AUPRC

        Returns:
            Dictionary of {metric_name: value}
        """
        if self.task_type == 'classification':
            if probabilities is not None:
                # Full metrics including AUROC, AUPRC
                return classification_metrics(targets, probabilities)
            else:
                # Basic metrics when probabilities not available
                from beacon.evaluation.metrics import accuracy, balanced_accuracy
                return {
                    'accuracy': accuracy(targets, predictions),
                    'balanced_accuracy': balanced_accuracy(targets, predictions),
                }
        else:
            return regression_metrics(targets, predictions)

    @property
    def output_type(self) -> OutputType:
        """Return the output type of this task."""
        return 'scalar'

    @property
    def target_complexity(self) -> TargetComplexity:
        """Return the complexity level of the target.

        In the BEACON taxonomy, targets range from simple to complex:
        - demographic: Subject-level traits (sex, age)
        - perceptual: Low-level stimulus features
        - semantic: Meaning and language
        - affective: Emotions
        - narrative: Story-level understanding
        """
        # Scalar tasks typically predict demographic information
        if self.target in {'sex', 'age', 'language'}:
            return 'demographic'
        else:
            return 'demographic'  # Default for unknown targets

    @property
    def primary_metric(self) -> str:
        """Return the primary metric for this task.

        This is used for model selection and reporting.
        - Classification: balanced_accuracy (handles class imbalance)
        - Regression: correlation (measures relationship strength)
        """
        if self.task_type == 'classification':
            return 'balanced_accuracy'
        else:
            return 'correlation'

    @property
    def task_name(self) -> str:
        """Return a human-readable name for this task.

        Examples: "SexClassification", "AgeRegression"
        """
        task_suffix = 'Classification' if self.task_type == 'classification' else 'Regression'
        return f"{self.target.title()}{task_suffix}"

    def get_config(self) -> Dict[str, Any]:
        """Return task configuration for saving.

        Includes all settings needed to reproduce this task.
        """
        config = super().get_config()
        config.update({
            'target': self.target,
            'task_type': self.task_type,
            'feature_method': self.feature_method,
            'label_classes': list(self._label_classes) if self._label_classes is not None else None,
        })
        return config
