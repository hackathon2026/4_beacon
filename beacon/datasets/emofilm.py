"""Emo-FilM dataset loader for BEACON.

Dataset: OpenNeuro ds004892
Paper: Horikawa et al. (2024) - Emo-FilM: A multi-corpus dataset for emotion annotation
Subjects: 30 (Female: 18, Male: 12)
Paradigm: Multi-film viewing (14 films across 4 sessions)
Annotation: 50 emotion variables from CPM (Component Process Model)
"""

import gzip
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from beacon.core.registry import Registry
from beacon.datasets.base import BaseDataset


# All 14 films in the dataset (excluding Rest)
ALL_FILMS = [
    'AfterTheRain', 'BetweenViewings', 'BigBuckBunny', 'Chatter',
    'FirstBite', 'LessonLearned', 'Payload', 'Sintel',
    'Spaceman', 'Superhero', 'TearsOfSteel', 'TheSecretNumber',
    'ToClaireFromSonny', 'YouAgain'
]

# CPM (Component Process Model) 6 domains with their 50 variables
EMOTION_DOMAINS = {
    'Appraisal': [
        'Standards', 'PleasantSelf', 'SocialNorms', 'PleasantOther',
        'GoalsOther', 'Controlled', 'Predictable', 'Suddenly', 'Agent', 'Urgency'
    ],
    'MotorExpression': [
        'Lips', 'Tears', 'Eyebrows', 'Smile', 'Frown'
    ],
    'Motivation': [
        'Stop', 'Undo', 'Repeat', 'Oppose', 'Attention',
        'Tackle', 'Command', 'Support', 'Move', 'Care'
    ],
    'Feeling': [
        'Bad', 'Good', 'Calm', 'Strong', 'IntenseEmotion'
    ],
    'Physiological': [
        'Alert', 'AtEase', 'Muscle', 'Heartrate', 'Throat', 'Stomach', 'Warm'
    ],
    'DiscreteEmotion': [
        'Anger', 'Guilt', 'WarmHeartedness', 'Disgust', 'Happiness',
        'Fear', 'Regard', 'Anxiety', 'Satisfaction', 'Pride',
        'Surprise', 'Love', 'Sad'
    ],
}

# All 50 emotion variables (ordered as in annotation files)
ALL_EMOTIONS = [
    'Standards', 'PleasantSelf', 'SocialNorms', 'PleasantOther', 'GoalsOther',
    'Controlled', 'Predictable', 'Suddenly', 'Agent', 'Urgency',
    'Lips', 'Tears', 'Eyebrows', 'Smile', 'Frown',
    'Stop', 'Undo', 'Repeat', 'Oppose', 'Attention',
    'Tackle', 'Command', 'Support', 'Move', 'Care',
    'Bad', 'Good', 'Calm', 'Strong', 'IntenseEmotion',
    'Alert', 'AtEase', 'Muscle', 'Heartrate', 'Throat', 'Stomach', 'Warm',
    'Anger', 'Guilt', 'WarmHeartedness', 'Disgust', 'Happiness',
    'Fear', 'Regard', 'Anxiety', 'Satisfaction', 'Pride',
    'Surprise', 'Love', 'Sad'
]

# Target emotions for benchmark (domain representatives)
BENCHMARK_EMOTIONS = ['PleasantSelf', 'Smile', 'Attention', 'Good', 'Alert', 'Happiness']


@Registry.register_dataset("emofilm")
class EmoFilMDataset(BaseDataset):
    """Emo-FilM multilingual emotion fMRI dataset.

    Args:
        data_dir: Path to Emo-FilM brain_data directory
        subjects: Optional list of subject IDs to load (default: all)
        films: Films to load ('all' or list of film names)
        space: fMRI space ('MNI' or 'orig', default: 'MNI')
        expand_films: If True, each (subject, film) pair becomes a separate sample.
                     Default: True (recommended for timeseries tasks)
    """

    TR = 1.3  # Repetition time in seconds
    N_SESSIONS = 4

    def __init__(
        self,
        data_dir: Union[Path, str],
        subjects: Optional[List[str]] = None,
        films: Union[str, List[str]] = 'all',
        space: str = 'MNI',
        expand_films: bool = True,
        **kwargs,
    ):
        super().__init__(data_dir, subjects, **kwargs)

        self.space = space
        self.expand_films = expand_films

        # Resolve films
        if films == 'all':
            self.films = ALL_FILMS.copy()
        elif isinstance(films, str):
            self.films = [films]
        else:
            self.films = list(films)

        # Validate films
        for film in self.films:
            if film not in ALL_FILMS:
                raise ValueError(f"Unknown film '{film}'. Available: {ALL_FILMS}")

        # Load participants metadata
        self._load_participants()

        # Filter subjects
        self._filter_subjects(subjects)

        # Build sample index
        self._sample_index = []  # List of (subject_id, session, film)
        self._build_sample_index()

        # Set metadata
        self._metadata = {
            'tr': self.TR,
            'dataset_name': 'Emo-FilM',
            'openneuro_id': 'ds004892',
            'space': space,
            'n_films': len(self.films),
            'n_subjects': len(self._subject_list),
            'expand_films': expand_films,
        }

        # Cache for annotations
        self._annotation_cache = {}

    def _load_participants(self) -> None:
        """Load participants.tsv file."""
        participants_file = self.data_dir / 'participants.tsv'
        if not participants_file.exists():
            raise FileNotFoundError(f"participants.tsv not found at {participants_file}")

        self._participants_df = pd.read_csv(participants_file, sep='\t')

    def _filter_subjects(self, subjects: Optional[List[str]]) -> None:
        """Filter subjects based on provided list."""
        # Start with all subjects from participants.tsv
        all_subjects = self._participants_df['participant_id'].tolist()

        # Filter by provided subject list
        if subjects:
            all_subjects = [s for s in all_subjects if s in subjects]

        # Verify derivatives exist for each subject
        deriv_path = self.data_dir / 'derivatives' / 'preprocessing'
        self._subject_list = []
        for subj in all_subjects:
            subj_path = deriv_path / subj
            if subj_path.exists():
                self._subject_list.append(subj)

        if len(self._subject_list) == 0:
            raise ValueError("No valid subjects found with derivatives")

    def _build_sample_index(self) -> None:
        """Build index mapping sample_idx -> (subject_id, session, film).

        Each subject has 4 sessions with multiple films per session.
        """
        deriv_path = self.data_dir / 'derivatives' / 'preprocessing'

        for subject_id in self._subject_list:
            for ses_num in range(1, self.N_SESSIONS + 1):
                ses_dir = deriv_path / subject_id / f'ses-{ses_num}' / 'func'
                if not ses_dir.exists():
                    continue

                # Find available films in this session
                for film in self.films:
                    # Look for MNI space file
                    pattern = f'{subject_id}_ses-{ses_num}_task-{film}_space-{self.space}_desc-ppres_bold.nii.gz'
                    fmri_file = ses_dir / pattern
                    if fmri_file.exists():
                        self._sample_index.append((subject_id, ses_num, film))

        if len(self._sample_index) == 0:
            raise ValueError("No valid (subject, session, film) tuples found")

    def __len__(self) -> int:
        """Return number of samples."""
        if self.expand_films:
            return len(self._sample_index)
        else:
            # One sample per subject (concatenate all films)
            return len(self._subject_list)

    def __getitem__(self, idx: int) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Get single sample's fMRI data and metadata.

        Args:
            idx: Sample index

        Returns:
            Tuple of (fmri_data, metadata)
            - fmri_data: numpy array of shape (T, X, Y, Z)
            - metadata: dict with age, sex, subject_id, film, session, etc.
        """
        if self.expand_films:
            subject_id, session, film = self._sample_index[idx]
            fmri_data = self._load_fmri(subject_id, session, film)
        else:
            subject_id = self._subject_list[idx]
            # Load and concatenate all films for this subject
            fmri_list = []
            for subj, ses, film in self._sample_index:
                if subj == subject_id:
                    fmri_list.append(self._load_fmri(subj, ses, film))
            fmri_data = np.concatenate(fmri_list, axis=0)
            session = 'all'
            film = 'all'

        # Get metadata from participants.tsv
        metadata = self._get_subject_metadata(subject_id)
        metadata['session'] = session
        metadata['film'] = film
        metadata['tr'] = self.TR

        if self.expand_films:
            metadata['sample_idx'] = idx

        return fmri_data, metadata

    def _load_fmri(self, subject_id: str, session: int, film: str) -> np.ndarray:
        """Load fMRI data for a specific subject/session/film.

        Returns:
            numpy array in (T, X, Y, Z) format
        """
        try:
            import nibabel as nib
        except ImportError:
            raise ImportError("nibabel is required. Install with: pip install nibabel")

        deriv_path = self.data_dir / 'derivatives' / 'preprocessing'
        fmri_file = (
            deriv_path / subject_id / f'ses-{session}' / 'func' /
            f'{subject_id}_ses-{session}_task-{film}_space-{self.space}_desc-ppres_bold.nii.gz'
        )

        if not fmri_file.exists():
            raise FileNotFoundError(f"fMRI file not found: {fmri_file}")

        img = nib.load(fmri_file)
        # Original shape: (X, Y, Z, T) -> transpose to (T, X, Y, Z)
        data = img.get_fdata().astype(np.float32).transpose(3, 0, 1, 2)

        return data

    def _get_subject_metadata(self, subject_id: str) -> Dict[str, Any]:
        """Get metadata for a subject from participants.tsv."""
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
        }

    def get_subjects(self) -> List[str]:
        """Return list of subject IDs."""
        return self._subject_list.copy()

    def get_sample_index(self) -> List[Tuple[str, int, str]]:
        """Return sample index for expand_films mode.

        Returns:
            List of (subject_id, session, film) tuples.
        """
        return self._sample_index.copy()

    def load_annotation(
        self,
        target: str,
        film: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Load emotion annotation data for a target variable.

        Args:
            target: Emotion variable name (e.g., 'Good', 'Happiness')
                   or 'all' for all 50 variables
            film: Specific film to load (default: all films)

        Returns:
            Dictionary with:
            - 'value': numpy array of annotation values
            - 'film': film name
            - 'columns': list of column names (if target='all')
            - 'sampling_frequency': 1.0 Hz
        """
        cache_key = (target, film)
        if cache_key in self._annotation_cache:
            return self._annotation_cache[cache_key]

        # Annotation directory
        ann_dir = self.data_dir.parent / 'annotations' / 'derivatives'

        if film is not None:
            films_to_load = [film]
        else:
            films_to_load = self.films

        all_values = []
        all_films = []

        for f in films_to_load:
            tsv_file = ann_dir / f'Annot_{f}_stim.tsv.gz'
            json_file = ann_dir / f'Annot_{f}_stim.json'

            if not tsv_file.exists():
                print(f"Warning: Annotation not found for {f}, skipping")
                continue

            # Load column names from JSON
            with open(json_file) as jf:
                ann_meta = json.load(jf)
            columns = ann_meta['Columns']

            # Load TSV data
            with gzip.open(tsv_file, 'rt') as tf:
                data = np.loadtxt(tf, delimiter='\t')

            if target == 'all':
                values = data
            else:
                if target not in columns:
                    raise ValueError(f"Unknown target '{target}'. Available: {columns}")
                col_idx = columns.index(target)
                values = data[:, col_idx]

            all_values.append(values)
            all_films.extend([f] * len(values))

        if target == 'all':
            result = {
                'value': np.vstack(all_values) if len(all_values) > 1 else all_values[0],
                'films': all_films,
                'columns': ALL_EMOTIONS,
                'sampling_frequency': 1.0,
                'type': 'emotion',
            }
        else:
            result = {
                'value': np.concatenate(all_values) if len(all_values) > 1 else all_values[0],
                'films': all_films,
                'target': target,
                'sampling_frequency': 1.0,
                'type': 'emotion',
            }

        self._annotation_cache[cache_key] = result
        return result

    def get_emotion_annotation(
        self,
        film: str,
        target: str,
        n_trs: Optional[int] = None,
        pre_rest_seconds: float = 94.0,
        return_indices: bool = False,
    ) -> Union[np.ndarray, Tuple[np.ndarray, int, int]]:
        """Get emotion annotation aligned to fMRI TRs.

        IMPORTANT: Emo-FilM fMRI includes pre/post rest periods that are NOT
        annotated. Based on events files analysis:
        - Pre-rest: ~94 seconds (72 TRs at TR=1.3s)
        - Film: variable duration (annotation length)
        - Post-rest: ~90 seconds

        This function aligns annotation to the film portion of the fMRI,
        accounting for the pre-rest offset.

        Args:
            film: Film name
            target: Emotion variable name
            n_trs: Number of TRs in fMRI (if None, return full annotation)
            pre_rest_seconds: Duration of pre-rest period in seconds (default: 94s)
            return_indices: If True, also return (start_tr, end_tr) indices

        Returns:
            If return_indices=False:
                Aligned annotation values for film TRs only, shape (n_film_trs,)
            If return_indices=True:
                Tuple of (aligned, start_tr, end_tr) where:
                - aligned: annotation values, shape (n_film_trs,)
                - start_tr: First TR with valid annotation
                - end_tr: Last TR with valid annotation (exclusive)
        """
        ann = self.load_annotation(target, film=film)
        values = ann['value']
        ann_duration = len(values)  # seconds (1Hz sampling)

        if n_trs is None:
            if return_indices:
                return values, 0, len(values)
            return values

        # Calculate TR indices for film period
        # Film starts after pre_rest_seconds
        start_tr = int(np.ceil(pre_rest_seconds / self.TR))
        film_end_seconds = pre_rest_seconds + ann_duration
        end_tr = min(n_trs, int(np.floor(film_end_seconds / self.TR)))

        # Number of TRs in film portion
        n_film_trs = end_tr - start_tr

        if n_film_trs <= 0:
            raise ValueError(
                f"No valid TRs for film {film}: n_trs={n_trs}, "
                f"pre_rest={pre_rest_seconds}s, ann_duration={ann_duration}s"
            )

        # fMRI time points relative to film start (annotation time 0)
        # TR `start_tr` corresponds to annotation time 0
        film_tr_times = np.arange(n_film_trs) * self.TR  # 0, 1.3, 2.6, ...

        # Annotation time points (1Hz)
        ann_times = np.arange(ann_duration)  # 0, 1, 2, ... seconds

        # Interpolate annotation to TR timepoints
        # np.interp handles boundary correctly (clips to edge values)
        if values.ndim == 1:
            aligned = np.interp(film_tr_times, ann_times, values)
        else:
            # Multi-target
            aligned = np.zeros((n_film_trs, values.shape[1]))
            for i in range(values.shape[1]):
                aligned[:, i] = np.interp(film_tr_times, ann_times, values[:, i])

        if return_indices:
            return aligned, start_tr, end_tr
        return aligned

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
        return self.TR

    def get_film_info(self) -> Dict[str, Dict]:
        """Return information about each film."""
        info = {}
        for film in ALL_FILMS:
            # Count samples for this film
            n_samples = sum(1 for _, _, f in self._sample_index if f == film)
            info[film] = {
                'n_samples': n_samples,
                'available': film in self.films,
            }
        return info

    def get_emotion_domains(self) -> Dict[str, List[str]]:
        """Return CPM emotion domains with their variables."""
        return EMOTION_DOMAINS.copy()

    @staticmethod
    def get_benchmark_emotions() -> List[str]:
        """Return domain-representative emotions for benchmark."""
        return BENCHMARK_EMOTIONS.copy()
