"""Temporal SNR (tSNR) QC module.

Computes temporal signal-to-noise ratio from preprocessed BOLD data.

References:
- Murphy et al., 2007: tSNR definition and thresholds (PMC2223273)
- Krueger & Glover: 3T physiological limits (~87 for GM)
"""

from pathlib import Path
from typing import Any, Dict, Optional, Union

import numpy as np

from .base import BaseQC, QCMetric

# Try to import nibabel, but make it optional
try:
    import nibabel as nib
    HAS_NIBABEL = True
except ImportError:
    HAS_NIBABEL = False


class tSNRQC(BaseQC):
    """Temporal SNR quality control.

    Computes tSNR from preprocessed BOLD images as mean/std across time.

    Metrics computed:
    - mean_tsnr: Mean tSNR across brain mask
    - median_tsnr: Median tSNR
    - std_tsnr: Standard deviation of tSNR
    - pct_below_threshold: Percentage of voxels below threshold
    """

    @property
    def name(self) -> str:
        return "tsnr"

    def check(
        self,
        bold_path: Union[str, Path],
        mask_path: Optional[Union[str, Path]] = None,
        compute_map: bool = False,
    ) -> Dict[str, QCMetric]:
        """Compute tSNR metrics from BOLD image.

        Args:
            bold_path: Path to preprocessed BOLD NIfTI
            mask_path: Optional path to brain mask
            compute_map: Whether to compute and return tSNR map

        Returns:
            Dictionary of QCMetric objects
        """
        if not HAS_NIBABEL:
            raise ImportError(
                "nibabel is required for tSNR computation. "
                "Install with: pip install nibabel"
            )

        bold_path = Path(bold_path)
        if not bold_path.exists():
            raise FileNotFoundError(f"BOLD file not found: {bold_path}")

        # Load BOLD data
        img = nib.load(bold_path)
        data = img.get_fdata()

        # Ensure 4D
        if data.ndim != 4:
            raise ValueError(f"Expected 4D BOLD image, got {data.ndim}D")

        # Load or create mask
        if mask_path:
            mask_path = Path(mask_path)
            if mask_path.exists():
                mask = nib.load(mask_path).get_fdata() > 0
            else:
                # Fall back to intensity-based mask
                mask = data.mean(axis=-1) > 0
        else:
            mask = data.mean(axis=-1) > 0

        # Compute tSNR: mean / std across time
        with np.errstate(divide="ignore", invalid="ignore"):
            mean_img = data.mean(axis=-1)
            std_img = data.std(axis=-1)
            tsnr = np.where(std_img > 0, mean_img / std_img, 0)

        # Apply mask
        tsnr_masked = tsnr[mask]
        tsnr_masked = tsnr_masked[np.isfinite(tsnr_masked)]

        # Get thresholds
        tsnr_thresholds = self.thresholds.get("tsnr", {})
        warn_thresh = tsnr_thresholds.get("warning", 40)
        excl_thresh = tsnr_thresholds.get("exclude", 30)

        metrics = {}

        # Mean tSNR
        mean_tsnr = float(np.mean(tsnr_masked))
        metrics["mean_tsnr"] = QCMetric(
            name="mean_tsnr",
            value=mean_tsnr,
            threshold_warning=warn_thresh,
            threshold_exclude=excl_thresh,
        )
        metrics["mean_tsnr"].evaluate(higher_is_worse=False)

        # Median tSNR
        median_tsnr = float(np.median(tsnr_masked))
        metrics["median_tsnr"] = QCMetric(
            name="median_tsnr",
            value=median_tsnr,
            threshold_warning=warn_thresh,
            threshold_exclude=excl_thresh,
        )
        metrics["median_tsnr"].evaluate(higher_is_worse=False)

        # Std tSNR
        std_tsnr = float(np.std(tsnr_masked))
        metrics["std_tsnr"] = QCMetric(
            name="std_tsnr",
            value=std_tsnr,
        )

        # Percentage below threshold
        pct_below = float(np.sum(tsnr_masked < warn_thresh) / len(tsnr_masked) * 100)
        metrics["pct_below_threshold"] = QCMetric(
            name="pct_below_threshold",
            value=pct_below,
            threshold_warning=20,
            threshold_exclude=40,
            unit="%",
        )
        metrics["pct_below_threshold"].evaluate(higher_is_worse=True)

        # Number of voxels in mask
        metrics["n_voxels"] = QCMetric(
            name="n_voxels",
            value=float(len(tsnr_masked)),
        )

        # Store tSNR map if requested
        if compute_map:
            metrics["_tsnr_map"] = tsnr  # Not a QCMetric, but useful for visualization

        return metrics

    def check_from_precomputed(
        self,
        tsnr_values: np.ndarray,
    ) -> Dict[str, QCMetric]:
        """Compute metrics from precomputed tSNR values.

        Useful when tSNR is already computed by MRIQC or another tool.

        Args:
            tsnr_values: Array of tSNR values (masked, 1D)

        Returns:
            Dictionary of QCMetric objects
        """
        tsnr_thresholds = self.thresholds.get("tsnr", {})
        warn_thresh = tsnr_thresholds.get("warning", 40)
        excl_thresh = tsnr_thresholds.get("exclude", 30)

        metrics = {}

        mean_tsnr = float(np.mean(tsnr_values))
        metrics["mean_tsnr"] = QCMetric(
            name="mean_tsnr",
            value=mean_tsnr,
            threshold_warning=warn_thresh,
            threshold_exclude=excl_thresh,
        )
        metrics["mean_tsnr"].evaluate(higher_is_worse=False)

        return metrics


def compute_tsnr(
    bold_path: Union[str, Path],
    mask_path: Optional[Union[str, Path]] = None,
) -> Dict[str, float]:
    """Standalone function to compute tSNR.

    Args:
        bold_path: Path to preprocessed BOLD NIfTI
        mask_path: Optional path to brain mask

    Returns:
        Dictionary of tSNR metrics
    """
    config = {"thresholds": {"tsnr": {"warning": 40, "exclude": 30}}}
    qc = tSNRQC(config)
    metrics = qc.check(bold_path, mask_path)
    return {name: m.value for name, m in metrics.items() if not name.startswith("_")}
