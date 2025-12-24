"""Base model interface for BEACON."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import numpy as np


class BaseModel(ABC):
    """Abstract base class for all BEACON models.

    Models can be:
    - Traditional ML (Ridge, SVM, etc.)
    - Deep learning baselines (LSTM, etc.)
    - Brain foundation models (Brain-JEPA, SwiFT, etc.)
    """

    def __init__(self, **kwargs):
        """Initialize model.

        Args:
            **kwargs: Model-specific hyperparameters
        """
        self._params = kwargs
        self._is_fitted = False

    @abstractmethod
    def fit(self, X: np.ndarray, y: np.ndarray) -> "BaseModel":
        """Train the model.

        Args:
            X: Input features
            y: Target values

        Returns:
            self for method chaining
        """
        pass

    @abstractmethod
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Generate predictions.

        Args:
            X: Input features

        Returns:
            Predictions with same shape as training targets
        """
        pass

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Return model name."""
        pass

    @property
    def is_fitted(self) -> bool:
        """Check if model has been fitted."""
        return self._is_fitted

    def get_params(self) -> Dict[str, Any]:
        """Return model hyperparameters."""
        return self._params.copy()

    def set_params(self, **params) -> "BaseModel":
        """Set model hyperparameters."""
        self._params.update(params)
        return self

    def save(self, path: str) -> None:
        """Save model to disk."""
        raise NotImplementedError("Subclass must implement save()")

    @classmethod
    def load(cls, path: str) -> "BaseModel":
        """Load model from disk."""
        raise NotImplementedError("Subclass must implement load()")
