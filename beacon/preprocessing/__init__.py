"""Preprocessing utilities for BEACON.

Provides model-agnostic preprocessing options like spatial smoothing.
"""

from beacon.preprocessing.base import BasePreprocessor
from beacon.preprocessing.spatial import SpatialSmoother

__all__ = ["BasePreprocessor", "SpatialSmoother"]
