"""Model wrappers for BEACON."""

from beacon.models.base import BaseModel, InputType
from beacon.models.baselines import RidgeBaseline, PCARidgeBaseline

# Foundation models require torch (optional dependency)
try:
    from beacon.models.foundation import BrainJEPAModel
    __all__ = ["BaseModel", "InputType", "RidgeBaseline", "PCARidgeBaseline", "BrainJEPAModel"]
except ImportError:
    __all__ = ["BaseModel", "InputType", "RidgeBaseline", "PCARidgeBaseline"]
