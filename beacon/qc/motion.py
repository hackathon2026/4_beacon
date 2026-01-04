"""Motion QC module.

Computes Framewise Displacement (FD) and DVARS metrics from fMRIPrep confounds.

References:
- Power et al., 2012: FD and DVARS definitions (PMC3254728)
- Power et al., 2014: Scrubbing methodology, 0.2mm threshold (PMC3849338)
- Siegel et al., 2014: Censoring benefits (PMC3895106)
"""

from pathlib import Path
from typing import Any, Dict, Optional, Union

import numpy as np
import pandas as pd

from .base import BaseQC, QCMetric


class MotionQC(BaseQC):
    """Motion quality control using FD and DVARS.

    Extracts motion metrics from fMRIPrep confounds TSV files.
    Computes summary statistics and evaluates against thresholds.

    Metrics computed:
    - mean_fd: Mean framewise displacement (mm)
    - max_fd: Maximum FD (mm)
    - std_fd: Standard deviation of FD
    - pct_high_motion: Percentage of volumes with FD > threshold
    - mean_dvars: Mean DVARS (raw)
    - mean_std_dvars: Mean standardized DVARS
    - fd_dvars_corr: Correlation between FD and DVARS
    """

    @property
    def name(self) -> str:
        return "motion"

    def check(
        self,
        confounds_path: Union[str, Path],
        fd_column: str = "framewise_displacement",
        dvars_column: str = "dvars",
        std_dvars_column: str = "std_dvars",
    ) -> Dict[str, QCMetric]:
        """Run motion QC on confounds file.

        Args:
            confounds_path: Path to fMRIPrep confounds TSV file
            fd_column: Column name for FD
            dvars_column: Column name for DVARS
            std_dvars_column: Column name for standardized DVARS

        Returns:
            Dictionary of QCMetric objects
        """
        confounds_path = Path(confounds_path)
        if not confounds_path.exists():
            raise FileNotFoundError(f"Confounds file not found: {confounds_path}")

        # Load confounds
        df = pd.read_csv(confounds_path, sep="\t")

        metrics = {}

        # Get thresholds
        motion_thresholds = self.thresholds.get("motion", {})
        fd_warn = motion_thresholds.get("fd_warning", 0.3)
        fd_excl = motion_thresholds.get("fd_exclude", 0.5)
        dvars_warn = motion_thresholds.get("dvars_warning", 1.5)
        dvars_excl = motion_thresholds.get("dvars_exclude", 2.0)
        pct_warn = motion_thresholds.get("pct_high_motion_warning", 20)
        pct_excl = motion_thresholds.get("pct_high_motion_exclude", 40)

        # === FD Metrics ===
        if fd_column in df.columns:
            fd = df[fd_column].dropna().values

            # Mean FD
            mean_fd = float(np.mean(fd))
            metrics["mean_fd"] = QCMetric(
                name="mean_fd",
                value=mean_fd,
                threshold_warning=fd_warn,
                threshold_exclude=fd_excl,
                unit="mm",
            )
            metrics["mean_fd"].evaluate(higher_is_worse=True)

            # Max FD
            max_fd = float(np.max(fd))
            metrics["max_fd"] = QCMetric(
                name="max_fd",
                value=max_fd,
                threshold_warning=3.0,  # Commonly used
                threshold_exclude=5.0,
                unit="mm",
            )
            metrics["max_fd"].evaluate(higher_is_worse=True)

            # Std FD
            std_fd = float(np.std(fd))
            metrics["std_fd"] = QCMetric(
                name="std_fd",
                value=std_fd,
                unit="mm",
            )

            # Percentage high motion (FD > 0.5mm by default)
            high_motion_thresh = motion_thresholds.get("high_motion_threshold", 0.5)
            pct_high = float(np.sum(fd > high_motion_thresh) / len(fd) * 100)
            metrics["pct_high_motion"] = QCMetric(
                name="pct_high_motion",
                value=pct_high,
                threshold_warning=pct_warn,
                threshold_exclude=pct_excl,
                unit="%",
            )
            metrics["pct_high_motion"].evaluate(higher_is_worse=True)

            # Number of volumes
            metrics["n_volumes"] = QCMetric(
                name="n_volumes",
                value=float(len(fd)),
            )

        # === DVARS Metrics ===
        if dvars_column in df.columns:
            dvars = df[dvars_column].dropna().values
            mean_dvars = float(np.mean(dvars))
            metrics["mean_dvars"] = QCMetric(
                name="mean_dvars",
                value=mean_dvars,
            )

        if std_dvars_column in df.columns:
            std_dvars = df[std_dvars_column].dropna().values
            mean_std_dvars = float(np.mean(std_dvars))
            metrics["mean_std_dvars"] = QCMetric(
                name="mean_std_dvars",
                value=mean_std_dvars,
                threshold_warning=dvars_warn,
                threshold_exclude=dvars_excl,
            )
            metrics["mean_std_dvars"].evaluate(higher_is_worse=True)

        # === FD-DVARS Correlation ===
        if fd_column in df.columns and dvars_column in df.columns:
            fd = df[fd_column].dropna()
            dvars = df[dvars_column].dropna()

            # Align lengths (first FD value is often NaN)
            min_len = min(len(fd), len(dvars))
            if min_len > 10:
                corr = np.corrcoef(fd.iloc[:min_len], dvars.iloc[:min_len])[0, 1]
                metrics["fd_dvars_corr"] = QCMetric(
                    name="fd_dvars_corr",
                    value=float(corr) if not np.isnan(corr) else 0.0,
                )

        return metrics

    def check_multi_run(
        self,
        confounds_paths: list,
        **kwargs,
    ) -> Dict[str, QCMetric]:
        """Run motion QC on multiple runs and compute summary.

        Args:
            confounds_paths: List of confounds file paths
            **kwargs: Additional arguments for check()

        Returns:
            Summary metrics across all runs
        """
        all_fd = []
        all_dvars = []

        for path in confounds_paths:
            df = pd.read_csv(path, sep="\t")
            if "framewise_displacement" in df.columns:
                all_fd.extend(df["framewise_displacement"].dropna().values)
            if "dvars" in df.columns:
                all_dvars.extend(df["dvars"].dropna().values)

        metrics = {}
        motion_thresholds = self.thresholds.get("motion", {})

        if all_fd:
            fd_arr = np.array(all_fd)
            metrics["mean_fd_all_runs"] = QCMetric(
                name="mean_fd_all_runs",
                value=float(np.mean(fd_arr)),
                threshold_warning=motion_thresholds.get("fd_warning", 0.3),
                threshold_exclude=motion_thresholds.get("fd_exclude", 0.5),
                unit="mm",
            )
            metrics["mean_fd_all_runs"].evaluate(higher_is_worse=True)

        return metrics


def analyze_motion_from_confounds(
    confounds_path: Union[str, Path],
    config: Optional[Dict[str, Any]] = None,
) -> Dict[str, float]:
    """Standalone function to analyze motion from confounds file.

    Convenience function for quick analysis without instantiating MotionQC.

    Args:
        confounds_path: Path to fMRIPrep confounds TSV
        config: Optional configuration dictionary

    Returns:
        Dictionary of motion metrics
    """
    config = config or {"thresholds": {"motion": {}}}
    qc = MotionQC(config)
    metrics = qc.check(confounds_path)
    return {name: m.value for name, m in metrics.items()}
