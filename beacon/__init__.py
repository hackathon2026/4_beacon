"""
BEACON: Benchmark for Ecological Assessment of Cognitive/Neural function

A benchmark platform for evaluating brain foundation models on naturalistic fMRI data.
"""

__version__ = "0.1.0"
__author__ = "Bogyeom Kim"

from beacon.core.config import Config
from beacon.core.registry import Registry

__all__ = ["Config", "Registry", "__version__"]
