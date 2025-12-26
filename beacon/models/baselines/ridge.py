"""Ridge baseline model for BEACON.

Supports both classification (RidgeClassifier) and regression (Ridge).
"""

from typing import Any, Dict, Optional, Union

try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

import numpy as np

from beacon.core.registry import Registry
from beacon.models.base import BaseModel


@Registry.register_model("ridge")
class RidgeBaseline(BaseModel):
    """Ridge baseline model for scalar tasks.

    Automatically selects RidgeClassifier or Ridge based on task_type.

    Args:
        task_type: 'classification' or 'regression'
        alpha: Regularization strength (default: 1.0)
                If 'auto', uses cross-validation to find optimal alpha
    """

    def __init__(
        self,
        task_type: Literal['classification', 'regression'] = 'classification',
        alpha: Union[float, str] = 'auto',
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.task_type = task_type
        self.alpha = alpha
        self._model = None
        self._scaler = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "RidgeBaseline":
        """Train the model.

        Args:
            X: Input features (N_samples, N_features)
            y: Target values (N_samples,)

        Returns:
            self for method chaining
        """
        try:
            from sklearn.preprocessing import StandardScaler
            from sklearn.linear_model import Ridge, RidgeCV, RidgeClassifier, RidgeClassifierCV
        except ImportError:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")

        # Standardize features
        self._scaler = StandardScaler()
        X_scaled = self._scaler.fit_transform(X)

        # Select model based on task type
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

        self._model.fit(X_scaled, y)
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
        return self._model.predict(X_scaled)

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

        # RidgeClassifier doesn't have predict_proba, use decision_function
        decision = self._model.decision_function(X_scaled)

        # Convert to probability using sigmoid
        proba = 1 / (1 + np.exp(-decision))

        return proba

    @property
    def model_name(self) -> str:
        """Return model name."""
        suffix = 'Classifier' if self.task_type == 'classification' else 'Regressor'
        return f"Ridge{suffix}"

    def get_params(self) -> Dict[str, Any]:
        """Return model hyperparameters."""
        params = super().get_params()
        params.update({
            'task_type': self.task_type,
            'alpha': self.alpha,
        })

        # Add actual alpha if auto-tuned
        if self._model is not None and hasattr(self._model, 'alpha_'):
            params['alpha_tuned'] = float(self._model.alpha_)

        return params

    @property
    def coef_(self) -> Optional[np.ndarray]:
        """Return model coefficients (for interpretation)."""
        if self._model is None:
            return None
        return self._model.coef_
