#!/usr/bin/env python
"""Brain-JEPA Scalar Task Benchmark (Sex/Age).

Supports four training strategies:
- scratch: Train from random initialization
- lp: Linear Probing (freeze encoder, train head only)
- ft: Fine-tuning (train all parameters with pretrained weights)
- lpft: LP then FT (2-stage, Kumar et al. 2022)

Usage:
    # Scratch training for sex
    python scripts/test_brainjepa_scalar.py --task sex --strategy scratch

    # Linear Probing for sex
    python scripts/test_brainjepa_scalar.py --task sex --strategy lp

    # Fine-tuning for age
    python scripts/test_brainjepa_scalar.py --task age --strategy ft

SLURM:
    sbatch --job-name=brainjepa_lp_sex --time=01:00:00 --mem=32G --gres=gpu:1 \\
        --nodelist=node1 --wrap="python scripts/test_brainjepa_scalar.py --task sex --strategy lp"
"""

import argparse
import gc
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

# Paths
CHECKPOINT_PATH = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"
GRADIENT_MAPPING = "/scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv"
DATA_DIR = "/storage/connectome/kimbo/ds003643"
ROI_CACHE_DIR = "/storage/connectome/kimbo/ds003643/derivatives/.beacon_cache/roi_cache"

# Training settings per strategy
DEFAULT_SETTINGS = {
    "scratch": {
        "epochs": 50,
        "lr": 1e-3,
        "batch_size": 4,
        "patience": 15,
    },
    "lp": {
        "epochs": 30,
        "lr": 1e-3,
        "batch_size": 8,
        "patience": 10,
    },
    "ft": {
        "epochs": 50,
        "lr": 1e-4,
        "batch_size": 4,
        "patience": 15,
    },
    "lpft": {
        # Stage 1: LP
        "lp_epochs": 20,
        "lp_lr": 1e-3,
        # Stage 2: FT
        "ft_epochs": 30,
        "ft_lr": 1e-4,  # 1/10 of LP (Kumar et al. 2022)
        "batch_size": 8,
    },
}


def setup_device():
    """Setup GPU device."""
    import torch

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
    """Load LePetitPrince data with ROI extraction.

    Args:
        task: 'sex' or 'age'
        n_subjects: Number of subjects to load (default: all)
        expand_runs: If True, each (subject, run) pair is a separate sample

    Returns:
        X: ROI data (N, 1, 450, 160)
        y: Labels (N,)
        subject_ids: List of subject IDs
    """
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
        print(f"Age range: {y.min():.1f} - {y.max():.1f}, mean: {y.mean():.1f}")

    return X, y, subject_ids


def split_data(X, y, subject_ids, task: str, test_size: float = 0.2):
    """Split data into train/test at SUBJECT level to prevent data leakage.

    When expand_runs=True, multiple samples come from the same subject.
    We must ensure all runs from a subject are in the same split.
    """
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
        # Stratified split for classification (at subject level)
        train_subjs, test_subjs = train_test_split(
            unique_subjects, test_size=test_size, random_state=42,
            stratify=subject_labels
        )
    else:
        # Random split for regression (at subject level)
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


def build_model(task: str, strategy: str, settings: dict, device):
    """Build BrainJEPAModel with specified strategy."""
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
    elif strategy == "lpft":
        checkpoint_path = CHECKPOINT_PATH
        freeze_encoder = True  # Start with frozen for LP stage
    else:
        raise ValueError(f"Unknown strategy: {strategy}")

    # Task-specific settings
    task_type = "classification" if task == "sex" else "regression"
    num_classes = 2 if task == "sex" else 1

    # For lpft, use lp_lr as initial learning rate
    lr = settings.get("lr", settings.get("lp_lr", 1e-3))
    epochs = settings.get("epochs", settings.get("lp_epochs", 20))
    patience = settings.get("patience", 100)

    model = BrainJEPAModel(
        checkpoint_path=checkpoint_path,
        task_type=task_type,
        num_classes=num_classes,
        freeze_encoder=freeze_encoder,
        model_name="vit_base",
        n_rois=450,
        crop_size=(450, 160),
        learning_rate=lr,
        batch_size=settings["batch_size"],
        num_epochs=epochs,
        patience=patience,
        device=str(device),
        gradient_mapping_path=GRADIENT_MAPPING,
    )

    print(f"\nModel: {model.model_name}")
    print(f"Task: {task} ({task_type})")
    print(f"Strategy: {strategy}")
    print(f"Checkpoint: {checkpoint_path or 'None (random init)'}")
    print(f"Freeze encoder: {freeze_encoder}")
    if strategy == "lpft":
        print(f"LP-FT Settings: LP epochs={settings['lp_epochs']}, FT epochs={settings['ft_epochs']}")
        print(f"  LP LR={settings['lp_lr']}, FT LR={settings['ft_lr']}")
    else:
        print(f"Settings: epochs={epochs}, lr={lr}, batch={settings['batch_size']}")

    return model


def evaluate(model, X_test, y_test, task: str):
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
        print(f"  Predictions: {y_pred.tolist()}")
        print(f"  Ground truth: {y_test.tolist()}")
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


def train_lpft(model, X_train, y_train, task, settings, device):
    """2-stage LP-FT training (Kumar et al. 2022)."""
    import torch
    import torch.nn as nn
    from torch.optim import AdamW
    from torch.utils.data import DataLoader, TensorDataset

    # Build model first
    model._build_model()

    encoder = model._encoder
    head = model._head

    # Use automatic mixed precision for FlashAttention compatibility
    scaler = torch.cuda.amp.GradScaler()

    # === Stage 1: Linear Probing ===
    print("\n" + "=" * 60)
    print("Stage 1: Linear Probing (Frozen Encoder)")
    print("=" * 60)
    print(f"  Epochs: {settings['lp_epochs']}")
    print(f"  LR: {settings['lp_lr']}")

    # Freeze encoder
    for param in encoder.parameters():
        param.requires_grad = False

    trainable = sum(p.numel() for p in head.parameters() if p.requires_grad)
    print(f"  Trainable params: {trainable:,}")

    optimizer = AdamW(head.parameters(), lr=settings["lp_lr"], weight_decay=0.01)
    criterion = nn.CrossEntropyLoss() if task == 'sex' else nn.MSELoss()

    X_tensor = torch.FloatTensor(X_train)
    y_tensor = torch.FloatTensor(y_train)
    train_loader = DataLoader(
        TensorDataset(X_tensor, y_tensor),
        batch_size=settings["batch_size"],
        shuffle=True,
    )

    encoder.eval()
    head.train()

    for epoch in range(settings["lp_epochs"]):
        epoch_loss = 0
        for X_batch, y_batch in train_loader:
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)

            optimizer.zero_grad()

            with torch.no_grad():
                with torch.cuda.amp.autocast():  # Use AMP for FlashAttention
                    features = encoder(X_batch)
            if len(features.shape) == 3:
                features = features.mean(dim=1)

            with torch.cuda.amp.autocast():
                logits = head(features.float())  # Convert back to fp32 for loss

            if task == 'sex':
                loss = criterion(logits, y_batch.long())
            else:
                loss = criterion(logits.squeeze(), y_batch.float())

            loss.backward()
            optimizer.step()
            epoch_loss += loss.item()

        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"  Epoch {epoch + 1}/{settings['lp_epochs']}: Loss = {epoch_loss / len(train_loader):.4f}")

    # === Stage 2: Fine-tuning ===
    print("\n" + "=" * 60)
    print("Stage 2: Fine-tuning (Unfrozen Encoder)")
    print("=" * 60)
    print(f"  Epochs: {settings['ft_epochs']}")
    print(f"  LR: {settings['ft_lr']} (1/10 of Stage 1)")

    # Unfreeze encoder
    for param in encoder.parameters():
        param.requires_grad = True

    trainable = sum(p.numel() for p in encoder.parameters() if p.requires_grad) + \
                sum(p.numel() for p in head.parameters() if p.requires_grad)
    print(f"  Trainable params: {trainable:,}")

    optimizer = AdamW(
        list(encoder.parameters()) + list(head.parameters()),
        lr=settings["ft_lr"],
        weight_decay=0.01
    )

    encoder.train()
    head.train()

    for epoch in range(settings["ft_epochs"]):
        epoch_loss = 0
        for X_batch, y_batch in train_loader:
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)

            optimizer.zero_grad()

            with torch.cuda.amp.autocast():  # Use AMP for FlashAttention
                features = encoder(X_batch)
                if len(features.shape) == 3:
                    features = features.mean(dim=1)
                logits = head(features)

                if task == 'sex':
                    loss = criterion(logits, y_batch.long())
                else:
                    loss = criterion(logits.squeeze(), y_batch.float())

            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            epoch_loss += loss.item()

        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"  Epoch {epoch + 1}/{settings['ft_epochs']}: Loss = {epoch_loss / len(train_loader):.4f}")

    return model


def evaluate_lpft(model, X_test, y_test, task, device):
    """Evaluate LP-FT model using encoder/head directly."""
    import torch
    from sklearn.metrics import balanced_accuracy_score, accuracy_score
    from scipy.stats import pearsonr

    encoder = model._encoder
    head = model._head

    encoder.eval()
    head.eval()

    X_tensor = torch.FloatTensor(X_test).to(device)

    with torch.no_grad():
        with torch.cuda.amp.autocast():  # Use AMP for FlashAttention
            features = encoder(X_tensor)
            if len(features.shape) == 3:
                features = features.mean(dim=1)
            logits = head(features)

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


def save_results(metrics, args, train_time, settings):
    """Save results to YAML file."""
    import yaml

    results = {
        "model": "brain_jepa",
        "strategy": args.strategy,
        "task": args.task,
        "dataset": "lepetitprince",
        "language": "EN",
        "expand_runs": args.expand_runs,
        "timestamp": datetime.now().isoformat(),
        "train_time_seconds": train_time,
        "metrics": metrics,
        "settings": settings,
        "checkpoint": CHECKPOINT_PATH if args.strategy != "scratch" else None,
    }

    results_dir = Path(__file__).parent.parent / "results"
    results_dir.mkdir(exist_ok=True)

    filename = f"brainjepa_{args.strategy}_{args.task}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
    filepath = results_dir / filename

    with open(filepath, 'w') as f:
        yaml.dump(results, f, default_flow_style=False)

    print(f"\nResults saved to: {filepath}")
    return filepath


def main():
    parser = argparse.ArgumentParser(description="Brain-JEPA Scalar Task Benchmark")
    parser.add_argument("--task", type=str, required=True, choices=["sex", "age"],
                        help="Task: sex (classification) or age (regression)")
    parser.add_argument("--strategy", type=str, required=True, choices=["scratch", "lp", "ft", "lpft"],
                        help="Training strategy")
    parser.add_argument("--n-subjects", type=int, default=None,
                        help="Number of subjects (default: all)")
    parser.add_argument("--epochs", type=int, default=None,
                        help="Override number of epochs")
    parser.add_argument("--lr", type=float, default=None,
                        help="Override learning rate")
    parser.add_argument("--batch-size", type=int, default=None,
                        help="Override batch size")
    parser.add_argument("--expand-runs", action="store_true",
                        help="Treat each (subject, run) pair as separate sample")
    args = parser.parse_args()

    print("=" * 60)
    print(f"Brain-JEPA Benchmark: {args.task.upper()} - {args.strategy.upper()}")
    print("=" * 60)

    # Setup
    device = setup_device()

    # Get settings
    settings = DEFAULT_SETTINGS[args.strategy].copy()
    if args.epochs:
        settings["epochs"] = args.epochs
    if args.lr:
        settings["lr"] = args.lr
    if args.batch_size:
        settings["batch_size"] = args.batch_size

    # Load data
    X, y, subject_ids = load_data(args.task, args.n_subjects, expand_runs=args.expand_runs)

    # Split
    X_train, X_test, y_train, y_test = split_data(X, y, subject_ids, args.task)

    # Build model
    model = build_model(args.task, args.strategy, settings, device)

    # Train
    print("\nTraining...")
    start_time = time.time()

    if args.strategy == "lpft":
        # 2-stage LP-FT training
        model = train_lpft(model, X_train, y_train, args.task, settings, device)
    else:
        # Standard training
        model.fit(X_train, y_train)

    train_time = time.time() - start_time
    print(f"Training time: {train_time:.1f}s")

    # Evaluate
    if args.strategy == "lpft":
        # Custom evaluation for lpft (uses encoder/head directly)
        metrics = evaluate_lpft(model, X_test, y_test, args.task, device)
    else:
        metrics = evaluate(model, X_test, y_test, args.task)

    # Save results
    save_results(metrics, args, train_time, settings)

    print("\n" + "=" * 60)
    print("Benchmark Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
