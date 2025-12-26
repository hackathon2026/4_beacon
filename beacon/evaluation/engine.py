"""Evaluation engine for BEACON.

Handles cross-validation and benchmark execution.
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
    fold_predictions: List[np.ndarray]
    fold_targets: List[np.ndarray]
    fold_indices: List[Dict[str, np.ndarray]]  # train/test indices

    # Aggregated results
    mean_metrics: Dict[str, float] = field(default_factory=dict)
    std_metrics: Dict[str, float] = field(default_factory=dict)

    def __post_init__(self):
        """Calculate aggregated metrics."""
        if self.fold_metrics:
            # Get all metric names
            metric_names = self.fold_metrics[0].keys()

            for metric in metric_names:
                values = [fold[metric] for fold in self.fold_metrics if metric in fold]
                self.mean_metrics[metric] = float(np.mean(values))
                self.std_metrics[metric] = float(np.std(values))

    def summary(self) -> Dict[str, Any]:
        """Return summary of CV results."""
        return {
            'n_folds': len(self.fold_metrics),
            'mean': self.mean_metrics,
            'std': self.std_metrics,
            'fold_results': self.fold_metrics,
        }


class EvaluationEngine:
    """Main evaluation engine for running benchmarks.

    Args:
        n_folds: Number of cross-validation folds (default: 5)
        random_state: Random seed for reproducibility
        stratify: Whether to use stratified splits (default: True)
    """

    def __init__(
        self,
        n_folds: int = 5,
        random_state: int = 42,
        stratify: bool = True,
    ):
        self.n_folds = n_folds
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

            # Predict
            y_pred = model_instance.predict(X_test)

            # Get probabilities for classification
            y_proba = None
            if task.task_type == 'classification' and hasattr(model_instance, 'predict_proba'):
                try:
                    y_proba = model_instance.predict_proba(X_test)
                except Exception:
                    pass

            # Evaluate
            metrics = task.evaluate(y_pred, y_test, probabilities=y_proba)

            if verbose:
                primary = task.primary_metric
                print(f"{primary}={metrics.get(primary, 0):.4f}")

            # Store results
            fold_metrics.append(metrics)
            fold_predictions.append(y_pred)
            fold_targets.append(y_test)
            fold_indices.append({'train': train_idx, 'test': test_idx})

        result = CVResult(
            fold_metrics=fold_metrics,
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
