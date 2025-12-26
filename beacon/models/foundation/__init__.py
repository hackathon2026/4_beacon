"""Foundation model wrappers for BEACON.

This module provides wrappers for Brain Foundation Models:
- Brain-JEPA: Joint Embedding Predictive Architecture for fMRI
- SwiFT: Swin Transformer for 4D fMRI
- NeuroMamba: Mamba-based State Space Model for 4D fMRI
"""

from beacon.models.foundation.brain_jepa import BrainJEPAModel
from beacon.models.foundation.swift import SwiFTModel
from beacon.models.foundation.neuromamba import NeuroMambaModel

__all__ = ["BrainJEPAModel", "SwiFTModel", "NeuroMambaModel"]
