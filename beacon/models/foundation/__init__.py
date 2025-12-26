"""Foundation model wrappers for BEACON.

This module provides wrappers for Brain Foundation Models:
- Brain-JEPA: Joint Embedding Predictive Architecture for fMRI
- SwiFT: (planned)
- NeuroMamba: (planned)
"""

from beacon.models.foundation.brain_jepa import BrainJEPAModel

__all__ = ["BrainJEPAModel"]
