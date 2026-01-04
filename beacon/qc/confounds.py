"""Confounds validation QC module.

Validates fMRIPrep confounds TSV files for required columns and data quality.

References:
- fMRIPrep documentation: Confounds output specification
- Ciric et al., 2017: Confound regression strategies (PMC5483393)
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import numpy as np
import pandas as pd

from .base import BaseQC, QCMetric


class ConfoundsQC(BaseQC):
    """Confounds file validation quality control.

    Validates that confounds TSV files contain required columns
    and have acceptable data quality (NaN proportions, etc.).

    Default required columns:
    - framewise_displacement
    - trans_x, trans_y, trans_z
    - rot_x, rot_y, rot_z
    """

    # Minimum required columns for motion regression
    REQUIRED_COLUMNS = [
        "framewise_displacement",
        "trans_x",
        "trans_y",
        "trans_z",
        "rot_x",
        "rot_y",
        "rot_z",
    ]

    # Additional useful columns
    OPTIONAL_COLUMNS = [
        "dvars",
        "std_dvars",
        "global_signal",
        "csf",
        "white_matter",
    ]

    @property
    def name(self) -> str:
        return "confounds"

    def check(
        self,
        confounds_path: Union[str, Path],
        required_columns: Optional[List[str]] = None,
    ) -> Dict[str, QCMetric]:
        """Validate confounds file.

        Args:
            confounds_path: Path to fMRIPrep confounds TSV file
            required_columns: Optional list of required column names

        Returns:
            Dictionary of QCMetric objects
        """
        confounds_path = Path(confounds_path)
        if not confounds_path.exists():
            raise FileNotFoundError(f"Confounds file not found: {confounds_path}")

        # Load confounds
        df = pd.read_csv(confounds_path, sep="\t")

        # Use default required columns if not specified
        required = required_columns or self.config.get(
            "required_columns", self.REQUIRED_COLUMNS
        )

        metrics = {}

        # Check required columns
        missing_columns = [col for col in required if col not in df.columns]
        present_columns = [col for col in required if col in df.columns]

        completeness = len(present_columns) / len(required) * 100 if required else 100
        metrics["column_completeness"] = QCMetric(
            name="column_completeness",
            value=completeness,
            threshold_warning=99.9,  # < 100% triggers warning
            threshold_exclude=80,
            unit="%",
        )
        metrics["column_completeness"].evaluate(higher_is_worse=False)

        # Store missing columns for reporting
        if missing_columns:
            metrics["_missing_columns"] = missing_columns

        # Check NaN proportion in required columns
        nan_proportions = {}
        for col in present_columns:
            nan_prop = df[col].isna().sum() / len(df) * 100
            nan_proportions[col] = nan_prop

        # First row of FD is expected to be NaN
        if "framewise_displacement" in nan_proportions:
            # Adjust: first NaN is expected
            expected_nan = 1 / len(df) * 100
            nan_proportions["framewise_displacement"] = max(
                0, nan_proportions["framewise_displacement"] - expected_nan
            )

        # Overall NaN proportion
        if nan_proportions:
            avg_nan = np.mean(list(nan_proportions.values()))
            metrics["nan_proportion"] = QCMetric(
                name="nan_proportion",
                value=avg_nan,
                threshold_warning=5,
                threshold_exclude=20,
                unit="%",
            )
            metrics["nan_proportion"].evaluate(higher_is_worse=True)

        # Number of columns (informational)
        metrics["n_columns"] = QCMetric(
            name="n_columns",
            value=float(len(df.columns)),
        )

        # Number of timepoints
        metrics["n_timepoints"] = QCMetric(
            name="n_timepoints",
            value=float(len(df)),
        )

        # Check for aCompCor columns (useful for denoising)
        acompcor_cols = [c for c in df.columns if c.startswith("a_comp_cor")]
        metrics["n_acompcor"] = QCMetric(
            name="n_acompcor",
            value=float(len(acompcor_cols)),
        )

        # Check for cosine regressors (high-pass filter)
        cosine_cols = [c for c in df.columns if c.startswith("cosine")]
        metrics["n_cosine"] = QCMetric(
            name="n_cosine",
            value=float(len(cosine_cols)),
        )

        return metrics

    def get_available_confounds(
        self,
        confounds_path: Union[str, Path],
    ) -> Dict[str, List[str]]:
        """Get available confounds grouped by category.

        Args:
            confounds_path: Path to confounds TSV

        Returns:
            Dictionary with confound categories and column names
        """
        df = pd.read_csv(confounds_path, sep="\t")
        columns = df.columns.tolist()

        categories = {
            "motion_6": [c for c in columns if c in [
                "trans_x", "trans_y", "trans_z", "rot_x", "rot_y", "rot_z"
            ]],
            "motion_derivatives": [c for c in columns if "_derivative" in c and (
                c.startswith("trans_") or c.startswith("rot_")
            )],
            "motion_power2": [c for c in columns if "_power2" in c and (
                c.startswith("trans_") or c.startswith("rot_")
            )],
            "qc_metrics": [c for c in columns if c in [
                "framewise_displacement", "dvars", "std_dvars", "rmsd"
            ]],
            "tissue_signals": [c for c in columns if c in [
                "global_signal", "csf", "white_matter"
            ]],
            "acompcor": [c for c in columns if c.startswith("a_comp_cor")],
            "tcompcor": [c for c in columns if c.startswith("t_comp_cor")],
            "cosine": [c for c in columns if c.startswith("cosine")],
        }

        return {k: v for k, v in categories.items() if v}


def validate_confounds(
    confounds_path: Union[str, Path],
) -> Dict[str, Any]:
    """Standalone function to validate confounds file.

    Args:
        confounds_path: Path to fMRIPrep confounds TSV

    Returns:
        Dictionary with validation results
    """
    config = {"thresholds": {}}
    qc = ConfoundsQC(config)
    metrics = qc.check(confounds_path)

    result = {
        name: m.value for name, m in metrics.items()
        if not name.startswith("_")
    }

    # Add missing columns if any
    if "_missing_columns" in metrics:
        result["missing_columns"] = metrics["_missing_columns"]

    # Add available confounds
    result["available_confounds"] = qc.get_available_confounds(confounds_path)

    return result
