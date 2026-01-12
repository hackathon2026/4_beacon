#!/usr/bin/env python
"""Standard Benchmark Script for BEACON.

This script follows the official evaluation protocol:
1. Split data: 80% train pool, 20% test set
2. Run 5-fold CV on train pool
3. Train final model on full train pool
4. Evaluate on hold-out test set
5. Save results to YAML

Usage:
    python scripts/run_benchmark.py --model neuromamba --task sex
    python scripts/run_benchmark.py --model swift --task age
    python scripts/run_benchmark.py --model brainjepa --task sex

Models: neuromamba, swift, brainjepa, pca_ridge
Tasks: sex, age
"""

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))


# ============================================================
# GPU Profiling
# ============================================================

def log_gpu_memory(stage: str) -> None:
    """Log GPU memory usage at a specific stage.

    Args:
        stage: Description of the current stage (e.g., "data_load", "forward", "backward")
    """
    try:
        import torch
        if torch.cuda.is_available():
            allocated = torch.cuda.memory_allocated() / 1e9
            reserved = torch.cuda.memory_reserved() / 1e9
            max_allocated = torch.cuda.max_memory_allocated() / 1e9
            print(f"[GPU] {stage}: {allocated:.2f}GB allocated, {reserved:.2f}GB reserved, {max_allocated:.2f}GB peak")
    except ImportError:
        pass  # torch not available


def reset_gpu_peak_memory() -> None:
    """Reset GPU peak memory statistics."""
    try:
        import torch
        if torch.cuda.is_available():
            torch.cuda.reset_peak_memory_stats()
    except ImportError:
        pass


def get_gpu_peak_memory() -> Optional[float]:
    """Get peak GPU memory usage in GB.

    Returns:
        Peak GPU memory in GB, or None if GPU not available.
    """
    try:
        import torch
        if torch.cuda.is_available():
            return torch.cuda.max_memory_allocated() / 1e9
    except ImportError:
        pass
    return None


from beacon.evaluation.results import EvalResult

# ============================================================
# Configuration
# ============================================================

# Dataset configurations
DATASET_CONFIGS = {
    "lepetitprince": {
        "data_dir": "/storage/connectome/kimbo/ds003643",
        "id": "LePetitPrince-EN",
        "tasks": ["sex", "age"],
    },
    "song": {
        "data_dir": "/storage/connectome/kimbo/ds004592",
        "id": "SONG",
        "tasks": ["sex", "age", "context"],
    },
    "narratives": {
        "data_dir": "/storage/connectome/kimbo/ds002345",
        "id": "Narratives",
        "tasks": ["sex", "age", "story"],
    },
    "mrbean": {
        "data_dir": "/storage/connectome/kimbo/Mr_Bean",
        "id": "MrBean",
        "tasks": ["content", "ordering"],  # No sex/age data available
    },
    "sherlock": {
        "data_dir": "/storage/connectome/kimbo/Sherlock",
        "id": "Sherlock",
        "tasks": ["arousal"],  # No demographics, arousal annotation
    },
    "emofilm": {
        "data_dir": "/storage/bigdata/Emo-FilM/brain_data",
        "id": "Emo-FilM",
        "tasks": ["sex", "age", "emotion_good", "emotion_valence"],
        "annotation_dir": "/storage/bigdata/Emo-FilM/annotations/derivatives",
    },
}

# Default dataset (for backwards compatibility)
DEFAULT_DATASET = "lepetitprince"
DATA_DIR = DATASET_CONFIGS[DEFAULT_DATASET]["data_dir"]
RESULTS_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/results")
CACHE_DIR = Path(DATA_DIR) / "derivatives" / ".beacon_cache" / "voxel_cache"

# Standard evaluation settings (must be consistent across all models)
EVAL_CONFIG = {
    "test_size": 0.2,       # 20% hold-out test
    "n_folds": 5,           # 5-fold CV on train pool
    "random_state": 42,     # For reproducibility
}

# Pretrained checkpoint paths (set via --checkpoint or use defaults)
PRETRAINED_CHECKPOINTS = {
    "neuromamba": {
        "1M_E128": "/storage/connectome/jubin/neuromamba/1M_E128.pt",
        "3M_E192": "/storage/connectome/jubin/neuromamba/3M_E192.pt",
        "5M_E256": "/storage/connectome/jubin/neuromamba/5M_E256.pt",
        "default": "/storage/connectome/jubin/neuromamba/5M_E256.pt",  # 5M as default
    },
    "swift": {
        "contrastive": "/scratch/connectome/kimbo/SwiFT_test/SwiFT/pretrained_models/contrastive_pretrained.ckpt",
        "default": None,  # TODO: set when available
    },
    "brainjepa": {
        "default": None,  # TODO: set when available
    },
}

# Model variant to embed_dim mapping
MODEL_EMBED_DIMS = {
    "fmamba_small": 256,
    "fmamba_base": 512,
    "1M_E128": 128,
    "3M_E192": 192,
    "5M_E256": 256,
}

# Model-specific hyperparameters
MODEL_CONFIGS = {
    "neuromamba": {
        "model_name": "fmamba_base",  # Will be overridden by checkpoint variant
        "sequence_length": 20,
        "num_epochs": 50,
        "batch_size": 2,
        "learning_rate": 1e-4,
        "patience": 10,
        "freeze_encoder": False,  # Will be True for pretrained
    },
    "swift": {
        "model_name": "swin4d_small",
        "sequence_length": 20,
        "num_epochs": 50,
        "batch_size": 2,
        "learning_rate": 1e-4,
        "patience": 10,
        "freeze_encoder": False,
    },
    "brainjepa": {
        "sequence_length": 20,
        "num_epochs": 50,
        "batch_size": 4,
        "learning_rate": 1e-4,
        "patience": 10,
        "freeze_encoder": False,
    },
    "pca_ridge": {
        "n_components": 50,
    },
}


# ============================================================
# Data Loading
# ============================================================

def load_dataset(dataset_name: str = "lepetitprince", task: str = "sex", expand_runs: bool = False):
    """Load dataset with metadata.

    Args:
        dataset_name: Name of the dataset ('lepetitprince' or 'song')
        task: Task type - affects which data to load
              - 'story': Load all stories for classification
              - 'sex'/'age': Load single story/run for efficiency
        expand_runs: If True, each (subject, run) pair becomes a separate sample.
                    Useful for scalar tasks to increase effective sample size.

    Returns:
        X_raw: List of fMRI data (T, voxels) per subject
        y_sex: Array of sex labels (0=M, 1=F)
        y_age: Array of ages
        y_story: Array of story labels (for story task)
        subject_ids: List of subject IDs
        affine: Affine matrix
    """
    import nibabel as nib

    config = DATASET_CONFIGS[dataset_name]
    data_dir = config["data_dir"]

    if dataset_name == "lepetitprince":
        from beacon.datasets import LePetitPrinceDataset
        print(f"Loading LePetitPrince dataset from {data_dir}...")
        if expand_runs:
            print("  expand_runs=True: Each (subject, run) pair is a separate sample")
        ds = LePetitPrinceDataset(data_dir=data_dir, language='EN', expand_runs=expand_runs)
    elif dataset_name == "song":
        from beacon.datasets import SONGDataset
        print(f"Loading SONG dataset from {data_dir}...")
        # Use single run for faster loading (sitcomep1 is representative)
        ds = SONGDataset(data_dir=data_dir, runs='sitcomep1')
    elif dataset_name == "narratives":
        from beacon.datasets import NarrativesDataset
        print(f"Loading Narratives dataset from {data_dir}...")
        if task == "story":
            # For story classification, load all 19 stories
            print("  Loading ALL stories for story classification (19 classes, ~809 scans)...")
            ds = NarrativesDataset(data_dir=data_dir, stories='all')
        else:
            # For sex/age, use pieman only (most subjects, faster)
            ds = NarrativesDataset(data_dir=data_dir, stories=['pieman'])
    elif dataset_name == "mrbean":
        from beacon.datasets import MrBeanDataset
        print(f"Loading MrBean dataset from {data_dir}...")
        ds = MrBeanDataset(data_dir=data_dir)
    elif dataset_name == "sherlock":
        from beacon.datasets import SherlockDataset
        print(f"Loading Sherlock dataset from {data_dir}...")
        ds = SherlockDataset(data_dir=data_dir)
    elif dataset_name == "emofilm":
        from beacon.datasets import EmoFilMDataset
        print(f"Loading Emo-FilM dataset from {data_dir}...")
        # For emotion tasks, expand_films is important to have enough samples
        expand_films = task.startswith("emotion_") or expand_runs
        ds = EmoFilMDataset(data_dir=data_dir, expand_films=expand_films)
        print(f"  expand_films={expand_films}: {len(ds)} (subject, film) samples")
    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")

    print(f"Total subjects/scans: {len(ds)}")

    # Get affine from first subject
    fmri0, meta0 = ds[0]
    subj_id0 = meta0['subject_id']

    # Find func directory based on dataset structure
    if dataset_name == "song":
        # SONG has session structure: ses-01, ses-02
        func_dir = Path(data_dir) / 'derivatives' / subj_id0 / 'ses-01' / 'func'
    elif dataset_name == "emofilm":
        # Emo-FilM has session structure: ses-1, ses-2, ses-3, ses-4
        func_dir = Path(data_dir) / 'derivatives' / 'preprocessing' / subj_id0 / 'ses-1' / 'func'
    else:
        # Others: derivatives/sub-XX/func
        func_dir = Path(data_dir) / 'derivatives' / subj_id0 / 'func'

    nii_files = list(func_dir.glob('*_bold.nii.gz'))
    if not nii_files:
        nii_files = list(func_dir.glob('*_space-MNI*_bold.nii.gz'))
    affine = nib.load(nii_files[0]).affine

    # Collect all data
    X_raw = []
    y_sex = []
    y_age = []
    y_story = []  # For story classification
    subject_ids = []

    # For datasets without demographics, load all subjects
    require_demographics = dataset_name in ["lepetitprince", "song", "narratives", "emofilm"]
    # For story task, we don't require demographics - classify by story content
    if task == "story":
        require_demographics = False

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subj_id = meta['subject_id']
        sex = meta.get('sex')
        age = meta.get('age')
        story = meta.get('story')  # For Narratives

        # Skip if demographics required but missing
        if require_demographics and sex is None:
            continue

        print(f"  [{i+1}/{len(ds)}] {subj_id}: sex={sex}, age={age}" +
              (f", story={story}" if story else ""))

        X_raw.append(fmri)
        y_sex.append(1 if sex == 'F' else (0 if sex == 'M' else -1))
        y_age.append(float(age) if age is not None else np.nan)
        y_story.append(story if story else 'unknown')
        subject_ids.append(subj_id)

    y_sex = np.array(y_sex)
    y_age = np.array(y_age)

    # Convert story labels to numeric
    if dataset_name == "narratives" and task == "story":
        unique_stories = sorted(set(y_story))
        story_to_idx = {s: i for i, s in enumerate(unique_stories)}
        y_story = np.array([story_to_idx[s] for s in y_story])
        print(f"\nStory classes: {len(unique_stories)} ({unique_stories[:5]}...)")
    else:
        y_story = np.array([0] * len(y_sex))  # Placeholder

    print(f"\nLoaded {len(X_raw)} subjects/scans")
    if require_demographics:
        print(f"Sex distribution: M={np.sum(y_sex==0)}, F={np.sum(y_sex==1)}")

    return X_raw, y_sex, y_age, y_story, subject_ids, affine, data_dir


# ============================================================
# Model Factory
# ============================================================

def create_model(model_name: str, task_type: str, config: Dict, data_dir: str = None):
    """Create model instance based on name."""
    # Compute cache directory based on data_dir
    if data_dir:
        cache_dir = Path(data_dir) / "derivatives" / ".beacon_cache" / "voxel_cache"
    else:
        cache_dir = CACHE_DIR

    # Determine task configuration
    is_classification = task_type in ["sex", "context", "story"]
    if task_type == "sex":
        num_classes = 2
    elif task_type == "context":
        num_classes = 7
    elif task_type == "story":
        num_classes = 19  # Narratives stories
    else:
        num_classes = 1  # regression (age, content, ordering)

    if model_name == "neuromamba":
        from beacon.models.foundation.neuromamba import NeuroMambaModel
        return NeuroMambaModel(
            task_type="classification" if is_classification else "regression",
            num_classes=num_classes,
            img_size=(96, 96, 96, config["sequence_length"]),
            auto_preprocess=True,
            cache_dir=str(cache_dir),
            **{k: v for k, v in config.items() if k != "sequence_length"},
        )

    elif model_name == "swift":
        from beacon.models.foundation.swift import SwiFTModel
        return SwiFTModel(
            task_type="classification" if is_classification else "regression",
            num_classes=num_classes,
            img_size=(96, 96, 96, config["sequence_length"]),
            auto_preprocess=True,
            cache_dir=str(cache_dir),
            **{k: v for k, v in config.items() if k != "sequence_length"},
        )

    elif model_name == "brainjepa":
        from beacon.models.foundation.brain_jepa import BrainJEPAModel
        return BrainJEPAModel(
            task_type="classification" if is_classification else "regression",
            num_classes=num_classes,
            auto_preprocess=True,
            data_dir=str(data_dir) if data_dir else str(DATA_DIR),
            cache_dir=str(cache_dir / "roi_cache"),
            **config,
        )

    elif model_name == "pca_ridge":
        from beacon.models.baselines import PCARidgeBaseline
        return PCARidgeBaseline(**config)


    else:
        raise ValueError(f"Unknown model: {model_name}")


# ============================================================
# Preprocessing Helpers
# ============================================================

def preprocess_for_baselines(X_raw: List) -> np.ndarray:
    """Preprocess fMRI data for baseline models (pca_ridge).

    For baseline models, we need to convert 4D fMRI arrays to 2D feature matrix:
    1. Take temporal mean of each 4D fMRI: (x, y, z, t) → (x, y, z)
    2. Resample to common shape if needed (handles varying subject dimensions)
    3. Flatten to 1D: (x, y, z) → (x*y*z,)
    4. Stack all subjects: (n_samples, n_features)
    """
    from scipy.ndimage import zoom

    # First pass: compute temporal means and find target shape
    mean_fmris = []
    shapes = []
    for fmri in X_raw:
        mean_fmri = np.mean(fmri, axis=-1)  # (x, y, z)
        mean_fmris.append(mean_fmri)
        shapes.append(mean_fmri.shape)

    # Check if all shapes are the same
    unique_shapes = list(set(shapes))
    if len(unique_shapes) > 1:
        # Use most common shape as target (or median dimensions)
        from collections import Counter
        target_shape = Counter(shapes).most_common(1)[0][0]
        print(f"  [Resample] Found {len(unique_shapes)} different shapes, resampling to {target_shape}")

        # Resample all to target shape
        resampled = []
        for i, mean_fmri in enumerate(mean_fmris):
            if mean_fmris[i].shape != target_shape:
                zoom_factors = tuple(t / s for t, s in zip(target_shape, mean_fmri.shape))
                mean_fmri = zoom(mean_fmri.astype(np.float64), zoom_factors, order=1)  # linear interpolation
            resampled.append(mean_fmri)
        mean_fmris = resampled

    # Flatten and stack
    features = [mf.flatten() for mf in mean_fmris]
    return np.stack(features)  # (n_samples, n_features)


def is_baseline_model(model_name: str) -> bool:
    """Check if model requires flattened features."""
    return model_name in ["pca_ridge"]


# ============================================================
# Evaluation Engine (Standard Protocol)
# ============================================================

def run_evaluation(
    model_name: str,
    task_type: str,
    X_raw: List,
    y: np.ndarray,
    subject_ids: List[str],
    affine: np.ndarray,
    config: Dict,
    data_dir: str = None,
) -> Dict[str, Any]:
    """Run standard evaluation with train/cv_val/test split.

    Protocol:
    1. Split: 80% train pool, 20% test set
    2. Run 5-fold CV on train pool
    3. Train final model on full train pool
    4. Evaluate on hold-out test set
    """
    from sklearn.model_selection import train_test_split, StratifiedKFold, KFold
    from sklearn.metrics import (
        accuracy_score, balanced_accuracy_score, roc_auc_score,
        mean_absolute_error, mean_squared_error, r2_score
    )

    is_classification = (task_type in ["sex", "context", "story"])
    n_samples = len(X_raw)
    indices = np.arange(n_samples)

    print(f"\n{'='*60}")
    print(f"EVALUATION: {model_name.upper()} - {task_type.upper()}")
    print(f"{'='*60}")
    print(f"Protocol: {int((1-EVAL_CONFIG['test_size'])*100)}% train / {int(EVAL_CONFIG['test_size']*100)}% test")
    print(f"CV: {EVAL_CONFIG['n_folds']}-fold on train pool")

    # Step 1: Split into train pool and test set
    if is_classification:
        train_idx, test_idx = train_test_split(
            indices,
            test_size=EVAL_CONFIG["test_size"],
            random_state=EVAL_CONFIG["random_state"],
            stratify=y
        )
    else:
        train_idx, test_idx = train_test_split(
            indices,
            test_size=EVAL_CONFIG["test_size"],
            random_state=EVAL_CONFIG["random_state"],
        )

    X_pool = [X_raw[i] for i in train_idx]
    X_test = [X_raw[i] for i in test_idx]
    y_pool = y[train_idx]
    y_test = y[test_idx]
    ids_pool = [subject_ids[i] for i in train_idx]
    ids_test = [subject_ids[i] for i in test_idx]

    # For baseline models, preprocess to flattened features
    use_baseline_format = is_baseline_model(model_name)
    if use_baseline_format:
        print("\n  Preprocessing for baseline model (temporal mean → flatten)...")
        X_pool = preprocess_for_baselines(X_pool)  # (n_train, n_features)
        X_test = preprocess_for_baselines(X_test)  # (n_test, n_features)
        print(f"  Feature shape: {X_pool.shape}")

    print(f"\nTrain pool: {len(X_pool)} samples")
    print(f"Test set: {len(X_test)} samples")

    # Reset GPU memory tracking
    reset_gpu_peak_memory()
    log_gpu_memory("before_cv")

    # Step 2: Run K-fold CV on train pool
    print(f"\n--- {EVAL_CONFIG['n_folds']}-Fold Cross-Validation ---")

    if is_classification:
        cv = StratifiedKFold(
            n_splits=EVAL_CONFIG["n_folds"],
            shuffle=True,
            random_state=EVAL_CONFIG["random_state"],
        )
        cv_splits = list(cv.split(X_pool, y_pool))
    else:
        cv = KFold(
            n_splits=EVAL_CONFIG["n_folds"],
            shuffle=True,
            random_state=EVAL_CONFIG["random_state"],
        )
        cv_splits = list(cv.split(X_pool))

    fold_results = []
    for fold_idx, (fold_train_idx, fold_val_idx) in enumerate(cv_splits):
        print(f"\n  Fold {fold_idx + 1}/{EVAL_CONFIG['n_folds']}...")

        # Split fold data
        if use_baseline_format:
            # Numpy array indexing for baseline models
            X_fold_train = X_pool[fold_train_idx]
            X_fold_val = X_pool[fold_val_idx]
        else:
            # List indexing for foundation models
            X_fold_train = [X_pool[i] for i in fold_train_idx]
            X_fold_val = [X_pool[i] for i in fold_val_idx]
        y_fold_train = y_pool[fold_train_idx]
        y_fold_val = y_pool[fold_val_idx]
        ids_fold_train = [ids_pool[i] for i in fold_train_idx]
        ids_fold_val = [ids_pool[i] for i in fold_val_idx]

        # Train model
        model = create_model(model_name, task_type, config, data_dir)

        start = time.time()
        if hasattr(model, 'auto_preprocess') and model.auto_preprocess:
            model.fit(X_fold_train, y_fold_train, subject_ids=ids_fold_train, affine=affine)
        else:
            # For baseline models, need to preprocess first
            model.fit(X_fold_train, y_fold_train)
        train_time = time.time() - start

        # Predict
        if hasattr(model, 'auto_preprocess') and model.auto_preprocess:
            y_pred = model.predict(X_fold_val, subject_ids=ids_fold_val, affine=affine)
        else:
            y_pred = model.predict(X_fold_val)

        # Calculate metrics
        if is_classification:
            acc = accuracy_score(y_fold_val, y_pred)
            bal_acc = balanced_accuracy_score(y_fold_val, y_pred)
            metrics = {"accuracy": acc, "balanced_accuracy": bal_acc}
            print(f"    Balanced Acc: {bal_acc:.4f} (time: {train_time:.1f}s)")
        else:
            mae = mean_absolute_error(y_fold_val, y_pred)
            rmse = np.sqrt(mean_squared_error(y_fold_val, y_pred))
            r2 = r2_score(y_fold_val, y_pred)
            metrics = {"mae": mae, "rmse": rmse, "r2": r2}
            print(f"    MAE: {mae:.2f}, R2: {r2:.4f} (time: {train_time:.1f}s)")

        log_gpu_memory(f"fold_{fold_idx+1}_end")
        fold_results.append(metrics)

    # Aggregate CV results
    cv_metrics = {}
    cv_std = {}
    for key in fold_results[0].keys():
        values = [f[key] for f in fold_results]
        cv_metrics[key] = float(np.mean(values))
        cv_std[key] = float(np.std(values))

    print(f"\n  CV Summary:")
    for key in cv_metrics:
        print(f"    {key}: {cv_metrics[key]:.4f} +/- {cv_std[key]:.4f}")

    # Step 3: Train final model on full train pool
    print(f"\n--- Training Final Model on Full Train Pool ---")

    final_model = create_model(model_name, task_type, config, data_dir)

    reset_gpu_peak_memory()
    start = time.time()
    if hasattr(final_model, 'auto_preprocess') and final_model.auto_preprocess:
        final_model.fit(X_pool, y_pool, subject_ids=ids_pool, affine=affine)
    else:
        final_model.fit(X_pool, y_pool)
    final_train_time = time.time() - start
    log_gpu_memory("final_model_trained")

    # Train metrics (to check overfitting)
    if hasattr(final_model, 'auto_preprocess') and final_model.auto_preprocess:
        y_pred_train = final_model.predict(X_pool, subject_ids=ids_pool, affine=affine)
    else:
        y_pred_train = final_model.predict(X_pool)

    if is_classification:
        train_metrics = {
            "accuracy": accuracy_score(y_pool, y_pred_train),
            "balanced_accuracy": balanced_accuracy_score(y_pool, y_pred_train),
        }
    else:
        train_metrics = {
            "mae": mean_absolute_error(y_pool, y_pred_train),
            "rmse": np.sqrt(mean_squared_error(y_pool, y_pred_train)),
            "r2": r2_score(y_pool, y_pred_train),
        }

    # Step 4: Evaluate on hold-out test set
    print(f"\n--- Evaluating on Hold-out Test Set ---")

    if hasattr(final_model, 'auto_preprocess') and final_model.auto_preprocess:
        y_pred_test = final_model.predict(X_test, subject_ids=ids_test, affine=affine)
    else:
        y_pred_test = final_model.predict(X_test)

    if is_classification:
        test_metrics = {
            "accuracy": accuracy_score(y_test, y_pred_test),
            "balanced_accuracy": balanced_accuracy_score(y_test, y_pred_test),
        }
        # Try to get AUC
        if hasattr(final_model, 'predict_proba'):
            try:
                if hasattr(final_model, 'auto_preprocess') and final_model.auto_preprocess:
                    y_prob = final_model.predict_proba(X_test, subject_ids=ids_test, affine=affine)[:, 1]
                else:
                    y_prob = final_model.predict_proba(X_test)[:, 1]
                test_metrics["auc"] = roc_auc_score(y_test, y_prob)
            except:
                pass
    else:
        test_metrics = {
            "mae": mean_absolute_error(y_test, y_pred_test),
            "rmse": np.sqrt(mean_squared_error(y_test, y_pred_test)),
            "r2": r2_score(y_test, y_pred_test),
        }

    # Print summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    primary = "balanced_accuracy" if is_classification else "mae"
    print(f"  Train:  {primary} = {train_metrics[primary]:.4f}")
    print(f"  CV Val: {primary} = {cv_metrics[primary]:.4f} +/- {cv_std[primary]:.4f}")
    print(f"  Test:   {primary} = {test_metrics[primary]:.4f}")
    print(f"\n  Predictions: {y_pred_test}")
    print(f"  Ground truth: {y_test}")

    return {
        "train_metrics": train_metrics,
        "cv_metrics": cv_metrics,
        "cv_std": cv_std,
        "test_metrics": test_metrics,
        "fold_results": fold_results,
        "n_train": len(X_pool),
        "n_test": len(X_test),
        "train_time": final_train_time,
    }


# ============================================================
# Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="BEACON Standard Benchmark")
    parser.add_argument("--model", required=True,
                        choices=["neuromamba", "swift", "brainjepa", "pca_ridge"],
                        help="Model to evaluate")
    parser.add_argument("--dataset", default="lepetitprince",
                        choices=list(DATASET_CONFIGS.keys()),
                        help="Dataset to use (default: lepetitprince)")
    parser.add_argument("--task", default=None,
                        choices=["sex", "age", "context", "story", "content", "ordering"],
                        help="Single task (deprecated, use --tasks)")
    parser.add_argument("--tasks", default=None,
                        help="Space-separated tasks to run sequentially (e.g., 'sex age'). Data loaded once.")
    parser.add_argument("--experiment-id", default=None,
                        help="Experiment ID (default: auto-generated)")
    # Training options
    parser.add_argument("--epochs", type=int, default=None,
                        help="Number of training epochs (default: 50 for FM)")
    parser.add_argument("--batch-size", type=int, default=None,
                        help="Batch size for training (default: model-specific)")
    # Pretrained options
    parser.add_argument("--pretrained", action="store_true",
                        help="Use pretrained weights (freeze encoder, load checkpoint)")
    parser.add_argument("--checkpoint", default=None,
                        help="Path to checkpoint file or variant name (e.g., '5M_E256')")
    parser.add_argument("--freeze-encoder", action="store_true",
                        help="Freeze encoder weights (auto-enabled with --pretrained)")
    # Multi-run option
    parser.add_argument("--expand-runs", action="store_true",
                        help="Treat each (subject, run) pair as separate sample. "
                             "Increases effective sample size for scalar tasks.")
    args = parser.parse_args()

    # Parse tasks: support both --task and --tasks
    if args.tasks:
        task_list = args.tasks.split()
    elif args.task:
        task_list = [args.task]
    else:
        print("Error: Either --task or --tasks is required")
        sys.exit(1)

    print(f"Tasks to run: {task_list}")

    # Resolve pretrained settings
    initialization = "pretrained" if args.pretrained else "scratch"
    checkpoint_path = None
    checkpoint_variant = None

    if args.pretrained:
        # Get checkpoint path
        if args.checkpoint:
            # Check if it's a variant name or a path
            if args.model in PRETRAINED_CHECKPOINTS and args.checkpoint in PRETRAINED_CHECKPOINTS[args.model]:
                checkpoint_path = PRETRAINED_CHECKPOINTS[args.model][args.checkpoint]
                checkpoint_variant = args.checkpoint
            else:
                checkpoint_path = args.checkpoint
                checkpoint_variant = Path(args.checkpoint).stem
        else:
            # Use default checkpoint
            checkpoint_path = PRETRAINED_CHECKPOINTS.get(args.model, {}).get("default")
            checkpoint_variant = "default"

        if checkpoint_path is None:
            print(f"ERROR: No pretrained checkpoint available for {args.model}")
            print(f"Available: {list(PRETRAINED_CHECKPOINTS.get(args.model, {}).keys())}")
            sys.exit(1)

        # Verify checkpoint exists
        if not Path(checkpoint_path).exists():
            print(f"ERROR: Checkpoint not found: {checkpoint_path}")
            sys.exit(1)

    freeze_encoder = args.pretrained or args.freeze_encoder

    # Generate experiment ID
    if args.experiment_id is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        init_tag = "pt" if args.pretrained else "sc"  # pretrained or scratch
        variant_tag = f"_{checkpoint_variant}" if checkpoint_variant and checkpoint_variant != "default" else ""
        args.experiment_id = f"{args.model}{variant_tag}_{args.task}_{init_tag}_{timestamp}"

    # Validate tasks for dataset
    dataset_config = DATASET_CONFIGS[args.dataset]
    for task in task_list:
        if task not in dataset_config["tasks"]:
            print(f"ERROR: Task '{task}' not supported for dataset '{args.dataset}'")
            print(f"Supported tasks: {dataset_config['tasks']}")
            sys.exit(1)

    print("=" * 60)
    print("BEACON Benchmark")
    print("=" * 60)
    print(f"Dataset: {args.dataset}")
    print(f"Model: {args.model}")
    print(f"Tasks: {task_list}")
    print(f"Initialization: {initialization.upper()}")
    if args.pretrained:
        print(f"Checkpoint: {checkpoint_path}")
        print(f"Variant: {checkpoint_variant}")
    print(f"Freeze Encoder: {freeze_encoder}")
    print(f"Experiment ID: {args.experiment_id}")
    print(f"Eval config: {EVAL_CONFIG}")

    # Load data ONCE (pass first task to handle story classification properly)
    first_task = task_list[0]
    X_raw_orig, y_sex, y_age, y_story, subject_ids_orig, affine, data_dir = load_dataset(
        args.dataset, task=first_task, expand_runs=args.expand_runs
    )

    # Get model config and apply pretrained settings (shared across tasks)
    config = MODEL_CONFIGS.get(args.model, {}).copy()

    # Apply command-line overrides
    if args.epochs is not None:
        config["num_epochs"] = args.epochs
        print(f"  Epochs override: {args.epochs}")
    if args.batch_size is not None:
        config["batch_size"] = args.batch_size
        print(f"  Batch size override: {args.batch_size}")

    # Apply pretrained settings to config
    if args.pretrained or args.freeze_encoder:
        config["freeze_encoder"] = freeze_encoder
    if checkpoint_path:
        config["checkpoint_path"] = checkpoint_path
        # Update model_name based on checkpoint variant for neuromamba
        if args.model == "neuromamba" and checkpoint_variant in MODEL_EMBED_DIMS:
            embed_dim = MODEL_EMBED_DIMS[checkpoint_variant]
            if embed_dim == 128:
                config["model_name"] = "fmamba_small"
            elif embed_dim == 192:
                config["model_name"] = "fmamba_small"
            elif embed_dim == 256:
                config["model_name"] = "fmamba_small"
            elif embed_dim == 512:
                config["model_name"] = "fmamba_base"

    # Track initialization info in config for saving
    config["initialization"] = initialization
    if checkpoint_path:
        config["checkpoint_path"] = checkpoint_path
        config["checkpoint_variant"] = checkpoint_variant

    # ============================================================
    # Run evaluation for each task (data already loaded)
    # ============================================================
    for task_idx, current_task in enumerate(task_list):
        print(f"\n{'#'*60}")
        print(f"# TASK {task_idx+1}/{len(task_list)}: {current_task.upper()}")
        print(f"{'#'*60}")

        # Reset to original data for each task
        X_raw = X_raw_orig.copy() if isinstance(X_raw_orig, list) else X_raw_orig
        subject_ids = subject_ids_orig.copy()

        # Select target based on task
        if current_task == "sex":
            y = y_sex
        elif current_task == "age":
            # Filter out NaN ages
            valid_mask = ~np.isnan(y_age)
            X_raw = [X_raw_orig[i] for i, v in enumerate(valid_mask) if v]
            y = y_age[valid_mask]
            subject_ids = [subject_ids_orig[i] for i, v in enumerate(valid_mask) if v]
            print(f"Filtered to {len(X_raw)} subjects with valid age")
        elif current_task == "context":
            print("Context task requires multi-run data loading (TODO)")
            print("Using sex labels as placeholder")
            y = y_sex
        elif current_task == "story":
            y = y_story
            n_classes = len(np.unique(y))
            print(f"Story classification: {n_classes} classes, {len(y)} scans")
        elif current_task in ["content", "ordering"]:
            from beacon.datasets import MrBeanDataset
            ds = MrBeanDataset(data_dir=data_dir)
            ann = ds.load_annotation(current_task)
            mapping = ds.get_subject_index_mapping()
            y = np.array([ann['data'][mapping[sid]] for sid in subject_ids_orig if sid in mapping])
            valid_indices = [i for i, sid in enumerate(subject_ids_orig) if sid in mapping]
            X_raw = [X_raw_orig[i] for i in valid_indices]
            subject_ids = [subject_ids_orig[i] for i in valid_indices]
            print(f"{current_task.capitalize()} regression: {len(y)} subjects")

        # Generate experiment ID for this task
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        init_tag = "pt" if args.pretrained else "sc"
        variant_tag = f"_{checkpoint_variant}" if checkpoint_variant and checkpoint_variant != "default" else ""
        experiment_id = f"{args.model}{variant_tag}_{current_task}_{init_tag}_{timestamp}"

        # Run evaluation
        results = run_evaluation(
            model_name=args.model,
            task_type=current_task,
            X_raw=X_raw,
            y=y,
            subject_ids=subject_ids,
            affine=affine,
            config=config,
            data_dir=data_dir,
        )

        # Get GPU memory usage
        gpu_memory_peak = get_gpu_peak_memory()

        # Create EvalResult
        eval_result = EvalResult(
            experiment_id=experiment_id,
            benchmark_id=f"BM-{current_task.upper()}",
            model_id=args.model,
            metrics=results["test_metrics"],
            dataset_id=dataset_config["id"],
            cv_results={
                "n_folds": EVAL_CONFIG["n_folds"],
                "mean": results["cv_metrics"],
                "std": results["cv_std"],
                "fold_results": results["fold_results"],
            },
            resources={
                "train_time_seconds": results["train_time"],
                "gpu_memory_peak_gb": gpu_memory_peak,
                "batch_size": config.get("batch_size"),
                "epochs": config.get("epochs"),
            },
            metadata={
                "train_metrics": results["train_metrics"],
                "n_train": results["n_train"],
                "n_test": results["n_test"],
                "train_time_seconds": results["train_time"],
                "eval_config": EVAL_CONFIG,
                "model_config": config,
            },
        )

        # Save to YAML
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        yaml_path = RESULTS_DIR / f"{experiment_id}.yaml"
        eval_result.to_yaml(yaml_path)
        print(f"\nResults saved to: {yaml_path}")
        print(eval_result)

        # Update optimal settings (auto-update for next runs)
        # Skip if metrics contain NaN (indicates failed training)
        has_nan = any(
            isinstance(v, float) and np.isnan(v)
            for v in results["test_metrics"].values()
        )
        if has_nan:
            print("[WARN] Skipping optimal settings update - metrics contain NaN")
        else:
            try:
                from beacon.core.optimal_settings import OptimalSettings
                opt = OptimalSettings()
                opt.update_from_result(
                    model=args.model,
                    dataset=args.dataset,
                    task=current_task,
                    gpu_memory_peak_gb=gpu_memory_peak,
                    train_time_seconds=results["train_time"],
                    batch_size=config.get("batch_size"),
                    experiment_id=experiment_id,
                )
            except Exception as e:
                print(f"[WARN] Failed to update optimal settings: {e}")

    print(f"\n{'='*60}")
    print(f"ALL {len(task_list)} TASKS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
