"""Timeseries prediction tasks for BEACON.

Timeseries tasks predict a continuous signal over time from fMRI data.
Unlike scalar tasks (one value per subject), timeseries tasks predict
a value for each timepoint (TR).

Examples:
- Prosody prediction: fMRI → pitch (f0) or intensity over time
- Linguistic prediction: fMRI → word frequency (logfreq) over time
- (Future) Surprisal prediction: fMRI → language model surprisal

The key challenge is aligning different temporal resolutions:
- fMRI: TR = 2 seconds (0.5 Hz)
- Prosody: 10ms resolution (100 Hz)
- Words: variable timing

This module handles the alignment automatically.

Example:
    >>> from beacon.datasets import LePetitPrinceDataset
    >>> from beacon.tasks import TimeseriesTask
    >>>
    >>> dataset = LePetitPrinceDataset(data_dir='/path/to/data', language='EN')
    >>> task = TimeseriesTask(dataset, target='f0')
    >>> X, y = task.prepare_data()
    >>> # X: (n_subjects, n_timepoints, n_features)
    >>> # y: (n_subjects, n_timepoints)
"""

from typing import Any, Dict, List, Optional, Tuple, Union
from pathlib import Path

try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

import numpy as np

from beacon.core.registry import Registry
from beacon.datasets.base import BaseDataset
from beacon.tasks.base import BaseTask, OutputType, TargetComplexity
from beacon.evaluation.metrics import correlation, mse, mae


# Available timeseries targets for Le Petit Prince
PROSODY_TARGETS = {'f0', 'intensity'}  # From prosody.csv
LINGUISTIC_TARGETS = {'logfreq'}  # From word_information.csv


@Registry.register_task("timeseries")
class TimeseriesTask(BaseTask):
    """Timeseries prediction task.

    Predicts a continuous signal over time from fMRI data.

    The task handles temporal alignment between:
    - fMRI data (TR = 2 seconds typically)
    - Annotation data (10ms for prosody, word-level for linguistic)

    Args:
        dataset: Dataset to use (must have annotation files)

        target: Which signal to predict
            - 'f0': Pitch in Hz (from prosody.csv)
            - 'intensity': Loudness in dB (from prosody.csv)
            - 'logfreq': Word frequency (from word_information.csv)

        annotation_dir: Path to annotation files
            - If None, tries to find from dataset

        feature_method: How to represent fMRI at each timepoint
            - 'flatten': Use all voxels at each TR (default)
            - 'pca': Apply PCA first (requires n_components)

        hrf_delay: Hemodynamic delay in seconds (default: 5.0)
            - Brain response lags behind stimulus by ~5 seconds
            - We shift the target backward to account for this

    Example:
        >>> task = TimeseriesTask(
        ...     dataset=dataset,
        ...     target='f0',
        ...     annotation_dir='/path/to/annotation/EN'
        ... )
        >>> X, y = task.prepare_data()
        >>> print(X.shape)  # (n_subjects, n_TRs, n_voxels)
        >>> print(y.shape)  # (n_subjects, n_TRs)
    """

    def __init__(
        self,
        dataset: BaseDataset,
        target: str = 'f0',
        annotation_dir: Optional[Union[str, Path]] = None,
        feature_method: str = 'flatten',
        hrf_delay: float = 5.0,
        **kwargs,
    ):
        super().__init__(dataset, **kwargs)

        self.target = target
        self.feature_method = feature_method
        self.hrf_delay = hrf_delay

        # Determine annotation directory
        if annotation_dir is not None:
            self.annotation_dir = Path(annotation_dir)
        else:
            # Try to infer from dataset
            self.annotation_dir = self._find_annotation_dir()

        # Validate target
        if target not in PROSODY_TARGETS and target not in LINGUISTIC_TARGETS:
            raise ValueError(
                f"Unknown target '{target}'. "
                f"Available: {PROSODY_TARGETS | LINGUISTIC_TARGETS}"
            )

        # Cache for loaded annotations
        self._annotation_cache = {}

    def _find_annotation_dir(self) -> Path:
        """Try to find annotation directory from dataset."""
        # Check if dataset has data_dir attribute
        if hasattr(self.dataset, 'data_dir'):
            data_dir = Path(self.dataset.data_dir)

            # Try annotation/<language>/
            if hasattr(self.dataset, 'language') and self.dataset.language:
                lang = self.dataset.language
                ann_dir = data_dir / 'annotation' / lang
                if ann_dir.exists():
                    return ann_dir

            # Try annotation/EN/ as default
            ann_dir = data_dir / 'annotation' / 'EN'
            if ann_dir.exists():
                return ann_dir

        raise ValueError(
            "Could not find annotation directory. "
            "Please specify annotation_dir parameter."
        )

    def prepare_data(self) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare fMRI features (X) and timeseries targets (y).

        Returns:
            Tuple of (X, y):
            - X: (n_subjects, n_timepoints, n_features) or (n_subjects * n_timepoints, n_features)
            - y: (n_subjects, n_timepoints) or (n_subjects * n_timepoints,)

        Note:
            The output format depends on the model. For simple regression,
            we flatten to 2D. For sequence models (LSTM), we keep 3D.
        """
        # Load annotation (shared across all subjects)
        annotation = self._load_annotation()

        X_list = []
        y_list = []

        for i in range(len(self.dataset)):
            fmri, meta = self.dataset[i]

            # Get section/run info for alignment
            section = meta.get('section', 1)

            # Apply preprocessor if set
            if self.preprocessor is not None:
                fmri = self.preprocessor.transform(fmri)

            # Get number of TRs
            n_trs = fmri.shape[0]

            # Get TR from metadata or use default
            tr = meta.get('tr', 2.0)

            # Align annotation to fMRI TRs
            aligned_target = self._align_to_trs(
                annotation=annotation,
                section=section,
                n_trs=n_trs,
                tr=tr,
            )

            if aligned_target is None:
                continue  # Skip if alignment failed

            # Extract features from fMRI
            features = self._extract_features(fmri)

            X_list.append(features)
            y_list.append(aligned_target)

        if len(X_list) == 0:
            raise ValueError("No valid samples after alignment")

        # Stack into arrays
        # For now, flatten for simple regression
        # Shape: (n_subjects * n_trs, n_features)
        X = np.vstack(X_list)
        y = np.concatenate(y_list)

        return X, y

    def _load_annotation(self) -> Dict[str, np.ndarray]:
        """Load annotation file based on target type.

        Returns:
            Dictionary with 'time' and 'value' arrays, plus metadata
        """
        if self.target in PROSODY_TARGETS:
            return self._load_prosody()
        else:
            return self._load_word_info()

    def _load_prosody(self) -> Dict[str, np.ndarray]:
        """Load prosody.csv file.

        Expected format:
            ,time,f0,intensity,section
            0,0.01,0.0,0.0,1
            1,0.02,0.0,0.0,1
            ...
        """
        import pandas as pd

        # Find prosody file
        lang = getattr(self.dataset, 'language', 'EN')
        prosody_file = self.annotation_dir / f'lpp{lang}_prosody.csv'

        if not prosody_file.exists():
            raise FileNotFoundError(f"Prosody file not found: {prosody_file}")

        df = pd.read_csv(prosody_file)

        return {
            'time': df['time'].values,
            'value': df[self.target].values,
            'section': df['section'].values,
            'resolution': 0.01,  # 10ms
        }

    def _load_word_info(self) -> Dict[str, np.ndarray]:
        """Load word_information.csv file.

        Expected format:
            ,word,lemma,onset,offset,logfreq,pos,section,...
            0,once,once,0.113,0.728,5.82,ADV,1,...
        """
        import pandas as pd

        lang = getattr(self.dataset, 'language', 'EN')
        word_file = self.annotation_dir / f'lpp{lang}_word_information.csv'

        if not word_file.exists():
            raise FileNotFoundError(f"Word info file not found: {word_file}")

        df = pd.read_csv(word_file)

        # Use onset time as the time point
        return {
            'time': df['onset'].values,
            'offset': df['offset'].values,
            'value': df[self.target].values,
            'section': df['section'].values,
            'resolution': 'word',  # Word-level, not fixed resolution
        }

    def _align_to_trs(
        self,
        annotation: Dict[str, np.ndarray],
        section: int,
        n_trs: int,
        tr: float,
    ) -> Optional[np.ndarray]:
        """Align annotation to fMRI TRs.

        Process:
        1. Filter annotation by section
        2. For each TR, average annotation values within that time window
        3. Apply HRF delay shift

        Args:
            annotation: Loaded annotation dict
            section: Which section/run (1-9 for Le Petit Prince)
            n_trs: Number of TRs in fMRI
            tr: Repetition time in seconds

        Returns:
            Aligned target values, shape (n_trs,)
        """
        # Filter by section
        section_mask = annotation['section'] == section
        times = annotation['time'][section_mask]
        values = annotation['value'][section_mask]

        if len(times) == 0:
            return None

        # Create TR-aligned target
        aligned = np.zeros(n_trs)

        # Account for HRF delay: shift stimulus time forward
        # (or equivalently, shift fMRI backward)
        hrf_shift_trs = int(self.hrf_delay / tr)

        for t in range(n_trs):
            # Time window for this TR
            # Shift by HRF delay: fMRI at time t corresponds to stimulus at time t - delay
            stim_time = t * tr - self.hrf_delay

            # Don't go before stimulus start
            if stim_time < 0:
                stim_time = 0

            tr_start = stim_time
            tr_end = stim_time + tr

            # Find annotation values in this window
            mask = (times >= tr_start) & (times < tr_end)

            if mask.sum() > 0:
                # Average values in this TR
                aligned[t] = values[mask].mean()
            else:
                # No data in this window - use previous value or 0
                if t > 0:
                    aligned[t] = aligned[t - 1]
                else:
                    aligned[t] = 0.0

        return aligned

    def _extract_features(self, fmri: np.ndarray) -> np.ndarray:
        """Extract features from 4D fMRI for each timepoint.

        Args:
            fmri: 4D fMRI data, shape (T, X, Y, Z)

        Returns:
            Feature matrix, shape (T, n_features)
        """
        n_trs = fmri.shape[0]

        if self.feature_method == 'flatten':
            # Flatten spatial dimensions for each timepoint
            # (T, X, Y, Z) -> (T, X*Y*Z)
            return fmri.reshape(n_trs, -1)

        else:
            raise ValueError(f"Unknown feature_method: {self.feature_method}")

    def evaluate(
        self,
        predictions: np.ndarray,
        targets: np.ndarray,
        **kwargs,
    ) -> Dict[str, float]:
        """Evaluate timeseries predictions.

        Metrics:
        - correlation: Pearson correlation (main metric)
        - mse: Mean Squared Error
        - mae: Mean Absolute Error

        Args:
            predictions: Predicted values
            targets: True values

        Returns:
            Dictionary of metric_name -> value
        """
        return {
            'correlation': correlation(targets, predictions),
            'mse': mse(targets, predictions),
            'mae': mae(targets, predictions),
        }

    @property
    def output_type(self) -> OutputType:
        """Return output type."""
        return 'timeseries'

    @property
    def target_complexity(self) -> TargetComplexity:
        """Return target complexity level."""
        if self.target in PROSODY_TARGETS:
            return 'perceptual'  # Low-level auditory features
        elif self.target in LINGUISTIC_TARGETS:
            return 'semantic'  # Word-level linguistic features
        else:
            return 'perceptual'

    @property
    def primary_metric(self) -> str:
        """Return primary metric for model selection."""
        return 'correlation'

    @property
    def task_type(self) -> str:
        """Return task type (for compatibility)."""
        return 'regression'

    @property
    def task_name(self) -> str:
        """Return human-readable task name."""
        target_names = {
            'f0': 'Pitch',
            'intensity': 'Intensity',
            'logfreq': 'WordFrequency',
        }
        return f"{target_names.get(self.target, self.target)}Prediction"

    def get_config(self) -> Dict[str, Any]:
        """Return task configuration."""
        config = super().get_config()
        config.update({
            'target': self.target,
            'feature_method': self.feature_method,
            'hrf_delay': self.hrf_delay,
            'annotation_dir': str(self.annotation_dir),
        })
        return config
