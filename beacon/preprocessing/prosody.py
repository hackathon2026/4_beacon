"""Prosody feature preprocessing for fMRI encoding/decoding.

This module implements standard preprocessing methods for aligning prosody
features (F0, intensity) to fMRI data, following top-tier neuroscience publications.

Methods:
    - FIR (Finite Impulse Response): Multiple time delays for voxel-specific HRF
    - HRF Convolution: Canonical double-gamma hemodynamic response function

References:
    - VEM Tutorial (MIT Press, 2025): https://doi.org/10.1162/imag_a_00575
    - Scientific Data (2023): https://doi.org/10.1038/s41597-023-02437-z
    - Frontiers in Neuroscience (2022): https://doi.org/10.3389/fnins.2022.843988
"""

from typing import List, Optional, Tuple, Union
import numpy as np
from scipy.signal import resample
from scipy.stats import gamma as gamma_dist
from scipy.ndimage import uniform_filter1d


class ProsodyPreprocessor:
    """Standard prosody preprocessing for fMRI encoding/decoding.

    Handles temporal alignment between high-resolution audio features (100Hz)
    and low-resolution fMRI data (0.5Hz, TR=2s).

    Example:
        >>> preprocessor = ProsodyPreprocessor(tr=2.0, method="fir")
        >>> f0_processed = preprocessor.process_f0(f0_100hz, n_trs=282)
        >>> # Output shape: (282, 4) for FIR with 4 delays
    """

    def __init__(
        self,
        tr: float = 2.0,
        method: str = "fir",
        fir_delays: List[int] = [1, 2, 3, 4],
        normalize: bool = True,
        handle_unvoiced: str = "interpolate",
        input_sr: int = 100,
    ):
        """Initialize ProsodyPreprocessor.

        Args:
            tr: fMRI repetition time in seconds
            method: Temporal alignment method ("fir" or "hrf")
            fir_delays: List of delays in TR units (e.g., [1,2,3,4] = 2,4,6,8s)
            normalize: Whether to z-score normalize features
            handle_unvoiced: How to handle unvoiced segments ("interpolate", "zero", "mask")
            input_sr: Input sample rate in Hz (default: 100Hz for Praat output)
        """
        self.tr = tr
        self.method = method
        self.fir_delays = fir_delays
        self.normalize = normalize
        self.handle_unvoiced = handle_unvoiced
        self.input_sr = input_sr

        # Precompute HRF if using convolution method
        if method == "hrf":
            self._hrf = self._create_canonical_hrf()

    def _create_canonical_hrf(self, duration: float = 32.0) -> np.ndarray:
        """Create SPM canonical double-gamma HRF at input sample rate.

        Args:
            duration: HRF duration in seconds

        Returns:
            HRF array at input sample rate
        """
        n_samples = int(duration * self.input_sr)
        t = np.arange(n_samples) / self.input_sr

        # SPM canonical HRF parameters
        peak_delay = 6.0
        undershoot_delay = 16.0
        peak_dispersion = 1.0
        undershoot_dispersion = 1.0
        ratio = 6.0

        # Double gamma function
        peak = gamma_dist.pdf(t, peak_delay / peak_dispersion, scale=peak_dispersion)
        undershoot = gamma_dist.pdf(t, undershoot_delay / undershoot_dispersion, scale=undershoot_dispersion)

        hrf = peak - undershoot / ratio

        # Normalize to unit peak
        hrf = hrf / np.max(np.abs(hrf))

        return hrf

    def _interpolate_unvoiced(self, f0: np.ndarray) -> np.ndarray:
        """Interpolate unvoiced segments (f0=0) for continuity.

        Args:
            f0: F0 array with 0 for unvoiced segments

        Returns:
            F0 array with interpolated unvoiced segments
        """
        f0_interp = f0.copy()
        voiced_mask = f0 > 0

        if not voiced_mask.any():
            return f0_interp

        # Get voiced indices and values
        voiced_indices = np.where(voiced_mask)[0]
        voiced_values = f0[voiced_mask]

        # Interpolate unvoiced segments
        unvoiced_indices = np.where(~voiced_mask)[0]
        if len(unvoiced_indices) > 0 and len(voiced_indices) > 1:
            f0_interp[unvoiced_indices] = np.interp(
                unvoiced_indices, voiced_indices, voiced_values
            )

        return f0_interp

    def _lanczos_downsample(self, x: np.ndarray, target_length: int) -> np.ndarray:
        """Downsample using Lanczos-like interpolation (via FFT resampling).

        Args:
            x: High-resolution input array
            target_length: Target number of samples (TRs)

        Returns:
            Downsampled array
        """
        if len(x) == target_length:
            return x

        return resample(x, target_length)

    def _create_fir_delays(self, features: np.ndarray) -> np.ndarray:
        """Create FIR delay matrix for encoding models.

        The FIR model accounts for hemodynamic delay by creating multiple
        delayed copies of the features. Each voxel can learn its own
        optimal combination of delays (effective HRF estimation).

        Args:
            features: (T,) or (T, D) feature array at TR resolution

        Returns:
            (T, D * n_delays) delayed feature matrix
        """
        if features.ndim == 1:
            features = features[:, None]

        T, D = features.shape
        n_delays = len(self.fir_delays)
        delayed = np.zeros((T, D * n_delays), dtype=np.float32)

        for i, delay in enumerate(self.fir_delays):
            if delay == 0:
                delayed[:, i*D:(i+1)*D] = features
            elif delay < T:
                # Shift features backward in time (stimulus precedes BOLD response)
                delayed[delay:, i*D:(i+1)*D] = features[:-delay]
                # Zero-pad the beginning (no stimulus before recording started)

        return delayed

    def _convolve_with_hrf(self, features_highres: np.ndarray, n_trs: int) -> np.ndarray:
        """Convolve features with canonical HRF and downsample to TR resolution.

        Args:
            features_highres: Features at input sample rate
            n_trs: Target number of TRs

        Returns:
            Convolved and downsampled features
        """
        # Convolve with HRF
        convolved = np.convolve(features_highres, self._hrf, mode='full')
        convolved = convolved[:len(features_highres)]

        # Downsample to TR resolution
        return self._lanczos_downsample(convolved, n_trs)

    def process_f0(
        self,
        f0_highres: np.ndarray,
        n_trs: int,
        log_transform: bool = True,
    ) -> np.ndarray:
        """Process F0 from high resolution to TR resolution with HRF correction.

        Pipeline:
            1. Handle unvoiced segments (interpolate/zero/mask)
            2. Optional log transform for perceptual scaling
            3. Z-score normalization (optional)
            4. Downsample with Lanczos filter
            5. Apply temporal alignment (FIR delays or HRF convolution)

        Args:
            f0_highres: F0 at input sample rate (0 for unvoiced)
            n_trs: Target number of TRs
            log_transform: Whether to apply log transform

        Returns:
            Processed F0 at TR resolution
            - Shape (n_trs, n_delays) for FIR method
            - Shape (n_trs,) for HRF method
        """
        f0 = f0_highres.copy().astype(np.float32)

        # 1. Handle unvoiced segments
        if self.handle_unvoiced == "interpolate":
            f0 = self._interpolate_unvoiced(f0)
        elif self.handle_unvoiced == "zero":
            pass  # Keep zeros
        # "mask" would require returning a mask array

        # 2. Log transform
        if log_transform:
            f0 = np.log(f0 + 1e-8)

        # 3. Normalize
        if self.normalize:
            mean = f0.mean()
            std = f0.std()
            if std > 0:
                f0 = (f0 - mean) / std

        # 4 & 5. Temporal alignment
        if self.method == "fir":
            # Downsample first, then create delays
            f0_tr = self._lanczos_downsample(f0, n_trs)
            return self._create_fir_delays(f0_tr)
        else:  # hrf
            # Convolve at high resolution, then downsample
            return self._convolve_with_hrf(f0, n_trs)

    def process_intensity(
        self,
        intensity_highres: np.ndarray,
        n_trs: int,
        to_db: bool = True,
    ) -> np.ndarray:
        """Process intensity from high resolution to TR resolution.

        Args:
            intensity_highres: Intensity at input sample rate
            n_trs: Target number of TRs
            to_db: Whether to convert to dB scale

        Returns:
            Processed intensity at TR resolution
            - Shape (n_trs, n_delays) for FIR method
            - Shape (n_trs,) for HRF method
        """
        intensity = intensity_highres.copy().astype(np.float32)

        # 1. Convert to dB
        if to_db:
            intensity = 20 * np.log10(intensity + 1e-8)

        # 2. Normalize
        if self.normalize:
            mean = intensity.mean()
            std = intensity.std()
            if std > 0:
                intensity = (intensity - mean) / std

        # 3 & 4. Temporal alignment
        if self.method == "fir":
            intensity_tr = self._lanczos_downsample(intensity, n_trs)
            return self._create_fir_delays(intensity_tr)
        else:  # hrf
            return self._convolve_with_hrf(intensity, n_trs)

    def process_envelope(
        self,
        envelope_highres: np.ndarray,
        n_trs: int,
    ) -> np.ndarray:
        """Process speech envelope from high resolution to TR resolution.

        Args:
            envelope_highres: Speech envelope at input sample rate
            n_trs: Target number of TRs

        Returns:
            Processed envelope at TR resolution
        """
        envelope = envelope_highres.copy().astype(np.float32)

        # Normalize
        if self.normalize:
            mean = envelope.mean()
            std = envelope.std()
            if std > 0:
                envelope = (envelope - mean) / std

        # Temporal alignment
        if self.method == "fir":
            envelope_tr = self._lanczos_downsample(envelope, n_trs)
            return self._create_fir_delays(envelope_tr)
        else:
            return self._convolve_with_hrf(envelope, n_trs)


def load_prosody_for_section(
    prosody_df,
    section: int,
    n_trs: int,
    method: str = "fir",
    fir_delays: List[int] = [1, 2, 3, 4],
    tr: float = 2.0,
) -> Tuple[np.ndarray, np.ndarray]:
    """Load and preprocess prosody features for a specific section.

    Convenience function for loading prosody data from a DataFrame.

    Args:
        prosody_df: DataFrame with columns [time, f0, intensity, section]
        section: Section number to extract
        n_trs: Number of TRs in the fMRI data
        method: Preprocessing method ("fir" or "hrf")
        fir_delays: FIR delay values in TRs
        tr: Repetition time in seconds

    Returns:
        Tuple of (f0_processed, intensity_processed)
    """
    # Extract section data
    section_df = prosody_df[prosody_df['section'] == section].copy()
    section_df = section_df.sort_values('time')

    f0_100hz = section_df['f0'].values
    intensity_100hz = section_df['intensity'].values

    # Create preprocessor
    preprocessor = ProsodyPreprocessor(
        tr=tr,
        method=method,
        fir_delays=fir_delays,
        normalize=True,
        handle_unvoiced="interpolate",
        input_sr=100,
    )

    # Process features
    f0_processed = preprocessor.process_f0(f0_100hz, n_trs)
    intensity_processed = preprocessor.process_intensity(intensity_100hz, n_trs)

    return f0_processed, intensity_processed
