"""Evaluation engine for BEACON.

Handles cross-validation and benchmark execution with proper train/test split.

Structure:
    Full Data (N)
    ├── Train Pool (80%) ─── 5-Fold CV ─── cv_val metrics
    │                    └── Final Model (trained on 100% of pool)
    └── Test Set (20%) ───── Final evaluation ─── test metrics
"""

from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field

import numpy as np

from beacon.models.base import BaseModel
from beacon.tasks.base import BaseTask
from beacon.evaluation.results import EvalResult


@dataclass
class CVResult:
    """Cross-validation result container."""

    # Per-fold results
    fold_metrics: List[Dict[str, float]]
    fold_train_metrics: List[Dict[str, float]]  # NEW: train metrics per fold
    fold_predictions: List[np.ndarray]
    fold_targets: List[np.ndarray]
    fold_indices: List[Dict[str, np.ndarray]]  # train/test indices

    # Aggregated results
    mean_metrics: Dict[str, float] = field(default_factory=dict)
    std_metrics: Dict[str, float] = field(default_factory=dict)
    mean_train_metrics: Dict[str, float] = field(default_factory=dict)  # NEW

    def __post_init__(self):
        """Calculate aggregated metrics."""
        if self.fold_metrics:
            # Get all metric names
            metric_names = self.fold_metrics[0].keys()

            for metric in metric_names:
                values = [fold[metric] for fold in self.fold_metrics if metric in fold]
                self.mean_metrics[metric] = float(np.mean(values))
                self.std_metrics[metric] = float(np.std(values))

        # NEW: Aggregate train metrics
        if self.fold_train_metrics:
            metric_names = self.fold_train_metrics[0].keys()
            for metric in metric_names:
                values = [fold[metric] for fold in self.fold_train_metrics if metric in fold]
                self.mean_train_metrics[metric] = float(np.mean(values))

    def summary(self) -> Dict[str, Any]:
        """Return summary of CV results."""
        return {
            'n_folds': len(self.fold_metrics),
            'mean': self.mean_metrics,
            'std': self.std_metrics,
            'mean_train': self.mean_train_metrics,  # NEW
            'fold_results': self.fold_metrics,
        }


@dataclass
class EvaluationResult:
    """Full evaluation result with train/cv_val/test split."""

    # Metrics by split
    train_metrics: Dict[str, float]
    cv_val_metrics: Dict[str, float]
    cv_val_std: Dict[str, float]
    test_metrics: Dict[str, float]

    # CV details
    cv_result: CVResult

    # Data info
    n_train: int
    n_test: int

    def summary(self) -> Dict[str, Any]:
        """Return full summary."""
        return {
            'train': self.train_metrics,
            'cv_val': {
                'mean': self.cv_val_metrics,
                'std': self.cv_val_std,
            },
            'test': self.test_metrics,
            'data_split': {
                'n_train': self.n_train,
                'n_test': self.n_test,
            },
            'cv_details': self.cv_result.summary(),
        }


class EvaluationEngine:
    """Main evaluation engine for running benchmarks.

    Args:
        n_folds: Number of cross-validation folds (default: 5)
        test_size: Fraction of data for hold-out test set (default: 0.2)
        random_state: Random seed for reproducibility
        stratify: Whether to use stratified splits (default: True)
    """

    def __init__(
        self,
        n_folds: int = 5,
        test_size: float = 0.2,
        random_state: int = 42,
        stratify: bool = True,
    ):
        self.n_folds = n_folds
        self.test_size = test_size
        self.random_state = random_state
        self.stratify = stratify

    def run_cv(
        self,
        task: BaseTask,
        model: BaseModel,
        verbose: bool = True,
    ) -> CVResult:
        """Run cross-validation evaluation.

        Args:
            task: Task instance with prepared data
            model: Model instance to evaluate
            verbose: Print progress

        Returns:
            CVResult with fold-by-fold and aggregated metrics
        """
        try:
            from sklearn.model_selection import StratifiedKFold, KFold
        except ImportError:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")

        # Prepare data
        X, y = task.prepare_data()

        if verbose:
            print(f"Data shape: X={X.shape}, y={y.shape}")
            print(f"Running {self.n_folds}-fold CV...")

        # Select CV strategy
        if self.stratify:
            if task.task_type == 'classification':
                # Use labels directly for stratification
                cv = StratifiedKFold(
                    n_splits=self.n_folds,
                    shuffle=True,
                    random_state=self.random_state,
                )
                stratify_labels = y
            else:
                # For regression, bin the target for stratification
                stratify_labels = self._bin_continuous(y)
                cv = StratifiedKFold(
                    n_splits=self.n_folds,
                    shuffle=True,
                    random_state=self.random_state,
                )
        else:
            cv = KFold(
                n_splits=self.n_folds,
                shuffle=True,
                random_state=self.random_state,
            )
            stratify_labels = y  # Not used but needed for API

        # Run CV
        fold_metrics = []
        fold_train_metrics = []  # NEW
        fold_predictions = []
        fold_targets = []
        fold_indices = []

        for fold_idx, (train_idx, test_idx) in enumerate(cv.split(X, stratify_labels)):
            if verbose:
                print(f"  Fold {fold_idx + 1}/{self.n_folds}...", end=" ")

            # Split data
            X_train, X_test = X[train_idx], X[test_idx]
            y_train, y_test = y[train_idx], y[test_idx]

            # Train model (create fresh instance)
            model_instance = self._clone_model(model)
            model_instance.fit(X_train, y_train)

            # Predict on validation set
            y_pred = model_instance.predict(X_test)

            # Predict on train set (for overfitting check)
            y_pred_train = model_instance.predict(X_train)

            # Get probabilities for classification
            y_proba = None
            y_proba_train = None
            if task.task_type == 'classification' and hasattr(model_instance, 'predict_proba'):
                try:
                    y_proba = model_instance.predict_proba(X_test)
                    y_proba_train = model_instance.predict_proba(X_train)
                except Exception:
                    pass

            # Evaluate validation
            metrics = task.evaluate(y_pred, y_test, probabilities=y_proba)

            # Evaluate train (NEW)
            train_metrics = task.evaluate(y_pred_train, y_train, probabilities=y_proba_train)

            if verbose:
                primary = task.primary_metric
                train_val = train_metrics.get(primary, 0)
                val_val = metrics.get(primary, 0)
                print(f"train={train_val:.4f}, val={val_val:.4f}")

            # Store results
            fold_metrics.append(metrics)
            fold_train_metrics.append(train_metrics)  # NEW
            fold_predictions.append(y_pred)
            fold_targets.append(y_test)
            fold_indices.append({'train': train_idx, 'test': test_idx})

        result = CVResult(
            fold_metrics=fold_metrics,
            fold_train_metrics=fold_train_metrics,  # NEW
            fold_predictions=fold_predictions,
            fold_targets=fold_targets,
            fold_indices=fold_indices,
        )

        if verbose:
            print(f"\nCV Results:")
            for metric, mean_val in result.mean_metrics.items():
                std_val = result.std_metrics[metric]
                print(f"  {metric}: {mean_val:.4f} +/- {std_val:.4f}")

        return result

    def _bin_continuous(self, y: np.ndarray, n_bins: int = 5) -> np.ndarray:
        """Bin continuous values for stratification.

        Args:
            y: Continuous target values
            n_bins: Number of bins

        Returns:
            Binned labels (0 to n_bins-1)
        """
        # Use quantile-based binning
        percentiles = np.linspace(0, 100, n_bins + 1)
        bin_edges = np.percentile(y, percentiles)

        # Handle edge cases (all same value)
        bin_edges = np.unique(bin_edges)
        if len(bin_edges) < 2:
            return np.zeros(len(y), dtype=int)

        return np.digitize(y, bin_edges[1:-1])

    def _clone_model(self, model: BaseModel) -> BaseModel:
        """Create a fresh instance of the model.

        Args:
            model: Model instance to clone

        Returns:
            New model instance with same parameters
        """
        # Get model class and init parameters
        model_class = model.__class__
        params = model.get_params()

        # Remove non-init params (like fitted state)
        init_params = {}
        for key, value in params.items():
            if not key.startswith('_') and key not in ['n_components_actual', 'explained_variance_ratio', 'alpha_tuned']:
                init_params[key] = value

        return model_class(**init_params)

    def run_benchmark(
        self,
        task: BaseTask,
        models: List[BaseModel],
        experiment_id: str,
        verbose: bool = True,
    ) -> List[EvalResult]:
        """Run benchmark with multiple models.

        Args:
            task: Task instance
            models: List of models to evaluate
            experiment_id: Unique experiment identifier
            verbose: Print progress

        Returns:
            List of EvalResult for each model
        """
        results = []

        for model in models:
            if verbose:
                print(f"\n{'='*50}")
                print(f"Model: {model.model_name}")
                print('='*50)

            cv_result = self.run_cv(task, model, verbose=verbose)

            # Create EvalResult
            eval_result = EvalResult(
                experiment_id=experiment_id,
                benchmark_id=task.task_name,
                model_id=model.model_name,
                metrics=cv_result.mean_metrics,
                dataset_id=task.dataset.__class__.__name__,
                cv_results=cv_result.summary(),
                metadata={
                    'n_folds': self.n_folds,
                    'model_params': model.get_params(),
                    'task_config': task.get_config(),
                },
            )

            results.append(eval_result)

        return results

    def run_evaluation(
        self,
        task: BaseTask,
        model: BaseModel,
        verbose: bool = True,
    ) -> EvaluationResult:
        """Run full evaluation with train/cv_val/test split.

        Structure:
            Full Data (N)
            ├── Train Pool (80%) ─── 5-Fold CV ─── cv_val metrics
            │                    └── Final Model (trained on 100% of pool)
            └── Test Set (20%) ───── Final evaluation ─── test metrics

        Args:
            task: Task instance with prepared data
            model: Model instance to evaluate
            verbose: Print progress

        Returns:
            EvaluationResult with train/cv_val/test metrics
        """
        try:
            from sklearn.model_selection import train_test_split
        except ImportError:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")

        # Prepare full data
        X, y = task.prepare_data()

        if verbose:
            print(f"Full data shape: X={X.shape}, y={y.shape}")
            print(f"Splitting: {int((1-self.test_size)*100)}% train / {int(self.test_size*100)}% test")

        # Step 1: Split into train pool and test set (8:2)
        if self.stratify:
            if task.task_type == 'classification':
                stratify_labels = y
            else:
                stratify_labels = self._bin_continuous(y)

            X_pool, X_test, y_pool, y_test = train_test_split(
                X, y,
                test_size=self.test_size,
                random_state=self.random_state,
                stratify=stratify_labels,
            )
        else:
            X_pool, X_test, y_pool, y_test = train_test_split(
                X, y,
                test_size=self.test_size,
                random_state=self.random_state,
            )

        if verbose:
            print(f"Train pool: {X_pool.shape[0]} samples")
            print(f"Test set: {X_test.shape[0]} samples")

        # Step 2: Run CV on train pool only
        if verbose:
            print(f"\n--- Cross-Validation on Train Pool ---")

        cv_result = self._run_cv_on_data(
            X_pool, y_pool, task, model, verbose=verbose
        )

        # Step 3: Train final model on entire train pool
        if verbose:
            print(f"\n--- Training Final Model on Full Train Pool ---")

        final_model = self._clone_model(model)
        final_model.fit(X_pool, y_pool)

        # Step 4: Evaluate on train pool (for overfitting check)
        y_pred_train = final_model.predict(X_pool)
        y_proba_train = None
        if task.task_type == 'classification' and hasattr(final_model, 'predict_proba'):
            try:
                y_proba_train = final_model.predict_proba(X_pool)
            except Exception:
                pass
        train_metrics = task.evaluate(y_pred_train, y_pool, probabilities=y_proba_train)

        if verbose:
            primary = task.primary_metric
            print(f"  Train {primary}: {train_metrics.get(primary, 0):.4f}")

        # Step 5: Evaluate on hold-out test set
        if verbose:
            print(f"\n--- Evaluating on Hold-out Test Set ---")

        y_pred_test = final_model.predict(X_test)
        y_proba_test = None
        if task.task_type == 'classification' and hasattr(final_model, 'predict_proba'):
            try:
                y_proba_test = final_model.predict_proba(X_test)
            except Exception:
                pass
        test_metrics = task.evaluate(y_pred_test, y_test, probabilities=y_proba_test)

        if verbose:
            print(f"  Test {primary}: {test_metrics.get(primary, 0):.4f}")

        # Create result
        result = EvaluationResult(
            train_metrics=train_metrics,
            cv_val_metrics=cv_result.mean_metrics,
            cv_val_std=cv_result.std_metrics,
            test_metrics=test_metrics,
            cv_result=cv_result,
            n_train=X_pool.shape[0],
            n_test=X_test.shape[0],
        )

        if verbose:
            print(f"\n{'='*50}")
            print("SUMMARY")
            print('='*50)
            for split, metrics in [('train', train_metrics),
                                   ('cv_val', cv_result.mean_metrics),
                                   ('test', test_metrics)]:
                val = metrics.get(primary, 0)
                if split == 'cv_val':
                    std = cv_result.std_metrics.get(primary, 0)
                    print(f"  {split:8s} {primary}: {val:.4f} +/- {std:.4f}")
                else:
                    print(f"  {split:8s} {primary}: {val:.4f}")

        return result

    def _run_cv_on_data(
        self,
        X: np.ndarray,
        y: np.ndarray,
        task: BaseTask,
        model: BaseModel,
        verbose: bool = True,
    ) -> CVResult:
        """Run CV on provided data (internal method).

        Args:
            X: Feature matrix
            y: Target vector
            task: Task instance (for evaluation)
            model: Model instance
            verbose: Print progress

        Returns:
            CVResult
        """
        try:
            from sklearn.model_selection import StratifiedKFold, KFold
        except ImportError:
            raise ImportError("scikit-learn required")

        # Select CV strategy
        if self.stratify:
            if task.task_type == 'classification':
                stratify_labels = y
            else:
                stratify_labels = self._bin_continuous(y)

            cv = StratifiedKFold(
                n_splits=self.n_folds,
                shuffle=True,
                random_state=self.random_state,
            )
        else:
            cv = KFold(
                n_splits=self.n_folds,
                shuffle=True,
                random_state=self.random_state,
            )
            stratify_labels = y

        # Run CV
        fold_metrics = []
        fold_train_metrics = []
        fold_predictions = []
        fold_targets = []
        fold_indices = []

        if verbose:
            print(f"Running {self.n_folds}-fold CV...")

        for fold_idx, (train_idx, val_idx) in enumerate(cv.split(X, stratify_labels)):
            if verbose:
                print(f"  Fold {fold_idx + 1}/{self.n_folds}...", end=" ")

            # Split data
            X_train, X_val = X[train_idx], X[val_idx]
            y_train, y_val = y[train_idx], y[val_idx]

            # Train
            model_instance = self._clone_model(model)
            model_instance.fit(X_train, y_train)

            # Predict
            y_pred_val = model_instance.predict(X_val)
            y_pred_train = model_instance.predict(X_train)

            # Probabilities
            y_proba_val = None
            y_proba_train = None
            if task.task_type == 'classification' and hasattr(model_instance, 'predict_proba'):
                try:
                    y_proba_val = model_instance.predict_proba(X_val)
                    y_proba_train = model_instance.predict_proba(X_train)
                except Exception:
                    pass

            # Evaluate
            val_metrics = task.evaluate(y_pred_val, y_val, probabilities=y_proba_val)
            train_metrics = task.evaluate(y_pred_train, y_train, probabilities=y_proba_train)

            if verbose:
                primary = task.primary_metric
                print(f"train={train_metrics.get(primary, 0):.4f}, val={val_metrics.get(primary, 0):.4f}")

            # Store
            fold_metrics.append(val_metrics)
            fold_train_metrics.append(train_metrics)
            fold_predictions.append(y_pred_val)
            fold_targets.append(y_val)
            fold_indices.append({'train': train_idx, 'val': val_idx})

        return CVResult(
            fold_metrics=fold_metrics,
            fold_train_metrics=fold_train_metrics,
            fold_predictions=fold_predictions,
            fold_targets=fold_targets,
            fold_indices=fold_indices,
        )
