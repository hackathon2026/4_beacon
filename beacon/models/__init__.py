"""Model wrappers for BEACON."""

from beacon.models.base import BaseModel, InputType
from beacon.models.baselines import RidgeBaseline, PCARidgeBaseline

__all__ = ["BaseModel", "InputType", "RidgeBaseline", "PCARidgeBaseline"]

# Foundation models require torch (optional dependency)
try:
    from beacon.models.foundation import BrainJEPAModel
    __all__.append("BrainJEPAModel")
except ImportError:
    pass

try:
    from beacon.models.foundation import SwiFTModel
    __all__.append("SwiFTModel")
except ImportError:
    pass

try:
    from beacon.models.foundation import NeuroMambaModel
    __all__.append("NeuroMambaModel")
except ImportError:
    pass
