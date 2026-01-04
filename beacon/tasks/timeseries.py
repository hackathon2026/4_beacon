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

HRF (Hemodynamic Response Function) Correction:
-----------------------------------------------
fMRI measures BOLD signal, which lags behind neural activity by ~5 seconds.
Two methods are available:

1. 'shift' (default): Simple time shift
   - Fast and simple
   - Assumes fixed delay for all voxels
   - Good for quick experiments

2. 'convolve': Convolve stimulus with HRF kernel (GLM-style)
   - More accurate modeling of hemodynamic response
   - Uses canonical HRF (SPM double-gamma or Glover)
   - Better for publication-quality analysis

Example:
    >>> from beacon.datasets import LePetitPrinceDataset
    >>> from beacon.tasks import TimeseriesTask
    >>>
    >>> # Simple shift method (fast)
    >>> task = TimeseriesTask(dataset, target='f0', hrf_method='shift')
    >>>
    >>> # GLM-style convolution (accurate)
    >>> task = TimeseriesTask(dataset, target='f0', hrf_method='convolve',
    ...                       hrf_model='spm', include_derivative=True)
"""

from typing import Any, Dict, List, Optional, Tuple, TYPE_CHECKING, Union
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

# Syntactic complexity targets (from word_information.csv)
# Based on Brennan et al. (2016) - measures phrase-structure building complexity
SYNTACTIC_TARGETS = {
    'top_down',      # Top-down parsing complexity (1-6)
    'bottom_up',     # Bottom-up parsing complexity (1-24)
    'left_corner',   # Left-corner parsing complexity (1-5)
}

# Semantic embedding targets
# Based on Caucheteux & King (2022) - word embedding → brain mapping
# Multi-dimensional output (50 dimensions after PCA)
EMBEDDING_TARGETS = {
    'glove',  # GloVe embeddings (300→50 via PCA)
    'bert',   # BERT embeddings (768→50 via PCA)
}


# HRF correction methods
HRF_METHODS = {'shift', 'convolve'}

# Aggregation methods for downsampling annotation to TR resolution
AGGREGATION_METHODS = {'mean', 'max', 'median', 'sum'}

# HRF models for convolution
HRF_MODELS = {'spm', 'glover', 'fir'}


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

        hrf_method: How to correct for hemodynamic delay
            - 'shift': Simple time shift by hrf_delay seconds (default, fast)
            - 'convolve': Convolve with HRF kernel (GLM-style, accurate)

        hrf_delay: Hemodynamic delay in seconds (default: 5.0)
            - Used when hrf_method='shift'
            - Brain response lags behind stimulus by ~5 seconds

        hrf_model: HRF model for convolution (default: 'spm')
            - 'spm': SPM canonical double-gamma HRF
            - 'glover': Glover HRF (similar to SPM)
            - 'fir': Finite Impulse Response (data-driven)
            - Only used when hrf_method='convolve'

        include_derivative: Include temporal derivative of HRF (default: False)
            - Helps capture timing variations across brain regions
            - Only used when hrf_method='convolve'

        aggregation: How to aggregate annotation values within each TR
            - 'mean': Average (default, good for continuous signals)
            - 'max': Maximum (good for peak detection)
            - 'median': Median (robust to outliers)
            - 'sum': Sum (good for event counts)

    Example:
        >>> # Simple shift method (fast, default)
        >>> task = TimeseriesTask(
        ...     dataset=dataset,
        ...     target='f0',
        ...     hrf_method='shift',
        ...     hrf_delay=5.0,
        ...     aggregation='mean'
        ... )
        >>>
        >>> # GLM-style convolution (accurate)
        >>> task = TimeseriesTask(
        ...     dataset=dataset,
        ...     target='f0',
        ...     hrf_method='convolve',
        ...     hrf_model='spm',
        ...     include_derivative=True
        ... )
    """

    def __init__(
        self,
        dataset: BaseDataset,
        target: str = 'f0',
        annotation_dir: Optional[Union[str, Path]] = None,
        feature_method: str = 'flatten',
        # HRF correction options
        hrf_method: str = 'shift',
        hrf_delay: float = 5.0,
        hrf_model: str = 'spm',
        include_derivative: bool = False,
        # Aggregation options
        aggregation: str = 'mean',
        **kwargs,
    ):
        super().__init__(dataset, **kwargs)

        self.target = target
        self.feature_method = feature_method

        # HRF correction settings
        self.hrf_method = hrf_method
        self.hrf_delay = hrf_delay
        self.hrf_model = hrf_model
        self.include_derivative = include_derivative

        # Aggregation settings
        self.aggregation = aggregation

        # Validate hrf_method
        if hrf_method not in HRF_METHODS:
            raise ValueError(
                f"Unknown hrf_method '{hrf_method}'. "
                f"Available: {HRF_METHODS}"
            )

        # Validate hrf_model
        if hrf_model not in HRF_MODELS:
            raise ValueError(
                f"Unknown hrf_model '{hrf_model}'. "
                f"Available: {HRF_MODELS}"
            )

        # Validate aggregation
        if aggregation not in AGGREGATION_METHODS:
            raise ValueError(
                f"Unknown aggregation '{aggregation}'. "
                f"Available: {AGGREGATION_METHODS}"
            )

        # Determine annotation directory
        if annotation_dir is not None:
            self.annotation_dir = Path(annotation_dir)
        else:
            # Try to infer from dataset
            self.annotation_dir = self._find_annotation_dir()

        # Validate target
        all_targets = PROSODY_TARGETS | LINGUISTIC_TARGETS | SYNTACTIC_TARGETS | EMBEDDING_TARGETS
        if target not in all_targets:
            raise ValueError(
                f"Unknown target '{target}'. "
                f"Available: {all_targets}"
            )

        # Embedding-specific settings
        self.n_components = kwargs.get('n_components', 50)  # PCA components
        self.apply_hrf_to_embedding = kwargs.get('apply_hrf_to_embedding', True)

        # Cache for embedding loader
        self._embedding_loader = None

        # Cache for loaded annotations
        self._annotation_cache = {}

        # Cache for HRF kernel (computed once)
        self._hrf_kernel = None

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
            For embeddings, returns special format with 'embedding_loader' key
        """
        if self.target in PROSODY_TARGETS:
            return self._load_prosody()
        elif self.target in EMBEDDING_TARGETS:
            return self._load_embedding()
        else:
            return self._load_word_info()

    def _load_embedding(self) -> Dict[str, Any]:
        """Load embedding data for GloVe/BERT targets.

        Based on:
        - Caucheteux & King (2022) Communications Biology
        - Schrimpf et al. (2021) PNAS

        Returns:
            Dictionary with 'embedding_loader' for lazy loading
        """
        from beacon.preprocessing.embeddings import EmbeddingLoader

        if self._embedding_loader is None:
            lang = getattr(self.dataset, 'language', 'EN')
            self._embedding_loader = EmbeddingLoader(
                self.annotation_dir, language=lang
            )

        return {
            'embedding_loader': self._embedding_loader,
            'type': 'embedding',
            'target': self.target,
        }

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

        HRF 보정 방법:
        1. 'shift': 단순 시간 이동 (빠름)
           - hrf_delay만큼 자극 시간을 shift
        2. 'convolve': HRF kernel과 convolution (정확)
           - nilearn의 GLM 방식처럼 HRF와 convolve

        집계 방법:
        - 'mean': 평균 (연속 신호에 적합)
        - 'max': 최댓값 (피크 검출)
        - 'median': 중앙값 (이상치 robust)
        - 'sum': 합계 (이벤트 카운트)

        Args:
            annotation: Loaded annotation dict
            section: Which section/run (1-9 for Le Petit Prince)
            n_trs: Number of TRs in fMRI
            tr: Repetition time in seconds

        Returns:
            Aligned target values:
            - For scalar targets: shape (n_trs,)
            - For embedding targets: shape (n_trs, n_components)
        """
        # Handle embedding targets separately
        if annotation.get('type') == 'embedding':
            return self._align_embedding(annotation, section, n_trs, tr)

        # Filter by section
        section_mask = annotation['section'] == section
        times = annotation['time'][section_mask]
        values = annotation['value'][section_mask]

        if len(times) == 0:
            return None

        # Choose alignment method
        if self.hrf_method == 'shift':
            return self._align_with_shift(times, values, n_trs, tr)
        elif self.hrf_method == 'convolve':
            return self._align_with_convolution(times, values, n_trs, tr)
        else:
            raise ValueError(f"Unknown hrf_method: {self.hrf_method}")

    def _align_embedding(
        self,
        annotation: Dict[str, Any],
        section: int,
        n_trs: int,
        tr: float,
    ) -> np.ndarray:
        """Align word embeddings to fMRI TRs.

        Based on Schrimpf et al. (2021) PNAS:
        - Map each word's onset to corresponding TR
        - Average embeddings of words within same TR
        - Apply PCA (Caucheteux & King 2022)
        - Apply HRF convolution (Brennan et al. 2016)

        Args:
            annotation: Dict with 'embedding_loader' key
            section: Section number (1-9)
            n_trs: Number of TRs
            tr: Repetition time

        Returns:
            Aligned embeddings, shape (n_trs, n_components)
        """
        loader = annotation['embedding_loader']
        embedding_type = annotation['target']  # 'glove' or 'bert'

        # Use the EmbeddingLoader which handles:
        # 1. Loading embeddings
        # 2. Aligning to TRs
        # 3. PCA
        # 4. HRF convolution
        aligned = loader.get_aligned_embeddings(
            embedding_type=embedding_type,
            section=section,
            n_trs=n_trs,
            tr=tr,
            n_components=self.n_components,
            apply_hrf=self.apply_hrf_to_embedding,
            hrf_model=self.hrf_model,
        )

        return aligned

    def _align_with_shift(
        self,
        times: np.ndarray,
        values: np.ndarray,
        n_trs: int,
        tr: float,
    ) -> np.ndarray:
        """Align using simple time shift method.

        단순 shift 방식:
        - fMRI 시점 t의 데이터는 자극 시점 (t - hrf_delay)에 대응
        - 빠르고 직관적이지만, HRF shape를 고려하지 않음

        Args:
            times: Annotation time points
            values: Annotation values
            n_trs: Number of TRs
            tr: Repetition time

        Returns:
            Aligned values at TR resolution
        """
        aligned = np.zeros(n_trs)

        for t in range(n_trs):
            # fMRI 시점 t에서 HRF delay를 빼서 자극 시점 계산
            stim_time = t * tr - self.hrf_delay

            # 자극 시작 전이면 0부터 시작
            if stim_time < 0:
                stim_time = 0

            tr_start = stim_time
            tr_end = stim_time + tr

            # 해당 시간 구간의 annotation 값들 찾기
            mask = (times >= tr_start) & (times < tr_end)

            if mask.sum() > 0:
                # 선택된 집계 방법으로 값 계산
                aligned[t] = self._aggregate(values[mask])
            else:
                # 데이터 없으면 이전 값 사용
                if t > 0:
                    aligned[t] = aligned[t - 1]
                else:
                    aligned[t] = 0.0

        return aligned

    def _align_with_convolution(
        self,
        times: np.ndarray,
        values: np.ndarray,
        n_trs: int,
        tr: float,
    ) -> np.ndarray:
        """Align using HRF convolution method (GLM-style).

        Convolution 방식:
        1. 고해상도 자극 신호 생성 (annotation → continuous signal)
        2. HRF kernel과 convolution
        3. TR 해상도로 downsampling

        Temporal Derivative (include_derivative=True):
        - HRF와 derivative 둘 다 convolve
        - 뇌 영역별 HRF 타이밍 변동 보정
        - 반환: (n_trs, 2) - [HRF_convolved, derivative_convolved]

        이 방식은 HRF의 전체 shape를 고려하므로 더 정확함.

        Args:
            times: Annotation time points
            values: Annotation values
            n_trs: Number of TRs
            tr: Repetition time

        Returns:
            - include_derivative=False: (n_trs,) aligned values
            - include_derivative=True: (n_trs, 2) [HRF, derivative]
        """
        # 1. 고해상도 신호 생성 (100Hz, 10ms resolution)
        oversampling = 50  # samples per TR
        dt = tr / oversampling  # time step for high-res signal
        total_time = n_trs * tr
        n_samples = int(total_time / dt)

        # 고해상도 시간축
        high_res_times = np.arange(n_samples) * dt

        # 고해상도 자극 신호 (annotation을 interpolate)
        high_res_signal = self._interpolate_to_high_res(
            times, values, high_res_times
        )

        # 2. HRF kernel 생성
        hrf_kernel = self._get_hrf_kernel(tr, oversampling)

        if self.include_derivative:
            # HRF와 derivative 둘 다 사용
            hrf, derivative = hrf_kernel

            # 3. Convolution (HRF + derivative)
            convolved_hrf = np.convolve(high_res_signal, hrf, mode='full')[:n_samples]
            convolved_deriv = np.convolve(high_res_signal, derivative, mode='full')[:n_samples]

            # 4. TR 해상도로 downsampling (2채널)
            aligned = np.zeros((n_trs, 2))
            for t in range(n_trs):
                start_idx = t * oversampling
                end_idx = (t + 1) * oversampling
                if end_idx <= len(convolved_hrf):
                    aligned[t, 0] = self._aggregate(convolved_hrf[start_idx:end_idx])
                    aligned[t, 1] = self._aggregate(convolved_deriv[start_idx:end_idx])
                else:
                    if start_idx < len(convolved_hrf):
                        aligned[t, 0] = convolved_hrf[start_idx:].mean()
                        aligned[t, 1] = convolved_deriv[start_idx:].mean()
        else:
            # HRF만 사용
            hrf = hrf_kernel

            # 3. Convolution
            convolved = np.convolve(high_res_signal, hrf, mode='full')[:n_samples]

            # 4. TR 해상도로 downsampling
            aligned = np.zeros(n_trs)
            for t in range(n_trs):
                start_idx = t * oversampling
                end_idx = (t + 1) * oversampling
                if end_idx <= len(convolved):
                    aligned[t] = self._aggregate(convolved[start_idx:end_idx])
                else:
                    aligned[t] = convolved[start_idx:].mean() if start_idx < len(convolved) else 0.0

        return aligned

    def _interpolate_to_high_res(
        self,
        times: np.ndarray,
        values: np.ndarray,
        high_res_times: np.ndarray,
    ) -> np.ndarray:
        """Interpolate annotation to high-resolution time grid.

        Args:
            times: Original annotation times
            values: Original annotation values
            high_res_times: Target high-resolution time grid

        Returns:
            Interpolated values at high resolution
        """
        from scipy import interpolate

        # 시간 범위 밖은 0으로 처리
        if len(times) == 0:
            return np.zeros_like(high_res_times)

        # Linear interpolation
        f = interpolate.interp1d(
            times, values,
            kind='linear',
            bounds_error=False,
            fill_value=0.0
        )
        return f(high_res_times)

    def _get_hrf_kernel(self, tr: float, oversampling: int = 50) -> Union[np.ndarray, Tuple[np.ndarray, np.ndarray]]:
        """Get HRF kernel for convolution.

        HRF 모델:
        - 'spm': SPM의 canonical double-gamma HRF
        - 'glover': Glover HRF (비슷하지만 약간 다른 파라미터)
        - 'fir': Finite Impulse Response (추후 구현 - R07)

        Temporal Derivative:
        - include_derivative=True면 HRF의 시간 미분도 반환
        - 뇌 영역마다 HRF 타이밍이 다를 수 있는데, derivative가 이를 보정
        - derivative가 양수면 HRF가 예상보다 빠름, 음수면 느림

        Args:
            tr: Repetition time
            oversampling: Samples per TR for high-resolution kernel

        Returns:
            - include_derivative=False: HRF kernel (1D array)
            - include_derivative=True: (HRF, derivative) tuple
        """
        # 캐시된 kernel 사용
        if self._hrf_kernel is not None:
            return self._hrf_kernel

        dt = tr / oversampling
        time_length = 32.0  # HRF duration in seconds
        t = np.arange(0, time_length, dt)

        if self.hrf_model == 'spm':
            hrf = self._spm_hrf(t)
        elif self.hrf_model == 'glover':
            hrf = self._glover_hrf(t)
        elif self.hrf_model == 'fir':
            # FIR은 데이터 기반이라 여기서는 기본 HRF 사용
            # TODO: R07에서 FIR 구현
            hrf = self._spm_hrf(t)
        else:
            hrf = self._spm_hrf(t)

        # Normalize HRF
        hrf = hrf / np.abs(hrf).sum()

        if self.include_derivative:
            # Temporal derivative: dHRF/dt
            # 뇌 영역별 HRF 타이밍 변동을 보정
            derivative = np.gradient(hrf, dt)
            # Normalize derivative
            derivative = derivative / np.abs(derivative).sum()
            self._hrf_kernel = (hrf, derivative)
        else:
            self._hrf_kernel = hrf

        return self._hrf_kernel

    def _spm_hrf(self, t: np.ndarray) -> np.ndarray:
        """SPM canonical double-gamma HRF.

        SPM의 canonical HRF:
        - 첫 번째 gamma: positive peak at ~6s
        - 두 번째 gamma: negative undershoot at ~16s

        Parameters (SPM defaults):
        - peak delay: 6s
        - undershoot delay: 16s
        - peak dispersion: 1
        - undershoot dispersion: 1
        - peak/undershoot ratio: 6

        Args:
            t: Time points in seconds

        Returns:
            HRF values at each time point
        """
        from scipy.stats import gamma as gamma_dist

        # SPM default parameters
        peak_delay = 6.0
        undershoot_delay = 16.0
        peak_dispersion = 1.0
        undershoot_dispersion = 1.0
        ratio = 6.0

        # Double gamma function
        peak = gamma_dist.pdf(t, peak_delay / peak_dispersion, scale=peak_dispersion)
        undershoot = gamma_dist.pdf(t, undershoot_delay / undershoot_dispersion, scale=undershoot_dispersion)

        hrf = peak - undershoot / ratio

        return hrf

    def _glover_hrf(self, t: np.ndarray) -> np.ndarray:
        """Glover HRF model.

        Glover (1999)의 HRF 모델:
        - SPM과 비슷하지만 약간 다른 파라미터
        - 더 빠른 peak (~5s)

        Args:
            t: Time points in seconds

        Returns:
            HRF values at each time point
        """
        from scipy.stats import gamma as gamma_dist

        # Glover parameters
        peak_delay = 5.4
        undershoot_delay = 10.8
        peak_dispersion = 0.9
        undershoot_dispersion = 0.9
        ratio = 6.0

        peak = gamma_dist.pdf(t, peak_delay / peak_dispersion, scale=peak_dispersion)
        undershoot = gamma_dist.pdf(t, undershoot_delay / undershoot_dispersion, scale=undershoot_dispersion)

        hrf = peak - undershoot / ratio

        return hrf

    def _aggregate(self, values: np.ndarray) -> float:
        """Aggregate values using the configured method.

        Args:
            values: Array of values to aggregate

        Returns:
            Single aggregated value
        """
        if len(values) == 0:
            return 0.0

        if self.aggregation == 'mean':
            return values.mean()
        elif self.aggregation == 'max':
            return values.max()
        elif self.aggregation == 'median':
            return np.median(values)
        elif self.aggregation == 'sum':
            return values.sum()
        else:
            return values.mean()  # fallback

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
        elif self.target in SYNTACTIC_TARGETS:
            return 'semantic'  # Syntactic complexity (Brennan et al., 2016)
        elif self.target in EMBEDDING_TARGETS:
            return 'semantic'  # Word embeddings (Caucheteux & King 2022)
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
            'top_down': 'SyntaxTopDown',
            'bottom_up': 'SyntaxBottomUp',
            'left_corner': 'SyntaxLeftCorner',
            'glove': 'GloVeEmbedding',
            'bert': 'BERTEmbedding',
        }
        return f"{target_names.get(self.target, self.target)}Prediction"

    def get_config(self) -> Dict[str, Any]:
        """Return task configuration."""
        config = super().get_config()
        config.update({
            'target': self.target,
            'feature_method': self.feature_method,
            # HRF correction settings
            'hrf_method': self.hrf_method,
            'hrf_delay': self.hrf_delay,
            'hrf_model': self.hrf_model,
            'include_derivative': self.include_derivative,
            # Aggregation settings
            'aggregation': self.aggregation,
            'annotation_dir': str(self.annotation_dir),
            # Embedding-specific settings (only for embedding targets)
            'n_components': self.n_components,
            'apply_hrf_to_embedding': self.apply_hrf_to_embedding,
        })
        return config
