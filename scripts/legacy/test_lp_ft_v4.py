#!/usr/bin/env python
"""LP-FT v4: LLRD (Layer-wise Learning Rate Decay)

Building on v3, adds layer-wise learning rate decay:
- Lower layers (embeddings, early mamba layers): Lower LR
- Higher layers (later mamba layers): Higher LR
- Head: Highest LR

Why LLRD?
- Lower layers learn general features → should change less
- Higher layers learn task-specific features → should adapt more
- Prevents catastrophic forgetting of pretrained knowledge

Usage:
    python scripts/test_lp_ft_v4.py --task sex
    python scripts/test_lp_ft_v4.py --task age --llrd-decay 0.9
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torch.optim.lr_scheduler import CosineAnnealingLR, LinearLR, SequentialLR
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
    checkpoint_path: str,
    checkpoint_variant: str = "5M_E256",
    device: str = "cuda",
):
    """Build NeuroMamba model with pretrained weights."""
    fmamba_path = "/scratch/connectome/kimbo/SwiFT_v2/project"
    if fmamba_path not in sys.path:
        sys.path.insert(0, fmamba_path)

    from module.models.fmamba import FMamba

    embed_dim = EMBED_DIMS.get(checkpoint_variant, 256)

    encoder = FMamba(
        embed_dim=embed_dim,
        num_layers=8,
        d_state=64,
        d_conv=4,
        expand=2,
        img_size=(96, 96, 96, 20),
        patch_size=(6, 6, 6, 2),
        pe_method="nerf",
        remove_last_layer=True,
        init_weights=True,
    )
    encoder = encoder.to(device)

    # Load pretrained weights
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

    # Create classification head
    head = nn.Sequential(
        nn.AdaptiveAvgPool1d(1),
        nn.Flatten(start_dim=1),
        nn.Linear(embed_dim, 1),
    ).to(device)

    return encoder, head


def get_llrd_param_groups(encoder, head, base_lr=1e-4, decay=0.9, head_lr_mult=10.0, weight_decay=0.01):
    """
    Create parameter groups with Layer-wise Learning Rate Decay.

    NeuroMamba (FMamba) structure:
    - embedder.projection, embedder.pos  (lowest LR)
    - mamba_layers.0, mamba_layers.1, ..., mamba_layers.7  (increasing LR)
    - head (highest LR)

    Args:
        encoder: FMamba encoder
        head: Classification/regression head
        base_lr: Learning rate for the top encoder layer
        decay: Multiplicative decay per layer (0.8-0.95)
        head_lr_mult: Multiplier for head LR relative to base_lr
        weight_decay: Weight decay for AdamW

    Returns:
        List of parameter groups for optimizer
    """
    param_groups = []
    n_layers = 8  # FMamba has 8 mamba layers

    # Group parameters by layer depth
    layer_params = {i: [] for i in range(-1, n_layers)}  # -1 for embeddings

    for name, param in encoder.named_parameters():
        if not param.requires_grad:
            continue

        # Determine layer depth from parameter name
        if 'embedder' in name:
            depth = -1  # Embeddings get lowest LR
        elif 'mamba_layers' in name:
            # Extract layer number: mamba_layers.X.Y.weight -> X
            try:
                depth = int(name.split('mamba_layers.')[1].split('.')[0])
            except:
                depth = n_layers - 1  # Default to top layer
        else:
            depth = n_layers - 1  # Default to top layer

        layer_params[depth].append(param)

    # Create param groups with decayed LR
    print(f"\n{'='*60}")
    print(f"LLRD Configuration (decay={decay})")
    print(f"{'='*60}")

    for depth in range(-1, n_layers):
        params = layer_params[depth]
        if not params:
            continue

        # Calculate LR: top layer gets base_lr, each lower layer gets decay * previous
        # depth 7 (top) -> base_lr
        # depth 6 -> base_lr * decay
        # depth -1 (embeddings) -> base_lr * decay^8
        lr = base_lr * (decay ** (n_layers - 1 - depth))

        layer_name = "embedder" if depth == -1 else f"mamba_layer_{depth}"
        param_groups.append({
            'params': params,
            'lr': lr,
            'weight_decay': weight_decay,
            'name': layer_name,
        })

        n_params = sum(p.numel() for p in params)
        print(f"  {layer_name:20s}: LR = {lr:.2e}, params = {n_params:,}")

    # Head gets highest LR
    head_lr = base_lr * head_lr_mult
    head_params = list(head.parameters())
    param_groups.append({
        'params': head_params,
        'lr': head_lr,
        'weight_decay': weight_decay,
        'name': 'head',
    })
    n_head_params = sum(p.numel() for p in head_params)
    print(f"  {'head':20s}: LR = {head_lr:.2e}, params = {n_head_params:,}")
    print(f"{'='*60}\n")

    return param_groups


def train_epoch(encoder, head, dataloader, optimizer, criterion, device,
                task_type="classification", scheduler=None, grad_clip=None):
    """Train one epoch with optional scheduler and gradient clipping."""
    if any(p.requires_grad for p in encoder.parameters()):
        encoder.train()
    else:
        encoder.eval()
    head.train()

    total_loss = 0
    all_preds = []
    all_labels = []

    for batch in dataloader:
        fmri = batch["fmri_sequence"].to(device)
        labels = batch["target"].to(device)

        optimizer.zero_grad()

        features = encoder(fmri)
        features = features.transpose(1, 2)
        logits = head(features).squeeze(-1)

        loss = criterion(logits, labels)
        loss.backward()

        # Gradient clipping
        if grad_clip is not None:
            torch.nn.utils.clip_grad_norm_(
                list(encoder.parameters()) + list(head.parameters()),
                max_norm=grad_clip
            )

        optimizer.step()

        # Step scheduler per batch
        if scheduler is not None:
            scheduler.step()

        total_loss += loss.item()

        if task_type == "classification":
            preds = (torch.sigmoid(logits) > 0.5).long()
        else:
            preds = logits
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
        return total_loss / len(dataloader), corr, corr


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", default="sex", choices=["sex", "age"])
    parser.add_argument("--stage1-epochs", type=int, default=20,
                       help="Stage 1 (LP) epochs")
    parser.add_argument("--stage2-epochs", type=int, default=30,
                       help="Stage 2 (FT) epochs")
    parser.add_argument("--stage1-lr", type=float, default=1e-3,
                       help="Stage 1 learning rate (head only)")
    parser.add_argument("--stage2-lr", type=float, default=1e-4,
                       help="Stage 2 base learning rate (top encoder layer)")
    parser.add_argument("--llrd-decay", type=float, default=0.9,
                       help="LLRD decay factor per layer (0.8-0.95)")
    parser.add_argument("--head-lr-mult", type=float, default=10.0,
                       help="Head LR multiplier relative to base_lr")
    parser.add_argument("--weight-decay", type=float, default=0.01,
                       help="Weight decay for AdamW")
    parser.add_argument("--warmup-ratio", type=float, default=0.1,
                       help="Warmup ratio for Stage 2 (0.1 = 10%)")
    parser.add_argument("--grad-clip", type=float, default=1.0,
                       help="Gradient clipping max norm")
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--checkpoint-variant", default="5M_E256",
                       choices=list(CHECKPOINTS.keys()))
    parser.add_argument("--sequence-length", type=int, default=20)
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")
    print(f"\n{'='*60}")
    print(f"LP-FT v4: LLRD (Layer-wise Learning Rate Decay)")
    print(f"{'='*60}")
    print(f"  Stage 1 (LP): {args.stage1_epochs} epochs, LR={args.stage1_lr}")
    print(f"  Stage 2 (FT): {args.stage2_epochs} epochs")
    print(f"  LLRD: base_lr={args.stage2_lr}, decay={args.llrd_decay}")
    print(f"  Head LR: {args.stage2_lr * args.head_lr_mult:.2e} ({args.head_lr_mult}x base)")
    print(f"  Weight Decay: {args.weight_decay}")
    print(f"  Warmup Ratio: {args.warmup_ratio} ({int(args.warmup_ratio*100)}%)")
    print(f"  Grad Clip: {args.grad_clip}")
    print(f"{'='*60}")

    # Paths
    data_dir = "/storage/connectome/kimbo/ds003643"
    frames_dir = f"{data_dir}/derivatives/.beacon_cache/frames/lepetitprince"

    # Check frames
    frames_path = Path(frames_dir)
    if not frames_path.exists():
        print(f"ERROR: Frame cache not found at {frames_dir}")
        sys.exit(1)

    available_subjects = [d.name for d in frames_path.iterdir() if d.is_dir()]
    print(f"\nAvailable subjects in cache: {len(available_subjects)}")

    # Get metadata
    print("Loading metadata...")
    subject_dict_full = get_subject_metadata(data_dir, "EN")
    subject_dict = {k: v for k, v in subject_dict_full.items() if k in available_subjects}
    print(f"Subjects with cache: {len(subject_dict)}")

    if len(subject_dict) < 4:
        print("ERROR: Need at least 4 subjects")
        sys.exit(1)

    # Split
    subject_ids = list(subject_dict.keys())
    train_ids, test_ids = train_test_split(subject_ids, test_size=0.2, random_state=42)
    print(f"Train: {len(train_ids)}, Test: {len(test_ids)}")

    # Create datasets
    train_dict = {k: subject_dict[k] for k in train_ids}
    test_dict = {k: subject_dict[k] for k in test_ids}

    train_dataset = LazyVoxelDataset(
        subject_dict=train_dict,
        frames_dir=frames_dir,
        sequence_length=args.sequence_length,
        task_type="classification" if args.task == "sex" else "regression",
        target_key=args.task,
        train=True,
    )

    test_dataset = LazyVoxelDataset(
        subject_dict=test_dict,
        frames_dir=frames_dir,
        sequence_length=args.sequence_length,
        task_type="classification" if args.task == "sex" else "regression",
        target_key=args.task,
        train=False,
    )

    print(f"Train samples: {len(train_dataset)}")
    print(f"Test samples: {len(test_dataset)}")

    # Dataloaders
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

    # Build model with pretrained weights
    print("\nBuilding model with pretrained weights...")
    checkpoint_path = CHECKPOINTS[args.checkpoint_variant]
    encoder, head = build_model(
        checkpoint_path=checkpoint_path,
        checkpoint_variant=args.checkpoint_variant,
        device=device,
    )

    # Count parameters
    encoder_params = sum(p.numel() for p in encoder.parameters())
    head_params = sum(p.numel() for p in head.parameters())
    print(f"Encoder params: {encoder_params:,}")
    print(f"Head params: {head_params:,}")

    # Task setup
    task_type = "classification" if args.task == "sex" else "regression"
    if task_type == "classification":
        criterion = nn.BCEWithLogitsLoss()
    else:
        criterion = nn.MSELoss()

    metric_name = "bal_acc" if task_type == "classification" else "corr"
    best_metric = 0 if task_type == "classification" else -1.0
    start_time = time.time()

    # ==================== STAGE 1: Linear Probing ====================
    print(f"\n{'='*60}")
    print(f"STAGE 1: Linear Probing (Frozen Encoder)")
    print(f"{'='*60}")

    # Freeze encoder
    for param in encoder.parameters():
        param.requires_grad = False

    trainable_stage1 = sum(p.numel() for p in head.parameters() if p.requires_grad)
    print(f"Trainable params: {trainable_stage1:,}")

    optimizer = torch.optim.AdamW(head.parameters(), lr=args.stage1_lr, weight_decay=args.weight_decay)

    for epoch in range(args.stage1_epochs):
        epoch_start = time.time()

        train_loss, train_metric = train_epoch(
            encoder, head, train_loader, optimizer, criterion, device, task_type
        )
        test_loss, test_metric, test_metric2 = evaluate(
            encoder, head, test_loader, criterion, device, task_type
        )

        epoch_time = time.time() - epoch_start

        if task_type == "classification":
            print(f"[LP] Epoch {epoch+1}/{args.stage1_epochs} ({epoch_time:.1f}s) | "
                  f"train_loss={train_loss:.4f}, train_acc={train_metric:.4f} | "
                  f"test_bal_acc={test_metric2:.4f}")
        else:
            print(f"[LP] Epoch {epoch+1}/{args.stage1_epochs} ({epoch_time:.1f}s) | "
                  f"train_loss={train_loss:.4f}, train_corr={train_metric:.4f} | "
                  f"test_corr={test_metric:.4f}")

        if test_metric2 > best_metric:
            best_metric = test_metric2

    stage1_best = best_metric
    print(f"\nStage 1 Best {metric_name}: {stage1_best:.4f}")

    # ==================== STAGE 2: Fine-tuning with LLRD ====================
    print(f"\n{'='*60}")
    print(f"STAGE 2: Fine-tuning with LLRD")
    print(f"{'='*60}")

    # Unfreeze encoder
    for param in encoder.parameters():
        param.requires_grad = True

    # Create LLRD parameter groups
    param_groups = get_llrd_param_groups(
        encoder, head,
        base_lr=args.stage2_lr,
        decay=args.llrd_decay,
        head_lr_mult=args.head_lr_mult,
        weight_decay=args.weight_decay,
    )

    trainable_stage2 = sum(p.numel() for p in encoder.parameters() if p.requires_grad)
    trainable_stage2 += sum(p.numel() for p in head.parameters() if p.requires_grad)
    print(f"Total trainable params: {trainable_stage2:,}")

    # Optimizer with LLRD param groups
    optimizer = torch.optim.AdamW(param_groups, betas=(0.9, 0.999))

    # Setup scheduler: warmup + cosine
    total_steps = len(train_loader) * args.stage2_epochs
    warmup_steps = int(total_steps * args.warmup_ratio)
    print(f"Total steps: {total_steps}, Warmup steps: {warmup_steps}")

    warmup_scheduler = LinearLR(optimizer, start_factor=0.1, total_iters=warmup_steps)
    cosine_scheduler = CosineAnnealingLR(optimizer, T_max=total_steps - warmup_steps)
    scheduler = SequentialLR(optimizer, [warmup_scheduler, cosine_scheduler], milestones=[warmup_steps])

    for epoch in range(args.stage2_epochs):
        epoch_start = time.time()

        train_loss, train_metric = train_epoch(
            encoder, head, train_loader, optimizer, criterion, device, task_type,
            scheduler=scheduler, grad_clip=args.grad_clip
        )
        test_loss, test_metric, test_metric2 = evaluate(
            encoder, head, test_loader, criterion, device, task_type
        )

        epoch_time = time.time() - epoch_start

        # Get current LRs for logging
        lrs = [f"{pg['name']}:{pg['lr']:.2e}" for pg in optimizer.param_groups[:2]]
        lr_str = ", ".join(lrs) + "..."

        if task_type == "classification":
            print(f"[FT-LLRD] Epoch {epoch+1}/{args.stage2_epochs} ({epoch_time:.1f}s) | "
                  f"train_loss={train_loss:.4f}, train_acc={train_metric:.4f} | "
                  f"test_bal_acc={test_metric2:.4f}")
        else:
            print(f"[FT-LLRD] Epoch {epoch+1}/{args.stage2_epochs} ({epoch_time:.1f}s) | "
                  f"train_loss={train_loss:.4f}, train_corr={train_metric:.4f} | "
                  f"test_corr={test_metric:.4f}")

        if test_metric2 > best_metric:
            best_metric = test_metric2

    # ==================== Summary ====================
    total_time = time.time() - start_time

    print(f"\n{'='*60}")
    print(f"LP-FT v4 (LLRD) COMPLETE!")
    print(f"{'='*60}")
    print(f"Task: {args.task}")
    print(f"Total time: {total_time:.1f}s ({total_time/60:.1f} min)")
    print(f"\nLLRD Configuration:")
    print(f"  Base LR: {args.stage2_lr}")
    print(f"  Decay: {args.llrd_decay}")
    print(f"  Head LR mult: {args.head_lr_mult}x")
    print(f"  Weight Decay: {args.weight_decay}")
    print(f"  Warmup: {args.warmup_ratio*100:.0f}%")
    print(f"  Grad Clip: {args.grad_clip}")
    print(f"\nResults:")
    print(f"  Stage 1 (LP) best {metric_name}: {stage1_best:.4f}")
    print(f"  Stage 2 (FT-LLRD) best {metric_name}: {best_metric:.4f}")
    print(f"  Improvement: {best_metric - stage1_best:+.4f}")

    if torch.cuda.is_available():
        peak_mem = torch.cuda.max_memory_allocated() / 1e9
        print(f"\nGPU peak memory: {peak_mem:.2f} GB")


if __name__ == "__main__":
    main()
