#!/usr/bin/env python3
"""
Emo-FilM Full EDA Pipeline
===========================

Runs complete fMRI-Annotation EDA using ppres (motion-regressed) data.

Data Used:
    - fMRI: desc-ppres_bold (WM/CSF + 6 motion regressors removed)
    - Space: MNI152
    - File pattern: sub-{sub}_ses-{ses}_task-{film}_space-MNI_desc-ppres_bold.nii.gz

Phases:
    Phase 2: Core Analyses
        - Temporal Alignment (Lag search)
        - ISC-based Noise Ceiling
        - fMRI-Annotation Correlation

    Phase 3: Advanced Analyses
        - Emotion Peak Detection
        - Confusion Matrix Prediction
        - Frequency Band Analysis

Usage:
    python run_full_eda.py --phase 2
    python run_full_eda.py --phase 3
    python run_full_eda.py --phase all
    python run_full_eda.py --film BigBuckBunny  # Single film test

Author: Claude (with Bogyeom Kim)
Date: 2026-01-12
"""
import sys
import argparse
import json
from pathlib import Path
from datetime import datetime
import functools

# Force unbuffered output for real-time logging in SLURM
print = functools.partial(print, flush=True)

sys.path.insert(0, '/scratch/connectome/kimbo/beacon-benchmark/scripts/eda/emofilm')

from fmri_connect import (
    # Config
    FILM_INFO, OUTPUT_DIR, RESULTS_DIR, TR,
    # Data loading
    get_subjects, load_annotation, load_aligned_fmri,
    get_ppres_fmri_path, resample_annotation_to_tr,
    # Phase 2
    compute_roi_timeseries, analysis_temporal_alignment,
    analysis_isc_ceiling, analysis_fmri_annotation_correlation,
    # Phase 3
    analysis_emotion_peaks, analysis_confusion_prediction,
    analysis_frequency_bands,
    # Plotting
    plot_temporal_alignment, plot_isc_heatmap, plot_emotion_peaks,
    plot_confusion_matrix, plot_frequency_bands
)

# ============================================================
# Data Documentation
# ============================================================
DATA_INFO = """
================================================================================
DATA USED IN THIS ANALYSIS
================================================================================

fMRI Data:
    - Type: Preprocessed with nuisance regression (ppres)
    - Preprocessing: WM/CSF signal + 6 motion parameters regressed out
    - Space: MNI152 (normalized)
    - File pattern: sub-{sub}_ses-{ses}_task-{film}_space-MNI_desc-ppres_bold.nii.gz
    - Location: /storage/bigdata/Emo-FilM/brain_data/derivatives/preprocessing/

Annotation Data:
    - Type: Consensus ratings from 44 annotators
    - Variables: 50 emotion items (CPM model)
    - Temporal resolution: 1 Hz (1 sample per second)
    - File pattern: Annot_{film}_stim.tsv.gz
    - Location: /storage/bigdata/Emo-FilM/annotations/derivatives/

Temporal Alignment:
    - Used events.tsv to extract film portion only
    - Pre/post rest periods (~90s each) excluded
    - TR = 1.3 seconds

================================================================================
"""


def run_phase2(films=None, n_subjects=10, quick_test=False):
    """Run Phase 2: Core Analyses"""
    import time
    start_time = time.time()

    print("\n" + "=" * 80)
    print("PHASE 2: CORE ANALYSES")
    print("=" * 80)
    print(DATA_INFO)

    if films is None:
        films = list(FILM_INFO.keys())

    if quick_test:
        films = films[:2]
        n_subjects = 3

    subjects = get_subjects()[:n_subjects]
    print(f"Films: {films}")
    print(f"Subjects: {len(subjects)} (first {n_subjects})")
    print(f"Setup time: {time.time() - start_time:.1f}s")
    print("-" * 80)

    all_results = {
        'phase': 2,
        'timestamp': datetime.now().isoformat(),
        'data_info': {
            'fmri_type': 'desc-ppres_bold (motion regressed)',
            'space': 'MNI152',
            'n_subjects': len(subjects),
            'n_films': len(films),
            'TR': TR
        },
        'films': {}
    }

    for film_idx, film in enumerate(films):
        film_start = time.time()
        print(f"\n{'='*60}")
        print(f"Processing [{film_idx+1}/{len(films)}]: {film}")
        print(f"{'='*60}")

        film_results = {'film': film, 'session': FILM_INFO[film]['session']}

        # Load annotation
        t0 = time.time()
        try:
            annotation = load_annotation(film)
            film_results['annotation_duration_sec'] = len(annotation)
            print(f"  Annotation: {len(annotation)} seconds, {len(annotation.columns)} variables ({time.time()-t0:.1f}s)")
        except Exception as e:
            print(f"  ERROR loading annotation: {e}")
            continue

        # Load fMRI for first subject (for temporal alignment test)
        session = FILM_INFO[film]['session']
        fmri_path = get_ppres_fmri_path(subjects[0], session, film)

        if fmri_path is None:
            print(f"  ERROR: fMRI not found for {subjects[0]}")
            continue

        film_results['fmri_file'] = str(fmri_path.name)

        # Load aligned fMRI
        t0 = time.time()
        print(f"  Loading fMRI for {subjects[0]}...")
        fmri_data, events_info = load_aligned_fmri(subjects[0], session, film)
        if fmri_data is None:
            print(f"  ERROR: Could not load aligned fMRI")
            continue

        film_results['fmri_n_trs'] = fmri_data.shape[0]
        film_results['fmri_duration_sec'] = fmri_data.shape[0] * TR
        print(f"  fMRI: {fmri_data.shape[0]} TRs ({fmri_data.shape[0] * TR:.1f}s) [{time.time()-t0:.1f}s]")

        # Convert to ROI timeseries
        t0 = time.time()
        print(f"  Computing ROI timeseries...")
        fmri_roi = compute_roi_timeseries(fmri_data)
        print(f"  ROI shape: {fmri_roi.shape} [{time.time()-t0:.1f}s]")

        # Resample annotation to TR
        annotation_tr = resample_annotation_to_tr(annotation, fmri_roi.shape[0])

        # ---- Analysis 1: Temporal Alignment (Lag Search) ----
        t0 = time.time()
        print("\n  [1] Temporal Alignment (Lag Search)...")
        try:
            lag_results = analysis_temporal_alignment(annotation_tr, fmri_roi)
            film_results['temporal_alignment'] = {}
            for emotion, result in lag_results.items():
                print(f"      {emotion}: lag={result['optimal_lag_tr']} TR, r={result['max_correlation']:.3f}")
                film_results['temporal_alignment'][emotion] = {
                    'optimal_lag_tr': result['optimal_lag_tr'],
                    'optimal_lag_sec': result['optimal_lag_sec'],
                    'max_correlation': result['max_correlation']
                }
            print(f"      [Completed in {time.time()-t0:.1f}s]")
        except Exception as e:
            print(f"      ERROR: {e}")
            import traceback
            traceback.print_exc()

        # ---- Analysis 2: ISC-based Noise Ceiling ----
        t0 = time.time()
        print("\n  [2] ISC-based Noise Ceiling...")
        print(f"      Loading {min(5, len(subjects))} subjects for ISC...")
        try:
            isc_result = analysis_isc_ceiling(subjects[:5], film)  # Use 5 subjects for speed
            if 'error' not in isc_result:
                print(f"      Mean ISC: {isc_result['mean_isc']:.3f}")
                print(f"      Ceiling:  {isc_result['isc_ceiling']:.3f}")
                film_results['isc_ceiling'] = {
                    'mean_isc': isc_result['mean_isc'],
                    'ceiling': isc_result['isc_ceiling'],
                    'n_subjects': isc_result['n_subjects']
                }
            else:
                print(f"      ERROR: {isc_result['error']}")
            print(f"      [Completed in {time.time()-t0:.1f}s]")
        except Exception as e:
            print(f"      ERROR: {e}")
            import traceback
            traceback.print_exc()

        # ---- Analysis 3: fMRI-Annotation Correlation ----
        t0 = time.time()
        print("\n  [3] fMRI-Annotation Correlation...")
        try:
            corr_results = analysis_fmri_annotation_correlation(annotation_tr, fmri_roi, lag_tr=3)
            top_5 = sorted(corr_results.items(), key=lambda x: abs(x[1]['mean_r']), reverse=True)[:5]
            film_results['top_correlations'] = []
            for emotion, result in top_5:
                print(f"      {emotion}: mean_r={result['mean_r']:.3f}, max_r={result['max_r']:.3f}")
                film_results['top_correlations'].append({
                    'emotion': emotion,
                    'mean_r': result['mean_r'],
                    'max_r': result['max_r']
                })
            print(f"      [Completed in {time.time()-t0:.1f}s]")
        except Exception as e:
            print(f"      ERROR: {e}")
            import traceback
            traceback.print_exc()

        print(f"\n  Film {film} total time: {time.time()-film_start:.1f}s")

        all_results['films'][film] = film_results

    # Save results
    output_file = RESULTS_DIR / "phase2_results.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"\n\nResults saved to: {output_file}")

    return all_results


def run_phase3(films=None, quick_test=False):
    """Run Phase 3: Advanced Analyses"""
    print("\n" + "=" * 80)
    print("PHASE 3: ADVANCED ANALYSES")
    print("=" * 80)
    print(DATA_INFO)

    if films is None:
        films = list(FILM_INFO.keys())

    if quick_test:
        films = films[:3]

    print(f"Films: {films}")
    print("-" * 80)

    all_results = {
        'phase': 3,
        'timestamp': datetime.now().isoformat(),
        'data_info': {
            'annotation_type': 'Consensus ratings from 44 annotators',
            'variables': '50 emotion items (CPM model)',
            'temporal_resolution': '1 Hz'
        },
        'films': {}
    }

    for film in films:
        print(f"\n{'='*60}")
        print(f"Processing: {film}")
        print(f"{'='*60}")

        film_results = {'film': film}

        # Load annotation
        try:
            annotation = load_annotation(film)
            film_results['annotation_file'] = f"Annot_{film}_stim.tsv.gz"
            print(f"  Annotation: {len(annotation)} seconds")
        except Exception as e:
            print(f"  ERROR loading annotation: {e}")
            continue

        # ---- Analysis 4: Emotion Peak Detection ----
        print("\n  [4] Emotion Peak Detection...")
        try:
            peak_results = analysis_emotion_peaks(annotation)
            film_results['emotion_peaks'] = {}
            for emotion, result in peak_results.items():
                print(f"      {emotion}: {result['n_peaks']} peaks")
                film_results['emotion_peaks'][emotion] = {
                    'n_peaks': result['n_peaks'],
                    'mean_interval_sec': result['mean_interval_sec']
                }
        except Exception as e:
            print(f"      ERROR: {e}")

        # ---- Analysis 5: Confusion Prediction ----
        print("\n  [5] Confusion Matrix Prediction...")
        try:
            confusion_results = analysis_confusion_prediction(annotation)
            print(f"      High-correlation pairs: {len(confusion_results['high_correlation_pairs'])}")
            for pair in confusion_results['high_correlation_pairs'][:3]:
                print(f"        {pair['emotion1']} <-> {pair['emotion2']}: r={pair['correlation']:.2f}")

            print(f"      Recommended groups:")
            for group_id, emotions in confusion_results['recommended_groups'].items():
                print(f"        Group {group_id}: {emotions}")

            film_results['confusion'] = {
                'high_correlation_pairs': confusion_results['high_correlation_pairs'],
                'recommended_groups': confusion_results['recommended_groups']
            }
        except Exception as e:
            print(f"      ERROR: {e}")

        # ---- Analysis 6: Frequency Band Analysis ----
        print("\n  [6] Frequency Band Analysis...")
        try:
            freq_results = analysis_frequency_bands(annotation)
            film_results['frequency_bands'] = {}
            for emotion, result in freq_results.items():
                if 'dominant_band' in result:
                    print(f"      {emotion}: dominant={result['dominant_band']}, low={result['low_band_variance_ratio']:.2f}")
                    film_results['frequency_bands'][emotion] = result
        except Exception as e:
            print(f"      ERROR: {e}")

        all_results['films'][film] = film_results

    # Save results
    output_file = RESULTS_DIR / "phase3_results.json"
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"\n\nResults saved to: {output_file}")

    # Generate plots
    print("\nGenerating plots...")
    try:
        # Use first film's results for plots
        first_film = films[0]
        annotation = load_annotation(first_film)

        peak_results = analysis_emotion_peaks(annotation)
        plot_emotion_peaks(peak_results, OUTPUT_DIR / "phase3_emotion_peaks.png")

        confusion_results = analysis_confusion_prediction(annotation)
        plot_confusion_matrix(confusion_results, OUTPUT_DIR / "phase3_confusion_matrix.png")

        freq_results = analysis_frequency_bands(annotation)
        plot_frequency_bands(freq_results, OUTPUT_DIR / "phase3_frequency_bands.png")
    except Exception as e:
        print(f"  Plot error: {e}")

    return all_results


def main():
    parser = argparse.ArgumentParser(description='Emo-FilM Full EDA Pipeline')
    parser.add_argument('--phase', type=str, default='all',
                        choices=['2', '3', 'all'],
                        help='Which phase to run')
    parser.add_argument('--film', type=str, default=None,
                        help='Single film to test (e.g., BigBuckBunny)')
    parser.add_argument('--quick', action='store_true',
                        help='Quick test mode (fewer films/subjects)')
    parser.add_argument('--n-subjects', type=int, default=10,
                        help='Number of subjects for Phase 2')

    args = parser.parse_args()

    films = [args.film] if args.film else None

    print("=" * 80)
    print("EMO-FILM FULL EDA PIPELINE")
    print("=" * 80)
    print(f"Start time: {datetime.now()}")
    print(f"Phase: {args.phase}")
    print(f"Quick test: {args.quick}")
    if films:
        print(f"Film: {films}")

    if args.phase in ['2', 'all']:
        run_phase2(films=films, n_subjects=args.n_subjects, quick_test=args.quick)

    if args.phase in ['3', 'all']:
        run_phase3(films=films, quick_test=args.quick)

    print("\n" + "=" * 80)
    print(f"COMPLETED: {datetime.now()}")
    print("=" * 80)


if __name__ == "__main__":
    main()
