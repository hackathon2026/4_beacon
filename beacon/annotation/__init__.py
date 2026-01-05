"""Annotation extraction utilities for BEACON.

Provides tools to extract annotations from stimulus files (audio, video).
These annotations are used as targets for timeseries prediction tasks.

Example:
    from beacon.annotation import ProsodyExtractor

    extractor = ProsodyExtractor(time_step=0.01)
    extractor.extract_all(
        audio_dir="/path/to/stimuli/",
        output_dir="/path/to/annotation/",
    )
"""

from beacon.annotation.base import BaseAnnotationExtractor

__all__ = ["BaseAnnotationExtractor"]

# ProsodyExtractor requires parselmouth (optional dependency)
try:
    from beacon.annotation.prosody import ProsodyExtractor

    __all__.append("ProsodyExtractor")
except ImportError:
    pass
