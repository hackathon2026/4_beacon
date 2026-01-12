"""Dataset loaders for BEACON."""

from beacon.datasets.base import BaseDataset
from beacon.datasets.emofilm import EmoFilMDataset
from beacon.datasets.lepetitprince import LePetitPrinceDataset
from beacon.datasets.mrbean import MrBeanDataset
from beacon.datasets.narratives import NarrativesDataset
from beacon.datasets.sherlock import SherlockDataset
from beacon.datasets.song import SONGDataset

__all__ = [
    "BaseDataset",
    "EmoFilMDataset",
    "LePetitPrinceDataset",
    "MrBeanDataset",
    "NarrativesDataset",
    "SherlockDataset",
    "SONGDataset",
]

# LazyVoxelDataset requires torch (optional dependency)
try:
    from beacon.datasets.lazy_voxel_dataset import (
        LazyVoxelDataset,
        collate_fn,
        create_lazy_dataloaders,
    )
    __all__.extend(["LazyVoxelDataset", "collate_fn", "create_lazy_dataloaders"])
except ImportError:
    pass
