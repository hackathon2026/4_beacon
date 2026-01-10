#!/usr/bin/env python
"""Parallel preprocessing for LePetitPrince multi-run dataset.

Uses multiprocessing to speed up preprocessing significantly.

Usage:
    python scripts/preprocess_lpp_parallel.py --workers 16
    python scripts/preprocess_lpp_parallel.py --workers 16 --overwrite
"""

import argparse
import sys
import time
from pathlib import Path
from multiprocessing import Pool, cpu_count
from functools import partial

import nibabel as nib
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

from beacon.preprocessing.voxel import VoxelResampler


# Global constants
DATA_DIR = Path("/storage/connectome/kimbo/ds003643")
DERIVATIVES_DIR = DATA_DIR / "derivatives"
OUTPUT_BASE = DERIVATIVES_DIR / ".beacon_cache" / "frames" / "lepetitprince"
TARGET_SHAPE = (96, 96, 96)


def get_all_runs():
    """Get list of all (subject_id, run_id, nifti_path) tuples."""
    # Support multiple space templates
    patterns = [
        "sub-*/func/*_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz",
        "sub-*/func/*_space-MNIColin27_desc-preproc_bold.nii.gz",
    ]

    runs = []
    for pattern in patterns:
        for nifti_path in sorted(DERIVATIVES_DIR.glob(pattern)):
            # Extract subject and run from filename
            # e.g., sub-EN057_task-lpp_run-15_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz
            fname = nifti_path.name
            parts = fname.split("_")
            subject_id = parts[0]  # sub-EN057

            run_part = [p for p in parts if p.startswith("run-")]
            if run_part:
                run_id = run_part[0]  # run-15
            else:
                run_id = "run-01"

            runs.append((subject_id, run_id, str(nifti_path)))

    return runs


def process_single_run(args, overwrite=False):
    """Process a single run. Designed for multiprocessing."""
    subject_id, run_id, nifti_path = args

    output_dir = OUTPUT_BASE / subject_id / run_id
    stats_file = output_dir / "global_stats.pt"

    # Skip if already processed
    if not overwrite and stats_file.exists():
        return {"subject_id": subject_id, "run_id": run_id, "skipped": True}

    try:
        # Load NIfTI
        img = nib.load(nifti_path)
        data = img.get_fdata().astype(np.float32)  # (X, Y, Z, T)
        affine = img.affine

        if data.ndim != 4:
            return {"subject_id": subject_id, "run_id": run_id, "error": f"Expected 4D, got {data.ndim}D"}

        num_frames = data.shape[3]

        # Create output directory
        output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize resampler (per-process to avoid pickling issues)
        resampler = VoxelResampler(
            target_shape=TARGET_SHAPE,
            normalization_method="swift_znorm",
            background_mode="zeroback",
            use_center_padding=True,
            cache_dir=None,
        )

        # Process each frame
        all_frames = []
        for t in range(num_frames):
            frame_3d = data[:, :, :, t]

            # Resample to target shape
            resampled = resampler._resample_volume(frame_3d, affine)  # (96, 96, 96)
            all_frames.append(resampled)

        # Stack and compute global stats
        all_frames = np.stack(all_frames, axis=0)  # (T, 96, 96, 96)

        # Compute stats on non-background voxels
        non_zero_mask = all_frames != 0
        if non_zero_mask.any():
            global_mean = float(all_frames[non_zero_mask].mean())
            global_std = float(all_frames[non_zero_mask].std())
            global_max = float(all_frames[non_zero_mask].max())
            global_min = float(all_frames[non_zero_mask].min())
        else:
            global_mean, global_std, global_max, global_min = 0.0, 1.0, 1.0, 0.0

        # Normalize (z-score with zero background)
        normalized = np.zeros_like(all_frames)
        if global_std > 0:
            normalized[non_zero_mask] = (all_frames[non_zero_mask] - global_mean) / global_std

        # Save each frame
        for t in range(num_frames):
            frame_tensor = torch.from_numpy(normalized[t]).unsqueeze(0)  # (1, 96, 96, 96)
            torch.save(frame_tensor, output_dir / f"frame_{t}.pt")

        # Save global stats
        stats = {
            "global_mean": global_mean,
            "global_std": global_std,
            "global_max": global_max,
            "global_min": global_min,
            "num_frames": num_frames,
            "shape": TARGET_SHAPE,
        }
        torch.save(stats, stats_file)

        return {
            "subject_id": subject_id,
            "run_id": run_id,
            "num_frames": num_frames,
            "output_dir": str(output_dir),
        }

    except Exception as e:
        return {"subject_id": subject_id, "run_id": run_id, "error": str(e)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=cpu_count(),
                       help=f"Number of parallel workers (default: {cpu_count()})")
    parser.add_argument("--overwrite", action="store_true",
                       help="Overwrite existing preprocessed files")
    args = parser.parse_args()

    print("=" * 60)
    print("LePetitPrince Parallel Preprocessing")
    print("=" * 60)
    print(f"Workers: {args.workers}")
    print(f"Output: {OUTPUT_BASE}")
    print()

    # Get all runs
    runs = get_all_runs()
    print(f"Found {len(runs)} runs to process")

    if not runs:
        print("No runs found!")
        return

    # Process in parallel
    start_time = time.time()

    process_fn = partial(process_single_run, overwrite=args.overwrite)

    with Pool(args.workers) as pool:
        results = []
        for i, result in enumerate(pool.imap_unordered(process_fn, runs)):
            results.append(result)

            # Progress update
            if (i + 1) % 10 == 0 or (i + 1) == len(runs):
                elapsed = time.time() - start_time
                rate = (i + 1) / elapsed
                eta = (len(runs) - i - 1) / rate if rate > 0 else 0

                status = "skipped" if result.get("skipped") else "error" if result.get("error") else "done"
                print(f"[{i+1}/{len(runs)}] {result['subject_id']}/{result['run_id']}: {status} "
                      f"({rate:.1f}/s, ETA: {eta/60:.1f}min)")

    total_time = time.time() - start_time

    # Summary
    print()
    print("=" * 60)
    print("Summary")
    print("=" * 60)

    successful = [r for r in results if "num_frames" in r]
    skipped = [r for r in results if r.get("skipped")]
    errors = [r for r in results if r.get("error")]

    print(f"Total: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Skipped: {len(skipped)}")
    print(f"Errors: {len(errors)}")
    print(f"Time: {total_time:.1f}s ({total_time/60:.1f} min)")
    print(f"Speed: {len(results)/total_time:.2f} runs/sec")

    if errors:
        print()
        print("Errors:")
        for r in errors[:10]:  # Show first 10 errors
            print(f"  {r['subject_id']}/{r['run_id']}: {r['error']}")


if __name__ == "__main__":
    main()
