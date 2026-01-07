"""Sherlock dataset loader for BEACON.

Dataset: OpenNeuro ds001132
Paper: Chen et al. (2017) Nature Neuroscience -
       Shared memories reveal shared structure in neural activity across individuals.
Subjects: 16
Paradigm: Naturalistic movie watching (BBC Sherlock "A Study in Pink")
TR: 1.5s

Special Notes:
- No participants.tsv: Demographic tasks (Sex/Age) unavailable
- External annotations: Arousal/Valence from GitHub (jinke828/AffectPrediction)
- Cropping required: Per-subject TR cropping for scene timestamp alignment
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from beacon.core.registry import Registry
from beacon.datasets.base import BaseDataset


@Registry.register_dataset("sherlock")
class SherlockDataset(BaseDataset):
    """Sherlock movie watching fMRI dataset.

    Args:
        data_dir: Path to dataset root (e.g., /storage/connectome/kimbo/Sherlock)
        subjects: Optional list of subject IDs to load (default: all)
        part: Which part to load ('part1', 'part2', 'recall', or 'movie' for both parts)
        apply_cropping: Whether to apply scene-aligned cropping (default: True)
    """

    # Available parts
    ALL_PARTS = ['part1', 'part2', 'recall']
    MOVIE_PARTS = ['part1', 'part2']

    # Scene structure
    SCENE_COUNTS = {
        'part1': 27,  # Scenes 1-27
        'part2': 23,  # Scenes 28-50
    }

    # TR counts (after cropping for scene alignment)
    TR_COUNTS = {
        'part1': 946,   # Original ~973, cropped to 946
        'part2': 1030,  # Original ~1061, cropped to 1030
    }

    def __init__(
        self,
        data_dir: Union[Path, str],
        subjects: Optional[List[str]] = None,
        part: str = 'part1',
        apply_cropping: bool = True,
        **kwargs,
    ):
        super().__init__(data_dir, subjects, **kwargs)

        self.part_option = part
        self.parts = self._parse_parts(part)
        self.apply_cropping = apply_cropping

        # Discover subjects from derivatives directory
        self._discover_subjects(subjects)

        # Load scene annotations from README
        self._scene_annotations = None

        # Annotations cache
        self._annotations_cache: Dict[str, Any] = {}

        # Set metadata
        self._metadata = {
            'tr': 1.5,
            'dataset_name': 'Sherlock',
            'openneuro_id': 'ds001132',
            'space': 'MNI152NLin2009cAsym',
            'annotations': ['scene', 'arousal', 'valence', 'event_boundary'],
            # Note: No demographic info available
            'no_demographics': True,
        }

    def _parse_parts(self, part: str) -> List[str]:
        """Parse part specification into list of part names."""
        if part == 'movie':
            return self.MOVIE_PARTS.copy()
        elif part in self.ALL_PARTS:
            return [part]
        elif part == 'all':
            return self.ALL_PARTS.copy()
        else:
            raise ValueError(f"Unknown part: {part}. Must be one of {self.ALL_PARTS}, 'movie', or 'all'")

    def _discover_subjects(self, subjects: Optional[List[str]]) -> None:
        """Discover subjects from derivatives directory."""
        deriv_dir = self.data_dir / 'derivatives'

        if not deriv_dir.exists():
            raise FileNotFoundError(f"Derivatives directory not found: {deriv_dir}")

        # Find all subject directories
        all_subjects = sorted([
            d.name for d in deriv_dir.iterdir()
            if d.is_dir() and d.name.startswith('sub-')
        ])

        # Filter by provided subjects if specified
        if subjects:
            all_subjects = [s for s in all_subjects if s in subjects]

        # Verify func directory exists for each subject
        self._subject_list = []
        for subj in all_subjects:
            func_dir = deriv_dir / subj / 'func'
            if func_dir.exists():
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
            - metadata: dict with subject_id, part info, etc.
                        Note: age and sex are NOT available
        """
        subject_id = self._subject_list[idx]

        # Load fMRI data
        fmri_data, run_info = self._load_fmri(subject_id)

        # Get metadata (no demographic info available)
        metadata = {
            'subject_id': subject_id,
            'age': None,  # Not available
            'sex': None,  # Not available
        }
        metadata.update(run_info)

        return fmri_data, metadata

    def _load_fmri(self, subject_id: str) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Load fMRI data for a subject."""
        try:
            import nibabel as nib
        except ImportError:
            raise ImportError("nibabel is required. Install with: pip install nibabel")

        func_dir = self.data_dir / 'derivatives' / subject_id / 'func'

        data_list = []
        part_lengths = {}

        for part_name in self.parts:
            # Map part name to task name in BIDS
            task_name = 'movie' if part_name in ['part1', 'part2'] else part_name
            run_num = '1' if part_name == 'part1' else '2' if part_name == 'part2' else '1'

            # Find preprocessed file
            pattern = f'{subject_id}_task-{task_name}*run-{run_num}*_space-MNI152NLin2009cAsym*_desc-preproc_bold.nii.gz'
            matches = list(func_dir.glob(pattern))

            if not matches:
                # Try alternative pattern without run number for recall
                if part_name == 'recall':
                    pattern = f'{subject_id}_task-{task_name}*_space-MNI152NLin2009cAsym*_desc-preproc_bold.nii.gz'
                    matches = list(func_dir.glob(pattern))

            if not matches:
                raise FileNotFoundError(f"Part {part_name} not found for {subject_id}")

            # Load NIfTI
            img = nib.load(matches[0])
            # (X, Y, Z, T) -> (T, X, Y, Z)
            data = img.get_fdata().astype(np.float16).transpose(3, 0, 1, 2)

            # Apply cropping if requested (for scene alignment)
            if self.apply_cropping and part_name in self.TR_COUNTS:
                target_trs = self.TR_COUNTS[part_name]
                if data.shape[0] > target_trs:
                    # Crop from end (or adjust as needed based on offset)
                    data = data[:target_trs]

            data_list.append(data)
            part_lengths[part_name] = data.shape[0]

        # Concatenate parts if multiple
        if len(data_list) == 1:
            fmri_data = data_list[0]
        else:
            fmri_data = np.concatenate(data_list, axis=0)

        run_info = {
            'tr': 1.5,
            'parts_loaded': self.parts,
            'part_lengths': part_lengths,
            'part': self.parts[0] if len(self.parts) == 1 else 'multiple',
            'cropped': self.apply_cropping,
        }

        return fmri_data, run_info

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
        """Load annotation data for a target.

        Args:
            target: One of 'scene', 'arousal', 'valence', 'event_boundary'
            **kwargs:
                - part: Part name (for timeseries annotations)

        Returns:
            Dictionary with annotation data
        """
        part = kwargs.get('part', self.parts[0] if len(self.parts) == 1 else None)

        if target == 'scene':
            return self._load_scene_annotation(part)
        elif target == 'arousal':
            return self._load_emotion_annotation('arousal', part)
        elif target == 'valence':
            return self._load_emotion_annotation('valence', part)
        elif target == 'event_boundary':
            return self._load_event_boundaries(part)
        else:
            available = {'scene', 'arousal', 'valence', 'event_boundary'}
            raise ValueError(f"Unknown target '{target}'. Available: {available}")

    def _load_scene_annotation(self, part: Optional[str] = None) -> Dict[str, Any]:
        """Load scene annotations from README.

        Scene boundaries are defined in the original README file.
        50 scenes total: Part1 has scenes 1-27, Part2 has scenes 28-50.
        """
        cache_key = 'scene_info'
        if cache_key not in self._annotations_cache:
            # Scene info is typically stored in README or stimuli folder
            # This would be parsed from the dataset README file
            scene_info = {
                'part1': {
                    'n_scenes': 27,
                    'scene_ids': list(range(1, 28)),
                },
                'part2': {
                    'n_scenes': 23,
                    'scene_ids': list(range(28, 51)),
                },
                'total_scenes': 50,
            }
            self._annotations_cache[cache_key] = scene_info

        scene_info = self._annotations_cache[cache_key]

        if part and part in scene_info:
            return {
                'type': 'scene',
                'part': part,
                **scene_info[part],
            }

        return {
            'type': 'scene',
            **scene_info,
        }

    def _load_emotion_annotation(
        self,
        emotion: str,
        part: Optional[str] = None
    ) -> Dict[str, Any]:
        """Load arousal or valence annotation.

        External annotation from: github.com/jinke828/AffectPrediction
        Reference: Ke et al. (2025)
        """
        cache_key = f'{emotion}_{part}'

        if cache_key not in self._annotations_cache:
            # Check for external annotation file
            emotion_dir = self.data_dir / 'annotation' / 'emotion'

            if not emotion_dir.exists():
                return {
                    'type': 'timeseries',
                    'emotion': emotion,
                    'part': part,
                    'data': None,
                    'error': (
                        f"Emotion annotation directory not found: {emotion_dir}. "
                        f"Download from: github.com/jinke828/AffectPrediction"
                    ),
                    'source': 'github.com/jinke828/AffectPrediction',
                }

            # Load emotion data (format depends on how it's stored)
            emotion_file = emotion_dir / f'{emotion}_{part}.csv' if part else emotion_dir / f'{emotion}.csv'

            if emotion_file.exists():
                df = pd.read_csv(emotion_file)
                self._annotations_cache[cache_key] = df
            else:
                self._annotations_cache[cache_key] = None

        data = self._annotations_cache[cache_key]

        return {
            'type': 'timeseries',
            'emotion': emotion,
            'part': part,
            'data': data.values if data is not None else None,
            'source': 'github.com/jinke828/AffectPrediction',
            'reference': 'Ke et al. (2025)',
        }

    def _load_event_boundaries(self, part: Optional[str] = None) -> Dict[str, Any]:
        """Load scene event boundary annotations.

        Event boundaries mark transitions between scenes.
        Binary labels: 0 = within scene, 1 = scene boundary.
        """
        scene_info = self._load_scene_annotation(part)

        # Calculate boundary TRs based on scene structure
        # This requires scene timing information from README
        return {
            'type': 'event',
            'part': part,
            'n_boundaries': scene_info.get('n_scenes', 50) - 1,
            'note': 'Scene boundary TR indices need to be extracted from README timestamps',
        }

    def get_recall_data(self) -> Dict[str, np.ndarray]:
        """Load free recall fMRI data for all subjects.

        Returns:
            Dict mapping subject_id to recall fMRI data
        """
        recall_data = {}

        for subject_id in self._subject_list:
            try:
                # Temporarily set parts to recall
                original_parts = self.parts
                self.parts = ['recall']

                fmri_data, _ = self._load_fmri(subject_id)
                recall_data[subject_id] = fmri_data

                self.parts = original_parts
            except FileNotFoundError:
                continue

        return recall_data

    def get_scene_boundaries_tr(self, part: str = 'part1') -> np.ndarray:
        """Get scene boundary TR indices.

        Args:
            part: 'part1' or 'part2'

        Returns:
            Array of TR indices where scene boundaries occur
        """
        # This would be extracted from README scene timing info
        # For now, return placeholder
        raise NotImplementedError(
            "Scene boundary TR extraction requires parsing README timestamps. "
            "See sherlock-eda-report.md for scene timing details."
        )
