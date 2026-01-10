"""Lazy loading voxel dataset for SwiFT/NeuroMamba training.

This dataset loads frame_*.pt files on-demand during training, following the
original SwiFT/NeuroMamba data loading pattern. This enables training on large
datasets without loading all data into memory at once.

Usage:
    >>> dataset = LazyVoxelDataset(
    ...     subject_dict={"sub-01": (0, 25.0), "sub-02": (1, 30.0)},  # {id: (sex, age)}
    ...     frames_dir="/path/to/frames",
    ...     sequence_length=20,
    ...     task_type="classification",
    ... )
    >>> dataloader = DataLoader(dataset, batch_size=4, shuffle=True)
    >>> for batch in dataloader:
    ...     fmri, target = batch["fmri"], batch["target"]
"""

import glob
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np

try:
    import torch
    from torch.utils.data import Dataset
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class LazyVoxelDataset(Dataset):
    """Lazy loading dataset for frame_*.pt files.

    Follows SwiFT/NeuroMamba data loading pattern:
    - __init__: Only stores metadata (paths, frame info, targets)
    - __getitem__: Loads required frames on-demand

    This enables training on large datasets (e.g., SONG with 182 NIfTIs)
    without OOM issues.

    Args:
        subject_dict: Dict mapping subject_id to target info.
            Format depends on task_type:
            - classification: {subject_id: (sex_label, age)} where sex_label is 0/1
            - regression: {subject_id: (sex_label, age)}
        frames_dir: Directory containing preprocessed frames.
            Structure: {frames_dir}/{subject_id}/frame_*.pt
        sequence_length: Number of frames per sample.
        stride_within_seq: Stride within sequence (default 1).
        stride_between_seq: Stride between sequences as fraction of sequence (default 1.0).
        task_type: "classification" (sex) or "regression" (age).
        target_key: Which target to use ("sex" or "age").
        train: If True, enable data augmentation and multiple samples per subject.
        contrastive: If True, return pairs for contrastive learning.
        input_scaling_method: How to scale input ("none", "minmax", "znorm").
        shuffle_time_sequence: If True, shuffle frames within sequence (augmentation).
        limit_samples: Limit number of samples per subject (for debugging).
    """

    def __init__(
        self,
        subject_dict: Dict[str, Tuple],
        frames_dir: Union[str, Path],
        sequence_length: int = 20,
        stride_within_seq: int = 1,
        stride_between_seq: float = 1.0,
        task_type: str = "classification",
        target_key: str = "sex",
        train: bool = True,
        contrastive: bool = False,
        input_scaling_method: str = "none",
        shuffle_time_sequence: bool = False,
        limit_samples: Optional[int] = None,
        num_train_segments: Optional[int] = None,
        multi_run: bool = True,  # NEW: Support per-run directories
    ):
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required. Install with: pip install torch")

        self.frames_dir = Path(frames_dir)
        self.sequence_length = sequence_length
        self.stride_within_seq = stride_within_seq
        self.stride_between_seq = stride_between_seq
        self.task_type = task_type
        self.target_key = target_key
        self.train = train
        self.contrastive = contrastive
        self.input_scaling_method = input_scaling_method
        self.shuffle_time_sequence = shuffle_time_sequence
        self.limit_samples = limit_samples
        self.num_train_segments = num_train_segments
        self.multi_run = multi_run

        # Compute sample duration and stride
        self.sample_duration = sequence_length * stride_within_seq
        self.stride = max(round(stride_between_seq * self.sample_duration), 1)

        # Build data tuples (metadata only, no actual data loading)
        self.data = self._set_data(subject_dict)

        # For regression tasks, store target values for potential normalization
        if train and task_type == "regression":
            self.target_values = np.array([tup[3] for tup in self.data]).reshape(-1, 1)

    def _set_data(self, subject_dict: Dict[str, Tuple]) -> List[Tuple]:
        """Build list of (idx, subject_id, subject_path, start_frame, target, sex) tuples.

        Only stores metadata - no data loading happens here.

        If multi_run=True, looks for run-* subdirectories under each subject.
        If multi_run=False, looks for frame_*.pt directly under subject directory.
        """
        data = []

        for i, subject_id in enumerate(subject_dict):
            subject_path = self.frames_dir / subject_id

            # Check if preprocessed
            if not subject_path.exists():
                print(f"Warning: {subject_id} not preprocessed, skipping")
                continue

            # Get target based on task
            target_info = subject_dict[subject_id]
            if isinstance(target_info, tuple):
                sex_label, age = target_info[0], target_info[1] if len(target_info) > 1 else None
            else:
                sex_label, age = target_info, None

            if self.target_key == "sex":
                target = sex_label
            elif self.target_key == "age":
                target = age if age is not None else 0.0
            else:
                target = target_info  # Use as-is for custom targets

            # Find frame directories (either run subdirs or subject dir itself)
            if self.multi_run:
                # Look for run-* subdirectories
                run_dirs = sorted(subject_path.glob("run-*"))
                if not run_dirs:
                    # Fallback to top-level frames
                    run_dirs = [subject_path]
            else:
                run_dirs = [subject_path]

            for run_path in run_dirs:
                # Get number of frames from global_stats or by counting files
                stats_file = run_path / "global_stats.pt"
                if stats_file.exists():
                    stats = torch.load(stats_file, weights_only=True)
                    num_frames = stats.get("num_frames", 0)
                else:
                    num_frames = len(list(run_path.glob("frame_*.pt")))

                if num_frames == 0:
                    continue

                # Generate samples (start frames)
                session_duration = num_frames - self.sample_duration + 1
                if session_duration <= 0:
                    continue

                # Limit segments if specified (for training efficiency)
                if self.train and self.num_train_segments is not None:
                    max_segments = min(self.num_train_segments, session_duration // self.stride)
                    session_duration = max_segments * self.stride

                # Generate start frames with stride
                start_frames = list(range(0, session_duration, self.stride))

                # Limit samples if specified
                if self.limit_samples is not None:
                    start_frames = start_frames[:self.limit_samples]

                for start_frame in start_frames:
                    data.append((
                        i,  # subject index
                        subject_id,
                        run_path,  # Use run_path instead of subject_path
                        start_frame,
                        target,
                        sex_label,
                        num_frames,
                    ))

        return data

    def __len__(self) -> int:
        return len(self.data)

    def load_sequence(
        self,
        subject_path: Path,
        start_frame: int,
        num_frames: int,
    ) -> torch.Tensor:
        """Load a sequence of frames from disk.

        Args:
            subject_path: Path to subject's frame directory.
            start_frame: Starting frame index.
            num_frames: Total number of frames available.

        Returns:
            Tensor of shape (1, D, H, W, T) where T = sequence_length.
        """
        frames = []

        if self.shuffle_time_sequence:
            # Random frames (augmentation)
            frame_indices = np.random.choice(
                num_frames,
                size=self.sequence_length,
                replace=False if num_frames >= self.sequence_length else True
            )
        else:
            # Sequential frames with stride
            frame_indices = range(
                start_frame,
                start_frame + self.sample_duration,
                self.stride_within_seq
            )

        for frame_idx in frame_indices:
            frame_path = subject_path / f"frame_{frame_idx}.pt"
            frame = torch.load(frame_path)  # (1, D, H, W)
            frames.append(frame)

        # Stack along time dimension: (1, D, H, W, T)
        sequence = torch.stack(frames, dim=-1)

        # Apply input scaling if needed
        if self.input_scaling_method != "none":
            sequence = self._scale_input(sequence, subject_path)

        return sequence

    def _scale_input(self, y: torch.Tensor, subject_path: Path) -> torch.Tensor:
        """Apply input scaling based on global stats."""
        stats_path = subject_path / "global_stats.pt"
        if not stats_path.exists():
            return y

        stats = torch.load(stats_path)

        if self.input_scaling_method == "minmax":
            y = y / stats["global_max"]
        elif self.input_scaling_method == "znorm":
            background = y == 0
            y = (y - stats["global_mean"]) / stats["global_std"]
            y[background] = y[~background].min() if (~background).any() else 0

        return y

    def __getitem__(self, index: int) -> Dict[str, Any]:
        """Get a single sample.

        Loads frames on-demand (lazy loading).

        Returns:
            Dict with:
            - fmri_sequence: Tensor (1, D, H, W, T)
            - subject_id: str
            - target: float or int
            - sex: int (0 or 1)
            - start_frame: int
        """
        _, subject_id, subject_path, start_frame, target, sex, num_frames = self.data[index]

        # Load sequence (THIS IS WHERE ACTUAL DATA LOADING HAPPENS)
        fmri_sequence = self.load_sequence(subject_path, start_frame, num_frames)

        # Ensure float32 for training
        fmri_sequence = fmri_sequence.float()

        return {
            "fmri_sequence": fmri_sequence,
            "subject_id": subject_id,
            "target": target,
            "sex": sex,
            "start_frame": start_frame,
        }


def collate_fn(batch: List[Dict]) -> Dict[str, Any]:
    """Custom collate function for DataLoader.

    Stacks fmri_sequence tensors and converts targets to tensors.
    """
    fmri_sequences = torch.stack([b["fmri_sequence"] for b in batch], dim=0)
    # fmri_sequences shape: (B, 1, D, H, W, T)

    targets = torch.tensor([b["target"] for b in batch], dtype=torch.float32)
    sex = torch.tensor([b["sex"] for b in batch], dtype=torch.long)

    return {
        "fmri_sequence": fmri_sequences,
        "target": targets,
        "sex": sex,
        "subject_ids": [b["subject_id"] for b in batch],
        "start_frames": [b["start_frame"] for b in batch],
    }


def create_lazy_dataloaders(
    subject_dict: Dict[str, Tuple],
    frames_dir: Union[str, Path],
    train_ids: List[str],
    val_ids: List[str],
    test_ids: Optional[List[str]] = None,
    sequence_length: int = 20,
    batch_size: int = 4,
    task_type: str = "classification",
    target_key: str = "sex",
    num_workers: int = 4,
    **kwargs,
) -> Tuple:
    """Create train/val/test DataLoaders with lazy loading.

    Args:
        subject_dict: Full subject dict {id: (sex, age)}.
        frames_dir: Directory with preprocessed frames.
        train_ids: List of training subject IDs.
        val_ids: List of validation subject IDs.
        test_ids: List of test subject IDs (optional).
        sequence_length: Frames per sample.
        batch_size: Batch size.
        task_type: "classification" or "regression".
        target_key: "sex" or "age".
        num_workers: DataLoader workers.
        **kwargs: Additional arguments for LazyVoxelDataset.

    Returns:
        (train_loader, val_loader, test_loader) or (train_loader, val_loader)
    """
    from torch.utils.data import DataLoader

    # Split subject_dict
    train_dict = {k: v for k, v in subject_dict.items() if k in train_ids}
    val_dict = {k: v for k, v in subject_dict.items() if k in val_ids}

    # Create datasets
    train_dataset = LazyVoxelDataset(
        subject_dict=train_dict,
        frames_dir=frames_dir,
        sequence_length=sequence_length,
        task_type=task_type,
        target_key=target_key,
        train=True,
        **kwargs,
    )

    val_dataset = LazyVoxelDataset(
        subject_dict=val_dict,
        frames_dir=frames_dir,
        sequence_length=sequence_length,
        task_type=task_type,
        target_key=target_key,
        train=False,
        **kwargs,
    )

    # Create DataLoaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        collate_fn=collate_fn,
        drop_last=True,
        pin_memory=True,
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        collate_fn=collate_fn,
        drop_last=False,
        pin_memory=True,
    )

    if test_ids is not None:
        test_dict = {k: v for k, v in subject_dict.items() if k in test_ids}
        test_dataset = LazyVoxelDataset(
            subject_dict=test_dict,
            frames_dir=frames_dir,
            sequence_length=sequence_length,
            task_type=task_type,
            target_key=target_key,
            train=False,
            **kwargs,
        )
        test_loader = DataLoader(
            test_dataset,
            batch_size=batch_size,
            shuffle=False,
            num_workers=num_workers,
            collate_fn=collate_fn,
            drop_last=False,
            pin_memory=True,
        )
        return train_loader, val_loader, test_loader

    return train_loader, val_loader
