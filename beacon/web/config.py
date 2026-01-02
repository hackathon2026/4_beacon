"""Configuration for BEACON web platform."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class WebConfig:
    """Configuration for the BEACON web app."""

    # Paths
    results_dir: str = "results"
    configs_dir: str = "configs"
    assets_dir: str = "beacon/web/assets"

    # Cache settings
    cache_refresh_seconds: int = 300  # 5 minutes

    # Server settings
    server_name: str = "0.0.0.0"
    server_port: int = 7860
    share: bool = False

    # UI settings
    title: str = "BEACON Benchmark"
    theme: str = "soft"  # Gradio theme

    # Feature flags
    enable_submission: bool = True
    enable_comparison: bool = True

    @property
    def results_path(self) -> Path:
        return Path(self.results_dir)

    @property
    def configs_path(self) -> Path:
        return Path(self.configs_dir)

    @classmethod
    def from_yaml(cls, path: str) -> "WebConfig":
        """Load configuration from YAML file."""
        import yaml
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls(**data)


# Default configuration
DEFAULT_CONFIG = WebConfig()
