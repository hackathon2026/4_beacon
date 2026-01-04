"""QC Pipeline orchestrator.

Coordinates all QC checks for a dataset and generates reports.
"""

import logging
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import yaml

from .base import RunQCResult, QCMetric
from .results import QCResult, GroupQCResult
from .motion import MotionQC
from .tsnr import tSNRQC
from .completeness import CompletenessQC
from .confounds import ConfoundsQC

logger = logging.getLogger(__name__)


class QCPipeline:
    """Orchestrates QC checks for fMRI datasets.

    Runs all QC modules on a dataset and aggregates results.
    Supports parallel processing for large datasets.

    Example:
        config = load_config("configs/qc/song.yaml")
        pipeline = QCPipeline(config)
        results = pipeline.run_all(n_jobs=4)
        pipeline.generate_summary(results, output_dir)
    """

    def __init__(self, config: Dict[str, Any]):
        """Initialize QC pipeline.

        Args:
            config: Configuration dictionary with dataset info and thresholds
        """
        self.config = config
        self.dataset_id = config.get("dataset_id", "unknown")
        self.data_dir = Path(config.get("data_dir", "."))
        self.derivatives_dir = self.data_dir / "derivatives"
        self.space = config.get("space", "MNI152NLin2009cAsym")

        # Initialize QC modules
        self.motion_qc = MotionQC(config)
        self.completeness_qc = CompletenessQC(config)
        self.confounds_qc = ConfoundsQC(config)

        # tSNR is optional (requires nibabel)
        try:
            self.tsnr_qc = tSNRQC(config)
            self.has_tsnr = True
        except ImportError:
            self.tsnr_qc = None
            self.has_tsnr = False
            logger.warning("nibabel not available, skipping tSNR QC")

    def discover_subjects(self) -> List[str]:
        """Discover all subjects in derivatives directory.

        Returns:
            List of subject IDs
        """
        if not self.derivatives_dir.exists():
            raise FileNotFoundError(f"Derivatives not found: {self.derivatives_dir}")

        subjects = []
        for subdir in sorted(self.derivatives_dir.iterdir()):
            if subdir.is_dir() and subdir.name.startswith("sub-"):
                subjects.append(subdir.name)

        return subjects

    def discover_runs(self, subject_id: str) -> List[Dict[str, Path]]:
        """Discover all runs for a subject.

        Args:
            subject_id: Subject identifier

        Returns:
            List of dictionaries with paths to BOLD, confounds, mask for each run
        """
        func_dir = self.derivatives_dir / subject_id

        # Handle session structure
        sessions = list(func_dir.glob("ses-*"))
        if sessions:
            # Multi-session structure
            run_dirs = []
            for ses_dir in sessions:
                ses_func = ses_dir / "func"
                if ses_func.exists():
                    run_dirs.append(ses_func)
        else:
            # Single session
            single_func = func_dir / "func"
            run_dirs = [single_func] if single_func.exists() else []

        runs = []
        for func_dir in run_dirs:
            # Find all BOLD files
            bold_pattern = f"*space-{self.space}*_desc-preproc_bold.nii.gz"
            bold_files = list(func_dir.glob(bold_pattern))

            for bold_file in bold_files:
                # Derive other file paths from BOLD filename
                base_name = bold_file.name.replace(
                    f"_space-{self.space}_res-2_desc-preproc_bold.nii.gz", ""
                ).replace(
                    f"_space-{self.space}_desc-preproc_bold.nii.gz", ""
                )

                # Find confounds
                confounds_pattern = f"{base_name}_desc-confounds_timeseries.tsv"
                confounds_files = list(func_dir.glob(confounds_pattern))
                confounds_path = confounds_files[0] if confounds_files else None

                # Find mask
                mask_pattern = f"*{base_name}*_desc-brain_mask.nii.gz"
                mask_files = list(func_dir.glob(mask_pattern))
                mask_path = mask_files[0] if mask_files else None

                # Extract run ID from base name
                run_id = base_name.replace(f"{subject_id}_", "")

                runs.append({
                    "run_id": run_id,
                    "bold_path": bold_file,
                    "confounds_path": confounds_path,
                    "mask_path": mask_path,
                })

        return runs

    def run_subject(
        self,
        subject_id: str,
        skip_tsnr: bool = False,
    ) -> QCResult:
        """Run QC for a single subject.

        Args:
            subject_id: Subject identifier
            skip_tsnr: Whether to skip tSNR computation (slow)

        Returns:
            QCResult for the subject
        """
        result = QCResult(
            dataset_id=self.dataset_id,
            subject_id=subject_id,
            config_used=self.config.get("thresholds"),
        )

        # Discover runs
        runs = self.discover_runs(subject_id)

        if not runs:
            logger.warning(f"No runs found for {subject_id}")
            result.overall_status = "exclude"
            result.exclusion_reasons.append("No runs found")
            return result

        # Process each run
        for run_info in runs:
            run_result = self._process_run(run_info, skip_tsnr)
            result.add_run(run_result)

        # Compute overall status
        result.compute_overall_status()

        return result

    def _process_run(
        self,
        run_info: Dict[str, Path],
        skip_tsnr: bool = False,
    ) -> RunQCResult:
        """Process a single run.

        Args:
            run_info: Dictionary with paths for this run
            skip_tsnr: Whether to skip tSNR

        Returns:
            RunQCResult
        """
        run_id = run_info["run_id"]
        run_result = RunQCResult(run_id=run_id)

        # === Motion QC ===
        if run_info["confounds_path"] and run_info["confounds_path"].exists():
            try:
                motion_metrics = self.motion_qc.check(run_info["confounds_path"])
                run_result.metrics["motion"] = motion_metrics

                # Add issues based on motion status
                for name, metric in motion_metrics.items():
                    if metric.status == "exclude":
                        run_result.issues.append(
                            f"Motion {name}: {metric.value:.3f} > {metric.threshold_exclude}"
                        )
                    elif metric.status == "warning":
                        run_result.issues.append(
                            f"Motion {name}: {metric.value:.3f} > {metric.threshold_warning} (warning)"
                        )
            except Exception as e:
                logger.error(f"Motion QC failed for {run_id}: {e}")
                run_result.issues.append(f"Motion QC failed: {e}")

            # === Confounds QC ===
            try:
                confounds_metrics = self.confounds_qc.check(run_info["confounds_path"])
                run_result.metrics["confounds"] = confounds_metrics
            except Exception as e:
                logger.error(f"Confounds QC failed for {run_id}: {e}")

        else:
            run_result.issues.append("Confounds file missing")

        # === tSNR QC (optional) ===
        if self.has_tsnr and not skip_tsnr:
            if run_info["bold_path"] and run_info["bold_path"].exists():
                try:
                    tsnr_metrics = self.tsnr_qc.check(
                        run_info["bold_path"],
                        run_info.get("mask_path"),
                    )
                    # Remove internal map if present
                    tsnr_metrics = {
                        k: v for k, v in tsnr_metrics.items()
                        if not k.startswith("_")
                    }
                    run_result.metrics["tsnr"] = tsnr_metrics

                    for name, metric in tsnr_metrics.items():
                        if metric.status == "exclude":
                            run_result.issues.append(
                                f"tSNR {name}: {metric.value:.1f} < {metric.threshold_exclude}"
                            )
                except Exception as e:
                    logger.error(f"tSNR QC failed for {run_id}: {e}")

        # Compute overall run status
        run_result.compute_overall_status()

        return run_result

    def run_all(
        self,
        subjects: Optional[List[str]] = None,
        n_jobs: int = 1,
        skip_tsnr: bool = False,
    ) -> List[QCResult]:
        """Run QC for all subjects.

        Args:
            subjects: Optional list of subjects (default: all)
            n_jobs: Number of parallel jobs
            skip_tsnr: Whether to skip tSNR (faster)

        Returns:
            List of QCResult objects
        """
        if subjects is None:
            subjects = self.discover_subjects()

        logger.info(f"Running QC on {len(subjects)} subjects")

        results = []

        if n_jobs == 1:
            # Sequential processing
            for i, subject_id in enumerate(subjects):
                logger.info(f"Processing {subject_id} ({i+1}/{len(subjects)})")
                result = self.run_subject(subject_id, skip_tsnr)
                results.append(result)
        else:
            # Parallel processing
            with ProcessPoolExecutor(max_workers=n_jobs) as executor:
                futures = {
                    executor.submit(self.run_subject, sid, skip_tsnr): sid
                    for sid in subjects
                }

                for future in as_completed(futures):
                    subject_id = futures[future]
                    try:
                        result = future.result()
                        results.append(result)
                        logger.info(f"Completed {subject_id}: {result.overall_status}")
                    except Exception as e:
                        logger.error(f"Failed {subject_id}: {e}")

        return results

    def generate_group_summary(
        self,
        results: List[QCResult],
    ) -> GroupQCResult:
        """Generate group-level summary from individual results.

        Args:
            results: List of individual QCResult objects

        Returns:
            GroupQCResult summary
        """
        n_subjects = len(results)
        n_pass = sum(1 for r in results if r.overall_status == "pass")
        n_warning = sum(1 for r in results if r.overall_status == "warning")
        n_exclude = sum(1 for r in results if r.overall_status == "exclude")

        # Collect exclusion/warning lists
        exclusion_list = []
        warning_list = []

        for r in results:
            if r.overall_status == "exclude":
                exclusion_list.append({
                    "subject_id": r.subject_id,
                    "reasons": r.exclusion_reasons,
                })
            elif r.overall_status == "warning":
                warning_list.append({
                    "subject_id": r.subject_id,
                    "reasons": r.warning_reasons,
                })

        # Compute motion statistics
        all_fd = []
        for r in results:
            summary = r.get_summary_metrics()
            if "motion_mean_fd_mean" in summary:
                all_fd.append(summary["motion_mean_fd_mean"])

        motion_stats = None
        if all_fd:
            import numpy as np
            motion_stats = {
                "mean_fd": {
                    "mean": float(np.mean(all_fd)),
                    "std": float(np.std(all_fd)),
                    "min": float(np.min(all_fd)),
                    "max": float(np.max(all_fd)),
                }
            }

        return GroupQCResult(
            dataset_id=self.dataset_id,
            n_subjects=n_subjects,
            n_pass=n_pass,
            n_warning=n_warning,
            n_exclude=n_exclude,
            exclusion_list=exclusion_list,
            warning_list=warning_list,
            motion_stats=motion_stats,
        )


def load_config(config_path: Union[str, Path]) -> Dict[str, Any]:
    """Load QC configuration from YAML file.

    Args:
        config_path: Path to YAML config file

    Returns:
        Configuration dictionary
    """
    config_path = Path(config_path)
    with open(config_path, "r") as f:
        return yaml.safe_load(f)
