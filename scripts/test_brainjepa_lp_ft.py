#!/usr/bin/env python
"""Brain-JEPA LP-FT (Two-Stage Training with LLRD).

Stage 1: Linear Probing (20 epochs)
- Encoder: Frozen
- Head: Trainable
- LR: 1e-3 (high)

Stage 2: Fine-tuning with LLRD (30 epochs)
- Encoder: Unfrozen
- Head: Trainable
- Base LR: 1e-4 (low)
- LLRD Decay: 0.75
- Head LR Mult: 10x
- Warmup: 10%
- Grad Clip: 1.0

Usage:
    python scripts/test_brainjepa_lp_ft.py --task sex
    python scripts/test_brainjepa_lp_ft.py --task age

SLURM:
    sbatch --job-name=bj_lpft_sex --time=01:30:00 --mem=32G --gres=gpu:1 \
        --nodelist=node1 --wrap="python scripts/test_brainjepa_lp_ft.py --task sex"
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

# Stage 2: Fine-tuning with LLRD settings
FT_SETTINGS = {
    "epochs": 30,
    "base_lr": 1e-4,
    "batch_size": 4,
    "llrd_decay": 0.75,
    "head_lr_mult": 10.0,
    "warmup_ratio": 0.1,
    "grad_clip": 1.0,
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
    """Load LePetitPrince data with ROI extraction.

    Args:
        task: 'sex' or 'age'
        n_subjects: Number of subjects to load (default: all)
        expand_runs: If True, each (subject, run) pair is a separate sample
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


def get_llrd_param_groups(model, base_lr: float, llrd_decay: float, head_lr_mult: float):
    """Get parameter groups with Layer-wise Learning Rate Decay.

    Brain-JEPA ViT has 12 transformer blocks.
    - patch_embed: Layer 0 → LR = base_lr * decay^12
    - blocks.0-11: Layers 1-12 → LR = base_lr * decay^(12-layer_idx)
    - head: → LR = base_lr * head_lr_mult
    """
    param_groups = []

    # Encoder parameters with LLRD
    encoder = model._encoder
    num_layers = len(encoder.blocks)  # 12

    # patch_embed (layer 0)
    patch_lr = base_lr * (llrd_decay ** num_layers)
    param_groups.append({
        'params': list(encoder.patch_embed.parameters()),
        'lr': patch_lr,
        'name': 'patch_embed',
    })

    # pos_embed_proj
    pos_lr = base_lr * (llrd_decay ** num_layers)
    param_groups.append({
        'params': list(encoder.pos_embed_proj.parameters()),
        'lr': pos_lr,
        'name': 'pos_embed_proj',
    })

    # transformer blocks
    for i, block in enumerate(encoder.blocks):
        layer_lr = base_lr * (llrd_decay ** (num_layers - i - 1))
        param_groups.append({
            'params': list(block.parameters()),
            'lr': layer_lr,
            'name': f'block_{i}',
        })

    # final norm
    norm_lr = base_lr
    param_groups.append({
        'params': list(encoder.norm.parameters()),
        'lr': norm_lr,
        'name': 'norm',
    })

    # Head (high LR)
    head_lr = base_lr * head_lr_mult
    param_groups.append({
        'params': list(model._head.parameters()),
        'lr': head_lr,
        'name': 'head',
    })

    # Print LR schedule
    print("\nLLRD Schedule:")
    print(f"  patch_embed: {patch_lr:.2e}")
    print(f"  pos_embed: {pos_lr:.2e}")
    for i in range(num_layers):
        layer_lr = base_lr * (llrd_decay ** (num_layers - i - 1))
        if i == 0 or i == num_layers - 1:
            print(f"  block_{i}: {layer_lr:.2e}")
        elif i == 1:
            print(f"  ...")
    print(f"  head: {head_lr:.2e}")

    return param_groups


class WarmupCosineScheduler:
    """Cosine scheduler with linear warmup."""

    def __init__(self, optimizer, warmup_steps, total_steps):
        self.optimizer = optimizer
        self.warmup_steps = warmup_steps
        self.total_steps = total_steps
        self.current_step = 0
        self.base_lrs = [pg['lr'] for pg in optimizer.param_groups]

    def step(self):
        self.current_step += 1

        if self.current_step <= self.warmup_steps:
            # Linear warmup
            scale = self.current_step / self.warmup_steps
        else:
            # Cosine decay
            progress = (self.current_step - self.warmup_steps) / (self.total_steps - self.warmup_steps)
            scale = 0.5 * (1 + np.cos(np.pi * progress))

        for i, pg in enumerate(self.optimizer.param_groups):
            pg['lr'] = self.base_lrs[i] * scale


def train_stage1(model, train_loader, device, task: str):
    """Stage 1: Linear Probing."""
    print("\n" + "=" * 60)
    print("Stage 1: Linear Probing")
    print("=" * 60)

    # Freeze encoder
    for param in model._encoder.parameters():
        param.requires_grad = False

    # Only train head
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

            # Forward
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
    """Stage 2: Fine-tuning with LLRD."""
    print("\n" + "=" * 60)
    print("Stage 2: Fine-tuning with LLRD")
    print("=" * 60)

    # Unfreeze encoder
    for param in model._encoder.parameters():
        param.requires_grad = True

    # Get LLRD parameter groups
    param_groups = get_llrd_param_groups(
        model,
        base_lr=FT_SETTINGS["base_lr"],
        llrd_decay=FT_SETTINGS["llrd_decay"],
        head_lr_mult=FT_SETTINGS["head_lr_mult"],
    )

    optimizer = AdamW(param_groups, weight_decay=0.01)

    # Warmup + Cosine scheduler
    total_steps = FT_SETTINGS["epochs"] * len(train_loader)
    warmup_steps = int(total_steps * FT_SETTINGS["warmup_ratio"])
    scheduler = WarmupCosineScheduler(optimizer, warmup_steps, total_steps)

    if task == 'sex':
        criterion = nn.CrossEntropyLoss()
    else:
        criterion = nn.MSELoss()

    model.train()
    for epoch in range(FT_SETTINGS["epochs"]):
        epoch_loss = 0
        for X_batch, y_batch in train_loader:
            X_batch = X_batch.to(device)
            y_batch = y_batch.to(device)

            optimizer.zero_grad()

            # Forward
            features = model._encoder(X_batch)
            if len(features.shape) == 3:
                features = features.mean(dim=1)

            logits = model._head(features)

            if task == 'sex':
                loss = criterion(logits, y_batch.long())
            else:
                loss = criterion(logits.squeeze(), y_batch.float())

            loss.backward()

            # Gradient clipping
            torch.nn.utils.clip_grad_norm_(model.parameters(), FT_SETTINGS["grad_clip"])

            optimizer.step()
            scheduler.step()

            epoch_loss += loss.item()

        if (epoch + 1) % 5 == 0 or epoch == 0:
            current_lr = optimizer.param_groups[-1]['lr']  # head LR
            print(f"  Epoch {epoch + 1}/{FT_SETTINGS['epochs']}: Loss = {epoch_loss / len(train_loader):.4f}, LR = {current_lr:.2e}")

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


def save_results(metrics, args, train_time):
    """Save results to YAML file."""
    import yaml

    results = {
        "model": "brain_jepa",
        "strategy": "lp_ft",
        "task": args.task,
        "dataset": "lepetitprince",
        "language": "EN",
        "timestamp": datetime.now().isoformat(),
        "train_time_seconds": train_time,
        "metrics": metrics,
        "lp_settings": LP_SETTINGS,
        "ft_settings": FT_SETTINGS,
        "checkpoint": CHECKPOINT_PATH,
    }

    results_dir = Path(__file__).parent.parent / "results"
    results_dir.mkdir(exist_ok=True)

    filename = f"brainjepa_lpft_{args.task}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
    filepath = results_dir / filename

    with open(filepath, 'w') as f:
        yaml.dump(results, f, default_flow_style=False)

    print(f"\nResults saved to: {filepath}")
    return filepath


def main():
    parser = argparse.ArgumentParser(description="Brain-JEPA LP-FT Benchmark")
    parser.add_argument("--task", type=str, required=True, choices=["sex", "age"],
                        help="Task: sex (classification) or age (regression)")
    parser.add_argument("--n-subjects", type=int, default=None,
                        help="Number of subjects (default: all)")
    parser.add_argument("--expand-runs", action="store_true",
                        help="Expand runs: each (subject, run) pair is a separate sample")
    args = parser.parse_args()

    print("=" * 60)
    print(f"Brain-JEPA LP-FT: {args.task.upper()}")
    if args.expand_runs:
        print("Mode: expand_runs (subject-level split)")
    print("=" * 60)

    # Setup
    device = setup_device()

    # Load data
    X, y, subject_ids = load_data(args.task, args.n_subjects, expand_runs=args.expand_runs)

    # Split
    X_train, X_test, y_train, y_test = split_data(X, y, subject_ids, args.task)

    # Build model with pretrained weights (frozen initially)
    from beacon.models import BrainJEPAModel

    task_type = "classification" if args.task == "sex" else "regression"
    num_classes = 2 if args.task == "sex" else 1

    model = BrainJEPAModel(
        checkpoint_path=CHECKPOINT_PATH,
        task_type=task_type,
        num_classes=num_classes,
        freeze_encoder=True,  # Start frozen for LP
        model_name="vit_base",
        n_rois=450,
        crop_size=(450, 160),
        learning_rate=LP_SETTINGS["lr"],
        batch_size=LP_SETTINGS["batch_size"],
        num_epochs=1,  # We'll handle training manually
        patience=100,  # Disable early stopping
        device=str(device),
        gradient_mapping_path=GRADIENT_MAPPING,
    )

    # Access internal model
    model._initialize_model()

    print(f"\nModel: {model.model_name}")
    print(f"Task: {args.task} ({task_type})")
    print(f"Checkpoint: {CHECKPOINT_PATH}")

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

    # Stage 1: Linear Probing
    model = train_stage1(model, lp_loader, device, args.task)

    # Stage 2: Fine-tuning with LLRD
    model = train_stage2(model, ft_loader, device, args.task)

    train_time = time.time() - start_time
    print(f"\nTotal training time: {train_time:.1f}s")

    # Evaluate
    metrics = evaluate(model, X_test, y_test, args.task, device)

    # Save results
    save_results(metrics, args, train_time)

    print("\n" + "=" * 60)
    print("LP-FT Benchmark Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
