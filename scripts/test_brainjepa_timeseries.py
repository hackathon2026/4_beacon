#!/usr/bin/env python
"""Test Brain-JEPA Timeseries Prediction with pretrained checkpoint."""

import sys
import time
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

CHECKPOINT_PRETRAIN = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"
DATA_DIR = "/storage/connectome/kimbo/ds003643"
GRADIENT_MAPPING = "/scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv"

N_SUBJECTS = 10
N_EPOCHS = 15


def load_data():
    from beacon.datasets import LePetitPrinceDataset
    from beacon.preprocessing import ROIExtractor
    import nibabel as nib

    print(f"Loading {N_SUBJECTS} subjects...")
    ds = LePetitPrinceDataset(data_dir=DATA_DIR, language='EN')

    fmri0, meta0 = ds[0]
    func_dir = Path(DATA_DIR) / 'derivatives' / meta0['subject_id'] / 'func'
    nii_file = list(func_dir.glob('*_bold.nii.gz'))[0]
    affine = nib.load(nii_file).affine

    # Brain-JEPA original size: 450 ROIs, 160 time
    extractor = ROIExtractor(
        n_cortical_rois=400,
        n_subcortical_rois=50,
        normalize=True,
        target_n_rois=450,
        target_time_len=160,
    )

    X_list = []
    for i in range(min(N_SUBJECTS, len(ds))):
        fmri, meta = ds[i]
        print(f"  [{i+1}/{N_SUBJECTS}] {meta['subject_id']}")
        roi_ts = extractor.transform(fmri, affine=affine)
        X_list.append(roi_ts)

    # All subjects should now have (1, 450, 160) shape
    X = np.concatenate(X_list, axis=0)  # (N, 450, 160)
    X = X[:, np.newaxis, :, :]  # (N, 1, 450, 160)

    # Generate synthetic prosody-like targets (160 time points)
    np.random.seed(42)
    N = X.shape[0]
    T = 160  # Brain-JEPA time length
    y = np.zeros((N, T, 1))
    for i in range(N):
        signal = np.cumsum(np.random.randn(T)) * 0.1
        signal = (signal - signal.mean()) / (signal.std() + 1e-6)
        y[i, :, 0] = signal

    print(f"X: {X.shape}, y: {y.shape}")
    return X, y


def test_timeseries(X, y, use_pretrained):
    from beacon.models import BrainJEPAModel
    from sklearn.model_selection import train_test_split

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )
    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    checkpoint = CHECKPOINT_PRETRAIN if use_pretrained else None
    tag = "PRETRAINED" if use_pretrained else "RANDOM"
    print(f"\n{'='*50}")
    print(f"Training with {tag} weights")
    print(f"{'='*50}")

    # Brain-JEPA original config: 450 ROIs, 160 time
    model = BrainJEPAModel(
        checkpoint_path=checkpoint,
        gradient_mapping_path=GRADIENT_MAPPING,
        task_type="timeseries",
        num_classes=1,
        freeze_encoder=False,
        n_rois=450,
        crop_size=(450, 160),
        output_len=160,  # Required for timeseries
        learning_rate=1e-4,
        batch_size=2,
        num_epochs=N_EPOCHS,
        patience=5,
    )

    start = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - start

    y_pred = model.predict(X_test)

    # Convert if tensor
    import torch
    if isinstance(y_pred, torch.Tensor):
        y_pred = y_pred.numpy()

    mse = np.mean((y_pred - y_test) ** 2)
    corr = np.corrcoef(y_pred.flatten(), y_test.flatten())[0, 1]

    print(f"\n{tag} Results:")
    print(f"  MSE: {mse:.4f}")
    print(f"  Correlation: {corr:.4f}")
    print(f"  Time: {train_time:.1f}s")
    print(f"  Pred shape: {y_pred.shape}")

    return {"mse": mse, "correlation": corr, "time": train_time}


def main():
    print("="*60)
    print("Brain-JEPA TIMESERIES PREDICTION TEST")
    print("="*60)

    X, y = load_data()

    r_pre = test_timeseries(X, y, use_pretrained=True)
    r_rnd = test_timeseries(X, y, use_pretrained=False)

    print(f"\n{'='*60}")
    print("COMPARISON: Pretrained vs Random")
    print(f"{'='*60}")
    diff = r_pre['correlation'] - r_rnd['correlation']
    print(f"Correlation: {r_pre['correlation']:.3f} vs {r_rnd['correlation']:.3f} (Δ={diff:+.3f})")
    diff_mse = r_pre['mse'] - r_rnd['mse']
    print(f"MSE: {r_pre['mse']:.3f} vs {r_rnd['mse']:.3f} (Δ={diff_mse:+.3f})")


if __name__ == "__main__":
    main()
