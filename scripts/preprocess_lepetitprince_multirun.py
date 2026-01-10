#!/usr/bin/env python
"""Preprocess LePetitPrince dataset with multi-run support.

Creates frame cache with run-specific directories:
    {cache_dir}/lepetitprince/sub-EN057/run-15/frame_0.pt, frame_1.pt, ...

Usage:
    python scripts/preprocess_lepetitprince_multirun.py
    python scripts/preprocess_lepetitprince_multirun.py --overwrite
"""

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from beacon.preprocessing.frames import preprocess_beacon_dataset


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--overwrite", action="store_true",
                       help="Overwrite existing preprocessed files")
    parser.add_argument("--output-dir", type=str, default=None,
                       help="Output directory (default: derivatives/.beacon_cache/frames)")
    args = parser.parse_args()

    print("="*60)
    print("LePetitPrince Multi-Run Preprocessing")
    print("="*60)
    print()

    start_time = time.time()

    results = preprocess_beacon_dataset(
        dataset_name="lepetitprince",
        output_base_dir=args.output_dir,
        overwrite=args.overwrite,
        multi_run=True,  # Process each run separately
    )

    total_time = time.time() - start_time

    # Summary
    print()
    print("="*60)
    print("Summary")
    print("="*60)
    successful = [r for r in results if "error" not in r]
    errors = [r for r in results if "error" in r]
    skipped = [r for r in results if r.get("skipped", False)]

    print(f"Total files: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Skipped: {len(skipped)}")
    print(f"Errors: {len(errors)}")
    print(f"Total time: {total_time:.1f}s ({total_time/60:.1f} min)")

    if errors:
        print()
        print("Errors:")
        for r in errors:
            print(f"  {r['subject_id']}: {r.get('error', 'Unknown')}")

    # Print sample output structure
    if successful:
        sample = successful[0]
        print()
        print("Output structure:")
        print(f"  {sample['output_dir']}/")
        print(f"    frame_0.pt, frame_1.pt, ..., frame_{sample['num_frames']-1}.pt")
        print(f"    global_stats.pt")


if __name__ == "__main__":
    main()
