"""Mr. Bean dataset loader for BEACON.

Dataset: OpenNeuro ds005215
Paper: Park et al. (2025) - Hippocampal Systems for Event Encoding and
       Sequencing during Ongoing Narrative Comprehension.
Subjects: 53 (with successful preprocessing)
Paradigm: Temporally scrambled Mr. Bean movie viewing + free recall
TR: 1.5s (assuming standard 3T)
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

from beacon.core.registry import Registry
from beacon.datasets.base import BaseDataset


@Registry.register_dataset("mrbean")
class MrBeanDataset(BaseDataset):
    """Mr. Bean scrambled movie viewing dataset.

    Args:
        data_dir: Path to Mr_Bean dataset root (not ds005215, but local structure)
        subjects: Optional list of subject IDs to filter
    """

    def __init__(
        self,
        data_dir: Union[Path, str],
        subjects: Optional[List[str]] = None,
        **kwargs,
    ):
        super().__init__(data_dir, subjects, **kwargs)

        # Discover valid subjects with preprocessed data
        self._discover_subjects(subjects)

        # Load behavioral scores
        self._load_behavioral_scores()

        # Set metadata
        self._metadata = {
            'tr': 1.5,  # Assuming standard TR
            'dataset_name': 'MrBean',
            'openneuro_id': 'ds005215',
            'space': 'MNI152NLin2009cAsym',
            'annotations': ['content', 'ordering', 'nsp'],
        }

    def _discover_subjects(self, subject_filter: Optional[List[str]] = None) -> None:
        """Discover subjects with preprocessed fMRI data."""
        self._subject_list = []
        self._subject_files = {}

        derivatives_dir = self.data_dir / 'derivatives'

        # Get all subject directories
        subject_dirs = sorted(derivatives_dir.glob('sub-*'))

        for subj_dir in subject_dirs:
            if not subj_dir.is_dir():
                continue

            subj_id = subj_dir.name

            # Apply subject filter
            if subject_filter and subj_id not in subject_filter:
                continue

            # Check for preprocessed bold file
            func_dir = subj_dir / 'func'
            if not func_dir.exists():
                continue

            bold_files = list(func_dir.glob('*_res-2_desc-preproc_bold.nii.gz'))
            if not bold_files:
                continue

            self._subject_list.append(subj_id)
            self._subject_files[subj_id] = bold_files[0]

        if len(self._subject_list) == 0:
            raise ValueError("No valid subjects found with preprocessed data")

    def _load_behavioral_scores(self) -> None:
        """Load content and ordering behavioral scores."""
        data_dir = self.data_dir / 'NarrativePuzzle' / '_DATA'

        self._content_scores = None
        self._ordering_scores = None

        content_file = data_dir / 'content_score.npy'
        ordering_file = data_dir / 'ordering_score.npy'

        if content_file.exists():
            self._content_scores = np.load(content_file)

        if ordering_file.exists():
            self._ordering_scores = np.load(ordering_file)

    def __len__(self) -> int:
        """Return number of subjects."""
        return len(self._subject_list)

    def __getitem__(self, idx: int) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Get single subject's fMRI data and metadata.

        Args:
            idx: Subject index

        Returns:
            Tuple of (fmri_data, metadata)
            - fmri_data: numpy array of shape (T, X, Y, Z)
            - metadata: dict with subject_id, content_score, ordering_score, etc.
        """
        subject_id = self._subject_list[idx]

        # Load fMRI data
        fmri_data = self._load_fmri(subject_id)

        # Get metadata
        metadata = self._get_subject_metadata(subject_id)

        return fmri_data, metadata

    def _load_fmri(self, subject_id: str) -> np.ndarray:
        """Load fMRI data for a subject."""
        try:
            import nibabel as nib
        except ImportError:
            raise ImportError("nibabel is required. Install with: pip install nibabel")

        bold_file = self._subject_files[subject_id]
        img = nib.load(bold_file)
        # (X, Y, Z, T) -> (T, X, Y, Z)
        data = img.get_fdata().astype(np.float16).transpose(3, 0, 1, 2)
        return data

    def _get_subject_metadata(self, subject_id: str) -> Dict[str, Any]:
        """Get metadata for a subject."""
        metadata = {
            'subject_id': subject_id,
            'tr': 1.5,
            'task': 'filmrecall',
        }

        # Note: No demographics (age, sex) available for this dataset
        metadata['age'] = None
        metadata['sex'] = None

        return metadata

    def get_subjects(self) -> List[str]:
        """Return list of subject IDs."""
        return self._subject_list.copy()

    @property
    def modality(self) -> str:
        return 'fmri'

    @property
    def paradigm(self) -> str:
        return 'naturalistic'

    @property
    def tr(self) -> float:
        return 1.5

    # ========== Annotation Loaders ==========

    def load_annotation(self, target: str, **kwargs) -> Dict[str, Any]:
        """Load annotation data.

        Args:
            target: One of 'content', 'ordering'

        Returns:
            Dictionary with annotation data

        Note:
            Behavioral scores are for ALL 65 original subjects, not just
            the 53 with successful preprocessing. Index mapping may be needed.
        """
        if target == 'content':
            if self._content_scores is None:
                raise ValueError("Content scores not available")

            return {
                'data': self._content_scores,
                'type': 'regression',
                'description': 'Content recall score (0-1)',
                'note': 'Scores are for all 65 subjects, need subject mapping',
            }

        elif target == 'ordering':
            if self._ordering_scores is None:
                raise ValueError("Ordering scores not available")

            return {
                'data': self._ordering_scores,
                'type': 'regression',
                'description': 'Temporal ordering recall score',
                'note': 'Scores are for all 65 subjects, need subject mapping',
            }

        else:
            available = {'content', 'ordering'}
            raise ValueError(f"Unknown target '{target}'. Available: {available}")

    def load_bert_nsp(self) -> np.ndarray:
        """Load BERT Next Sentence Prediction values.

        Returns:
            np.ndarray of shape (3, 300, 300):
                - 3 conditions (scrambled versions)
                - 300 x 300 transition probability matrix
        """
        nsp_file = self.data_dir / 'NarrativePuzzle' / '_DATA' / 'BERT_NSP_values.npy'
        if not nsp_file.exists():
            raise FileNotFoundError(f"BERT NSP file not found: {nsp_file}")

        return np.load(nsp_file)

    def load_cortical_timeseries(self) -> np.ndarray:
        """Load precomputed cortical ROI timeseries.

        Returns:
            np.ndarray: Precomputed cortical timeseries from the paper
        """
        ts_file = self.data_dir / 'NarrativePuzzle' / '_DATA' / 'cortical_timeseries.npy'
        if not ts_file.exists():
            raise FileNotFoundError(f"Cortical timeseries file not found: {ts_file}")

        return np.load(ts_file)

    def get_subject_index_mapping(self) -> Dict[str, int]:
        """Get mapping from subject_id to behavioral score index.

        The behavioral scores are stored for all 65 original subjects in order.
        This returns a mapping to find the correct index for each preprocessed subject.

        Note: This requires knowledge of the original subject ordering.
        """
        # Read original subjects list to get ordering
        subjects_file = self.data_dir / 'subjects.txt'
        if not subjects_file.exists():
            return {}

        with open(subjects_file, 'r') as f:
            all_subjects = [line.strip() for line in f if line.strip()]

        # Map subject_id to index in the original list
        return {subj: idx for idx, subj in enumerate(all_subjects)}
