#!/usr/bin/env python
"""Preprocess Emo-FilM dataset for BrainJEPA.

This script extracts ROI timeseries from Emo-FilM fMRI data and saves them
in the format expected by BrainJEPA (Schaefer400 + Tian50 = 450 ROIs).

Output format:
- emofilm450_{split}_x.pt: torch tensor of shape (N, 450, T)
- emofilm450_{split}_y.pt: torch tensor of labels

Usage:
    python scripts/preprocess_emofilm_for_brainjepa.py --task sex --output-dir /path/to/output
    python scripts/preprocess_emofilm_for_brainjepa.py --task age --output-dir /path/to/output
"""

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import torch
from sklearn.model_selection import train_test_split
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent.parent))


def parse_args():
    parser = argparse.ArgumentParser(description="Preprocess Emo-FilM for BrainJEPA")
    parser.add_argument(
        "--task",
        type=str,
        default="sex",
        choices=["sex", "age"],
        help="Task type (sex or age)",
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default="/storage/bigdata/Emo-FilM/brain_data",
        help="Path to Emo-FilM brain_data directory",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="/scratch/connectome/kimbo/beacon-benchmark/data/processed/emofilm",
        help="Output directory for .pt files",
    )
    parser.add_argument(
        "--films",
        type=str,
        nargs="+",
        default=["AfterTheRain"],  # Start with one short film
        help="Films to include (default: AfterTheRain)",
    )
    parser.add_argument(
        "--all-films",
        action="store_true",
        help="Use all 14 films (overrides --films)",
    )
    parser.add_argument(
        "--test-size",
        type=float,
        default=0.2,
        help="Test set proportion",
    )
    parser.add_argument(
        "--val-size",
        type=float,
        default=0.1,
        help="Validation set proportion (from training data)",
    )
    parser.add_argument(
        "--random-state",
        type=int,
        default=42,
        help="Random seed for reproducibility",
    )
    parser.add_argument(
        "--seq-length",
        type=int,
        default=None,
        help="Pad/truncate sequences to this length (default: keep original)",
    )
    parser.add_argument(
        "--use-mean",
        action="store_true",
        help="Use temporal mean instead of full timeseries (for scalar tasks)",
    )
    return parser.parse_args()


def load_emofilm_raw(
    data_dir: str,
    films: List[str],
    task: str = "sex",
) -> Tuple[List[np.ndarray], np.ndarray, List[str], List[str]]:
    """Load raw Emo-FilM fMRI data.

    Returns:
        X_raw: List of fMRI arrays, each (T, X, Y, Z)
        y: Labels array
        subject_ids: List of subject IDs
        film_names: List of film names for each sample
    """
    from beacon.datasets import EmoFilMDataset

    print(f"Loading Emo-FilM dataset from {data_dir}...")
    print(f"  Films: {films}")

    # Use expand_films=True to get separate samples for each film
    ds = EmoFilMDataset(
        data_dir=data_dir,
        films=films,
        expand_films=True,
    )

    print(f"  Total samples: {len(ds)}")

    X_raw = []
    y_values = []
    subject_ids = []
    film_names = []

    for i in tqdm(range(len(ds)), desc="Loading fMRI"):
        fmri, meta = ds[i]
        subj_id = meta["subject_id"]
        sex = meta.get("sex")
        age = meta.get("age")
        film = meta.get("film")

        # Skip if missing required data
        if task == "sex" and sex is None:
            continue
        if task == "age" and age is None:
            continue

        X_raw.append(fmri)  # (T, X, Y, Z)
        subject_ids.append(subj_id)
        film_names.append(film)

        if task == "sex":
            y_values.append(1 if sex == "F" else 0)
        elif task == "age":
            y_values.append(float(age))

    y = np.array(y_values)

    print(f"  Loaded {len(X_raw)} samples")
    if task == "sex":
        print(f"  Sex distribution: M={np.sum(y==0)}, F={np.sum(y==1)}")
    else:
        print(f"  Age range: {y.min():.1f} - {y.max():.1f}")

    return X_raw, y, subject_ids, film_names


def extract_rois(
    X_raw: List[np.ndarray],
    subject_ids: List[str],
    film_names: List[str],
    cache_dir: Optional[str] = None,
    seq_length: Optional[int] = None,
    use_mean: bool = False,
) -> np.ndarray:
    """Extract ROI timeseries from raw fMRI data.

    Args:
        X_raw: List of fMRI arrays, each (T, X, Y, Z)
        subject_ids: Subject IDs for caching
        film_names: Film names for caching
        cache_dir: Directory to cache ROI extractions
        seq_length: Pad/truncate to this length
        use_mean: If True, return temporal mean instead of timeseries

    Returns:
        X_roi: Array of shape (N, 450, T) or (N, 450) if use_mean=True
    """
    from beacon.preprocessing import ROIExtractor
    import nibabel as nib

    # Get affine from first sample
    data_dir = Path("/storage/bigdata/Emo-FilM/brain_data")
    func_dir = data_dir / "derivatives" / "preprocessing" / "sub-S01" / "ses-1" / "func"
    nii_files = list(func_dir.glob("*_space-MNI*_bold.nii.gz"))
    affine = nib.load(nii_files[0]).affine

    # Initialize ROI extractor
    extractor = ROIExtractor(
        n_cortical_rois=400,
        n_subcortical_rois=50,
        normalize=True,
        normalization_method="robust",
        roi_cache_dir=cache_dir,
    )

    X_roi_list = []

    for i, (fmri, subj_id, film) in enumerate(
        tqdm(zip(X_raw, subject_ids, film_names), total=len(X_raw), desc="Extracting ROIs")
    ):
        # Create unique cache key
        cache_key = f"{subj_id}_{film}"

        # fMRI is (T, X, Y, Z), ROIExtractor expects (X, Y, Z, T)
        fmri_xyzt = fmri.transpose(1, 2, 3, 0)  # (X, Y, Z, T)

        # Extract ROIs: output is (1, 450, T)
        roi_ts = extractor.transform(fmri_xyzt, affine=affine, subject_id=cache_key)
        roi_ts = roi_ts.squeeze(0)  # (450, T)

        if use_mean:
            # Temporal mean for scalar tasks
            roi_ts = roi_ts.mean(axis=1)  # (450,)
        elif seq_length is not None:
            # Pad/truncate to fixed length
            current_len = roi_ts.shape[1]
            if current_len < seq_length:
                # Pad with zeros
                padding = np.zeros((450, seq_length - current_len))
                roi_ts = np.concatenate([roi_ts, padding], axis=1)
            elif current_len > seq_length:
                # Truncate
                roi_ts = roi_ts[:, :seq_length]

        X_roi_list.append(roi_ts)

    # Stack all samples
    X_roi = np.stack(X_roi_list)  # (N, 450, T) or (N, 450)

    return X_roi


def split_data(
    X: np.ndarray,
    y: np.ndarray,
    subject_ids: List[str],
    test_size: float = 0.2,
    val_size: float = 0.1,
    random_state: int = 42,
    task: str = "sex",
) -> Dict[str, Tuple[np.ndarray, np.ndarray]]:
    """Split data into train/val/test sets.

    Important: Split by SUBJECT to avoid data leakage (same subject may have multiple films).
    """
    # Get unique subjects
    unique_subjects = list(set(subject_ids))
    subject_to_idx = {s: [] for s in unique_subjects}
    for i, s in enumerate(subject_ids):
        subject_to_idx[s].append(i)

    # Create subject-level labels (use first sample for each subject)
    subject_y = np.array([y[subject_to_idx[s][0]] for s in unique_subjects])

    # Split subjects
    stratify = subject_y if task == "sex" else None

    train_subjects, test_subjects = train_test_split(
        unique_subjects,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify,
    )

    # Further split train into train/val
    train_subject_y = np.array([y[subject_to_idx[s][0]] for s in train_subjects])
    stratify_val = train_subject_y if task == "sex" else None

    train_subjects, val_subjects = train_test_split(
        train_subjects,
        test_size=val_size / (1 - test_size),  # Adjust for previous split
        random_state=random_state,
        stratify=stratify_val,
    )

    # Collect indices for each split
    def get_indices(subjects):
        indices = []
        for s in subjects:
            indices.extend(subject_to_idx[s])
        return indices

    train_idx = get_indices(train_subjects)
    val_idx = get_indices(val_subjects)
    test_idx = get_indices(test_subjects)

    print(f"\nData split by subject:")
    print(f"  Train: {len(train_subjects)} subjects, {len(train_idx)} samples")
    print(f"  Val: {len(val_subjects)} subjects, {len(val_idx)} samples")
    print(f"  Test: {len(test_subjects)} subjects, {len(test_idx)} samples")

    return {
        "train": (X[train_idx], y[train_idx]),
        "valid": (X[val_idx], y[val_idx]),
        "test": (X[test_idx], y[test_idx]),
    }


def save_pt_files(
    splits: Dict[str, Tuple[np.ndarray, np.ndarray]],
    output_dir: str,
    task: str,
):
    """Save splits as .pt files."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    for split_name, (X, y) in splits.items():
        x_file = output_path / f"emofilm450_{split_name}_x.pt"
        y_file = output_path / f"emofilm450_{split_name}_y.pt"

        # Convert to torch tensors
        X_tensor = torch.from_numpy(X).float()

        if task == "sex":
            y_tensor = torch.from_numpy(y).long()
        else:
            y_tensor = torch.from_numpy(y).float()

        torch.save(X_tensor, x_file)
        torch.save(y_tensor, y_file)

        print(f"Saved {split_name}: X={X_tensor.shape}, y={y_tensor.shape}")
        print(f"  → {x_file}")
        print(f"  → {y_file}")


def main():
    args = parse_args()

    # Determine films to use
    if args.all_films:
        from beacon.datasets.emofilm import ALL_FILMS
        films = ALL_FILMS
    else:
        films = args.films

    print("=" * 60)
    print(f"Emo-FilM Preprocessing for BrainJEPA")
    print("=" * 60)
    print(f"Task: {args.task}")
    print(f"Films: {films}")
    print(f"Output: {args.output_dir}")
    print("=" * 60)

    # Step 1: Load raw fMRI data
    X_raw, y, subject_ids, film_names = load_emofilm_raw(
        data_dir=args.data_dir,
        films=films,
        task=args.task,
    )

    # Step 2: Extract ROIs
    cache_dir = Path(args.output_dir) / "roi_cache"
    X_roi = extract_rois(
        X_raw,
        subject_ids,
        film_names,
        cache_dir=str(cache_dir),
        seq_length=args.seq_length,
        use_mean=args.use_mean,
    )

    print(f"\nROI data shape: {X_roi.shape}")

    # Free memory
    del X_raw

    # Step 3: Split data
    splits = split_data(
        X_roi,
        y,
        subject_ids,
        test_size=args.test_size,
        val_size=args.val_size,
        random_state=args.random_state,
        task=args.task,
    )

    # Step 4: Save .pt files
    save_pt_files(splits, args.output_dir, args.task)

    print("\n" + "=" * 60)
    print("Preprocessing complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
