"""Result management for BEACON."""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import yaml


@dataclass
class EvalResult:
    """Evaluation result container.

    Compatible with AI4H Hub eval.yaml format.
    """

    # Required fields
    experiment_id: str
    benchmark_id: str
    model_id: str
    metrics: Dict[str, float]

    # Optional fields
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    schema_version: str = "1.0"
    dataset_id: Optional[str] = None
    cv_results: Optional[Dict[str, Any]] = None
    training_curve: Optional[Dict[str, List[float]]] = None
    metadata: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = asdict(self)
        # Remove None values
        return {k: v for k, v in result.items() if v is not None}

    def to_yaml(self, path: Union[Path, str]) -> None:
        """Save to YAML file."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w") as f:
            yaml.dump(self.to_dict(), f, default_flow_style=False, sort_keys=False)

    @classmethod
    def from_yaml(cls, path: Union[Path, str]) -> "EvalResult":
        """Load from YAML file."""
        path = Path(path)
        with open(path, "r") as f:
            data = yaml.safe_load(f)
        return cls(**data)

    def __str__(self) -> str:
        """Pretty print result."""
        lines = [
            f"Experiment: {self.experiment_id}",
            f"Benchmark: {self.benchmark_id}",
            f"Model: {self.model_id}",
            "Metrics:",
        ]
        for metric, value in self.metrics.items():
            lines.append(f"  {metric}: {value:.4f}")
        return "\n".join(lines)
