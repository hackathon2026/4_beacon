#!/usr/bin/env python
"""Test NeuroMamba with LazyVoxelDataset (OOM-free training).

This script tests the full pipeline:
1. Load metadata from LePetitPrince dataset
2. Create LazyVoxelDataset from frame cache
3. Train NeuroMamba with lazy loading (no OOM)

Usage:
    python scripts/test_lazy_neuromamba.py --task sex --epochs 1
    python scripts/test_lazy_neuromamba.py --task sex --pretrained --epochs 5
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, balanced_accuracy_score
from scipy.stats import pearsonr

sys.path.insert(0, str(Path(__file__).parent.parent))

from beacon.datasets import LePetitPrinceDataset
from beacon.datasets.lazy_voxel_dataset import LazyVoxelDataset, collate_fn


# Pretrained checkpoints
CHECKPOINTS = {
    "1M_E128": "/storage/connectome/jubin/neuromamba/1M_E128.pt",
    "3M_E192": "/storage/connectome/jubin/neuromamba/3M_E192.pt",
    "5M_E256": "/storage/connectome/jubin/neuromamba/5M_E256.pt",
}

# Model embed dims
EMBED_DIMS = {
    "1M_E128": 128,
    "3M_E192": 192,
    "5M_E256": 256,
}


def get_subject_metadata(data_dir: str, language: str = "EN"):
    """Get subject metadata (sex, age) from dataset."""
    ds = LePetitPrinceDataset(data_dir=data_dir, language=language)

    subject_dict = {}
    for i in range(len(ds)):
        _, meta = ds[i]
        subject_id = meta['subject_id']
        sex = meta.get('sex')
        age = meta.get('age')

        if sex is None:
            continue

        sex_label = 1 if sex == 'F' else 0
        age_val = float(age) if age else 0.0
        subject_dict[subject_id] = (sex_label, age_val)

    return subject_dict


def build_model(
    checkpoint_path: str = None,
    checkpoint_variant: str = "5M_E256",
    task_type: str = "classification",
    num_classes: int = 2,
    freeze_encoder: bool = True,
    device: str = "cuda",
):
    """Build NeuroMamba model with optional pretrained weights."""
    # Add FMamba to path
    fmamba_path = "/scratch/connectome/kimbo/SwiFT_v2/project"
    if fmamba_path not in sys.path:
        sys.path.insert(0, fmamba_path)

    from module.models.fmamba import FMamba

    # Get embed_dim from checkpoint variant
    embed_dim = EMBED_DIMS.get(checkpoint_variant, 256)

    # Create encoder
    encoder = FMamba(
        embed_dim=embed_dim,
        num_layers=8,
        d_state=64,
        d_conv=4,
        expand=2,
        img_size=(96, 96, 96, 20),  # sequence_length=20
        patch_size=(6, 6, 6, 2),
        pe_method="nerf",
        remove_last_layer=True,
        init_weights=True,
    )
    encoder = encoder.to(device)

    # Load checkpoint if provided
    if checkpoint_path:
        checkpoint = torch.load(checkpoint_path, map_location=device)

        # Handle different checkpoint formats
        if isinstance(checkpoint, dict) and "state_dict" in checkpoint:
            state_dict = checkpoint["state_dict"]
        else:
            state_dict = checkpoint

        # Remove prefix from keys (handle DDP _forward_module.model. prefix)
        encoder_state = {}
        for k, v in state_dict.items():
            if k.startswith("_forward_module.model."):
                encoder_state[k[22:]] = v  # len("_forward_module.model.") = 22
            elif k.startswith("model."):
                encoder_state[k[6:]] = v
            else:
                encoder_state[k] = v

        # Load weights
        missing, unexpected = encoder.load_state_dict(encoder_state, strict=False)
        print(f"Loaded pretrained weights from {checkpoint_path}")
        if missing:
            print(f"  Missing keys: {len(missing)}")
        if unexpected:
            print(f"  Unexpected keys: {len(unexpected)}")

    # Freeze encoder if requested
    if freeze_encoder:
        for param in encoder.parameters():
            param.requires_grad = False
        print("Encoder frozen")

    # Create classification head
    num_outputs = 1 if num_classes == 2 else num_classes
    head = nn.Sequential(
        nn.AdaptiveAvgPool1d(1),
        nn.Flatten(start_dim=1),
        nn.Linear(embed_dim, num_outputs),
    ).to(device)

    return encoder, head


def train_epoch(encoder, head, dataloader, optimizer, criterion, device, task_type="classification"):
    """Train one epoch."""
    encoder.eval() if not any(p.requires_grad for p in encoder.parameters()) else encoder.train()
    head.train()

    total_loss = 0
    all_preds = []
    all_labels = []

    for batch in dataloader:
        fmri = batch["fmri_sequence"].to(device)  # (B, 1, 96, 96, 96, T)
        labels = batch["target"].to(device)

        optimizer.zero_grad()

        # Forward
        features = encoder(fmri)  # (B, num_patches, embed_dim)
        features = features.transpose(1, 2)  # (B, embed_dim, num_patches)
        logits = head(features).squeeze(-1)  # (B,)

        loss = criterion(logits, labels)
        loss.backward()
        optimizer.step()

        total_loss += loss.item()

        if task_type == "classification":
            preds = (torch.sigmoid(logits) > 0.5).long()
        else:
            preds = logits  # regression: raw output
        all_preds.extend(preds.cpu().detach().numpy())
        all_labels.extend(labels.cpu().numpy())

    if task_type == "classification":
        metric = accuracy_score(all_labels, all_preds)
    else:
        metric = pearsonr(all_labels, all_preds)[0] if len(set(all_labels)) > 1 else 0.0
    return total_loss / len(dataloader), metric


def evaluate(encoder, head, dataloader, criterion, device, task_type="classification"):
    """Evaluate model."""
    encoder.eval()
    head.eval()

    total_loss = 0
    all_preds = []
    all_labels = []

    with torch.no_grad():
        for batch in dataloader:
            fmri = batch["fmri_sequence"].to(device)
            labels = batch["target"].to(device)

            features = encoder(fmri)
            features = features.transpose(1, 2)
            logits = head(features).squeeze(-1)

            loss = criterion(logits, labels)
            total_loss += loss.item()

            if task_type == "classification":
                preds = (torch.sigmoid(logits) > 0.5).long()
            else:
                preds = logits
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(labels.cpu().numpy())

    if task_type == "classification":
        acc = accuracy_score(all_labels, all_preds)
        bal_acc = balanced_accuracy_score(all_labels, all_preds)
        return total_loss / len(dataloader), acc, bal_acc
    else:
        corr = pearsonr(all_labels, all_preds)[0] if len(set(all_labels)) > 1 else 0.0
        return total_loss / len(dataloader), corr, corr  # return corr twice for compatibility


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", default="sex", choices=["sex", "age"])
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--pretrained", action="store_true")
    parser.add_argument("--checkpoint-variant", default="5M_E256",
                       choices=list(CHECKPOINTS.keys()))
    parser.add_argument("--freeze-encoder", action="store_true")
    parser.add_argument("--sequence-length", type=int, default=20)
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")

    # Paths
    data_dir = "/storage/connectome/kimbo/ds003643"
    frames_dir = f"{data_dir}/derivatives/.beacon_cache/frames/lepetitprince"

    # Check if frames exist
    frames_path = Path(frames_dir)
    if not frames_path.exists():
        print(f"ERROR: Frame cache not found at {frames_dir}")
        print("Run: python -m beacon.preprocessing.frames --dataset lepetitprince")
        sys.exit(1)

    available_subjects = [d.name for d in frames_path.iterdir() if d.is_dir()]
    print(f"Available subjects in cache: {len(available_subjects)}")

    if len(available_subjects) < 10:
        print(f"WARNING: Only {len(available_subjects)} subjects cached. Need more for training.")
        print("Waiting for cache generation to complete...")

    # Get metadata
    print("\nLoading metadata...")
    subject_dict_full = get_subject_metadata(data_dir, "EN")

    # Filter to available subjects
    subject_dict = {k: v for k, v in subject_dict_full.items() if k in available_subjects}
    print(f"Subjects with cache: {len(subject_dict)}")

    if len(subject_dict) < 4:
        print("ERROR: Need at least 4 subjects for train/test split")
        sys.exit(1)

    # Split subjects
    subject_ids = list(subject_dict.keys())
    train_ids, test_ids = train_test_split(
        subject_ids, test_size=0.2, random_state=42
    )
    print(f"Train: {len(train_ids)}, Test: {len(test_ids)}")

    # Create datasets
    train_dict = {k: subject_dict[k] for k in train_ids}
    test_dict = {k: subject_dict[k] for k in test_ids}

    train_dataset = LazyVoxelDataset(
        subject_dict=train_dict,
        frames_dir=frames_dir,
        sequence_length=args.sequence_length,
        task_type="classification",
        target_key=args.task,
        train=True,
    )

    test_dataset = LazyVoxelDataset(
        subject_dict=test_dict,
        frames_dir=frames_dir,
        sequence_length=args.sequence_length,
        task_type="classification",
        target_key=args.task,
        train=False,
    )

    print(f"Train samples: {len(train_dataset)}")
    print(f"Test samples: {len(test_dataset)}")

    # Create dataloaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=4,
        collate_fn=collate_fn,
        drop_last=True,
        pin_memory=True,
    )

    test_loader = DataLoader(
        test_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=4,
        collate_fn=collate_fn,
        pin_memory=True,
    )

    # Build model
    print("\nBuilding model...")
    checkpoint_path = CHECKPOINTS[args.checkpoint_variant] if args.pretrained else None
    freeze = args.pretrained or args.freeze_encoder

    encoder, head = build_model(
        checkpoint_path=checkpoint_path,
        checkpoint_variant=args.checkpoint_variant,
        freeze_encoder=freeze,
        device=device,
    )

    # Count parameters
    encoder_params = sum(p.numel() for p in encoder.parameters())
    head_params = sum(p.numel() for p in head.parameters())
    trainable_params = sum(p.numel() for p in encoder.parameters() if p.requires_grad)
    trainable_params += sum(p.numel() for p in head.parameters() if p.requires_grad)
    print(f"Encoder params: {encoder_params:,}")
    print(f"Head params: {head_params:,}")
    print(f"Trainable params: {trainable_params:,}")

    # Determine task type
    task_type = "classification" if args.task == "sex" else "regression"

    # Setup training
    if task_type == "classification":
        criterion = nn.BCEWithLogitsLoss()
    else:
        criterion = nn.MSELoss()

    params = list(head.parameters())
    if not freeze:
        params += list(encoder.parameters())
    optimizer = torch.optim.AdamW(params, lr=args.lr)

    # Training loop
    print(f"\n{'='*50}")
    print(f"Training: {args.task} task ({task_type}), {args.epochs} epochs")
    print(f"Pretrained: {args.pretrained}, Freeze: {freeze}")
    print(f"{'='*50}\n")

    best_metric = 0 if task_type == "classification" else -1.0
    start_time = time.time()

    metric_name = "acc" if task_type == "classification" else "corr"

    for epoch in range(args.epochs):
        epoch_start = time.time()

        train_loss, train_metric = train_epoch(
            encoder, head, train_loader, optimizer, criterion, device, task_type
        )

        test_loss, test_metric, test_metric2 = evaluate(
            encoder, head, test_loader, criterion, device, task_type
        )

        epoch_time = time.time() - epoch_start

        print(f"Epoch {epoch+1}/{args.epochs} ({epoch_time:.1f}s)")
        print(f"  Train: loss={train_loss:.4f}, {metric_name}={train_metric:.4f}")
        if task_type == "classification":
            print(f"  Test:  loss={test_loss:.4f}, acc={test_metric:.4f}, bal_acc={test_metric2:.4f}")
        else:
            print(f"  Test:  loss={test_loss:.4f}, corr={test_metric:.4f}")

        if test_metric2 > best_metric:
            best_metric = test_metric2

    total_time = time.time() - start_time

    print(f"\n{'='*50}")
    print(f"DONE! Total time: {total_time:.1f}s")
    if task_type == "classification":
        print(f"Best balanced accuracy: {best_metric:.4f}")
    else:
        print(f"Best correlation: {best_metric:.4f}")
    print(f"{'='*50}")

    # Log GPU memory
    if torch.cuda.is_available():
        peak_mem = torch.cuda.max_memory_allocated() / 1e9
        print(f"GPU peak memory: {peak_mem:.2f} GB")


if __name__ == "__main__":
    main()
