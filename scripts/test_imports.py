#!/usr/bin/env python
"""Test imports for FramePreprocessor and LazyVoxelDataset."""

import sys
import tempfile

def main():
    print("=" * 50)
    print("Import Test for BEACON lazy loading components")
    print("=" * 50)

    # Test 1: Import FramePreprocessor
    print('\nTest 1: Import FramePreprocessor...')
    try:
        from beacon.preprocessing import FramePreprocessor, preprocess_beacon_dataset
        print(f'  ✓ FramePreprocessor: {FramePreprocessor}')
        print(f'  ✓ preprocess_beacon_dataset: {preprocess_beacon_dataset}')
    except ImportError as e:
        print(f'  ✗ Failed: {e}')
        return 1

    # Test 2: Import LazyVoxelDataset
    print('\nTest 2: Import LazyVoxelDataset...')
    try:
        from beacon.datasets import LazyVoxelDataset, collate_fn, create_lazy_dataloaders
        print(f'  ✓ LazyVoxelDataset: {LazyVoxelDataset}')
        print(f'  ✓ collate_fn: {collate_fn}')
        print(f'  ✓ create_lazy_dataloaders: {create_lazy_dataloaders}')
    except ImportError as e:
        print(f'  ✗ Failed: {e}')
        return 1

    # Test 3: FramePreprocessor initialization
    print('\nTest 3: FramePreprocessor initialization...')
    try:
        preprocessor = FramePreprocessor(output_dir=tempfile.mkdtemp())
        print(f'  ✓ Initialized: target_shape={preprocessor.target_shape}')
    except Exception as e:
        print(f'  ✗ Failed: {e}')
        return 1

    # Test 4: LazyVoxelDataset with empty dict
    print('\nTest 4: LazyVoxelDataset with empty dict...')
    try:
        dataset = LazyVoxelDataset(
            subject_dict={},
            frames_dir='/tmp/test_frames',
            sequence_length=20,
        )
        print(f'  ✓ Empty dataset length: {len(dataset)}')
    except Exception as e:
        print(f'  ✗ Failed: {e}')
        return 1

    print('\n' + '=' * 50)
    print('✅ All imports successful!')
    print('=' * 50)
    return 0


if __name__ == "__main__":
    sys.exit(main())
