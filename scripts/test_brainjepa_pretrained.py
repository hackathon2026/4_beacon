#!/usr/bin/env python
"""Test Brain-JEPA with REAL pretrained checkpoint.

Tests:
1. Sex classification (binary)
2. Age regression (continuous)
3. Timeseries prediction (prosody f0)

Usage:
    /home/connectome/kimbo/.conda/envs/brainjepa/bin/python scripts/test_brainjepa_pretrained.py
"""

import sys
import time
from pathlib import Path

import numpy as np

# Add beacon to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Paths
CHECKPOINT_PRETRAIN = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"
CHECKPOINT_DOWNSTREAM = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Downstream/checkpoint.pth"
DATA_DIR = "/storage/connectome/kimbo/ds003643"
GRADIENT_MAPPING = "/scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv"

# Small dataset for quick testing
N_SUBJECTS = 8  # Use 8 subjects (train: 6, test: 2)
N_EPOCHS = 10


def load_data_with_rois(n_subjects=N_SUBJECTS):
    """Load dataset and extract ROIs."""
    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import ROIExtractor
    import nibabel as nib

    print(f"\n{'='*60}")
    print(f"Loading {n_subjects} subjects from LePetitPrince EN")
    print('='*60)

    ds = LePetitPrinceDataset(data_dir=DATA_DIR, language='EN')
    print(f"Total subjects available: {len(ds)}")

    # Get affine from first subject
    fmri0, meta0 = ds[0]
    subject_id = meta0['subject_id']
    func_dir = Path(DATA_DIR) / 'derivatives' / subject_id / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    affine = nib.load(nii_file).affine

    # Initialize ROIExtractor
    extractor = ROIExtractor(
        n_cortical_rois=400,
        n_subcortical_rois=50,
        normalize=True,
        normalization_method="robust",
    )

    X_list, y_sex, y_age, metas = [], [], [], []

    for i in range(min(n_subjects, len(ds))):
        fmri, meta = ds[i]
        print(f"  [{i+1}/{n_subjects}] {meta['subject_id']}: shape={fmri.shape}, sex={meta.get('sex')}, age={meta.get('age')}")

        roi_ts = extractor.transform(fmri, affine=affine)  # (1, 450, T)
        X_list.append(roi_ts)
        y_sex.append(1 if meta.get('sex') == 'F' else 0)
        y_age.append(float(meta.get('age', 30)))
        metas.append(meta)

    # Truncate to min time and stack
    min_T = min([x.shape[-1] for x in X_list])
    X = np.concatenate([x[:, :, :min_T] for x in X_list], axis=0)  # (N, 450, T)
    X = X[:, np.newaxis, :, :]  # (N, 1, 450, T)

    print(f"\nFinal X shape: {X.shape}")
    print(f"Sex distribution: {np.bincount(y_sex)}")
    print(f"Age range: {min(y_age):.1f} - {max(y_age):.1f}")

    return X, np.array(y_sex), np.array(y_age), metas, min_T


def test_sex_classification(X, y, min_T, use_pretrained=True):
    """Test sex classification with pretrained Brain-JEPA."""
    print(f"\n{'='*60}")
    print(f"TEST 1: Sex Classification (use_pretrained={use_pretrained})")
    print('='*60)

    from beacon.models import BrainJEPAModel
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import balanced_accuracy_score, accuracy_score

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    print(f"Train: {len(X_train)} (class dist: {np.bincount(y_train)})")
    print(f"Test: {len(X_test)} (class dist: {np.bincount(y_test)})")

    n_rois = X.shape[2]

    checkpoint = CHECKPOINT_PRETRAIN if use_pretrained else None

    model = BrainJEPAModel(
        checkpoint_path=checkpoint,
        gradient_mapping_path=GRADIENT_MAPPING,
        task_type="classification",
        num_classes=2,
        freeze_encoder=False,  # Fine-tune
        n_rois=n_rois,
        crop_size=(n_rois, min_T),
        learning_rate=1e-4,
        batch_size=2,
        num_epochs=N_EPOCHS,
        patience=5,
    )

    print(f"Checkpoint: {checkpoint or 'None (random init)'}")
    print(f"Model input shape expected: (N, 1, {n_rois}, {min_T})")

    # Training
    start_time = time.time()
    print("\nTraining...")
    model.fit(X_train, y_train)
    train_time = time.time() - start_time

    # Prediction
    y_pred = model.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    bal_acc = balanced_accuracy_score(y_test, y_pred)

    print(f"\nResults:")
    print(f"  Accuracy: {acc:.4f}")
    print(f"  Balanced Accuracy: {bal_acc:.4f}")
    print(f"  Training time: {train_time:.1f}s")
    print(f"  Predictions: {y_pred}")
    print(f"  Ground truth: {y_test}")

    return {"acc": acc, "bal_acc": bal_acc, "time": train_time}


def test_age_regression(X, y, min_T, use_pretrained=True):
    """Test age regression with pretrained Brain-JEPA."""
    print(f"\n{'='*60}")
    print(f"TEST 2: Age Regression (use_pretrained={use_pretrained})")
    print('='*60)

    from beacon.models import BrainJEPAModel
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42
    )
    print(f"Train: {len(X_train)}")
    print(f"Test: {len(X_test)}")

    n_rois = X.shape[2]
    checkpoint = CHECKPOINT_PRETRAIN if use_pretrained else None

    model = BrainJEPAModel(
        checkpoint_path=checkpoint,
        gradient_mapping_path=GRADIENT_MAPPING,
        task_type="regression",
        num_classes=1,
        freeze_encoder=False,
        n_rois=n_rois,
        crop_size=(n_rois, min_T),
        learning_rate=1e-4,
        batch_size=2,
        num_epochs=N_EPOCHS,
        patience=5,
    )

    print(f"Checkpoint: {checkpoint or 'None (random init)'}")

    start_time = time.time()
    print("\nTraining...")
    model.fit(X_train, y_train)
    train_time = time.time() - start_time

    y_pred = model.predict(X_test)

    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"\nResults:")
    print(f"  MSE: {mse:.4f}")
    print(f"  MAE: {mae:.4f}")
    print(f"  R2: {r2:.4f}")
    print(f"  Training time: {train_time:.1f}s")
    print(f"  Predictions: {y_pred}")
    print(f"  Ground truth: {y_test}")

    return {"mse": mse, "mae": mae, "r2": r2, "time": train_time}


def test_timeseries_prediction(X, metas, min_T, use_pretrained=True):
    """Test timeseries prediction (prosody f0) with Seq2Seq wrapper."""
    print(f"\n{'='*60}")
    print(f"TEST 3: Timeseries Prediction - Prosody F0 (use_pretrained={use_pretrained})")
    print('='*60)

    from beacon.models import BrainJEPAModel
    from beacon.models.wrappers import CrossAttentionDecoder
    from sklearn.model_selection import train_test_split
    import torch

    # For timeseries, we need to generate target sequences
    # Use synthetic targets for now (in real case, would use prosody annotations)
    T_target = min_T  # Target same length as input
    N = X.shape[0]

    # Create synthetic prosody-like targets (smooth signal)
    np.random.seed(42)
    y = np.zeros((N, T_target, 1))
    for i in range(N):
        # Smooth random signal (simulating f0 contour)
        signal = np.cumsum(np.random.randn(T_target)) * 0.1
        signal = (signal - signal.mean()) / (signal.std() + 1e-6)
        y[i, :, 0] = signal

    print(f"X shape: {X.shape}")  # (N, 1, 450, T)
    print(f"y shape: {y.shape}")  # (N, T, 1)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42
    )
    print(f"Train: {len(X_train)}")
    print(f"Test: {len(X_test)}")

    n_rois = X.shape[2]
    checkpoint = CHECKPOINT_PRETRAIN if use_pretrained else None

    # Initialize encoder
    encoder = BrainJEPAModel(
        checkpoint_path=checkpoint,
        gradient_mapping_path=GRADIENT_MAPPING,
        task_type="timeseries",
        num_classes=1,
        freeze_encoder=False,
        n_rois=n_rois,
        crop_size=(n_rois, min_T),
        learning_rate=1e-4,
        batch_size=2,
        num_epochs=N_EPOCHS,
        patience=5,
    )

    print(f"Checkpoint: {checkpoint or 'None (random init)'}")

    # We'll test if the model can fit to the data (loss decreases)
    start_time = time.time()
    print("\nTraining with Seq2Seq wrapper...")
    encoder.fit(X_train, y_train)
    train_time = time.time() - start_time

    # Prediction
    y_pred = encoder.predict(X_test)

    # Metrics
    if isinstance(y_pred, torch.Tensor):
        y_pred = y_pred.numpy()

    mse = np.mean((y_pred - y_test) ** 2)
    correlation = np.corrcoef(y_pred.flatten(), y_test.flatten())[0, 1]

    print(f"\nResults:")
    print(f"  MSE: {mse:.4f}")
    print(f"  Correlation: {correlation:.4f}")
    print(f"  Training time: {train_time:.1f}s")
    print(f"  Prediction shape: {y_pred.shape}")

    return {"mse": mse, "correlation": correlation, "time": train_time}


def main():
    """Run all tests."""
    print("="*70)
    print("Brain-JEPA Pretrained Checkpoint Test")
    print("="*70)

    # Check checkpoint exists
    print(f"\nChecking checkpoints...")
    print(f"  Pretraining: {Path(CHECKPOINT_PRETRAIN).exists()} - {CHECKPOINT_PRETRAIN}")
    print(f"  Downstream: {Path(CHECKPOINT_DOWNSTREAM).exists()} - {CHECKPOINT_DOWNSTREAM}")
    print(f"  Gradient mapping: {Path(GRADIENT_MAPPING).exists()} - {GRADIENT_MAPPING}")

    if not Path(CHECKPOINT_PRETRAIN).exists():
        print("ERROR: Pretraining checkpoint not found!")
        return

    # Load data once
    X, y_sex, y_age, metas, min_T = load_data_with_rois(N_SUBJECTS)

    results = {}

    # Test 1: Sex Classification
    try:
        results['sex_pretrained'] = test_sex_classification(X, y_sex, min_T, use_pretrained=True)
        results['sex_random'] = test_sex_classification(X, y_sex, min_T, use_pretrained=False)
    except Exception as e:
        print(f"Sex classification failed: {e}")
        import traceback
        traceback.print_exc()

    # Test 2: Age Regression
    try:
        results['age_pretrained'] = test_age_regression(X, y_age, min_T, use_pretrained=True)
        results['age_random'] = test_age_regression(X, y_age, min_T, use_pretrained=False)
    except Exception as e:
        print(f"Age regression failed: {e}")
        import traceback
        traceback.print_exc()

    # Test 3: Timeseries Prediction
    try:
        results['timeseries_pretrained'] = test_timeseries_prediction(X, metas, min_T, use_pretrained=True)
        results['timeseries_random'] = test_timeseries_prediction(X, metas, min_T, use_pretrained=False)
    except Exception as e:
        print(f"Timeseries prediction failed: {e}")
        import traceback
        traceback.print_exc()

    # Summary
    print(f"\n{'='*70}")
    print("SUMMARY")
    print('='*70)

    for task, res in results.items():
        print(f"\n{task}:")
        for k, v in res.items():
            print(f"  {k}: {v:.4f}" if isinstance(v, float) else f"  {k}: {v}")

    # Compare pretrained vs random
    print(f"\n{'='*70}")
    print("PRETRAINED vs RANDOM COMPARISON")
    print('='*70)

    if 'sex_pretrained' in results and 'sex_random' in results:
        diff = results['sex_pretrained']['bal_acc'] - results['sex_random']['bal_acc']
        print(f"Sex Classification: Pretrained {results['sex_pretrained']['bal_acc']:.3f} vs Random {results['sex_random']['bal_acc']:.3f} (Δ={diff:+.3f})")

    if 'age_pretrained' in results and 'age_random' in results:
        diff = results['age_pretrained']['mae'] - results['age_random']['mae']
        print(f"Age Regression MAE: Pretrained {results['age_pretrained']['mae']:.3f} vs Random {results['age_random']['mae']:.3f} (Δ={diff:+.3f})")

    if 'timeseries_pretrained' in results and 'timeseries_random' in results:
        diff = results['timeseries_pretrained']['correlation'] - results['timeseries_random']['correlation']
        print(f"Timeseries Corr: Pretrained {results['timeseries_pretrained']['correlation']:.3f} vs Random {results['timeseries_random']['correlation']:.3f} (Δ={diff:+.3f})")


if __name__ == "__main__":
    main()
