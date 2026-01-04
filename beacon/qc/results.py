"""QC result management for BEACON.

Follows EvalResult pattern from beacon/evaluation/results.py.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import yaml

from .base import RunQCResult


@dataclass
class QCResult:
    """QC result container for a single subject.

    Attributes:
        dataset_id: Dataset identifier (e.g., 'song')
        subject_id: Subject identifier (e.g., 'sub-001')
        qc_version: QC pipeline version
        runs: List of per-run QC results
        overall_status: 'pass', 'warning', or 'exclude'
        exclusion_reasons: Reasons for exclusion
        warning_reasons: Reasons for warnings
        timestamp: When QC was run
        config_used: Configuration used for QC
    """

    # Required fields
    dataset_id: str
    subject_id: str
    qc_version: str = "1.0.0"

    # Run-level results
    runs: List[RunQCResult] = field(default_factory=list)

    # Status
    overall_status: str = "pass"
    exclusion_reasons: List[str] = field(default_factory=list)
    warning_reasons: List[str] = field(default_factory=list)

    # Metadata
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    config_used: Optional[Dict[str, Any]] = None

    def compute_overall_status(self) -> str:
        """Compute overall status from run statuses."""
        run_statuses = [run.status for run in self.runs]

        if "exclude" in run_statuses:
            self.overall_status = "exclude"
            # Collect exclusion reasons
            for run in self.runs:
                if run.status == "exclude":
                    for issue in run.issues:
                        if issue not in self.exclusion_reasons:
                            self.exclusion_reasons.append(issue)
        elif "warning" in run_statuses:
            self.overall_status = "warning"
            # Collect warning reasons
            for run in self.runs:
                if run.status == "warning":
                    for issue in run.issues:
                        if issue not in self.warning_reasons:
                            self.warning_reasons.append(issue)
        else:
            self.overall_status = "pass"

        return self.overall_status

    def add_run(self, run_result: RunQCResult) -> None:
        """Add a run result."""
        self.runs.append(run_result)

    def get_summary_metrics(self) -> Dict[str, float]:
        """Get summary metrics across all runs.

        Returns:
            Dictionary with mean/max values across runs
        """
        summary = {}

        # Collect all metric values by name
        metric_values: Dict[str, List[float]] = {}
        for run in self.runs:
            for category, metrics in run.metrics.items():
                for metric_name, metric in metrics.items():
                    key = f"{category}_{metric_name}"
                    if key not in metric_values:
                        metric_values[key] = []
                    metric_values[key].append(metric.value)

        # Compute summary statistics
        for key, values in metric_values.items():
            summary[f"{key}_mean"] = sum(values) / len(values)
            summary[f"{key}_max"] = max(values)
            summary[f"{key}_min"] = min(values)

        return summary

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for YAML serialization."""
        result = {
            "dataset_id": self.dataset_id,
            "subject_id": self.subject_id,
            "qc_version": self.qc_version,
            "timestamp": self.timestamp,
            "overall_status": self.overall_status,
        }

        # Add reasons if present
        if self.exclusion_reasons:
            result["exclusion_reasons"] = self.exclusion_reasons
        if self.warning_reasons:
            result["warning_reasons"] = self.warning_reasons

        # Add runs
        result["runs"] = []
        for run in self.runs:
            run_dict = run.to_dict()
            # Clean up None values
            run_dict = {k: v for k, v in run_dict.items() if v is not None}
            result["runs"].append(run_dict)

        # Add config if present
        if self.config_used:
            result["config_used"] = self.config_used

        return result

    def to_yaml(self, path: Union[Path, str]) -> None:
        """Save to YAML file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w") as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, sort_keys=False)

    @classmethod
    def from_yaml(cls, path: Union[Path, str]) -> "QCResult":
        """Load from YAML file."""
        path = Path(path)
        with open(path, "r") as f:
            data = yaml.safe_load(f)

        # Reconstruct RunQCResult objects
        runs = []
        for run_data in data.pop("runs", []):
            run = RunQCResult(
                run_id=run_data["run_id"],
                status=run_data.get("status", "pass"),
                issues=run_data.get("issues", []),
            )
            # Note: Full metric reconstruction would require more work
            runs.append(run)

        return cls(runs=runs, **data)

    def __str__(self) -> str:
        """Pretty print result."""
        lines = [
            f"Subject: {self.subject_id}",
            f"Dataset: {self.dataset_id}",
            f"Status: {self.overall_status.upper()}",
            f"Runs: {len(self.runs)}",
        ]

        if self.exclusion_reasons:
            lines.append("Exclusion reasons:")
            for reason in self.exclusion_reasons:
                lines.append(f"  - {reason}")

        if self.warning_reasons:
            lines.append("Warning reasons:")
            for reason in self.warning_reasons:
                lines.append(f"  - {reason}")

        return "\n".join(lines)


@dataclass
class GroupQCResult:
    """Group-level QC summary.

    Attributes:
        dataset_id: Dataset identifier
        n_subjects: Total number of subjects
        n_pass: Number passing QC
        n_warning: Number with warnings
        n_exclude: Number excluded
        exclusion_list: List of excluded subjects with reasons
        warning_list: List of subjects with warnings
        motion_stats: Summary motion statistics
        demographics_correlation: Motion-demographics correlations
    """

    dataset_id: str
    n_subjects: int
    n_pass: int = 0
    n_warning: int = 0
    n_exclude: int = 0

    exclusion_list: List[Dict[str, Any]] = field(default_factory=list)
    warning_list: List[Dict[str, Any]] = field(default_factory=list)

    motion_stats: Optional[Dict[str, Dict[str, float]]] = None
    demographics_correlation: Optional[Dict[str, Any]] = None

    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    @property
    def exclusion_rate(self) -> float:
        """Calculate exclusion rate."""
        if self.n_subjects == 0:
            return 0.0
        return self.n_exclude / self.n_subjects * 100

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "dataset_id": self.dataset_id,
            "timestamp": self.timestamp,
            "summary": {
                "n_subjects": self.n_subjects,
                "n_pass": self.n_pass,
                "n_warning": self.n_warning,
                "n_exclude": self.n_exclude,
                "exclusion_rate": f"{self.exclusion_rate:.1f}%",
            },
        }

        if self.exclusion_list:
            result["exclusion_list"] = self.exclusion_list
        if self.warning_list:
            result["warning_list"] = self.warning_list
        if self.motion_stats:
            result["motion_stats"] = self.motion_stats
        if self.demographics_correlation:
            result["demographics_correlation"] = self.demographics_correlation

        return result

    def to_yaml(self, path: Union[Path, str]) -> None:
        """Save to YAML file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w") as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, sort_keys=False)
