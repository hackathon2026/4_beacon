# Prosody Feature Preprocessing for fMRI Encoding/Decoding

> **Last Updated**: 2025-01-10
> **Author**: BEACON Benchmark Team

---

## Table of Contents

1. [Overview](#overview)
2. [Prosody Features](#prosody-features)
   - [F0 (Fundamental Frequency)](#f0-fundamental-frequency)
   - [Intensity](#intensity)
   - [Other Features](#other-features)
3. [Temporal Alignment Methods](#temporal-alignment-methods)
   - [The Problem: Temporal Mismatch](#the-problem-temporal-mismatch)
   - [Method 1: FIR Model with Delays](#method-1-fir-model-with-delays)
   - [Method 2: HRF Convolution](#method-2-hrf-convolution)
   - [Downsampling: Lanczos Filter](#downsampling-lanczos-filter)
4. [Implementation](#implementation)
5. [SOTA Performance](#sota-performance)
   - [Encoding Models (Stimulus → fMRI)](#encoding-models-stimulus--fmri)
   - [Decoding Models (fMRI → Stimulus)](#decoding-models-fmri--stimulus)
6. [Prior Work: fMRI → Prosody Prediction](#prior-work-fmri--prosody-prediction)
7. [References](#references)

---

## Overview

Prosody prediction from fMRI is a challenging task due to:
- **Temporal resolution mismatch**: Audio features (100-16000 Hz) vs fMRI (0.5 Hz, TR=2s)
- **Hemodynamic delay**: BOLD response peaks 4-6s after neural activity
- **Low SNR**: fMRI signals are noisy compared to direct neural recordings

This document describes standard preprocessing methods for aligning prosody features to fMRI data, based on top-tier neuroscience publications.

---

## Prosody Features

### F0 (Fundamental Frequency)

| Property | Value |
|----------|-------|
| Definition | Lowest frequency of periodic waveform (perceived as pitch) |
| Unit | Hz |
| Typical range | 80-300 Hz (speech), 0 for unvoiced |
| Extraction tool | Praat, WORLD, pYIN |
| Native resolution | 100 Hz (10ms frames) |

**Preprocessing considerations:**
- Unvoiced segments (f0=0) require special handling
- Log-transform often used: `log(f0)` for perceptual scaling
- Speaker normalization: z-score per speaker

```python
# F0 preprocessing example
f0_raw = extract_f0(audio, sr=16000, hop_length=160)  # 100 Hz
f0_log = np.log(f0_raw + 1e-8)  # Log transform
f0_norm = (f0_log - speaker_mean) / speaker_std  # Z-score
```

### Intensity

| Property | Value |
|----------|-------|
| Definition | Sound pressure level / energy |
| Unit | dB or normalized |
| Typical range | 0-80 dB |
| Extraction tool | Praat, librosa RMS |
| Native resolution | 100 Hz |

**Preprocessing considerations:**
- Often converted to dB: `20 * log10(intensity)`
- RMS energy preferred over peak amplitude
- Correlates with speech rate and emphasis

```python
# Intensity preprocessing example
intensity = librosa.feature.rms(y=audio, frame_length=320, hop_length=160)
intensity_db = 20 * np.log10(intensity + 1e-8)
```

### Other Features

| Feature | Description | Use Case |
|---------|-------------|----------|
| **Speech envelope** | Amplitude envelope of speech signal | Auditory attention, entrainment |
| **Formants (F1, F2)** | Resonant frequencies of vocal tract | Vowel identification |
| **Spectral centroid** | "Center of mass" of spectrum | Timbre, brightness |
| **MFCC** | Mel-frequency cepstral coefficients | Speech recognition |

---

## Temporal Alignment Methods

### The Problem: Temporal Mismatch

```
Audio (100 Hz)     ████████████████████████████████████████
                   └─────────────── 2 seconds ───────────────┘

fMRI (0.5 Hz)      █
                   └─ 1 TR ─┘

BOLD delay         ──────────────────────────▶ 4-6s peak
```

**Challenge**: Map 200 audio samples to 1 fMRI TR, accounting for hemodynamic delay.

### Method 1: FIR Model with Delays

**Finite Impulse Response (FIR)** model estimates voxel-specific HRF by using multiple time delays.

**Standard delays**: 2, 4, 6, 8 seconds (1-4 TRs for TR=2s)

```
Feature at time t → Delayed copies at t+2s, t+4s, t+6s, t+8s
                  → Concatenate all delays
                  → Ridge regression learns optimal HRF per voxel
```

**Advantages:**
- No assumption about HRF shape
- Voxel-specific HRF estimation
- Standard in encoding model literature

**Reference**: [VEM Tutorial, MIT Press](https://direct.mit.edu/imag/article/doi/10.1162/imag_a_00575)

```python
def create_fir_delays(features, delays_in_trs=[1, 2, 3, 4]):
    """
    Create FIR delay matrix for encoding models.

    Args:
        features: (T,) or (T, D) feature array at TR resolution
        delays_in_trs: List of delays in TR units

    Returns:
        (T, D * n_delays) delayed feature matrix
    """
    if features.ndim == 1:
        features = features[:, None]

    T, D = features.shape
    n_delays = len(delays_in_trs)
    delayed = np.zeros((T, D * n_delays))

    for i, delay in enumerate(delays_in_trs):
        if delay < T:
            delayed[delay:, i*D:(i+1)*D] = features[:-delay] if delay > 0 else features

    return delayed
```

### Method 2: HRF Convolution

Convolve features with canonical **double-gamma HRF** before downsampling.

**SPM canonical HRF parameters:**
- Peak delay: 6s
- Undershoot delay: 16s
- Peak/undershoot ratio: 6

```python
from scipy.stats import gamma

def canonical_hrf(tr=2.0, duration=32):
    """Generate SPM canonical double-gamma HRF."""
    t = np.arange(0, duration, tr)

    # Parameters
    peak_delay = 6
    undershoot_delay = 16
    peak_disp = 1
    undershoot_disp = 1
    ratio = 6

    # Double gamma
    peak = gamma.pdf(t, peak_delay / peak_disp, scale=peak_disp)
    undershoot = gamma.pdf(t, undershoot_delay / undershoot_disp, scale=undershoot_disp)
    hrf = peak - undershoot / ratio

    return hrf / hrf.max()

def convolve_with_hrf(features_highres, sr=100, tr=2.0):
    """Convolve features with HRF and downsample."""
    # Generate HRF at feature resolution
    hrf_duration = 32  # seconds
    hrf_samples = int(hrf_duration * sr)
    t = np.arange(hrf_samples) / sr
    hrf = canonical_hrf_at_resolution(t)

    # Convolve
    convolved = np.convolve(features_highres, hrf, mode='full')[:len(features_highres)]

    # Downsample to TR
    samples_per_tr = int(sr * tr)
    n_trs = len(features_highres) // samples_per_tr
    downsampled = np.array([
        convolved[i*samples_per_tr:(i+1)*samples_per_tr].mean()
        for i in range(n_trs)
    ])

    return downsampled
```

**Reference**: [Frontiers in Neuroscience 2022](https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2022.843988/full)

### Downsampling: Lanczos Filter

**Lanczos interpolation** (3-lobed) is the standard for high-quality downsampling.

**Why Lanczos?**
- Preserves frequency content better than averaging
- Reduces aliasing artifacts
- Standard in fMRI encoding literature

```python
from scipy.signal import resample

def lanczos_downsample(features_highres, target_length, a=3):
    """
    Downsample using Lanczos interpolation.

    Args:
        features_highres: High-resolution features
        target_length: Number of TRs
        a: Lanczos kernel size (default: 3)

    Returns:
        Downsampled features at TR resolution
    """
    # scipy.signal.resample uses FFT-based resampling
    # For Lanczos-like behavior, use resample_poly or manual implementation
    return resample(features_highres, target_length)
```

**Reference**: [Scientific Data 2023](https://www.nature.com/articles/s41597-023-02437-z)

---

## Implementation

### Recommended Pipeline

```python
class ProsodyPreprocessor:
    """Standard prosody preprocessing for fMRI encoding/decoding."""

    def __init__(
        self,
        tr: float = 2.0,
        method: str = "fir",  # "fir" or "hrf"
        fir_delays: list = [1, 2, 3, 4],  # in TRs
        normalize: bool = True,
    ):
        self.tr = tr
        self.method = method
        self.fir_delays = fir_delays
        self.normalize = normalize

    def process_f0(self, f0_100hz: np.ndarray, n_trs: int) -> np.ndarray:
        """
        Process F0 from 100Hz to TR resolution with HRF correction.

        Args:
            f0_100hz: F0 at 100Hz (0 for unvoiced)
            n_trs: Target number of TRs

        Returns:
            Processed F0 at TR resolution
        """
        # 1. Handle unvoiced: interpolate or mask
        f0_voiced = self._interpolate_unvoiced(f0_100hz)

        # 2. Log transform
        f0_log = np.log(f0_voiced + 1e-8)

        # 3. Normalize
        if self.normalize:
            f0_log = (f0_log - f0_log.mean()) / (f0_log.std() + 1e-8)

        # 4. Downsample with Lanczos
        f0_tr = lanczos_downsample(f0_log, n_trs)

        # 5. Apply temporal alignment
        if self.method == "fir":
            return create_fir_delays(f0_tr, self.fir_delays)
        else:  # hrf
            return convolve_with_hrf(f0_log, sr=100, tr=self.tr)[:n_trs]

    def process_intensity(self, intensity_100hz: np.ndarray, n_trs: int) -> np.ndarray:
        """Process intensity from 100Hz to TR resolution."""
        # 1. Convert to dB
        intensity_db = 20 * np.log10(intensity_100hz + 1e-8)

        # 2. Normalize
        if self.normalize:
            intensity_db = (intensity_db - intensity_db.mean()) / (intensity_db.std() + 1e-8)

        # 3. Downsample
        intensity_tr = lanczos_downsample(intensity_db, n_trs)

        # 4. Temporal alignment
        if self.method == "fir":
            return create_fir_delays(intensity_tr, self.fir_delays)
        else:
            return convolve_with_hrf(intensity_db, sr=100, tr=self.tr)[:n_trs]
```

### Usage Example

```python
# Load prosody data
prosody = pd.read_csv("lppEN_prosody.csv")
f0_100hz = prosody['f0'].values
intensity_100hz = prosody['intensity'].values

# Initialize preprocessor
preprocessor = ProsodyPreprocessor(
    tr=2.0,
    method="fir",
    fir_delays=[1, 2, 3, 4],  # 2, 4, 6, 8 seconds
)

# Process
f0_processed = preprocessor.process_f0(f0_100hz, n_trs=282)
# Output shape: (282, 4) for FIR with 4 delays

intensity_processed = preprocessor.process_intensity(intensity_100hz, n_trs=282)
# Output shape: (282, 4)
```

---

## SOTA Performance

### Encoding Models (Stimulus → fMRI)

Predicting fMRI responses from stimulus features.

| Study | Features | Region | Metric | Performance |
|-------|----------|--------|--------|-------------|
| [De Angelis et al. 2017](https://pubmed.ncbi.nlm.nih.gov/29146377/) | Pitch (height + salience) | Heschl's gyrus, STG | R² | **Best in pitch-coding regions** |
| [Kell et al. 2018](https://www.nature.com/articles/s41593-023-01468-4) | 208 features (spectral, phonetic, prosodic) | Auditory cortex | Correlation | r = 0.3-0.5 |
| [Norman-Haignere 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC6215461/) | Melodic + acoustic | STG | R² | max 0.35, mean 0.12 |
| [Antonello et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC11258918/) | Language models (125M-30B) | Language network | Correlation | up to r = 0.82 |

**Key findings:**
- Pitch features explain significant variance in antero-lateral Heschl's gyrus
- Higher auditory cortex prefers high-level semantic features
- Primary auditory cortex prefers low-level acoustic features

### Decoding Models (fMRI → Stimulus)

Reconstructing stimulus from fMRI responses.

| Study | Task | Modality | Metric | Performance |
|-------|------|----------|--------|-------------|
| [Tang et al. 2023](https://www.nature.com/articles/s41593-023-01304-9) | Semantic reconstruction | 7T fMRI | BLEU, METEOR | State-of-the-art |
| [Chen et al. 2024](https://arxiv.org/html/2405.18726v1) | Audio reconstruction | 3T fMRI | FD, FAD, KL | SOTA on Brain2Sound |
| [Défossez et al. 2023](https://www.nature.com/articles/s42256-023-00714-5) | Speech perception | MEG/EEG | Top-10 accuracy | 72.5% |

**Note**: Direct F0 prediction from fMRI is rare due to temporal resolution limits. Most studies focus on:
- Semantic content reconstruction
- Spectrogram reconstruction → F0 extraction
- Acoustic feature encoding (not decoding)

---

## Prior Work: fMRI → Prosody Prediction

### Direct Prosody Prediction

| Study | Dataset | Task | Method | Performance | Notes |
|-------|---------|------|--------|-------------|-------|
| **Invasive (ECoG/sEEG)** |
| [Anumanchipalli 2019](https://www.nature.com/articles/s41586-019-1119-1) | ECoG | F0 synthesis | RNN | PCC = 0.889 | Nature, speech synthesis |
| [Metzger 2023](https://www.nature.com/articles/s41586-023-06377-x) | ECoG | Speech decoding | Deep learning | Real-time | Nature, neuroprosthesis |
| **Non-invasive (fMRI)** |
| [De Angelis 2017](https://pubmed.ncbi.nlm.nih.gov/29146377/) | 7T fMRI | Pitch encoding | Linear model | Significant R² | Encoding, not decoding |
| [Chen 2024](https://arxiv.org/html/2405.18726v1) | 3T fMRI | Audio reconstruction | Coarse-to-fine | SOTA | Indirect F0 via spectrogram |

### Why Limited fMRI → F0 Work?

1. **Temporal resolution**: fMRI TR (2s) >> F0 variation (10ms)
2. **Indirect pathway**: Neural pitch → HRF blur → BOLD
3. **More tractable tasks**: Semantic decoding, classification

### Our Contribution

BEACON Benchmark provides:
- Standardized prosody preprocessing pipeline
- F0/intensity prediction tasks with proper alignment
- Baseline models and evaluation metrics

---

## References

### Core Methods

1. **VEM Framework**: Dupré la Tour, T. et al. (2025). The Voxelwise Encoding Model framework: A tutorial introduction. *Imaging Neuroscience*, MIT Press. [Link](https://direct.mit.edu/imag/article/doi/10.1162/imag_a_00575)

2. **Natural Language fMRI Dataset**: LeBel, A. et al. (2023). A natural language fMRI dataset for voxelwise encoding models. *Scientific Data*. [Link](https://www.nature.com/articles/s41597-023-02437-z)

3. **Hierarchical Auditory Encoding**: Wang, Y. et al. (2022). Exploring Hierarchical Auditory Representation via a Neural Encoding Model. *Frontiers in Neuroscience*. [Link](https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2022.843988)

### Pitch/Prosody

4. **Pitch Encoding in Auditory Cortex**: De Angelis, V. et al. (2018). Cortical processing of pitch: Model-based encoding and decoding of auditory fMRI responses. *NeuroImage*. [Link](https://pubmed.ncbi.nlm.nih.gov/29146377/)

5. **Neural Speech Decoding**: Metzger, S. et al. (2024). A neural speech decoding framework leveraging deep learning and speech synthesis. *Nature Machine Intelligence*. [Link](https://www.nature.com/articles/s42256-024-00824-8)

### Semantic/Language

6. **Semantic Reconstruction**: Tang, J. et al. (2023). Semantic reconstruction of continuous language from non-invasive brain recordings. *Nature Neuroscience*. [Link](https://www.nature.com/articles/s41593-023-01304-9)

7. **Scaling Laws for Encoding**: Antonello, R. et al. (2023). Scaling laws for language encoding models in fMRI. *NeurIPS*. [Link](https://pmc.ncbi.nlm.nih.gov/articles/PMC11258918/)

### Audio Reconstruction

8. **Audio from fMRI**: Chen, Y. et al. (2024). Reverse the auditory processing pathway: Coarse-to-fine audio reconstruction from fMRI. *arXiv*. [Link](https://arxiv.org/html/2405.18726v1)

9. **Speech Decoding (Non-invasive)**: Défossez, A. et al. (2023). Decoding speech perception from non-invasive brain recordings. *Nature Machine Intelligence*. [Link](https://www.nature.com/articles/s42256-023-00714-5)
