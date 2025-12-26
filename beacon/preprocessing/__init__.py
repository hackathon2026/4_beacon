"""Preprocessing utilities for BEACON.

Provides model-agnostic preprocessing options like spatial smoothing.
"""

from beacon.preprocessing.base import BasePreprocessor, IdentityPreprocessor
from beacon.preprocessing.spatial import SpatialSmoother

# ROIExtractor requires nilearn (optional dependency)
try:
    from beacon.preprocessing.roi import ROIExtractor
    __all__ = ["BasePreprocessor", "IdentityPreprocessor", "SpatialSmoother", "ROIExtractor"]
except ImportError:
    __all__ = ["BasePreprocessor", "IdentityPreprocessor", "SpatialSmoother"]
