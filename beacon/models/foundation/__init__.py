"""Foundation model wrappers for BEACON.

This module provides wrappers for Brain Foundation Models:
- Brain-JEPA: Joint Embedding Predictive Architecture for fMRI
- SwiFT: Swin Transformer for 4D fMRI
- NeuroMamba: (planned)
"""

from beacon.models.foundation.brain_jepa import BrainJEPAModel
from beacon.models.foundation.swift import SwiFTModel

__all__ = ["BrainJEPAModel", "SwiFTModel"]
