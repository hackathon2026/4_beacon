#!/usr/bin/env python
"""Emo-FilM Benchmark Script with W&B Logging.

This script runs benchmarks on the Emo-FilM dataset with:
- Sex/Age classification/regression (scalar tasks)
- Emotion timeseries prediction (timeseries tasks)
- W&B logging for experiment tracking

Usage:
    python scripts/run_benchmark_emofilm.py --model pca_ridge --task sex
    python scripts/run_benchmark_emofilm.py --model brainjepa --task sex --strategy ft
    python scripts/run_benchmark_emofilm.py --model brainjepa --task emotion_good --strategy ft
"""

import argparse
import sys
import time
import yaml
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

# ============================================================
# W&B Setup (PRD 2-Axis Taxonomy 기반)
# ============================================================

def load_wandb_config() -> Dict:
    """Load W&B configuration from configs/wandb.yaml."""
    wandb_config_path = Path(__file__).parent.parent / "configs" / "wandb.yaml"
    if wandb_config_path.exists():
        with open(wandb_config_path) as f:
            return yaml.safe_load(f)
    return {}


def get_task_taxonomy(task: str, wandb_config: Dict) -> Dict[str, str]:
    """Get output_type and complexity for a task from PRD taxonomy.

    Args:
        task: Task name (e.g., 'sex', 'emotion_good')
        wandb_config: W&B config dict with task_taxonomy

    Returns:
        Dict with output_type, complexity, metric
    """
    task_taxonomy = wandb_config.get("task_taxonomy", {})

    # Direct lookup
    if task in task_taxonomy:
        return task_taxonomy[task]

    # Fallback for emotion_* tasks
    if task.startswith("emotion_"):
        return {
            "output_type": "timeseries",
            "complexity": "affective",
            "metric": "correlation",
        }

    # Default fallback
    return {
        "output_type": "scalar",
        "complexity": "demographic",
        "metric": "accuracy",
    }


def get_model_architecture(model: str, wandb_config: Dict) -> Dict[str, str]:
    """Get architecture info for a model.

    Args:
        model: Model name (e.g., 'pca_ridge', 'brainjepa')
        wandb_config: W&B config dict with model_architecture

    Returns:
        Dict with type, architecture, input
    """
    model_arch = wandb_config.get("model_architecture", {})

    # Normalize model name (brainjepa -> brain_jepa)
    model_key = model.replace("brainjepa", "brain_jepa")

    if model_key in model_arch:
        return model_arch[model_key]

    # Default fallback
    return {
        "type": "foundation",
        "architecture": "arch:unknown",
        "input": "voxel",
    }


def generate_run_name(config: Dict, wandb_config: Dict) -> str:
    """Generate PRD-aligned run name.

    Format: {model}_{input}_{dataset}_{output_type}-{complexity}_{strategy}

    Examples:
        - brain_jepa_roi_emofilm_scalar-demo_ft
        - pca_ridge_voxel_emofilm_ts-aff_baseline
    """
    model = config["model"].replace("brainjepa", "brain_jepa")
    dataset = config["dataset"]
    task = config["task"]
    strategy = config.get("strategy", "baseline")

    # Get taxonomy
    taxonomy = get_task_taxonomy(task, wandb_config)
    arch_info = get_model_architecture(config["model"], wandb_config)

    # Abbreviate output_type
    output_abbrev = {
        "scalar": "scalar",
        "timeseries": "ts",
        "event": "event",
    }
    output_type = output_abbrev.get(taxonomy["output_type"], taxonomy["output_type"])

    # Abbreviate complexity
    complexity_abbrev = {
        "demographic": "demo",
        "perceptual": "perc",
        "semantic": "sem",
        "affective": "aff",
        "narrative": "narr",
    }
    complexity = complexity_abbrev.get(taxonomy["complexity"], taxonomy["complexity"])

    # Get input type
    input_type = arch_info.get("input", "voxel")

    # Map strategy for naming
    strategy_map = {
        "scratch": "scratch",
        "ft": "ft",
        "lpft": "lpft",
        "baseline": "baseline",
    }
    strategy_name = strategy_map.get(strategy, strategy)

    # PCA Ridge is always baseline
    if model == "pca_ridge":
        strategy_name = "baseline"

    return f"{model}_{input_type}_{dataset}_{output_type}-{complexity}_{strategy_name}"


def generate_run_tags(config: Dict, wandb_config: Dict, phase: str = "full") -> List[str]:
    """Generate PRD-aligned tags for W&B run.

    Tag categories:
        1. Model type: baseline, foundation
        2. Architecture: arch:predictive, arch:multiscale, etc.
        3. Input: input:roi, input:voxel
        4. Output type: output:scalar, output:timeseries, output:event
        5. Complexity: complexity:demographic, etc.
        6. Strategy: strategy:baseline, strategy:ft, etc.
        7. Phase: phase:test, phase:full, etc.

    Args:
        config: Run configuration
        wandb_config: W&B config with taxonomy mappings
        phase: Experiment phase (test, debug, full, ablation)

    Returns:
        List of tag strings
    """
    tags = []

    # Get taxonomy and architecture info
    taxonomy = get_task_taxonomy(config["task"], wandb_config)
    arch_info = get_model_architecture(config["model"], wandb_config)

    # 1. Model type
    tags.append(arch_info.get("type", "foundation"))

    # 2. Architecture pattern
    tags.append(arch_info.get("architecture", "arch:unknown"))

    # 3. Input type
    input_type = arch_info.get("input", "voxel")
    tags.append(f"input:{input_type}")

    # 4. Output type
    tags.append(f"output:{taxonomy['output_type']}")

    # 5. Target complexity
    tags.append(f"complexity:{taxonomy['complexity']}")

    # 6. Training strategy
    strategy = config.get("strategy", "scratch")
    if config["model"] == "pca_ridge":
        strategy = "baseline"
    tags.append(f"strategy:{strategy}")

    # 7. Experiment phase
    tags.append(f"phase:{phase}")

    # 8. Dataset and task (for easy filtering)
    tags.append(config["dataset"])
    tags.append(config["task"])

    # 9. Explicit model name (foundation model 간 구분)
    model_name = config["model"].replace("brainjepa", "brain_jepa")
    tags.append(f"model:{model_name}")

    return tags


def generate_run_group(config: Dict, analysis_type: str = "strategy_comparison") -> str:
    """Generate W&B group name for related experiments.

    Format: {dataset}_{task}_{analysis_type}

    Args:
        config: Run configuration
        analysis_type: Type of analysis (strategy_comparison, model_comparison, etc.)

    Returns:
        Group name string
    """
    return f"{config['dataset']}_{config['task']}_{analysis_type}"


def setup_wandb(
    config: Dict,
    project: str = "beacon",
    entity: str = "snu-connectome",
    phase: str = "full",
    group_type: str = "strategy_comparison",
):
    """Initialize W&B with PRD-aligned naming and tags.

    Args:
        config: Run configuration dict
        project: W&B project name
        entity: W&B entity (team/user)
        phase: Experiment phase (test, debug, full, ablation)
        group_type: Group type for related experiments

    Returns:
        wandb run object or None if wandb not available
    """
    try:
        import wandb

        # Load W&B config
        wandb_config = load_wandb_config()

        # Get API key
        api_key = wandb_config.get("api_key")
        if api_key and api_key != "YOUR_WANDB_API_KEY_HERE":
            wandb.login(key=api_key)
            project = wandb_config.get("project", project)
            entity = wandb_config.get("entity", entity)

        # Generate PRD-aligned run name
        run_name = generate_run_name(config, wandb_config)

        # Generate PRD-aligned tags
        tags = generate_run_tags(config, wandb_config, phase=phase)

        # Generate group name
        group = generate_run_group(config, group_type)

        # Add taxonomy info to config for W&B dashboard
        taxonomy = get_task_taxonomy(config["task"], wandb_config)
        arch_info = get_model_architecture(config["model"], wandb_config)

        enhanced_config = {
            **config,
            "prd_output_type": taxonomy["output_type"],
            "prd_complexity": taxonomy["complexity"],
            "prd_architecture": arch_info.get("architecture", "unknown"),
            "prd_input_type": arch_info.get("input", "unknown"),
            "prd_primary_metric": taxonomy.get("metric", "accuracy"),
        }

        run = wandb.init(
            project=project,
            entity=entity,
            config=enhanced_config,
            name=run_name,
            tags=tags,
            group=group,
            reinit=True,
        )

        print(f"\nW&B Run Initialized:")
        print(f"  Name: {run_name}")
        print(f"  Tags: {tags}")
        print(f"  Group: {group}")
        print(f"  URL: {run.url}")

        return run

    except ImportError:
        print("Warning: wandb not installed. Logging disabled.")
        return None
    except Exception as e:
        print(f"Warning: W&B init failed: {e}. Logging disabled.")
        return None


def log_metrics(run, metrics: Dict, step: Optional[int] = None, prefix: str = ""):
    """Log metrics to W&B.

    Args:
        run: wandb run object
        metrics: Dict of metric_name -> value
        step: Optional step number
        prefix: Optional prefix for metric names (e.g., "train/", "val/")
    """
    if run is None:
        return

    import wandb

    log_dict = {}
    for k, v in metrics.items():
        if isinstance(v, (int, float, np.floating, np.integer)):
            log_dict[f"{prefix}{k}"] = float(v)

    if step is not None:
        wandb.log(log_dict, step=step)
    else:
        wandb.log(log_dict)


# ============================================================
# Configuration
# ============================================================

DATASET_CONFIG = {
    "data_dir": "/storage/bigdata/Emo-FilM/brain_data",
    "annotation_dir": "/storage/bigdata/Emo-FilM/annotations/derivatives",
    "id": "Emo-FilM",
    "tr": 1.3,
}

RESULTS_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/results")

EVAL_CONFIG = {
    "test_size": 0.2,
    "n_folds": 5,
    "random_state": 42,
}

MODEL_CONFIGS = {
    "pca_ridge": {
        "n_components": 50,
    },
    "brainjepa": {
        "sequence_length": 20,
        "num_epochs": 50,
        "batch_size": 4,
        "learning_rate": 1e-4,
        "patience": 10,
        "freeze_encoder": False,
    },
}

# Brain-JEPA checkpoint
BRAINJEPA_CHECKPOINT = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"


# ============================================================
# Data Loading
# ============================================================

def load_emofilm_dataset(task: str = "sex"):
    """Load Emo-FilM dataset.

    Args:
        task: Task type ('sex', 'age', 'emotion_*')

    Returns:
        X_raw, y, subject_ids, affine, data_dir
    """
    import nibabel as nib
    from beacon.datasets import EmoFilMDataset

    data_dir = DATASET_CONFIG["data_dir"]
    expand_films = task.startswith("emotion_")

    print(f"Loading Emo-FilM dataset from {data_dir}...")
    ds = EmoFilMDataset(data_dir=data_dir, expand_films=expand_films)
    print(f"  Total samples: {len(ds)}")

    # Get affine from first subject
    func_dir = (
        Path(data_dir) / "derivatives" / "preprocessing" / "sub-S01" / "ses-1" / "func"
    )
    nii_files = list(func_dir.glob("*_space-MNI*_bold.nii.gz"))
    affine = nib.load(nii_files[0]).affine

    # Collect data
    X_raw = []
    y_values = []
    subject_ids = []
    films = []

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subj_id = meta["subject_id"]
        sex = meta.get("sex")
        age = meta.get("age")
        film = meta.get("film")

        # Skip if missing required data
        if task == "sex" and sex is None:
            continue
        if task == "age" and age is None:
            continue

        X_raw.append(fmri)
        subject_ids.append(subj_id)
        films.append(film)

        if task == "sex":
            y_values.append(1 if sex == "F" else 0)
        elif task == "age":
            y_values.append(float(age))
        elif task.startswith("emotion_"):
            # Emotion target will be loaded separately
            y_values.append(0)  # Placeholder

    y = np.array(y_values)

    print(f"Loaded {len(X_raw)} samples")
    if task == "sex":
        print(f"  Sex distribution: M={np.sum(y==0)}, F={np.sum(y==1)}")

    return X_raw, y, subject_ids, films, affine, data_dir, ds


def load_emofilm_pt(
    task: str = "sex",
    processed_dir: Optional[str] = None,
) -> Dict[str, Any]:
    """Load pre-processed Emo-FilM .pt files.

    This is the memory-efficient way to load data for BrainJEPA.
    ROI extraction is done once during preprocessing.

    Args:
        task: Task type ('sex' or 'age')
        processed_dir: Directory containing .pt files. If None, uses default.

    Returns:
        Dict with train/valid/test splits, each containing (X, y) tensors.
    """
    import torch

    if processed_dir is None:
        processed_dir = f"/scratch/connectome/kimbo/beacon-benchmark/data/processed/emofilm_{task}_1film"

    processed_path = Path(processed_dir)

    if not processed_path.exists():
        raise FileNotFoundError(
            f"Pre-processed data not found at {processed_dir}. "
            f"Run 'python scripts/preprocess_emofilm_for_brainjepa.py --task {task}' first."
        )

    print(f"Loading pre-processed Emo-FilM from {processed_dir}...")

    splits = {}
    for split in ["train", "valid", "test"]:
        x_file = processed_path / f"emofilm450_{split}_x.pt"
        y_file = processed_path / f"emofilm450_{split}_y.pt"

        if not x_file.exists() or not y_file.exists():
            raise FileNotFoundError(f"Missing {split} files in {processed_dir}")

        X = torch.load(x_file)
        y = torch.load(y_file)

        splits[split] = {"X": X, "y": y}
        print(f"  {split}: X={X.shape}, y={y.shape}")

    return splits


def load_emotion_targets(
    ds, films: List[str], target: str, X_raw: List[np.ndarray]
) -> np.ndarray:
    """Load emotion annotation targets aligned to fMRI.

    Args:
        ds: EmoFilMDataset instance
        films: List of film names for each sample
        target: Emotion variable name (e.g., 'Good', 'Happiness')
        X_raw: List of fMRI arrays to get n_trs

    Returns:
        y: aligned emotion targets, shape (n_samples, n_trs)
    """
    y_list = []

    for i, (film, fmri) in enumerate(zip(films, X_raw)):
        n_trs = fmri.shape[0]  # (T, X, Y, Z)
        aligned = ds.get_emotion_annotation(film, target, n_trs=n_trs)
        y_list.append(aligned)

    return y_list


# ============================================================
# Model Factory
# ============================================================

def create_model(
    model_name: str,
    task_type: str,
    config: Dict,
    strategy: str = "scratch",
    data_dir: str = None,
    output_len: int = None,  # For timeseries tasks
    num_outputs: int = 1,     # For multi-target timeseries
):
    """Create model instance.

    Args:
        model_name: Model name ('pca_ridge', 'brainjepa')
        task_type: Task type ('sex', 'age', 'emotion_*')
        config: Model configuration
        strategy: Training strategy ('scratch', 'ft', 'lpft')
        data_dir: Data directory for preprocessing
        output_len: Target sequence length for timeseries tasks
        num_outputs: Number of output features per timestep

    Returns:
        Model instance
    """
    is_classification = task_type in ["sex"]
    is_timeseries = task_type.startswith("emotion_ts_")  # emotion_ts_good, emotion_ts_valence
    num_classes = 2 if task_type == "sex" else 1

    if model_name == "pca_ridge":
        from beacon.models.baselines import PCARidgeBaseline

        if is_timeseries:
            raise ValueError(
                "PCA Ridge cannot do timeseries prediction. "
                "Use BrainJEPA with task_type='timeseries' instead."
            )

        return PCARidgeBaseline(**config)

    elif model_name == "brainjepa":
        from beacon.models.foundation.brain_jepa import BrainJEPAModel

        model_config = config.copy()

        # Set strategy-specific options
        if strategy == "scratch":
            model_config["checkpoint_path"] = None
            model_config["freeze_encoder"] = False
        elif strategy == "ft":
            model_config["checkpoint_path"] = BRAINJEPA_CHECKPOINT
            model_config["freeze_encoder"] = False
        elif strategy == "lpft":
            # LP-FT requires special handling in training loop
            model_config["checkpoint_path"] = BRAINJEPA_CHECKPOINT
            model_config["freeze_encoder"] = True  # Will be unfrozen later

        # Determine task type for model
        if is_timeseries:
            model_task_type = "timeseries"
            if output_len is None:
                raise ValueError("output_len is required for timeseries tasks")
            model_config["output_len"] = output_len
            model_config["num_classes"] = num_outputs  # Output features per timestep
            model_config["seq2seq_wrapper"] = "cross_attention"
        elif is_classification:
            model_task_type = "classification"
            model_config["num_classes"] = num_classes
        else:
            model_task_type = "regression"
            model_config["num_classes"] = 1

        return BrainJEPAModel(
            task_type=model_task_type,
            auto_preprocess=True,
            data_dir=data_dir,
            **model_config,
        )

    else:
        raise ValueError(f"Unknown model: {model_name}")


# ============================================================
# Preprocessing
# ============================================================

def preprocess_for_baselines(X_raw: List) -> np.ndarray:
    """Preprocess fMRI for baseline models (temporal mean + flatten)."""
    from scipy.ndimage import zoom

    mean_fmris = []
    shapes = []
    for fmri in X_raw:
        mean_fmri = np.mean(fmri, axis=0)  # (X, Y, Z)
        mean_fmris.append(mean_fmri)
        shapes.append(mean_fmri.shape)

    # Resample if needed
    unique_shapes = list(set(shapes))
    if len(unique_shapes) > 1:
        from collections import Counter

        target_shape = Counter(shapes).most_common(1)[0][0]
        print(f"  Resampling to {target_shape}")

        resampled = []
        for mean_fmri in mean_fmris:
            if mean_fmri.shape != target_shape:
                zoom_factors = tuple(t / s for t, s in zip(target_shape, mean_fmri.shape))
                mean_fmri = zoom(mean_fmri.astype(np.float64), zoom_factors, order=1)
            resampled.append(mean_fmri)
        mean_fmris = resampled

    return np.stack([mf.flatten() for mf in mean_fmris])


# ============================================================
# Evaluation with Pre-processed .pt Files
# ============================================================

def run_evaluation_pt(
    model_name: str,
    task_type: str,
    splits: Dict[str, Dict],
    config: Dict,
    strategy: str = "scratch",
    wandb_run=None,
) -> Dict[str, Any]:
    """Run evaluation using pre-processed .pt files.

    This is the memory-efficient path for BrainJEPA evaluation.

    Args:
        model_name: Model name ('brainjepa')
        task_type: Task type ('sex', 'age')
        splits: Dict with train/valid/test, each containing X and y tensors
        config: Model configuration
        strategy: Training strategy ('scratch', 'ft', 'lpft')
        wandb_run: W&B run object

    Returns:
        Dict with evaluation results
    """
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset
    from sklearn.metrics import (
        accuracy_score,
        balanced_accuracy_score,
        mean_absolute_error,
        mean_squared_error,
        r2_score,
    )

    is_classification = task_type == "sex"

    print(f"\n{'='*60}")
    print(f"EVALUATION (PT): {model_name.upper()} - {task_type.upper()} - {strategy.upper()}")
    print(f"{'='*60}")

    # Get data from splits
    X_train, y_train = splits["train"]["X"], splits["train"]["y"]
    X_val, y_val = splits["valid"]["X"], splits["valid"]["y"]
    X_test, y_test = splits["test"]["X"], splits["test"]["y"]

    print(f"  Train: {X_train.shape[0]} samples")
    print(f"  Valid: {X_val.shape[0]} samples")
    print(f"  Test: {X_test.shape[0]} samples")

    # Ensure tensors have correct shape: (N, 450, T) -> (N, 1, 450, T)
    if X_train.dim() == 3:
        X_train = X_train.unsqueeze(1)
        X_val = X_val.unsqueeze(1)
        X_test = X_test.unsqueeze(1)

    # Device setup
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"  Device: {device}")

    # Create model
    if model_name != "brainjepa":
        raise ValueError(f"--use-pt only supports brainjepa, got {model_name}")

    from beacon.models.foundation.brain_jepa import BrainJEPAModel

    model_config = config.copy()
    batch_size = model_config.get("batch_size", 4)
    num_epochs = model_config.get("num_epochs", 50)
    learning_rate = model_config.get("learning_rate", 1e-4)
    patience = model_config.get("patience", 10)

    # Set strategy-specific options
    if strategy == "scratch":
        checkpoint_path = None
        freeze_encoder = False
    elif strategy == "ft":
        checkpoint_path = BRAINJEPA_CHECKPOINT
        freeze_encoder = False
    elif strategy == "lpft":
        checkpoint_path = BRAINJEPA_CHECKPOINT
        freeze_encoder = True  # Will be unfrozen later

    # Create BrainJEPA model
    model = BrainJEPAModel(
        checkpoint_path=checkpoint_path,
        task_type="classification" if is_classification else "regression",
        num_classes=2 if is_classification else 1,
        freeze_encoder=freeze_encoder,
        learning_rate=learning_rate,
        batch_size=batch_size,
        num_epochs=num_epochs,
        patience=patience,
        auto_preprocess=False,  # Already have ROI data
    )

    # Create data loaders
    train_dataset = TensorDataset(X_train, y_train)
    val_dataset = TensorDataset(X_val, y_val)
    test_dataset = TensorDataset(X_test, y_test)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=4)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=4)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False, num_workers=4)

    # Build and train model using internal fit logic
    print("\nTraining model...")
    start_time = time.time()

    # Convert tensors back to numpy for BrainJEPAModel.fit()
    model.fit(X_train.numpy(), y_train.numpy())

    train_time = time.time() - start_time
    print(f"  Training time: {train_time:.1f}s")

    # Evaluate
    print("\nEvaluating...")

    # Validation
    y_val_pred = model.predict(X_val.numpy())
    if is_classification:
        val_metrics = {
            "accuracy": accuracy_score(y_val.numpy(), y_val_pred),
            "balanced_accuracy": balanced_accuracy_score(y_val.numpy(), y_val_pred),
        }
        print(f"  Val Bal Acc: {val_metrics['balanced_accuracy']:.4f}")
    else:
        val_metrics = {
            "mae": mean_absolute_error(y_val.numpy(), y_val_pred),
            "rmse": np.sqrt(mean_squared_error(y_val.numpy(), y_val_pred)),
            "r2": r2_score(y_val.numpy(), y_val_pred),
        }
        print(f"  Val MAE: {val_metrics['mae']:.2f}")

    log_metrics(wandb_run, val_metrics, prefix="val/")

    # Test
    y_test_pred = model.predict(X_test.numpy())
    if is_classification:
        test_metrics = {
            "accuracy": accuracy_score(y_test.numpy(), y_test_pred),
            "balanced_accuracy": balanced_accuracy_score(y_test.numpy(), y_test_pred),
        }
        print(f"  Test Bal Acc: {test_metrics['balanced_accuracy']:.4f}")
    else:
        test_metrics = {
            "mae": mean_absolute_error(y_test.numpy(), y_test_pred),
            "rmse": np.sqrt(mean_squared_error(y_test.numpy(), y_test_pred)),
            "r2": r2_score(y_test.numpy(), y_test_pred),
        }
        print(f"  Test MAE: {test_metrics['mae']:.2f}")

    log_metrics(wandb_run, test_metrics, prefix="test/")

    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    primary = "balanced_accuracy" if is_classification else "mae"
    print(f"  Val: {primary} = {val_metrics[primary]:.4f}")
    print(f"  Test: {primary} = {test_metrics[primary]:.4f}")

    return {
        "cv_metrics": val_metrics,  # Use val as "CV" equivalent
        "cv_std": {k: 0.0 for k in val_metrics},  # No CV, so std=0
        "test_metrics": test_metrics,
        "fold_results": [val_metrics],
        "n_train": len(X_train),
        "n_test": len(X_test),
        "train_time": train_time,
    }


# ============================================================
# Evaluation (Original - High Memory)
# ============================================================

def run_evaluation(
    model_name: str,
    task_type: str,
    X_raw: List,
    y: np.ndarray,
    subject_ids: List[str],
    affine: np.ndarray,
    config: Dict,
    strategy: str = "scratch",
    data_dir: str = None,
    wandb_run=None,
) -> Dict[str, Any]:
    """Run standard evaluation with CV and test split."""
    from sklearn.model_selection import train_test_split, StratifiedKFold, KFold
    from sklearn.metrics import (
        accuracy_score,
        balanced_accuracy_score,
        mean_absolute_error,
        mean_squared_error,
        r2_score,
    )

    is_classification = task_type in ["sex"]
    n_samples = len(X_raw)
    indices = np.arange(n_samples)

    print(f"\n{'='*60}")
    print(f"EVALUATION: {model_name.upper()} - {task_type.upper()} - {strategy.upper()}")
    print(f"{'='*60}")

    # Split
    if is_classification:
        train_idx, test_idx = train_test_split(
            indices,
            test_size=EVAL_CONFIG["test_size"],
            random_state=EVAL_CONFIG["random_state"],
            stratify=y,
        )
    else:
        train_idx, test_idx = train_test_split(
            indices,
            test_size=EVAL_CONFIG["test_size"],
            random_state=EVAL_CONFIG["random_state"],
        )

    X_pool = [X_raw[i] for i in train_idx]
    X_test = [X_raw[i] for i in test_idx]
    y_pool = y[train_idx]
    y_test = y[test_idx]
    ids_pool = [subject_ids[i] for i in train_idx]
    ids_test = [subject_ids[i] for i in test_idx]

    # Preprocess for baseline
    use_baseline_format = model_name == "pca_ridge"
    if use_baseline_format:
        print("  Preprocessing for baseline...")
        X_pool = preprocess_for_baselines(X_pool)
        X_test = preprocess_for_baselines(X_test)

    print(f"Train: {len(X_pool)}, Test: {len(X_test)}")

    # CV
    print(f"\n--- {EVAL_CONFIG['n_folds']}-Fold CV ---")

    if is_classification:
        cv = StratifiedKFold(
            n_splits=EVAL_CONFIG["n_folds"],
            shuffle=True,
            random_state=EVAL_CONFIG["random_state"],
        )
        cv_splits = list(cv.split(X_pool, y_pool))
    else:
        cv = KFold(
            n_splits=EVAL_CONFIG["n_folds"],
            shuffle=True,
            random_state=EVAL_CONFIG["random_state"],
        )
        cv_splits = list(cv.split(X_pool))

    fold_results = []
    for fold_idx, (fold_train_idx, fold_val_idx) in enumerate(cv_splits):
        print(f"  Fold {fold_idx + 1}...")

        if use_baseline_format:
            X_fold_train = X_pool[fold_train_idx]
            X_fold_val = X_pool[fold_val_idx]
        else:
            X_fold_train = [X_pool[i] for i in fold_train_idx]
            X_fold_val = [X_pool[i] for i in fold_val_idx]

        y_fold_train = y_pool[fold_train_idx]
        y_fold_val = y_pool[fold_val_idx]
        ids_fold_train = [ids_pool[i] for i in fold_train_idx]
        ids_fold_val = [ids_pool[i] for i in fold_val_idx]

        model = create_model(model_name, task_type, config, strategy, data_dir)

        start = time.time()
        if hasattr(model, "auto_preprocess") and model.auto_preprocess:
            model.fit(X_fold_train, y_fold_train, subject_ids=ids_fold_train, affine=affine)
        else:
            model.fit(X_fold_train, y_fold_train)
        train_time = time.time() - start

        if hasattr(model, "auto_preprocess") and model.auto_preprocess:
            y_pred = model.predict(X_fold_val, subject_ids=ids_fold_val, affine=affine)
        else:
            y_pred = model.predict(X_fold_val)

        if is_classification:
            metrics = {
                "accuracy": accuracy_score(y_fold_val, y_pred),
                "balanced_accuracy": balanced_accuracy_score(y_fold_val, y_pred),
            }
            print(f"    Bal Acc: {metrics['balanced_accuracy']:.4f}")
        else:
            metrics = {
                "mae": mean_absolute_error(y_fold_val, y_pred),
                "rmse": np.sqrt(mean_squared_error(y_fold_val, y_pred)),
                "r2": r2_score(y_fold_val, y_pred),
            }
            print(f"    MAE: {metrics['mae']:.2f}")

        # Log to W&B
        log_metrics(wandb_run, metrics, step=fold_idx, prefix=f"cv/fold{fold_idx+1}/")
        fold_results.append(metrics)

    # Aggregate CV
    cv_metrics = {}
    cv_std = {}
    for key in fold_results[0].keys():
        values = [f[key] for f in fold_results]
        cv_metrics[key] = float(np.mean(values))
        cv_std[key] = float(np.std(values))

    log_metrics(wandb_run, cv_metrics, prefix="cv/mean_")
    log_metrics(wandb_run, cv_std, prefix="cv/std_")

    # Final model on full train pool
    print("\n--- Final Model ---")
    final_model = create_model(model_name, task_type, config, strategy, data_dir)

    start = time.time()
    if hasattr(final_model, "auto_preprocess") and final_model.auto_preprocess:
        final_model.fit(X_pool, y_pool, subject_ids=ids_pool, affine=affine)
    else:
        final_model.fit(X_pool, y_pool)
    final_train_time = time.time() - start

    # Test evaluation
    if hasattr(final_model, "auto_preprocess") and final_model.auto_preprocess:
        y_pred_test = final_model.predict(X_test, subject_ids=ids_test, affine=affine)
    else:
        y_pred_test = final_model.predict(X_test)

    if is_classification:
        test_metrics = {
            "accuracy": accuracy_score(y_test, y_pred_test),
            "balanced_accuracy": balanced_accuracy_score(y_test, y_pred_test),
        }
    else:
        test_metrics = {
            "mae": mean_absolute_error(y_test, y_pred_test),
            "rmse": np.sqrt(mean_squared_error(y_test, y_pred_test)),
            "r2": r2_score(y_test, y_pred_test),
        }

    log_metrics(wandb_run, test_metrics, prefix="test/")

    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    primary = "balanced_accuracy" if is_classification else "mae"
    print(f"  CV: {primary} = {cv_metrics[primary]:.4f} +/- {cv_std[primary]:.4f}")
    print(f"  Test: {primary} = {test_metrics[primary]:.4f}")

    return {
        "cv_metrics": cv_metrics,
        "cv_std": cv_std,
        "test_metrics": test_metrics,
        "fold_results": fold_results,
        "n_train": len(X_pool),
        "n_test": len(X_test),
        "train_time": final_train_time,
    }


# ============================================================
# Timeseries Evaluation (Emotion Prediction)
# ============================================================

def run_timeseries_evaluation(
    model_name: str,
    task_type: str,
    ds,  # EmoFilMDataset
    affine: np.ndarray,
    config: Dict,
    strategy: str = "scratch",
    data_dir: str = None,
    hrf_method: str = "convolve",
    hrf_model: str = "spm",
    wandb_run=None,
) -> Dict[str, Any]:
    """Run timeseries evaluation for emotion prediction.

    This uses EmotionTimeseriesTask for proper HRF correction and
    TR-aligned target preparation.

    Args:
        model_name: Model name ('brainjepa')
        task_type: Task type (e.g., 'emotion_ts_good')
        ds: EmoFilMDataset instance with expand_films=True
        affine: fMRI affine matrix
        config: Model configuration
        strategy: Training strategy ('scratch', 'ft', 'lpft')
        data_dir: Data directory for preprocessing
        hrf_method: HRF correction method ('shift', 'convolve', 'none')
        hrf_model: HRF model for convolution ('spm', 'glover')
        wandb_run: W&B run object

    Returns:
        Dict with evaluation results
    """
    from sklearn.model_selection import train_test_split
    from beacon.tasks.emofilm_emotion import EmotionTimeseriesTask

    # Parse target from task type
    # e.g., 'emotion_ts_good' -> 'Good', 'emotion_ts_valence' -> 'Good'
    target_map = {
        "emotion_ts_good": "Good",
        "emotion_ts_valence": "Good",  # Valence ~ Good in EDA
        "emotion_ts_happiness": "Happiness",
        "emotion_ts_alert": "Alert",
        "emotion_ts_sad": "Sad",
    }
    target = target_map.get(task_type, "Good")

    print(f"\n{'='*60}")
    print(f"TIMESERIES EVALUATION: {model_name.upper()} - {target.upper()}")
    print(f"{'='*60}")
    print(f"  HRF Method: {hrf_method}")
    print(f"  HRF Model: {hrf_model}")
    print(f"  Strategy: {strategy}")

    # Create task with HRF correction
    task = EmotionTimeseriesTask(
        dataset=ds,
        target=target,
        hrf_method=hrf_method,
        hrf_model=hrf_model,
        hrf_delay=5.0,
        normalize_target=True,
    )

    # Prepare data
    print("\nPreparing data with HRF correction...")
    X_list, y_list, meta_list = task.prepare_data(return_metadata=True)

    n_samples = len(X_list)
    print(f"  Total samples: {n_samples}")

    # Get sequence lengths (for model config)
    output_lens = [y.shape[0] for y in y_list]
    median_output_len = int(np.median(output_lens))
    print(f"  Median output length: {median_output_len} TRs")

    # Train/test split by sample index
    indices = np.arange(n_samples)
    train_idx, test_idx = train_test_split(
        indices,
        test_size=EVAL_CONFIG["test_size"],
        random_state=EVAL_CONFIG["random_state"],
    )

    X_train = [X_list[i] for i in train_idx]
    X_test = [X_list[i] for i in test_idx]
    y_train = [y_list[i] for i in train_idx]
    y_test = [y_list[i] for i in test_idx]
    meta_train = [meta_list[i] for i in train_idx]
    meta_test = [meta_list[i] for i in test_idx]

    ids_train = [m.get('subject_id', f'sub-{i}') for i, m in enumerate(meta_train)]
    ids_test = [m.get('subject_id', f'sub-{i}') for i, m in enumerate(meta_test)]

    print(f"  Train: {len(X_train)}, Test: {len(X_test)}")

    # Create timeseries model
    if model_name == "pca_ridge":
        raise ValueError(
            "PCA Ridge cannot do timeseries prediction. "
            "Use BrainJEPA with --task emotion_ts_* instead."
        )

    print("\nCreating model...")
    model = create_model(
        model_name=model_name,
        task_type=task_type,  # Uses emotion_ts_* prefix
        config=config,
        strategy=strategy,
        data_dir=data_dir,
        output_len=median_output_len,
        num_outputs=1,  # Single emotion target
    )

    # Training
    print("\nTraining...")
    start_time = time.time()

    # For BrainJEPA with timeseries, we need to pass targets during fit
    if hasattr(model, "auto_preprocess") and model.auto_preprocess:
        # Timeseries mode requires y during training
        model.fit(
            X_train, y_train,
            subject_ids=ids_train,
            affine=affine,
        )
    else:
        model.fit(X_train, y_train)

    train_time = time.time() - start_time
    print(f"  Training time: {train_time:.1f}s")

    # Prediction
    print("\nPredicting...")
    if hasattr(model, "auto_preprocess") and model.auto_preprocess:
        y_pred_list = model.predict(
            X_test,
            subject_ids=ids_test,
            affine=affine,
        )
    else:
        y_pred_list = model.predict(X_test)

    # Ensure predictions are list
    if isinstance(y_pred_list, np.ndarray) and y_pred_list.ndim == 2:
        # Shape (n_samples, n_trs) -> list of (n_trs,)
        y_pred_list = [y_pred_list[i] for i in range(len(y_pred_list))]
    elif isinstance(y_pred_list, np.ndarray) and y_pred_list.ndim == 1:
        # Single sample case
        y_pred_list = [y_pred_list]

    # Pad/truncate predictions to match targets
    aligned_preds = []
    aligned_targets = []
    for pred, targ in zip(y_pred_list, y_test):
        min_len = min(len(pred), len(targ))
        aligned_preds.append(pred[:min_len])
        aligned_targets.append(targ[:min_len])

    # Concatenate for pooled evaluation
    all_pred = np.concatenate(aligned_preds)
    all_targ = np.concatenate(aligned_targets)

    print(f"  Total timepoints: {len(all_pred)}")

    # Evaluate with enhanced metrics
    test_metrics = task.evaluate(
        all_pred, all_targ,
        segment_wise=True,
        segment_length=50,  # ~65 seconds per segment
    )

    # Log to W&B
    log_metrics(wandb_run, test_metrics, prefix="test/")
    log_metrics(wandb_run, {"train_time": train_time}, prefix="")

    # Per-sample metrics
    sample_corrs = []
    for pred, targ in zip(aligned_preds, aligned_targets):
        if len(pred) > 10 and np.std(pred) > 1e-8 and np.std(targ) > 1e-8:
            r = np.corrcoef(pred, targ)[0, 1]
            if not np.isnan(r):
                sample_corrs.append(r)

    if sample_corrs:
        test_metrics["sample_corr_mean"] = float(np.mean(sample_corrs))
        test_metrics["sample_corr_std"] = float(np.std(sample_corrs))
        test_metrics["sample_corr_median"] = float(np.median(sample_corrs))
        log_metrics(wandb_run, {
            "sample_corr_mean": test_metrics["sample_corr_mean"],
            "sample_corr_std": test_metrics["sample_corr_std"],
        }, prefix="test/")

    # Summary
    print(f"\n{'='*60}")
    print("RESULTS")
    print(f"{'='*60}")
    print(f"  Pooled Correlation: {test_metrics['correlation']:.4f}")
    print(f"  R²: {test_metrics['r_squared']:.4f}")
    if 'segment_corr' in test_metrics:
        print(f"  Segment Corr (50 TRs): {test_metrics['segment_corr']:.4f} ± {test_metrics['segment_corr_std']:.4f}")
    if 'sample_corr_mean' in test_metrics:
        print(f"  Sample Corr: {test_metrics['sample_corr_mean']:.4f} ± {test_metrics['sample_corr_std']:.4f}")
    print(f"  MSE: {test_metrics['mse']:.4f}")
    print(f"  MAE: {test_metrics['mae']:.4f}")

    return {
        "test_metrics": test_metrics,
        "n_train": len(X_train),
        "n_test": len(X_test),
        "train_time": train_time,
        "output_len": median_output_len,
        "hrf_method": hrf_method,
        "hrf_model": hrf_model,
        "target": target,
    }


# ============================================================
# Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(description="Emo-FilM Benchmark with W&B")
    parser.add_argument(
        "--model",
        required=True,
        choices=["pca_ridge", "brainjepa"],
        help="Model to evaluate",
    )
    parser.add_argument(
        "--task",
        required=True,
        choices=[
            "sex", "age",
            # Scalar emotion (deprecated - uses mean)
            "emotion_good", "emotion_valence", "emotion_happiness",
            # Timeseries emotion (recommended - TR-level prediction)
            "emotion_ts_good", "emotion_ts_valence", "emotion_ts_happiness",
            "emotion_ts_alert", "emotion_ts_sad",
        ],
        help="Task to run. Use 'emotion_ts_*' for true timeseries prediction.",
    )
    parser.add_argument(
        "--strategy",
        default="scratch",
        choices=["scratch", "ft", "lpft"],
        help="Training strategy (for brainjepa)",
    )
    parser.add_argument(
        "--epochs", type=int, default=None, help="Override number of epochs"
    )
    parser.add_argument(
        "--batch-size", type=int, default=None, help="Override batch size"
    )
    parser.add_argument(
        "--no-wandb", action="store_true", help="Disable W&B logging"
    )
    parser.add_argument(
        "--phase",
        default="full",
        choices=["test", "debug", "full", "ablation"],
        help="Experiment phase for W&B tagging (default: full)",
    )
    parser.add_argument(
        "--group-type",
        default="strategy_comparison",
        choices=["strategy_comparison", "model_comparison", "input_analysis", "ablation"],
        help="W&B group type for organizing related runs (default: strategy_comparison)",
    )
    parser.add_argument(
        "--use-pt",
        action="store_true",
        help="Use pre-processed .pt files (memory efficient, requires preprocessing first)",
    )
    parser.add_argument(
        "--processed-dir",
        type=str,
        default=None,
        help="Directory containing pre-processed .pt files (only with --use-pt)",
    )
    args = parser.parse_args()

    # Get config
    config = MODEL_CONFIGS.get(args.model, {}).copy()
    if args.epochs:
        config["num_epochs"] = args.epochs
    if args.batch_size:
        config["batch_size"] = args.batch_size

    # Setup W&B with PRD-aligned naming/tagging
    wandb_run = None
    if not args.no_wandb:
        wandb_config = {
            "model": args.model,
            "dataset": "emofilm",
            "task": args.task,
            "strategy": args.strategy,
            **config,
        }
        wandb_run = setup_wandb(
            wandb_config,
            phase=args.phase,
            group_type=args.group_type,
        )

    print("=" * 60)
    print("Emo-FilM Benchmark")
    print("=" * 60)
    print(f"Model: {args.model}")
    print(f"Task: {args.task}")
    print(f"Strategy: {args.strategy}")
    print(f"Use PT: {args.use_pt}")
    print(f"Config: {config}")

    # Check if this is a timeseries task
    is_timeseries_task = args.task.startswith("emotion_ts_")

    # Load data - use pre-processed .pt files if available
    if args.use_pt and args.task in ["sex", "age"]:
        # Memory-efficient path: load pre-processed ROI .pt files
        print("\n[Using pre-processed .pt files]")
        splits = load_emofilm_pt(task=args.task, processed_dir=args.processed_dir)

        # Run evaluation with .pt data
        results = run_evaluation_pt(
            model_name=args.model,
            task_type=args.task,
            splits=splits,
            config=config,
            strategy=args.strategy,
            wandb_run=wandb_run,
        )
    else:
        # Original path: load raw fMRI (high memory)
        if args.use_pt:
            print("\nWARNING: --use-pt only supports sex/age tasks. Falling back to raw loading.")
        X_raw, y, subject_ids, films, affine, data_dir, ds = load_emofilm_dataset(args.task)

        if is_timeseries_task:
            # Run timeseries evaluation (true Seq2Seq prediction)
            if args.model == "pca_ridge":
                print("ERROR: PCA Ridge cannot do timeseries prediction.")
                print("       Use 'emotion_good' for scalar or 'brainjepa' for timeseries.")
                sys.exit(1)

            results = run_timeseries_evaluation(
                model_name=args.model,
                task_type=args.task,
                ds=ds,
                affine=affine,
                config=config,
                strategy=args.strategy,
                data_dir=data_dir,
                hrf_method="convolve",
                hrf_model="spm",
                wandb_run=wandb_run,
            )
        else:
            # Scalar tasks (sex, age, emotion_* with mean aggregation)
            if args.task.startswith("emotion_"):
                # Deprecated: uses mean of emotion as scalar target
                print("\nWARNING: Using mean emotion as scalar target (deprecated).")
                print("         Use 'emotion_ts_*' tasks for true timeseries prediction.")
                target = args.task.replace("emotion_", "").capitalize()
                if target == "Valence":
                    target = "Good"  # Use Good as proxy for valence
                print(f"\nLoading emotion targets: {target}")
                y_emotion = load_emotion_targets(ds, films, target, X_raw)
                # Use mean emotion as scalar target
                y = np.array([np.mean(ye) for ye in y_emotion])
                print(f"  Mean emotion range: [{y.min():.3f}, {y.max():.3f}]")

            # Run scalar evaluation
            results = run_evaluation(
                model_name=args.model,
                task_type=args.task,
                X_raw=X_raw,
                y=y,
                subject_ids=subject_ids,
                affine=affine,
                config=config,
                strategy=args.strategy,
                data_dir=data_dir,
                wandb_run=wandb_run,
            )

    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    experiment_id = f"emofilm_{args.model}_{args.task}_{args.strategy}_{timestamp}"

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    yaml_path = RESULTS_DIR / f"{experiment_id}.yaml"

    result_data = {
        "experiment_id": experiment_id,
        "model": args.model,
        "dataset": "emofilm",
        "task": args.task,
        "strategy": args.strategy,
        "test_metrics": results["test_metrics"],
        "n_train": results["n_train"],
        "n_test": results["n_test"],
        "train_time_seconds": results["train_time"],
        "config": config,
    }

    # Add CV metrics for scalar tasks
    if "cv_metrics" in results:
        result_data["cv_metrics"] = results["cv_metrics"]
        result_data["cv_std"] = results["cv_std"]

    # Add timeseries-specific info
    if is_timeseries_task:
        result_data["task_type"] = "timeseries"
        result_data["output_len"] = results.get("output_len")
        result_data["hrf_method"] = results.get("hrf_method")
        result_data["hrf_model"] = results.get("hrf_model")
        result_data["target_emotion"] = results.get("target")

    with open(yaml_path, "w") as f:
        yaml.dump(result_data, f, default_flow_style=False)

    print(f"\nResults saved: {yaml_path}")

    # Finish W&B
    if wandb_run:
        import wandb
        wandb.finish()


if __name__ == "__main__":
    main()
