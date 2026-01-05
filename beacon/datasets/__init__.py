"""Dataset loaders for BEACON."""

from beacon.datasets.base import BaseDataset
from beacon.datasets.lepetitprince import LePetitPrinceDataset
from beacon.datasets.song import SONGDataset

__all__ = ["BaseDataset", "LePetitPrinceDataset", "SONGDataset"]
