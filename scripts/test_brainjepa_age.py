#!/usr/bin/env python
"""Test Brain-JEPA Age Regression with pretrained checkpoint."""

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

    X_list, y_list = [], []
    for i in range(min(N_SUBJECTS, len(ds))):
        fmri, meta = ds[i]
        age = float(meta.get('age', 30))
        print(f"  [{i+1}/{N_SUBJECTS}] {meta['subject_id']}: age={age}")
        roi_ts = extractor.transform(fmri, affine=affine)
        X_list.append(roi_ts)
        y_list.append(age)

    # All subjects should now have (1, 450, 160) shape
    X = np.concatenate(X_list, axis=0)  # (N, 450, 160)
    X = X[:, np.newaxis, :, :]  # (N, 1, 450, 160)
    y = np.array(y_list)

    print(f"X: {X.shape}, y: {y.shape}, age range: {y.min():.1f}-{y.max():.1f}")
    return X, y


def test_regression(X, y, use_pretrained):
    from beacon.models import BrainJEPAModel
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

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
        task_type="regression",
        num_classes=1,
        freeze_encoder=False,
        n_rois=450,
        crop_size=(450, 160),
        learning_rate=1e-4,
        batch_size=2,
        num_epochs=N_EPOCHS,
        patience=5,
    )

    start = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - start

    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"\n{tag} Results:")
    print(f"  MSE: {mse:.4f}")
    print(f"  MAE: {mae:.4f}")
    print(f"  R2: {r2:.4f}")
    print(f"  Time: {train_time:.1f}s")
    print(f"  Pred: {y_pred}")
    print(f"  True: {y_test}")

    return {"mse": mse, "mae": mae, "r2": r2, "time": train_time}


def main():
    print("="*60)
    print("Brain-JEPA AGE REGRESSION TEST")
    print("="*60)

    X, y = load_data()

    r_pre = test_regression(X, y, use_pretrained=True)
    r_rnd = test_regression(X, y, use_pretrained=False)

    print(f"\n{'='*60}")
    print("COMPARISON: Pretrained vs Random")
    print(f"{'='*60}")
    diff = r_pre['mae'] - r_rnd['mae']
    print(f"MAE: {r_pre['mae']:.3f} vs {r_rnd['mae']:.3f} (Δ={diff:+.3f})")
    diff_r2 = r_pre['r2'] - r_rnd['r2']
    print(f"R2: {r_pre['r2']:.3f} vs {r_rnd['r2']:.3f} (Δ={diff_r2:+.3f})")


if __name__ == "__main__":
    main()
