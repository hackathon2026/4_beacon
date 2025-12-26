"""Base model interface for BEACON."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import numpy as np

# Literal requires typing_extensions for Python < 3.8
try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

# Input type for models - determines which preprocessor to use
InputType = Literal["voxel", "roi", "flat"]


class BaseModel(ABC):
    """Abstract base class for all BEACON models.

    Models can be:
    - Traditional ML (Ridge, SVM, etc.)
    - Deep learning baselines (LSTM, etc.)
    - Brain foundation models (Brain-JEPA, SwiFT, etc.)

    Attributes:
        input_type: Expected input format for the model.
            - "voxel": 4D voxel data (T, X, Y, Z) or (B, C, D, H, W, T)
            - "roi": ROI timeseries (B, 1, n_rois, T) - e.g., Brain-JEPA
            - "flat": Flattened features (N, n_features) - e.g., Ridge
    """

    # Default input type - subclasses should override
    input_type: InputType = "flat"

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
