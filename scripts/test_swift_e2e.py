#!/usr/bin/env python
"""E2E test: LePetitPrince → VoxelResampler → SwiFT → Sex Classification.

This script tests the complete SwiFT pipeline:
1. Load LePetitPrince dataset
2. Resample voxels using VoxelResampler (96x96x96)
3. Train SwiFT model for sex classification
4. Evaluate with balanced accuracy

Usage:
    python scripts/test_swift_e2e.py
"""

import sys
from pathlib import Path

import numpy as np

# Add beacon to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_voxel_resampler():
    """Test VoxelResampler on a single subject."""
    print("\n=== Testing VoxelResampler ===")

    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import VoxelResampler

    # Load dataset
    ds = LePetitPrinceDataset(
        data_dir='/storage/connectome/kimbo/ds003643',
        language='EN'
    )
    print(f"Dataset: {len(ds)} subjects")

    # Load first subject
    fmri, meta = ds[0]
    print(f"Subject: {meta['subject_id']}")
    print(f"fMRI shape: {fmri.shape}")  # (T, X, Y, Z)

    # Get affine from NIfTI file
    import nibabel as nib
    subject_id = meta['subject_id']
    func_dir = Path('/storage/connectome/kimbo/ds003643/derivatives') / subject_id / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    nii = nib.load(nii_file)
    affine = nii.affine
    print(f"Affine shape: {affine.shape}")

    # Initialize VoxelResampler with SwiFT-compatible normalization
    resampler = VoxelResampler(
        target_shape=(96, 96, 96),
        normalize=True,
        normalization_method="swift_znorm",  # SwiFT default
        background_mode="minback",
    )
    print(f"VoxelResampler initialized: {resampler.name}")

    # Resample voxels
    voxel_4d = resampler.transform(fmri, affine=affine)
    print(f"Resampled voxel shape: {voxel_4d.shape}")  # Should be (1, 96, 96, 96, T)

    return voxel_4d


def test_swift_sex_classification():
    """Test SwiFT for sex classification."""
    print("\n=== Testing SwiFT Sex Classification ===")

    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import VoxelResampler
    from beacon.models import SwiFTModel
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import balanced_accuracy_score

    # Load dataset
    ds = LePetitPrinceDataset(
        data_dir='/storage/connectome/kimbo/ds003643',
        language='EN'
    )
    print(f"Loading {len(ds)} subjects...")

    # Get affine from first subject
    import nibabel as nib
    fmri0, meta0 = ds[0]
    subject_id = meta0['subject_id']
    func_dir = Path('/storage/connectome/kimbo/ds003643/derivatives') / subject_id / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    nii = nib.load(nii_file)
    affine = nii.affine

    # Initialize VoxelResampler with SwiFT-compatible normalization
    resampler = VoxelResampler(
        target_shape=(96, 96, 96),
        normalize=True,
        normalization_method="swift_znorm",
        background_mode="minback",
    )

    # Extract voxels for all subjects (limit for quick test)
    X_list = []
    y_list = []
    sequence_length = 20  # SwiFT default

    n_subjects = min(6, len(ds))  # Limit subjects due to memory
    for i in range(n_subjects):
        fmri, meta = ds[i]
        print(f"  [{i+1}/{n_subjects}] {meta['subject_id']}: fMRI {fmri.shape}")

        # Resample voxels
        voxel_4d = resampler.transform(fmri, affine=affine)

        # Truncate/pad to fixed sequence length
        T = voxel_4d.shape[-1]
        if T < sequence_length:
            # Pad
            pad_width = [(0, 0)] * 4 + [(0, sequence_length - T)]
            voxel_4d = np.pad(voxel_4d, pad_width, mode='constant', constant_values=0)
        else:
            # Truncate
            voxel_4d = voxel_4d[..., :sequence_length]

        X_list.append(voxel_4d)

        # Sex label (M=0, F=1)
        y_list.append(1 if meta['sex'] == 'F' else 0)

    # Stack into arrays
    X = np.concatenate(X_list, axis=0)  # (N, D, H, W, T)
    y = np.array(y_list)
    print(f"\nX shape (after concat): {X.shape}")
    print(f"y distribution: {np.bincount(y)}")

    # Add channel dimension for SwiFT: (N, 1, D, H, W, T)
    X = X[:, np.newaxis, :, :, :, :]
    print(f"X shape (with channel): {X.shape}")

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.33, random_state=42
    )
    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    # Initialize SwiFT (without pretrained weights for this test)
    model = SwiFTModel(
        checkpoint_path=None,  # No pretrained weights
        task_type="classification",
        num_classes=2,
        freeze_encoder=False,  # Train from scratch
        model_name="swin4d_small",
        img_size=(96, 96, 96, sequence_length),
        sequence_length=sequence_length,
        learning_rate=1e-3,
        batch_size=2,
        num_epochs=3,  # Quick test
        patience=2,
    )
    print(f"Model: {model.model_name}")
    print(f"Input type: {model.input_type}")

    # Train
    print("\nTraining...")
    model.fit(X_train, y_train)

    # Predict
    y_pred = model.predict(X_test)
    print(f"\nPredictions: {y_pred}")
    print(f"Ground truth: {y_test}")

    # Evaluate
    bal_acc = balanced_accuracy_score(y_test, y_pred)
    print(f"\nBalanced Accuracy: {bal_acc:.4f}")

    return bal_acc


def test_swift_import():
    """Quick import test without data."""
    print("\n=== Testing SwiFT Import ===")

    try:
        from beacon.preprocessing import VoxelResampler
        print("✓ VoxelResampler imported")
    except ImportError as e:
        print(f"✗ VoxelResampler import failed: {e}")
        return False

    try:
        from beacon.models import SwiFTModel
        print("✓ SwiFTModel imported")
    except ImportError as e:
        print(f"✗ SwiFTModel import failed: {e}")
        return False

    # Quick instantiation test
    try:
        model = SwiFTModel(
            task_type="classification",
            num_classes=2,
            img_size=(96, 96, 96, 20),
            sequence_length=20,
        )
        print(f"✓ SwiFTModel instantiated: {model.model_name}")
        print(f"  input_type: {model.input_type}")
    except Exception as e:
        print(f"✗ SwiFTModel instantiation failed: {e}")
        return False

    return True


def main():
    """Run E2E tests."""
    import argparse

    parser = argparse.ArgumentParser(description="SwiFT E2E Test")
    parser.add_argument("--quick", action="store_true", help="Quick import test only")
    args = parser.parse_args()

    print("=" * 60)
    print("SwiFT E2E Test")
    print("=" * 60)

    # Test 0: Import test (always run)
    if not test_swift_import():
        print("\n✗ Import test failed, stopping.")
        return

    if args.quick:
        print("\n--quick mode: Skipping full E2E tests")
        return

    # Test 1: VoxelResampler
    try:
        voxel_4d = test_voxel_resampler()
        print(f"\n✓ VoxelResampler test passed: {voxel_4d.shape}")
    except Exception as e:
        print(f"\n✗ VoxelResampler test failed: {e}")
        import traceback
        traceback.print_exc()
        return  # Stop if resampler fails

    # Test 2: SwiFT Sex Classification
    try:
        bal_acc = test_swift_sex_classification()
        print(f"\n✓ SwiFT Sex Classification test passed: {bal_acc:.4f}")
    except Exception as e:
        print(f"\n✗ SwiFT Sex Classification test failed: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("E2E Test Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
