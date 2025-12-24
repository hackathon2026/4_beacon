"""Evaluation metrics for BEACON."""

from typing import Optional

import numpy as np


def accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate classification accuracy."""
    return float(np.mean(y_true == y_pred))


def balanced_accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate balanced accuracy (average recall per class)."""
    classes = np.unique(y_true)
    recalls = []
    for c in classes:
        mask = y_true == c
        if mask.sum() > 0:
            recalls.append(np.mean(y_pred[mask] == c))
    return float(np.mean(recalls)) if recalls else 0.0


def auroc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Calculate Area Under ROC Curve.

    For binary classification only. For multiclass, use sklearn directly.
    """
    try:
        from sklearn.metrics import roc_auc_score

        return float(roc_auc_score(y_true, y_score))
    except ImportError:
        raise ImportError("scikit-learn required for AUROC calculation")


def mse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Mean Squared Error."""
    return float(np.mean((y_true - y_pred) ** 2))


def correlation(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Pearson correlation coefficient."""
    if y_true.std() == 0 or y_pred.std() == 0:
        return 0.0
    return float(np.corrcoef(y_true.flatten(), y_pred.flatten())[0, 1])


def non_zero_mse(
    y_true: np.ndarray, y_pred: np.ndarray, threshold: float = 1e-6
) -> float:
    """Calculate MSE only on non-zero targets.

    Critical for zero-inflated data (e.g., emotion ratings with many zeros).

    Args:
        y_true: Ground truth
        y_pred: Predictions
        threshold: Values below this are considered zero

    Returns:
        MSE on non-zero targets only
    """
    mask = np.abs(y_true) > threshold
    if mask.sum() == 0:
        return float("nan")
    return float(np.mean((y_true[mask] - y_pred[mask]) ** 2))


def peak_f1(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    tolerance: int = 2,
    threshold_percentile: float = 90.0,
) -> float:
    """Calculate F1 score for peak detection.

    Useful for evaluating temporal dynamics capture.

    Args:
        y_true: Ground truth timeseries
        y_pred: Predicted timeseries
        tolerance: Number of timepoints tolerance for peak matching
        threshold_percentile: Percentile threshold for peak detection

    Returns:
        F1 score for peak detection
    """
    # Find peaks (above threshold)
    true_threshold = np.percentile(y_true, threshold_percentile)
    pred_threshold = np.percentile(y_pred, threshold_percentile)

    true_peaks = set(np.where(y_true > true_threshold)[0])
    pred_peaks = set(np.where(y_pred > pred_threshold)[0])

    if len(true_peaks) == 0 and len(pred_peaks) == 0:
        return 1.0
    if len(true_peaks) == 0 or len(pred_peaks) == 0:
        return 0.0

    # Match peaks with tolerance
    tp = 0
    for pred_peak in pred_peaks:
        for true_peak in true_peaks:
            if abs(pred_peak - true_peak) <= tolerance:
                tp += 1
                break

    precision = tp / len(pred_peaks) if len(pred_peaks) > 0 else 0
    recall = tp / len(true_peaks) if len(true_peaks) > 0 else 0

    if precision + recall == 0:
        return 0.0

    return float(2 * precision * recall / (precision + recall))
