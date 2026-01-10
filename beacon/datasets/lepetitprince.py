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
        expand_runs: If True, each (subject, run) pair becomes a separate sample.
                    Useful for scalar tasks to increase effective sample size.
                    Default: False (one sample per subject)
    """

    # Language prefixes in subject IDs
    LANGUAGES = ['CN', 'EN', 'FR']

    def __init__(
        self,
        data_dir: Union[Path, str],
        subjects: Optional[List[str]] = None,
        language: Optional[str] = None,
        run: Union[str, int] = 'first',
        expand_runs: bool = False,
        **kwargs,
    ):
        super().__init__(data_dir, subjects, **kwargs)

        self.language = language
        self.run_option = run
        self.expand_runs = expand_runs

        # Load participants metadata
        self._load_participants()

        # Filter subjects
        self._filter_subjects(subjects, language)

        # Build sample index for expand_runs mode
        self._sample_index = []  # List of (subject_id, run_number)
        if self.expand_runs:
            self._build_sample_index()

        # Set metadata
        self._metadata = {
            'tr': 2.0,
            'dataset_name': 'Le Petit Prince',
            'openneuro_id': 'ds003643',
            'space': 'MNIColin27',
            'expand_runs': expand_runs,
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

    def _build_sample_index(self) -> None:
        """Build index mapping sample_idx -> (subject_id, run_number).

        Called when expand_runs=True to enumerate all (subject, run) pairs.
        """
        import re
        self._sample_index = []

        for subject_id in self._subject_list:
            func_dir = self.data_dir / 'derivatives' / subject_id / 'func'
            run_files = sorted(func_dir.glob(f'{subject_id}_task-*_run-*_space-*_desc-preproc_bold.nii.gz'))

            for f in run_files:
                match = re.search(r'run-(\d+)', f.name)
                if match:
                    run_num = int(match.group(1))
                    self._sample_index.append((subject_id, run_num))

        if len(self._sample_index) == 0:
            raise ValueError("No valid (subject, run) pairs found")

    def __len__(self) -> int:
        """Return number of samples.

        If expand_runs=True, returns total (subject, run) pairs.
        Otherwise, returns number of subjects.
        """
        if self.expand_runs:
            return len(self._sample_index)
        return len(self._subject_list)

    def __getitem__(self, idx: int) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Get single sample's fMRI data and metadata.

        Args:
            idx: Sample index

        Returns:
            Tuple of (fmri_data, metadata)
            - fmri_data: numpy array of shape (T, X, Y, Z)
            - metadata: dict with age, sex, subject_id, run/section info, etc.

        Note:
            If expand_runs=True, each (subject, run) pair is a separate sample.
            Otherwise, each subject is a sample (using run_option setting).
        """
        if self.expand_runs:
            # expand_runs mode: idx maps to (subject_id, run_number)
            subject_id, run_number = self._sample_index[idx]
            # Temporarily override run_option for this specific run
            original_run_option = self.run_option
            self.run_option = run_number
            fmri_data, run_info = self._load_fmri(subject_id)
            self.run_option = original_run_option
        else:
            # Normal mode: idx maps to subject
            subject_id = self._subject_list[idx]
            fmri_data, run_info = self._load_fmri(subject_id)

        # Get metadata from participants.tsv
        metadata = self._get_subject_metadata(subject_id)

        # Add run/section info to metadata (for TimeseriesTask alignment)
        metadata.update(run_info)

        # Add sample_idx for tracking in expand_runs mode
        if self.expand_runs:
            metadata['sample_idx'] = idx

        return fmri_data, metadata

    def _load_fmri(self, subject_id: str) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Load fMRI data for a subject.

        Returns:
            Tuple of (data, run_info):
            - data: numpy array in (T, X, Y, Z) format
            - run_info: dict with 'section', 'run', 'tr', 'runs_loaded' info

        Note on run-section mapping:
            Different languages use different run numbering:
            - EN: runs 15-23 → sections 1-9
            - CN: runs 04-12 → sections 1-9
            - FR: runs 01-09 → sections 1-9
            Section is the 1-indexed position within each language's run sequence.
        """
        try:
            import nibabel as nib
        except ImportError:
            raise ImportError("nibabel is required. Install with: pip install nibabel")

        import re
        func_dir = self.data_dir / 'derivatives' / subject_id / 'func'

        # Get available runs (sorted by run number)
        run_files = sorted(func_dir.glob(f'{subject_id}_task-*_run-*_space-*_desc-preproc_bold.nii.gz'))

        if len(run_files) == 0:
            raise FileNotFoundError(f"No fMRI files found for {subject_id}")

        # Build run number to section mapping (section = 1-indexed position)
        # This handles the different run numbering per language
        all_runs = []
        for f in run_files:
            match = re.search(r'run-(\d+)', f.name)
            if match:
                all_runs.append(int(match.group(1)))
        all_runs_sorted = sorted(all_runs)
        run_to_section = {run: idx + 1 for idx, run in enumerate(all_runs_sorted)}

        # Select runs based on option
        if self.run_option == 'first':
            files_to_load = [run_files[0]]
        elif self.run_option == 'all':
            files_to_load = run_files
        elif isinstance(self.run_option, int):
            # run_option can be either:
            # 1) Actual run number (e.g., 15 for EN)
            # 2) Section number (1-9) which we map to actual run
            target_run = self.run_option
            # Check if it's a section number (1-9) that needs mapping
            if 1 <= self.run_option <= 9 and self.run_option not in all_runs:
                # It's a section number, convert to actual run
                if self.run_option <= len(all_runs_sorted):
                    target_run = all_runs_sorted[self.run_option - 1]
                else:
                    raise ValueError(f"Section {self.run_option} not found for {subject_id}")
            target = [f for f in run_files if f'run-{target_run:02d}' in f.name]
            if not target:
                raise ValueError(f"Run {target_run} not found for {subject_id}")
            files_to_load = target
        else:
            raise ValueError(f"Invalid run option: {self.run_option}")

        # Extract run numbers from files to load
        runs_loaded = []
        for f in files_to_load:
            match = re.search(r'run-(\d+)', f.name)
            if match:
                runs_loaded.append(int(match.group(1)))

        # Load and concatenate
        data_list = []
        for f in files_to_load:
            img = nib.load(f)
            # Original shape: (X, Y, Z, T) -> transpose to (T, X, Y, Z)
            data = img.get_fdata().astype(np.float16).transpose(3, 0, 1, 2)
            data_list.append(data)

        if len(data_list) == 1:
            fmri_data = data_list[0]
        else:
            fmri_data = np.concatenate(data_list, axis=0)

        # Build run info for TimeseriesTask
        # 'section' corresponds to the story section (1-9), used for prosody alignment
        sections_loaded = [run_to_section[r] for r in runs_loaded]

        run_info = {
            'tr': 2.0,  # Le Petit Prince uses TR=2.0s
            'runs_loaded': runs_loaded,
            'sections_loaded': sections_loaded,
            'section': sections_loaded[0] if len(sections_loaded) == 1 else None,
            'run': runs_loaded[0] if len(runs_loaded) == 1 else 'all',
        }

        return fmri_data, run_info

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

        # Calculate quiz score as percentage (correct / total * 100)
        correct = row.get('correct_quiz_questions')
        total = row.get('total_quiz_questions')
        if pd.notna(correct) and pd.notna(total) and total > 0:
            quiz_score = float(correct) / float(total) * 100.0
        else:
            quiz_score = None

        return {
            'subject_id': subject_id,
            'age': int(row['age']) if pd.notna(row.get('age')) else None,
            'sex': row['sex'] if pd.notna(row.get('sex')) else None,
            'language': language,
            'quiz_score': quiz_score,  # Percentage (0-100)
            'quiz_correct': correct,   # Raw count
            'quiz_total': total,       # Total questions
        }

    def get_subjects(self) -> List[str]:
        """Return list of subject IDs."""
        return self._subject_list.copy()

    def get_sample_index(self) -> List[Tuple[str, int]]:
        """Return sample index for expand_runs mode.

        Returns:
            List of (subject_id, run_number) tuples.
            Empty list if expand_runs=False.
        """
        return self._sample_index.copy()

    def get_n_runs_per_subject(self) -> Dict[str, int]:
        """Return number of runs per subject.

        Useful for understanding data distribution in expand_runs mode.
        """
        import re
        counts = {}
        for subject_id in self._subject_list:
            func_dir = self.data_dir / 'derivatives' / subject_id / 'func'
            run_files = list(func_dir.glob(f'{subject_id}_task-*_run-*_space-*_desc-preproc_bold.nii.gz'))
            counts[subject_id] = len(run_files)
        return counts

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

    def load_annotation(self, target: str, **kwargs) -> Dict[str, Any]:
        """Load annotation data for a target.

        Args:
            target: One of 'f0', 'intensity', 'logfreq', 'top_down',
                   'bottom_up', 'left_corner', 'glove', 'bert'
            **kwargs: Additional arguments

        Returns:
            Dictionary with annotation data
        """
        prosody_targets = {'f0', 'intensity'}
        linguistic_targets = {'logfreq'}
        syntactic_targets = {'top_down', 'bottom_up', 'left_corner'}
        embedding_targets = {'glove', 'bert'}

        lang = self.language or 'EN'
        annotation_dir = self.data_dir / 'annotation' / lang

        if target in prosody_targets:
            return self._load_prosody(annotation_dir, target, lang)
        elif target in linguistic_targets or target in syntactic_targets:
            return self._load_word_info(annotation_dir, target, lang)
        elif target in embedding_targets:
            return self._load_embedding(annotation_dir, target, lang)
        else:
            available = prosody_targets | linguistic_targets | syntactic_targets | embedding_targets
            raise ValueError(f"Unknown target '{target}'. Available: {available}")

    def _load_prosody(self, annotation_dir: Path, target: str, lang: str) -> Dict[str, Any]:
        """Load prosody.csv file."""
        prosody_file = annotation_dir / f'lpp{lang}_prosody.csv'
        if not prosody_file.exists():
            raise FileNotFoundError(f"Prosody file not found: {prosody_file}")

        df = pd.read_csv(prosody_file)
        return {
            'time': df['time'].values,
            'value': df[target].values,
            'section': df['section'].values,
            'resolution': 0.01,  # 10ms
            'type': 'prosody',
        }

    def _load_word_info(self, annotation_dir: Path, target: str, lang: str) -> Dict[str, Any]:
        """Load word_information.csv file."""
        word_file = annotation_dir / f'lpp{lang}_word_information.csv'
        if not word_file.exists():
            raise FileNotFoundError(f"Word info file not found: {word_file}")

        df = pd.read_csv(word_file)
        return {
            'time': df['onset'].values,
            'offset': df['offset'].values,
            'value': df[target].values,
            'section': df['section'].values,
            'resolution': 'word',
            'type': 'linguistic',
        }

    def _load_embedding(self, annotation_dir: Path, target: str, lang: str) -> Dict[str, Any]:
        """Load embedding data (lazy loader)."""
        return {
            'annotation_dir': annotation_dir,
            'language': lang,
            'target': target,
            'type': 'embedding',
        }
