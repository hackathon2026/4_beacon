#!/usr/bin/env python
"""LP-FT (Linear Probe then Fine-tune) Training Script for Brain-JEPA.

Based on Kumar et al. (2022) "Fine-tuning can distort pretrained features
and underperform out-of-distribution" (ICLR 2022).

Two-stage training:
1. Linear Probing (LP): Freeze encoder, train only head
2. Fine-tuning (FT): Unfreeze encoder, train all with smaller LR

Usage:
    python scripts/run_benchmark_lpft.py --dataset emofilm --task sex
    python scripts/run_benchmark_lpft.py --dataset lepetitprince --task sex
"""

import argparse
import sys
import time
import yaml
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

# Try to import torch
try:
    import torch
    import torch.nn as nn
    from torch.optim import AdamW
    from torch.utils.data import DataLoader, TensorDataset
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False
    print("Warning: PyTorch not available")


# ============================================================
# Configuration
# ============================================================

RESULTS_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/results")

# LP-FT Hyperparameters (based on Kumar et al. 2022)
LPFT_CONFIG = {
    # Stage 1: Linear Probing
    "lp_epochs": 20,
    "lp_lr": 1e-3,
    "lp_weight_decay": 0.01,
    # Stage 2: Fine-tuning
    "ft_epochs": 30,
    "ft_lr": 1e-4,  # 1/10 of LP LR
    "ft_weight_decay": 0.01,
    # Common
    "batch_size": 8,
    "patience": 15,
}

# Brain-JEPA checkpoint
BRAINJEPA_CHECKPOINT = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"

# Dataset configs
DATASET_CONFIGS = {
    "lepetitprince": {
        "data_dir": "/storage/connectome/kimbo/ds003643",
    },
    "emofilm": {
        "data_dir": "/storage/bigdata/Emo-FilM/brain_data",
    },
}


# ============================================================
# Data Loading
# ============================================================

def load_dataset(dataset_name: str, task: str):
    """Load dataset and prepare data.

    Returns:
        X_raw: List of fMRI data
        y: Labels
        subject_ids: Subject IDs
        affine: Affine matrix
        data_dir: Data directory
    """
    import nibabel as nib

    config = DATASET_CONFIGS[dataset_name]
    data_dir = config["data_dir"]

    if dataset_name == "lepetitprince":
        from beacon.datasets import LePetitPrinceDataset

        print(f"Loading LePetitPrince dataset...")
        ds = LePetitPrinceDataset(data_dir=data_dir, language="EN", expand_runs=True)

        func_dir = Path(data_dir) / "derivatives" / "sub-EN001" / "func"

    elif dataset_name == "emofilm":
        from beacon.datasets import EmoFilMDataset

        print(f"Loading Emo-FilM dataset...")
        ds = EmoFilMDataset(data_dir=data_dir, expand_films=True)

        func_dir = (
            Path(data_dir) / "derivatives" / "preprocessing" / "sub-S01" / "ses-1" / "func"
        )

    else:
        raise ValueError(f"Unknown dataset: {dataset_name}")

    print(f"Total samples: {len(ds)}")

    # Get affine
    nii_files = list(func_dir.glob("*_bold.nii.gz"))
    if not nii_files:
        nii_files = list(func_dir.glob("*_space-MNI*_bold.nii.gz"))
    affine = nib.load(nii_files[0]).affine

    # Collect data
    X_raw = []
    y_values = []
    subject_ids = []

    for i in range(len(ds)):
        fmri, meta = ds[i]
        sex = meta.get("sex")
        age = meta.get("age")

        if task == "sex" and sex is None:
            continue
        if task == "age" and age is None:
            continue

        X_raw.append(fmri)
        subject_ids.append(meta["subject_id"])

        if task == "sex":
            y_values.append(1 if sex == "F" else 0)
        elif task == "age":
            y_values.append(float(age))

    y = np.array(y_values)
    print(f"Loaded {len(X_raw)} samples")

    return X_raw, y, subject_ids, affine, data_dir


# ============================================================
# LP-FT Training
# ============================================================

def train_lpft(
    X_train: List[np.ndarray],
    y_train: np.ndarray,
    X_val: List[np.ndarray],
    y_val: np.ndarray,
    ids_train: List[str],
    ids_val: List[str],
    affine: np.ndarray,
    data_dir: str,
    task: str,
    config: Dict,
    wandb_run=None,
) -> Tuple[Any, Dict]:
    """Train using LP-FT strategy.

    Stage 1 (LP): Freeze encoder, train head
    Stage 2 (FT): Unfreeze encoder, train all with smaller LR

    Returns:
        trained model, training metrics
    """
    from beacon.models.foundation.brain_jepa import BrainJEPAModel

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    is_classification = task == "sex"
    num_classes = 2 if is_classification else 1

    # Create model with pretrained weights
    model = BrainJEPAModel(
        task_type="classification" if is_classification else "regression",
        num_classes=num_classes,
        auto_preprocess=True,
        data_dir=data_dir,
        checkpoint_path=BRAINJEPA_CHECKPOINT,
        batch_size=config["batch_size"],
        learning_rate=config["lp_lr"],  # Will be adjusted per stage
        num_epochs=1,  # We control epochs manually
        patience=config["patience"],
    )

    # Preprocess data using model's internal preprocessing
    print("\nPreprocessing data...")
    X_train_tensor, y_train_tensor = model._prepare_data(
        X_train, y_train, ids_train, affine, is_training=True
    )
    X_val_tensor, y_val_tensor = model._prepare_data(
        X_val, y_val, ids_val, affine, is_training=False
    )

    # Create dataloaders
    train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
    val_dataset = TensorDataset(X_val_tensor, y_val_tensor)

    train_loader = DataLoader(
        train_dataset, batch_size=config["batch_size"], shuffle=True
    )
    val_loader = DataLoader(val_dataset, batch_size=config["batch_size"])

    # Get encoder and create head
    encoder = model._encoder.to(device)
    encoder.eval()  # Start in eval mode

    # Head with BatchNorm for LP stability
    hidden_dim = 768  # Brain-JEPA hidden dim
    head = nn.Sequential(
        nn.BatchNorm1d(hidden_dim),
        nn.Linear(hidden_dim, num_classes if is_classification else 1),
    ).to(device)

    # Loss function
    if is_classification:
        criterion = nn.CrossEntropyLoss()
    else:
        criterion = nn.MSELoss()

    metrics = {"lp_losses": [], "ft_losses": [], "val_metrics": []}

    # ============================================================
    # Stage 1: Linear Probing
    # ============================================================
    print(f"\n{'='*60}")
    print("STAGE 1: Linear Probing (encoder frozen)")
    print(f"{'='*60}")

    # Freeze encoder
    for param in encoder.parameters():
        param.requires_grad = False

    # Only train head
    optimizer = AdamW(
        head.parameters(), lr=config["lp_lr"], weight_decay=config["lp_weight_decay"]
    )

    for epoch in range(config["lp_epochs"]):
        head.train()
        epoch_loss = 0.0

        for batch_x, batch_y in train_loader:
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)

            optimizer.zero_grad()

            # Forward through frozen encoder
            with torch.no_grad():
                features = encoder(batch_x)
                if features.dim() == 3:
                    features = features.mean(dim=1)  # Pool over time

            # Forward through head
            logits = head(features)

            if is_classification:
                loss = criterion(logits, batch_y.long())
            else:
                loss = criterion(logits.squeeze(), batch_y.float())

            loss.backward()
            optimizer.step()

            epoch_loss += loss.item()

        avg_loss = epoch_loss / len(train_loader)
        metrics["lp_losses"].append(avg_loss)

        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(f"  Epoch {epoch+1}/{config['lp_epochs']}: Loss = {avg_loss:.4f}")

        if wandb_run:
            try:
                import wandb
                wandb.log({"lp/loss": avg_loss, "lp/epoch": epoch})
            except:
                pass

    # ============================================================
    # Stage 2: Fine-tuning
    # ============================================================
    print(f"\n{'='*60}")
    print("STAGE 2: Fine-tuning (encoder unfrozen)")
    print(f"{'='*60}")

    # Unfreeze encoder
    for param in encoder.parameters():
        param.requires_grad = True

    # Train all parameters with smaller LR
    optimizer = AdamW(
        list(encoder.parameters()) + list(head.parameters()),
        lr=config["ft_lr"],
        weight_decay=config["ft_weight_decay"],
    )

    best_val_metric = float("-inf") if is_classification else float("inf")
    patience_counter = 0

    for epoch in range(config["ft_epochs"]):
        encoder.train()
        head.train()
        epoch_loss = 0.0

        for batch_x, batch_y in train_loader:
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)

            optimizer.zero_grad()

            # Forward through unfrozen encoder
            features = encoder(batch_x)
            if features.dim() == 3:
                features = features.mean(dim=1)

            logits = head(features)

            if is_classification:
                loss = criterion(logits, batch_y.long())
            else:
                loss = criterion(logits.squeeze(), batch_y.float())

            loss.backward()
            optimizer.step()

            epoch_loss += loss.item()

        avg_loss = epoch_loss / len(train_loader)
        metrics["ft_losses"].append(avg_loss)

        # Validation
        encoder.eval()
        head.eval()
        val_preds = []
        val_targets = []

        with torch.no_grad():
            for batch_x, batch_y in val_loader:
                batch_x = batch_x.to(device)
                features = encoder(batch_x)
                if features.dim() == 3:
                    features = features.mean(dim=1)
                logits = head(features)

                if is_classification:
                    preds = logits.argmax(dim=1).cpu().numpy()
                else:
                    preds = logits.squeeze().cpu().numpy()

                val_preds.extend(preds)
                val_targets.extend(batch_y.numpy())

        val_preds = np.array(val_preds)
        val_targets = np.array(val_targets)

        if is_classification:
            from sklearn.metrics import balanced_accuracy_score
            val_metric = balanced_accuracy_score(val_targets, val_preds)
            metric_name = "bal_acc"
            is_better = val_metric > best_val_metric
        else:
            from sklearn.metrics import mean_absolute_error
            val_metric = mean_absolute_error(val_targets, val_preds)
            metric_name = "mae"
            is_better = val_metric < best_val_metric

        metrics["val_metrics"].append(val_metric)

        if (epoch + 1) % 5 == 0 or epoch == 0:
            print(
                f"  Epoch {epoch+1}/{config['ft_epochs']}: "
                f"Loss = {avg_loss:.4f}, Val {metric_name} = {val_metric:.4f}"
            )

        if wandb_run:
            try:
                import wandb
                wandb.log({
                    "ft/loss": avg_loss,
                    f"ft/val_{metric_name}": val_metric,
                    "ft/epoch": epoch,
                })
            except:
                pass

        # Early stopping
        if is_better:
            best_val_metric = val_metric
            patience_counter = 0
            # Save best model state
            best_encoder_state = {k: v.cpu().clone() for k, v in encoder.state_dict().items()}
            best_head_state = {k: v.cpu().clone() for k, v in head.state_dict().items()}
        else:
            patience_counter += 1
            if patience_counter >= config["patience"]:
                print(f"  Early stopping at epoch {epoch+1}")
                break

    # Load best model
    encoder.load_state_dict(best_encoder_state)
    head.load_state_dict(best_head_state)

    # Wrap encoder and head for prediction
    model._encoder = encoder
    model._head = head
    model._device = device

    return model, metrics


def evaluate_model(model, X_test, y_test, ids_test, affine, task):
    """Evaluate trained model on test set."""
    device = model._device
    encoder = model._encoder.to(device)
    head = model._head.to(device)

    encoder.eval()
    head.eval()

    is_classification = task == "sex"

    # Preprocess
    X_test_tensor, y_test_tensor = model._prepare_data(
        X_test, y_test, ids_test, affine, is_training=False
    )

    test_loader = DataLoader(
        TensorDataset(X_test_tensor, y_test_tensor),
        batch_size=8,
        shuffle=False,
    )

    preds = []
    targets = []

    with torch.no_grad():
        for batch_x, batch_y in test_loader:
            batch_x = batch_x.to(device)
            features = encoder(batch_x)
            if features.dim() == 3:
                features = features.mean(dim=1)
            logits = head(features)

            if is_classification:
                pred = logits.argmax(dim=1).cpu().numpy()
            else:
                pred = logits.squeeze().cpu().numpy()

            preds.extend(pred)
            targets.extend(batch_y.numpy())

    preds = np.array(preds)
    targets = np.array(targets)

    if is_classification:
        from sklearn.metrics import accuracy_score, balanced_accuracy_score
        return {
            "accuracy": accuracy_score(targets, preds),
            "balanced_accuracy": balanced_accuracy_score(targets, preds),
        }
    else:
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
        return {
            "mae": mean_absolute_error(targets, preds),
            "rmse": np.sqrt(mean_squared_error(targets, preds)),
            "r2": r2_score(targets, preds),
        }


# ============================================================
# Main
# ============================================================

def main():
    if not HAS_TORCH:
        print("Error: PyTorch required for LP-FT training")
        sys.exit(1)

    parser = argparse.ArgumentParser(description="LP-FT Training for Brain-JEPA")
    parser.add_argument(
        "--dataset",
        required=True,
        choices=list(DATASET_CONFIGS.keys()),
        help="Dataset to use",
    )
    parser.add_argument(
        "--task",
        required=True,
        choices=["sex", "age"],
        help="Task to run",
    )
    parser.add_argument("--lp-epochs", type=int, default=None, help="LP epochs")
    parser.add_argument("--ft-epochs", type=int, default=None, help="FT epochs")
    parser.add_argument("--batch-size", type=int, default=None, help="Batch size")
    parser.add_argument("--no-wandb", action="store_true", help="Disable W&B")
    args = parser.parse_args()

    # Config
    config = LPFT_CONFIG.copy()
    if args.lp_epochs:
        config["lp_epochs"] = args.lp_epochs
    if args.ft_epochs:
        config["ft_epochs"] = args.ft_epochs
    if args.batch_size:
        config["batch_size"] = args.batch_size

    # W&B
    wandb_run = None
    if not args.no_wandb:
        try:
            import wandb

            wandb_config_path = Path(__file__).parent.parent / "configs" / "wandb.yaml"
            if wandb_config_path.exists():
                with open(wandb_config_path) as f:
                    wandb_settings = yaml.safe_load(f)
                    api_key = wandb_settings.get("api_key")
                    if api_key and api_key != "YOUR_WANDB_API_KEY_HERE":
                        wandb.login(key=api_key)

            wandb_run = wandb.init(
                project="beacon",
                entity="snu-connectome",
                config={"dataset": args.dataset, "task": args.task, "strategy": "lpft", **config},
                name=f"brainjepa_{args.dataset}_{args.task}_lpft",
            )
            print(f"W&B: {wandb_run.url}")
        except Exception as e:
            print(f"W&B init failed: {e}")

    print("=" * 60)
    print("LP-FT Training for Brain-JEPA")
    print("=" * 60)
    print(f"Dataset: {args.dataset}")
    print(f"Task: {args.task}")
    print(f"Config: {config}")

    # Load data
    X_raw, y, subject_ids, affine, data_dir = load_dataset(args.dataset, args.task)

    # Split
    from sklearn.model_selection import train_test_split

    is_classification = args.task == "sex"
    train_idx, test_idx = train_test_split(
        np.arange(len(X_raw)),
        test_size=0.2,
        random_state=42,
        stratify=y if is_classification else None,
    )

    X_train = [X_raw[i] for i in train_idx]
    X_test = [X_raw[i] for i in test_idx]
    y_train = y[train_idx]
    y_test = y[test_idx]
    ids_train = [subject_ids[i] for i in train_idx]
    ids_test = [subject_ids[i] for i in test_idx]

    # Further split train for validation
    train_idx2, val_idx = train_test_split(
        np.arange(len(X_train)),
        test_size=0.15,
        random_state=42,
        stratify=y_train if is_classification else None,
    )

    X_train_final = [X_train[i] for i in train_idx2]
    X_val = [X_train[i] for i in val_idx]
    y_train_final = y_train[train_idx2]
    y_val = y_train[val_idx]
    ids_train_final = [ids_train[i] for i in train_idx2]
    ids_val = [ids_train[i] for i in val_idx]

    print(f"Train: {len(X_train_final)}, Val: {len(X_val)}, Test: {len(X_test)}")

    # Train with LP-FT
    start_time = time.time()
    model, train_metrics = train_lpft(
        X_train_final,
        y_train_final,
        X_val,
        y_val,
        ids_train_final,
        ids_val,
        affine,
        data_dir,
        args.task,
        config,
        wandb_run,
    )
    train_time = time.time() - start_time

    # Evaluate
    print("\n" + "=" * 60)
    print("TEST EVALUATION")
    print("=" * 60)

    test_metrics = evaluate_model(model, X_test, y_test, ids_test, affine, args.task)

    primary = "balanced_accuracy" if is_classification else "mae"
    print(f"Test {primary}: {test_metrics[primary]:.4f}")

    # Log final metrics
    if wandb_run:
        try:
            import wandb
            wandb.log({f"test/{k}": v for k, v in test_metrics.items()})
            wandb.finish()
        except:
            pass

    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    experiment_id = f"brainjepa_lpft_{args.dataset}_{args.task}_{timestamp}"

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    yaml_path = RESULTS_DIR / f"{experiment_id}.yaml"

    result_data = {
        "experiment_id": experiment_id,
        "model": "brainjepa",
        "dataset": args.dataset,
        "task": args.task,
        "strategy": "lpft",
        "test_metrics": test_metrics,
        "train_time_seconds": train_time,
        "config": config,
        "train_metrics": {
            "final_lp_loss": train_metrics["lp_losses"][-1] if train_metrics["lp_losses"] else None,
            "final_ft_loss": train_metrics["ft_losses"][-1] if train_metrics["ft_losses"] else None,
        },
    }

    with open(yaml_path, "w") as f:
        yaml.dump(result_data, f, default_flow_style=False)

    print(f"\nResults saved: {yaml_path}")


if __name__ == "__main__":
    main()
