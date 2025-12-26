#!/usr/bin/env python
"""E2E test: LePetitPrince → VoxelResampler → NeuroMamba → Sex/Age Prediction.

This script tests the complete NeuroMamba pipeline:
1. Load LePetitPrince dataset
2. Resample voxels using VoxelResampler (96x96x96)
3. Train NeuroMamba model for sex classification / age regression
4. Evaluate with balanced accuracy / MSE

Usage:
    python scripts/test_neuromamba_e2e.py
    python scripts/test_neuromamba_e2e.py --quick  # Import test only
    python scripts/test_neuromamba_e2e.py --task age  # Age regression
"""

import sys
from pathlib import Path

import numpy as np

# Add beacon to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_neuromamba_import():
    """Quick import test without data."""
    print("\n=== Testing NeuroMamba Import ===")

    try:
        from beacon.preprocessing import VoxelResampler
        print("VoxelResampler imported")
    except ImportError as e:
        print(f"VoxelResampler import failed: {e}")
        return False

    try:
        from beacon.models import NeuroMambaModel
        print("NeuroMambaModel imported")
    except ImportError as e:
        print(f"NeuroMambaModel import failed: {e}")
        return False

    # Quick instantiation test
    try:
        model = NeuroMambaModel(
            task_type="classification",
            num_classes=2,
            img_size=(96, 96, 96, 20),
            sequence_length=20,
            model_name="fmamba_small",  # Use smaller model for testing
        )
        print(f"NeuroMambaModel instantiated: {model.model_name}")
        print(f"  input_type: {model.input_type}")
    except Exception as e:
        print(f"NeuroMambaModel instantiation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


def test_neuromamba_sex_classification():
    """Test NeuroMamba for sex classification."""
    print("\n=== Testing NeuroMamba Sex Classification ===")

    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import VoxelResampler
    from beacon.models import NeuroMambaModel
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
    # Note: NeuroMamba uses same preprocessing as SwiFT
    resampler = VoxelResampler(
        target_shape=(96, 96, 96),
        normalize=True,
        normalization_method="swift_znorm",
        background_mode="minback",
    )

    # Extract voxels for all subjects (limit for quick test)
    X_list = []
    y_list = []
    sequence_length = 20  # Must be even for NeuroMamba (patch_size[3]=2)

    n_subjects = min(6, len(ds))  # Limit subjects due to memory
    for i in range(n_subjects):
        fmri, meta = ds[i]
        print(f"  [{i+1}/{n_subjects}] {meta['subject_id']}: fMRI {fmri.shape}")

        # Resample voxels
        voxel_4d = resampler.transform(fmri, affine=affine)

        # Truncate/pad to fixed sequence length
        T = voxel_4d.shape[-1]
        if T < sequence_length:
            pad_width = [(0, 0)] * 4 + [(0, sequence_length - T)]
            voxel_4d = np.pad(voxel_4d, pad_width, mode='constant', constant_values=0)
        else:
            voxel_4d = voxel_4d[..., :sequence_length]

        X_list.append(voxel_4d)

        # Sex label (M=0, F=1)
        y_list.append(1 if meta['sex'] == 'F' else 0)

    # Stack into arrays
    X = np.concatenate(X_list, axis=0)  # (N, D, H, W, T)
    y = np.array(y_list)
    print(f"\nX shape (after concat): {X.shape}")
    print(f"y distribution: {np.bincount(y)}")

    # Add channel dimension for NeuroMamba: (N, 1, D, H, W, T)
    X = X[:, np.newaxis, :, :, :, :]
    print(f"X shape (with channel): {X.shape}")

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.33, random_state=42
    )
    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    # Initialize NeuroMamba (without pretrained weights for this test)
    model = NeuroMambaModel(
        checkpoint_path=None,  # No pretrained weights
        task_type="classification",
        num_classes=2,
        freeze_encoder=False,  # Train from scratch
        model_name="fmamba_small",  # Smaller model for testing
        img_size=(96, 96, 96, sequence_length),
        sequence_length=sequence_length,
        head_type="mlp",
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


def test_neuromamba_age_regression():
    """Test NeuroMamba for age regression."""
    print("\n=== Testing NeuroMamba Age Regression ===")

    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import VoxelResampler
    from beacon.models import NeuroMambaModel
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_squared_error, mean_absolute_error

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

    # Initialize VoxelResampler
    resampler = VoxelResampler(
        target_shape=(96, 96, 96),
        normalize=True,
        normalization_method="swift_znorm",
        background_mode="minback",
    )

    # Extract voxels for all subjects
    X_list = []
    y_list = []
    sequence_length = 20

    n_subjects = min(6, len(ds))
    for i in range(n_subjects):
        fmri, meta = ds[i]
        print(f"  [{i+1}/{n_subjects}] {meta['subject_id']}: fMRI {fmri.shape}, age={meta.get('age', 'N/A')}")

        # Resample voxels
        voxel_4d = resampler.transform(fmri, affine=affine)

        # Truncate/pad
        T = voxel_4d.shape[-1]
        if T < sequence_length:
            pad_width = [(0, 0)] * 4 + [(0, sequence_length - T)]
            voxel_4d = np.pad(voxel_4d, pad_width, mode='constant', constant_values=0)
        else:
            voxel_4d = voxel_4d[..., :sequence_length]

        X_list.append(voxel_4d)

        # Age (fallback to random if not available)
        age = meta.get('age')
        if age is None:
            age = np.random.randint(20, 50)  # Dummy age for testing
        y_list.append(float(age))

    # Stack
    X = np.concatenate(X_list, axis=0)
    y = np.array(y_list)
    print(f"\nX shape: {X.shape}")
    print(f"y (ages): {y}")

    # Add channel dimension
    X = X[:, np.newaxis, :, :, :, :]
    print(f"X shape (with channel): {X.shape}")

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.33, random_state=42
    )
    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    # Initialize NeuroMamba for regression
    model = NeuroMambaModel(
        checkpoint_path=None,
        task_type="regression",
        num_classes=1,
        freeze_encoder=False,
        model_name="fmamba_small",
        img_size=(96, 96, 96, sequence_length),
        sequence_length=sequence_length,
        head_type="mlp",
        learning_rate=1e-3,
        batch_size=2,
        num_epochs=3,
        patience=2,
    )
    print(f"Model: {model.model_name}")
    print(f"Task type: {model.task_type}")

    # Train
    print("\nTraining...")
    model.fit(X_train, y_train)

    # Predict
    y_pred = model.predict(X_test)
    print(f"\nPredictions: {y_pred}")
    print(f"Ground truth: {y_test}")

    # Evaluate
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    print(f"\nMSE: {mse:.4f}")
    print(f"MAE: {mae:.4f}")

    return mse, mae


def main():
    """Run E2E tests."""
    import argparse

    parser = argparse.ArgumentParser(description="NeuroMamba E2E Test")
    parser.add_argument("--quick", action="store_true", help="Quick import test only")
    parser.add_argument("--task", choices=["sex", "age", "both"], default="both",
                        help="Which task to test (default: both)")
    args = parser.parse_args()

    print("=" * 60)
    print("NeuroMamba E2E Test")
    print("=" * 60)

    # Test 0: Import test (always run)
    if not test_neuromamba_import():
        print("\nImport test failed, stopping.")
        return

    if args.quick:
        print("\n--quick mode: Skipping full E2E tests")
        return

    # Test 1: Sex Classification
    if args.task in ["sex", "both"]:
        try:
            bal_acc = test_neuromamba_sex_classification()
            print(f"\nNeuroMamba Sex Classification test passed: {bal_acc:.4f}")
        except Exception as e:
            print(f"\nNeuroMamba Sex Classification test failed: {e}")
            import traceback
            traceback.print_exc()

    # Test 2: Age Regression
    if args.task in ["age", "both"]:
        try:
            mse, mae = test_neuromamba_age_regression()
            print(f"\nNeuroMamba Age Regression test passed: MSE={mse:.4f}, MAE={mae:.4f}")
        except Exception as e:
            print(f"\nNeuroMamba Age Regression test failed: {e}")
            import traceback
            traceback.print_exc()

    print("\n" + "=" * 60)
    print("E2E Test Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
