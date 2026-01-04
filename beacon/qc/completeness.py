"""File completeness QC module.

Verifies that all required fMRIPrep output files exist.

References:
- Esteban et al., 2019: fMRIPrep outputs (PMC6319393)
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union

from .base import BaseQC, QCMetric


class CompletenessQC(BaseQC):
    """File completeness quality control.

    Verifies that all required fMRIPrep output files exist for a subject/run.

    Default required files:
    - Preprocessed BOLD (*_desc-preproc_bold.nii.gz)
    - Confounds (*_desc-confounds_timeseries.tsv)
    - Brain mask (*_desc-brain_mask.nii.gz)
    """

    # Default required file patterns
    DEFAULT_REQUIRED_FILES = [
        "*_desc-preproc_bold.nii.gz",
        "*_desc-confounds_timeseries.tsv",
        "*_desc-brain_mask.nii.gz",
    ]

    @property
    def name(self) -> str:
        return "completeness"

    def check(
        self,
        func_dir: Union[str, Path],
        run_pattern: Optional[str] = None,
        required_patterns: Optional[List[str]] = None,
    ) -> Dict[str, QCMetric]:
        """Check file completeness for a functional directory.

        Args:
            func_dir: Path to subject's func/ directory
            run_pattern: Optional pattern to filter specific runs (e.g., 'task-rest')
            required_patterns: Optional list of required file patterns

        Returns:
            Dictionary of QCMetric objects
        """
        func_dir = Path(func_dir)
        if not func_dir.exists():
            raise FileNotFoundError(f"Func directory not found: {func_dir}")

        # Use default patterns if not specified
        patterns = required_patterns or self.config.get(
            "required_files", self.DEFAULT_REQUIRED_FILES
        )

        metrics = {}
        missing_files = []
        found_files = []

        for pattern in patterns:
            # Apply run filter if specified
            if run_pattern:
                full_pattern = f"*{run_pattern}*{pattern}"
            else:
                full_pattern = pattern

            matches = list(func_dir.glob(full_pattern))

            if matches:
                found_files.extend(matches)
            else:
                missing_files.append(full_pattern)

        # Completeness ratio
        total_patterns = len(patterns)
        found_patterns = total_patterns - len(missing_files)
        completeness = found_patterns / total_patterns * 100 if total_patterns > 0 else 0

        metrics["completeness"] = QCMetric(
            name="completeness",
            value=completeness,
            threshold_warning=100,  # Warn if not 100%
            threshold_exclude=50,   # Exclude if less than half
            unit="%",
        )
        metrics["completeness"].evaluate(higher_is_worse=False)

        # Boolean metrics for each file type
        metrics["bold_exists"] = QCMetric(
            name="bold_exists",
            value=1.0 if any("preproc_bold" in str(f) for f in found_files) else 0.0,
        )

        metrics["confounds_exists"] = QCMetric(
            name="confounds_exists",
            value=1.0 if any("confounds" in str(f) for f in found_files) else 0.0,
        )

        metrics["mask_exists"] = QCMetric(
            name="mask_exists",
            value=1.0 if any("brain_mask" in str(f) for f in found_files) else 0.0,
        )

        # Store missing files for reporting
        if missing_files:
            metrics["_missing_files"] = missing_files

        return metrics

    def check_subject(
        self,
        subject_dir: Union[str, Path],
        space: str = "MNI152NLin2009cAsym",
    ) -> Dict[str, Any]:
        """Check completeness for all runs of a subject.

        Args:
            subject_dir: Path to subject derivatives directory
            space: Expected output space

        Returns:
            Dictionary with per-run completeness info
        """
        subject_dir = Path(subject_dir)
        results = {}

        # Check func directory
        func_dir = subject_dir / "func"
        if func_dir.exists():
            # Find all BOLD files to identify runs
            bold_files = list(func_dir.glob(f"*space-{space}*_desc-preproc_bold.nii.gz"))

            if bold_files:
                for bold_file in bold_files:
                    # Extract run identifier from filename
                    # e.g., sub-001_ses-01_task-rest_run-01_space-MNI..._desc-preproc_bold.nii.gz
                    name_parts = bold_file.name.split("_space-")[0]
                    run_id = name_parts

                    # Check this specific run
                    run_metrics = self.check(func_dir, run_pattern=name_parts)
                    results[run_id] = {
                        name: m.value for name, m in run_metrics.items()
                        if not name.startswith("_")
                    }
            else:
                results["no_bold_files"] = True

        # Check anat directory
        anat_dir = subject_dir / "anat"
        if anat_dir.exists():
            t1w_files = list(anat_dir.glob(f"*space-{space}*_desc-preproc_T1w.nii.gz"))
            results["t1w_exists"] = len(t1w_files) > 0

        return results


def check_subject_completeness(
    derivatives_dir: Union[str, Path],
    subject_id: str,
    space: str = "MNI152NLin2009cAsym",
) -> Dict[str, Any]:
    """Standalone function to check subject completeness.

    Args:
        derivatives_dir: Path to derivatives directory
        subject_id: Subject ID (e.g., 'sub-001')
        space: Expected output space

    Returns:
        Dictionary with completeness info
    """
    derivatives_dir = Path(derivatives_dir)
    subject_dir = derivatives_dir / subject_id

    if not subject_dir.exists():
        return {"exists": False, "error": f"Subject directory not found: {subject_dir}"}

    config = {"thresholds": {}}
    qc = CompletenessQC(config)
    return qc.check_subject(subject_dir, space)
