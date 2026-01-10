#!/usr/bin/env python
"""Test FramePreprocessor with SONG sub-001."""

import sys
from pathlib import Path

# Add beacon to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import time

import torch

from beacon.preprocessing.frames import FramePreprocessor


def main():
    # Config
    data_dir = Path('/storage/connectome/kimbo/ds004592')
    output_dir = data_dir / 'derivatives' / '.beacon_cache' / 'frames'
    nifti_path = data_dir / 'derivatives/sub-001/ses-01/func/sub-001_ses-01_task-sitcomep1_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz'

    print('=== FramePreprocessor Test ===')
    print(f'Input: {nifti_path}')
    print(f'Output: {output_dir}')
    print()

    # Create preprocessor
    preprocessor = FramePreprocessor(
        output_dir=output_dir,
        overwrite=True,  # For test
    )

    # Run preprocessing
    start = time.time()
    result = preprocessor.preprocess_subject(
        nifti_path=nifti_path,
        subject_id='sub-001_sitcomep1',  # Unique ID for run
    )
    elapsed = time.time() - start

    print()
    print('=== Result ===')
    print(f'Time: {elapsed:.1f}s')
    print(f'Frames: {result["num_frames"]}')
    print(f'Output dir: {result["output_dir"]}')

    # Verify output files
    output_path = result['output_dir']
    frame_files = list(output_path.glob('frame_*.pt'))
    print(f'Created {len(frame_files)} frame files')

    # Check one frame
    frame_0 = torch.load(output_path / 'frame_0.pt')
    print(f'frame_0.pt shape: {frame_0.shape}, dtype: {frame_0.dtype}')

    # Check stats
    stats = torch.load(output_path / 'global_stats.pt')
    print(f'global_stats: {stats}')

    # Test LazyVoxelDataset
    print()
    print('=== LazyVoxelDataset Test ===')
    from beacon.datasets.lazy_voxel_dataset import LazyVoxelDataset

    subject_dict = {
        'sub-001_sitcomep1': (1, 25.0),  # (sex=F, age=25)
    }

    dataset = LazyVoxelDataset(
        subject_dict=subject_dict,
        frames_dir=output_dir,
        sequence_length=20,
        task_type='classification',
        target_key='sex',
        train=True,
    )

    print(f'Dataset length: {len(dataset)}')

    if len(dataset) > 0:
        sample = dataset[0]
        print(f'Sample keys: {sample.keys()}')
        print(f'fmri_sequence shape: {sample["fmri_sequence"].shape}')
        print(f'target: {sample["target"]}')
        print()
        print('=== All Tests PASSED ===')
    else:
        print('WARNING: Dataset is empty')


if __name__ == '__main__':
    main()
