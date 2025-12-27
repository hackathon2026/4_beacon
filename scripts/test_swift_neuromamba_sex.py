#!/usr/bin/env python
"""Test SwiFT and NeuroMamba Sex Classification (from scratch)."""

import sys
import time
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

DATA_DIR = "/storage/connectome/kimbo/ds003643"

N_SUBJECTS = 10
N_EPOCHS = 10
SEQUENCE_LENGTH = 20  # SwiFT/NeuroMamba default


def load_data():
    """Load and preprocess data for voxel-based models."""
    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import VoxelResampler
    import nibabel as nib

    print(f"Loading {N_SUBJECTS} subjects...")
    ds = LePetitPrinceDataset(data_dir=DATA_DIR, language='EN')

    # Get affine from first subject
    fmri0, meta0 = ds[0]
    func_dir = Path(DATA_DIR) / 'derivatives' / meta0['subject_id'] / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    affine = nib.load(nii_file).affine

    # VoxelResampler with caching and SwiFT-style center-padding
    cache_dir = Path(DATA_DIR) / 'derivatives' / '.beacon_cache' / 'swift'
    resampler = VoxelResampler(
        target_shape=(96, 96, 96),
        normalization_method='swift_znorm',
        cache_dir=str(cache_dir),
        target_time_len=SEQUENCE_LENGTH,
        use_center_padding=True,  # SwiFT style
    )

    X_list, y_list = [], []
    for i in range(min(N_SUBJECTS, len(ds))):
        fmri, meta = ds[i]
        subject_id = meta['subject_id']
        print(f"  [{i+1}/{N_SUBJECTS}] {subject_id}: sex={meta.get('sex')}")

        try:
            # Pass subject_id for caching
            voxel_data = resampler.transform(fmri, affine=affine, subject_id=subject_id)
            X_list.append(voxel_data)
            y_list.append(1 if meta.get('sex') == 'F' else 0)
        except Exception as e:
            print(f"    Error: {e}")
            import traceback
            traceback.print_exc()
            continue

    # Stack: (N, 1, 96, 96, 96, T)
    X = np.concatenate(X_list, axis=0)
    y = np.array(y_list)

    print(f"X: {X.shape}, y: {y.shape}, class dist: {np.bincount(y)}")
    return X, y


def test_swift(X, y):
    """Test SwiFT model."""
    from beacon.models import SwiFTModel
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import balanced_accuracy_score, accuracy_score

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )
    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    print(f"\n{'='*50}")
    print("Training SwiFT (random init)")
    print(f"{'='*50}")

    model = SwiFTModel(
        checkpoint_path=None,  # Random init
        task_type="classification",
        num_classes=2,
        freeze_encoder=False,
        model_name="swin4d_small",
        img_size=(96, 96, 96, SEQUENCE_LENGTH),
        sequence_length=SEQUENCE_LENGTH,
        learning_rate=1e-4,
        batch_size=2,
        num_epochs=N_EPOCHS,
        patience=5,
    )

    start = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - start

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    bal_acc = balanced_accuracy_score(y_test, y_pred)

    print(f"\nSwiFT Results:")
    print(f"  Accuracy: {acc:.4f}")
    print(f"  Balanced Accuracy: {bal_acc:.4f}")
    print(f"  Time: {train_time:.1f}s")
    print(f"  Pred: {y_pred}, True: {y_test}")

    return {"acc": acc, "bal_acc": bal_acc, "time": train_time}


def test_neuromamba(X, y):
    """Test NeuroMamba model."""
    from beacon.models import NeuroMambaModel
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import balanced_accuracy_score, accuracy_score

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )
    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    print(f"\n{'='*50}")
    print("Training NeuroMamba (random init)")
    print(f"{'='*50}")

    model = NeuroMambaModel(
        checkpoint_path=None,  # Random init
        task_type="classification",
        num_classes=2,
        freeze_encoder=False,
        model_name="fmamba_small",  # Use small for faster testing
        img_size=(96, 96, 96, SEQUENCE_LENGTH),
        sequence_length=SEQUENCE_LENGTH,
        learning_rate=1e-4,
        batch_size=2,
        num_epochs=N_EPOCHS,
        patience=5,
    )

    start = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - start

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    bal_acc = balanced_accuracy_score(y_test, y_pred)

    print(f"\nNeuroMamba Results:")
    print(f"  Accuracy: {acc:.4f}")
    print(f"  Balanced Accuracy: {bal_acc:.4f}")
    print(f"  Time: {train_time:.1f}s")
    print(f"  Pred: {y_pred}, True: {y_test}")

    return {"acc": acc, "bal_acc": bal_acc, "time": train_time}


def main():
    print("="*60)
    print("SwiFT & NeuroMamba SEX CLASSIFICATION TEST (Scratch)")
    print("="*60)

    X, y = load_data()

    print("\n" + "="*60)
    print("SWIFT TEST")
    print("="*60)
    r_swift = test_swift(X, y)

    print("\n" + "="*60)
    print("NEUROMAMBA TEST")
    print("="*60)
    r_mamba = test_neuromamba(X, y)

    print(f"\n{'='*60}")
    print("COMPARISON: SwiFT vs NeuroMamba (from scratch)")
    print(f"{'='*60}")
    print(f"SwiFT:      Acc={r_swift['bal_acc']:.3f}, Time={r_swift['time']:.1f}s")
    print(f"NeuroMamba: Acc={r_mamba['bal_acc']:.3f}, Time={r_mamba['time']:.1f}s")


if __name__ == "__main__":
    main()
