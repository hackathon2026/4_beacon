"""Evaluation metrics for BEACON."""

from typing import Dict, Optional, Tuple

import numpy as np


# =============================================================================
# Classification Metrics
# =============================================================================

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


def auprc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Calculate Area Under Precision-Recall Curve.

    More robust than AUROC for imbalanced datasets.

    Args:
        y_true: Binary ground truth labels (0 or 1)
        y_score: Predicted probabilities for positive class

    Returns:
        AUPRC score
    """
    try:
        from sklearn.metrics import average_precision_score

        return float(average_precision_score(y_true, y_score))
    except ImportError:
        raise ImportError("scikit-learn required for AUPRC calculation")


def sensitivity(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate sensitivity (True Positive Rate / Recall).

    sensitivity = TP / (TP + FN)
    """
    y_true = np.asarray(y_true).flatten()
    y_pred = np.asarray(y_pred).flatten()

    tp = np.sum((y_true == 1) & (y_pred == 1))
    fn = np.sum((y_true == 1) & (y_pred == 0))

    if tp + fn == 0:
        return 0.0
    return float(tp / (tp + fn))


def specificity(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate specificity (True Negative Rate).

    specificity = TN / (TN + FP)
    """
    y_true = np.asarray(y_true).flatten()
    y_pred = np.asarray(y_pred).flatten()

    tn = np.sum((y_true == 0) & (y_pred == 0))
    fp = np.sum((y_true == 0) & (y_pred == 1))

    if tn + fp == 0:
        return 0.0
    return float(tn / (tn + fp))


def find_optimal_threshold(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Find optimal classification threshold using Youden's J statistic.

    Youden's J = sensitivity + specificity - 1
    Finds the threshold that maximizes this value on the ROC curve.

    Args:
        y_true: Binary ground truth labels (0 or 1)
        y_score: Predicted probabilities for positive class

    Returns:
        Optimal threshold value
    """
    try:
        from sklearn.metrics import roc_curve
    except ImportError:
        raise ImportError("scikit-learn required for threshold optimization")

    y_true = np.asarray(y_true).flatten()
    y_score = np.asarray(y_score).flatten()

    fpr, tpr, thresholds = roc_curve(y_true, y_score)

    # Youden's J statistic: J = sensitivity + specificity - 1 = TPR - FPR
    j_scores = tpr - fpr
    optimal_idx = np.argmax(j_scores)

    return float(thresholds[optimal_idx])


def classification_metrics(
    y_true: np.ndarray,
    y_score: np.ndarray,
    threshold: Optional[float] = None
) -> Dict[str, float]:
    """Calculate all classification metrics at once.

    Uses Youden's J statistic to find optimal threshold if not provided.

    Args:
        y_true: Binary ground truth labels (0 or 1)
        y_score: Predicted probabilities for positive class
        threshold: Classification threshold (default: optimal via Youden's J)

    Returns:
        Dictionary with all classification metrics
    """
    y_true = np.asarray(y_true).flatten()
    y_score = np.asarray(y_score).flatten()

    # Find optimal threshold if not provided
    if threshold is None:
        threshold = find_optimal_threshold(y_true, y_score)

    # Apply threshold to get predictions
    y_pred = (y_score >= threshold).astype(int)

    return {
        'accuracy': accuracy(y_true, y_pred),
        'balanced_accuracy': balanced_accuracy(y_true, y_pred),
        'auroc': auroc(y_true, y_score),
        'auprc': auprc(y_true, y_score),
        'sensitivity': sensitivity(y_true, y_pred),
        'specificity': specificity(y_true, y_pred),
        'optimal_threshold': threshold,
    }


# =============================================================================
# Regression Metrics
# =============================================================================

def mse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Mean Squared Error."""
    return float(np.mean((y_true - y_pred) ** 2))


def mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Mean Absolute Error."""
    return float(np.mean(np.abs(y_true - y_pred)))


def correlation(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate Pearson correlation coefficient."""
    if y_true.std() == 0 or y_pred.std() == 0:
        return 0.0
    return float(np.corrcoef(y_true.flatten(), y_pred.flatten())[0, 1])


def regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Calculate all regression metrics at once.

    Args:
        y_true: Ground truth values
        y_pred: Predicted values

    Returns:
        Dictionary with all regression metrics
    """
    return {
        'mse': mse(y_true, y_pred),
        'mae': mae(y_true, y_pred),
        'correlation': correlation(y_true, y_pred),
    }


# =============================================================================
# Sparse/Timeseries Metrics
# =============================================================================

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


def non_zero_correlation(
    y_true: np.ndarray, y_pred: np.ndarray, threshold: float = 1e-6
) -> float:
    """Calculate Pearson correlation only on non-zero targets.

    For sparse signals like intensity where ~25% are silence (zero).
    Focuses on how well the model captures the active signal dynamics.

    Args:
        y_true: Ground truth
        y_pred: Predictions
        threshold: Values below this are considered zero

    Returns:
        Correlation on non-zero targets only
    """
    mask = np.abs(y_true) > threshold
    if mask.sum() < 2:  # Need at least 2 points
        return float("nan")
    return correlation(y_true[mask], y_pred[mask])


def silence_detection_metrics(
    y_true: np.ndarray, y_pred: np.ndarray, threshold: float = 1e-6
) -> Dict[str, float]:
    """Calculate binary classification metrics for silence detection.

    Treats the problem as: Is this timepoint silent (y=0) or not?
    Useful for evaluating if the model captures silence vs activity structure.

    Args:
        y_true: Ground truth signal
        y_pred: Predicted signal
        threshold: Values below this are considered silence

    Returns:
        Dictionary with silence detection metrics:
        - silence_accuracy: Overall accuracy of silence/non-silence classification
        - silence_precision: Of predicted non-silence, how many are correct
        - silence_recall: Of actual non-silence, how many are detected
        - silence_f1: Harmonic mean of precision and recall
        - sparsity: Proportion of zeros in ground truth
    """
    y_true = np.asarray(y_true).flatten()
    y_pred = np.asarray(y_pred).flatten()

    # Binary labels: 0 = silence, 1 = active
    y_true_bin = (np.abs(y_true) > threshold).astype(int)
    y_pred_bin = (np.abs(y_pred) > threshold).astype(int)

    # Confusion matrix elements
    tp = np.sum((y_true_bin == 1) & (y_pred_bin == 1))  # Active correct
    tn = np.sum((y_true_bin == 0) & (y_pred_bin == 0))  # Silence correct
    fp = np.sum((y_true_bin == 0) & (y_pred_bin == 1))  # False active
    fn = np.sum((y_true_bin == 1) & (y_pred_bin == 0))  # Missed active

    total = len(y_true_bin)
    sparsity = np.sum(y_true_bin == 0) / total if total > 0 else 0.0

    # Metrics (for detecting non-silence)
    acc = (tp + tn) / total if total > 0 else 0.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

    return {
        'silence_accuracy': float(acc),
        'silence_precision': float(precision),
        'silence_recall': float(recall),
        'silence_f1': float(f1),
        'sparsity': float(sparsity),
    }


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


def r_squared(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Calculate R-squared (coefficient of determination).

    R² = 1 - (SS_res / SS_tot)

    - R² = 1: Perfect prediction
    - R² = 0: Predicts the mean
    - R² < 0: Worse than predicting the mean
    """
    y_true = np.asarray(y_true).flatten()
    y_pred = np.asarray(y_pred).flatten()

    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)

    if ss_tot == 0:
        return 0.0

    return float(1 - (ss_res / ss_tot))


def timeseries_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    tolerance: int = 2,
    include_sparse_metrics: bool = True,
) -> Dict[str, float]:
    """Calculate all timeseries prediction metrics at once.

    Designed for fMRI → continuous signal prediction tasks.

    Args:
        y_true: Ground truth timeseries (n_timepoints,) or (n_subjects, n_timepoints)
        y_pred: Predicted timeseries (same shape as y_true)
        tolerance: Tolerance for peak matching in peak_f1
        include_sparse_metrics: Whether to include sparse-aware metrics (default: True)

    Returns:
        Dictionary with timeseries metrics:
        - correlation: Pearson correlation (primary metric for timeseries)
        - r_squared: Coefficient of determination
        - mse: Mean Squared Error
        - mae: Mean Absolute Error
        - non_zero_mse: MSE on non-zero targets (for sparse signals)
        - non_zero_correlation: Correlation on non-zero targets
        - peak_f1: F1 score for peak detection
        - (if include_sparse_metrics) silence_* metrics for sparse signals
    """
    y_true = np.asarray(y_true).flatten()
    y_pred = np.asarray(y_pred).flatten()

    metrics_dict = {
        'correlation': correlation(y_true, y_pred),
        'r_squared': r_squared(y_true, y_pred),
        'mse': mse(y_true, y_pred),
        'mae': mae(y_true, y_pred),
        'non_zero_mse': non_zero_mse(y_true, y_pred),
        'non_zero_correlation': non_zero_correlation(y_true, y_pred),
        'peak_f1': peak_f1(y_true, y_pred, tolerance=tolerance),
    }

    # Add sparse-aware metrics for zero-inflated data (e.g., intensity)
    if include_sparse_metrics:
        silence_metrics = silence_detection_metrics(y_true, y_pred)
        metrics_dict.update(silence_metrics)

    return metrics_dict


def multioutput_timeseries_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
) -> Dict[str, float]:
    """Calculate metrics for multi-output timeseries prediction.

    For embedding prediction tasks (GloVe, BERT) where target is
    (n_timepoints, n_components).

    Based on Caucheteux & King (2022) Communications Biology:
    - Compute correlation per dimension
    - Average across dimensions

    Args:
        y_true: Ground truth (n_timepoints, n_components) or (n_samples, n_components)
        y_pred: Predictions (same shape)

    Returns:
        Dictionary with:
        - correlation: Average Pearson correlation across dimensions
        - r_squared: Average R² across dimensions
        - mse: Average MSE across dimensions
        - mae: Average MAE across dimensions
        - per_dim_correlation: List of per-dimension correlations
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)

    # Ensure 2D
    if y_true.ndim == 1:
        y_true = y_true.reshape(-1, 1)
        y_pred = y_pred.reshape(-1, 1)

    n_dims = y_true.shape[1]

    # Compute per-dimension metrics
    dim_correlations = []
    dim_r2 = []
    dim_mse = []
    dim_mae = []

    for d in range(n_dims):
        dim_correlations.append(correlation(y_true[:, d], y_pred[:, d]))
        dim_r2.append(r_squared(y_true[:, d], y_pred[:, d]))
        dim_mse.append(mse(y_true[:, d], y_pred[:, d]))
        dim_mae.append(mae(y_true[:, d], y_pred[:, d]))

    # Average across dimensions (excluding NaN)
    valid_corrs = [c for c in dim_correlations if not np.isnan(c)]
    valid_r2 = [r for r in dim_r2 if not np.isnan(r)]

    return {
        'correlation': float(np.mean(valid_corrs)) if valid_corrs else float('nan'),
        'r_squared': float(np.mean(valid_r2)) if valid_r2 else float('nan'),
        'mse': float(np.mean(dim_mse)),
        'mae': float(np.mean(dim_mae)),
        'per_dim_correlation': dim_correlations,
        'n_dimensions': n_dims,
    }


def subject_averaged_correlation(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    subject_ids: np.ndarray,
) -> Tuple[float, float]:
    """Calculate correlation averaged across subjects.

    For timeseries tasks, we often want per-subject correlation
    then average across subjects (more statistically valid).

    Args:
        y_true: Ground truth (n_total_timepoints,)
        y_pred: Predictions (n_total_timepoints,)
        subject_ids: Subject ID for each timepoint (n_total_timepoints,)

    Returns:
        (mean_correlation, std_correlation)
    """
    unique_subjects = np.unique(subject_ids)
    correlations = []

    for subj in unique_subjects:
        mask = subject_ids == subj
        if mask.sum() > 1:  # Need at least 2 points for correlation
            r = correlation(y_true[mask], y_pred[mask])
            if not np.isnan(r):
                correlations.append(r)

    if len(correlations) == 0:
        return 0.0, 0.0

    return float(np.mean(correlations)), float(np.std(correlations))
