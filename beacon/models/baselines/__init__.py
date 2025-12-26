"""Baseline models for BEACON."""

from beacon.models.baselines.ridge import RidgeBaseline
from beacon.models.baselines.pca_ridge import PCARidgeBaseline

__all__ = ["RidgeBaseline", "PCARidgeBaseline"]
