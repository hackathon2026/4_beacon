#!/usr/bin/env python
"""Foundation Model Timeseries Benchmark Script for BEACON.

Usage:
    # LePetitPrince (default)
    python scripts/run_benchmark_timeseries_fm.py --model neuromamba --target f0
    python scripts/run_benchmark_timeseries_fm.py --model swift --target f0 --wrapper cross_attention

    # Narratives
    python scripts/run_benchmark_timeseries_fm.py --dataset narratives --model swift --target f0 --story pieman
    python scripts/run_benchmark_timeseries_fm.py --dataset narratives --model neuromamba --target intensity --story tunnel

Models: neuromamba, swift, brainjepa
Datasets: lepetitprince (default), narratives
Targets: f0, intensity (prosody), logfreq, syntactic (LPP only)
"""

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset

from beacon.evaluation.results import EvalResult
from beacon.evaluation.metrics import timeseries_metrics

# ============================================================
# Configuration
# ============================================================

# Dataset configurations
DATASET_CONFIGS = {
    "lepetitprince": {
        "data_dir": "/storage/connectome/kimbo/ds003643",
        "id": "LePetitPrince",
        "targets": ["f0", "intensity", "logfreq", "top_down", "bottom_up", "left_corner"],
        "cache_dir": "/scratch/connectome/kimbo/beacon-benchmark/.cache/lepetitprince",
    },
    "narratives": {
        "data_dir": "/storage/connectome/kimbo/ds002345",
        "id": "Narratives",
        "targets": ["f0", "intensity"],  # Only prosody available
        "cache_dir": "/scratch/connectome/kimbo/beacon-benchmark/.cache/narratives",
    },
}

RESULTS_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/results")

# Training configuration
TRAIN_CONFIG = {
    "learning_rate": 1e-4,
    "num_epochs": 50,
    "patience": 10,
    "freeze_encoder": True,
}

# Model configurations - embed_dim is looked up dynamically from model configs
MODEL_CONFIGS = {
    "neuromamba": {
        "model_name": "fmamba_base",  # fmamba_small=256, fmamba_base=512, fmamba_large=768
    },
    "swift": {
        "model_name": "swin4d_small",
    },
    "brainjepa": {
        "model_name": "vit_base",
    },
}

# Embed dim lookup tables (from each model's config)
EMBED_DIM_LOOKUP = {
    # NeuroMamba/FMamba variants
    "fmamba_small": 256,
    "fmamba_base": 512,
    "fmamba_large": 768,
    # SwiFT variants (final feature dim after all stages)
    "swin4d_tiny": 96,
    "swin4d_small": 192,
    "swin4d_base": 384,
    # BrainJEPA variants
    "vit_small": 384,
    "vit_base": 768,
    "vit_large": 1024,
}


def get_embed_dim(model_type: str, model_name: str) -> int:
    """Get embed_dim for a model variant."""
    if model_name in EMBED_DIM_LOOKUP:
        return EMBED_DIM_LOOKUP[model_name]
    raise ValueError(f"Unknown model variant: {model_name}. Available: {list(EMBED_DIM_LOOKUP.keys())}")

# Target-specific settings
TARGET_INFO = {
    "f0": {"name": "Pitch", "category": "prosody", "sparse": False},
    "intensity": {"name": "Intensity", "category": "prosody", "sparse": True},
    "logfreq": {"name": "WordFrequency", "category": "linguistic", "sparse": False},
    "top_down": {"name": "SyntaxTopDown", "category": "syntactic", "sparse": False},
    "bottom_up": {"name": "SyntaxBottomUp", "category": "syntactic", "sparse": False},
    "left_corner": {"name": "SyntaxLeftCorner", "category": "syntactic", "sparse": False},
}


# ============================================================
# Data Loading
# ============================================================

def load_timeseries_data_lepetitprince(target: str, hrf_method: str = "convolve", section: int = 1):
    """Load LePetitPrince fMRI and aligned timeseries targets."""
    from beacon.datasets import LePetitPrinceDataset
    from beacon.tasks import TimeseriesTask

    config = DATASET_CONFIGS["lepetitprince"]
    data_dir = config["data_dir"]

    print(f"Target: {target}, HRF: {hrf_method}, Section: {section}")

    ds = LePetitPrinceDataset(
        data_dir=data_dir,
        language='EN',
        run=section,
    )
    print(f"Total subjects: {len(ds)}")

    task = TimeseriesTask(
        dataset=ds,
        target=target,
        hrf_method=hrf_method,
        hrf_model="spm",
        aggregation="mean",
    )

    X_list = []
    y_list = []
    subject_ids = []
    affine = None

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subj_id = meta['subject_id']

        annotation = task._load_annotation()
        section_num = meta.get('section', section)
        n_trs = fmri.shape[0]
        tr = meta.get('tr', 2.0)

        aligned_target = task._align_to_trs(
            annotation=annotation,
            section=section_num,
            n_trs=n_trs,
            tr=tr,
        )

        if aligned_target is None:
            continue

        print(f"  [{i+1}/{len(ds)}] {subj_id}: fMRI={fmri.shape}, target={aligned_target.shape}")

        X_list.append(fmri)  # Keep raw fMRI (T, X, Y, Z)
        y_list.append(aligned_target)
        subject_ids.append(subj_id)

        if affine is None:
            affine = meta.get('affine', np.eye(4))

    print(f"\nLoaded {len(X_list)} subjects")

    return X_list, y_list, subject_ids, affine


def load_timeseries_data_narratives(target: str, story: str = "pieman"):
    """Load Narratives fMRI and aligned timeseries targets."""
    from beacon.datasets import NarrativesDataset

    config = DATASET_CONFIGS["narratives"]
    data_dir = config["data_dir"]

    print(f"Target: {target}, Story: {story}")

    # Validate target
    if target not in config["targets"]:
        raise ValueError(f"Target '{target}' not available for Narratives. "
                        f"Available: {config['targets']}")

    ds = NarrativesDataset(
        data_dir=data_dir,
        stories=story,
    )
    print(f"Total scans: {len(ds)}")

    # Load prosody aligned to TRs
    prosody_data = ds.load_prosody(target=target)
    story_prosody = prosody_data['data']

    if story not in story_prosody:
        raise ValueError(f"No prosody data for story '{story}'")

    aligned_prosody = story_prosody[story]
    print(f"Prosody aligned to TRs: shape={aligned_prosody.shape}")

    X_list = []
    y_list = []
    subject_ids = []
    affine = None
    skipped = 0

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subj_id = meta['subject_id']
        scan_story = meta.get('story', story)

        if scan_story != story:
            skipped += 1
            continue

        n_trs_fmri = fmri.shape[0]
        n_trs_prosody = aligned_prosody.shape[0]
        n_trs = min(n_trs_fmri, n_trs_prosody)

        if n_trs < 10:
            print(f"  [{i+1}/{len(ds)}] {subj_id}: SKIPPED (too short: {n_trs} TRs)")
            skipped += 1
            continue

        # Truncate to match lengths - keep 4D fMRI for FM preprocessing
        fmri_truncated = fmri[:n_trs]
        prosody_truncated = aligned_prosody[:n_trs]

        print(f"  [{i+1}/{len(ds)}] {subj_id}: fMRI={fmri_truncated.shape}, target={prosody_truncated.shape}")

        X_list.append(fmri_truncated)  # Keep raw fMRI (T, X, Y, Z)
        y_list.append(prosody_truncated)
        subject_ids.append(subj_id)

        if affine is None:
            affine = meta.get('affine', np.eye(4))

    print(f"\nLoaded {len(X_list)} scans")
    if skipped > 0:
        print(f"Skipped {skipped} scans")

    return X_list, y_list, subject_ids, affine


def load_timeseries_data(dataset_name: str, target: str, **kwargs):
    """Load fMRI and aligned timeseries targets (dispatcher)."""
    if dataset_name == "lepetitprince":
        hrf_method = kwargs.get("hrf_method", "convolve")
        section = kwargs.get("section", 1)
        return load_timeseries_data_lepetitprince(target, hrf_method, section)
    elif dataset_name == "narratives":
        story = kwargs.get("story", "pieman")
        return load_timeseries_data_narratives(target, story)
    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")


# ============================================================
# Model Components
# ============================================================

def create_encoder(model_name: str, model_config: Dict, data_dir: str, cache_dir: str):
    """Create foundation model encoder.

    Args:
        model_name: Name of foundation model (neuromamba, swift, brainjepa)
        model_config: Model configuration dict with model_name variant
        data_dir: Path to dataset directory
        cache_dir: Path to cache directory for preprocessed data
    """

    if model_name == "neuromamba":
        from beacon.models.foundation.neuromamba import NeuroMambaModel
        model = NeuroMambaModel(
            task_type="regression",
            num_classes=1,
            model_name=model_config["model_name"],
            auto_preprocess=True,
            data_dir=data_dir,
            cache_dir=str(Path(cache_dir) / "voxel_cache"),
        )
        return model

    elif model_name == "swift":
        from beacon.models.foundation.swift import SwiFTModel
        model = SwiFTModel(
            task_type="regression",
            num_classes=1,
            model_name=model_config["model_name"],
            auto_preprocess=True,
            data_dir=data_dir,
            cache_dir=str(Path(cache_dir) / "voxel_cache"),
        )
        return model

    elif model_name == "brainjepa":
        from beacon.models.foundation.brain_jepa import BrainJEPAModel
        model = BrainJEPAModel(
            task_type="regression",
            num_classes=1,
            model_name=model_config["model_name"],
            auto_preprocess=True,
            data_dir=data_dir,
            cache_dir=str(Path(cache_dir) / "roi_cache"),
        )
        return model

    else:
        raise ValueError(f"Unknown model: {model_name}")


def create_wrapper(wrapper_type: str, d_model: int, output_len: int, num_classes: int = 1):
    """Create Seq2Seq wrapper."""

    if wrapper_type == "cross_attention":
        from beacon.models.wrappers import CrossAttentionDecoder
        return CrossAttentionDecoder(
            d_model=d_model,
            output_len=output_len,
            num_classes=num_classes,
            num_heads=8,
            num_layers=2,
        )
    elif wrapper_type == "interpolation":
        from beacon.models.wrappers import SimpleSeq2SeqWrapper
        return SimpleSeq2SeqWrapper(
            d_model=d_model,
            output_len=output_len,
            num_classes=num_classes,
        )
    else:
        raise ValueError(f"Unknown wrapper: {wrapper_type}")


class Seq2SeqModel(nn.Module):
    """Combined Encoder + Wrapper for timeseries prediction."""

    def __init__(self, encoder, wrapper, freeze_encoder: bool = True):
        super().__init__()
        self.encoder = encoder
        self.wrapper = wrapper
        self.freeze_encoder = freeze_encoder

        if freeze_encoder:
            for param in self.encoder.parameters():
                param.requires_grad = False

    def forward(self, x):
        # x is already preprocessed: (B, 1, D, H, W, T) for voxel or (B, 1, 450, T) for ROI
        # Run through encoder
        with torch.no_grad() if self.freeze_encoder else torch.enable_grad():
            encoder_out = self.encoder(x)

        # Reshape encoder output to temporal features
        # SwiFT: (B, C, d, h, w, t) -> (B, t, C)
        # NeuroMamba: (B, num_patches, D) -> need reshape
        # BrainJEPA: (B, num_patches, D) -> need reshape
        if encoder_out.ndim == 6:
            # SwiFT output: (B, C, d, h, w, t) -> (B, t, C) via global avg pooling
            features = encoder_out.permute(0, 5, 1, 2, 3, 4)  # (B, t, C, d, h, w)
            features = features.mean(dim=(3, 4, 5))  # Average over spatial dims (d,h,w) -> (B, t, C)
        else:
            # NeuroMamba/BrainJEPA: (B, num_patches, D)
            features = encoder_out

        # Apply wrapper
        output = self.wrapper(features)
        return output.squeeze(-1)


# ============================================================
# Training
# ============================================================

def train_model(
    model: nn.Module,
    X_train: List[np.ndarray],
    y_train: List[np.ndarray],
    X_val: List[np.ndarray],
    y_val: List[np.ndarray],
    device: torch.device,
) -> Dict[str, float]:
    """Train the Seq2Seq model."""

    model = model.to(device)
    optimizer = optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=TRAIN_CONFIG["learning_rate"],
    )
    criterion = nn.MSELoss()

    best_val_loss = float('inf')
    patience_counter = 0
    epoch_times = []

    for epoch in range(TRAIN_CONFIG["num_epochs"]):
        epoch_start = time.time()
        model.train()
        train_losses = []

        for i, (X_subj, y_subj) in enumerate(zip(X_train, y_train)):
            optimizer.zero_grad()

            # Add batch and channel dims: (H,W,D,T) -> (1,1,H,W,D,T)
            X_tensor = torch.FloatTensor(X_subj).unsqueeze(0).unsqueeze(0).to(device)
            y_tensor = torch.FloatTensor(y_subj).unsqueeze(0).to(device)

            y_pred = model(X_tensor)

            min_len = min(y_pred.shape[1], y_tensor.shape[1])
            loss = criterion(y_pred[:, :min_len], y_tensor[:, :min_len])

            loss.backward()
            optimizer.step()
            train_losses.append(loss.item())

        # Validation
        model.eval()
        val_losses = []
        with torch.no_grad():
            for X_subj, y_subj in zip(X_val, y_val):
                # Add batch and channel dims: (H,W,D,T) -> (1,1,H,W,D,T)
                X_tensor = torch.FloatTensor(X_subj).unsqueeze(0).unsqueeze(0).to(device)
                y_tensor = torch.FloatTensor(y_subj).unsqueeze(0).to(device)

                y_pred = model(X_tensor)
                min_len = min(y_pred.shape[1], y_tensor.shape[1])
                loss = criterion(y_pred[:, :min_len], y_tensor[:, :min_len])
                val_losses.append(loss.item())

        train_loss = np.mean(train_losses)
        val_loss = np.mean(val_losses)
        epoch_time = time.time() - epoch_start
        epoch_times.append(epoch_time)

        print(f"  Epoch {epoch+1}/{TRAIN_CONFIG['num_epochs']}: train_loss={train_loss:.4f}, val_loss={val_loss:.4f}, time={epoch_time:.1f}s")

        # Print timing estimate after first epoch (for test-time mode)
        if epoch == 0:
            estimated_total = epoch_time * TRAIN_CONFIG["num_epochs"]
            print(f"  [TIMING] 1 epoch time: {epoch_time:.1f}s → {TRAIN_CONFIG['num_epochs']} epochs ≈ {estimated_total/60:.1f}min")

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
        else:
            patience_counter += 1
            if patience_counter >= TRAIN_CONFIG["patience"]:
                print(f"  Early stopping at epoch {epoch+1}")
                break

    return {"best_val_loss": best_val_loss}


def evaluate_model(
    model: nn.Module,
    X_test: List[np.ndarray],
    y_test: List[np.ndarray],
    subject_ids: List[str],
    device: torch.device,
    is_sparse: bool = False,
) -> Dict[str, float]:
    """Evaluate model on test set."""

    model.eval()
    all_metrics = []

    with torch.no_grad():
        for X_subj, y_subj, subj_id in zip(X_test, y_test, subject_ids):
            # Add batch and channel dims: (H,W,D,T) -> (1,1,H,W,D,T)
            X_tensor = torch.FloatTensor(X_subj).unsqueeze(0).unsqueeze(0).to(device)
            y_pred = model(X_tensor).cpu().numpy().squeeze()

            min_len = min(len(y_pred), len(y_subj))
            metrics = timeseries_metrics(y_subj[:min_len], y_pred[:min_len], include_sparse_metrics=is_sparse)
            all_metrics.append(metrics)
            print(f"  {subj_id}: corr={metrics['correlation']:.4f}")

    # Average metrics
    avg_metrics = {}
    for key in all_metrics[0].keys():
        values = [m[key] for m in all_metrics if not np.isnan(m[key])]
        avg_metrics[key] = float(np.mean(values)) if values else float('nan')

    return avg_metrics


# ============================================================
# Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="Foundation Model Timeseries Benchmark")
    parser.add_argument("--dataset", default="lepetitprince",
                        choices=list(DATASET_CONFIGS.keys()),
                        help="Dataset to use (default: lepetitprince)")
    parser.add_argument("--model", required=True,
                        choices=["neuromamba", "swift", "brainjepa"])
    parser.add_argument("--target", required=True,
                        choices=list(TARGET_INFO.keys()))
    parser.add_argument("--section", type=int, default=1,
                        help="Section/run for LePetitPrince (1-9, default: 1)")
    parser.add_argument("--story", default="pieman",
                        help="Story for Narratives (default: pieman)")
    parser.add_argument("--hrf-method", default="convolve",
                        choices=["convolve", "shift"])
    parser.add_argument("--wrapper", default="cross_attention",
                        choices=["cross_attention", "interpolation"])
    parser.add_argument("--model-variant", default=None,
                        help="Model variant (e.g., fmamba_small, fmamba_base, swin4d_small)")
    parser.add_argument("--epochs", type=int, default=50,
                        help="Number of training epochs (default: 50)")
    args = parser.parse_args()

    # Override TRAIN_CONFIG with command line args
    TRAIN_CONFIG["num_epochs"] = args.epochs

    # Validate target is available for dataset
    available_targets = DATASET_CONFIGS[args.dataset]["targets"]
    if args.target not in available_targets:
        print(f"ERROR: Target '{args.target}' not available for dataset '{args.dataset}'")
        print(f"Available targets: {available_targets}")
        sys.exit(1)

    # Generate experiment ID
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    hrf_tag = "conv" if args.hrf_method == "convolve" else "shift"
    wrapper_tag = "cros" if args.wrapper == "cross_attention" else "intp"
    # Get model variant for experiment ID
    model_variant = args.model_variant or MODEL_CONFIGS[args.model]["model_name"]

    # Dataset-specific experiment ID
    if args.dataset == "lepetitprince":
        experiment_id = f"{args.model}_{model_variant}_{args.target}_{hrf_tag}_{wrapper_tag}_{timestamp}"
        dataset_id = f"LePetitPrince-EN-Sec{args.section}"
    else:  # narratives
        experiment_id = f"{args.model}_{model_variant}_{args.target}_{args.story}_{wrapper_tag}_{timestamp}"
        dataset_id = f"Narratives-{args.story}"

    config = DATASET_CONFIGS[args.dataset]

    print("=" * 60)
    print("Foundation Model Timeseries Benchmark")
    print("=" * 60)
    print(f"Dataset: {args.dataset}")
    print(f"Model: {args.model}")
    print(f"Variant: {model_variant}")
    print(f"Target: {args.target}")
    if args.dataset == "lepetitprince":
        print(f"Section: {args.section}")
        print(f"HRF Method: {args.hrf_method}")
    else:
        print(f"Story: {args.story}")
    print(f"Wrapper: {args.wrapper}")
    print(f"Experiment ID: {experiment_id}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    # Load data
    print(f"Loading {args.dataset} dataset...")
    X_list, y_list, subject_ids, affine = load_timeseries_data(
        dataset_name=args.dataset,
        target=args.target,
        hrf_method=args.hrf_method,
        section=args.section,
        story=args.story,
    )

    if len(X_list) == 0:
        print("ERROR: No valid subjects!")
        sys.exit(1)

    # Train/Val/Test split (60/20/20)
    from sklearn.model_selection import train_test_split

    indices = np.arange(len(X_list))
    train_idx, test_idx = train_test_split(indices, test_size=0.2, random_state=42)
    train_idx, val_idx = train_test_split(train_idx, test_size=0.25, random_state=42)

    X_train = [X_list[i] for i in train_idx]
    y_train = [y_list[i] for i in train_idx]
    X_val = [X_list[i] for i in val_idx]
    y_val = [y_list[i] for i in val_idx]
    X_test = [X_list[i] for i in test_idx]
    y_test = [y_list[i] for i in test_idx]
    ids_test = [subject_ids[i] for i in test_idx]

    print(f"\nTrain: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")

    # Get model config
    model_config = MODEL_CONFIGS[args.model].copy()
    output_len = y_list[0].shape[0]

    # Override model variant if specified
    if args.model_variant:
        model_config["model_name"] = args.model_variant

    # Get embed_dim dynamically from model variant
    embed_dim = get_embed_dim(args.model, model_config["model_name"])
    print(f"Model variant: {model_config['model_name']}, embed_dim: {embed_dim}")

    # Create encoder with dataset-specific paths
    dataset_config = DATASET_CONFIGS[args.dataset]
    print(f"\nCreating encoder: {args.model}...")
    encoder = create_encoder(
        model_name=args.model,
        model_config=model_config,
        data_dir=dataset_config["data_dir"],
        cache_dir=dataset_config["cache_dir"],
    )
    encoder._build_model()

    # Preprocess all data
    print("\nPreprocessing data...")
    ids_train = [subject_ids[i] for i in train_idx]
    ids_val = [subject_ids[i] for i in val_idx]

    def preprocess_subjects(X_list, ids, encoder, affine):
        X_prep = []
        for X_subj, subj_id in zip(X_list, ids):
            prep = encoder._preprocess_single(X_subj, subj_id, affine)
            X_prep.append(prep.squeeze(0))  # Remove batch dim
        return X_prep

    X_train = preprocess_subjects(X_train, ids_train, encoder, affine)
    X_val = preprocess_subjects(X_val, ids_val, encoder, affine)
    X_test = preprocess_subjects(X_test, ids_test, encoder, affine)
    print(f"Preprocessed shapes: train[0]={X_train[0].shape}")

    # Freeze encoder
    if TRAIN_CONFIG["freeze_encoder"]:
        for param in encoder._encoder.parameters():
            param.requires_grad = False
        print("Encoder weights frozen")

    # Create wrapper
    print(f"Creating wrapper: {args.wrapper} (d_model={embed_dim}, output_len={output_len})")
    wrapper = create_wrapper(
        args.wrapper,
        d_model=embed_dim,
        output_len=output_len,
        num_classes=1,
    )

    # Build combined model
    model = Seq2SeqModel(
        encoder=encoder._encoder,
        wrapper=wrapper,
        freeze_encoder=TRAIN_CONFIG["freeze_encoder"],
    )

    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Parameters: {trainable_params:,} trainable / {total_params:,} total")

    # Train
    print(f"\n--- Training ---")
    start_time = time.time()
    train_result = train_model(
        model=model,
        X_train=X_train,
        y_train=y_train,
        X_val=X_val,
        y_val=y_val,
        device=device,
    )
    train_time = time.time() - start_time

    # Evaluate
    print(f"\n--- Evaluating on Test Set ---")
    is_sparse = TARGET_INFO[args.target]["sparse"]
    test_metrics = evaluate_model(
        model=model,
        X_test=X_test,
        y_test=y_test,
        subject_ids=ids_test,
        device=device,
        is_sparse=is_sparse,
    )

    # Print summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"  Test correlation: {test_metrics['correlation']:.4f}")
    print(f"  Test MSE: {test_metrics['mse']:.4f}")
    print(f"  Training time: {train_time:.1f}s")

    # Save results
    eval_result = EvalResult(
        experiment_id=experiment_id,
        benchmark_id=f"BM-TIMESERIES-{args.target.upper()}-FM",
        model_id=args.model,
        metrics=test_metrics,
        dataset_id=dataset_id,
        metadata={
            "dataset": args.dataset,
            "wrapper": args.wrapper,
            "hrf_method": args.hrf_method if args.dataset == "lepetitprince" else "N/A",
            "story": args.story if args.dataset == "narratives" else "N/A",
            "train_time_seconds": train_time,
            "trainable_params": trainable_params,
            "total_params": total_params,
            "n_train": len(X_train),
            "n_val": len(X_val),
            "n_test": len(X_test),
        },
    )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    yaml_path = RESULTS_DIR / f"{experiment_id}.yaml"
    eval_result.to_yaml(yaml_path)
    print(f"\nResults saved to: {yaml_path}")


if __name__ == "__main__":
    main()
