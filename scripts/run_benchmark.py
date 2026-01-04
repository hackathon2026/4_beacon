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

Models: neuromamba, swift, brainjepa, pca_ridge, ridge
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

from beacon.evaluation.results import EvalResult

# ============================================================
# Configuration
# ============================================================

DATA_DIR = "/storage/connectome/kimbo/ds003643"
RESULTS_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/results")
CACHE_DIR = Path(DATA_DIR) / "derivatives" / ".beacon_cache" / "voxel_cache"

# Standard evaluation settings (must be consistent across all models)
EVAL_CONFIG = {
    "test_size": 0.2,       # 20% hold-out test
    "n_folds": 5,           # 5-fold CV on train pool
    "random_state": 42,     # For reproducibility
}

# Model-specific hyperparameters
MODEL_CONFIGS = {
    "neuromamba": {
        "model_name": "fmamba_small",
        "sequence_length": 20,
        "num_epochs": 50,
        "batch_size": 2,
        "learning_rate": 1e-4,
        "patience": 10,
        "freeze_encoder": False,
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
    "ridge": {
        "alpha": 1.0,
    },
}


# ============================================================
# Data Loading
# ============================================================

def load_dataset():
    """Load LePetitPrince dataset with metadata."""
    from beacon.datasets import LePetitPrinceDataset
    import nibabel as nib

    print(f"Loading LePetitPrince dataset from {DATA_DIR}...")
    ds = LePetitPrinceDataset(data_dir=DATA_DIR, language='EN')
    print(f"Total subjects: {len(ds)}")

    # Get affine from first subject
    fmri0, meta0 = ds[0]
    func_dir = Path(DATA_DIR) / 'derivatives' / meta0['subject_id'] / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    affine = nib.load(nii_file).affine

    # Collect all data
    X_raw = []
    y_sex = []
    y_age = []
    subject_ids = []

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subj_id = meta['subject_id']
        sex = meta.get('sex')
        age = meta.get('age')

        if sex is None:
            continue

        print(f"  [{i+1}/{len(ds)}] {subj_id}: sex={sex}, age={age}")

        X_raw.append(fmri)
        y_sex.append(1 if sex == 'F' else 0)
        y_age.append(float(age) if age is not None else np.nan)
        subject_ids.append(subj_id)

    y_sex = np.array(y_sex)
    y_age = np.array(y_age)

    print(f"\nLoaded {len(X_raw)} subjects")
    print(f"Sex distribution: M={np.sum(y_sex==0)}, F={np.sum(y_sex==1)}")

    return X_raw, y_sex, y_age, subject_ids, affine


# ============================================================
# Model Factory
# ============================================================

def create_model(model_name: str, task_type: str, config: Dict):
    """Create model instance based on name."""

    if model_name == "neuromamba":
        from beacon.models.foundation.neuromamba import NeuroMambaModel
        return NeuroMambaModel(
            task_type="classification" if task_type == "sex" else "regression",
            num_classes=2 if task_type == "sex" else 1,
            img_size=(96, 96, 96, config["sequence_length"]),
            auto_preprocess=True,
            cache_dir=str(CACHE_DIR),
            **{k: v for k, v in config.items() if k != "sequence_length"},
        )

    elif model_name == "swift":
        from beacon.models.foundation.swift import SwiFTModel
        return SwiFTModel(
            task_type="classification" if task_type == "sex" else "regression",
            num_classes=2 if task_type == "sex" else 1,
            img_size=(96, 96, 96, config["sequence_length"]),
            auto_preprocess=True,
            cache_dir=str(CACHE_DIR),
            **{k: v for k, v in config.items() if k != "sequence_length"},
        )

    elif model_name == "brainjepa":
        from beacon.models.foundation.brain_jepa import BrainJEPAModel
        return BrainJEPAModel(
            task_type="classification" if task_type == "sex" else "regression",
            num_classes=2 if task_type == "sex" else 1,
            auto_preprocess=True,
            data_dir=str(DATA_DIR),
            cache_dir=str(CACHE_DIR / "roi_cache"),
            **config,
        )

    elif model_name == "pca_ridge":
        from beacon.models.baselines import PCARidgeBaseline
        return PCARidgeBaseline(**config)

    elif model_name == "ridge":
        from beacon.models.baselines import RidgeBaseline
        return RidgeBaseline(**config)

    else:
        raise ValueError(f"Unknown model: {model_name}")


# ============================================================
# Preprocessing Helpers
# ============================================================

def preprocess_for_baselines(X_raw: List) -> np.ndarray:
    """Preprocess fMRI data for baseline models (ridge, pca_ridge).

    For baseline models, we need to convert 4D fMRI arrays to 2D feature matrix:
    1. Take temporal mean of each 4D fMRI: (x, y, z, t) → (x, y, z)
    2. Flatten to 1D: (x, y, z) → (x*y*z,)
    3. Stack all subjects: (n_samples, n_features)
    """
    features = []
    for fmri in X_raw:
        # fmri shape: (x, y, z, t) - take temporal mean
        mean_fmri = np.mean(fmri, axis=-1)  # (x, y, z)
        flat = mean_fmri.flatten()  # (x*y*z,)
        features.append(flat)

    return np.stack(features)  # (n_samples, n_features)


def is_baseline_model(model_name: str) -> bool:
    """Check if model requires flattened features."""
    return model_name in ["ridge", "pca_ridge"]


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

    is_classification = (task_type == "sex")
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
        model = create_model(model_name, task_type, config)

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

    final_model = create_model(model_name, task_type, config)

    start = time.time()
    if hasattr(final_model, 'auto_preprocess') and final_model.auto_preprocess:
        final_model.fit(X_pool, y_pool, subject_ids=ids_pool, affine=affine)
    else:
        final_model.fit(X_pool, y_pool)
    final_train_time = time.time() - start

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
                        choices=["neuromamba", "swift", "brainjepa", "pca_ridge", "ridge"],
                        help="Model to evaluate")
    parser.add_argument("--task", required=True,
                        choices=["sex", "age"],
                        help="Task: sex (classification) or age (regression)")
    parser.add_argument("--experiment-id", default=None,
                        help="Experiment ID (default: auto-generated)")
    args = parser.parse_args()

    # Generate experiment ID
    if args.experiment_id is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        args.experiment_id = f"{args.model}_{args.task}_{timestamp}"

    print("=" * 60)
    print("BEACON Benchmark")
    print("=" * 60)
    print(f"Model: {args.model}")
    print(f"Task: {args.task}")
    print(f"Experiment ID: {args.experiment_id}")
    print(f"Eval config: {EVAL_CONFIG}")

    # Load data
    X_raw, y_sex, y_age, subject_ids, affine = load_dataset()

    # Select target
    if args.task == "sex":
        y = y_sex
    else:
        # Filter out NaN ages
        valid_mask = ~np.isnan(y_age)
        X_raw = [X_raw[i] for i, v in enumerate(valid_mask) if v]
        y = y_age[valid_mask]
        subject_ids = [subject_ids[i] for i, v in enumerate(valid_mask) if v]
        print(f"\nFiltered to {len(X_raw)} subjects with valid age")

    # Get model config
    config = MODEL_CONFIGS.get(args.model, {})

    # Run evaluation
    results = run_evaluation(
        model_name=args.model,
        task_type=args.task,
        X_raw=X_raw,
        y=y,
        subject_ids=subject_ids,
        affine=affine,
        config=config,
    )

    # Create EvalResult
    eval_result = EvalResult(
        experiment_id=args.experiment_id,
        benchmark_id=f"BM-{args.task.upper()}",
        model_id=args.model,
        metrics=results["test_metrics"],
        dataset_id="LePetitPrince-EN",
        cv_results={
            "n_folds": EVAL_CONFIG["n_folds"],
            "mean": results["cv_metrics"],
            "std": results["cv_std"],
            "fold_results": results["fold_results"],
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
    yaml_path = RESULTS_DIR / f"{args.experiment_id}.yaml"
    eval_result.to_yaml(yaml_path)
    print(f"\n{'='*60}")
    print(f"Results saved to: {yaml_path}")
    print("=" * 60)

    # Print final result
    print(eval_result)


if __name__ == "__main__":
    main()
