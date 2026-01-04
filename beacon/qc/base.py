"""Base classes for fMRI QC.

References:
- Power et al., 2012: FD and DVARS definitions
- Power et al., 2014: Scrubbing methodology
- Esteban et al., 2019: fMRIPrep QC
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class QCMetric:
    """Single QC metric result.

    Attributes:
        name: Metric name (e.g., 'mean_fd', 'mean_tsnr')
        value: Computed value
        threshold_warning: Warning threshold
        threshold_exclude: Exclusion threshold
        status: 'pass', 'warning', or 'exclude'
        unit: Optional unit string (e.g., 'mm', 'ratio')
    """
    name: str
    value: float
    threshold_warning: Optional[float] = None
    threshold_exclude: Optional[float] = None
    status: str = "pass"
    unit: Optional[str] = None

    def evaluate(self, higher_is_worse: bool = True) -> str:
        """Evaluate status based on thresholds.

        Args:
            higher_is_worse: If True, higher values are worse (e.g., FD).
                           If False, lower values are worse (e.g., tSNR).

        Returns:
            Status string: 'pass', 'warning', or 'exclude'
        """
        if self.threshold_exclude is not None and self.threshold_warning is not None:
            if higher_is_worse:
                if self.value >= self.threshold_exclude:
                    self.status = "exclude"
                elif self.value >= self.threshold_warning:
                    self.status = "warning"
                else:
                    self.status = "pass"
            else:
                if self.value <= self.threshold_exclude:
                    self.status = "exclude"
                elif self.value <= self.threshold_warning:
                    self.status = "warning"
                else:
                    self.status = "pass"
        return self.status

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "name": self.name,
            "value": self.value,
            "status": self.status,
        }
        if self.unit:
            result["unit"] = self.unit
        if self.threshold_warning is not None:
            result["threshold_warning"] = self.threshold_warning
        if self.threshold_exclude is not None:
            result["threshold_exclude"] = self.threshold_exclude
        return result


@dataclass
class RunQCResult:
    """QC result for a single run.

    Attributes:
        run_id: Run identifier (e.g., 'ses-01_task-rest')
        metrics: Dictionary of QC metrics by category
        status: Overall run status
        issues: List of identified issues
    """
    run_id: str
    metrics: Dict[str, Dict[str, QCMetric]] = field(default_factory=dict)
    status: str = "pass"
    issues: List[str] = field(default_factory=list)

    def compute_overall_status(self) -> str:
        """Compute overall status from individual metrics."""
        all_statuses = []
        for category, category_metrics in self.metrics.items():
            for metric_name, metric in category_metrics.items():
                all_statuses.append(metric.status)

        if "exclude" in all_statuses:
            self.status = "exclude"
        elif "warning" in all_statuses:
            self.status = "warning"
        else:
            self.status = "pass"

        return self.status

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        metrics_dict = {}
        for category, category_metrics in self.metrics.items():
            metrics_dict[category] = {
                name: m.to_dict() for name, m in category_metrics.items()
            }

        return {
            "run_id": self.run_id,
            "metrics": metrics_dict,
            "status": self.status,
            "issues": self.issues if self.issues else None,
        }


class BaseQC(ABC):
    """Abstract base class for QC checkers.

    All QC modules should inherit from this class and implement
    the `check` method.
    """

    def __init__(self, config: Dict[str, Any]):
        """Initialize QC checker.

        Args:
            config: Configuration dictionary with thresholds
        """
        self.config = config
        self.thresholds = config.get("thresholds", {})

    @property
    @abstractmethod
    def name(self) -> str:
        """Return QC check category name."""
        pass

    @abstractmethod
    def check(self, **kwargs) -> Dict[str, QCMetric]:
        """Run QC check and return metrics.

        Returns:
            Dictionary mapping metric names to QCMetric objects
        """
        pass

    def get_threshold(self, metric_name: str, level: str = "warning") -> Optional[float]:
        """Get threshold for a metric.

        Args:
            metric_name: Name of the metric (e.g., 'fd', 'tsnr')
            level: 'warning' or 'exclude'

        Returns:
            Threshold value or None if not defined
        """
        category_thresholds = self.thresholds.get(self.name, {})
        return category_thresholds.get(f"{metric_name}_{level}")
