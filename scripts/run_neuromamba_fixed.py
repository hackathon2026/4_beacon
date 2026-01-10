#!/usr/bin/env python
"""NeuroMamba experiments with FIXED checkpoint compatibility.

Uses corrected architecture (Mamba2, num_layers=12, headdim=256) that matches
the pretrained 5M_E256.pt checkpoint.

Strategies:
    - scratch: Train from random init
    - lp: Linear Probing (frozen encoder)
    - lpft: LP-FT v1 (basic - Stage1 LP, Stage2 FT with 0.1x LR)
    - lpft_v3: LP-FT v3 (+ warmup, cosine schedule, weight decay, grad clip)
    - lpft_v4: LP-FT v4 (+ LLRD - Layer-wise Learning Rate Decay)

Usage:
    python scripts/run_neuromamba_fixed.py --task sex --strategy scratch --epochs 50
    python scripts/run_neuromamba_fixed.py --task sex --strategy lp --epochs 50
    python scripts/run_neuromamba_fixed.py --task sex --strategy lpft --epochs 50
    python scripts/run_neuromamba_fixed.py --task sex --strategy lpft_v3 --epochs 50
    python scripts/run_neuromamba_fixed.py --task sex --strategy lpft_v4 --epochs 50

Environment:
    /storage/connectome/jubin/neuromamba_env/bin/python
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
from torch.optim.lr_scheduler import CosineAnnealingLR, LinearLR, SequentialLR

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Add local fmamba (Aurora imports removed, Mamba2 with correct settings)
sys.path.insert(0, str(Path(__file__).parent / "fmamba_local"))

from beacon.datasets import LePetitPrinceDataset
from beacon.datasets.lazy_voxel_dataset import LazyVoxelDataset, collate_fn


# Pretrained checkpoint
CHECKPOINT_PATH = "/storage/connectome/jubin/neuromamba/5M_E256.pt"
EMBED_DIM = 256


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
    load_pretrained: bool = True,
    freeze_encoder: bool = False,
    device: str = "cuda",
    embed_dim: int = 256,
    checkpoint_path: str = None,
):
    """Build NeuroMamba model with CORRECT architecture for checkpoint.

    Key settings for 5M_E256.pt:
    - Mamba2 (not Mamba1)
    - num_layers=12
    - headdim=256 (for nheads=2)
    - embed_dim=256

    For RTX A5000 testing (Triton shared memory issue):
    - embed_dim=128, headdim=64, d_state=32 (matches 1M_E128.pt)
    """
    from fmamba import FMamba, fmamba_mlp

    # Architecture settings based on embed_dim (to match checkpoints)
    # nheads = d_inner / headdim = (embed_dim * expand) / headdim
    # 1M_E128.pt: embed_dim=128, d_state=32, nheads=2 → headdim = 256/2 = 128
    # 5M_E256.pt: embed_dim=256, d_state=64, nheads=2 → headdim = 512/2 = 256
    if embed_dim == 128:
        d_state = 32
        headdim = 128  # d_inner(256) / nheads(2) = 128
    else:
        d_state = 64
        headdim = 256  # d_inner(512) / nheads(2) = 256

    # Create encoder
    encoder = FMamba(
        embed_dim=embed_dim,
        num_layers=12,           # FIXED: was 8
        d_state=d_state,
        d_conv=4,
        expand=2,
        headdim=headdim,         # Matches embed_dim for smaller models
        img_size=(96, 96, 96, 20),
        patch_size=(6, 6, 6, 2),
        pe_method="nerf",
        calc_loss_without_background=True,
        input_scaling_method='znorm_zeroback',
        remove_last_layer=True,  # For downstream tasks
        init_weights=not load_pretrained,  # Don't init if loading pretrained
    )
    encoder = encoder.to(device)

    # Load checkpoint if requested
    if load_pretrained and checkpoint_path:
        checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=False)

        # Handle state_dict format
        if isinstance(checkpoint, dict) and "state_dict" in checkpoint:
            state_dict = checkpoint["state_dict"]
        else:
            state_dict = checkpoint

        # Process keys: remove prefix + map conv_xBC -> conv1d
        encoder_state = {}
        for k, v in state_dict.items():
            # Remove DDP prefix
            if k.startswith("_forward_module.model."):
                new_k = k[22:]
            elif k.startswith("model."):
                new_k = k[6:]
            else:
                new_k = k

            # Map Aurora Mamba2 key names
            new_k = new_k.replace("conv_xBC", "conv1d")

            encoder_state[new_k] = v

        # Load weights
        missing, unexpected = encoder.load_state_dict(encoder_state, strict=False)
        print(f"✅ Loaded pretrained weights from {checkpoint_path}")
        print(f"   Missing keys: {len(missing)}")
        print(f"   Unexpected keys: {len(unexpected)}")

        if missing:
            print(f"   Missing (first 5): {missing[:5]}")

    # Freeze encoder if requested
    if freeze_encoder:
        for param in encoder.parameters():
            param.requires_grad = False
        print("🔒 Encoder frozen (LP mode)")
    else:
        print("🔓 Encoder trainable")

    # Create classification head (fmamba_mlp style)
    head = fmamba_mlp(embed_dim=embed_dim, num_classes=2).to(device)

    # Count parameters
    encoder_params = sum(p.numel() for p in encoder.parameters() if p.requires_grad)
    head_params = sum(p.numel() for p in head.parameters() if p.requires_grad)
    print(f"   Trainable params - Encoder: {encoder_params:,}, Head: {head_params:,}")

    return encoder, head


def get_llrd_param_groups(encoder, head, base_lr, head_lr, llrd_decay=0.85):
    """Get parameter groups with Layer-wise Learning Rate Decay.

    Higher layers (closer to output) get higher LR.
    Lower layers (embeddings, early layers) get lower LR.

    Args:
        encoder: FMamba encoder
        head: Classification/regression head
        base_lr: Base learning rate for highest encoder layer
        head_lr: Learning rate for head (highest)
        llrd_decay: Decay factor per layer (default 0.85)
    """
    param_groups = []

    # Group encoder parameters by layer depth
    # FMamba structure: patch_embed, pos_embed, mamba_layers[0..11], fc_norm

    # Embeddings (lowest LR)
    embed_params = []
    mamba_layer_params = [[] for _ in range(12)]  # 12 layers
    norm_params = []

    for name, param in encoder.named_parameters():
        if not param.requires_grad:
            continue
        if 'patch_embed' in name or 'pos_embed' in name or 'cls_token' in name:
            embed_params.append(param)
        elif 'mamba_layers' in name:
            # Extract layer index: mamba_layers.0.xxx -> layer 0
            layer_idx = int(name.split('.')[1])
            mamba_layer_params[layer_idx].append(param)
        elif 'fc_norm' in name or 'norm' in name:
            norm_params.append(param)
        else:
            # Other params go to highest encoder LR
            norm_params.append(param)

    # Calculate LRs with decay
    # Layer 11 (highest) gets base_lr
    # Layer 0 (lowest) gets base_lr * (decay^11)
    # Embeddings get base_lr * (decay^12)

    num_layers = 12

    # Embeddings (lowest)
    if embed_params:
        embed_lr = base_lr * (llrd_decay ** (num_layers + 1))
        param_groups.append({"params": embed_params, "lr": embed_lr, "name": "embed"})

    # Mamba layers (progressively higher LR)
    for layer_idx in range(num_layers):
        if mamba_layer_params[layer_idx]:
            layer_lr = base_lr * (llrd_decay ** (num_layers - layer_idx))
            param_groups.append({
                "params": mamba_layer_params[layer_idx],
                "lr": layer_lr,
                "name": f"layer_{layer_idx}"
            })

    # Normalization layers (same as highest encoder layer)
    if norm_params:
        param_groups.append({"params": norm_params, "lr": base_lr, "name": "norm"})

    # Head (highest LR)
    head_params = [p for p in head.parameters() if p.requires_grad]
    if head_params:
        param_groups.append({"params": head_params, "lr": head_lr, "name": "head"})

    return param_groups


def train_epoch(encoder, head, dataloader, optimizer, criterion, device, task_type="classification", scheduler=None):
    """Train one epoch."""
    encoder_training = any(p.requires_grad for p in encoder.parameters())
    if encoder_training:
        encoder.train()
    else:
        encoder.eval()
    head.train()

    total_loss = 0
    all_preds = []
    all_labels = []

    for batch_idx, batch in enumerate(dataloader):
        frames = batch["fmri_sequence"].to(device)  # (B, 1, 96, 96, 96, T)
        if task_type == "classification":
            labels = batch["sex"].to(device)  # Use sex label for classification
        else:
            labels = batch["target"].to(device)  # Use target (age) for regression

        optimizer.zero_grad()

        # Forward pass
        if encoder_training:
            features = encoder(frames)  # (B, num_patches, embed_dim)
        else:
            with torch.no_grad():
                features = encoder(frames)

        logits = head(features)  # (B, num_classes)

        # Compute loss
        if task_type == "classification":
            loss = criterion(logits, labels)
            preds = logits.argmax(dim=1).cpu().numpy()
        else:  # regression
            loss = criterion(logits.squeeze(), labels.float())
            preds = logits.squeeze().detach().cpu().numpy()

        # Backward pass
        loss.backward()
        torch.nn.utils.clip_grad_norm_(
            list(encoder.parameters()) + list(head.parameters()),
            max_norm=1.0
        )
        optimizer.step()

        total_loss += loss.item()
        all_preds.extend(preds)
        all_labels.extend(labels.cpu().numpy())

        # Step scheduler per batch (for warmup + cosine)
        if scheduler is not None:
            scheduler.step()

    avg_loss = total_loss / len(dataloader)
    return avg_loss, np.array(all_preds), np.array(all_labels)


def evaluate(encoder, head, dataloader, criterion, device, task_type="classification"):
    """Evaluate model."""
    encoder.eval()
    head.eval()

    total_loss = 0
    all_preds = []
    all_labels = []

    with torch.no_grad():
        for batch in dataloader:
            frames = batch["fmri_sequence"].to(device)
            if task_type == "classification":
                labels = batch["sex"].to(device)
            else:
                labels = batch["target"].to(device)

            features = encoder(frames)
            logits = head(features)

            if task_type == "classification":
                loss = criterion(logits, labels)
                preds = logits.argmax(dim=1).cpu().numpy()
            else:
                loss = criterion(logits.squeeze(), labels.float())
                preds = logits.squeeze().cpu().numpy()

            total_loss += loss.item()
            all_preds.extend(preds)
            all_labels.extend(labels.cpu().numpy())

    avg_loss = total_loss / len(dataloader)
    return avg_loss, np.array(all_preds), np.array(all_labels)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", type=str, default="sex", choices=["sex", "age"])
    parser.add_argument("--strategy", type=str, default="scratch",
                       choices=["scratch", "lp", "lpft", "lpft_v3", "lpft_v4"])
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--lr-head", type=float, default=1e-3)
    parser.add_argument("--sequence-length", type=int, default=20)
    parser.add_argument("--llrd-decay", type=float, default=0.85,
                       help="LLRD decay factor (for lpft_v4)")
    parser.add_argument("--warmup-ratio", type=float, default=0.1,
                       help="Warmup ratio for Stage2 (for lpft_v3/v4)")
    parser.add_argument("--embed-dim", type=int, default=256,
                       help="Embedding dimension (default 256, try 128 for RTX A5000)")
    parser.add_argument("--checkpoint", type=str, default=None,
                       help="Path to checkpoint (default: auto-select based on embed_dim)")
    args = parser.parse_args()

    # Auto-select checkpoint based on embed_dim if not specified
    if args.checkpoint is None:
        if args.embed_dim == 128:
            args.checkpoint = "/storage/connectome/jubin/neuromamba/1M_E128.pt"
        elif args.embed_dim == 192:
            args.checkpoint = "/storage/connectome/jubin/neuromamba/3M_E192.pt"
        else:
            args.checkpoint = "/storage/connectome/jubin/neuromamba/5M_E256.pt"

    print("=" * 60)
    print(f"NeuroMamba Fixed - {args.strategy.upper()} - {args.task}")
    print("=" * 60)
    print(f"Strategy: {args.strategy}")
    print(f"Task: {args.task}")
    print(f"Epochs: {args.epochs}")
    print(f"Batch size: {args.batch_size}")
    print(f"LR: {args.lr}, LR Head: {args.lr_head}")
    print(f"Embed dim: {args.embed_dim}")
    print(f"Checkpoint: {args.checkpoint}")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")

    # Data paths
    data_dir = "/storage/connectome/kimbo/ds003643"
    frame_cache_dir = "/storage/connectome/kimbo/ds003643/derivatives/.beacon_cache/frames/lepetitprince"

    # Get subject metadata
    print("\n[1/5] Loading metadata...")
    subject_dict = get_subject_metadata(data_dir)
    print(f"Found {len(subject_dict)} subjects with labels")

    # Train/test split
    subjects = list(subject_dict.keys())
    labels = [subject_dict[s][0] for s in subjects]  # sex labels for stratify

    train_subjects, test_subjects = train_test_split(
        subjects, test_size=0.2, random_state=42, stratify=labels if args.task == "sex" else None
    )
    print(f"Train: {len(train_subjects)}, Test: {len(test_subjects)}")

    # Create subject dicts for train/test
    train_subject_dict = {s: subject_dict[s] for s in train_subjects}
    test_subject_dict = {s: subject_dict[s] for s in test_subjects}

    # Create datasets
    print("\n[2/5] Creating datasets...")
    target_key = "sex" if args.task == "sex" else "age"
    task_type = "classification" if args.task == "sex" else "regression"

    train_dataset = LazyVoxelDataset(
        subject_dict=train_subject_dict,
        frames_dir=frame_cache_dir,
        sequence_length=args.sequence_length,
        task_type=task_type,
        target_key=target_key,
        train=True,
        multi_run=True,  # Use per-run directories
    )
    test_dataset = LazyVoxelDataset(
        subject_dict=test_subject_dict,
        frames_dir=frame_cache_dir,
        sequence_length=args.sequence_length,
        task_type=task_type,
        target_key=target_key,
        train=False,
        multi_run=True,  # Use per-run directories
    )

    train_loader = DataLoader(train_dataset, batch_size=args.batch_size, shuffle=True,
                              num_workers=4, collate_fn=collate_fn, pin_memory=True,
                              prefetch_factor=2, persistent_workers=True)
    test_loader = DataLoader(test_dataset, batch_size=args.batch_size, shuffle=False,
                            num_workers=4, collate_fn=collate_fn, pin_memory=True)

    # Build model based on strategy
    print(f"\n[3/5] Building model ({args.strategy})...")

    if args.strategy == "scratch":
        # No pretrained, train everything
        encoder, head = build_model(
            load_pretrained=False,
            freeze_encoder=False,
            device=device,
            embed_dim=args.embed_dim,
            checkpoint_path=None,
        )
        optimizer = torch.optim.AdamW([
            {"params": encoder.parameters(), "lr": args.lr},
            {"params": head.parameters(), "lr": args.lr_head},
        ], weight_decay=0.01)

    elif args.strategy == "lp":
        # Load pretrained, freeze encoder
        encoder, head = build_model(
            load_pretrained=True,
            freeze_encoder=True,
            device=device,
            embed_dim=args.embed_dim,
            checkpoint_path=args.checkpoint,
        )
        optimizer = torch.optim.AdamW(head.parameters(), lr=args.lr_head, weight_decay=0.01)

    elif args.strategy in ["lpft", "lpft_v3", "lpft_v4"]:
        # LP-FT: Stage 1 (LP) + Stage 2 (FT)
        encoder, head = build_model(
            load_pretrained=True,
            freeze_encoder=True,  # Start frozen for Stage 1
            device=device,
            embed_dim=args.embed_dim,
            checkpoint_path=args.checkpoint,
        )
        optimizer = torch.optim.AdamW(head.parameters(), lr=args.lr_head, weight_decay=0.01)

    # Loss function (task_type defined earlier in dataset creation)
    if task_type == "classification":
        criterion = nn.CrossEntropyLoss()
    else:
        criterion = nn.MSELoss()

    # Training
    print(f"\n[4/5] Training...")
    best_metric = 0 if task_type == "classification" else -float("inf")

    # For LP-FT variants, split epochs: Stage1 (20%), Stage2 (80%)
    if args.strategy in ["lpft", "lpft_v3", "lpft_v4"]:
        stage1_epochs = max(1, args.epochs // 5)  # 20%
        stage2_epochs = args.epochs - stage1_epochs
        print(f"{args.strategy.upper()}: Stage1 (LP) {stage1_epochs} epochs, Stage2 (FT) {stage2_epochs} epochs")
    else:
        stage1_epochs = args.epochs
        stage2_epochs = 0

    start_time = time.time()

    # Stage 1 (LP for lpft, or full training for scratch/lp)
    for epoch in range(stage1_epochs):
        train_loss, train_preds, train_labels_epoch = train_epoch(
            encoder, head, train_loader, optimizer, criterion, device, task_type
        )
        test_loss, test_preds, test_labels_epoch = evaluate(
            encoder, head, test_loader, criterion, device, task_type
        )

        if task_type == "classification":
            train_acc = balanced_accuracy_score(train_labels_epoch, train_preds)
            test_acc = balanced_accuracy_score(test_labels_epoch, test_preds)
            metric = test_acc
            print(f"[Stage1] Epoch {epoch+1}/{stage1_epochs} | "
                  f"Train Loss: {train_loss:.4f}, Acc: {train_acc:.4f} | "
                  f"Test Loss: {test_loss:.4f}, Acc: {test_acc:.4f}")
        else:
            if len(set(test_labels_epoch)) > 1:
                train_corr = pearsonr(train_labels_epoch, train_preds)[0]
                test_corr = pearsonr(test_labels_epoch, test_preds)[0]
            else:
                train_corr = test_corr = 0
            metric = test_corr
            print(f"[Stage1] Epoch {epoch+1}/{stage1_epochs} | "
                  f"Train Loss: {train_loss:.4f}, Corr: {train_corr:.4f} | "
                  f"Test Loss: {test_loss:.4f}, Corr: {test_corr:.4f}")

        if metric > best_metric:
            best_metric = metric

    # Stage 2 (FT for lpft variants)
    if args.strategy in ["lpft", "lpft_v3", "lpft_v4"] and stage2_epochs > 0:
        print(f"\n--- Stage 2: Fine-tuning (unfreezing encoder) ---")
        # Unfreeze encoder
        for param in encoder.parameters():
            param.requires_grad = True

        # Setup optimizer based on strategy
        total_steps = stage2_epochs * len(train_loader)
        warmup_steps = int(total_steps * args.warmup_ratio)

        if args.strategy == "lpft":
            # v1: Basic 0.1x LR for encoder
            optimizer = torch.optim.AdamW([
                {"params": encoder.parameters(), "lr": args.lr * 0.1},
                {"params": head.parameters(), "lr": args.lr_head * 0.1},
            ], weight_decay=0.01)
            scheduler = None

        elif args.strategy == "lpft_v3":
            # v3: + Warmup + Cosine schedule
            optimizer = torch.optim.AdamW([
                {"params": encoder.parameters(), "lr": args.lr * 0.1},
                {"params": head.parameters(), "lr": args.lr_head * 0.1},
            ], weight_decay=0.01)

            warmup_scheduler = LinearLR(optimizer, start_factor=0.1, end_factor=1.0, total_iters=warmup_steps)
            cosine_scheduler = CosineAnnealingLR(optimizer, T_max=total_steps - warmup_steps)
            scheduler = SequentialLR(optimizer, schedulers=[warmup_scheduler, cosine_scheduler], milestones=[warmup_steps])
            print(f"  v3: Warmup {warmup_steps} steps + Cosine {total_steps - warmup_steps} steps")

        elif args.strategy == "lpft_v4":
            # v4: + LLRD (Layer-wise Learning Rate Decay)
            param_groups = get_llrd_param_groups(
                encoder, head,
                base_lr=args.lr * 0.1,
                head_lr=args.lr_head * 0.1,
                llrd_decay=args.llrd_decay
            )
            optimizer = torch.optim.AdamW(param_groups, weight_decay=0.01)

            warmup_scheduler = LinearLR(optimizer, start_factor=0.1, end_factor=1.0, total_iters=warmup_steps)
            cosine_scheduler = CosineAnnealingLR(optimizer, T_max=total_steps - warmup_steps)
            scheduler = SequentialLR(optimizer, schedulers=[warmup_scheduler, cosine_scheduler], milestones=[warmup_steps])
            print(f"  v4: LLRD (decay={args.llrd_decay}) + Warmup {warmup_steps} steps + Cosine")

            # Print LR per layer group
            for pg in param_groups:
                print(f"    {pg['name']}: lr={pg['lr']:.2e}")

        for epoch in range(stage2_epochs):
            train_loss, train_preds, train_labels_epoch = train_epoch(
                encoder, head, train_loader, optimizer, criterion, device, task_type, scheduler=scheduler
            )
            test_loss, test_preds, test_labels_epoch = evaluate(
                encoder, head, test_loader, criterion, device, task_type
            )

            if task_type == "classification":
                train_acc = balanced_accuracy_score(train_labels_epoch, train_preds)
                test_acc = balanced_accuracy_score(test_labels_epoch, test_preds)
                metric = test_acc
                print(f"[Stage2] Epoch {epoch+1}/{stage2_epochs} | "
                      f"Train Loss: {train_loss:.4f}, Acc: {train_acc:.4f} | "
                      f"Test Loss: {test_loss:.4f}, Acc: {test_acc:.4f}")
            else:
                if len(set(test_labels_epoch)) > 1:
                    train_corr = pearsonr(train_labels_epoch, train_preds)[0]
                    test_corr = pearsonr(test_labels_epoch, test_preds)[0]
                else:
                    train_corr = test_corr = 0
                metric = test_corr
                print(f"[Stage2] Epoch {epoch+1}/{stage2_epochs} | "
                      f"Train Loss: {train_loss:.4f}, Corr: {train_corr:.4f} | "
                      f"Test Loss: {test_loss:.4f}, Corr: {test_corr:.4f}")

            if metric > best_metric:
                best_metric = metric

    elapsed = time.time() - start_time

    # Final evaluation
    print(f"\n[5/5] Final Results")
    print("=" * 60)
    print(f"Strategy: {args.strategy}")
    print(f"Task: {args.task}")
    print(f"Best {'Balanced Accuracy' if task_type == 'classification' else 'Correlation'}: {best_metric:.4f}")
    print(f"Total time: {elapsed/60:.1f} min")
    print(f"GPU memory: {torch.cuda.max_memory_allocated()/1024**3:.2f} GB")
    print("=" * 60)


if __name__ == "__main__":
    main()
