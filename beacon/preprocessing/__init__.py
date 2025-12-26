"""Preprocessing utilities for BEACON.

Provides model-agnostic preprocessing options like spatial smoothing.
"""

from beacon.preprocessing.base import BasePreprocessor, IdentityPreprocessor
from beacon.preprocessing.spatial import SpatialSmoother

__all__ = ["BasePreprocessor", "IdentityPreprocessor", "SpatialSmoother"]

# ROIExtractor requires nilearn (optional dependency)
try:
    from beacon.preprocessing.roi import ROIExtractor
    __all__.append("ROIExtractor")
except ImportError:
    pass

# VoxelResampler requires nilearn (optional dependency)
try:
    from beacon.preprocessing.voxel import VoxelResampler
    __all__.append("VoxelResampler")
except ImportError:
    pass
