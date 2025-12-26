"""Base dataset interface for BEACON."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np


class BaseDataset(ABC):
    """Abstract base class for all BEACON datasets.

    All dataset implementations must inherit from this class and implement
    the required abstract methods.
    """

    def __init__(
        self,
        data_dir: Union[Path, str],
        subjects: Optional[List[str]] = None,
        **kwargs,
    ):
        """Initialize dataset.

        Args:
            data_dir: Path to dataset directory
            subjects: Optional list of subject IDs to load
            **kwargs: Additional dataset-specific arguments
        """
        self.data_dir = Path(data_dir)
        self._subjects = subjects
        self._metadata: Dict[str, Any] = {}

    @abstractmethod
    def __len__(self) -> int:
        """Return number of subjects in dataset."""
        pass

    @abstractmethod
    def __getitem__(self, idx: int) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Get single subject data.

        Args:
            idx: Subject index

        Returns:
            Tuple of (fmri_data, metadata)
            - fmri_data: numpy array of shape (T, ...) where T is time
            - metadata: dict containing subject info (age, sex, etc.)
        """
        pass

    @abstractmethod
    def get_subjects(self) -> List[str]:
        """Return list of subject IDs."""
        pass

    @property
    @abstractmethod
    def modality(self) -> str:
        """Return data modality (e.g., 'fmri', 'ecog')."""
        pass

    @property
    @abstractmethod
    def paradigm(self) -> str:
        """Return experimental paradigm (e.g., 'naturalistic', 'task')."""
        pass

    @property
    def tr(self) -> Optional[float]:
        """Return repetition time in seconds."""
        return self._metadata.get("tr")

    @property
    def n_timepoints(self) -> Optional[int]:
        """Return number of timepoints per run."""
        return self._metadata.get("n_timepoints")

    def get_metadata(self) -> Dict[str, Any]:
        """Return dataset metadata."""
        return self._metadata.copy()

    def get_annotations(self) -> List[str]:
        """Return list of available annotations."""
        return self._metadata.get("annotations", [])
