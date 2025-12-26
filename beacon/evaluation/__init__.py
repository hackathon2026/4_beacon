"""Evaluation utilities for BEACON."""

from beacon.evaluation.metrics import (
    # Classification
    accuracy,
    auroc,
    auprc,
    balanced_accuracy,
    classification_metrics,
    find_optimal_threshold,
    sensitivity,
    specificity,
    # Regression
    correlation,
    mae,
    mse,
    regression_metrics,
    # Sparse/Timeseries
    non_zero_mse,
    peak_f1,
)
from beacon.evaluation.results import EvalResult
from beacon.evaluation.engine import CVResult, EvaluationEngine, EvaluationResult

__all__ = [
    # Classification
    "accuracy",
    "auroc",
    "auprc",
    "balanced_accuracy",
    "classification_metrics",
    "find_optimal_threshold",
    "sensitivity",
    "specificity",
    # Regression
    "correlation",
    "mae",
    "mse",
    "regression_metrics",
    # Sparse/Timeseries
    "non_zero_mse",
    "peak_f1",
    # Results
    "EvalResult",
    # Engine
    "CVResult",
    "EvaluationEngine",
    "EvaluationResult",
]
