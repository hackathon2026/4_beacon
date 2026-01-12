#!/usr/bin/env python3
"""
Emo-FilM fMRI-Annotation Connection Analysis
=============================================

Phase 1:   Data Loading & Validation
Phase 1.5: Preprocessing Comparison (prepro vs ppres)
Phase 2:   Core Analyses (Temporal Alignment, ISC, Correlation)
Phase 3:   Event Detection, Confusion, Frequency Analysis

Author: Claude (with Bogyeom)
Date: 2026-01-12

References:
- Nastase et al., 2019 (SCAN): ISC-based noise ceiling
- Nummenmaa et al., 2012: Temporal alignment without HRF convolution

Preprocessing Data Types:
- desc-prepro_bold: Basic preprocessing (motion correction, slice timing)
                    NO nuisance regression applied
                    Space: orig (native)

- desc-ppres_bold:  Preprocessed with residuals
                    WM/CSF regression + 6 motion parameters applied
                    Space: MNI (normalized)

For BEACON benchmark, comparing these is crucial to understand:
1. How much signal is removed by nuisance regression?
2. Does regression improve or hurt emotion prediction?
3. What is the optimal preprocessing strategy?
"""

import os
import sys
import json
import gzip
import warnings
from pathlib import Path
from typing import Dict, List, Tuple, Optional

import numpy as np
import pandas as pd
import nibabel as nib
from scipy import stats, signal
from scipy.interpolate import interp1d
from scipy.cluster.hierarchy import linkage, fcluster, dendrogram
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings('ignore')

# ============================================================
# Configuration
# ============================================================

# Data paths
BRAIN_DATA_DIR = Path("/storage/bigdata/Emo-FilM/brain_data")
ANNOTATION_DIR = Path("/storage/bigdata/Emo-FilM/annotations/derivatives")
PREPROCESSING_DIR = BRAIN_DATA_DIR / "derivatives" / "preprocessing"

# Output paths
OUTPUT_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/docs/datasets/emofilm/fmri_eda_results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
RESULTS_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/results/emofilm")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# Scan parameters
TR = 1.3  # seconds
ANNOTATION_RATE = 1.0  # Hz (1 sample per second)

# ============================================================
# Temporal Alignment Constants (from events.tsv analysis)
# ============================================================
# Emo-FilM dataset structure:
#   - Each fMRI scan includes: Pre-rest (~90s) + Film + Post-rest (~90s)
#   - Annotation only covers the Film portion
#   - events.tsv contains exact timing: onset, duration, trial_type
#
# Example (BigBuckBunny):
#   onset=2.8s,   duration=90s,  trial_type=rest   (Pre-rest)
#   onset=93.8s,  duration=490s, trial_type=film   (Film - matches annotation!)
#   onset=584.9s, duration=90s,  trial_type=rest   (Post-rest)
#
# Solution: Extract only the 'film' portion of fMRI to align with annotation
# ============================================================

# Film information (from task-proposal)
FILM_INFO = {
    'AfterTheRain': {'session': 2, 'genre': 'Drama'},
    'BetweenViewings': {'session': 3, 'genre': 'Experimental'},
    'BigBuckBunny': {'session': 1, 'genre': 'Comedy'},
    'Chatter': {'session': 3, 'genre': 'Thriller'},
    'FirstBite': {'session': 1, 'genre': 'Comedy'},
    'LessonLearned': {'session': 2, 'genre': 'Drama'},
    'Payload': {'session': 2, 'genre': 'Thriller'},
    'Sintel': {'session': 4, 'genre': 'Drama'},
    'Spaceman': {'session': 3, 'genre': 'Sci-Fi'},
    'Superhero': {'session': 4, 'genre': 'Comedy'},
    'TearsOfSteel': {'session': 4, 'genre': 'Sci-Fi'},
    'TheSecretNumber': {'session': 2, 'genre': 'Thriller'},
    'ToClaireFromSonny': {'session': 3, 'genre': 'Drama'},
    'YouAgain': {'session': 1, 'genre': 'Drama'}
}

# Emotion variable names (50 items from CPM)
VARIABLE_NAMES = [
    'Standards', 'PleasantSelf', 'SocialNorms', 'PleasantOther', 'GoalsOther',
    'Controlled', 'Predictable', 'Suddenly', 'Agent', 'Urgency',  # Appraisal (10)
    'Lips', 'Tears', 'Eyebrows', 'Smile', 'Frown',  # Motor Expression (5)
    'Stop', 'Undo', 'Repeat', 'Oppose', 'Attention',
    'Tackle', 'Command', 'Support', 'Move', 'Care',  # Motivation (10)
    'Bad', 'Good', 'Calm', 'Strong', 'IntenseEmotion',  # Feeling (5)
    'Alert', 'AtEase', 'Muscle', 'Heartrate', 'Throat', 'Stomach', 'Warm',  # Physiological (7)
    'Anger', 'Guilt', 'WarmHeartedness', 'Disgust', 'Happiness', 'Fear',
    'Regard', 'Anxiety', 'Satisfaction', 'Pride', 'Surprise', 'Love', 'Sad'  # Discrete Emotion (13)
]

# Domain mapping
DOMAIN_MAPPING = {
    'Appraisal': list(range(0, 10)),
    'Motor Expression': list(range(10, 15)),
    'Motivation': list(range(15, 25)),
    'Feeling': list(range(25, 30)),
    'Physiological': list(range(30, 37)),
    'Discrete Emotion': list(range(37, 50))
}

# Key emotions for focused analysis
KEY_EMOTIONS = ['Good', 'Bad', 'Happiness', 'Sad', 'Fear', 'Anxiety', 'Calm', 'IntenseEmotion']

# Visualization settings
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 150
plt.rcParams['font.size'] = 10

# ============================================================
# Phase 1: Data Loading Functions
# ============================================================

def get_subjects() -> List[str]:
    """Get list of available subjects"""
    subjects = []
    for d in PREPROCESSING_DIR.iterdir():
        if d.is_dir() and d.name.startswith('sub-'):
            subjects.append(d.name)
    return sorted(subjects)


def find_film_session(subject: str, film: str) -> Optional[int]:
    """Find which session a film is in for a given subject

    Note: Emo-FilM uses a counterbalanced design where each subject
    saw different films in different sessions.

    Args:
        subject: Subject ID (e.g., 'sub-S01')
        film: Film name (e.g., 'BigBuckBunny')

    Returns:
        Session number (1-4) or None if not found
    """
    for session in [1, 2, 3, 4]:
        func_dir = PREPROCESSING_DIR / subject / f"ses-{session}" / "func"
        pattern = f"{subject}_ses-{session}_task-{film}_space-MNI_desc-ppres_bold.nii.gz"
        if (func_dir / pattern).exists():
            return session
    return None


def get_fmri_path(subject: str, session: int, film: str) -> Optional[Path]:
    """Get path to preprocessed fMRI file"""
    func_dir = PREPROCESSING_DIR / subject / f"ses-{session}" / "func"
    pattern = f"{subject}_ses-{session}_task-{film}_space-MNI_desc-ppres_bold.nii.gz"
    fpath = func_dir / pattern
    return fpath if fpath.exists() else None


def get_fmri_path_auto(subject: str, film: str) -> Optional[Tuple[Path, int]]:
    """Get path to preprocessed fMRI file, automatically finding the session

    This handles the counterbalanced design where each subject saw
    different films in different sessions.

    Args:
        subject: Subject ID (e.g., 'sub-S01')
        film: Film name (e.g., 'BigBuckBunny')

    Returns:
        Tuple of (path, session) or None if not found
    """
    session = find_film_session(subject, film)
    if session is None:
        return None
    fpath = get_fmri_path(subject, session, film)
    if fpath is not None:
        return (fpath, session)
    return None


def load_fmri(fpath: Path) -> Tuple[np.ndarray, np.ndarray]:
    """Load fMRI data from NIfTI file

    Returns:
        data: (n_timepoints, n_voxels) array
        affine: 4x4 transformation matrix
    """
    img = nib.load(fpath)
    data = img.get_fdata()  # (x, y, z, t)
    affine = img.affine

    # Reshape to (t, voxels)
    n_t = data.shape[-1]
    data_2d = data.reshape(-1, n_t).T  # (n_timepoints, n_voxels)

    return data_2d, affine


def load_annotation(film: str) -> pd.DataFrame:
    """Load annotation data for a film

    Returns:
        DataFrame with 50 emotion variables, indexed by time (seconds)
    """
    fpath = ANNOTATION_DIR / f"Annot_{film}_stim.tsv.gz"
    with gzip.open(fpath, 'rt') as f:
        data = pd.read_csv(f, sep='\t', header=None)
    data.columns = VARIABLE_NAMES
    data.index = range(len(data))  # Time in seconds
    data.index.name = 'time_sec'
    return data


def get_events_path(subject: str, session: int, film: str) -> Optional[Path]:
    """Get path to events.tsv file for a specific scan

    The events.tsv file contains timing information:
    - Pre-rest period (onset, duration)
    - Film period (onset, duration) <- This is what we need!
    - Post-rest period (onset, duration)

    Note: Due to a data issue, sub-S01 is missing events.tsv for
    BetweenViewings, Spaceman, and ToClaireFromSonny. In this case,
    we fall back to another subject's events file (timing is identical).

    Args:
        subject: Subject ID (e.g., 'sub-S01')
        session: Session number (1-4)
        film: Film name (e.g., 'BigBuckBunny')

    Returns:
        Path to events.tsv or None if not found
    """
    # First try the requested subject
    func_dir = BRAIN_DATA_DIR / subject / f"ses-{session}" / "func"
    pattern = f"{subject}_ses-{session}_task-scan_acq-{film}_events.tsv"
    fpath = func_dir / pattern
    if fpath.exists():
        return fpath

    # Fallback: Try to find events.tsv from any other subject
    # (timing is identical across subjects for the same film)
    # This handles sub-S01 missing events for BetweenViewings, Spaceman, ToClaireFromSonny
    import glob
    search_pattern = str(BRAIN_DATA_DIR / "sub-*" / "ses-*" / "func" / f"*task-scan_acq-{film}_events.tsv")
    matches = glob.glob(search_pattern)
    if matches:
        fallback_path = Path(matches[0])
        print(f"    Note: Using fallback events.tsv from {fallback_path.parent.parent.parent.name}", flush=True)
        return fallback_path

    return None


def load_events(subject: str, session: int, film: str) -> Optional[Dict]:
    """Load and parse events.tsv to extract film timing information

    This is CRITICAL for proper fMRI-Annotation alignment!

    The events.tsv structure:
    ┌─────────────┬──────────┬────────────┐
    │   onset     │ duration │ trial_type │
    ├─────────────┼──────────┼────────────┤
    │   2.8       │   90.0   │   rest     │  <- Pre-rest (ignore)
    │  93.8       │  490.0   │   film     │  <- Film (EXTRACT THIS!)
    │ 584.9       │   90.0   │   rest     │  <- Post-rest (ignore)
    └─────────────┴──────────┴────────────┘

    Args:
        subject: Subject ID
        session: Session number
        film: Film name

    Returns:
        Dict with film timing info:
        {
            'film_onset_sec': float,    # When film starts in fMRI scan
            'film_duration_sec': float, # Film duration (should match annotation)
            'film_onset_tr': int,       # Film onset in TR units
            'film_n_trs': int,          # Number of TRs during film
            'pre_rest_duration': float, # Pre-rest duration (for reference)
            'post_rest_duration': float # Post-rest duration (for reference)
        }
    """
    events_path = get_events_path(subject, session, film)
    if events_path is None:
        return None

    try:
        df = pd.read_csv(events_path, sep='\t')

        # Extract film timing
        film_row = df[df['trial_type'] == 'film'].iloc[0]
        film_onset_sec = float(film_row['onset'])
        film_duration_sec = float(film_row['duration'])

        # Convert to TR units
        # film_onset_tr: The TR index where film starts
        # Note: We use floor to get the first complete TR within the film
        film_onset_tr = int(np.floor(film_onset_sec / TR))

        # film_n_trs: Number of TRs that cover the film duration
        # We need enough TRs to cover the entire film duration
        film_end_sec = film_onset_sec + film_duration_sec
        film_end_tr = int(np.ceil(film_end_sec / TR))
        film_n_trs = film_end_tr - film_onset_tr

        # Extract rest periods for reference
        rest_rows = df[df['trial_type'] == 'rest']
        pre_rest_duration = float(rest_rows.iloc[0]['duration']) if len(rest_rows) > 0 else 0
        post_rest_duration = float(rest_rows.iloc[1]['duration']) if len(rest_rows) > 1 else 0

        return {
            'film_onset_sec': film_onset_sec,
            'film_duration_sec': film_duration_sec,
            'film_onset_tr': film_onset_tr,
            'film_n_trs': film_n_trs,
            'pre_rest_duration': pre_rest_duration,
            'post_rest_duration': post_rest_duration
        }
    except Exception as e:
        print(f"Warning: Could not parse events.tsv for {subject}/{film}: {e}")
        return None


def extract_film_fmri(fmri_data: np.ndarray, events_info: Dict) -> np.ndarray:
    """Extract only the film portion of fMRI data (excluding pre/post rest)

    This is the KEY FUNCTION for proper fMRI-Annotation alignment!

    Before (raw fMRI):
    ┌──────────────┬─────────────────────────────────┬──────────────┐
    │  Pre-rest    │            Film                 │  Post-rest   │
    │   ~90s       │      (matches annotation)       │    ~90s      │
    │  ~69 TRs     │         ~377 TRs                │   ~69 TRs    │
    └──────────────┴─────────────────────────────────┴──────────────┘

    After (extracted):
    ┌─────────────────────────────────┐
    │            Film                 │
    │      (matches annotation)       │
    │         ~377 TRs                │
    └─────────────────────────────────┘

    Args:
        fmri_data: Full fMRI data (n_timepoints, n_voxels)
        events_info: Dict from load_events() with timing info

    Returns:
        Film portion of fMRI data (film_n_trs, n_voxels)
    """
    start_tr = events_info['film_onset_tr']
    n_trs = events_info['film_n_trs']
    end_tr = start_tr + n_trs

    # Safety check: ensure we don't exceed data bounds
    if end_tr > fmri_data.shape[0]:
        print(f"Warning: Requested TRs ({start_tr}:{end_tr}) exceed data length ({fmri_data.shape[0]})")
        end_tr = fmri_data.shape[0]

    return fmri_data[start_tr:end_tr]


def load_aligned_fmri(subject: str, session: int, film: str) -> Tuple[Optional[np.ndarray], Optional[Dict]]:
    """Load fMRI data aligned to annotation (film portion only)

    This is the RECOMMENDED function for loading fMRI data!
    It automatically:
    1. Loads the full fMRI scan
    2. Reads events.tsv for timing info
    3. Extracts only the film portion
    4. Returns data that temporally matches the annotation

    Usage:
        fmri_film, events_info = load_aligned_fmri('sub-S01', 1, 'BigBuckBunny')
        annotation = load_annotation('BigBuckBunny')

        # Now fmri_film duration ≈ annotation duration!
        # fmri_film.shape[0] * TR ≈ len(annotation)

    Args:
        subject: Subject ID
        session: Session number
        film: Film name

    Returns:
        Tuple of:
        - Film-aligned fMRI data (n_film_trs, n_voxels) or None
        - Events info dict or None
    """
    # Get paths
    fmri_path = get_fmri_path(subject, session, film)
    if fmri_path is None:
        return None, None

    # Load events timing
    events_info = load_events(subject, session, film)
    if events_info is None:
        print(f"Warning: No events.tsv for {subject}/{film}, returning full fMRI")
        fmri_data, _ = load_fmri(fmri_path)
        return fmri_data, None

    # Load full fMRI
    fmri_data, _ = load_fmri(fmri_path)

    # Extract film portion
    fmri_film = extract_film_fmri(fmri_data, events_info)

    return fmri_film, events_info


def resample_annotation_to_tr(annotation: pd.DataFrame, n_trs: int) -> pd.DataFrame:
    """Resample annotation from 1Hz to TR resolution

    Uses linear interpolation to match fMRI temporal resolution.

    Args:
        annotation: DataFrame at 1Hz
        n_trs: Number of TRs in fMRI data

    Returns:
        Resampled DataFrame at TR resolution
    """
    n_seconds = len(annotation)

    # Original time points (in seconds)
    t_orig = np.arange(n_seconds)

    # Target time points (TR-aligned)
    t_target = np.arange(n_trs) * TR

    # Clip to valid range
    t_target = np.clip(t_target, 0, n_seconds - 1)

    # Interpolate each column
    resampled = {}
    for col in annotation.columns:
        f = interp1d(t_orig, annotation[col].values, kind='linear', fill_value='extrapolate')
        resampled[col] = f(t_target)

    return pd.DataFrame(resampled)


def validate_temporal_match(
    annotation: pd.DataFrame,
    n_trs: int,
    film: str,
    events_info: Optional[Dict] = None
) -> Dict:
    """Validate temporal alignment between annotation and fMRI

    Shows BEFORE (raw fMRI) vs AFTER (film-aligned) comparison.

    Args:
        annotation: Loaded annotation DataFrame
        n_trs: Number of TRs (use raw fMRI TRs for before, film TRs for after)
        film: Film name
        events_info: Optional events info for aligned comparison

    Returns:
        Dict with validation results including before/after comparison
    """
    annot_duration = len(annotation)  # seconds
    fmri_duration = n_trs * TR  # seconds

    mismatch = abs(annot_duration - fmri_duration)
    mismatch_pct = mismatch / annot_duration * 100

    result = {
        'film': film,
        'annotation_duration_sec': annot_duration,
        'fmri_duration_sec': fmri_duration,
        'fmri_n_trs': n_trs,
        'mismatch_sec': mismatch,
        'mismatch_pct': mismatch_pct,
        'valid': mismatch_pct < 5  # Allow 5% mismatch
    }

    # Add events info if available
    if events_info is not None:
        result['events_info'] = events_info
        result['film_onset_sec'] = events_info['film_onset_sec']
        result['film_duration_from_events'] = events_info['film_duration_sec']

    return result


def validate_all_films_temporal_match(subject: str = 'sub-S01') -> pd.DataFrame:
    """Validate temporal alignment for ALL films with BEFORE/AFTER comparison

    This function demonstrates the importance of using events.tsv for alignment.

    Returns:
        DataFrame with columns:
        - Film, Session
        - Annotation (s): annotation duration
        - fMRI Raw (s): raw fMRI duration (includes rest periods)
        - fMRI Film (s): film-portion fMRI duration (aligned!)
        - Raw Mismatch (%): mismatch before alignment
        - Aligned Mismatch (%): mismatch after alignment
        - Status: FIXED if alignment resolved mismatch
    """
    results = []

    for film, info in FILM_INFO.items():
        session = info['session']

        try:
            # Load annotation
            annotation = load_annotation(film)
            annot_duration = len(annotation)

            # Check if fMRI exists
            fmri_path = get_fmri_path(subject, session, film)
            if fmri_path is None:
                continue

            # Load raw fMRI (BEFORE alignment)
            fmri_raw, _ = load_fmri(fmri_path)
            raw_n_trs = fmri_raw.shape[0]
            raw_duration = raw_n_trs * TR
            raw_mismatch_pct = abs(raw_duration - annot_duration) / annot_duration * 100

            # Load events and compute aligned duration (AFTER alignment)
            events_info = load_events(subject, session, film)
            if events_info is not None:
                aligned_n_trs = events_info['film_n_trs']
                aligned_duration = aligned_n_trs * TR
                aligned_mismatch_pct = abs(aligned_duration - annot_duration) / annot_duration * 100
            else:
                aligned_n_trs = raw_n_trs
                aligned_duration = raw_duration
                aligned_mismatch_pct = raw_mismatch_pct

            # Determine status
            if raw_mismatch_pct > 5 and aligned_mismatch_pct <= 5:
                status = "FIXED"
            elif aligned_mismatch_pct <= 5:
                status = "OK"
            else:
                status = "CHECK"

            results.append({
                'Film': film,
                'Session': session,
                'Annotation (s)': annot_duration,
                'fMRI Raw (s)': round(raw_duration, 1),
                'fMRI Raw TRs': raw_n_trs,
                'fMRI Film (s)': round(aligned_duration, 1),
                'fMRI Film TRs': aligned_n_trs,
                'Raw Mismatch (%)': round(raw_mismatch_pct, 1),
                'Aligned Mismatch (%)': round(aligned_mismatch_pct, 1),
                'Status': status
            })

        except Exception as e:
            print(f"Error processing {film}: {e}")
            continue

    return pd.DataFrame(results)


# ============================================================
# Phase 1.5: Preprocessing Comparison (prepro vs ppres)
# ============================================================
#
# This phase compares two preprocessing strategies:
#
# 1. prepro (desc-prepro_bold, space-orig):
#    - Basic preprocessing only
#    - Motion correction, slice timing correction
#    - NO nuisance regression
#    - Native space (not normalized)
#
# 2. ppres (desc-ppres_bold, space-MNI):
#    - Full preprocessing with residualization
#    - WM/CSF signal regression
#    - 6 motion parameter regression
#    - MNI normalized
#
# Key Questions:
# - How much variance is removed by nuisance regression?
# - Does regression improve signal quality (tSNR)?
# - Which is better for emotion prediction (annotation correlation)?
# ============================================================

def get_prepro_fmri_path(subject: str, session: int, film: str) -> Optional[Path]:
    """Get path to minimally preprocessed fMRI file (before nuisance regression)

    This returns the 'desc-prepro_bold' file which has:
    - Motion correction
    - Slice timing correction
    - NO nuisance regression (WM/CSF/motion not regressed out)
    - Native space (space-orig)

    Args:
        subject: Subject ID (e.g., 'sub-S01')
        session: Session number (1-4)
        film: Film name (e.g., 'BigBuckBunny')

    Returns:
        Path to prepro file or None if not found
    """
    func_dir = PREPROCESSING_DIR / subject / f"ses-{session}" / "func"
    pattern = f"{subject}_ses-{session}_task-{film}_space-orig_desc-prepro_bold.nii.gz"
    fpath = func_dir / pattern
    return fpath if fpath.exists() else None


def get_ppres_fmri_path(subject: str, session: int, film: str) -> Optional[Path]:
    """Get path to fully preprocessed fMRI file (after nuisance regression)

    This returns the 'desc-ppres_bold' file which has:
    - All preprocessing from prepro
    - PLUS WM/CSF signal regression
    - PLUS 6 motion parameter regression
    - MNI space (normalized)

    Args:
        subject: Subject ID (e.g., 'sub-S01')
        session: Session number (1-4)
        film: Film name (e.g., 'BigBuckBunny')

    Returns:
        Path to ppres file or None if not found
    """
    func_dir = PREPROCESSING_DIR / subject / f"ses-{session}" / "func"
    pattern = f"{subject}_ses-{session}_task-{film}_space-MNI_desc-ppres_bold.nii.gz"
    fpath = func_dir / pattern
    return fpath if fpath.exists() else None


def compute_tsnr(data: np.ndarray) -> float:
    """Compute temporal Signal-to-Noise Ratio (tSNR)

    tSNR = mean(signal) / std(signal) across time

    Higher tSNR = better signal quality

    Args:
        data: fMRI data (n_timepoints, n_voxels)

    Returns:
        Mean tSNR across all voxels
    """
    # Compute mean and std across time for each voxel
    mean_signal = np.mean(data, axis=0)
    std_signal = np.std(data, axis=0)

    # Avoid division by zero
    valid_mask = std_signal > 0
    tsnr_per_voxel = np.zeros_like(mean_signal)
    tsnr_per_voxel[valid_mask] = mean_signal[valid_mask] / std_signal[valid_mask]

    # Return mean tSNR (excluding invalid voxels)
    return float(np.mean(tsnr_per_voxel[valid_mask]))


def compute_variance_metrics(data: np.ndarray) -> Dict:
    """Compute variance-related metrics for fMRI data

    Args:
        data: fMRI data (n_timepoints, n_voxels)

    Returns:
        Dict with variance metrics:
        - total_variance: Overall variance
        - temporal_variance: Mean variance across time
        - spatial_variance: Mean variance across space
    """
    return {
        'total_variance': float(np.var(data)),
        'temporal_variance': float(np.mean(np.var(data, axis=0))),  # Per voxel, averaged
        'spatial_variance': float(np.mean(np.var(data, axis=1))),   # Per timepoint, averaged
        'mean_signal': float(np.mean(data)),
        'signal_range': float(np.max(data) - np.min(data))
    }


def compare_preprocessing_single_film(
    subject: str,
    session: int,
    film: str,
    annotation: Optional[pd.DataFrame] = None
) -> Dict:
    """Compare prepro vs ppres for a single film

    This is the CORE function for Phase 1.5 analysis.

    Compares:
    1. tSNR (signal quality)
    2. Variance (information content)
    3. Annotation correlation (if annotation provided)

    Args:
        subject: Subject ID
        session: Session number
        film: Film name
        annotation: Optional annotation data for correlation analysis

    Returns:
        Dict with comparison results
    """
    results = {
        'subject': subject,
        'session': session,
        'film': film
    }

    # Get file paths
    prepro_path = get_prepro_fmri_path(subject, session, film)
    ppres_path = get_ppres_fmri_path(subject, session, film)

    if prepro_path is None or ppres_path is None:
        results['error'] = 'Missing files'
        return results

    try:
        # Load both versions
        prepro_data, _ = load_fmri(prepro_path)
        ppres_data, _ = load_fmri(ppres_path)

        # Basic shape info
        results['prepro_shape'] = prepro_data.shape
        results['ppres_shape'] = ppres_data.shape

        # ---- Metric 1: tSNR ----
        prepro_tsnr = compute_tsnr(prepro_data)
        ppres_tsnr = compute_tsnr(ppres_data)

        results['prepro_tsnr'] = prepro_tsnr
        results['ppres_tsnr'] = ppres_tsnr
        results['tsnr_change'] = ppres_tsnr - prepro_tsnr
        results['tsnr_change_pct'] = ((ppres_tsnr - prepro_tsnr) / prepro_tsnr) * 100 if prepro_tsnr > 0 else 0

        # ---- Metric 2: Variance ----
        prepro_var = compute_variance_metrics(prepro_data)
        ppres_var = compute_variance_metrics(ppres_data)

        results['prepro_variance'] = prepro_var
        results['ppres_variance'] = ppres_var
        results['variance_reduction_pct'] = (
            (prepro_var['total_variance'] - ppres_var['total_variance'])
            / prepro_var['total_variance'] * 100
        ) if prepro_var['total_variance'] > 0 else 0

        # ---- Metric 3: Annotation Correlation (if available) ----
        if annotation is not None:
            # Use global brain signal for quick comparison
            prepro_global = prepro_data.mean(axis=1)
            ppres_global = ppres_data.mean(axis=1)

            # Align lengths
            n_trs = min(len(prepro_global), len(ppres_global))
            n_annot = len(annotation)

            # Quick resample annotation to TR
            if n_annot > 0 and n_trs > 0:
                # Simple downsampling
                annot_indices = np.linspace(0, n_annot - 1, n_trs).astype(int)

                # Test correlation with key emotions
                key_emotions = ['Good', 'Bad', 'Happiness', 'Sad', 'Fear']
                prepro_corrs = {}
                ppres_corrs = {}

                for emotion in key_emotions:
                    if emotion in annotation.columns:
                        annot_signal = annotation[emotion].values[annot_indices]

                        r_prepro, _ = stats.pearsonr(prepro_global[:n_trs], annot_signal)
                        r_ppres, _ = stats.pearsonr(ppres_global[:n_trs], annot_signal)

                        prepro_corrs[emotion] = float(r_prepro) if not np.isnan(r_prepro) else 0
                        ppres_corrs[emotion] = float(r_ppres) if not np.isnan(r_ppres) else 0

                results['prepro_annotation_corr'] = prepro_corrs
                results['ppres_annotation_corr'] = ppres_corrs
                results['mean_prepro_corr'] = float(np.mean(list(prepro_corrs.values())))
                results['mean_ppres_corr'] = float(np.mean(list(ppres_corrs.values())))

        results['status'] = 'OK'

    except Exception as e:
        results['error'] = str(e)
        results['status'] = 'ERROR'

    return results


def run_phase1_5_preprocessing_comparison(
    films: Optional[List[str]] = None,
    subjects: Optional[List[str]] = None,
    n_subjects: int = 5
) -> pd.DataFrame:
    """Run Phase 1.5: Preprocessing Comparison for multiple films/subjects

    This function compares prepro (before regression) vs ppres (after regression)
    to understand the impact of nuisance regression on:

    1. Signal Quality (tSNR)
    2. Variance (information content)
    3. Emotion Prediction (annotation correlation)

    Args:
        films: List of films to analyze (default: all)
        subjects: List of subjects (default: first n_subjects)
        n_subjects: Number of subjects if subjects not specified

    Returns:
        DataFrame with comparison results
    """
    if films is None:
        films = list(FILM_INFO.keys())

    if subjects is None:
        subjects = get_subjects()[:n_subjects]

    all_results = []

    print("=" * 80)
    print("Phase 1.5: Preprocessing Comparison (prepro vs ppres)")
    print("=" * 80)
    print(f"Films: {len(films)}, Subjects: {len(subjects)}")
    print("-" * 80)

    for film in films:
        print(f"\nProcessing {film}...")
        session = FILM_INFO[film]['session']

        # Load annotation once per film
        try:
            annotation = load_annotation(film)
        except:
            annotation = None
            print(f"  Warning: Could not load annotation for {film}")

        for subject in subjects:
            result = compare_preprocessing_single_film(
                subject=subject,
                session=session,
                film=film,
                annotation=annotation
            )
            all_results.append(result)

            if result.get('status') == 'OK':
                tsnr_change = result.get('tsnr_change_pct', 0)
                var_reduction = result.get('variance_reduction_pct', 0)
                print(f"  {subject}: tSNR change={tsnr_change:+.1f}%, Var reduction={var_reduction:.1f}%")

    # Convert to DataFrame
    df = pd.DataFrame(all_results)

    # Summary statistics
    print("\n" + "=" * 80)
    print("SUMMARY: Preprocessing Comparison")
    print("=" * 80)

    valid_results = df[df['status'] == 'OK']
    if len(valid_results) > 0:
        avg_tsnr_change = valid_results['tsnr_change_pct'].mean()
        avg_var_reduction = valid_results['variance_reduction_pct'].mean()

        print(f"  Valid comparisons: {len(valid_results)}")
        print(f"  Average tSNR change: {avg_tsnr_change:+.1f}%")
        print(f"  Average variance reduction: {avg_var_reduction:.1f}%")

        if 'mean_prepro_corr' in valid_results.columns:
            avg_prepro_corr = valid_results['mean_prepro_corr'].mean()
            avg_ppres_corr = valid_results['mean_ppres_corr'].mean()
            print(f"  Annotation correlation (prepro): {avg_prepro_corr:.3f}")
            print(f"  Annotation correlation (ppres):  {avg_ppres_corr:.3f}")

            if abs(avg_ppres_corr) > abs(avg_prepro_corr):
                print("  → ppres shows BETTER annotation correlation")
            else:
                print("  → prepro shows BETTER annotation correlation")

    print("=" * 80)

    return df


def plot_preprocessing_comparison(results_df: pd.DataFrame, output_path: Path):
    """Plot Phase 1.5 preprocessing comparison results

    Creates a figure with:
    1. tSNR comparison (prepro vs ppres)
    2. Variance comparison
    3. Annotation correlation comparison
    """
    valid_df = results_df[results_df['status'] == 'OK'].copy()

    if len(valid_df) == 0:
        print("No valid results to plot")
        return

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # ---- Plot 1: tSNR by Film ----
    ax1 = axes[0, 0]
    film_tsnr = valid_df.groupby('film').agg({
        'prepro_tsnr': 'mean',
        'ppres_tsnr': 'mean'
    }).reset_index()

    x = np.arange(len(film_tsnr))
    width = 0.35
    ax1.bar(x - width/2, film_tsnr['prepro_tsnr'], width, label='prepro (no regression)', color='steelblue', alpha=0.8)
    ax1.bar(x + width/2, film_tsnr['ppres_tsnr'], width, label='ppres (with regression)', color='coral', alpha=0.8)
    ax1.set_xlabel('Film')
    ax1.set_ylabel('tSNR')
    ax1.set_title('Temporal SNR: prepro vs ppres')
    ax1.set_xticks(x)
    ax1.set_xticklabels(film_tsnr['film'], rotation=45, ha='right')
    ax1.legend()

    # ---- Plot 2: tSNR Change Distribution ----
    ax2 = axes[0, 1]
    ax2.hist(valid_df['tsnr_change_pct'], bins=20, color='steelblue', alpha=0.7, edgecolor='black')
    ax2.axvline(x=0, color='red', linestyle='--', linewidth=2, label='No change')
    ax2.axvline(x=valid_df['tsnr_change_pct'].mean(), color='green', linestyle='-', linewidth=2, label=f'Mean: {valid_df["tsnr_change_pct"].mean():.1f}%')
    ax2.set_xlabel('tSNR Change (%)')
    ax2.set_ylabel('Count')
    ax2.set_title('Distribution of tSNR Change (ppres - prepro)')
    ax2.legend()

    # ---- Plot 3: Variance Reduction ----
    ax3 = axes[1, 0]
    film_var = valid_df.groupby('film')['variance_reduction_pct'].mean().reset_index()
    colors = ['coral' if v > 0 else 'steelblue' for v in film_var['variance_reduction_pct']]
    ax3.bar(film_var['film'], film_var['variance_reduction_pct'], color=colors, alpha=0.8)
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax3.set_xlabel('Film')
    ax3.set_ylabel('Variance Reduction (%)')
    ax3.set_title('Variance Reduction by Nuisance Regression')
    ax3.set_xticklabels(film_var['film'], rotation=45, ha='right')

    # ---- Plot 4: Annotation Correlation Comparison ----
    ax4 = axes[1, 1]
    if 'mean_prepro_corr' in valid_df.columns and 'mean_ppres_corr' in valid_df.columns:
        film_corr = valid_df.groupby('film').agg({
            'mean_prepro_corr': 'mean',
            'mean_ppres_corr': 'mean'
        }).reset_index()

        x = np.arange(len(film_corr))
        ax4.bar(x - width/2, np.abs(film_corr['mean_prepro_corr']), width, label='prepro', color='steelblue', alpha=0.8)
        ax4.bar(x + width/2, np.abs(film_corr['mean_ppres_corr']), width, label='ppres', color='coral', alpha=0.8)
        ax4.set_xlabel('Film')
        ax4.set_ylabel('|Correlation with Annotation|')
        ax4.set_title('Annotation Correlation: prepro vs ppres')
        ax4.set_xticks(x)
        ax4.set_xticklabels(film_corr['film'], rotation=45, ha='right')
        ax4.legend()
    else:
        ax4.text(0.5, 0.5, 'No annotation correlation data', ha='center', va='center', transform=ax4.transAxes)

    plt.suptitle('Phase 1.5: Preprocessing Comparison (prepro vs ppres)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")


# ============================================================
# Phase 2: Core Analysis Functions
# ============================================================

def compute_mean_fmri(subjects: List[str], film: str) -> Optional[np.ndarray]:
    """Compute mean fMRI signal across subjects for a film

    Returns:
        Mean fMRI data (n_trs, n_voxels) or None if no data available
    """
    session = FILM_INFO[film]['session']
    all_data = []

    for subject in subjects:
        fpath = get_fmri_path(subject, session, film)
        if fpath is None:
            continue
        try:
            data, _ = load_fmri(fpath)
            all_data.append(data)
        except Exception as e:
            print(f"Warning: Could not load {fpath}: {e}")
            continue

    if len(all_data) == 0:
        return None

    # All subjects should have same number of TRs
    min_trs = min(d.shape[0] for d in all_data)
    all_data = [d[:min_trs] for d in all_data]

    # Stack and compute mean
    stacked = np.stack(all_data, axis=0)  # (n_subjects, n_trs, n_voxels)
    mean_data = np.mean(stacked, axis=0)  # (n_trs, n_voxels)

    return mean_data


def compute_roi_timeseries(fmri_data: np.ndarray, parcellation: str = 'schaefer400') -> np.ndarray:
    """Extract ROI timeseries from voxel data

    Note: This is a placeholder. Full implementation requires atlas loading.
    For now, we'll use spatial averaging in chunks as proxy.

    Returns:
        (n_trs, n_rois) array
    """
    n_trs, n_voxels = fmri_data.shape

    # Simple proxy: divide voxels into 400 chunks
    n_rois = 400
    chunk_size = n_voxels // n_rois

    roi_data = np.zeros((n_trs, n_rois))
    for i in range(n_rois):
        start = i * chunk_size
        end = start + chunk_size if i < n_rois - 1 else n_voxels
        roi_data[:, i] = fmri_data[:, start:end].mean(axis=1)

    return roi_data


def analysis_temporal_alignment(
    annotation: pd.DataFrame,
    fmri_mean: np.ndarray,
    max_lag_tr: int = 15
) -> Dict:
    """Find optimal lag between annotation and fMRI

    Args:
        annotation: Resampled annotation at TR resolution
        fmri_mean: Mean fMRI signal (n_trs, n_voxels/rois)
        max_lag_tr: Maximum lag to search (in TRs)

    Returns:
        Dict with optimal lag and correlation values
    """
    n_trs = min(len(annotation), fmri_mean.shape[0])

    # Use global brain signal
    fmri_global = fmri_mean[:n_trs].mean(axis=1)

    results = {}

    for emotion in KEY_EMOTIONS:
        if emotion not in annotation.columns:
            continue

        annot_signal = annotation[emotion].values[:n_trs]

        # Compute cross-correlation at different lags
        lags = range(-max_lag_tr, max_lag_tr + 1)
        correlations = []

        for lag in lags:
            if lag >= 0:
                a = annot_signal[:-lag] if lag > 0 else annot_signal
                f = fmri_global[lag:] if lag > 0 else fmri_global
            else:
                a = annot_signal[-lag:]
                f = fmri_global[:lag]

            # Ensure same length
            min_len = min(len(a), len(f))
            if min_len < 10:
                correlations.append(0)
                continue

            r, _ = stats.pearsonr(a[:min_len], f[:min_len])
            correlations.append(r if not np.isnan(r) else 0)

        optimal_lag_idx = np.argmax(np.abs(correlations))
        optimal_lag = list(lags)[optimal_lag_idx]

        results[emotion] = {
            'optimal_lag_tr': optimal_lag,
            'optimal_lag_sec': optimal_lag * TR,
            'max_correlation': correlations[optimal_lag_idx],
            'correlations': list(zip(lags, correlations))
        }

    return results


def compute_pairwise_isc(data_list: List[np.ndarray]) -> np.ndarray:
    """Compute pairwise inter-subject correlation

    Args:
        data_list: List of (n_trs, n_features) arrays, one per subject

    Returns:
        (n_subjects, n_subjects, n_features) ISC matrix
    """
    n_subjects = len(data_list)
    n_features = data_list[0].shape[1]

    # Ensure same length
    min_trs = min(d.shape[0] for d in data_list)
    data_list = [d[:min_trs] for d in data_list]

    isc_matrix = np.zeros((n_subjects, n_subjects, n_features))

    for i in range(n_subjects):
        for j in range(i + 1, n_subjects):
            for k in range(n_features):
                r, _ = stats.pearsonr(data_list[i][:, k], data_list[j][:, k])
                isc_matrix[i, j, k] = r if not np.isnan(r) else 0
                isc_matrix[j, i, k] = isc_matrix[i, j, k]

    return isc_matrix


def analysis_isc_ceiling(subjects: List[str], film: str) -> Dict:
    """Compute ISC-based noise ceiling for a film

    Following Nastase et al., 2019:
    ceiling = sqrt(mean(ISC_pairwise))

    Note: Uses get_fmri_path_auto to handle counterbalanced design
    (different subjects have films in different sessions).

    Returns:
        Dict with ISC values and ceiling estimate
    """
    import time
    all_data = []

    for i, subject in enumerate(subjects):
        t0 = time.time()
        print(f"      ISC: Loading [{i+1}/{len(subjects)}] {subject}...", flush=True)

        # Use auto path finding to handle counterbalanced design
        result = get_fmri_path_auto(subject, film)
        if result is None:
            print(f"      ISC: {subject} - file not found (no session)", flush=True)
            continue

        fpath, session = result
        try:
            data, _ = load_fmri(fpath)
            # Convert to ROI-level for computational efficiency
            roi_data = compute_roi_timeseries(data)
            all_data.append(roi_data)
            print(f"      ISC: {subject} (ses-{session}) loaded in {time.time()-t0:.1f}s", flush=True)
        except Exception as e:
            print(f"Warning: Could not load {fpath}: {e}", flush=True)
            continue

    if len(all_data) < 3:
        return {'error': f'Not enough subjects for {film}'}

    print(f"  Computing ISC for {film} with {len(all_data)} subjects...")

    # Compute pairwise ISC
    isc_matrix = compute_pairwise_isc(all_data)

    # Mean ISC (excluding diagonal)
    n_subjects = len(all_data)
    mask = ~np.eye(n_subjects, dtype=bool)
    mean_isc_per_roi = np.mean(isc_matrix[mask], axis=0)

    # Overall mean ISC
    mean_isc = np.mean(mean_isc_per_roi)

    # Ceiling estimate
    ceiling = np.sqrt(np.maximum(mean_isc, 0))

    return {
        'film': film,
        'n_subjects': len(all_data),
        'mean_isc': float(mean_isc),
        'isc_ceiling': float(ceiling),
        'mean_isc_per_roi': mean_isc_per_roi.tolist()[:50]  # First 50 for brevity
    }


def analysis_fmri_annotation_correlation(
    annotation: pd.DataFrame,
    fmri_roi: np.ndarray,
    lag_tr: int = 3
) -> Dict:
    """Compute correlation between annotation and fMRI at optimal lag

    Returns:
        Dict mapping emotion → correlation with each ROI
    """
    n_trs = min(len(annotation), fmri_roi.shape[0])
    n_rois = fmri_roi.shape[1]

    results = {}

    for emotion in VARIABLE_NAMES:
        if emotion not in annotation.columns:
            continue

        # Apply lag (annotation → fMRI delay)
        if lag_tr > 0:
            annot = annotation[emotion].values[:n_trs - lag_tr]
            fmri = fmri_roi[lag_tr:n_trs]
        else:
            annot = annotation[emotion].values[:n_trs]
            fmri = fmri_roi[:n_trs]

        # Correlation with each ROI
        correlations = []
        for roi in range(n_rois):
            r, _ = stats.pearsonr(annot, fmri[:, roi])
            correlations.append(r if not np.isnan(r) else 0)

        results[emotion] = {
            'mean_r': float(np.mean(correlations)),
            'max_r': float(np.max(correlations)),
            'min_r': float(np.min(correlations)),
            'correlations': correlations[:50]  # First 50 for brevity
        }

    return results


# ============================================================
# Phase 3: Event Detection & Advanced Analyses
# ============================================================

def analysis_emotion_peaks(annotation: pd.DataFrame, threshold_sd: float = 2.0) -> Dict:
    """Detect emotion peaks (rapid changes) in annotation

    Args:
        annotation: DataFrame with emotion timeseries
        threshold_sd: Peak threshold in standard deviations

    Returns:
        Dict with peak locations and properties
    """
    results = {}

    for emotion in KEY_EMOTIONS:
        if emotion not in annotation.columns:
            continue

        signal_data = annotation[emotion].values

        # Compute derivative (rate of change)
        derivative = np.diff(signal_data)
        derivative = np.concatenate([[0], derivative])  # Pad to match length

        # Find peaks in absolute derivative
        threshold = np.std(derivative) * threshold_sd
        peaks, properties = signal.find_peaks(
            np.abs(derivative),
            height=threshold,
            distance=10  # Minimum 10 seconds between peaks
        )

        results[emotion] = {
            'n_peaks': len(peaks),
            'peak_times_sec': peaks.tolist(),
            'peak_heights': properties['peak_heights'].tolist() if len(peaks) > 0 else [],
            'mean_interval_sec': float(np.mean(np.diff(peaks))) if len(peaks) > 1 else None
        }

    return results


def analysis_confusion_prediction(annotation: pd.DataFrame) -> Dict:
    """Predict confusion between discrete emotions based on correlation

    Returns:
        Dict with confusion matrix and recommended groupings
    """
    discrete_emotions = [VARIABLE_NAMES[i] for i in DOMAIN_MAPPING['Discrete Emotion']]

    # Compute correlation matrix
    corr_matrix = annotation[discrete_emotions].corr()

    # High correlation pairs (likely confusion)
    high_corr_pairs = []
    for i, e1 in enumerate(discrete_emotions):
        for j, e2 in enumerate(discrete_emotions):
            if i < j:
                r = corr_matrix.loc[e1, e2]
                if abs(r) > 0.5:
                    high_corr_pairs.append({
                        'emotion1': e1,
                        'emotion2': e2,
                        'correlation': float(r),
                        'confusion_risk': 'high' if abs(r) > 0.7 else 'moderate'
                    })

    # Hierarchical clustering for grouping
    distance_matrix = 1 - np.abs(corr_matrix.values)
    Z = linkage(distance_matrix, method='ward')

    # Cut into 4 groups
    groups = fcluster(Z, t=4, criterion='maxclust')

    group_mapping = {}
    for i, emotion in enumerate(discrete_emotions):
        group_id = int(groups[i])
        if group_id not in group_mapping:
            group_mapping[group_id] = []
        group_mapping[group_id].append(emotion)

    return {
        'high_correlation_pairs': high_corr_pairs,
        'recommended_groups': group_mapping,
        'correlation_matrix': corr_matrix.to_dict()
    }


def analysis_frequency_bands(annotation: pd.DataFrame) -> Dict:
    """Analyze emotion signals in different frequency bands

    Bands:
    - Low (< 0.05 Hz): Mood / slow changes
    - Mid (0.05-0.2 Hz): Emotion fluctuations
    - High (> 0.2 Hz): Rapid reactions

    Returns:
        Dict with variance explained by each band
    """
    fs = ANNOTATION_RATE  # 1 Hz
    nyquist = fs / 2

    results = {}

    for emotion in KEY_EMOTIONS:
        if emotion not in annotation.columns:
            continue

        signal_data = annotation[emotion].values

        # Design filters
        try:
            # Low-pass (< 0.05 Hz)
            b_low, a_low = signal.butter(4, 0.05 / nyquist, 'low')
            low_band = signal.filtfilt(b_low, a_low, signal_data)

            # High-pass (> 0.2 Hz)
            b_high, a_high = signal.butter(4, 0.2 / nyquist, 'high')
            high_band = signal.filtfilt(b_high, a_high, signal_data)

            # Mid-band (0.05-0.2 Hz)
            b_mid, a_mid = signal.butter(4, [0.05 / nyquist, 0.2 / nyquist], 'band')
            mid_band = signal.filtfilt(b_mid, a_mid, signal_data)

            # Compute variance in each band
            total_var = np.var(signal_data)
            low_var = np.var(low_band) / total_var if total_var > 0 else 0
            mid_var = np.var(mid_band) / total_var if total_var > 0 else 0
            high_var = np.var(high_band) / total_var if total_var > 0 else 0

            results[emotion] = {
                'low_band_variance_ratio': float(low_var),
                'mid_band_variance_ratio': float(mid_var),
                'high_band_variance_ratio': float(high_var),
                'dominant_band': 'low' if low_var > mid_var and low_var > high_var
                                else ('mid' if mid_var > high_var else 'high')
            }
        except Exception as e:
            results[emotion] = {'error': str(e)}

    return results


# ============================================================
# Visualization Functions
# ============================================================

def plot_temporal_alignment(lag_results: Dict, output_path: Path):
    """Plot temporal alignment results"""
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    axes = axes.flatten()

    for idx, (emotion, result) in enumerate(lag_results.items()):
        if idx >= 8:
            break
        ax = axes[idx]

        correlations = result['correlations']
        lags = [c[0] for c in correlations]
        corrs = [c[1] for c in correlations]

        ax.plot(lags, corrs, 'b-', linewidth=2)
        ax.axvline(x=result['optimal_lag_tr'], color='r', linestyle='--',
                   label=f"Optimal: {result['optimal_lag_tr']} TR")
        ax.axhline(y=0, color='gray', linestyle='-', alpha=0.3)
        ax.set_xlabel('Lag (TRs)')
        ax.set_ylabel('Correlation')
        ax.set_title(f'{emotion}\n(r={result["max_correlation"]:.3f})')
        ax.legend(fontsize=8)

    plt.suptitle('Temporal Alignment: Annotation-fMRI Lag Analysis', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")


def plot_isc_heatmap(isc_results: List[Dict], output_path: Path):
    """Plot ISC ceiling estimates across films"""
    films = [r['film'] for r in isc_results if 'error' not in r]
    ceilings = [r['isc_ceiling'] for r in isc_results if 'error' not in r]
    mean_iscs = [r['mean_isc'] for r in isc_results if 'error' not in r]

    fig, ax = plt.subplots(figsize=(12, 6))

    x = np.arange(len(films))
    width = 0.35

    bars1 = ax.bar(x - width/2, mean_iscs, width, label='Mean ISC', color='steelblue')
    bars2 = ax.bar(x + width/2, ceilings, width, label='Ceiling (sqrt ISC)', color='coral')

    ax.set_xlabel('Film')
    ax.set_ylabel('Value')
    ax.set_title('ISC-based Noise Ceiling by Film', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(films, rotation=45, ha='right')
    ax.legend()
    ax.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5, label='r=0.5 reference')

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")


def plot_emotion_peaks(peak_results: Dict, output_path: Path):
    """Plot emotion peak detection results"""
    fig, ax = plt.subplots(figsize=(12, 6))

    emotions = list(peak_results.keys())
    n_peaks = [peak_results[e]['n_peaks'] for e in emotions]

    bars = ax.bar(emotions, n_peaks, color=sns.color_palette('viridis', len(emotions)))

    ax.set_xlabel('Emotion')
    ax.set_ylabel('Number of Peaks')
    ax.set_title('Emotion Peak Counts (threshold = 2 SD)', fontsize=14, fontweight='bold')
    ax.tick_params(axis='x', rotation=45)

    # Annotate with values
    for bar, n in zip(bars, n_peaks):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                str(n), ha='center', va='bottom', fontsize=10)

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")


def plot_confusion_matrix(confusion_results: Dict, output_path: Path):
    """Plot predicted confusion matrix for discrete emotions"""
    corr_dict = confusion_results['correlation_matrix']
    emotions = list(corr_dict.keys())

    # Reconstruct matrix
    matrix = np.zeros((len(emotions), len(emotions)))
    for i, e1 in enumerate(emotions):
        for j, e2 in enumerate(emotions):
            matrix[i, j] = corr_dict[e1][e2]

    fig, ax = plt.subplots(figsize=(12, 10))

    sns.heatmap(matrix, annot=True, fmt='.2f', cmap='RdBu_r', center=0,
                xticklabels=emotions, yticklabels=emotions, ax=ax,
                vmin=-1, vmax=1, annot_kws={'size': 8})

    ax.set_title('Discrete Emotion Correlation (Predicted Confusion)', fontsize=14, fontweight='bold')
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")


def plot_frequency_bands(freq_results: Dict, output_path: Path):
    """Plot frequency band analysis"""
    emotions = list(freq_results.keys())

    low = [freq_results[e].get('low_band_variance_ratio', 0) for e in emotions]
    mid = [freq_results[e].get('mid_band_variance_ratio', 0) for e in emotions]
    high = [freq_results[e].get('high_band_variance_ratio', 0) for e in emotions]

    fig, ax = plt.subplots(figsize=(12, 6))

    x = np.arange(len(emotions))
    width = 0.25

    ax.bar(x - width, low, width, label='Low (<0.05 Hz): Mood', color='steelblue')
    ax.bar(x, mid, width, label='Mid (0.05-0.2 Hz): Fluctuation', color='seagreen')
    ax.bar(x + width, high, width, label='High (>0.2 Hz): Rapid', color='coral')

    ax.set_xlabel('Emotion')
    ax.set_ylabel('Variance Ratio')
    ax.set_title('Frequency Band Decomposition', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(emotions, rotation=45, ha='right')
    ax.legend()

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")


# ============================================================
# Main Execution
# ============================================================

def run_phase1_data_validation():
    """Phase 1: Data Loading & Validation"""
    print("\n" + "=" * 60)
    print("Phase 1: Data Loading & Validation")
    print("=" * 60)

    subjects = get_subjects()
    print(f"\nFound {len(subjects)} subjects")

    validation_results = []

    for film in list(FILM_INFO.keys())[:5]:  # Test with first 5 films
        print(f"\nValidating {film}...")

        # Load annotation
        try:
            annotation = load_annotation(film)
            print(f"  Annotation: {len(annotation)} seconds, {len(annotation.columns)} variables")
        except Exception as e:
            print(f"  ERROR loading annotation: {e}")
            continue

        # Check fMRI for first subject
        session = FILM_INFO[film]['session']
        fpath = get_fmri_path(subjects[0], session, film)

        if fpath is None:
            print(f"  WARNING: fMRI not found for {subjects[0]}")
            continue

        try:
            fmri_data, _ = load_fmri(fpath)
            print(f"  fMRI: {fmri_data.shape[0]} TRs, {fmri_data.shape[1]} voxels")

            result = validate_temporal_match(annotation, fmri_data.shape[0], film)
            validation_results.append(result)

            status = "OK" if result['valid'] else "WARNING"
            print(f"  Temporal match: {status} (mismatch: {result['mismatch_pct']:.1f}%)")
        except Exception as e:
            print(f"  ERROR loading fMRI: {e}")

    return validation_results


def run_phase2_core_analyses(film: str = 'BigBuckBunny'):
    """Phase 2: Core Analyses for one film"""
    print("\n" + "=" * 60)
    print(f"Phase 2: Core Analyses ({film})")
    print("=" * 60)

    subjects = get_subjects()

    # Load annotation
    print("\nLoading annotation...")
    annotation = load_annotation(film)

    # Compute mean fMRI (or load first subject for quick test)
    print("Loading fMRI data...")
    session = FILM_INFO[film]['session']
    fpath = get_fmri_path(subjects[0], session, film)
    fmri_data, _ = load_fmri(fpath)

    # Convert to ROI-level
    fmri_roi = compute_roi_timeseries(fmri_data)
    print(f"  ROI timeseries: {fmri_roi.shape}")

    # Resample annotation
    annotation_tr = resample_annotation_to_tr(annotation, fmri_roi.shape[0])
    print(f"  Resampled annotation: {len(annotation_tr)} TRs")

    # Analysis 1: Temporal Alignment
    print("\nAnalysis 1: Temporal Alignment...")
    lag_results = analysis_temporal_alignment(annotation_tr, fmri_roi)
    for emotion, result in lag_results.items():
        print(f"  {emotion}: optimal lag = {result['optimal_lag_tr']} TR ({result['optimal_lag_sec']:.1f}s), r = {result['max_correlation']:.3f}")

    # Plot
    plot_temporal_alignment(lag_results, OUTPUT_DIR / "01_temporal_alignment.png")

    # Analysis 2: ISC Ceiling (for a few films)
    print("\nAnalysis 2: ISC-based Ceiling...")
    isc_results = []
    for test_film in ['BigBuckBunny', 'Sintel']:  # Quick test with 2 films
        if test_film in FILM_INFO:
            result = analysis_isc_ceiling(subjects[:10], test_film)  # Use first 10 subjects
            isc_results.append(result)
            if 'error' not in result:
                print(f"  {test_film}: ISC = {result['mean_isc']:.3f}, Ceiling = {result['isc_ceiling']:.3f}")

    if len([r for r in isc_results if 'error' not in r]) > 0:
        plot_isc_heatmap(isc_results, OUTPUT_DIR / "02_isc_heatmap.png")

    # Analysis 3: fMRI-Annotation Correlation
    print("\nAnalysis 3: fMRI-Annotation Correlation...")
    corr_results = analysis_fmri_annotation_correlation(annotation_tr, fmri_roi, lag_tr=3)
    top_emotions = sorted(corr_results.items(), key=lambda x: abs(x[1]['mean_r']), reverse=True)[:5]
    for emotion, result in top_emotions:
        print(f"  {emotion}: mean r = {result['mean_r']:.3f}, max r = {result['max_r']:.3f}")

    return lag_results, isc_results, corr_results


def run_phase3_advanced_analyses(film: str = 'BigBuckBunny'):
    """Phase 3: Event Detection, Confusion, Frequency"""
    print("\n" + "=" * 60)
    print(f"Phase 3: Advanced Analyses ({film})")
    print("=" * 60)

    # Load annotation
    annotation = load_annotation(film)

    # Analysis 4: Emotion Peaks
    print("\nAnalysis 4: Emotion Peak Detection...")
    peak_results = analysis_emotion_peaks(annotation)
    for emotion, result in peak_results.items():
        print(f"  {emotion}: {result['n_peaks']} peaks")

    plot_emotion_peaks(peak_results, OUTPUT_DIR / "04_emotion_peaks.png")

    # Analysis 5: Confusion Prediction
    print("\nAnalysis 5: Confusion Analysis...")
    confusion_results = analysis_confusion_prediction(annotation)
    print(f"  High-correlation pairs: {len(confusion_results['high_correlation_pairs'])}")
    for group_id, emotions in confusion_results['recommended_groups'].items():
        print(f"  Group {group_id}: {emotions}")

    plot_confusion_matrix(confusion_results, OUTPUT_DIR / "05_confusion_matrix.png")

    # Analysis 6: Frequency Bands
    print("\nAnalysis 6: Frequency Band Analysis...")
    freq_results = analysis_frequency_bands(annotation)
    for emotion, result in freq_results.items():
        if 'dominant_band' in result:
            print(f"  {emotion}: dominant = {result['dominant_band']}")

    plot_frequency_bands(freq_results, OUTPUT_DIR / "06_frequency_bands.png")

    return peak_results, confusion_results, freq_results


def main():
    """Main execution"""
    print("=" * 60)
    print("Emo-FilM fMRI-Annotation Connection Analysis")
    print("=" * 60)

    # Phase 1
    validation_results = run_phase1_data_validation()

    # Phase 2 (with first available film)
    lag_results, isc_results, corr_results = run_phase2_core_analyses('BigBuckBunny')

    # Phase 3
    peak_results, confusion_results, freq_results = run_phase3_advanced_analyses('BigBuckBunny')

    # Save results
    all_results = {
        'validation': validation_results,
        'temporal_alignment': lag_results,
        'isc_ceiling': isc_results,
        'emotion_peaks': peak_results,
        'confusion_analysis': {
            'high_correlation_pairs': confusion_results['high_correlation_pairs'],
            'recommended_groups': confusion_results['recommended_groups']
        },
        'frequency_bands': freq_results
    }

    with open(RESULTS_DIR / "emofilm_fmri_eda_results.json", 'w') as f:
        json.dump(all_results, f, indent=2, default=str)

    print("\n" + "=" * 60)
    print("Analysis Complete!")
    print(f"Figures saved to: {OUTPUT_DIR}")
    print(f"Results saved to: {RESULTS_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
