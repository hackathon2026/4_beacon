"""Evaluation engine for BEACON.

This module handles the complete evaluation pipeline:
1. Split data into train pool (80%) and test set (20%)
2. Run K-fold cross-validation on the train pool
3. Train final model on the entire train pool
4. Evaluate on the hold-out test set

Why this structure?
- CV on train pool: Gives us a reliable estimate of generalization
- Final model on full train pool: Uses all available training data
- Hold-out test: Provides unbiased final performance estimate

Example:
    >>> engine = EvaluationEngine(n_folds=5, test_size=0.2, random_state=42)
    >>> result = engine.run_evaluation(task, model)
    >>> print(result.test_metrics['balanced_accuracy'])
"""

from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field

import numpy as np

from beacon.models.base import BaseModel
from beacon.tasks.base import BaseTask
from beacon.evaluation.results import EvalResult


@dataclass
class CVResult:
    """Container for cross-validation results.

    Stores results from each fold and computes aggregated statistics.

    Attributes:
        fold_metrics: Validation metrics for each fold
        fold_train_metrics: Training metrics for each fold (for overfitting check)
        fold_predictions: Model predictions for each fold
        fold_targets: True labels for each fold
        fold_indices: Train/val indices for each fold
        mean_metrics: Average of validation metrics across folds
        std_metrics: Standard deviation of validation metrics
        mean_train_metrics: Average of training metrics (should be ~1.0 for good fit)
    """

    # Per-fold results
    fold_metrics: List[Dict[str, float]]
    fold_train_metrics: List[Dict[str, float]]
    fold_predictions: List[np.ndarray]
    fold_targets: List[np.ndarray]
    fold_indices: List[Dict[str, np.ndarray]]

    # Aggregated results (computed automatically)
    mean_metrics: Dict[str, float] = field(default_factory=dict)
    std_metrics: Dict[str, float] = field(default_factory=dict)
    mean_train_metrics: Dict[str, float] = field(default_factory=dict)

    def __post_init__(self):
        """Compute mean and std of metrics across all folds."""
        # Aggregate validation metrics
        if self.fold_metrics:
            metric_names = self.fold_metrics[0].keys()
            for metric in metric_names:
                values = [fold[metric] for fold in self.fold_metrics if metric in fold]
                self.mean_metrics[metric] = float(np.mean(values))
                self.std_metrics[metric] = float(np.std(values))

        # Aggregate train metrics
        if self.fold_train_metrics:
            metric_names = self.fold_train_metrics[0].keys()
            for metric in metric_names:
                values = [fold[metric] for fold in self.fold_train_metrics if metric in fold]
                self.mean_train_metrics[metric] = float(np.mean(values))

    def summary(self) -> Dict[str, Any]:
        """Return a dictionary summary of CV results."""
        return {
            'n_folds': len(self.fold_metrics),
            'mean': self.mean_metrics,
            'std': self.std_metrics,
            'mean_train': self.mean_train_metrics,
            'fold_results': self.fold_metrics,
        }


@dataclass
class EvaluationResult:
    """Complete evaluation result with train/cv_val/test metrics.

    This is the main output of run_evaluation().

    Attributes:
        train_metrics: Performance on training data (check for overfitting)
        cv_val_metrics: Average CV validation performance (model selection)
        cv_val_std: Standard deviation of CV performance
        test_metrics: Performance on hold-out test set (final report)
        cv_result: Detailed CV results
        n_train: Number of samples in train pool
        n_test: Number of samples in test set

    Interpreting results:
        - train >> cv_val: Model is overfitting
        - cv_val >> test: Possible data leakage or bad luck with test split
        - train ≈ cv_val ≈ test: Good generalization
    """

    # Metrics by data split
    train_metrics: Dict[str, float]
    cv_val_metrics: Dict[str, float]
    cv_val_std: Dict[str, float]
    test_metrics: Dict[str, float]

    # Detailed CV information
    cv_result: CVResult

    # Data split information
    n_train: int
    n_test: int

    def summary(self) -> Dict[str, Any]:
        """Return a dictionary summary for saving to YAML."""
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

    This engine implements a robust evaluation strategy:

    1. First, split data into train pool (80%) and test set (20%)
    2. Run K-fold CV on the train pool to estimate performance
    3. Train final model on the entire train pool
    4. Evaluate final model on the hold-out test set

    The random_state ensures reproducibility - same seed = same results.

    Args:
        n_folds: Number of CV folds (default: 5)
        test_size: Fraction of data for test set (default: 0.2 = 20%)
        random_state: Random seed for reproducibility (default: 42)
        stratify: Use stratified splits to preserve class balance (default: True)

    Example:
        >>> engine = EvaluationEngine(n_folds=5, test_size=0.2, random_state=42)
        >>> result = engine.run_evaluation(task, model)
        >>> print(f"Test accuracy: {result.test_metrics['accuracy']:.4f}")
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
        """Run cross-validation on the full dataset.

        Note: This method runs CV on ALL data without a hold-out test set.
        For proper evaluation with a test set, use run_evaluation() instead.

        Args:
            task: Task with data (calls task.prepare_data())
            model: Model to evaluate (will be cloned for each fold)
            verbose: Print progress during training

        Returns:
            CVResult with per-fold and aggregated metrics
        """
        try:
            from sklearn.model_selection import StratifiedKFold, KFold
        except ImportError:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")

        # Get features (X) and labels (y) from the task
        X, y = task.prepare_data()

        if verbose:
            print(f"Data shape: X={X.shape}, y={y.shape}")
            print(f"Running {self.n_folds}-fold CV...")

        # Choose CV strategy based on task type
        # Stratified CV ensures each fold has similar class distribution
        if self.stratify:
            if task.task_type == 'classification':
                # For classification: stratify by class labels
                stratify_labels = y
            else:
                # For regression: bin continuous values into groups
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

        # Storage for results from each fold
        fold_metrics = []
        fold_train_metrics = []
        fold_predictions = []
        fold_targets = []
        fold_indices = []

        # Run each fold
        for fold_idx, (train_idx, test_idx) in enumerate(cv.split(X, stratify_labels)):
            if verbose:
                print(f"  Fold {fold_idx + 1}/{self.n_folds}...", end=" ")

            # Split data for this fold
            X_train, X_test = X[train_idx], X[test_idx]
            y_train, y_test = y[train_idx], y[test_idx]

            # Create a fresh model instance (important: don't reuse fitted models!)
            model_instance = self._clone_model(model)
            model_instance.fit(X_train, y_train)

            # Get predictions
            y_pred = model_instance.predict(X_test)
            y_pred_train = model_instance.predict(X_train)

            # Get probabilities for classification (needed for AUROC, AUPRC)
            y_proba = None
            y_proba_train = None
            if task.task_type == 'classification' and hasattr(model_instance, 'predict_proba'):
                try:
                    y_proba = model_instance.predict_proba(X_test)
                    y_proba_train = model_instance.predict_proba(X_train)
                except Exception:
                    pass

            # Calculate metrics
            metrics = task.evaluate(y_pred, y_test, probabilities=y_proba)
            train_metrics = task.evaluate(y_pred_train, y_train, probabilities=y_proba_train)

            if verbose:
                primary = task.primary_metric
                print(f"train={train_metrics.get(primary, 0):.4f}, val={metrics.get(primary, 0):.4f}")

            # Store results
            fold_metrics.append(metrics)
            fold_train_metrics.append(train_metrics)
            fold_predictions.append(y_pred)
            fold_targets.append(y_test)
            fold_indices.append({'train': train_idx, 'test': test_idx})

        # Create result object (will compute mean/std automatically)
        result = CVResult(
            fold_metrics=fold_metrics,
            fold_train_metrics=fold_train_metrics,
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
        """Convert continuous values to discrete bins for stratification.

        For regression tasks, we can't stratify by exact values.
        Instead, we bin the values into groups (e.g., low, medium, high).
        This ensures each CV fold has a similar distribution of target values.

        Args:
            y: Continuous target values (e.g., ages: [25, 30, 45, ...])
            n_bins: Number of bins to create (default: 5)

        Returns:
            Bin labels (0 to n_bins-1) for each sample

        Example:
            ages = [20, 25, 30, 50, 60, 70]
            bins = _bin_continuous(ages, n_bins=3)
            # bins might be [0, 0, 1, 1, 2, 2] (young, middle, old)
        """
        # Use quantile-based binning (equal number of samples per bin)
        percentiles = np.linspace(0, 100, n_bins + 1)
        bin_edges = np.percentile(y, percentiles)

        # Handle edge case: all values are the same
        bin_edges = np.unique(bin_edges)
        if len(bin_edges) < 2:
            return np.zeros(len(y), dtype=int)

        return np.digitize(y, bin_edges[1:-1])

    def _clone_model(self, model: BaseModel) -> BaseModel:
        """Create a fresh (unfitted) copy of the model.

        Important: We need a new model instance for each fold!
        If we reuse the same model, it would remember previous training.

        Args:
            model: The model to clone

        Returns:
            A new model instance with the same hyperparameters
        """
        model_class = model.__class__
        params = model.get_params()

        # Filter out fitted state (things that start with _ or are fit results)
        init_params = {}
        fitted_params = ['n_components_actual', 'explained_variance_ratio', 'alpha_tuned']
        for key, value in params.items():
            if not key.startswith('_') and key not in fitted_params:
                init_params[key] = value

        return model_class(**init_params)

    def run_benchmark(
        self,
        task: BaseTask,
        models: List[BaseModel],
        experiment_id: str,
        verbose: bool = True,
    ) -> List[EvalResult]:
        """Run benchmark comparing multiple models.

        Evaluates each model using cross-validation and returns results.

        Args:
            task: The task to evaluate on
            models: List of models to compare
            experiment_id: Unique ID for this experiment
            verbose: Print progress

        Returns:
            List of EvalResult, one for each model
        """
        results = []

        for model in models:
            if verbose:
                print(f"\n{'='*50}")
                print(f"Model: {model.model_name}")
                print('='*50)

            cv_result = self.run_cv(task, model, verbose=verbose)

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

        This is the recommended method for final evaluation.

        Process:
            1. Split data: 80% train pool, 20% test set
            2. Run K-fold CV on train pool → cv_val metrics
            3. Train final model on full train pool → train metrics
            4. Evaluate on test set → test metrics

        Why this approach?
            - CV gives reliable performance estimate for model selection
            - Hold-out test gives unbiased final performance
            - Train metrics help detect overfitting

        Args:
            task: Task with data
            model: Model to evaluate
            verbose: Print progress

        Returns:
            EvaluationResult with train/cv_val/test metrics

        Example:
            >>> result = engine.run_evaluation(task, model)
            >>> print(f"Train: {result.train_metrics['accuracy']:.2f}")
            >>> print(f"CV Val: {result.cv_val_metrics['accuracy']:.2f}")
            >>> print(f"Test: {result.test_metrics['accuracy']:.2f}")
        """
        try:
            from sklearn.model_selection import train_test_split
        except ImportError:
            raise ImportError("scikit-learn required. Install with: pip install scikit-learn")

        # Step 0: Get all data
        X, y = task.prepare_data()

        if verbose:
            print(f"Full data shape: X={X.shape}, y={y.shape}")
            print(f"Splitting: {int((1-self.test_size)*100)}% train / {int(self.test_size*100)}% test")

        # Step 1: Split into train pool (80%) and test set (20%)
        # Stratified split ensures similar class distribution in both sets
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
        # This gives us cv_val metrics for model selection
        if verbose:
            print(f"\n--- Cross-Validation on Train Pool ---")

        cv_result = self._run_cv_on_data(
            X_pool, y_pool, task, model, verbose=verbose
        )

        # Step 3: Train final model on the entire train pool
        # Now we use ALL training data (not just 80% of it)
        if verbose:
            print(f"\n--- Training Final Model on Full Train Pool ---")

        final_model = self._clone_model(model)
        final_model.fit(X_pool, y_pool)

        # Step 4: Evaluate on train pool (to check for overfitting)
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

        # Step 5: Evaluate on hold-out test set (the final, unbiased result)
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

        # Create final result
        result = EvaluationResult(
            train_metrics=train_metrics,
            cv_val_metrics=cv_result.mean_metrics,
            cv_val_std=cv_result.std_metrics,
            test_metrics=test_metrics,
            cv_result=cv_result,
            n_train=X_pool.shape[0],
            n_test=X_test.shape[0],
        )

        # Print summary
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
        """Run CV on provided data arrays (internal helper method).

        This is called by run_evaluation() to run CV on the train pool only.

        Args:
            X: Feature matrix (n_samples, n_features)
            y: Target vector (n_samples,)
            task: Task instance (for metrics calculation)
            model: Model to evaluate
            verbose: Print progress

        Returns:
            CVResult with fold-by-fold results
        """
        try:
            from sklearn.model_selection import StratifiedKFold, KFold
        except ImportError:
            raise ImportError("scikit-learn required")

        # Select stratification strategy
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

        # Storage for fold results
        fold_metrics = []
        fold_train_metrics = []
        fold_predictions = []
        fold_targets = []
        fold_indices = []

        if verbose:
            print(f"Running {self.n_folds}-fold CV...")

        # Run each fold
        for fold_idx, (train_idx, val_idx) in enumerate(cv.split(X, stratify_labels)):
            if verbose:
                print(f"  Fold {fold_idx + 1}/{self.n_folds}...", end=" ")

            # Split data
            X_train, X_val = X[train_idx], X[val_idx]
            y_train, y_val = y[train_idx], y[val_idx]

            # Train fresh model
            model_instance = self._clone_model(model)
            model_instance.fit(X_train, y_train)

            # Get predictions
            y_pred_val = model_instance.predict(X_val)
            y_pred_train = model_instance.predict(X_train)

            # Get probabilities if available
            y_proba_val = None
            y_proba_train = None
            if task.task_type == 'classification' and hasattr(model_instance, 'predict_proba'):
                try:
                    y_proba_val = model_instance.predict_proba(X_val)
                    y_proba_train = model_instance.predict_proba(X_train)
                except Exception:
                    pass

            # Calculate metrics
            val_metrics = task.evaluate(y_pred_val, y_val, probabilities=y_proba_val)
            train_metrics = task.evaluate(y_pred_train, y_train, probabilities=y_proba_train)

            if verbose:
                primary = task.primary_metric
                print(f"train={train_metrics.get(primary, 0):.4f}, val={val_metrics.get(primary, 0):.4f}")

            # Store results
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
