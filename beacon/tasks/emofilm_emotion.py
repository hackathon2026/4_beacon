"""Emotion Timeseries Prediction Task for Emo-FilM dataset.

This task predicts continuous emotion ratings (1Hz annotation) from fMRI data.
Unlike scalar tasks (one value per subject), this predicts emotion at each TR.

Key features:
- HRF (Hemodynamic Response Function) correction with shift/convolve methods
- Support for 50 CPM emotion variables (6 domains)
- TR-aligned output for sequence-to-sequence models

HRF Correction Methods:
-----------------------
1. 'shift': Simple time shift (fast, default)
   - Shifts annotation by hrf_delay seconds
   - Assumes fixed BOLD delay for all regions

2. 'convolve': GLM-style HRF convolution (accurate)
   - Convolves annotation with canonical HRF kernel
   - Models full hemodynamic response shape
   - Supports SPM/Glover HRF models

Example:
    >>> from beacon.datasets import EmoFilMDataset
    >>> from beacon.tasks import EmotionTimeseriesTask
    >>>
    >>> ds = EmoFilMDataset(data_dir="...", expand_films=True)
    >>> task = EmotionTimeseriesTask(
    ...     dataset=ds,
    ...     target='Good',
    ...     hrf_method='convolve',
    ...     hrf_model='spm'
    ... )
    >>> X, y, meta = task.prepare_data()
    >>> # X: list of fMRI arrays, y: list of (n_trs,) arrays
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


# CPM Emotion Domains (from Emo-FilM dataset)
CPM_DOMAINS = {
    'Appraisal': [
        'PleasantSelf', 'PleasantOther', 'MotivConducive',
        'Controllable', 'CauseSelf', 'CauseOther', 'CauseSituation'
    ],
    'MotorExpression': [
        'Smile', 'Frown', 'Cry', 'Jaw', 'Brow', 'EyesWiden', 'ApproachBody'
    ],
    'Motivation': [
        'Attention', 'Approach', 'Avoid', 'Interrupt', 'None'
    ],
    'Feeling': [
        'Good', 'Bad', 'Strong', 'Weak', 'Calm', 'Alert', 'Aroused', 'Passive',
        'Positive', 'Negative', 'Dominant', 'Submissive'
    ],
    'Physiological': [
        'HeartRise', 'HeartLower', 'MuscleRelax', 'MuscleTense',
        'SkinWarm', 'SkinCold', 'BreathFaster', 'BreathSlower', 'SweatSkin'
    ],
    'DiscreteEmotion': [
        'Happiness', 'Sadness', 'Fear', 'Anger', 'Surprise', 'Disgust', 'Contempt'
    ],
}

# Flatten all emotions
ALL_EMOTIONS = []
for domain, emotions in CPM_DOMAINS.items():
    ALL_EMOTIONS.extend(emotions)

# Benchmark target emotions (domain representatives)
BENCHMARK_EMOTIONS = [
    'PleasantSelf',  # Appraisal
    'Smile',         # MotorExpression
    'Attention',     # Motivation
    'Good',          # Feeling (Valence)
    'Alert',         # Physiological (Arousal proxy)
    'Happiness',     # DiscreteEmotion
]

# HRF methods and models (reused from TimeseriesTask)
HRF_METHODS = {'shift', 'convolve', 'none'}
HRF_MODELS = {'spm', 'glover'}
AGGREGATION_METHODS = {'mean', 'max', 'median'}


@Registry.register_task("emotion_timeseries")
class EmotionTimeseriesTask(BaseTask):
    """Emotion Timeseries prediction task for Emo-FilM dataset.

    Predicts continuous emotion ratings from fMRI data at TR resolution.

    Args:
        dataset: EmoFilMDataset instance (must have expand_films=True)
        target: Emotion variable to predict (e.g., 'Good', 'Happiness')
                or list of emotions for multi-target prediction
        hrf_method: HRF correction method
            - 'none': No HRF correction (annotation already at TR rate)
            - 'shift': Simple time shift by hrf_delay seconds
            - 'convolve': Convolve with HRF kernel (GLM-style)
        hrf_delay: Delay in seconds for 'shift' method (default: 5.0)
        hrf_model: HRF model for 'convolve' method ('spm', 'glover')
        aggregation: How to aggregate within TR ('mean', 'max', 'median')
        normalize_target: Whether to z-score normalize targets (default: True)

    Example:
        >>> task = EmotionTimeseriesTask(
        ...     dataset=ds,
        ...     target='Good',
        ...     hrf_method='convolve',
        ...     hrf_model='spm'
        ... )
        >>> X, y, meta = task.prepare_data()
    """

    def __init__(
        self,
        dataset: BaseDataset,
        target: Union[str, List[str]] = 'Good',
        # HRF correction options
        hrf_method: str = 'shift',
        hrf_delay: float = 5.0,
        hrf_model: str = 'spm',
        include_derivative: bool = False,
        # Aggregation
        aggregation: str = 'mean',
        # Preprocessing
        normalize_target: bool = True,
        **kwargs,
    ):
        super().__init__(dataset, **kwargs)

        # Target(s) to predict
        if isinstance(target, str):
            self.targets = [target]
        else:
            self.targets = list(target)
        self.target = target  # Keep original for compatibility

        # Validate targets
        for t in self.targets:
            if t not in ALL_EMOTIONS:
                raise ValueError(
                    f"Unknown emotion target '{t}'. "
                    f"Available: {ALL_EMOTIONS}"
                )

        # HRF settings
        if hrf_method not in HRF_METHODS:
            raise ValueError(f"Unknown hrf_method '{hrf_method}'. Available: {HRF_METHODS}")
        if hrf_model not in HRF_MODELS:
            raise ValueError(f"Unknown hrf_model '{hrf_model}'. Available: {HRF_MODELS}")

        self.hrf_method = hrf_method
        self.hrf_delay = hrf_delay
        self.hrf_model = hrf_model
        self.include_derivative = include_derivative

        # Aggregation
        if aggregation not in AGGREGATION_METHODS:
            raise ValueError(f"Unknown aggregation '{aggregation}'. Available: {AGGREGATION_METHODS}")
        self.aggregation = aggregation

        # Preprocessing
        self.normalize_target = normalize_target

        # Get TR from dataset
        self.tr = getattr(dataset, 'TR', 1.3)  # Emo-FilM default: 1.3s

        # Cache for HRF kernel
        self._hrf_kernel = None

    def prepare_data(
        self,
        return_metadata: bool = True,
    ) -> Union[Tuple[List, List, List], Tuple[List, List]]:
        """Prepare fMRI and emotion timeseries data.

        Returns:
            If return_metadata=True:
                (X_list, y_list, metadata_list)
            Else:
                (X_list, y_list)

            Where:
            - X_list: List of fMRI arrays, each (T, X, Y, Z)
            - y_list: List of target arrays, each (T,) or (T, n_targets)
            - metadata_list: List of metadata dicts
        """
        X_list = []
        y_list = []
        meta_list = []

        for i in range(len(self.dataset)):
            fmri, meta = self.dataset[i]

            # Get film and n_trs
            film = meta.get('film')
            n_trs = fmri.shape[0]

            if film is None or film == 'all':
                print(f"Warning: Sample {i} has no film info, skipping")
                continue

            # Load and align emotion annotation
            try:
                aligned_target = self._load_and_align_emotion(
                    film=film,
                    n_trs=n_trs,
                )
            except Exception as e:
                print(f"Warning: Failed to align emotion for {film}: {e}")
                continue

            if aligned_target is None:
                continue

            # Normalize if requested
            if self.normalize_target:
                aligned_target = self._normalize(aligned_target)

            X_list.append(fmri)
            y_list.append(aligned_target)
            meta_list.append(meta)

        if len(X_list) == 0:
            raise ValueError("No valid samples after processing")

        print(f"Prepared {len(X_list)} samples")
        print(f"  fMRI shape: {X_list[0].shape}")
        print(f"  Target shape: {y_list[0].shape}")

        if return_metadata:
            return X_list, y_list, meta_list
        return X_list, y_list

    def _load_and_align_emotion(
        self,
        film: str,
        n_trs: int,
    ) -> Optional[np.ndarray]:
        """Load emotion annotation and align to fMRI TRs with HRF correction.

        Args:
            film: Film name
            n_trs: Number of TRs in fMRI

        Returns:
            Aligned emotion values, shape (n_trs,) or (n_trs, n_targets)
        """
        # Load raw annotation (1Hz sampling)
        results = []
        for target in self.targets:
            ann = self.dataset.load_annotation(target, film=film)
            values = ann['value']

            # Annotation time points (1Hz)
            ann_times = np.arange(len(values))

            # Apply HRF correction and align to TRs
            if self.hrf_method == 'none':
                aligned = self._align_simple(ann_times, values, n_trs)
            elif self.hrf_method == 'shift':
                aligned = self._align_with_shift(ann_times, values, n_trs)
            elif self.hrf_method == 'convolve':
                aligned = self._align_with_convolution(ann_times, values, n_trs)
            else:
                aligned = self._align_simple(ann_times, values, n_trs)

            results.append(aligned)

        if len(results) == 1:
            return results[0]
        return np.stack(results, axis=-1)  # (n_trs, n_targets)

    def _align_simple(
        self,
        times: np.ndarray,
        values: np.ndarray,
        n_trs: int,
    ) -> np.ndarray:
        """Simple alignment without HRF correction.

        Just interpolates annotation to TR timepoints.
        """
        tr_times = np.arange(n_trs) * self.tr
        return np.interp(tr_times, times, values)

    def _align_with_shift(
        self,
        times: np.ndarray,
        values: np.ndarray,
        n_trs: int,
    ) -> np.ndarray:
        """Align using simple time shift method.

        fMRI at time t corresponds to stimulus at time (t - hrf_delay).
        """
        aligned = np.zeros(n_trs)

        for t in range(n_trs):
            # fMRI time t -> stimulus time (t - hrf_delay)
            stim_time = t * self.tr - self.hrf_delay
            stim_time = max(0, stim_time)  # Clamp to 0

            tr_start = stim_time
            tr_end = stim_time + self.tr

            # Find annotation values in this window
            mask = (times >= tr_start) & (times < tr_end)

            if mask.sum() > 0:
                aligned[t] = self._aggregate(values[mask])
            else:
                # Interpolate
                aligned[t] = np.interp(stim_time, times, values)

        return aligned

    def _align_with_convolution(
        self,
        times: np.ndarray,
        values: np.ndarray,
        n_trs: int,
    ) -> np.ndarray:
        """Align using HRF convolution (GLM-style).

        1. Upsample annotation to high resolution
        2. Convolve with HRF kernel
        3. Downsample to TR resolution
        """
        # High-resolution signal (50 samples per TR)
        oversampling = 50
        dt = self.tr / oversampling
        total_time = n_trs * self.tr
        n_samples = int(total_time / dt)

        high_res_times = np.arange(n_samples) * dt

        # Interpolate annotation to high resolution
        high_res_signal = np.interp(high_res_times, times, values)

        # Get HRF kernel
        hrf = self._get_hrf_kernel(dt, oversampling)

        # Convolve
        convolved = np.convolve(high_res_signal, hrf, mode='full')[:n_samples]

        # Downsample to TR resolution
        aligned = np.zeros(n_trs)
        for t in range(n_trs):
            start_idx = t * oversampling
            end_idx = (t + 1) * oversampling
            if end_idx <= len(convolved):
                aligned[t] = self._aggregate(convolved[start_idx:end_idx])
            else:
                aligned[t] = convolved[start_idx:].mean() if start_idx < len(convolved) else 0.0

        return aligned

    def _get_hrf_kernel(self, dt: float, oversampling: int) -> np.ndarray:
        """Get HRF kernel for convolution."""
        if self._hrf_kernel is not None:
            return self._hrf_kernel

        time_length = 32.0  # HRF duration in seconds
        t = np.arange(0, time_length, dt)

        if self.hrf_model == 'spm':
            hrf = self._spm_hrf(t)
        elif self.hrf_model == 'glover':
            hrf = self._glover_hrf(t)
        else:
            hrf = self._spm_hrf(t)

        # Normalize
        hrf = hrf / np.abs(hrf).sum()
        self._hrf_kernel = hrf

        return hrf

    def _spm_hrf(self, t: np.ndarray) -> np.ndarray:
        """SPM canonical double-gamma HRF."""
        from scipy.stats import gamma as gamma_dist

        peak_delay = 6.0
        undershoot_delay = 16.0
        peak_dispersion = 1.0
        undershoot_dispersion = 1.0
        ratio = 6.0

        peak = gamma_dist.pdf(t, peak_delay / peak_dispersion, scale=peak_dispersion)
        undershoot = gamma_dist.pdf(t, undershoot_delay / undershoot_dispersion, scale=undershoot_dispersion)

        return peak - undershoot / ratio

    def _glover_hrf(self, t: np.ndarray) -> np.ndarray:
        """Glover HRF model."""
        from scipy.stats import gamma as gamma_dist

        peak_delay = 5.4
        undershoot_delay = 10.8
        peak_dispersion = 0.9
        undershoot_dispersion = 0.9
        ratio = 6.0

        peak = gamma_dist.pdf(t, peak_delay / peak_dispersion, scale=peak_dispersion)
        undershoot = gamma_dist.pdf(t, undershoot_delay / undershoot_dispersion, scale=undershoot_dispersion)

        return peak - undershoot / ratio

    def _aggregate(self, values: np.ndarray) -> float:
        """Aggregate values using configured method."""
        if len(values) == 0:
            return 0.0

        if self.aggregation == 'mean':
            return values.mean()
        elif self.aggregation == 'max':
            return values.max()
        elif self.aggregation == 'median':
            return np.median(values)
        return values.mean()

    def _normalize(self, values: np.ndarray) -> np.ndarray:
        """Z-score normalize values."""
        mean = values.mean()
        std = values.std()
        if std > 0:
            return (values - mean) / std
        return values - mean

    def evaluate(
        self,
        predictions: np.ndarray,
        targets: np.ndarray,
        segment_wise: bool = True,
        segment_length: int = 50,
        **kwargs,
    ) -> Dict[str, float]:
        """Evaluate timeseries predictions.

        Args:
            predictions: Predicted values (n_samples, n_trs) or (n_samples * n_trs,)
            targets: True values (same shape)
            segment_wise: If True, compute segment-level metrics to reduce
                          autocorrelation effects (recommended for Emo-FilM)
            segment_length: Number of TRs per segment for segment-wise metrics

        Returns:
            Dict with metrics:
            - correlation: Pearson correlation (pooled)
            - r_squared: Coefficient of determination
            - mse: Mean Squared Error
            - mae: Mean Absolute Error
            - segment_corr: Mean segment-level correlation (if segment_wise=True)
            - segment_corr_std: Std of segment correlations

        Note:
            EDA showed high autocorrelation (r > 0.5 at lag 10s) in emotion data.
            segment_corr provides a more conservative correlation estimate by
            averaging correlations computed within segments, reducing the
            inflation caused by temporal dependencies.
        """
        # Flatten if needed
        pred_flat = predictions.flatten()
        targ_flat = targets.flatten()

        # Basic metrics
        corr = correlation(targ_flat, pred_flat)
        mse_val = mse(targ_flat, pred_flat)
        mae_val = mae(targ_flat, pred_flat)

        # R-squared (coefficient of determination)
        ss_res = np.sum((targ_flat - pred_flat) ** 2)
        ss_tot = np.sum((targ_flat - targ_flat.mean()) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

        results = {
            'correlation': corr,
            'r_squared': r_squared,
            'mse': mse_val,
            'mae': mae_val,
        }

        # Segment-level correlation (reduces autocorrelation inflation)
        if segment_wise and len(pred_flat) > segment_length * 2:
            segment_corrs = []
            n_segments = len(pred_flat) // segment_length

            for i in range(n_segments):
                start = i * segment_length
                end = start + segment_length
                seg_pred = pred_flat[start:end]
                seg_targ = targ_flat[start:end]

                # Only compute if variance exists
                if seg_pred.std() > 1e-8 and seg_targ.std() > 1e-8:
                    seg_corr = np.corrcoef(seg_pred, seg_targ)[0, 1]
                    if not np.isnan(seg_corr):
                        segment_corrs.append(seg_corr)

            if len(segment_corrs) > 0:
                results['segment_corr'] = np.mean(segment_corrs)
                results['segment_corr_std'] = np.std(segment_corrs)
            else:
                results['segment_corr'] = corr
                results['segment_corr_std'] = 0.0

        return results

    @property
    def output_type(self) -> OutputType:
        return 'timeseries'

    @property
    def target_complexity(self) -> TargetComplexity:
        return 'affective'

    @property
    def primary_metric(self) -> str:
        return 'correlation'

    @property
    def task_type(self) -> str:
        return 'regression'

    @property
    def task_name(self) -> str:
        if len(self.targets) == 1:
            return f"Emotion{self.targets[0]}Prediction"
        return f"EmotionMultiPrediction"

    @property
    def n_outputs(self) -> int:
        """Number of output features per timepoint."""
        return len(self.targets)

    def get_config(self) -> Dict[str, Any]:
        """Return task configuration."""
        config = super().get_config()
        config.update({
            'targets': self.targets,
            'hrf_method': self.hrf_method,
            'hrf_delay': self.hrf_delay,
            'hrf_model': self.hrf_model,
            'aggregation': self.aggregation,
            'normalize_target': self.normalize_target,
            'tr': self.tr,
        })
        return config


# Convenience factory functions
def create_emotion_task(
    dataset: BaseDataset,
    emotion: str,
    hrf_method: str = 'convolve',
    **kwargs,
) -> EmotionTimeseriesTask:
    """Create emotion timeseries task with recommended defaults.

    Args:
        dataset: EmoFilMDataset instance
        emotion: Emotion variable name
        hrf_method: HRF correction method (default: 'convolve')
        **kwargs: Additional arguments for EmotionTimeseriesTask

    Returns:
        Configured EmotionTimeseriesTask
    """
    return EmotionTimeseriesTask(
        dataset=dataset,
        target=emotion,
        hrf_method=hrf_method,
        hrf_model='spm',
        hrf_delay=5.0,
        aggregation='mean',
        normalize_target=True,
        **kwargs,
    )


def create_valence_task(dataset: BaseDataset, **kwargs) -> EmotionTimeseriesTask:
    """Create valence (Good) prediction task."""
    return create_emotion_task(dataset, 'Good', **kwargs)


def create_arousal_task(dataset: BaseDataset, **kwargs) -> EmotionTimeseriesTask:
    """Create arousal (Alert) prediction task."""
    return create_emotion_task(dataset, 'Alert', **kwargs)


def create_multitarget_task(
    dataset: BaseDataset,
    targets: Optional[List[str]] = None,
    **kwargs,
) -> EmotionTimeseriesTask:
    """Create multi-target emotion prediction task.

    Args:
        dataset: EmoFilMDataset instance
        targets: List of emotion targets (default: BENCHMARK_EMOTIONS)
        **kwargs: Additional arguments

    Returns:
        Configured EmotionTimeseriesTask with multiple outputs
    """
    if targets is None:
        targets = BENCHMARK_EMOTIONS

    return EmotionTimeseriesTask(
        dataset=dataset,
        target=targets,
        hrf_method='convolve',
        hrf_model='spm',
        **kwargs,
    )
