"""PCA + Ridge baseline model for BEACON.

Applies PCA for dimensionality reduction before Ridge regression/classification.
PCA is fitted on training data only to avoid data leakage.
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
    """PCA + Ridge baseline model for scalar tasks.

    First reduces dimensionality with PCA, then applies Ridge.
    PCA is fitted on training data only (no data leakage).

    Args:
        task_type: 'classification' or 'regression'
        n_components: Number of PCA components
                      - int: exact number (e.g., 100)
                      - float: variance ratio to retain (e.g., 0.95)
                      - 'auto': min(n_samples, n_features, 500)
        alpha: Ridge regularization strength
               - float: fixed alpha
               - 'auto': use cross-validation to find optimal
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
        self._pca = None
        self._model = None
        self._scaler = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "PCARidgeBaseline":
        """Train the model.

        Args:
            X: Input features (N_samples, N_features)
            y: Target values (N_samples,)

        Returns:
            self for method chaining
        """
        try:
            from sklearn.preprocessing import StandardScaler
            from sklearn.decomposition import PCA
            from sklearn.linear_model import Ridge, RidgeCV, RidgeClassifier, RidgeClassifierCV
        except ImportError:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")

        n_samples, n_features = X.shape

        # 1. Standardize features
        self._scaler = StandardScaler()
        X_scaled = self._scaler.fit_transform(X)

        # 2. Determine n_components
        if self.n_components == 'auto':
            # Heuristic: min(n_samples - 1, n_features, 500)
            n_comp = min(n_samples - 1, n_features, 500)
        elif isinstance(self.n_components, float) and 0 < self.n_components < 1:
            # Variance ratio - let PCA determine
            n_comp = self.n_components
        else:
            n_comp = min(int(self.n_components), n_samples - 1, n_features)

        # 3. Apply PCA
        self._pca = PCA(n_components=n_comp)
        X_pca = self._pca.fit_transform(X_scaled)

        # 4. Select model based on task type
        if self.task_type == 'classification':
            if self.alpha == 'auto':
                self._model = RidgeClassifierCV(
                    alphas=[0.001, 0.01, 0.1, 1.0, 10.0, 100.0],
                    cv=5,
                )
            else:
                self._model = RidgeClassifier(alpha=self.alpha)
        else:
            if self.alpha == 'auto':
                self._model = RidgeCV(
                    alphas=[0.001, 0.01, 0.1, 1.0, 10.0, 100.0],
                    cv=5,
                )
            else:
                self._model = Ridge(alpha=self.alpha)

        self._model.fit(X_pca, y)
        self._is_fitted = True

        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Generate predictions.

        Args:
            X: Input features (N_samples, N_features)

        Returns:
            Predictions (N_samples,)
        """
        if not self._is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        X_scaled = self._scaler.transform(X)
        X_pca = self._pca.transform(X_scaled)
        return self._model.predict(X_pca)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Get probability estimates for classification.

        Uses decision_function and converts to probabilities via sigmoid.

        Args:
            X: Input features (N_samples, N_features)

        Returns:
            Probability of positive class (N_samples,)
        """
        if not self._is_fitted:
            raise RuntimeError("Model not fitted. Call fit() first.")

        if self.task_type != 'classification':
            raise ValueError("predict_proba only available for classification")

        X_scaled = self._scaler.transform(X)
        X_pca = self._pca.transform(X_scaled)

        # RidgeClassifier doesn't have predict_proba, use decision_function
        decision = self._model.decision_function(X_pca)

        # Convert to probability using sigmoid
        proba = 1 / (1 + np.exp(-decision))

        return proba

    @property
    def model_name(self) -> str:
        """Return model name."""
        suffix = 'Classifier' if self.task_type == 'classification' else 'Regressor'
        return f"PCA+Ridge{suffix}"

    def get_params(self) -> Dict[str, Any]:
        """Return model hyperparameters."""
        params = super().get_params()
        params.update({
            'task_type': self.task_type,
            'n_components': self.n_components,
            'alpha': self.alpha,
        })

        # Add actual values after fitting
        if self._pca is not None:
            params['n_components_actual'] = self._pca.n_components_
            params['explained_variance_ratio'] = float(sum(self._pca.explained_variance_ratio_))

        if self._model is not None and hasattr(self._model, 'alpha_'):
            params['alpha_tuned'] = float(self._model.alpha_)

        return params

    @property
    def coef_(self) -> Optional[np.ndarray]:
        """Return model coefficients in PCA space."""
        if self._model is None:
            return None
        return self._model.coef_

    @property
    def pca_components_(self) -> Optional[np.ndarray]:
        """Return PCA components for interpretation."""
        if self._pca is None:
            return None
        return self._pca.components_
