"""Dataset loaders for BEACON."""

from beacon.datasets.base import BaseDataset
from beacon.datasets.lepetitprince import LePetitPrinceDataset
from beacon.datasets.mrbean import MrBeanDataset
from beacon.datasets.narratives import NarrativesDataset
from beacon.datasets.sherlock import SherlockDataset
from beacon.datasets.song import SONGDataset

__all__ = [
    "BaseDataset",
    "LePetitPrinceDataset",
    "MrBeanDataset",
    "NarrativesDataset",
    "SherlockDataset",
    "SONGDataset",
]
