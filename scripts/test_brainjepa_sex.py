#!/usr/bin/env python
"""Test Brain-JEPA Sex Classification with pretrained checkpoint."""

import sys
import time
from pathlib import Path
import numpy as np
import gc

sys.path.insert(0, str(Path(__file__).parent.parent))

# Clean up GPU memory before starting
import torch
if torch.cuda.is_available():
    torch.cuda.empty_cache()
    gc.collect()
    # Print GPU info
    print(f"CUDA device: {torch.cuda.current_device()}")
    print(f"GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    print(f"Allocated: {torch.cuda.memory_allocated() / 1e6:.1f} MB")
    print(f"Cached: {torch.cuda.memory_reserved() / 1e6:.1f} MB")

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
        print(f"  [{i+1}/{N_SUBJECTS}] {meta['subject_id']}: sex={meta.get('sex')}")
        roi_ts = extractor.transform(fmri, affine=affine)
        X_list.append(roi_ts)
        y_list.append(1 if meta.get('sex') == 'F' else 0)

    # All subjects should now have (1, 450, 160) shape
    X = np.concatenate(X_list, axis=0)  # (N, 450, 160)
    X = X[:, np.newaxis, :, :]  # (N, 1, 450, 160)
    y = np.array(y_list)

    print(f"X: {X.shape}, y: {y.shape}, class dist: {np.bincount(y)}")
    return X, y


def test_classification(X, y, use_pretrained):
    from beacon.models import BrainJEPAModel
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import balanced_accuracy_score, accuracy_score

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )
    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    checkpoint = CHECKPOINT_PRETRAIN if use_pretrained else None
    tag = "PRETRAINED" if use_pretrained else "RANDOM"
    print(f"\n{'='*50}")
    print(f"Training with {tag} weights")
    print(f"{'='*50}")

    # Check GPU status before model loading
    import subprocess
    print("\n[GPU Status before model creation]")
    subprocess.run(["nvidia-smi", "--query-gpu=index,memory.used,memory.free", "--format=csv"], check=False)
    print()

    # Brain-JEPA original config: 450 ROIs, 160 time
    model = BrainJEPAModel(
        checkpoint_path=checkpoint,
        gradient_mapping_path=GRADIENT_MAPPING,
        task_type="classification",
        num_classes=2,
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
    acc = accuracy_score(y_test, y_pred)
    bal_acc = balanced_accuracy_score(y_test, y_pred)

    print(f"\n{tag} Results:")
    print(f"  Accuracy: {acc:.4f}")
    print(f"  Balanced Accuracy: {bal_acc:.4f}")
    print(f"  Time: {train_time:.1f}s")
    print(f"  Pred: {y_pred}, True: {y_test}")

    return {"acc": acc, "bal_acc": bal_acc, "time": train_time}


def main():
    print("="*60)
    print("Brain-JEPA SEX CLASSIFICATION TEST")
    print("="*60)

    X, y = load_data()

    r_pre = test_classification(X, y, use_pretrained=True)
    r_rnd = test_classification(X, y, use_pretrained=False)

    print(f"\n{'='*60}")
    print("COMPARISON: Pretrained vs Random")
    print(f"{'='*60}")
    diff = r_pre['bal_acc'] - r_rnd['bal_acc']
    print(f"Balanced Acc: {r_pre['bal_acc']:.3f} vs {r_rnd['bal_acc']:.3f} (Δ={diff:+.3f})")


if __name__ == "__main__":
    main()
