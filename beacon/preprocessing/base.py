"""Base preprocessor interface for BEACON."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import numpy as np


class BasePreprocessor(ABC):
    """Abstract base class for all preprocessors.

    Preprocessors transform fMRI data before feature extraction.
    They are applied per-subject, after loading from Dataset.

    Example pipeline:
        Dataset → Preprocessor → Task → Model → Metrics
    """

    def __init__(self, **kwargs):
        """Initialize preprocessor with optional parameters."""
        self._params = kwargs

    @abstractmethod
    def transform(self, data: np.ndarray, **kwargs) -> np.ndarray:
        """Transform fMRI data.

        Args:
            data: fMRI data array (T, X, Y, Z) or (X, Y, Z)
            **kwargs: Additional arguments (e.g., affine matrix)

        Returns:
            Transformed data with same shape
        """
        pass

    def get_params(self) -> Dict[str, Any]:
        """Return preprocessor parameters."""
        return self._params.copy()

    @property
    @abstractmethod
    def name(self) -> str:
        """Return preprocessor name."""
        pass


class IdentityPreprocessor(BasePreprocessor):
    """No-op preprocessor (passthrough).

    Useful as default when no preprocessing is needed.
    """

    def transform(self, data: np.ndarray, **kwargs) -> np.ndarray:
        """Return data unchanged."""
        return data

    @property
    def name(self) -> str:
        return "identity"
