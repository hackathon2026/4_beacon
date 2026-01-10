#!/usr/bin/env python
"""Test timeseries prediction (f0) with NeuroMamba + CrossAttentionDecoder.

This script predicts fundamental frequency (f0) timeseries from fMRI using:
- Encoder: NeuroMamba (pretrained)
- Decoder: CrossAttentionDecoder (learnable queries → cross-attention)

Preprocessing follows standard encoding model practices:
- Lanczos downsampling from 100Hz to TR resolution
- FIR delays (2, 4, 6, 8s) or HRF convolution for BOLD delay correction
- Log transform and z-score normalization for F0

References:
- VEM Tutorial (MIT Press, 2025): doi.org/10.1162/imag_a_00575
- Scientific Data (2023): doi.org/10.1038/s41597-023-02437-z

Dataset: LePetitPrince EN
- fMRI: 9 runs per subject, ~265-368 TRs each, TR=2s
- Prosody: 100Hz f0, intensity, aligned to audio sections 1-9

Usage:
    python scripts/test_timeseries_f0.py
    python scripts/test_timeseries_f0.py --method hrf --epochs 30
"""

import argparse
import sys
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from sklearn.model_selection import train_test_split
from scipy.stats import pearsonr

sys.path.insert(0, str(Path(__file__).parent.parent))

from beacon.models.wrappers.cross_attention import CrossAttentionDecoder
from beacon.preprocessing.prosody import ProsodyPreprocessor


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

# Section to run mapping for EN subjects
# EN subjects have runs 15-23, corresponding to sections 1-9
SECTION_TO_RUN = {i: i + 14 for i in range(1, 10)}  # {1: 15, 2: 16, ..., 9: 23}


class TimeseriesF0Dataset(Dataset):
    """Dataset for f0 timeseries prediction from fMRI.

    Uses standard encoding model preprocessing:
    - Lanczos downsampling for high-quality resampling
    - FIR delays or HRF convolution for BOLD delay correction

    Each sample is one run from one subject:
    - Input: preprocessed fMRI frames
    - Target: f0 timeseries with FIR delays (T, n_delays)
    """

    def __init__(
        self,
        subject_ids: List[str],
        frames_dir: str,
        prosody_path: str,
        method: str = "fir",
        fir_delays: List[int] = [1, 2, 3, 4],
        tr: float = 2.0,
        max_trs: int = 300,
        language: str = "EN",
        train: bool = True,
    ):
        """Initialize dataset.

        Args:
            subject_ids: List of subject IDs to include
            frames_dir: Path to preprocessed frame cache
            prosody_path: Path to prosody CSV file
            method: Preprocessing method ("fir" or "hrf")
            fir_delays: FIR delay values in TRs (e.g., [1,2,3,4] = 2,4,6,8s)
            tr: Repetition time in seconds
            max_trs: Maximum number of TRs per sample
            language: Language code (EN, CN, FR)
            train: Whether this is training set
        """
        self.subject_ids = subject_ids
        self.frames_dir = Path(frames_dir)
        self.method = method
        self.fir_delays = fir_delays
        self.tr = tr
        self.max_trs = max_trs
        self.language = language
        self.train = train

        # Initialize preprocessor
        self.preprocessor = ProsodyPreprocessor(
            tr=tr,
            method=method,
            fir_delays=fir_delays,
            normalize=True,
            handle_unvoiced="interpolate",
            input_sr=100,
        )

        # Load prosody data
        print(f"Loading prosody data from {prosody_path}...")
        self.prosody_df = pd.read_csv(prosody_path)

        # Precompute prosody for each section
        self.section_prosody = self._precompute_section_prosody()

        # Build sample list: (subject_id, section, run_number, n_frames)
        self.samples = self._build_sample_list()
        print(f"Built {len(self.samples)} samples from {len(subject_ids)} subjects")
        print(f"Preprocessing method: {method}")
        if method == "fir":
            print(f"FIR delays: {fir_delays} TRs = {[d*tr for d in fir_delays]}s")

    def _precompute_section_prosody(self) -> Dict[int, Tuple[np.ndarray, int]]:
        """Precompute raw prosody data for each section.

        Returns:
            Dict mapping section to (f0_100hz, duration_samples)
        """
        section_data = {}

        for section in sorted(self.prosody_df['section'].unique()):
            sect_df = self.prosody_df[self.prosody_df['section'] == section].copy()
            sect_df = sect_df.sort_values('time')

            f0_100hz = sect_df['f0'].values.astype(np.float32)
            section_data[section] = f0_100hz

        return section_data

    def _build_sample_list(self) -> List[Tuple[str, int, int, int]]:
        """Build list of (subject_id, section, run_number, n_frames) tuples."""
        samples = []

        for subject_id in self.subject_ids:
            subject_frames_dir = self.frames_dir / subject_id
            if not subject_frames_dir.exists():
                continue

            for section, run_num in SECTION_TO_RUN.items():
                # New structure: {subject_id}/run-{run_num}/frame_*.pt
                run_dir = subject_frames_dir / f"run-{run_num}"
                if not run_dir.exists():
                    continue

                # Count frames
                run_frames = sorted(run_dir.glob("frame_*.pt"))
                n_frames = len(run_frames)

                if n_frames > 0 and section in self.section_prosody:
                    samples.append((subject_id, section, run_num, n_frames))

        return samples

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        subject_id, section, run_num, n_frames = self.samples[idx]

        # Limit to max_trs
        n_trs = min(n_frames, self.max_trs)

        # Load frames for this run
        # New structure: {subject_id}/run-{run_num}/frame_*.pt
        run_dir = self.frames_dir / subject_id / f"run-{run_num}"
        run_frames = sorted(run_dir.glob("frame_*.pt"))[:n_trs]

        # Stack frames: (T, 1, 96, 96, 96) -> (96, 96, 96, T)
        frames = []
        for frame_path in run_frames:
            frame = torch.load(frame_path).numpy()  # (1, 96, 96, 96)
            frames.append(frame.squeeze(0))  # (96, 96, 96)

        fmri = np.stack(frames, axis=-1)  # (96, 96, 96, T)

        # Get prosody for this section and preprocess
        f0_100hz = self.section_prosody[section]
        f0_processed = self.preprocessor.process_f0(f0_100hz, n_trs, log_transform=True)
        # Shape: (n_trs, n_delays) for FIR, (n_trs,) for HRF

        # Convert to tensors
        fmri_tensor = torch.from_numpy(fmri).float()

        if f0_processed.ndim == 1:
            f0_tensor = torch.from_numpy(f0_processed).float().unsqueeze(-1)  # (T, 1)
        else:
            f0_tensor = torch.from_numpy(f0_processed).float()  # (T, n_delays)

        return {
            "fmri": fmri_tensor,  # (96, 96, 96, T)
            "target": f0_tensor,  # (T, n_delays) or (T, 1)
            "subject_id": subject_id,
            "section": section,
            "n_trs": n_trs,
        }


def collate_timeseries_fn(batch: List[Dict]) -> Dict[str, torch.Tensor]:
    """Collate function that handles variable-length sequences."""
    max_len = max(item["n_trs"] for item in batch)
    n_features = batch[0]["target"].shape[-1]

    fmri_list = []
    target_list = []
    masks = []

    for item in batch:
        fmri = item["fmri"]  # (96, 96, 96, T)
        target = item["target"]  # (T, n_features)
        n_trs = item["n_trs"]

        # Pad to max_len
        if n_trs < max_len:
            pad_size = max_len - n_trs
            fmri = torch.nn.functional.pad(fmri, (0, pad_size))
            target = torch.nn.functional.pad(target, (0, 0, 0, pad_size))

        fmri_list.append(fmri)
        target_list.append(target)

        # Create mask (1 for valid, 0 for padding)
        mask = torch.zeros(max_len)
        mask[:n_trs] = 1
        masks.append(mask)

    return {
        "fmri": torch.stack(fmri_list),  # (B, 96, 96, 96, T)
        "target": torch.stack(target_list),  # (B, T, n_features)
        "mask": torch.stack(masks),  # (B, T)
        "subject_ids": [item["subject_id"] for item in batch],
        "sections": [item["section"] for item in batch],
    }


def build_encoder(
    checkpoint_path: str,
    checkpoint_variant: str = "5M_E256",
    device: str = "cuda",
):
    """Build NeuroMamba encoder with pretrained weights."""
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

    return encoder, embed_dim


class TimeseriesModel(nn.Module):
    """NeuroMamba encoder + CrossAttentionDecoder for timeseries prediction."""

    def __init__(
        self,
        encoder: nn.Module,
        d_model: int,
        output_len: int,
        num_classes: int = 1,
        decoder_layers: int = 2,
        decoder_heads: int = 8,
        dropout: float = 0.1,
    ):
        super().__init__()
        self.encoder = encoder
        self.output_len = output_len
        self.num_classes = num_classes

        self.decoder = CrossAttentionDecoder(
            d_model=d_model,
            output_len=output_len,
            num_classes=num_classes,
            num_heads=decoder_heads,
            num_layers=decoder_layers,
            dropout=dropout,
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: (B, 96, 96, 96, T) fMRI input

        Returns:
            (B, output_len, num_classes) predictions
        """
        # Encoder: (B, 96, 96, 96, T) -> (B, D, T')
        encoder_out = self.encoder(x)
        encoder_out = encoder_out.transpose(1, 2)  # (B, T', D)

        # Decoder: (B, T', D) -> (B, output_len, num_classes)
        output = self.decoder(encoder_out)

        return output


def masked_mse_loss(pred: torch.Tensor, target: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """MSE loss with mask for variable-length sequences.

    For FIR method, we predict all delay channels and compute loss on each.
    """
    # pred: (B, T, C), target: (B, T, C), mask: (B, T)
    B, T, C = pred.shape

    # Expand mask to match feature dimension
    mask_expanded = mask.unsqueeze(-1).expand_as(pred)  # (B, T, C)

    # Compute masked MSE
    diff = (pred - target) ** 2
    masked_diff = diff * mask_expanded

    # Average over valid positions
    n_valid = mask_expanded.sum()
    if n_valid > 0:
        return masked_diff.sum() / n_valid
    else:
        return torch.tensor(0.0, device=pred.device)


def compute_correlation(pred: np.ndarray, target: np.ndarray, mask: np.ndarray) -> float:
    """Compute Pearson correlation for valid positions.

    For FIR with multiple delays, we average correlation across delays.
    """
    if pred.ndim == 1:
        pred = pred[:, None]
        target = target[:, None]

    correlations = []
    for c in range(pred.shape[-1]):
        pred_c = pred[..., c].flatten()
        target_c = target[..., c].flatten()
        mask_flat = mask.flatten().astype(bool)

        pred_valid = pred_c[mask_flat]
        target_valid = target_c[mask_flat]

        if len(pred_valid) < 2 or np.std(pred_valid) < 1e-8 or np.std(target_valid) < 1e-8:
            continue

        r, _ = pearsonr(pred_valid, target_valid)
        if not np.isnan(r):
            correlations.append(r)

    return np.mean(correlations) if correlations else 0.0


def train_epoch(model, dataloader, optimizer, device, grad_clip=None):
    """Train one epoch."""
    model.train()

    total_loss = 0
    n_batches = 0

    for batch in dataloader:
        fmri = batch["fmri"].to(device)
        target = batch["target"].to(device)
        mask = batch["mask"].to(device)

        optimizer.zero_grad()

        # Forward
        output = model(fmri)  # (B, output_len, num_classes)

        # Interpolate target to match output length if needed
        output_len = output.size(1)
        target_len = target.size(1)

        if output_len != target_len:
            # Interpolate target: (B, T, C) -> (B, output_len, C)
            target_interp = torch.nn.functional.interpolate(
                target.permute(0, 2, 1),  # (B, C, T)
                size=output_len,
                mode='linear',
                align_corners=True
            ).permute(0, 2, 1)  # (B, output_len, C)

            mask_interp = torch.nn.functional.interpolate(
                mask.unsqueeze(1),  # (B, 1, T)
                size=output_len,
                mode='nearest'
            ).squeeze(1)  # (B, output_len)
        else:
            target_interp = target
            mask_interp = mask

        loss = masked_mse_loss(output, target_interp, mask_interp)
        loss.backward()

        if grad_clip is not None:
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=grad_clip)

        optimizer.step()

        total_loss += loss.item()
        n_batches += 1

    return total_loss / max(n_batches, 1)


def evaluate(model, dataloader, device) -> Tuple[float, float]:
    """Evaluate model, return (loss, correlation)."""
    model.eval()

    total_loss = 0
    all_preds = []
    all_targets = []
    all_masks = []
    n_batches = 0

    with torch.no_grad():
        for batch in dataloader:
            fmri = batch["fmri"].to(device)
            target = batch["target"].to(device)
            mask = batch["mask"].to(device)

            output = model(fmri)

            output_len = output.size(1)
            target_len = target.size(1)

            if output_len != target_len:
                target_interp = torch.nn.functional.interpolate(
                    target.permute(0, 2, 1),
                    size=output_len,
                    mode='linear',
                    align_corners=True
                ).permute(0, 2, 1)

                mask_interp = torch.nn.functional.interpolate(
                    mask.unsqueeze(1),
                    size=output_len,
                    mode='nearest'
                ).squeeze(1)
            else:
                target_interp = target
                mask_interp = mask

            loss = masked_mse_loss(output, target_interp, mask_interp)
            total_loss += loss.item()

            all_preds.append(output.cpu().numpy())
            all_targets.append(target_interp.cpu().numpy())
            all_masks.append(mask_interp.cpu().numpy())
            n_batches += 1

    # Compute overall correlation
    preds = np.concatenate(all_preds, axis=0)
    targets = np.concatenate(all_targets, axis=0)
    masks = np.concatenate(all_masks, axis=0)

    # Expand masks for all samples
    corr = compute_correlation(
        preds.reshape(-1, preds.shape[-1]),
        targets.reshape(-1, targets.shape[-1]),
        masks.flatten()
    )

    return total_loss / max(n_batches, 1), corr


def get_subject_list(frames_dir: str, language: str = "EN") -> List[str]:
    """Get list of available subjects."""
    frames_path = Path(frames_dir)
    subjects = []

    for d in frames_path.iterdir():
        if d.is_dir() and d.name.startswith(f"sub-{language}"):
            subjects.append(d.name)

    return sorted(subjects)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--weight-decay", type=float, default=0.01)
    parser.add_argument("--grad-clip", type=float, default=1.0)
    parser.add_argument("--method", type=str, default="fir", choices=["fir", "hrf"],
                       help="Preprocessing method: FIR delays or HRF convolution")
    parser.add_argument("--fir-delays", type=str, default="1,2,3,4",
                       help="FIR delays in TRs (comma-separated)")
    parser.add_argument("--decoder-layers", type=int, default=2)
    parser.add_argument("--decoder-heads", type=int, default=8)
    parser.add_argument("--dropout", type=float, default=0.1)
    parser.add_argument("--output-len", type=int, default=150,
                       help="Fixed output length for decoder")
    parser.add_argument("--max-trs", type=int, default=300,
                       help="Maximum TRs per sample")
    parser.add_argument("--freeze-encoder", action="store_true",
                       help="Freeze encoder weights (linear probe)")
    parser.add_argument("--checkpoint-variant", default="5M_E256",
                       choices=list(CHECKPOINTS.keys()))
    parser.add_argument("--language", default="EN")
    args = parser.parse_args()

    # Parse FIR delays
    fir_delays = [int(x) for x in args.fir_delays.split(",")]

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")
    print(f"\n{'='*60}")
    print(f"F0 Timeseries Prediction with CrossAttentionDecoder")
    print(f"{'='*60}")
    print(f"  Method: {args.method.upper()}")
    if args.method == "fir":
        print(f"  FIR delays: {fir_delays} TRs = {[d*2 for d in fir_delays]}s")
        n_output_features = len(fir_delays)
    else:
        print(f"  HRF convolution (canonical double-gamma)")
        n_output_features = 1
    print(f"  Output features: {n_output_features}")
    print(f"  Epochs: {args.epochs}")
    print(f"  Batch size: {args.batch_size}")
    print(f"  Learning rate: {args.lr}")
    print(f"  Decoder: {args.decoder_layers} layers, {args.decoder_heads} heads")
    print(f"  Output length: {args.output_len}")
    print(f"  Freeze encoder: {args.freeze_encoder}")
    print(f"{'='*60}")

    # Paths
    data_dir = "/storage/connectome/kimbo/ds003643"
    # Use multirun frame cache (subject/run-XX/frame_*.pt structure)
    frames_dir = f"{data_dir}/derivatives/.beacon_cache/frames/lepetitprince"
    prosody_path = f"{data_dir}/annotation/{args.language}/lpp{args.language}_prosody.csv"

    # Check for multirun structure, fall back to legacy if needed
    test_subject = "sub-EN057"
    test_run_dir = Path(frames_dir) / test_subject / "run-15"
    if not test_run_dir.exists():
        print(f"WARNING: Multirun cache not found at {test_run_dir}")
        print("Run: python scripts/preprocess_lepetitprince_multirun.py")
        print("Or: sbatch scripts/jobs/preprocess_lpp_multirun.sh")

    # Check paths
    if not Path(frames_dir).exists():
        print(f"ERROR: Frame cache not found at {frames_dir}")
        sys.exit(1)

    if not Path(prosody_path).exists():
        print(f"ERROR: Prosody file not found at {prosody_path}")
        sys.exit(1)

    # Get subjects
    subjects = get_subject_list(frames_dir, args.language)
    print(f"\nFound {len(subjects)} subjects")

    if len(subjects) < 4:
        print("ERROR: Need at least 4 subjects")
        sys.exit(1)

    # Split
    train_subjects, test_subjects = train_test_split(subjects, test_size=0.2, random_state=42)
    print(f"Train subjects: {len(train_subjects)}, Test subjects: {len(test_subjects)}")

    # Create datasets
    print("\nCreating datasets...")
    train_dataset = TimeseriesF0Dataset(
        subject_ids=train_subjects,
        frames_dir=frames_dir,
        prosody_path=prosody_path,
        method=args.method,
        fir_delays=fir_delays,
        max_trs=args.max_trs,
        language=args.language,
        train=True,
    )

    test_dataset = TimeseriesF0Dataset(
        subject_ids=test_subjects,
        frames_dir=frames_dir,
        prosody_path=prosody_path,
        method=args.method,
        fir_delays=fir_delays,
        max_trs=args.max_trs,
        language=args.language,
        train=False,
    )

    print(f"Train samples: {len(train_dataset)}")
    print(f"Test samples: {len(test_dataset)}")

    if len(train_dataset) == 0 or len(test_dataset) == 0:
        print("ERROR: No samples found. Check frame cache and prosody data.")
        sys.exit(1)

    # Dataloaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=2,
        collate_fn=collate_timeseries_fn,
        pin_memory=True,
    )

    test_loader = DataLoader(
        test_dataset,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=2,
        collate_fn=collate_timeseries_fn,
        pin_memory=True,
    )

    # Build model
    print("\nBuilding model...")
    checkpoint_path = CHECKPOINTS[args.checkpoint_variant]
    encoder, embed_dim = build_encoder(
        checkpoint_path=checkpoint_path,
        checkpoint_variant=args.checkpoint_variant,
        device=device,
    )

    model = TimeseriesModel(
        encoder=encoder,
        d_model=embed_dim,
        output_len=args.output_len,
        num_classes=n_output_features,
        decoder_layers=args.decoder_layers,
        decoder_heads=args.decoder_heads,
        dropout=args.dropout,
    ).to(device)

    # Freeze encoder if requested
    if args.freeze_encoder:
        for param in encoder.parameters():
            param.requires_grad = False
        print("Encoder frozen (linear probe mode)")

    # Count parameters
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"Total params: {total_params:,}")
    print(f"Trainable params: {trainable_params:,}")

    # Optimizer
    optimizer = torch.optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=args.lr,
        weight_decay=args.weight_decay,
    )

    # Training loop
    best_corr = -1.0
    start_time = time.time()

    print(f"\n{'='*60}")
    print("Training")
    print(f"{'='*60}")

    for epoch in range(args.epochs):
        epoch_start = time.time()

        train_loss = train_epoch(
            model, train_loader, optimizer, device,
            grad_clip=args.grad_clip,
        )

        test_loss, test_corr = evaluate(model, test_loader, device)

        epoch_time = time.time() - epoch_start

        print(f"Epoch {epoch+1}/{args.epochs} ({epoch_time:.1f}s) | "
              f"train_loss={train_loss:.4f} | "
              f"test_loss={test_loss:.4f}, test_corr={test_corr:.4f}")

        if test_corr > best_corr:
            best_corr = test_corr

    # Summary
    total_time = time.time() - start_time

    print(f"\n{'='*60}")
    print(f"Training Complete!")
    print(f"{'='*60}")
    print(f"Method: {args.method.upper()}")
    if args.method == "fir":
        print(f"FIR delays: {fir_delays} TRs = {[d*2 for d in fir_delays]}s")
    print(f"Total time: {total_time:.1f}s ({total_time/60:.1f} min)")
    print(f"Best test correlation: {best_corr:.4f}")

    if torch.cuda.is_available():
        peak_mem = torch.cuda.max_memory_allocated() / 1e9
        print(f"GPU peak memory: {peak_mem:.2f} GB")


if __name__ == "__main__":
    main()
