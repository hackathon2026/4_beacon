#!/usr/bin/env python
"""Test PCA Ridge baseline on LePetitPrince.

Usage:
    python scripts/test_pca_ridge.py --task sex
    python scripts/test_pca_ridge.py --task age
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, balanced_accuracy_score
from sklearn.preprocessing import StandardScaler
from scipy.stats import pearsonr

sys.path.insert(0, str(Path(__file__).parent.parent))

from beacon.datasets import LePetitPrinceDataset


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", default="sex", choices=["sex", "age"])
    parser.add_argument("--n-components", type=int, default=50)
    parser.add_argument("--cv", type=int, default=5)
    args = parser.parse_args()

    print(f"Task: {args.task}")
    print(f"PCA components: {args.n_components}")
    print(f"CV folds: {args.cv}")

    # Load dataset
    data_dir = "/storage/connectome/kimbo/ds003643"
    ds = LePetitPrinceDataset(data_dir=data_dir, language="EN")

    print(f"\nLoading {len(ds)} subjects...")

    X_list = []
    y_list = []
    subject_ids = []

    start_time = time.time()

    for i in range(len(ds)):
        fmri, meta = ds[i]
        subject_id = meta['subject_id']

        # Get target
        if args.task == "sex":
            sex = meta.get('sex')
            if sex is None:
                continue
            y = 1 if sex == 'F' else 0
        else:
            age = meta.get('age')
            if age is None:
                continue
            y = float(age)

        # Flatten fMRI (temporal mean -> flatten)
        # fmri shape: (X, Y, Z, T) or (T, X, Y, Z)
        if fmri.shape[0] < fmri.shape[-1]:
            # Time first (T, X, Y, Z) -> mean over time
            fmri_mean = fmri.mean(axis=0)
        else:
            # Time last (X, Y, Z, T) -> mean over time
            fmri_mean = fmri.mean(axis=-1)

        X_flat = fmri_mean.flatten()
        X_list.append(X_flat)
        y_list.append(y)
        subject_ids.append(subject_id)

    X = np.array(X_list)
    y = np.array(y_list)

    load_time = time.time() - start_time
    print(f"Loaded {len(X)} subjects in {load_time:.1f}s")
    print(f"X shape: {X.shape}")
    print(f"y distribution: {np.unique(y, return_counts=True)}")

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    print(f"\nTrain: {len(X_train)}, Test: {len(X_test)}")

    # PCA
    # n_components는 min(n_samples-1, n_features)를 초과할 수 없음
    # 공분산 행렬의 rank가 min(n_samples, n_features)로 제한되기 때문
    n_components = min(args.n_components, len(X_train) - 1)
    print(f"\nFitting PCA ({n_components} components, requested {args.n_components})...")

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    pca = PCA(n_components=n_components, random_state=42)
    X_train_pca = pca.fit_transform(X_train_scaled)
    X_test_pca = pca.transform(X_test_scaled)

    print(f"Explained variance: {pca.explained_variance_ratio_.sum():.2%}")

    # Model
    task_type = "classification" if args.task == "sex" else "regression"

    if task_type == "classification":
        model = LogisticRegression(random_state=42, max_iter=1000)
        scoring = 'balanced_accuracy'
    else:
        model = Ridge(alpha=1.0)
        scoring = 'r2'

    # Cross-validation on train set
    print(f"\n{args.cv}-fold Cross-validation...")
    cv_scores = cross_val_score(model, X_train_pca, y_train, cv=args.cv, scoring=scoring)
    print(f"CV scores: {cv_scores}")
    print(f"CV mean: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")

    # Final fit and test
    model.fit(X_train_pca, y_train)
    y_pred = model.predict(X_test_pca)

    if task_type == "classification":
        y_pred_binary = (y_pred > 0.5).astype(int) if hasattr(y_pred[0], '__float__') else y_pred
        acc = accuracy_score(y_test, y_pred_binary)
        bal_acc = balanced_accuracy_score(y_test, y_pred_binary)
        print(f"\nTest Results:")
        print(f"  Accuracy: {acc:.4f}")
        print(f"  Balanced Accuracy: {bal_acc:.4f}")
    else:
        corr, p = pearsonr(y_test, y_pred)
        print(f"\nTest Results:")
        print(f"  Correlation: {corr:.4f} (p={p:.4e})")

    total_time = time.time() - start_time
    print(f"\nTotal time: {total_time:.1f}s")


if __name__ == "__main__":
    main()
