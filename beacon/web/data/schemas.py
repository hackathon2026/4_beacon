"""Data schemas for BEACON web platform."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class BenchmarkResult:
    """Parsed result from eval.yaml."""

    experiment_id: str
    benchmark_id: str  # e.g., "BM-SEX"
    model_id: str  # e.g., "pca_ridge", "swift"
    dataset_id: str  # e.g., "LePetitPrince-EN"
    timestamp: datetime

    # Core metrics
    metrics: Dict[str, float]
    primary_metric: str  # e.g., "balanced_accuracy"

    # CV details
    cv_folds: int = 5
    cv_mean: Dict[str, float] = field(default_factory=dict)
    cv_std: Dict[str, float] = field(default_factory=dict)

    # Metadata
    n_train: int = 0
    n_test: int = 0
    train_time_seconds: Optional[float] = None
    model_config: Optional[Dict[str, Any]] = None


@dataclass
class LeaderboardEntry:
    """Single row in leaderboard table."""

    rank: int
    model_id: str
    model_type: str  # "baseline" | "foundation"
    score: float
    std: Optional[float] = None
    n_subjects: int = 0
    timestamp: Optional[datetime] = None
    experiment_id: str = ""


@dataclass
class DatasetInfo:
    """Dataset catalog entry."""

    dataset_id: str
    name: str
    description: str
    n_subjects: int
    paradigm: str  # "audio", "movie", "video"
    tr: float
    status: str  # "ready", "blocked", "raw"
    tasks: List[str]
    openneuro_id: Optional[str] = None
    storage_path: Optional[str] = None


# Pre-defined dataset catalog
DATASETS = [
    DatasetInfo(
        dataset_id="lepetitprince",
        name="Le Petit Prince",
        description="Multilingual naturalistic fMRI during audiobook listening. Includes English, Chinese, and French versions.",
        n_subjects=112,
        paradigm="Audio Story",
        tr=2.0,
        status="ready",
        tasks=["Sex", "Age", "Prosody", "Surprisal", "Language"],
        openneuro_id="ds003643",
        storage_path="/storage/connectome/kimbo/ds003643/derivatives/"
    ),
    DatasetInfo(
        dataset_id="narratives",
        name="Narratives",
        description="Multi-story naturalistic fMRI dataset with 27 diverse spoken stories. Rich annotations for ISC and semantic analysis.",
        n_subjects=345,
        paradigm="Audio Stories",
        tr=1.5,
        status="ready",
        tasks=["Semantic", "ISC", "Story ID", "Comprehension"],
        openneuro_id="ds002345",
        storage_path="/storage/connectome/kimbo/ds002345/derivatives/"
    ),
    DatasetInfo(
        dataset_id="sherlock",
        name="Sherlock",
        description="Movie watching fMRI (BBC Sherlock) with event annotations. Ideal for event segmentation and narrative understanding.",
        n_subjects=16,
        paradigm="Movie",
        tr=1.5,
        status="ready",
        tasks=["Arousal", "Engagement", "Event Boundary", "Scene"],
        openneuro_id="ds001132",
        storage_path="/storage/connectome/kimbo/Sherlock/derivatives/"
    ),
    DatasetInfo(
        dataset_id="mrbean",
        name="Mr. Bean",
        description="Visual narrative comprehension with Mr. Bean videos. Non-verbal story understanding with temporal scrambling.",
        n_subjects=55,
        paradigm="Silent Movie",
        tr=1.0,
        status="ready",
        tasks=["Content", "Ordering", "Event", "Coherence"],
        openneuro_id="ds005215",
        storage_path="/storage/connectome/kimbo/Mr_Bean/derivatives/"
    ),
    DatasetInfo(
        dataset_id="song",
        name="SONG",
        description="Sustained attention and engagement during naturalistic viewing. Includes sitcom, documentary, and gradCPT tasks.",
        n_subjects=27,
        paradigm="Movie + CPT",
        tr=1.0,
        status="ready",
        tasks=["Engagement", "RTV", "State", "Context", "Sex", "WM"],
        openneuro_id="ds004592",
        storage_path="/storage/connectome/kimbo/ds004592/derivatives/"
    ),
]

# Model type classification
FOUNDATION_MODELS = {"brain_jepa", "swift", "neuromamba"}
BASELINE_MODELS = {"ridge", "pca_ridge"}

# Primary metrics per benchmark
PRIMARY_METRICS = {
    "BM-SEX": "balanced_accuracy",
    "BM-AGE": "correlation",
    "BM-TIMESERIES": "correlation",
    "BM-PROSODY": "correlation",
    "BM-SURPRISAL": "correlation",
}


def get_model_type(model_id: str) -> str:
    """Classify model as baseline or foundation."""
    model_lower = model_id.lower()
    if model_lower in FOUNDATION_MODELS:
        return "Foundation"
    return "Baseline"


def get_primary_metric(benchmark_id: str) -> str:
    """Get primary metric for a benchmark."""
    return PRIMARY_METRICS.get(benchmark_id, "accuracy")
