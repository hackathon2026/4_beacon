"""Model wrappers for BEACON."""

from beacon.models.base import BaseModel
from beacon.models.baselines import RidgeBaseline, PCARidgeBaseline

__all__ = ["BaseModel", "RidgeBaseline", "PCARidgeBaseline"]
