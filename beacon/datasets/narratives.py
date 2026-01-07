"""Narratives dataset loader for BEACON.

Dataset: OpenNeuro ds002345
Paper: Nastase et al. (2021) Nature Scientific Data - The Narratives fMRI dataset
       for evaluating models of naturalistic language comprehension.
Subjects: 345
Scans: 809 (preprocessed)
Stories: 27 audio stories
TR: Varies by story (1.5-2.0s)
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from beacon.core.registry import Registry
from beacon.datasets.base import BaseDataset


@Registry.register_dataset("narratives")
class NarrativesDataset(BaseDataset):
    """Narratives fMRI dataset with 27 audio stories.

    This dataset uses SCAN-level indexing, not subject-level.
    Each item is a single scan (subject × story combination).

    Args:
        data_dir: Path to ds002345 dataset root
        stories: Which stories to load. Options:
            - 'all': All available stories
            - List of story names (e.g., ['pieman', 'tunnel'])
            - Single story name (e.g., 'pieman')
        subjects: Optional list of subject IDs to filter
    """

    # All story names in the dataset
    ALL_STORIES = [
        'pieman', 'tunnel', 'lucy', 'prettymouth', 'milkyway',
        'slumlordreach', 'notthefallintact', 'notthefalllongscram',
        'notthefallshortscram', 'schema', 'shapessocial', 'shapesphysical',
        'bronx', 'black', 'forgot', 'piemanpni', '21styear',
        'merlin', 'sherlock', 'bigbang', 'friends', 'himym',
        'milkywayoriginal', 'milkywaysynonyms', 'milkywayvodka'
    ]

    # TR values by story (seconds)
    STORY_TR = {
        'pieman': 1.5, 'tunnel': 1.5, 'lucy': 1.5, 'prettymouth': 1.5,
        'milkyway': 1.5, 'slumlordreach': 1.5,
        'notthefallintact': 1.5, 'notthefalllongscram': 1.5,
        'notthefallshortscram': 1.5, 'schema': 1.5,
        'shapessocial': 1.5, 'shapesphysical': 1.5,
        'bronx': 1.5, 'black': 1.5, 'forgot': 1.5,
        'piemanpni': 1.5, '21styear': 1.5,
        'merlin': 1.5, 'sherlock': 1.5,
        'bigbang': 2.0, 'friends': 2.0, 'himym': 2.0,
        'milkywayoriginal': 2.0, 'milkywaysynonyms': 2.0, 'milkywayvodka': 2.0,
    }

    def __init__(
        self,
        data_dir: Union[Path, str],
        stories: Union[str, List[str]] = 'all',
        subjects: Optional[List[str]] = None,
        **kwargs,
    ):
        super().__init__(data_dir, subjects, **kwargs)

        self.requested_stories = self._parse_stories(stories)

        # Load participants metadata
        self._load_participants()

        # Discover all scans
        self._discover_scans(subjects)

        # Set metadata
        self._metadata = {
            'dataset_name': 'Narratives',
            'openneuro_id': 'ds002345',
            'space': 'MNI152NLin2009cAsym',
            'n_stories': len(self.requested_stories),
            'annotations': ['story', 'events'],
        }

    def _parse_stories(self, stories: Union[str, List[str]]) -> List[str]:
        """Parse story specification into list of story names."""
        if isinstance(stories, str):
            if stories == 'all':
                return self.ALL_STORIES.copy()
            elif stories in self.ALL_STORIES:
                return [stories]
            else:
                raise ValueError(f"Unknown story: {stories}")
        elif isinstance(stories, list):
            for s in stories:
                if s not in self.ALL_STORIES:
                    raise ValueError(f"Unknown story: {s}. Must be one of {self.ALL_STORIES}")
            return stories
        else:
            raise ValueError(f"Invalid stories type: {type(stories)}")

    def _load_participants(self) -> None:
        """Load participants.tsv with comma-separated value handling."""
        participants_file = self.data_dir / 'participants.tsv'
        if not participants_file.exists():
            raise FileNotFoundError(f"participants.tsv not found at {participants_file}")

        self._participants_df = pd.read_csv(participants_file, sep='\t')

        # Parse comma-separated values into lists
        self._participant_sessions = {}
        for _, row in self._participants_df.iterrows():
            subj_id = row['participant_id']
            tasks = str(row['task']).split(',') if pd.notna(row['task']) else []
            ages = str(row['age']).split(',') if pd.notna(row['age']) else []
            sexes = str(row['sex']).split(',') if pd.notna(row['sex']) else []

            sessions = []
            for i, task in enumerate(tasks):
                task = task.strip()
                age = ages[i].strip() if i < len(ages) else 'n/a'
                sex = sexes[i].strip() if i < len(sexes) else 'n/a'

                # Convert age to int if possible
                try:
                    age = int(float(age)) if age != 'n/a' else None
                except ValueError:
                    age = None

                # Normalize sex
                sex = sex.upper() if sex and sex != 'n/a' else None

                sessions.append({
                    'task': task,
                    'age': age,
                    'sex': sex,
                })

            self._participant_sessions[subj_id] = sessions

    def _discover_scans(self, subject_filter: Optional[List[str]] = None) -> None:
        """Discover all preprocessed scans.

        Each scan is (subject_id, story, run_number, file_path).
        """
        self._scans = []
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

            func_dir = subj_dir / 'func'
            if not func_dir.exists():
                continue

            # Find preprocessed bold files
            bold_files = list(func_dir.glob('*_res-2_desc-preproc_bold.nii.gz'))

            for bold_file in bold_files:
                # Parse filename: sub-XXX_task-STORY_run-N_space-..._desc-preproc_bold.nii.gz
                fname = bold_file.name
                parts = fname.split('_')

                story = None
                run_num = 1

                for part in parts:
                    if part.startswith('task-'):
                        story = part.replace('task-', '')
                    elif part.startswith('run-'):
                        run_num = int(part.replace('run-', ''))

                if story is None:
                    continue

                # Filter by requested stories
                if story not in self.requested_stories:
                    continue

                self._scans.append({
                    'subject_id': subj_id,
                    'story': story,
                    'run': run_num,
                    'file_path': bold_file,
                })

        if len(self._scans) == 0:
            raise ValueError("No valid scans found")

        # Build subject list
        self._subject_list = sorted(set(s['subject_id'] for s in self._scans))

    def __len__(self) -> int:
        """Return number of scans (not subjects)."""
        return len(self._scans)

    def __getitem__(self, idx: int) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Get single scan's fMRI data and metadata.

        Args:
            idx: Scan index

        Returns:
            Tuple of (fmri_data, metadata)
            - fmri_data: numpy array of shape (T, X, Y, Z)
            - metadata: dict with subject_id, story, age, sex, etc.
        """
        scan_info = self._scans[idx]
        subject_id = scan_info['subject_id']
        story = scan_info['story']

        # Load fMRI data
        fmri_data = self._load_fmri(scan_info['file_path'])

        # Get metadata
        metadata = self._get_scan_metadata(subject_id, story)
        metadata.update({
            'run': scan_info['run'],
            'file_path': str(scan_info['file_path']),
        })

        return fmri_data, metadata

    def _load_fmri(self, file_path: Path) -> np.ndarray:
        """Load fMRI data from NIfTI file."""
        try:
            import nibabel as nib
        except ImportError:
            raise ImportError("nibabel is required. Install with: pip install nibabel")

        img = nib.load(file_path)
        # (X, Y, Z, T) -> (T, X, Y, Z)
        data = img.get_fdata().astype(np.float16).transpose(3, 0, 1, 2)
        return data

    def _get_scan_metadata(self, subject_id: str, story: str) -> Dict[str, Any]:
        """Get metadata for a scan."""
        metadata = {
            'subject_id': subject_id,
            'story': story,
            'tr': self.STORY_TR.get(story, 1.5),
        }

        # Find matching session in participant data
        sessions = self._participant_sessions.get(subject_id, [])
        for sess in sessions:
            if sess['task'] == story:
                metadata['age'] = sess['age']
                metadata['sex'] = sess['sex']
                break
        else:
            # No matching session found - use first available
            if sessions:
                metadata['age'] = sessions[0]['age']
                metadata['sex'] = sessions[0]['sex']
            else:
                metadata['age'] = None
                metadata['sex'] = None

        return metadata

    def get_subjects(self) -> List[str]:
        """Return list of unique subject IDs."""
        return self._subject_list.copy()

    def get_scans(self) -> List[Dict[str, Any]]:
        """Return list of all scan info dicts."""
        return [s.copy() for s in self._scans]

    def get_scans_by_story(self, story: str) -> List[Dict[str, Any]]:
        """Return scans for a specific story."""
        return [s.copy() for s in self._scans if s['story'] == story]

    def get_scans_by_subject(self, subject_id: str) -> List[Dict[str, Any]]:
        """Return scans for a specific subject."""
        return [s.copy() for s in self._scans if s['subject_id'] == subject_id]

    @property
    def modality(self) -> str:
        return 'fmri'

    @property
    def paradigm(self) -> str:
        return 'naturalistic'

    @property
    def tr(self) -> float:
        # Return most common TR
        return 1.5

    @property
    def n_scans(self) -> int:
        """Number of scans."""
        return len(self._scans)

    @property
    def n_subjects(self) -> int:
        """Number of unique subjects."""
        return len(self._subject_list)

    @property
    def stories(self) -> List[str]:
        """List of unique stories in loaded scans."""
        return sorted(set(s['story'] for s in self._scans))

    # ========== Annotation Loaders ==========

    def load_annotation(self, target: str, **kwargs) -> Dict[str, Any]:
        """Load annotation data.

        Args:
            target: One of 'story', 'sex', 'age'

        Returns:
            Dictionary with annotation data
        """
        if target == 'story':
            # Story classification (Level 2)
            labels = [s['story'] for s in self._scans]
            unique_stories = sorted(set(labels))
            label_map = {s: i for i, s in enumerate(unique_stories)}
            y = np.array([label_map[s] for s in labels])

            return {
                'data': y,
                'label_map': label_map,
                'type': 'classification',
                'n_classes': len(unique_stories),
            }

        elif target == 'sex':
            # Sex classification (Level 1)
            sexes = []
            for scan in self._scans:
                meta = self._get_scan_metadata(scan['subject_id'], scan['story'])
                sexes.append(meta.get('sex'))

            # Map to binary
            label_map = {'M': 0, 'F': 1}
            y = np.array([label_map.get(s, -1) for s in sexes])

            # Filter valid
            valid_mask = y >= 0
            return {
                'data': y,
                'valid_mask': valid_mask,
                'label_map': label_map,
                'type': 'classification',
                'n_classes': 2,
            }

        elif target == 'age':
            # Age regression (Level 1)
            ages = []
            for scan in self._scans:
                meta = self._get_scan_metadata(scan['subject_id'], scan['story'])
                ages.append(meta.get('age'))

            y = np.array([a if a is not None else np.nan for a in ages], dtype=float)
            valid_mask = ~np.isnan(y)

            return {
                'data': y,
                'valid_mask': valid_mask,
                'type': 'regression',
            }

        elif target in ['f0', 'intensity', 'prosody']:
            # Prosody timeseries (Level 4)
            # Returns dict mapping story -> aligned prosody array
            return self.load_prosody(target, **kwargs)

        else:
            available = {'story', 'sex', 'age', 'f0', 'intensity', 'prosody'}
            raise ValueError(f"Unknown target '{target}'. Available: {available}")

    def load_prosody(
        self,
        target: str = 'f0',
        tr: Optional[float] = None,
        downsample_method: str = 'mean'
    ) -> Dict[str, Any]:
        """Load prosody annotations aligned to TR.

        Args:
            target: 'f0', 'intensity', or 'prosody' (both)
            tr: TR in seconds (default: use story-specific TR)
            downsample_method: 'mean', 'max', or 'median'

        Returns:
            Dictionary with prosody data per story
        """
        annotation_dir = self.data_dir / 'annotation'

        prosody_data = {}
        for story in self.stories:
            prosody_file = annotation_dir / f'{story}_prosody.csv'
            if not prosody_file.exists():
                continue

            df = pd.read_csv(prosody_file)

            # Get TR for this story
            story_tr = tr if tr else self.STORY_TR.get(story, 1.5)

            # Downsample from 10ms to TR resolution
            samples_per_tr = int(story_tr / 0.01)  # 10ms resolution
            n_trs = len(df) // samples_per_tr

            if target == 'f0':
                values = df['f0'].values
            elif target == 'intensity':
                values = df['intensity'].values
            else:  # prosody (both)
                values = df[['f0', 'intensity']].values

            # Reshape and aggregate
            if values.ndim == 1:
                values = values[:n_trs * samples_per_tr].reshape(n_trs, samples_per_tr)
            else:
                values = values[:n_trs * samples_per_tr].reshape(n_trs, samples_per_tr, -1)

            if downsample_method == 'mean':
                aligned = np.mean(values, axis=1)
            elif downsample_method == 'max':
                aligned = np.max(values, axis=1)
            elif downsample_method == 'median':
                aligned = np.median(values, axis=1)
            else:
                raise ValueError(f"Unknown downsample_method: {downsample_method}")

            prosody_data[story] = aligned

        return {
            'data': prosody_data,
            'type': 'timeseries',
            'target': target,
            'downsample_method': downsample_method,
        }

    def get_story_labels(self) -> Dict[str, int]:
        """Get story classification label mapping."""
        unique_stories = sorted(set(s['story'] for s in self._scans))
        return {s: i for i, s in enumerate(unique_stories)}
