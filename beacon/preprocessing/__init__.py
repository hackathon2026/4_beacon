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

# FramePreprocessor requires torch and nibabel (optional dependency)
try:
    from beacon.preprocessing.frames import FramePreprocessor, preprocess_beacon_dataset
    __all__.extend(["FramePreprocessor", "preprocess_beacon_dataset"])
except ImportError:
    pass

# ProsodyPreprocessor for timeseries tasks
try:
    from beacon.preprocessing.prosody import ProsodyPreprocessor, load_prosody_for_section
    __all__.extend(["ProsodyPreprocessor", "load_prosody_for_section"])
except ImportError:
    pass
