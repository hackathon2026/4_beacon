"""SONG dataset loader for BEACON.

Dataset: OpenNeuro ds004592
Paper: Song et al. (2023) eLife - Large-scale neural dynamics in a shared
       low-dimensional state space reflect cognitive and attentional dynamics.
Subjects: 27 (15F, 12M)
Paradigm: Multi-context (sitcom, documentary, gradCPT, rest)
TR: 1.0s
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from beacon.core.registry import Registry
from beacon.datasets.base import BaseDataset


@Registry.register_dataset("song")
class SONGDataset(BaseDataset):
    """SONG multi-context fMRI dataset.

    Args:
        data_dir: Path to ds004592 dataset root
        subjects: Optional list of subject IDs to load (default: all)
        runs: Which runs to load. Options:
            - 'all': All 7 runs concatenated
            - 'movie': sitcomep1, sitcomep2, documentary
            - 'cpt': gradCPTface, gradCPTscene
            - 'rest': rest1, rest2
            - List of run names (e.g., ['sitcomep1', 'documentary'])
            - Single run name (e.g., 'sitcomep1')
    """

    # Available runs
    ALL_RUNS = [
        'sitcomep1', 'sitcomep2', 'documentary',
        'gradCPTface', 'gradCPTscene',
        'rest1', 'rest2'
    ]

    # Run categories
    RUN_CATEGORIES = {
        'movie': ['sitcomep1', 'sitcomep2', 'documentary'],
        'cpt': ['gradCPTface', 'gradCPTscene'],
        'rest': ['rest1', 'rest2'],
    }

    # Runs with engagement annotations
    ENGAGEMENT_RUNS = ['sitcomep1', 'sitcomep2', 'documentary']

    # Runs with RTV annotations
    RTV_RUNS = ['gradCPTface', 'gradCPTscene']

    def __init__(
        self,
        data_dir: Union[Path, str],
        subjects: Optional[List[str]] = None,
        runs: Union[str, List[str]] = 'all',
        **kwargs,
    ):
        super().__init__(data_dir, subjects, **kwargs)

        self.runs = self._parse_runs(runs)

        # Load participants metadata
        self._load_participants()

        # Filter subjects
        self._filter_subjects(subjects)

        # Load annotations lazily
        self._annotations_cache: Dict[str, Any] = {}

        # Set metadata
        self._metadata = {
            'tr': 1.0,
            'dataset_name': 'SONG',
            'openneuro_id': 'ds004592',
            'space': 'MNI152NLin2009cAsym',
            'annotations': ['engagement', 'rtv', 'hmm_state', 'trait_scores'],
        }

    def _parse_runs(self, runs: Union[str, List[str]]) -> List[str]:
        """Parse run specification into list of run names."""
        if isinstance(runs, str):
            if runs == 'all':
                return self.ALL_RUNS.copy()
            elif runs in self.RUN_CATEGORIES:
                return self.RUN_CATEGORIES[runs].copy()
            elif runs in self.ALL_RUNS:
                return [runs]
            else:
                raise ValueError(f"Unknown run: {runs}. Must be one of {self.ALL_RUNS}")
        elif isinstance(runs, list):
            for r in runs:
                if r not in self.ALL_RUNS:
                    raise ValueError(f"Unknown run: {r}. Must be one of {self.ALL_RUNS}")
            return runs
        else:
            raise ValueError(f"Invalid runs type: {type(runs)}")

    def _load_participants(self) -> None:
        """Load participants.tsv file."""
        participants_file = self.data_dir / 'participants.tsv'
        if not participants_file.exists():
            raise FileNotFoundError(f"participants.tsv not found at {participants_file}")

        self._participants_df = pd.read_csv(participants_file, sep='\t')

    def _filter_subjects(self, subjects: Optional[List[str]]) -> None:
        """Filter subjects based on provided list and available runs."""
        all_subjects = self._participants_df['participant_id'].tolist()

        if subjects:
            all_subjects = [s for s in all_subjects if s in subjects]

        # Verify derivatives exist AND all required runs are available
        self._subject_list = []
        self._excluded_subjects = []

        for subj in all_subjects:
            subj_dir = self.data_dir / 'derivatives' / subj
            # Check for session-based structure (ses-01/func, ses-02/func)
            ses_dirs = list(subj_dir.glob('ses-*/func'))
            # Or direct func directory
            direct_func = subj_dir / 'func'

            if not (ses_dirs or direct_func.exists()):
                continue

            # Check if all required runs exist
            missing_runs = []
            search_dirs = ses_dirs if ses_dirs else [direct_func]

            for run_name in self.runs:
                found = False
                for ses_dir in search_dirs:
                    pattern = f'{subj}_*task-{run_name}_*_desc-preproc_bold.nii.gz'
                    if list(ses_dir.glob(pattern)):
                        found = True
                        break
                if not found:
                    missing_runs.append(run_name)

            if missing_runs:
                self._excluded_subjects.append((subj, missing_runs))
            else:
                self._subject_list.append(subj)

        # Warn about excluded subjects
        if self._excluded_subjects:
            import warnings
            for subj, missing in self._excluded_subjects:
                warnings.warn(f"Excluding {subj}: missing runs {missing}")

        if len(self._subject_list) == 0:
            raise ValueError("No valid subjects found with all required runs")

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
            - metadata: dict with age, sex, subject_id, run info, etc.
        """
        subject_id = self._subject_list[idx]

        # Load fMRI data
        fmri_data, run_info = self._load_fmri(subject_id)

        # Get metadata
        metadata = self._get_subject_metadata(subject_id)
        metadata.update(run_info)

        return fmri_data, metadata

    def _load_fmri(self, subject_id: str) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Load fMRI data for a subject."""
        try:
            import nibabel as nib
        except ImportError:
            raise ImportError("nibabel is required. Install with: pip install nibabel")

        func_dir = self.data_dir / 'derivatives' / subject_id

        # Check both session structures
        ses_dirs = list(func_dir.glob('ses-*/func'))
        if not ses_dirs:
            ses_dirs = [func_dir / 'func']

        data_list = []
        run_lengths = {}

        for run_name in self.runs:
            found = False
            for ses_dir in ses_dirs:
                pattern = f'{subject_id}_*task-{run_name}_*_desc-preproc_bold.nii.gz'
                matches = list(ses_dir.glob(pattern))
                if matches:
                    img = nib.load(matches[0])
                    # (X, Y, Z, T) -> (T, X, Y, Z), convert to float16 to save memory (1/4 of float64)
                    data = img.get_fdata().astype(np.float16).transpose(3, 0, 1, 2)
                    data_list.append(data)
                    run_lengths[run_name] = data.shape[0]
                    found = True
                    break

            if not found:
                raise FileNotFoundError(f"Run {run_name} not found for {subject_id}")

        # Concatenate runs
        if len(data_list) == 1:
            fmri_data = data_list[0]
        else:
            fmri_data = np.concatenate(data_list, axis=0)

        run_info = {
            'tr': 1.0,
            'runs_loaded': self.runs,
            'run_lengths': run_lengths,
            'run': self.runs[0] if len(self.runs) == 1 else 'multiple',
        }

        return fmri_data, run_info

    def _get_subject_metadata(self, subject_id: str) -> Dict[str, Any]:
        """Get metadata for a subject."""
        row = self._participants_df[
            self._participants_df['participant_id'] == subject_id
        ]

        if len(row) == 0:
            return {'subject_id': subject_id}

        row = row.iloc[0]

        return {
            'subject_id': subject_id,
            'age': int(row['age']) if pd.notna(row.get('age')) else None,
            'sex': row['sex'] if pd.notna(row.get('sex')) else None,
            'handedness': row['handedness'] if pd.notna(row.get('handedness')) else None,
        }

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
        return 1.0

    # ========== Annotation Loaders ==========

    def load_annotation(self, target: str, **kwargs) -> Dict[str, Any]:
        """Load annotation data for a target.

        Args:
            target: One of 'engagement', 'rtv', 'hmm_state', 'wm', 'trait_engagement'
            **kwargs:
                - run: Run name (required for engagement, rtv, hmm_state)
                - hrf_convolved: Use HRF-convolved version (default: True)

        Returns:
            Dictionary with annotation data
        """
        run = kwargs.get('run', self.runs[0] if len(self.runs) == 1 else None)
        hrf_convolved = kwargs.get('hrf_convolved', True)

        if target == 'engagement':
            if run is None:
                raise ValueError("run is required for engagement target")
            data = self.load_engagement(run, hrf_convolved)
            return {
                'data': data,  # (N_subjects, T)
                'run': run,
                'type': 'timeseries',
                'hrf_convolved': hrf_convolved,
            }
        elif target == 'rtv':
            if run is None:
                raise ValueError("run is required for rtv target")
            data = self.load_rtv(run, hrf_convolved)
            return {
                'data': data,
                'run': run,
                'type': 'timeseries',
                'hrf_convolved': hrf_convolved,
            }
        elif target == 'hmm_state':
            states = self.load_hmm_states(run)
            return {
                'data': states,  # Dict[run, array]
                'type': 'timeseries_classification',
            }
        elif target == 'wm':
            traits = self.load_trait_scores()
            return {
                'data': traits['wm_k'].values,
                'subject_ids': traits['subject_id'].tolist(),
                'type': 'scalar',
            }
        elif target == 'trait_engagement':
            traits = self.load_trait_scores()
            run_col = kwargs.get('run_col', 'engagement_sitcomep1')
            return {
                'data': traits[run_col].values,
                'subject_ids': traits['subject_id'].tolist(),
                'type': 'scalar',
            }
        else:
            available = {'engagement', 'rtv', 'hmm_state', 'wm', 'trait_engagement'}
            raise ValueError(f"Unknown target '{target}'. Available: {available}")

    def load_engagement(
        self,
        run: str,
        hrf_convolved: bool = True
    ) -> np.ndarray:
        """Load engagement ratings for a run.

        Args:
            run: Run name (sitcomep1, sitcomep2, documentary)
            hrf_convolved: Whether to return HRF-convolved version

        Returns:
            np.ndarray of shape (T, N_subjects) or (N_subjects, T)
        """
        if run not in self.ENGAGEMENT_RUNS:
            raise ValueError(f"No engagement data for run {run}. "
                           f"Available: {self.ENGAGEMENT_RUNS}")

        cache_key = f'engagement_{run}'
        if cache_key not in self._annotations_cache:
            try:
                import scipy.io as sio
            except ImportError:
                raise ImportError("scipy is required for .mat files")

            mat_file = self.data_dir / 'neuraldynamics' / 'behavior' / f'{run}_beh.mat'
            self._annotations_cache[cache_key] = sio.loadmat(mat_file)

        data = self._annotations_cache[cache_key]
        key = 'engagement_conv' if hrf_convolved else 'engagement'

        # Return in (N_subjects, T) format
        return data[key].T

    def load_rtv(
        self,
        run: str,
        hrf_convolved: bool = True
    ) -> np.ndarray:
        """Load response time variability for a run.

        Args:
            run: Run name (gradCPTface, gradCPTscene)
            hrf_convolved: Whether to return HRF-convolved version

        Returns:
            np.ndarray of shape (N_subjects, T)
        """
        if run not in self.RTV_RUNS:
            raise ValueError(f"No RTV data for run {run}. Available: {self.RTV_RUNS}")

        cache_key = f'rtv_{run}'
        if cache_key not in self._annotations_cache:
            try:
                import scipy.io as sio
            except ImportError:
                raise ImportError("scipy is required for .mat files")

            mat_file = self.data_dir / 'neuraldynamics' / 'behavior' / f'{run}_beh.mat'
            self._annotations_cache[cache_key] = sio.loadmat(mat_file)

        data = self._annotations_cache[cache_key]
        key = 'rtvariability_conv' if hrf_convolved else 'rtvariability'

        # Return in (N_subjects, T) format
        return data[key].T

    def load_hmm_states(self, run: Optional[str] = None) -> Dict[str, np.ndarray]:
        """Load HMM decoded states.

        Args:
            run: Optional run name. If None, returns all runs.

        Returns:
            Dict mapping run names to state arrays of shape (N_subjects, T)
        """
        cache_key = 'hmm_states'
        if cache_key not in self._annotations_cache:
            try:
                import scipy.io as sio
            except ImportError:
                raise ImportError("scipy is required for .mat files")

            mat_file = self.data_dir / 'neuraldynamics' / 'fmri' / 'hmmoutput.mat'
            data = sio.loadmat(mat_file)

            # Extract per-run state sequences
            states = {}
            for r in self.ALL_RUNS:
                if r in data:
                    states[r] = data[r]  # Already (N_subjects, T)

            self._annotations_cache[cache_key] = states

        states = self._annotations_cache[cache_key]

        if run:
            if run not in states:
                raise ValueError(f"No HMM states for run {run}")
            return {run: states[run]}

        return states

    def load_trait_scores(self) -> pd.DataFrame:
        """Load trait scores (working memory, overall engagement).

        Returns:
            DataFrame with columns:
            - subject_id
            - sex, handedness
            - engagement_sitcomep1, engagement_sitcomep2, engagement_documentary
            - wm_pm, wm_sd, wm_k
        """
        cache_key = 'trait_scores'
        if cache_key not in self._annotations_cache:
            csv_file = self.data_dir / 'neuraldynamics' / 'behavior' / 'traitscores.csv'
            df = pd.read_csv(csv_file)

            # Rename columns for clarity
            df = df.rename(columns={
                'ID': 'subject_id',
                'Sex': 'sex',
                'Handedness': 'handedness',
                'Overall engagement: sitcom episode 1': 'engagement_sitcomep1',
                'Overall engagement: sitcom episode 2': 'engagement_sitcomep2',
                'Overall engagement: Documentary': 'engagement_documentary',
                'Working memory (Pm)': 'wm_pm',
                'Working memory (SD)': 'wm_sd',
                'Working memory (K = Pm*setsize)': 'wm_k',
            })

            self._annotations_cache[cache_key] = df

        return self._annotations_cache[cache_key].copy()

    def get_context_labels(self) -> Dict[str, Dict[str, int]]:
        """Get context classification labels.

        Returns:
            Dict with:
            - 'context_7': 7-way labels (sitcomep1=0, ..., rest2=6)
            - 'context_3': 3-way labels (movie=0, cpt=1, rest=2)
            - 'sitcom_ep': Episode labels (ep1=0, ep2=1)
        """
        context_7 = {run: i for i, run in enumerate(self.ALL_RUNS)}

        context_3 = {}
        for run in self.RUN_CATEGORIES['movie']:
            context_3[run] = 0  # movie
        for run in self.RUN_CATEGORIES['cpt']:
            context_3[run] = 1  # cpt
        for run in self.RUN_CATEGORIES['rest']:
            context_3[run] = 2  # rest

        sitcom_ep = {'sitcomep1': 0, 'sitcomep2': 1}

        return {
            'context_7': context_7,
            'context_3': context_3,
            'sitcom_ep': sitcom_ep,
        }
