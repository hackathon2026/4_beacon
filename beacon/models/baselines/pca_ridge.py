"""PCA + Ridge baseline model for BEACON.

This is a simple but effective baseline for fMRI data:
1. StandardScaler: Normalize features to zero mean, unit variance
2. PCA: Reduce dimensions from ~500K voxels to ~100 components
3. Ridge: Linear model with L2 regularization

Why this works for fMRI:
- fMRI data is very high-dimensional (~500K voxels)
- But the signal lives in a much lower-dimensional space
- PCA captures the main patterns of brain activity
- Ridge prevents overfitting with regularization

Important: PCA is fitted on training data only!
If we fit PCA on all data, we would "leak" test information into training.

Example:
    >>> model = PCARidgeBaseline(task_type='classification', n_components=100)
    >>> model.fit(X_train, y_train)
    >>> predictions = model.predict(X_test)
"""

from typing import Any, Dict, Optional, Union

try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

import numpy as np

from beacon.core.registry import Registry
from beacon.models.base import BaseModel


@Registry.register_model("pca_ridge")
class PCARidgeBaseline(BaseModel):
    """PCA + Ridge baseline model for scalar prediction tasks.

    Pipeline: StandardScaler → PCA → Ridge

    This is the recommended baseline for fMRI classification/regression.
    It handles high-dimensional data well and is fast to train.

    Args:
        task_type: Type of task
            - 'classification': Predict discrete labels (e.g., sex: M/F)
            - 'regression': Predict continuous values (e.g., age: 25.5)

        n_components: How many PCA components to keep
            - int (e.g., 100): Keep exactly this many components
            - float (e.g., 0.95): Keep enough to explain 95% of variance
            - 'auto': Smart default = min(n_samples - 1, n_features, 500)

        alpha: Ridge regularization strength (higher = more regularization)
            - float (e.g., 1.0): Use this fixed value
            - 'auto': Find best alpha using 5-fold cross-validation

    Attributes:
        _pca: Fitted PCA transformer
        _model: Fitted Ridge model
        _scaler: Fitted StandardScaler

    Example:
        >>> # For sex classification
        >>> model = PCARidgeBaseline(task_type='classification', n_components=100)
        >>> model.fit(X_train, y_train)
        >>> y_pred = model.predict(X_test)
        >>> y_proba = model.predict_proba(X_test)  # For AUROC calculation

        >>> # For age regression
        >>> model = PCARidgeBaseline(task_type='regression', n_components='auto')
        >>> model.fit(X_train, y_train)
        >>> ages = model.predict(X_test)
    """

    def __init__(
        self,
        task_type: Literal['classification', 'regression'] = 'classification',
        n_components: Union[int, float, str] = 'auto',
        alpha: Union[float, str] = 'auto',
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.task_type = task_type
        self.n_components = n_components
        self.alpha = alpha

        # These will be set during fit()
        self._pca = None
        self._model = None
        self._scaler = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "PCARidgeBaseline":
        """Train the model on the provided data.

        This method:
        1. Standardizes features (zero mean, unit variance)
        2. Applies PCA to reduce dimensions
        3. Trains Ridge model on the reduced features

        Important: All transformations are fitted on training data only!
        When predicting, we use the same fitted scaler and PCA.

        Args:
            X: Feature matrix, shape (n_samples, n_features)
               For fMRI: typically (n_subjects, n_voxels)
            y: Target vector, shape (n_samples,)
               For classification: labels like [0, 1, 0, ...]
               For regression: values like [25.5, 30.2, ...]

        Returns:
            self: Returns the fitted model (for method chaining)
        """
        try:
            from sklearn.preprocessing import StandardScaler
            from sklearn.decomposition import PCA
            from sklearn.linear_model import Ridge, RidgeCV, RidgeClassifier, RidgeClassifierCV
        except ImportError:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")

        n_samples, n_features = X.shape

        # Step 1: Standardize features
        # This is important because PCA is sensitive to feature scales
        self._scaler = StandardScaler()
        X_scaled = self._scaler.fit_transform(X)

        # Step 2: Determine number of PCA components
        if self.n_components == 'auto':
            # Smart default: don't exceed samples-1, features, or 500
            # Why samples-1? PCA can't find more components than samples
            n_comp = min(n_samples - 1, n_features, 500)
        elif isinstance(self.n_components, float) and 0 < self.n_components < 1:
            # If float like 0.95, PCA will keep enough to explain that variance
            n_comp = self.n_components
        else:
            # Fixed number, but cap at what's possible
            n_comp = min(int(self.n_components), n_samples - 1, n_features)

        # Step 3: Apply PCA to reduce dimensions
        self._pca = PCA(n_components=n_comp)
        X_pca = self._pca.fit_transform(X_scaled)

        # Step 4: Create and train the Ridge model
        if self.task_type == 'classification':
            if self.alpha == 'auto':
                # RidgeClassifierCV automatically finds the best alpha
                # It tries each alpha with 5-fold CV internally
                self._model = RidgeClassifierCV(
                    alphas=[0.001, 0.01, 0.1, 1.0, 10.0, 100.0],
                    cv=5,
                )
            else:
                self._model = RidgeClassifier(alpha=self.alpha)
        else:  # regression
            if self.alpha == 'auto':
                self._model = RidgeCV(
                    alphas=[0.001, 0.01, 0.1, 1.0, 10.0, 100.0],
                    cv=5,
                )
            else:
                self._model = Ridge(alpha=self.alpha)

        # Train the model on PCA-reduced features
        self._model.fit(X_pca, y)
        self._is_fitted = True

        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Generate predictions for new data.

        Applies the same transformations used during training:
        1. Scale with the fitted scaler
        2. Transform with the fitted PCA
        3. Predict with the fitted model

        Args:
            X: Feature matrix, shape (n_samples, n_features)

        Returns:
            Predictions, shape (n_samples,)
            - Classification: predicted labels [0, 1, 0, ...]
            - Regression: predicted values [25.5, 30.2, ...]
        """
        if not self._is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        # Apply the same transformations as during training
        X_scaled = self._scaler.transform(X)
        X_pca = self._pca.transform(X_scaled)

        return self._model.predict(X_pca)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Get probability estimates for classification.

        Note: RidgeClassifier doesn't have native probabilities.
        We convert the decision function to probabilities using sigmoid.

        This is useful for calculating AUROC and AUPRC metrics.

        Args:
            X: Feature matrix, shape (n_samples, n_features)

        Returns:
            Probabilities of positive class, shape (n_samples,)
            Values between 0 and 1

        Raises:
            ValueError: If called on a regression model
        """
        if not self._is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        if self.task_type != 'classification':
            raise ValueError("predict_proba only available for classification")

        X_scaled = self._scaler.transform(X)
        X_pca = self._pca.transform(X_scaled)

        # Get the raw decision score (distance from decision boundary)
        decision = self._model.decision_function(X_pca)

        # Convert to probability using sigmoid: p = 1 / (1 + exp(-x))
        # Positive decision → probability > 0.5
        # Negative decision → probability < 0.5
        proba = 1 / (1 + np.exp(-decision))

        return proba

    @property
    def model_name(self) -> str:
        """Return a descriptive name for this model."""
        suffix = 'Classifier' if self.task_type == 'classification' else 'Regressor'
        return f"PCA+Ridge{suffix}"

    def get_params(self) -> Dict[str, Any]:
        """Return model hyperparameters and fitted values.

        Returns both the initial settings and what was actually used:
        - n_components: what you asked for
        - n_components_actual: how many PCA kept
        - alpha: what you asked for
        - alpha_tuned: what CV selected (if alpha='auto')
        """
        params = super().get_params()
        params.update({
            'task_type': self.task_type,
            'n_components': self.n_components,
            'alpha': self.alpha,
        })

        # Add actual fitted values (helpful for debugging)
        if self._pca is not None:
            params['n_components_actual'] = self._pca.n_components_
            params['explained_variance_ratio'] = float(sum(self._pca.explained_variance_ratio_))

        if self._model is not None and hasattr(self._model, 'alpha_'):
            params['alpha_tuned'] = float(self._model.alpha_)

        return params

    @property
    def coef_(self) -> Optional[np.ndarray]:
        """Return model coefficients in PCA space.

        These are the weights the model learned for each PCA component.
        Useful for understanding which components matter most.
        """
        if self._model is None:
            return None
        return self._model.coef_

    @property
    def pca_components_(self) -> Optional[np.ndarray]:
        """Return PCA components (eigenvectors).

        Each row is a component, showing how voxels contribute.
        Shape: (n_components, n_voxels)

        Useful for visualizing what patterns PCA found.
        """
        if self._pca is None:
            return None
        return self._pca.components_
