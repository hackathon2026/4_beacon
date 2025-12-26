#!/usr/bin/env python
"""E2E test: LePetitPrince → ROI → Brain-JEPA → Sex Classification.

This script tests the complete pipeline:
1. Load LePetitPrince dataset
2. Extract ROIs using ROIExtractor (Schaefer400 + Tian50)
3. Train Brain-JEPA model for sex classification
4. Evaluate with balanced accuracy

Usage:
    python scripts/test_brain_jepa_e2e.py
"""

import sys
from pathlib import Path

import numpy as np

# Add beacon to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def test_roi_extractor():
    """Test ROIExtractor on a single subject."""
    print("\n=== Testing ROIExtractor ===")

    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import ROIExtractor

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

    # Initialize ROIExtractor
    extractor = ROIExtractor(
        n_cortical_rois=400,
        n_subcortical_rois=50,
        normalize=True,
        normalization_method="robust",
    )
    print(f"ROIExtractor initialized: {extractor.name}")

    # Extract ROIs
    roi_ts = extractor.transform(fmri, affine=affine)
    print(f"ROI timeseries shape: {roi_ts.shape}")  # Should be (1, 450, T)

    return roi_ts


def test_brain_jepa_sex_classification():
    """Test Brain-JEPA for sex classification."""
    print("\n=== Testing Brain-JEPA Sex Classification ===")

    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import ROIExtractor
    from beacon.models import BrainJEPAModel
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

    # Initialize ROIExtractor
    extractor = ROIExtractor(
        n_cortical_rois=400,
        n_subcortical_rois=50,
        normalize=True,
    )

    # Extract ROIs for all subjects
    X_list = []
    y_list = []

    for i in range(min(10, len(ds))):  # Limit to 10 subjects for quick test
        fmri, meta = ds[i]
        print(f"  [{i+1}/{min(10, len(ds))}] {meta['subject_id']}: fMRI {fmri.shape}")

        # Extract ROIs
        roi_ts = extractor.transform(fmri, affine=affine)
        X_list.append(roi_ts)

        # Sex label (M=0, F=1)
        y_list.append(1 if meta['sex'] == 'F' else 0)

    # Stack into arrays
    # Each roi_ts is (1, n_rois, T), concatenate along axis=0 gives (N, n_rois, T)
    X = np.concatenate(X_list, axis=0)  # (N, n_rois, T)
    y = np.array(y_list)
    print(f"\nX shape (after concat): {X.shape}")
    print(f"y distribution: {np.bincount(y)}")

    # Truncate to minimum time length
    min_T = min([x.shape[-1] for x in X_list])
    X = X[:, :, :min_T]
    print(f"X shape (truncated): {X.shape}")

    # Add channel dimension for Brain-JEPA: (N, 1, n_rois, T)
    X = X[:, np.newaxis, :, :]
    print(f"X shape (with channel): {X.shape}")

    n_rois = X.shape[2]  # Actual number of ROIs after resampling

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )
    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    # Initialize Brain-JEPA (without pretrained weights for this test)
    model = BrainJEPAModel(
        checkpoint_path=None,  # No pretrained weights
        task_type="classification",
        num_classes=2,
        freeze_encoder=False,  # Train from scratch
        n_rois=n_rois,  # Actual number of ROIs
        crop_size=(n_rois, min_T),
        learning_rate=1e-3,
        batch_size=2,
        num_epochs=5,  # Quick test
        patience=3,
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


def main():
    """Run E2E tests."""
    print("=" * 60)
    print("Brain-JEPA E2E Test")
    print("=" * 60)

    # Test 1: ROIExtractor
    try:
        roi_ts = test_roi_extractor()
        print(f"\n✓ ROIExtractor test passed: {roi_ts.shape}")
    except Exception as e:
        print(f"\n✗ ROIExtractor test failed: {e}")
        import traceback
        traceback.print_exc()

    # Test 2: Brain-JEPA Sex Classification
    # This test requires more memory/time, so skip if ROI test failed
    try:
        bal_acc = test_brain_jepa_sex_classification()
        print(f"\n✓ Brain-JEPA Sex Classification test passed: {bal_acc:.4f}")
    except Exception as e:
        print(f"\n✗ Brain-JEPA Sex Classification test failed: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("E2E Test Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
