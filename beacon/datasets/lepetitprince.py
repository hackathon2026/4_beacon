"""Le Petit Prince dataset loader for BEACON.

Dataset: OpenNeuro ds003643
Paper: Li et al. (2022) - Le Petit Prince multilingual fMRI corpus
Subjects: 112 (CN: 37, EN: 49, FR: 26)
Paradigm: Audio story listening (Le Petit Prince)
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from beacon.core.registry import Registry
from beacon.datasets.base import BaseDataset


@Registry.register_dataset("lepetitprince")
class LePetitPrinceDataset(BaseDataset):
    """Le Petit Prince multilingual fMRI dataset.

    Args:
        data_dir: Path to ds003643 dataset root
        subjects: Optional list of subject IDs to load (default: all)
        language: Filter by language ('CN', 'EN', 'FR', or None for all)
        run: Which run to load (default: 'first', options: 'first', 'all', or run number)
    """

    # Language prefixes in subject IDs
    LANGUAGES = ['CN', 'EN', 'FR']

    def __init__(
        self,
        data_dir: Union[Path, str],
        subjects: Optional[List[str]] = None,
        language: Optional[str] = None,
        run: Union[str, int] = 'first',
        **kwargs,
    ):
        super().__init__(data_dir, subjects, **kwargs)

        self.language = language
        self.run_option = run

        # Load participants metadata
        self._load_participants()

        # Filter subjects
        self._filter_subjects(subjects, language)

        # Set metadata
        self._metadata = {
            'tr': 2.0,
            'dataset_name': 'Le Petit Prince',
            'openneuro_id': 'ds003643',
            'space': 'MNIColin27',
        }

    def _load_participants(self) -> None:
        """Load participants.tsv file."""
        participants_file = self.data_dir / 'participants.tsv'
        if not participants_file.exists():
            raise FileNotFoundError(f"participants.tsv not found at {participants_file}")

        self._participants_df = pd.read_csv(participants_file, sep='\t')
        # Clean column names (remove BOM if present)
        self._participants_df.columns = [c.replace('\ufeff', '') for c in self._participants_df.columns]

    def _filter_subjects(
        self,
        subjects: Optional[List[str]],
        language: Optional[str]
    ) -> None:
        """Filter subjects based on provided list and/or language."""
        # Start with all subjects from participants.tsv
        all_subjects = self._participants_df['participant_id'].tolist()

        # Filter by language if specified
        if language:
            if language not in self.LANGUAGES:
                raise ValueError(f"Language must be one of {self.LANGUAGES}, got {language}")
            all_subjects = [s for s in all_subjects if s.startswith(f'sub-{language}')]

        # Filter by provided subject list
        if subjects:
            all_subjects = [s for s in all_subjects if s in subjects]

        # Verify derivatives exist for each subject
        self._subject_list = []
        for subj in all_subjects:
            deriv_path = self.data_dir / 'derivatives' / subj / 'func'
            if deriv_path.exists():
                self._subject_list.append(subj)

        if len(self._subject_list) == 0:
            raise ValueError("No valid subjects found with derivatives")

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
            - metadata: dict with age, sex, subject_id, etc.
        """
        subject_id = self._subject_list[idx]

        # Load fMRI data
        fmri_data = self._load_fmri(subject_id)

        # Get metadata from participants.tsv
        metadata = self._get_subject_metadata(subject_id)

        return fmri_data, metadata

    def _load_fmri(self, subject_id: str) -> np.ndarray:
        """Load fMRI data for a subject.

        Returns data in (T, X, Y, Z) format.
        """
        try:
            import nibabel as nib
        except ImportError:
            raise ImportError("nibabel is required. Install with: pip install nibabel")

        func_dir = self.data_dir / 'derivatives' / subject_id / 'func'

        # Get available runs
        run_files = sorted(func_dir.glob(f'{subject_id}_task-*_run-*_space-*_desc-preproc_bold.nii.gz'))

        if len(run_files) == 0:
            raise FileNotFoundError(f"No fMRI files found for {subject_id}")

        # Select runs based on option
        if self.run_option == 'first':
            files_to_load = [run_files[0]]
        elif self.run_option == 'all':
            files_to_load = run_files
        elif isinstance(self.run_option, int):
            # Find specific run number
            target = [f for f in run_files if f'run-{self.run_option:02d}' in f.name]
            if not target:
                raise ValueError(f"Run {self.run_option} not found for {subject_id}")
            files_to_load = target
        else:
            raise ValueError(f"Invalid run option: {self.run_option}")

        # Load and concatenate
        data_list = []
        for f in files_to_load:
            img = nib.load(f)
            # Original shape: (X, Y, Z, T) -> transpose to (T, X, Y, Z)
            data = img.get_fdata().transpose(3, 0, 1, 2)
            data_list.append(data)

        if len(data_list) == 1:
            return data_list[0]
        else:
            return np.concatenate(data_list, axis=0)

    def _get_subject_metadata(self, subject_id: str) -> Dict[str, Any]:
        """Get metadata for a subject from participants.tsv."""
        row = self._participants_df[
            self._participants_df['participant_id'] == subject_id
        ]

        if len(row) == 0:
            return {'subject_id': subject_id}

        row = row.iloc[0]

        # Extract language from subject ID (e.g., sub-CN001 -> CN)
        language = subject_id.split('-')[1][:2] if '-' in subject_id else None

        return {
            'subject_id': subject_id,
            'age': int(row['age']) if pd.notna(row.get('age')) else None,
            'sex': row['sex'] if pd.notna(row.get('sex')) else None,
            'language': language,
            'quiz_score': row.get('correct_quiz_questions'),
            'quiz_total': row.get('total_quiz_questions'),
        }

    def get_subjects(self) -> List[str]:
        """Return list of subject IDs."""
        return self._subject_list.copy()

    @property
    def modality(self) -> str:
        """Return data modality."""
        return 'fmri'

    @property
    def paradigm(self) -> str:
        """Return experimental paradigm."""
        return 'naturalistic'

    @property
    def tr(self) -> float:
        """Return repetition time in seconds."""
        return 2.0

    @property
    def languages(self) -> List[str]:
        """Return available languages."""
        return self.LANGUAGES

    def get_language_counts(self) -> Dict[str, int]:
        """Return number of subjects per language."""
        counts = {}
        for lang in self.LANGUAGES:
            counts[lang] = sum(1 for s in self._subject_list if f'-{lang}' in s)
        return counts
