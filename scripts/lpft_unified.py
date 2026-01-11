#!/usr/bin/env python
"""Unified LP-FT Framework for fMRI Foundation Models.

A model-agnostic LP-FT implementation with consistent hyperparameters.

Versions:
- v1 (Simple): Fixed LR, no schedule
- v2 (BestPractice): +warmup +cosine +weight_decay +grad_clip
- v3 (LLRD): +Layer-wise Learning Rate Decay

Hyperparameter Justification (Kumar et al. 2022 ICLR):
- Stage1 LR=1e-3: High LR for head-only training
- Stage2 LR=1e-4: 1/10 of Stage1 (prevents feature distortion)
- Stage1 epochs=20: Head convergence
- Stage2 epochs=30: Full model convergence

Usage:
    python scripts/lpft_unified.py --model brain_jepa --task sex --version v1
    python scripts/lpft_unified.py --model brain_jepa --task age --version v2
"""

import argparse
import gc
import sys
import time
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Literal

import numpy as np
import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR, LinearLR, SequentialLR
from torch.utils.data import DataLoader, TensorDataset

sys.path.insert(0, str(Path(__file__).parent.parent))


# =============================================================================
# Configuration
# =============================================================================

@dataclass
class LPFTConfig:
    """Unified LP-FT configuration."""
    # Version
    version: Literal["v1", "v2", "v3"] = "v1"

    # Stage 1: Linear Probing
    stage1_epochs: int = 20
    stage1_lr: float = 1e-3
    stage1_batch_size: int = 8

    # Stage 2: Fine-tuning
    stage2_epochs: int = 30
    stage2_lr: float = 1e-4  # 1/10 of stage1 (Kumar et al. 2022)
    stage2_batch_size: int = 8

    # v2+ options
    weight_decay: float = 0.01
    warmup_ratio: float = 0.1
    grad_clip: float = 1.0

    # v3 options (LLRD)
    llrd_decay: float = 0.9
    head_lr_mult: float = 10.0

    def __post_init__(self):
        """Apply version-specific defaults."""
        if self.version == "v1":
            # Simple: no warmup, no schedule
            self.warmup_ratio = 0.0
            self.use_cosine = False
            self.use_llrd = False
        elif self.version == "v2":
            # Best practices
            self.use_cosine = True
            self.use_llrd = False
        elif self.version == "v3":
            # LLRD
            self.use_cosine = True
            self.use_llrd = True


# =============================================================================
# Model Loaders
# =============================================================================

def load_brain_jepa(task: str, device: str):
    """Load Brain-JEPA model with pretrained weights."""
    from beacon.models import BrainJEPAModel

    CHECKPOINT_PATH = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"
    GRADIENT_MAPPING = "/scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv"

    task_type = "classification" if task == "sex" else "regression"
    num_classes = 2 if task == "sex" else 1

    model = BrainJEPAModel(
        checkpoint_path=CHECKPOINT_PATH,
        task_type=task_type,
        num_classes=num_classes,
        freeze_encoder=True,
        model_name="vit_base",
        n_rois=450,
        crop_size=(450, 160),
        learning_rate=1e-3,
        batch_size=8,
        num_epochs=1,
        patience=100,
        device=str(device),
        gradient_mapping_path=GRADIENT_MAPPING,
    )
    model._build_model()

    return model, model._encoder, model._head


def get_encoder_layer_groups(model_name: str, encoder):
    """Get layer groups for LLRD.

    Returns dict: {depth: [params]} where depth=-1 is embeddings, 0+ are layers.
    """
    layer_groups = {}

    if model_name == "brain_jepa":
        # Brain-JEPA ViT: patch_embed, pos_embed, blocks.0-11, norm
        for name, param in encoder.named_parameters():
            if not param.requires_grad:
                continue
            if 'patch_embed' in name or 'pos_embed' in name:
                depth = -1
            elif 'blocks.' in name:
                depth = int(name.split('blocks.')[1].split('.')[0])
            elif 'norm' in name:
                depth = 12  # Top
            else:
                depth = 12

            if depth not in layer_groups:
                layer_groups[depth] = []
            layer_groups[depth].append(param)

    elif model_name == "neuromamba":
        # NeuroMamba: embedder, mamba_layers.0-7
        for name, param in encoder.named_parameters():
            if not param.requires_grad:
                continue
            if 'embedder' in name:
                depth = -1
            elif 'mamba_layers.' in name:
                depth = int(name.split('mamba_layers.')[1].split('.')[0])
            else:
                depth = 7

            if depth not in layer_groups:
                layer_groups[depth] = []
            layer_groups[depth].append(param)

    return layer_groups


# =============================================================================
# Data Loading
# =============================================================================

def load_lepetitprince_roi(task: str, expand_runs: bool = True):
    """Load LePetitPrince data with ROI extraction for Brain-JEPA."""
    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import ROIExtractor
    import nibabel as nib

    DATA_DIR = "/storage/connectome/kimbo/ds003643"
    ROI_CACHE_DIR = "/storage/connectome/kimbo/ds003643/derivatives/.beacon_cache/roi_cache"

    print("\nLoading LePetitPrince data...")
    ds = LePetitPrinceDataset(data_dir=DATA_DIR, language='EN', expand_runs=expand_runs)

    # Get affine
    fmri0, meta0 = ds[0]
    func_dir = Path(DATA_DIR) / 'derivatives' / meta0['subject_id'] / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    affine = nib.load(nii_file).affine

    # ROI Extractor
    extractor = ROIExtractor(
        n_cortical_rois=400,
        n_subcortical_rois=50,
        normalize=True,
        normalization_method="robust",
        roi_cache_dir=ROI_CACHE_DIR,
        target_n_rois=450,
        target_time_len=160,
    )

    X_list, y_list, subject_ids = [], [], []

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subject_id = meta['subject_id']

        if task == 'sex':
            label = 1 if meta.get('sex') == 'F' else 0
        elif task == 'age':
            age = meta.get('age')
            if age is None or age == 0:
                continue
            label = float(age)

        roi_ts = extractor.transform(fmri, affine=affine, subject_id=subject_id)
        X_list.append(roi_ts)
        y_list.append(label)
        subject_ids.append(subject_id)

        if (i + 1) % 50 == 0:
            print(f"  Loaded {i + 1}/{len(ds)} samples")

    X = np.concatenate(X_list, axis=0)[:, np.newaxis, :, :]  # (N, 1, 450, T)
    y = np.array(y_list)

    print(f"Loaded {len(X)} samples, shape: {X.shape}")
    return X, y, subject_ids


def split_by_subject(X, y, subject_ids, task: str, test_size: float = 0.2):
    """Split at subject level to prevent data leakage."""
    from sklearn.model_selection import train_test_split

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

    if task == 'sex':
        train_subjs, test_subjs = train_test_split(
            unique_subjects, test_size=test_size, random_state=42,
            stratify=subject_labels
        )
    else:
        train_subjs, test_subjs = train_test_split(
            unique_subjects, test_size=test_size, random_state=42
        )

    train_idx = [i for subj in train_subjs for i in subject_to_indices[subj]]
    test_idx = [i for subj in test_subjs for i in subject_to_indices[subj]]

    print(f"Train: {len(train_idx)} samples ({len(train_subjs)} subjects)")
    print(f"Test: {len(test_idx)} samples ({len(test_subjs)} subjects)")

    return X[train_idx], X[test_idx], y[train_idx], y[test_idx]


# =============================================================================
# Training Functions
# =============================================================================

def train_stage1(model, encoder, head, train_loader, config: LPFTConfig, task: str, device):
    """Stage 1: Linear Probing (frozen encoder)."""
    print("\n" + "=" * 60)
    print(f"Stage 1: Linear Probing ({config.stage1_epochs} epochs, LR={config.stage1_lr})")
    print("=" * 60)

    # Freeze encoder
    for param in encoder.parameters():
        param.requires_grad = False

    trainable = sum(p.numel() for p in head.parameters() if p.requires_grad)
    print(f"Trainable params: {trainable:,}")

    optimizer = AdamW(head.parameters(), lr=config.stage1_lr, weight_decay=config.weight_decay)
    criterion = nn.CrossEntropyLoss() if task == 'sex' else nn.MSELoss()

    encoder.eval()
    head.train()

    for epoch in range(config.stage1_epochs):
        epoch_loss = 0
        for X_batch, y_batch in train_loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)

            optimizer.zero_grad()

            with torch.no_grad():
                features = encoder(X_batch)
            if len(features.shape) == 3:
                features = features.mean(dim=1)

            logits = head(features)

            if task == 'sex':
                loss = criterion(logits, y_batch.long())
            else:
                loss = criterion(logits.squeeze(), y_batch.float())

            loss.backward()
            optimizer.step()
            epoch_loss += loss.item()

        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"  Epoch {epoch + 1}/{config.stage1_epochs}: Loss = {epoch_loss / len(train_loader):.4f}")

    return model


def train_stage2(model, encoder, head, train_loader, config: LPFTConfig, task: str, device):
    """Stage 2: Fine-tuning (unfrozen encoder)."""
    print("\n" + "=" * 60)
    version_str = f"{config.version}"
    if config.use_llrd:
        version_str += f" + LLRD(decay={config.llrd_decay})"
    print(f"Stage 2: Fine-tuning [{version_str}] ({config.stage2_epochs} epochs, LR={config.stage2_lr})")
    print("=" * 60)

    # Unfreeze encoder
    for param in encoder.parameters():
        param.requires_grad = True

    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Trainable params: {trainable:,}")

    # Setup optimizer
    if config.use_llrd:
        # Layer-wise LR decay
        layer_groups = get_encoder_layer_groups("brain_jepa", encoder)
        max_depth = max(layer_groups.keys())

        param_groups = []
        for depth, params in sorted(layer_groups.items()):
            lr = config.stage2_lr * (config.llrd_decay ** (max_depth - depth))
            param_groups.append({'params': params, 'lr': lr, 'weight_decay': config.weight_decay})
            print(f"  Layer {depth}: LR = {lr:.2e}")

        head_lr = config.stage2_lr * config.head_lr_mult
        param_groups.append({'params': head.parameters(), 'lr': head_lr, 'weight_decay': config.weight_decay})
        print(f"  Head: LR = {head_lr:.2e}")

        optimizer = AdamW(param_groups)
    else:
        optimizer = AdamW(
            list(encoder.parameters()) + list(head.parameters()),
            lr=config.stage2_lr,
            weight_decay=config.weight_decay
        )

    # Setup scheduler
    total_steps = config.stage2_epochs * len(train_loader)
    warmup_steps = int(total_steps * config.warmup_ratio)

    if config.use_cosine and warmup_steps > 0:
        warmup_scheduler = LinearLR(optimizer, start_factor=0.1, total_iters=warmup_steps)
        cosine_scheduler = CosineAnnealingLR(optimizer, T_max=total_steps - warmup_steps)
        scheduler = SequentialLR(optimizer, [warmup_scheduler, cosine_scheduler], milestones=[warmup_steps])
    elif config.use_cosine:
        scheduler = CosineAnnealingLR(optimizer, T_max=total_steps)
    else:
        scheduler = None

    criterion = nn.CrossEntropyLoss() if task == 'sex' else nn.MSELoss()

    encoder.train()
    head.train()

    for epoch in range(config.stage2_epochs):
        epoch_loss = 0
        for X_batch, y_batch in train_loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)

            optimizer.zero_grad()

            features = encoder(X_batch)
            if len(features.shape) == 3:
                features = features.mean(dim=1)

            logits = head(features)

            if task == 'sex':
                loss = criterion(logits, y_batch.long())
            else:
                loss = criterion(logits.squeeze(), y_batch.float())

            loss.backward()

            if config.grad_clip > 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), config.grad_clip)

            optimizer.step()
            if scheduler:
                scheduler.step()

            epoch_loss += loss.item()

        if (epoch + 1) % 5 == 0 or epoch == 0:
            lr_str = f", LR={optimizer.param_groups[0]['lr']:.2e}" if scheduler else ""
            print(f"  Epoch {epoch + 1}/{config.stage2_epochs}: Loss = {epoch_loss / len(train_loader):.4f}{lr_str}")

    return model


def evaluate(model, encoder, head, X_test, y_test, task: str, device):
    """Evaluate model."""
    from sklearn.metrics import balanced_accuracy_score, accuracy_score
    from scipy.stats import pearsonr

    encoder.eval()
    head.eval()

    X_tensor = torch.FloatTensor(X_test).to(device)

    with torch.no_grad():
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
        print(f"\nResults: Accuracy={acc:.4f}, Balanced Accuracy={bal_acc:.4f}")
        return {"accuracy": acc, "balanced_accuracy": bal_acc}
    else:
        corr, p_val = pearsonr(y_pred.flatten(), y_test)
        mae = np.mean(np.abs(y_pred.flatten() - y_test))
        print(f"\nResults: Correlation={corr:.4f} (p={p_val:.4f}), MAE={mae:.4f}")
        return {"correlation": corr, "p_value": p_val, "mae": mae}


def save_results(metrics, args, config: LPFTConfig, train_time: float):
    """Save results to YAML."""
    import yaml

    results = {
        "model": args.model,
        "strategy": f"lpft_{config.version}",
        "task": args.task,
        "dataset": "lepetitprince",
        "language": "EN",
        "expand_runs": True,
        "timestamp": datetime.now().isoformat(),
        "train_time_seconds": train_time,
        "metrics": metrics,
        "config": {
            "version": config.version,
            "stage1_epochs": config.stage1_epochs,
            "stage1_lr": config.stage1_lr,
            "stage2_epochs": config.stage2_epochs,
            "stage2_lr": config.stage2_lr,
            "weight_decay": config.weight_decay,
            "warmup_ratio": config.warmup_ratio,
            "grad_clip": config.grad_clip,
            "use_cosine": config.use_cosine,
            "use_llrd": config.use_llrd,
            "llrd_decay": config.llrd_decay if config.use_llrd else None,
        },
    }

    results_dir = Path(__file__).parent.parent / "results"
    results_dir.mkdir(exist_ok=True)

    filename = f"{args.model}_lpft_{config.version}_{args.task}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.yaml"
    filepath = results_dir / filename

    with open(filepath, 'w') as f:
        yaml.dump(results, f, default_flow_style=False)

    print(f"\nResults saved to: {filepath}")
    return filepath


# =============================================================================
# Main
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description="Unified LP-FT Framework")
    parser.add_argument("--model", type=str, required=True, choices=["brain_jepa", "neuromamba", "swift"])
    parser.add_argument("--task", type=str, required=True, choices=["sex", "age"])
    parser.add_argument("--version", type=str, default="v1", choices=["v1", "v2", "v3"])
    parser.add_argument("--stage1-epochs", type=int, default=20)
    parser.add_argument("--stage2-epochs", type=int, default=30)
    parser.add_argument("--batch-size", type=int, default=8)
    args = parser.parse_args()

    print("=" * 60)
    print(f"Unified LP-FT: {args.model.upper()} / {args.task.upper()} / {args.version.upper()}")
    print("=" * 60)

    # Setup
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
        gc.collect()
        print(f"GPU: {torch.cuda.get_device_name()}")

    # Config
    config = LPFTConfig(
        version=args.version,
        stage1_epochs=args.stage1_epochs,
        stage2_epochs=args.stage2_epochs,
        stage1_batch_size=args.batch_size,
        stage2_batch_size=args.batch_size,
    )

    print(f"\nConfig: {config.version}")
    print(f"  Stage1: {config.stage1_epochs} epochs, LR={config.stage1_lr}")
    print(f"  Stage2: {config.stage2_epochs} epochs, LR={config.stage2_lr}")
    if config.version != "v1":
        print(f"  Warmup: {config.warmup_ratio*100:.0f}%, Cosine: {config.use_cosine}")
    if config.use_llrd:
        print(f"  LLRD: decay={config.llrd_decay}")

    # Load model
    if args.model == "brain_jepa":
        model, encoder, head = load_brain_jepa(args.task, device)
        X, y, subject_ids = load_lepetitprince_roi(args.task)
    else:
        raise NotImplementedError(f"Model {args.model} not yet implemented")

    # Split data
    X_train, X_test, y_train, y_test = split_by_subject(X, y, subject_ids, args.task)

    # DataLoaders
    train_loader = DataLoader(
        TensorDataset(torch.FloatTensor(X_train), torch.FloatTensor(y_train)),
        batch_size=config.stage1_batch_size,
        shuffle=True,
    )

    # Training
    start_time = time.time()

    model = train_stage1(model, encoder, head, train_loader, config, args.task, device)

    # Stage 2 may need different batch size
    train_loader_ft = DataLoader(
        TensorDataset(torch.FloatTensor(X_train), torch.FloatTensor(y_train)),
        batch_size=config.stage2_batch_size,
        shuffle=True,
    )
    model = train_stage2(model, encoder, head, train_loader_ft, config, args.task, device)

    train_time = time.time() - start_time
    print(f"\nTotal training time: {train_time:.1f}s ({train_time/60:.1f} min)")

    # Evaluate
    metrics = evaluate(model, encoder, head, X_test, y_test, args.task, device)

    # Save
    save_results(metrics, args, config, train_time)

    print("\n" + "=" * 60)
    print("LP-FT Complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
