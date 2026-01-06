#!/usr/bin/env python
"""Timeseries Benchmark Script for BEACON.

This script evaluates models on timeseries prediction tasks:
- Prosody prediction (f0, intensity)
- Linguistic prediction (logfreq)
- Syntactic complexity (top_down, bottom_up, left_corner)

Protocol:
1. Load fMRI data and align annotations using HRF correction
2. Split subjects: 80% train, 20% test
3. Run 5-fold CV on train pool (subject-level split)
4. Evaluate on hold-out test subjects
5. Save results with sparse-aware metrics

Usage:
    # LePetitPrince (default)
    python scripts/run_benchmark_timeseries.py --model pca_ridge --target f0
    python scripts/run_benchmark_timeseries.py --model pca_ridge --target intensity --section 2

    # Narratives
    python scripts/run_benchmark_timeseries.py --dataset narratives --model pca_ridge --target f0 --story pieman
    python scripts/run_benchmark_timeseries.py --dataset narratives --model pca_ridge --target intensity --story tunnel

Models: pca_ridge (foundation models use run_benchmark_timeseries_fm.py)
Datasets: lepetitprince (default), narratives
Targets: f0, intensity, logfreq (LPP only), top_down, bottom_up, left_corner (LPP only)
"""

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from beacon.evaluation.results import EvalResult
from beacon.evaluation.metrics import timeseries_metrics, subject_averaged_correlation, multioutput_timeseries_metrics

# ============================================================
# Configuration
# ============================================================

# Dataset configurations
DATASET_CONFIGS = {
    "lepetitprince": {
        "data_dir": "/storage/connectome/kimbo/ds003643",
        "id": "LePetitPrince",
        "targets": ["f0", "intensity", "logfreq", "top_down", "bottom_up", "left_corner", "glove", "bert"],
    },
    "narratives": {
        "data_dir": "/storage/connectome/kimbo/ds002345",
        "id": "Narratives",
        "targets": ["f0", "intensity"],  # Only prosody available
    },
}

RESULTS_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/results")

# Standard evaluation settings
EVAL_CONFIG = {
    "test_size": 0.2,       # 20% hold-out test (subject-level)
    "n_folds": 5,           # 5-fold CV on train pool
    "random_state": 42,
}

# Task configuration
TASK_CONFIG = {
    "hrf_method": "convolve",  # Use convolution for accuracy
    "hrf_model": "spm",        # SPM canonical HRF
    "aggregation": "mean",     # Mean aggregation
}

# Model hyperparameters
MODEL_CONFIGS = {
    "pca_ridge": {"n_components": 50},
}

# Target-specific settings
TARGET_INFO = {
    "f0": {"name": "Pitch", "category": "prosody", "sparse": False, "multioutput": False},
    "intensity": {"name": "Intensity", "category": "prosody", "sparse": True, "multioutput": False},
    "logfreq": {"name": "WordFrequency", "category": "linguistic", "sparse": False, "multioutput": False},
    "top_down": {"name": "SyntaxTopDown", "category": "syntactic", "sparse": False, "multioutput": False},
    "bottom_up": {"name": "SyntaxBottomUp", "category": "syntactic", "sparse": False, "multioutput": False},
    "left_corner": {"name": "SyntaxLeftCorner", "category": "syntactic", "sparse": False, "multioutput": False},
    # Embedding targets (multi-output: 50 dimensions after PCA)
    # Based on Caucheteux & King (2022) Communications Biology
    "glove": {"name": "GloVeEmbedding", "category": "semantic", "sparse": False, "multioutput": True, "n_components": 50},
    "bert": {"name": "BERTEmbedding", "category": "semantic", "sparse": False, "multioutput": True, "n_components": 50},
}


# ============================================================
# Data Loading with TimeseriesTask
# ============================================================

def load_timeseries_data_lepetitprince(target: str, section: int = 1):
    """Load LePetitPrince fMRI and aligned timeseries targets.

    Args:
        target: Target signal (f0, intensity, logfreq, etc.)
        section: Which section/run to use (1-9)

    Returns:
        X_list: List of feature arrays (one per subject)
        y_list: List of target arrays (one per subject)
        subject_ids: List of subject IDs
    """
    from beacon.datasets import LePetitPrinceDataset
    from beacon.tasks import TimeseriesTask

    config = DATASET_CONFIGS["lepetitprince"]
    data_dir = config["data_dir"]

    print(f"Loading LePetitPrince dataset from {data_dir}...")
    print(f"Target: {target}, Section: {section}")

    # Load dataset for specific run/section
    ds = LePetitPrinceDataset(
        data_dir=data_dir,
        language='EN',
        run=section,  # Use section number to select run
    )
    print(f"Total subjects: {len(ds)}")

    # Create timeseries task with target-specific settings
    task_kwargs = {
        "dataset": ds,
        "target": target,
        "hrf_method": TASK_CONFIG["hrf_method"],
        "hrf_model": TASK_CONFIG["hrf_model"],
        "aggregation": TASK_CONFIG["aggregation"],
    }

    # Add embedding-specific settings
    target_info = TARGET_INFO.get(target, {})
    if target_info.get("multioutput"):
        task_kwargs["n_components"] = target_info.get("n_components", 50)
        task_kwargs["apply_hrf_to_embedding"] = True

    task = TimeseriesTask(**task_kwargs)

    print(f"Task: {task.task_name}")
    print(f"HRF method: {TASK_CONFIG['hrf_method']}, model: {TASK_CONFIG['hrf_model']}")

    # Collect data per subject
    X_list = []
    y_list = []
    subject_ids = []

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subj_id = meta['subject_id']

        # Get aligned target for this subject
        annotation = task._load_annotation()
        section_num = meta.get('section', section)
        n_trs = fmri.shape[0]
        tr = meta.get('tr', 2.0)

        aligned_target = task._align_to_trs(
            annotation=annotation,
            section=section_num,
            n_trs=n_trs,
            tr=tr,
        )

        if aligned_target is None:
            print(f"  [{i+1}/{len(ds)}] {subj_id}: SKIPPED (alignment failed)")
            continue

        # Extract features (flatten each TR)
        features = task._extract_features(fmri)

        print(f"  [{i+1}/{len(ds)}] {subj_id}: fMRI={features.shape}, target={aligned_target.shape}")

        X_list.append(features)
        y_list.append(aligned_target)
        subject_ids.append(subj_id)

    print(f"\nLoaded {len(X_list)} subjects with valid alignments")
    if len(X_list) > 0:
        print(f"TRs per subject: {X_list[0].shape[0]}")
        print(f"Features per TR: {X_list[0].shape[1]}")

    return X_list, y_list, subject_ids


def load_timeseries_data_narratives(target: str, story: str = "pieman"):
    """Load Narratives fMRI and aligned timeseries targets.

    Args:
        target: Target signal (f0, intensity)
        story: Which story to use (e.g., 'pieman', 'tunnel')

    Returns:
        X_list: List of feature arrays (one per scan)
        y_list: List of target arrays (one per scan)
        subject_ids: List of subject/scan IDs
    """
    from beacon.datasets import NarrativesDataset

    config = DATASET_CONFIGS["narratives"]
    data_dir = config["data_dir"]

    print(f"Loading Narratives dataset from {data_dir}...")
    print(f"Target: {target}, Story: {story}")

    # Validate target
    if target not in config["targets"]:
        raise ValueError(f"Target '{target}' not available for Narratives. "
                        f"Available: {config['targets']}")

    # Load dataset for specific story
    ds = NarrativesDataset(
        data_dir=data_dir,
        stories=story,
    )
    print(f"Total scans: {len(ds)}")

    # Load prosody aligned to TRs (using dataset's built-in method)
    prosody_data = ds.load_prosody(target=target)
    story_prosody = prosody_data['data']

    if story not in story_prosody:
        raise ValueError(f"No prosody data for story '{story}'")

    aligned_prosody = story_prosody[story]
    print(f"Prosody aligned to TRs: shape={aligned_prosody.shape}")

    # Collect data per scan (subject × story)
    X_list = []
    y_list = []
    subject_ids = []
    skipped = 0

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subj_id = meta['subject_id']
        scan_story = meta.get('story', story)

        # Verify story matches
        if scan_story != story:
            skipped += 1
            continue

        n_trs_fmri = fmri.shape[0]
        n_trs_prosody = aligned_prosody.shape[0]

        # Ensure alignment (truncate to shorter length)
        n_trs = min(n_trs_fmri, n_trs_prosody)

        if n_trs < 10:  # Skip very short scans
            print(f"  [{i+1}/{len(ds)}] {subj_id}: SKIPPED (too short: {n_trs} TRs)")
            skipped += 1
            continue

        # Truncate to match lengths
        fmri_truncated = fmri[:n_trs]
        prosody_truncated = aligned_prosody[:n_trs]

        # Flatten fMRI per TR (temporal_mean already gives per-TR, need to flatten spatial)
        # fMRI shape is (T, X, Y, Z) -> flatten to (T, X*Y*Z)
        if fmri_truncated.ndim == 4:
            features = fmri_truncated.reshape(n_trs, -1)
        else:
            features = fmri_truncated  # Already flattened

        print(f"  [{i+1}/{len(ds)}] {subj_id}: fMRI={features.shape}, target={prosody_truncated.shape}")

        X_list.append(features)
        y_list.append(prosody_truncated)
        subject_ids.append(subj_id)

    print(f"\nLoaded {len(X_list)} scans with valid alignments")
    if skipped > 0:
        print(f"Skipped {skipped} scans (wrong story or too short)")
    if len(X_list) > 0:
        print(f"TRs per scan: ~{X_list[0].shape[0]}")
        print(f"Features per TR: {X_list[0].shape[1]}")

    return X_list, y_list, subject_ids


def load_timeseries_data(dataset_name: str, target: str, **kwargs):
    """Load fMRI and aligned timeseries targets (dispatcher).

    Args:
        dataset_name: 'lepetitprince' or 'narratives'
        target: Target signal (f0, intensity, etc.)
        **kwargs: Dataset-specific arguments (section, story)

    Returns:
        X_list: List of feature arrays
        y_list: List of target arrays
        subject_ids: List of subject IDs
    """
    if dataset_name == "lepetitprince":
        section = kwargs.get("section", 1)
        return load_timeseries_data_lepetitprince(target, section)
    elif dataset_name == "narratives":
        story = kwargs.get("story", "pieman")
        return load_timeseries_data_narratives(target, story)
    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")


# ============================================================
# Model Factory
# ============================================================

def create_model(model_name: str, config: Dict):
    """Create model instance.

    All timeseries tasks use regression mode (not classification).
    """
    # Timeseries is always regression
    config = {**config, 'task_type': 'regression'}

    if model_name == "pca_ridge":
        from beacon.models.baselines import PCARidgeBaseline
        return PCARidgeBaseline(**config)
    else:
        raise ValueError(f"Unknown model: {model_name}")


# ============================================================
# Evaluation Engine
# ============================================================

def run_timeseries_evaluation(
    model_name: str,
    target: str,
    X_list: List[np.ndarray],
    y_list: List[np.ndarray],
    subject_ids: List[str],
    config: Dict,
) -> Dict[str, Any]:
    """Run timeseries evaluation with subject-level train/test split.

    Key difference from scalar evaluation:
    - Split is at subject level (not TR level)
    - Each subject has multiple TRs
    - Metrics include sparse-aware metrics for zero-inflated targets

    Args:
        model_name: Name of model
        target: Target signal name
        X_list: List of feature arrays (per subject)
        y_list: List of target arrays (per subject)
        subject_ids: Subject IDs
        config: Model configuration

    Returns:
        Results dictionary
    """
    from sklearn.model_selection import train_test_split, KFold

    n_subjects = len(X_list)
    indices = np.arange(n_subjects)
    target_info = TARGET_INFO[target]
    is_sparse = target_info["sparse"]
    is_multioutput = target_info.get("multioutput", False)

    # Choose metric function based on target type
    def compute_metrics(y_true, y_pred):
        if is_multioutput:
            return multioutput_timeseries_metrics(y_true, y_pred)
        else:
            return timeseries_metrics(y_true, y_pred, include_sparse_metrics=is_sparse)

    # Choose stack function based on target type (2D vs 1D)
    def stack_targets(y_list):
        if is_multioutput:
            return np.vstack(y_list)
        else:
            return np.concatenate(y_list)

    print(f"\n{'='*60}")
    print(f"TIMESERIES EVALUATION: {model_name.upper()} - {target.upper()}")
    print(f"{'='*60}")
    print(f"Sparse target: {is_sparse}")
    print(f"Multi-output: {is_multioutput}")
    if is_multioutput:
        print(f"Output dimensions: {target_info.get('n_components', 50)}")
    print(f"Protocol: Subject-level {int((1-EVAL_CONFIG['test_size'])*100)}% train / {int(EVAL_CONFIG['test_size']*100)}% test")
    print(f"CV: {EVAL_CONFIG['n_folds']}-fold on train subjects")

    # Step 1: Split subjects into train pool and test set
    train_idx, test_idx = train_test_split(
        indices,
        test_size=EVAL_CONFIG["test_size"],
        random_state=EVAL_CONFIG["random_state"],
    )

    # Gather train/test data
    X_pool = [X_list[i] for i in train_idx]
    y_pool = [y_list[i] for i in train_idx]
    X_test = [X_list[i] for i in test_idx]
    y_test = [y_list[i] for i in test_idx]
    ids_pool = [subject_ids[i] for i in train_idx]
    ids_test = [subject_ids[i] for i in test_idx]

    print(f"\nTrain pool: {len(X_pool)} subjects ({sum(x.shape[0] for x in X_pool)} TRs)")
    print(f"Test set: {len(X_test)} subjects ({sum(x.shape[0] for x in X_test)} TRs)")

    # Step 2: Run K-fold CV on train pool (subject-level)
    print(f"\n--- {EVAL_CONFIG['n_folds']}-Fold Cross-Validation ---")

    cv = KFold(
        n_splits=EVAL_CONFIG["n_folds"],
        shuffle=True,
        random_state=EVAL_CONFIG["random_state"],
    )

    fold_results = []
    for fold_idx, (fold_train_idx, fold_val_idx) in enumerate(cv.split(X_pool)):
        print(f"\n  Fold {fold_idx + 1}/{EVAL_CONFIG['n_folds']}...")

        # Get fold data (subject level)
        X_fold_train = [X_pool[i] for i in fold_train_idx]
        y_fold_train = [y_pool[i] for i in fold_train_idx]
        X_fold_val = [X_pool[i] for i in fold_val_idx]
        y_fold_val = [y_pool[i] for i in fold_val_idx]

        # Stack TRs for training
        X_train_stacked = np.vstack(X_fold_train)
        y_train_stacked = stack_targets(y_fold_train)

        # Train model
        model = create_model(model_name, config)
        start = time.time()
        model.fit(X_train_stacked, y_train_stacked)
        train_time = time.time() - start

        # Predict on validation subjects (keep subject structure for metrics)
        val_metrics_list = []
        for i, (X_val, y_val) in enumerate(zip(X_fold_val, y_fold_val)):
            y_pred = model.predict(X_val)
            subj_metrics = compute_metrics(y_val, y_pred)
            val_metrics_list.append(subj_metrics)

        # Average metrics across validation subjects
        fold_metrics = {}
        for key in val_metrics_list[0].keys():
            # Skip list-type metrics (like per_dim_correlation)
            if isinstance(val_metrics_list[0][key], list):
                continue
            values = [m[key] for m in val_metrics_list if not np.isnan(m[key])]
            fold_metrics[key] = float(np.mean(values)) if values else float('nan')

        print(f"    Corr: {fold_metrics['correlation']:.4f}, MSE: {fold_metrics['mse']:.4f} (time: {train_time:.1f}s)")
        if is_sparse:
            print(f"    Non-zero Corr: {fold_metrics.get('non_zero_correlation', float('nan')):.4f}")

        fold_results.append(fold_metrics)

    # Aggregate CV results
    cv_metrics = {}
    cv_std = {}
    for key in fold_results[0].keys():
        # Skip list-type metrics
        if isinstance(fold_results[0][key], list):
            continue
        values = [f[key] for f in fold_results if not np.isnan(f[key])]
        cv_metrics[key] = float(np.mean(values)) if values else float('nan')
        cv_std[key] = float(np.std(values)) if values else float('nan')

    print(f"\n  CV Summary:")
    print(f"    correlation: {cv_metrics['correlation']:.4f} +/- {cv_std['correlation']:.4f}")
    print(f"    mse: {cv_metrics['mse']:.4f} +/- {cv_std['mse']:.4f}")

    # Step 3: Train final model on full train pool
    print(f"\n--- Training Final Model on Full Train Pool ---")

    X_pool_stacked = np.vstack(X_pool)
    y_pool_stacked = stack_targets(y_pool)

    final_model = create_model(model_name, config)
    start = time.time()
    final_model.fit(X_pool_stacked, y_pool_stacked)
    final_train_time = time.time() - start

    # Train metrics
    y_pred_train = final_model.predict(X_pool_stacked)
    train_metrics = compute_metrics(y_pool_stacked, y_pred_train)

    # Step 4: Evaluate on hold-out test subjects
    print(f"\n--- Evaluating on Hold-out Test Subjects ---")

    test_metrics_list = []
    test_subject_corrs = []

    for i, (X_subj, y_subj, subj_id) in enumerate(zip(X_test, y_test, ids_test)):
        y_pred = final_model.predict(X_subj)
        subj_metrics = compute_metrics(y_subj, y_pred)
        test_metrics_list.append(subj_metrics)
        test_subject_corrs.append(subj_metrics['correlation'])
        print(f"  {subj_id}: corr={subj_metrics['correlation']:.4f}")

    # Average test metrics across subjects
    test_metrics = {}
    for key in test_metrics_list[0].keys():
        # Skip list-type metrics (like per_dim_correlation)
        if isinstance(test_metrics_list[0][key], list):
            continue
        values = [m[key] for m in test_metrics_list if not np.isnan(m[key])]
        test_metrics[key] = float(np.mean(values)) if values else float('nan')

    # Add subject-averaged correlation with std
    test_metrics['subject_corr_mean'] = float(np.mean(test_subject_corrs))
    test_metrics['subject_corr_std'] = float(np.std(test_subject_corrs))

    # Print summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"  Train:  corr = {train_metrics['correlation']:.4f}")
    print(f"  CV Val: corr = {cv_metrics['correlation']:.4f} +/- {cv_std['correlation']:.4f}")
    print(f"  Test:   corr = {test_metrics['correlation']:.4f}")
    print(f"          subject avg = {test_metrics['subject_corr_mean']:.4f} +/- {test_metrics['subject_corr_std']:.4f}")

    if is_sparse:
        print(f"\n  Sparse metrics (test):")
        print(f"    non_zero_corr = {test_metrics.get('non_zero_correlation', float('nan')):.4f}")
        print(f"    sparsity = {test_metrics.get('sparsity', 0):.2%}")
        print(f"    silence_f1 = {test_metrics.get('silence_f1', float('nan')):.4f}")

    return {
        "train_metrics": train_metrics,
        "cv_metrics": cv_metrics,
        "cv_std": cv_std,
        "test_metrics": test_metrics,
        "fold_results": fold_results,
        "n_train_subjects": len(X_pool),
        "n_test_subjects": len(X_test),
        "n_train_trs": sum(x.shape[0] for x in X_pool),
        "n_test_trs": sum(x.shape[0] for x in X_test),
        "train_time": final_train_time,
    }


# ============================================================
# Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="BEACON Timeseries Benchmark")
    parser.add_argument("--dataset", default="lepetitprince",
                        choices=list(DATASET_CONFIGS.keys()),
                        help="Dataset to use (default: lepetitprince)")
    parser.add_argument("--model", required=True,
                        choices=["pca_ridge"],
                        help="Model to evaluate")
    parser.add_argument("--target", required=True,
                        choices=list(TARGET_INFO.keys()),
                        help="Target signal to predict")
    parser.add_argument("--section", type=int, default=1,
                        help="Section/run for LePetitPrince (1-9, default: 1)")
    parser.add_argument("--story", default="pieman",
                        help="Story for Narratives (default: pieman)")
    parser.add_argument("--hrf-method", default="convolve",
                        choices=["convolve", "shift"],
                        help="HRF correction method (default: convolve)")
    parser.add_argument("--experiment-id", default=None,
                        help="Experiment ID (default: auto-generated)")
    args = parser.parse_args()

    # Validate target is available for dataset
    available_targets = DATASET_CONFIGS[args.dataset]["targets"]
    if args.target not in available_targets:
        print(f"ERROR: Target '{args.target}' not available for dataset '{args.dataset}'")
        print(f"Available targets: {available_targets}")
        sys.exit(1)

    # Generate experiment ID
    if args.experiment_id is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        hrf_tag = "conv" if args.hrf_method == "convolve" else "shift"
        if args.dataset == "lepetitprince":
            args.experiment_id = f"{args.model}_{args.target}_{hrf_tag}_sec{args.section}_{timestamp}"
        else:  # narratives
            args.experiment_id = f"{args.model}_{args.target}_{hrf_tag}_{args.story}_{timestamp}"

    # Update task config with command line argument
    TASK_CONFIG["hrf_method"] = args.hrf_method

    # Build dataset identifier
    config = DATASET_CONFIGS[args.dataset]
    if args.dataset == "lepetitprince":
        dataset_id = f"{config['id']}-EN-Sec{args.section}"
    else:  # narratives
        dataset_id = f"{config['id']}-{args.story}"

    print("=" * 60)
    print("BEACON Timeseries Benchmark")
    print("=" * 60)
    print(f"Dataset: {args.dataset}")
    print(f"Model: {args.model}")
    print(f"Target: {args.target} ({TARGET_INFO[args.target]['name']})")
    if args.dataset == "lepetitprince":
        print(f"Section: {args.section}")
    else:
        print(f"Story: {args.story}")
    print(f"Experiment ID: {args.experiment_id}")
    print(f"Eval config: {EVAL_CONFIG}")
    print(f"Task config: {TASK_CONFIG}")

    # Load data
    X_list, y_list, subject_ids = load_timeseries_data(
        dataset_name=args.dataset,
        target=args.target,
        section=args.section,
        story=args.story,
    )

    if len(X_list) == 0:
        print("ERROR: No valid subjects loaded!")
        sys.exit(1)

    # Get model config
    config = MODEL_CONFIGS.get(args.model, {})

    # Run evaluation
    results = run_timeseries_evaluation(
        model_name=args.model,
        target=args.target,
        X_list=X_list,
        y_list=y_list,
        subject_ids=subject_ids,
        config=config,
    )

    # Create EvalResult
    eval_result = EvalResult(
        experiment_id=args.experiment_id,
        benchmark_id=f"BM-TIMESERIES-{args.target.upper()}",
        model_id=args.model,
        metrics=results["test_metrics"],
        dataset_id=dataset_id,
        cv_results={
            "n_folds": EVAL_CONFIG["n_folds"],
            "mean": results["cv_metrics"],
            "std": results["cv_std"],
            "fold_results": results["fold_results"],
        },
        metadata={
            "train_metrics": results["train_metrics"],
            "n_train_subjects": results["n_train_subjects"],
            "n_test_subjects": results["n_test_subjects"],
            "n_train_trs": results["n_train_trs"],
            "n_test_trs": results["n_test_trs"],
            "train_time_seconds": results["train_time"],
            "eval_config": EVAL_CONFIG,
            "task_config": TASK_CONFIG,
            "model_config": config,
            "target_info": TARGET_INFO[args.target],
        },
    )

    # Save to YAML
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    yaml_path = RESULTS_DIR / f"{args.experiment_id}.yaml"
    eval_result.to_yaml(yaml_path)
    print(f"\n{'='*60}")
    print(f"Results saved to: {yaml_path}")
    print("=" * 60)

    # Print final result
    print(eval_result)


if __name__ == "__main__":
    main()
