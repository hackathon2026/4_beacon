#!/usr/bin/env python
"""Brain-JEPA LP-FT v2: Simple LR Fix.

Stage 1: Linear Probing (20 epochs)
- Encoder: Frozen
- Head: Trainable
- LR: 1e-3

Stage 2: Fine-tuning (30 epochs)
- Encoder: Unfrozen
- LR: 1e-4 (fixed, no warmup, no cosine)
- No LLRD

This is the simplest LP-FT variant.

Usage:
    python scripts/test_brainjepa_lpft_v2.py --task sex
    python scripts/test_brainjepa_lpft_v2.py --task age
"""

import argparse
import gc
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.utils.data import DataLoader, TensorDataset

sys.path.insert(0, str(Path(__file__).parent.parent))

# Paths
CHECKPOINT_PATH = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"
GRADIENT_MAPPING = "/scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv"
DATA_DIR = "/storage/connectome/kimbo/ds003643"
ROI_CACHE_DIR = "/storage/connectome/kimbo/ds003643/derivatives/.beacon_cache/roi_cache"

# Stage 1: Linear Probing settings
LP_SETTINGS = {
    "epochs": 20,
    "lr": 1e-3,
    "batch_size": 8,
}

# Stage 2: Fine-tuning settings (v2: simple LR fix only)
FT_SETTINGS = {
    "epochs": 30,
    "lr": 1e-4,  # Fixed LR, no schedule
    "batch_size": 8,  # Increased for speed
    "weight_decay": 0.0,  # No weight decay
}


def setup_device():
    """Setup GPU device."""
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        gc.collect()
        device = torch.device("cuda")
        print(f"Device: {device} ({torch.cuda.get_device_name()})")
        print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    else:
        device = torch.device("cpu")
        print("Device: CPU")

    return device


def load_data(task: str, n_subjects: int = None, expand_runs: bool = False):
    """Load LePetitPrince data with ROI extraction."""
    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import ROIExtractor
    import nibabel as nib

    print("\nLoading data...")
    if expand_runs:
        print("  expand_runs=True: Each (subject, run) pair is a separate sample")
    ds = LePetitPrinceDataset(data_dir=DATA_DIR, language='EN', expand_runs=expand_runs)

    # Get affine from first subject
    fmri0, meta0 = ds[0]
    func_dir = Path(DATA_DIR) / 'derivatives' / meta0['subject_id'] / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    affine = nib.load(nii_file).affine

    # Initialize ROIExtractor
    extractor = ROIExtractor(
        n_cortical_rois=400,
        n_subcortical_rois=50,
        normalize=True,
        normalization_method="robust",
        roi_cache_dir=ROI_CACHE_DIR,
        target_n_rois=450,
        target_time_len=160,
    )

    # Load all subjects
    n_subjects = n_subjects or len(ds)
    X_list, y_list, subject_ids = [], [], []

    for i in range(min(n_subjects, len(ds))):
        fmri, meta = ds[i]
        subject_id = meta['subject_id']

        # Get label
        if task == 'sex':
            label = 1 if meta.get('sex') == 'F' else 0
        elif task == 'age':
            age = meta.get('age')
            if age is None or age == 0:
                print(f"  Skipping {subject_id}: missing age")
                continue
            label = float(age)
        else:
            raise ValueError(f"Unknown task: {task}")

        # Extract ROIs (uses cache if available)
        roi_ts = extractor.transform(fmri, affine=affine, subject_id=subject_id)
        X_list.append(roi_ts)
        y_list.append(label)
        subject_ids.append(subject_id)

        if (i + 1) % 50 == 0:
            print(f"  Loaded {i + 1}/{len(ds)} samples")

    # Stack data
    X = np.concatenate(X_list, axis=0)  # (N, 450, T)
    X = X[:, np.newaxis, :, :]  # (N, 1, 450, T)
    y = np.array(y_list)

    print(f"\nLoaded {len(X)} samples")
    print(f"X shape: {X.shape}")
    if task == 'sex':
        print(f"Class distribution: {np.bincount(y.astype(int))}")
    else:
        print(f"Age range: {y.min():.1f} - {y.max():.1f}, mean: {y.mean():.1f}")

    return X, y, subject_ids


def split_data(X, y, subject_ids, task: str, test_size: float = 0.2):
    """Split data at SUBJECT level to prevent data leakage."""
    from sklearn.model_selection import train_test_split

    # Get unique subjects and their labels
    unique_subjects = []
    subject_labels = []
    subject_to_indices = {}

    for idx, (subj, label) in enumerate(zip(subject_ids, y)):
        if subj not in subject_to_indices:
            subject_to_indices[subj] = []
            unique_subjects.append(subj)
            subject_labels.append(label)
        subject_to_indices[subj].append(idx)

    unique_subjects = np.array(unique_subjects)
    subject_labels = np.array(subject_labels)

    print(f"\nSplitting at subject level: {len(unique_subjects)} unique subjects")

    if task == 'sex':
        train_subjs, test_subjs = train_test_split(
            unique_subjects, test_size=test_size, random_state=42,
            stratify=subject_labels
        )
    else:
        train_subjs, test_subjs = train_test_split(
            unique_subjects, test_size=test_size, random_state=42
        )

    # Get all sample indices for each split
    train_idx = []
    test_idx = []
    for subj in train_subjs:
        train_idx.extend(subject_to_indices[subj])
    for subj in test_subjs:
        test_idx.extend(subject_to_indices[subj])

    train_idx = np.array(train_idx)
    test_idx = np.array(test_idx)

    X_train, X_test = X[train_idx], X[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]

    print(f"Train: {len(X_train)} samples ({len(train_subjs)} subjects)")
    print(f"Test: {len(X_test)} samples ({len(test_subjs)} subjects)")
    if task == 'sex':
        print(f"Train class dist: {np.bincount(y_train.astype(int))}")
        print(f"Test class dist: {np.bincount(y_test.astype(int))}")

    return X_train, X_test, y_train, y_test


def train_stage1(model, train_loader, device, task: str):
    """Stage 1: Linear Probing."""
    print("\n" + "=" * 60)
    print("Stage 1: Linear Probing (Frozen Encoder)")
    print("=" * 60)
    print(f"  Epochs: {LP_SETTINGS['epochs']}")
    print(f"  LR: {LP_SETTINGS['lr']}")
    print(f"  Batch Size: {LP_SETTINGS['batch_size']}")

    # Freeze encoder
    for param in model._encoder.parameters():
        param.requires_grad = False

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"  Trainable params: {trainable:,}")

    optimizer = AdamW(model._head.parameters(), lr=LP_SETTINGS["lr"], weight_decay=0.01)

    if task == 'sex':
        criterion = nn.CrossEntropyLoss()
    else:
        criterion = nn.MSELoss()

    model.train()
    for epoch in range(LP_SETTINGS["epochs"]):
        epoch_loss = 0
        for X_batch, y_batch in train_loader:
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)

            optimizer.zero_grad()

            with torch.no_grad():
                features = model._encoder(X_batch)
            if len(features.shape) == 3:
                features = features.mean(dim=1)

            logits = model._head(features)

            if task == 'sex':
                loss = criterion(logits, y_batch.long())
            else:
                loss = criterion(logits.squeeze(), y_batch.float())

            loss.backward()
            optimizer.step()

            epoch_loss += loss.item()

        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"  Epoch {epoch + 1}/{LP_SETTINGS['epochs']}: Loss = {epoch_loss / len(train_loader):.4f}")

    return model


def train_stage2(model, train_loader, device, task: str):
    """Stage 2: Fine-tuning (v2 - simple fixed LR)."""
    print("\n" + "=" * 60)
    print("Stage 2: Fine-tuning (v2 - Simple LR Fix)")
    print("=" * 60)
    print(f"  Epochs: {FT_SETTINGS['epochs']}")
    print(f"  LR: {FT_SETTINGS['lr']} (fixed)")
    print(f"  Weight Decay: {FT_SETTINGS['weight_decay']}")
    print(f"  Batch Size: {FT_SETTINGS['batch_size']}")

    # Unfreeze encoder
    for param in model._encoder.parameters():
        param.requires_grad = True

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"  Trainable params: {trainable:,}")

    optimizer = AdamW(
        model.parameters(),
        lr=FT_SETTINGS["lr"],
        weight_decay=FT_SETTINGS["weight_decay"],
    )

    if task == 'sex':
        criterion = nn.CrossEntropyLoss()
    else:
        criterion = nn.MSELoss()

    model.train()
    best_loss = float('inf')
    patience_counter = 0

    for epoch in range(FT_SETTINGS["epochs"]):
        epoch_loss = 0
        for X_batch, y_batch in train_loader:
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)

            optimizer.zero_grad()

            features = model._encoder(X_batch)
            if len(features.shape) == 3:
                features = features.mean(dim=1)

            logits = model._head(features)

            if task == 'sex':
                loss = criterion(logits, y_batch.long())
            else:
                loss = criterion(logits.squeeze(), y_batch.float())

            loss.backward()
            optimizer.step()

            epoch_loss += loss.item()

        avg_loss = epoch_loss / len(train_loader)

        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"  Epoch {epoch + 1}/{FT_SETTINGS['epochs']}: Loss = {avg_loss:.4f}")

        # Early stopping
        if avg_loss < best_loss:
            best_loss = avg_loss
            patience_counter = 0
        else:
            patience_counter += 1
            if patience_counter >= 10:
                print(f"  Early stopping at epoch {epoch + 1}")
                break

    return model


def evaluate(model, X_test, y_test, task: str, device):
    """Evaluate model."""
    from sklearn.metrics import balanced_accuracy_score, accuracy_score
    from scipy.stats import pearsonr

    model.eval()
    X_test_tensor = torch.FloatTensor(X_test).to(device)

    with torch.no_grad():
        features = model._encoder(X_test_tensor)
        if len(features.shape) == 3:
            features = features.mean(dim=1)
        logits = model._head(features)

        if task == 'sex':
            y_pred = logits.argmax(dim=1).cpu().numpy()
        else:
            y_pred = logits.squeeze().cpu().numpy()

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
    else:
        y_pred = y_pred.flatten()
        corr, p_val = pearsonr(y_pred, y_test)
        mse = np.mean((y_pred - y_test) ** 2)
        mae = np.mean(np.abs(y_pred - y_test))
        metrics = {
            "correlation": float(corr),
            "p_value": float(p_val),
            "mse": float(mse),
            "mae": float(mae),
        }
        print(f"\nResults:")
        print(f"  Correlation: {corr:.4f} (p={p_val:.4f})")
        print(f"  MSE: {mse:.4f}, MAE: {mae:.4f}")

    return metrics


def save_results(metrics, args, train_time):
    """Save results to YAML file."""
    import yaml

    results = {
        "model": "brain_jepa",
        "strategy": "lpft_v2",
        "task": args.task,
        "dataset": "lepetitprince",
        "language": "EN",
        "expand_runs": args.expand_runs,
        "timestamp": datetime.now().isoformat(),
        "train_time_seconds": train_time,
        "metrics": metrics,
        "lp_settings": LP_SETTINGS,
        "ft_settings": FT_SETTINGS,
        "checkpoint": CHECKPOINT_PATH,
    }

    results_dir = Path(__file__).parent.parent / "results"
    results_dir.mkdir(exist_ok=True)

    filename = f"brainjepa_lpft_v2_{args.task}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
    filepath = results_dir / filename

    with open(filepath, 'w') as f:
        yaml.dump(results, f, default_flow_style=False)

    print(f"\nResults saved to: {filepath}")
    return filepath


def main():
    parser = argparse.ArgumentParser(description="Brain-JEPA LP-FT v2")
    parser.add_argument("--task", type=str, required=True, choices=["sex", "age"])
    parser.add_argument("--n-subjects", type=int, default=None)
    parser.add_argument("--expand-runs", action="store_true", default=True)
    parser.add_argument("--batch-size", type=int, default=8, help="Batch size")
    parser.add_argument("--lp-epochs", type=int, default=20, help="LP stage epochs")
    parser.add_argument("--ft-epochs", type=int, default=30, help="FT stage epochs")
    args = parser.parse_args()

    # Override settings from args
    LP_SETTINGS["epochs"] = args.lp_epochs
    LP_SETTINGS["batch_size"] = args.batch_size
    FT_SETTINGS["epochs"] = args.ft_epochs
    FT_SETTINGS["batch_size"] = args.batch_size

    print("=" * 60)
    print(f"Brain-JEPA LP-FT v2: {args.task.upper()}")
    print("Version: Simple LR Fix (no warmup, no cosine, no LLRD)")
    print("=" * 60)

    device = setup_device()

    # Load data
    X, y, subject_ids = load_data(args.task, args.n_subjects, expand_runs=args.expand_runs)

    # Split
    X_train, X_test, y_train, y_test = split_data(X, y, subject_ids, args.task)

    # Build model
    from beacon.models import BrainJEPAModel

    task_type = "classification" if args.task == "sex" else "regression"
    num_classes = 2 if args.task == "sex" else 1

    model = BrainJEPAModel(
        checkpoint_path=CHECKPOINT_PATH,
        task_type=task_type,
        num_classes=num_classes,
        freeze_encoder=True,
        model_name="vit_base",
        n_rois=450,
        crop_size=(450, 160),
        learning_rate=LP_SETTINGS["lr"],
        batch_size=LP_SETTINGS["batch_size"],
        num_epochs=1,
        patience=100,
        device=str(device),
        gradient_mapping_path=GRADIENT_MAPPING,
    )

    model._build_model()

    # Create data loaders
    X_train_tensor = torch.FloatTensor(X_train)
    y_train_tensor = torch.FloatTensor(y_train)

    lp_loader = DataLoader(
        TensorDataset(X_train_tensor, y_train_tensor),
        batch_size=LP_SETTINGS["batch_size"],
        shuffle=True,
    )

    ft_loader = DataLoader(
        TensorDataset(X_train_tensor, y_train_tensor),
        batch_size=FT_SETTINGS["batch_size"],
        shuffle=True,
    )

    # Training
    start_time = time.time()

    model = train_stage1(model, lp_loader, device, args.task)
    model = train_stage2(model, ft_loader, device, args.task)

    train_time = time.time() - start_time
    print(f"\nTotal training time: {train_time:.1f}s")

    # Evaluate
    metrics = evaluate(model, X_test, y_test, args.task, device)

    # Save
    save_results(metrics, args, train_time)

    print("\n" + "=" * 60)
    print("LP-FT v2 Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
