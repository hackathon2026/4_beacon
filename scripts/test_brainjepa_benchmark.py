#!/usr/bin/env python
"""Brain-JEPA Benchmark Script for LePetitPrince Dataset.

This script runs Brain-JEPA experiments with different training strategies:
- Scratch: Train from random initialization
- LP: Linear Probing (freeze encoder, train head only)
- FT: Fine-tuning (train all parameters with pretrained weights)

Usage:
    # Scratch training
    python scripts/test_brainjepa_benchmark.py --task sex --strategy scratch

    # Linear Probing (frozen encoder)
    python scripts/test_brainjepa_benchmark.py --task sex --strategy lp

    # Fine-tuning
    python scripts/test_brainjepa_benchmark.py --task age --strategy ft
"""

import argparse
import gc
import json
import sys
import time
from pathlib import Path
from datetime import datetime

import numpy as np

# Add beacon to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Paths
CHECKPOINT_PATH = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"
GRADIENT_MAPPING = "/scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv"
DATA_DIR = "/storage/connectome/kimbo/ds003643"
ROI_CACHE_DIR = "/storage/connectome/kimbo/ds003643/derivatives/.beacon_cache/roi_cache"

# Training settings
DEFAULT_SETTINGS = {
    "scratch": {
        "epochs": 50,
        "lr": 1e-3,
        "batch_size": 4,
        "patience": 10,
    },
    "lp": {
        "epochs": 30,
        "lr": 1e-3,  # Higher LR for head-only training
        "batch_size": 8,
        "patience": 10,
    },
    "ft": {
        "epochs": 50,
        "lr": 1e-4,  # Lower LR for fine-tuning
        "batch_size": 4,
        "patience": 10,
    },
}


def setup_gpu():
    """Setup GPU and clear memory."""
    import torch

    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        gc.collect()
        device = torch.device("cuda")
        print(f"Device: {device}")
        print(f"GPU: {torch.cuda.get_device_name()}")
        print(f"Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    else:
        device = torch.device("cpu")
        print("Device: CPU (no GPU available)")

    return device


def load_data(task: str, n_subjects: int = None):
    """Load LePetitPrince data with ROI extraction.

    Args:
        task: 'sex' or 'age'
        n_subjects: Number of subjects to load (None for all)

    Returns:
        X: ROI data (N, 1, 450, T)
        y: Labels
        subject_ids: List of subject IDs
    """
    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import ROIExtractor
    import nibabel as nib

    print("\nLoading data...")
    ds = LePetitPrinceDataset(data_dir=DATA_DIR, language='EN')

    # Get affine from first subject
    fmri0, meta0 = ds[0]
    func_dir = Path(DATA_DIR) / 'derivatives' / meta0['subject_id'] / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    affine = nib.load(nii_file).affine

    # Initialize ROIExtractor with caching
    extractor = ROIExtractor(
        n_cortical_rois=400,
        n_subcortical_rois=50,
        normalize=True,
        normalization_method="robust",
        roi_cache_dir=ROI_CACHE_DIR,
        target_n_rois=450,
        target_time_len=160,  # Brain-JEPA standard
    )

    # Load all subjects
    n_subjects = n_subjects or len(ds)
    X_list, y_list, subject_ids = [], [], []

    for i in range(min(n_subjects, len(ds))):
        fmri, meta = ds[i]
        subject_id = meta['subject_id']

        # Get label based on task
        if task == 'sex':
            label = 1 if meta.get('sex') == 'F' else 0
        elif task == 'age':
            label = float(meta.get('age', 0))
        else:
            raise ValueError(f"Unknown task: {task}")

        # Skip if label is missing
        if task == 'age' and label == 0:
            print(f"  Skipping {subject_id}: missing age")
            continue

        # Extract ROIs
        roi_ts = extractor.transform(fmri, affine=affine, subject_id=subject_id)
        X_list.append(roi_ts)
        y_list.append(label)
        subject_ids.append(subject_id)

        if (i + 1) % 10 == 0:
            print(f"  Loaded {i + 1}/{n_subjects} subjects")

    # Stack data
    X = np.concatenate(X_list, axis=0)  # (N, 450, T)
    X = X[:, np.newaxis, :, :]  # (N, 1, 450, T)
    y = np.array(y_list)

    print(f"\nLoaded {len(X)} subjects")
    print(f"X shape: {X.shape}")
    if task == 'sex':
        print(f"Class distribution: {np.bincount(y.astype(int))}")
    else:
        print(f"Age range: {y.min():.1f} - {y.max():.1f}")

    return X, y, subject_ids


def split_data(X, y, subject_ids, task: str, test_size: float = 0.2):
    """Split data into train/test with subject-level stratification."""
    from sklearn.model_selection import train_test_split

    if task == 'sex':
        # Stratified split for classification
        indices = np.arange(len(X))
        train_idx, test_idx = train_test_split(
            indices, test_size=test_size, random_state=42, stratify=y
        )
    else:
        # Random split for regression
        indices = np.arange(len(X))
        train_idx, test_idx = train_test_split(
            indices, test_size=test_size, random_state=42
        )

    X_train, X_test = X[train_idx], X[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    train_ids = [subject_ids[i] for i in train_idx]
    test_ids = [subject_ids[i] for i in test_idx]

    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    return X_train, X_test, y_train, y_test, train_ids, test_ids


def build_model(task: str, strategy: str, settings: dict, device):
    """Build Brain-JEPA model with specified strategy.

    Args:
        task: 'sex' or 'age'
        strategy: 'scratch', 'lp', or 'ft'
        settings: Training hyperparameters
        device: torch device

    Returns:
        BrainJEPAModel instance
    """
    from beacon.models import BrainJEPAModel

    # Determine checkpoint and freeze settings
    if strategy == "scratch":
        checkpoint_path = None
        freeze_encoder = False
    elif strategy == "lp":
        checkpoint_path = CHECKPOINT_PATH
        freeze_encoder = True
    elif strategy == "ft":
        checkpoint_path = CHECKPOINT_PATH
        freeze_encoder = False
    else:
        raise ValueError(f"Unknown strategy: {strategy}")

    # Task-specific settings
    if task == 'sex':
        task_type = "classification"
        num_classes = 2
    else:
        task_type = "regression"
        num_classes = 1

    model = BrainJEPAModel(
        checkpoint_path=checkpoint_path,
        task_type=task_type,
        num_classes=num_classes,
        freeze_encoder=freeze_encoder,
        model_name="vit_base",
        n_rois=450,
        crop_size=(450, 160),
        learning_rate=settings["lr"],
        batch_size=settings["batch_size"],
        num_epochs=settings["epochs"],
        patience=settings["patience"],
        device=str(device),
        brain_jepa_path="/scratch/connectome/kimbo/Brain-JEPA",
    )

    print(f"\nModel: {model.model_name}")
    print(f"Strategy: {strategy}")
    print(f"Checkpoint: {checkpoint_path or 'None (random init)'}")
    print(f"Freeze encoder: {freeze_encoder}")
    print(f"Settings: epochs={settings['epochs']}, lr={settings['lr']}, batch={settings['batch_size']}")

    return model


def evaluate_model(model, X_test, y_test, task: str):
    """Evaluate model and return metrics."""
    from sklearn.metrics import balanced_accuracy_score, accuracy_score
    from scipy.stats import pearsonr

    y_pred = model.predict(X_test)

    if task == 'sex':
        acc = accuracy_score(y_test, y_pred)
        bal_acc = balanced_accuracy_score(y_test, y_pred)
        metrics = {
            "accuracy": float(acc),
            "balanced_accuracy": float(bal_acc),
        }
        print(f"\nResults:")
        print(f"  Accuracy: {acc:.4f}")
        print(f"  Balanced Accuracy: {bal_acc:.4f}")
        print(f"  Predictions: {y_pred}")
        print(f"  Ground truth: {y_test}")
    else:
        corr, p_val = pearsonr(y_pred, y_test)
        mse = np.mean((y_pred - y_test) ** 2)
        metrics = {
            "correlation": float(corr),
            "p_value": float(p_val),
            "mse": float(mse),
        }
        print(f"\nResults:")
        print(f"  Correlation: {corr:.4f} (p={p_val:.4f})")
        print(f"  MSE: {mse:.4f}")

    return metrics, y_pred


def save_results(metrics, args, train_time):
    """Save results to YAML file."""
    import yaml

    results = {
        "model": "brain_jepa",
        "strategy": args.strategy,
        "task": args.task,
        "dataset": "lepetitprince",
        "timestamp": datetime.now().isoformat(),
        "train_time_seconds": train_time,
        "metrics": metrics,
        "settings": DEFAULT_SETTINGS[args.strategy],
    }

    # Save to results directory
    results_dir = Path(__file__).parent.parent / "results"
    results_dir.mkdir(exist_ok=True)

    filename = f"brainjepa_{args.strategy}_{args.task}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
    filepath = results_dir / filename

    with open(filepath, 'w') as f:
        yaml.dump(results, f, default_flow_style=False)

    print(f"\nResults saved to: {filepath}")
    return filepath


def main():
    parser = argparse.ArgumentParser(description="Brain-JEPA Benchmark")
    parser.add_argument("--task", type=str, required=True, choices=["sex", "age"],
                        help="Task: sex (classification) or age (regression)")
    parser.add_argument("--strategy", type=str, required=True, choices=["scratch", "lp", "ft"],
                        help="Training strategy: scratch, lp (linear probing), ft (fine-tuning)")
    parser.add_argument("--n-subjects", type=int, default=None,
                        help="Number of subjects (default: all)")
    parser.add_argument("--epochs", type=int, default=None,
                        help="Override number of epochs")
    parser.add_argument("--lr", type=float, default=None,
                        help="Override learning rate")
    parser.add_argument("--batch-size", type=int, default=None,
                        help="Override batch size")
    args = parser.parse_args()

    print("=" * 60)
    print(f"Brain-JEPA Benchmark: {args.task.upper()} - {args.strategy.upper()}")
    print("=" * 60)

    # Setup
    device = setup_gpu()

    # Get settings
    settings = DEFAULT_SETTINGS[args.strategy].copy()
    if args.epochs:
        settings["epochs"] = args.epochs
    if args.lr:
        settings["lr"] = args.lr
    if args.batch_size:
        settings["batch_size"] = args.batch_size

    # Load data
    X, y, subject_ids = load_data(args.task, args.n_subjects)

    # Split
    X_train, X_test, y_train, y_test, train_ids, test_ids = split_data(
        X, y, subject_ids, args.task
    )

    # Build model
    model = build_model(args.task, args.strategy, settings, device)

    # Train
    print("\nTraining...")
    start_time = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - start_time
    print(f"Training time: {train_time:.1f}s")

    # Evaluate
    metrics, y_pred = evaluate_model(model, X_test, y_test, args.task)

    # Save results
    save_results(metrics, args, train_time)

    print("\n" + "=" * 60)
    print("Benchmark Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
