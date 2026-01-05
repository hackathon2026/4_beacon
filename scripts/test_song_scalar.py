#!/usr/bin/env python
"""Test SONG dataset scalar tasks (Sex, Age, Context)."""

import sys
import numpy as np
from pathlib import Path

# Add beacon to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from beacon.datasets import SONGDataset
from beacon.tasks import ScalarTask
from beacon.models.baselines import PCARidgeBaseline
from sklearn.model_selection import train_test_split


def test_sex_classification():
    """Test sex classification on SONG dataset."""
    print("=" * 60)
    print("SONG Sex Classification Test")
    print("=" * 60)

    # Load dataset (single run)
    ds = SONGDataset(
        '/storage/connectome/kimbo/ds004592',
        runs='sitcomep1'
    )
    print(f"Subjects: {len(ds)}")

    # Create task
    task = ScalarTask(ds, target='sex', task_type='classification')
    print(f"Task: {task.task_name}")

    # Prepare data
    print("Preparing data...")
    X, y = task.prepare_data()
    print(f"X shape: {X.shape}")
    print(f"y shape: {y.shape}")
    print(f"Classes: {task._label_classes}")
    print(f"Class distribution: {np.bincount(y)}")

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"Train: {len(X_train)}, Test: {len(X_test)}")

    # Train model
    model = PCARidgeBaseline(n_components=50)
    print("Training PCA Ridge model...")
    model.fit(X_train, y_train)

    # Predict
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)

    # Evaluate
    results = task.evaluate(y_pred, y_test, y_prob)
    print(f"Results: {results}")

    return results


def test_age_regression():
    """Test age regression on SONG dataset."""
    print("\n" + "=" * 60)
    print("SONG Age Regression Test")
    print("=" * 60)

    ds = SONGDataset(
        '/storage/connectome/kimbo/ds004592',
        runs='sitcomep1'
    )

    task = ScalarTask(ds, target='age', task_type='regression')
    print(f"Task: {task.task_name}")

    print("Preparing data...")
    X, y = task.prepare_data()
    print(f"X shape: {X.shape}")
    print(f"y range: [{y.min()}, {y.max()}]")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = PCARidgeBaseline(n_components=50)
    print("Training PCA Ridge model...")
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    results = task.evaluate(y_pred, y_test)
    print(f"Results: {results}")

    return results


def test_context_classification():
    """Test 7-way context classification on SONG dataset."""
    print("\n" + "=" * 60)
    print("SONG Context Classification Test (7-way)")
    print("=" * 60)

    # For context classification, we need run-level features
    # Each run is a different context
    all_runs = ['sitcomep1', 'sitcomep2', 'documentary',
                'gradCPTface', 'gradCPTscene', 'rest1', 'rest2']

    X_list = []
    y_list = []
    context_labels = {run: i for i, run in enumerate(all_runs)}

    for run in all_runs:
        print(f"Loading run: {run}")
        ds = SONGDataset(
            '/storage/connectome/kimbo/ds004592',
            runs=run
        )

        for i in range(len(ds)):
            fmri, meta = ds[i]
            # Extract features (temporal mean + flatten)
            features = fmri.mean(axis=0).flatten()
            X_list.append(features)
            y_list.append(context_labels[run])

    X = np.array(X_list)
    y = np.array(y_list)

    print(f"X shape: {X.shape}")  # (N_subjects * 7_runs, voxels)
    print(f"y shape: {y.shape}")
    print(f"Samples per context: {np.bincount(y)}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = PCARidgeBaseline(n_components=50)
    print("Training PCA Ridge model...")
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    from beacon.evaluation.metrics import accuracy, balanced_accuracy
    results = {
        'accuracy': accuracy(y_test, y_pred),
        'balanced_accuracy': balanced_accuracy(y_test, y_pred),
    }
    print(f"Results: {results}")

    return results


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--task', choices=['sex', 'age', 'context', 'all'],
                       default='all')
    args = parser.parse_args()

    if args.task in ['sex', 'all']:
        test_sex_classification()

    if args.task in ['age', 'all']:
        test_age_regression()

    if args.task in ['context', 'all']:
        test_context_classification()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
