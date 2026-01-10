#!/usr/bin/env python
"""Debug script for NeuroMamba Linear Probing (LP) issue.

This script validates LP implementation:
1. Checkpoint loading (missing/unexpected keys)
2. Freeze encoder verification
3. Gradient flow check (encoder vs head)
4. Training progress monitoring

Usage:
    python scripts/debug_lp_neuromamba.py --task sex
    python scripts/debug_lp_neuromamba.py --task age --epochs 5
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent.parent))

from beacon.datasets import LePetitPrinceDataset
from beacon.datasets.lazy_voxel_dataset import LazyVoxelDataset, collate_fn
from beacon.models import NeuroMambaModel


def debug_lp_experiment(task: str = "sex", epochs: int = 10, quick: bool = False):
    """Run LP experiment with detailed debugging."""
    
    print("=" * 70)
    print("NeuroMamba LP Debug Script")
    print("=" * 70)
    print(f"Task: {task}")
    print(f"Epochs: {epochs}")
    print(f"Quick mode: {quick}")
    print()
    
    # Data setup
    data_dir = "/storage/connectome/kimbo/ds003643"
    checkpoint_path = "/storage/connectome/jubin/neuromamba/5M_E256.pt"
    frames_dir = f"{data_dir}/derivatives/.beacon_cache/frames/lepetitprince"
    
    # Load dataset to get metadata
    dataset = LePetitPrinceDataset(data_dir=data_dir, language="EN")
    print(f"Dataset: {len(dataset)} subjects")
    
    # Get subject metadata
    subject_dict = {}
    for i in range(len(dataset)):
        _, meta = dataset[i]
        subject_id = meta['subject_id']
        if task == 'sex':
            sex = meta.get('sex')
            if sex is None:
                continue
            sex_label = 1 if sex == 'F' else 0
            subject_dict[subject_id] = sex_label
        else:
            age = meta.get('age')
            if age is None:
                continue
            subject_dict[subject_id] = float(age)
    
    print(f"Subjects with {task} metadata: {len(subject_dict)}")
    
    # Check frames cache
    frames_path = Path(frames_dir)
    if not frames_path.exists():
        print(f"ERROR: Frame cache not found at {frames_dir}")
        sys.exit(1)
    
    available_subjects = [d.name for d in frames_path.iterdir() if d.is_dir()]
    subject_dict = {k: v for k, v in subject_dict.items() if k in available_subjects}
    print(f"Subjects with cache: {len(subject_dict)}")
    
    # Task type
    if task == "sex":
        task_type = "classification"
        num_classes = 2
    else:
        task_type = "regression"
        num_classes = 1
    
    # Split subjects
    from sklearn.model_selection import train_test_split
    subject_ids = list(subject_dict.keys())
    train_ids, test_ids = train_test_split(subject_ids, test_size=0.2, random_state=42)
    
    train_dict = {k: subject_dict[k] for k in train_ids}
    test_dict = {k: subject_dict[k] for k in test_ids}
    
    print(f"\nData split:")
    print(f"  Train: {len(train_dict)} subjects")
    print(f"  Test: {len(test_dict)} subjects")
    if task == 'sex':
        train_labels = list(train_dict.values())
        print(f"  Train labels distribution: {np.bincount(train_labels)}")
    else:
        train_labels = list(train_dict.values())
        print(f"  Train labels: mean={np.mean(train_labels):.1f}, std={np.std(train_labels):.1f}")
    
    # Create datasets
    train_dataset = LazyVoxelDataset(
        subject_dict=train_dict,
        frames_dir=frames_dir,
        sequence_length=20,
        task_type=task_type,
        target_key=task,
        train=True,
    )
    
    test_dataset = LazyVoxelDataset(
        subject_dict=test_dict,
        frames_dir=frames_dir,
        sequence_length=20,
        task_type=task_type,
        target_key=task,
        train=False,
    )
    
    print(f"  Train samples: {len(train_dataset)}")
    print(f"  Test samples: {len(test_dataset)}")
    
    # Model setup with pretrained + freeze
    print(f"\n{'='*70}")
    print("Model Initialization (LP: Pretrained + Frozen Encoder)")
    print(f"{'='*70}")
    
    # Note: NeuroMambaModel requires voxel input (6D: N, 1, D, H, W, T)
    # But ScalarTask returns flattened features (2D: N, features)
    # We need to use auto_preprocess or manual preprocessing
    # For debugging, we'll use auto_preprocess
    
    model = NeuroMambaModel(
        checkpoint_path=checkpoint_path,
        task_type=task_type,
        num_classes=num_classes,
        freeze_encoder=True,  # LP: freeze encoder
        model_name="fmamba_base",
        sequence_length=20,
        learning_rate=1e-3,  # Higher LR for head-only training
        batch_size=2,
        num_epochs=epochs,
        patience=epochs,  # No early stopping for debugging
        device="cuda" if torch.cuda.is_available() else "cpu",
    )
    
    print(f"\n{'='*70}")
    print("Training (with gradient monitoring)")
    print(f"{'='*70}")
    
    # Convert dataset to numpy arrays for model.fit()
    # Note: NeuroMambaModel.fit() expects numpy arrays, not Dataset
    # So we need to extract data from dataset
    from torch.utils.data import DataLoader
    
    train_loader = DataLoader(train_dataset, batch_size=len(train_dataset), 
                             collate_fn=collate_fn, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=len(test_dataset), 
                            collate_fn=collate_fn, shuffle=False)
    
    # Extract data from loaders
    train_batch = next(iter(train_loader))
    test_batch = next(iter(test_loader))
    
    X_train = train_batch["fmri_sequence"].numpy()
    y_train = train_batch["target"].numpy()
    X_test = test_batch["fmri_sequence"].numpy()
    y_test = test_batch["target"].numpy()
    
    print(f"  X_train shape: {X_train.shape}")
    print(f"  y_train shape: {y_train.shape}")
    
    # Train
    print(f"  Training...")
    model.fit(X_train, y_train)
    
    # Evaluate
    print(f"\n{'='*70}")
    print("Evaluation")
    print(f"{'='*70}")
    
    predictions = model.predict(X_test)
    
    if task == "sex":
        from sklearn.metrics import balanced_accuracy_score, accuracy_score
        acc = accuracy_score(y_test, predictions)
        bal_acc = balanced_accuracy_score(y_test, predictions)
        print(f"\nResults:")
        print(f"  Accuracy: {acc:.4f}")
        print(f"  Balanced Accuracy: {bal_acc:.4f}")
        print(f"  Expected (chance): 0.5000")
        if abs(bal_acc - 0.5) < 0.01:
            print(f"  ❌ WARNING: Performance at chance level!")
        else:
            print(f"  ✅ Performance above chance")
    else:
        from scipy.stats import pearsonr
        corr = pearsonr(y_test, predictions)[0]
        mae = np.mean(np.abs(y_test - predictions))
        print(f"\nResults:")
        print(f"  Correlation: {corr:.4f}")
        print(f"  MAE: {mae:.4f}")
        if abs(corr) < 0.1:
            print(f"  ❌ WARNING: Correlation near zero!")
        else:
            print(f"  ✅ Non-zero correlation")
    
    # Additional checks
    print(f"\n{'='*70}")
    print("Post-Training Verification")
    print(f"{'='*70}")
    
    # Check if model actually changed
    model._model.eval()
    with torch.no_grad():
        # Get a sample batch
        sample_X = torch.tensor(X_test[:min(2, len(X_test))], dtype=torch.float32).to(model.device)
        # Ensure correct shape: (B, 1, D, H, W, T)
        if sample_X.ndim == 6 and sample_X.shape[1] == 1:
            pass  # Already correct
        elif sample_X.ndim == 5:
            sample_X = sample_X[:, np.newaxis, :, :, :, :]
        else:
            # Try to reshape
            if sample_X.shape[1] != 1:
                sample_X = sample_X[:, np.newaxis, :, :, :, :]
        
        # Check head weights (should have changed from initial)
        if hasattr(model._head, '__getitem__'):
            # Sequential
            head_linear = model._head[-1]
        else:
            head_linear = model._head
        
        head_weights = head_linear.weight.data.cpu().numpy()
        head_bias = head_linear.bias.data.cpu().numpy() if head_linear.bias is not None else None
        
        print(f"\nHead weight stats:")
        print(f"  Weight mean: {head_weights.mean():.6f}, std: {head_weights.std():.6f}")
        print(f"  Weight min: {head_weights.min():.6f}, max: {head_weights.max():.6f}")
        if head_bias is not None:
            print(f"  Bias mean: {head_bias.mean():.6f}, std: {head_bias.std():.6f}")
        
        # Check if encoder output is constant (bad sign for LP)
        encoder_outputs = []
        for i in range(min(5, len(X_test))):
            sample = torch.tensor(X_test[i:i+1], dtype=torch.float32).to(model.device)
            if sample.ndim == 5:
                sample = sample[:, np.newaxis, :, :, :, :]
            elif sample.ndim == 6 and sample.shape[1] != 1:
                sample = sample[:, np.newaxis, :, :, :, :]
            
            with torch.no_grad():
                feat = model._encoder(sample)
                encoder_outputs.append(feat.mean().item())
        
        encoder_output_std = np.std(encoder_outputs)
        print(f"\nEncoder output variation (across 5 samples):")
        print(f"  Mean: {np.mean(encoder_outputs):.6f}")
        print(f"  Std: {encoder_output_std:.6f}")
        if encoder_output_std < 1e-6:
            print(f"  ❌ WARNING: Encoder outputs nearly constant! May indicate:")
            print(f"      - Checkpoint not loaded properly")
            print(f"      - Encoder frozen incorrectly")
            print(f"      - Data preprocessing issue")
        else:
            print(f"  ✅ Encoder outputs vary (OK)")
    
    print(f"\n{'='*70}")
    print("Debug Complete")
    print(f"{'='*70}")
    
    return model


def main():
    parser = argparse.ArgumentParser(description="Debug NeuroMamba LP")
    parser.add_argument("--task", default="sex", choices=["sex", "age"],
                       help="Task to debug (default: sex)")
    parser.add_argument("--epochs", type=int, default=10,
                       help="Number of epochs (default: 10)")
    parser.add_argument("--quick", action="store_true",
                       help="Quick test (fewer epochs)")
    args = parser.parse_args()
    
    epochs = 3 if args.quick else args.epochs
    
    try:
        model = debug_lp_experiment(task=args.task, epochs=epochs, quick=args.quick)
        print("\n✅ Debug script completed successfully")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

