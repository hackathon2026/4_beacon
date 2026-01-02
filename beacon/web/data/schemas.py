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
class TaskInfo:
    """Detailed task information for dataset."""

    task_id: str  # e.g., "BM-SEX", "BM-PROSODY-F0"
    name: str  # Display name
    target: str  # What is being predicted
    task_type: str  # "Scalar Classification", "Scalar Regression", "Timeseries Regression"
    description: str  # Scientific meaning / what it measures
    difficulty: str  # "Easy", "Medium", "Hard", "Very Hard"
    metrics: List[str]  # Primary evaluation metrics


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
    tasks: List[str]  # Simple task name list for display
    detailed_tasks: List[TaskInfo] = field(default_factory=list)  # Detailed task info
    openneuro_id: Optional[str] = None
    storage_path: Optional[str] = None


# Le Petit Prince detailed tasks (from EDA report)
LPP_TASKS = [
    # Demographic Tasks
    TaskInfo(
        task_id="BM-SEX",
        name="Sex Classification",
        target="Sex (M/F)",
        task_type="Scalar Classification",
        description="뇌 구조/기능의 성차(sex differences)를 모델이 포착하는지 평가. fMRI의 temporal mean을 input으로 사용.",
        difficulty="Easy",
        metrics=["Accuracy", "Balanced Accuracy", "AUC"],
    ),
    TaskInfo(
        task_id="BM-AGE",
        name="Age Regression",
        target="Age (18-40)",
        task_type="Scalar Regression",
        description="뇌 노화(brain aging) 지표를 모델이 포착하는지 평가. fMRI의 temporal mean을 input으로 사용.",
        difficulty="Medium",
        metrics=["MAE", "Correlation"],
    ),
    TaskInfo(
        task_id="BM-COMPREHENSION",
        name="Comprehension",
        target="Quiz Score (50-100%)",
        task_type="Scalar Regression",
        description="개인의 언어 이해력 차이가 fMRI에 반영되는지 평가. 36문항 퀴즈 정답률 예측. FR 언어 그룹은 퀴즈 없음.",
        difficulty="Hard",
        metrics=["Correlation", "MAE"],
    ),
    # Prosody Tasks
    TaskInfo(
        task_id="BM-PROSODY-F0",
        name="Pitch (F0) Tracking",
        target="f0 (Hz) per TR",
        task_type="Timeseries Regression",
        description="청각 피질(auditory cortex)이 음성의 기본주파수(pitch) 변화를 추적하는지 평가. 억양, 감정, 강세 처리와 관련. 우반구가 prosody 처리에 중요.",
        difficulty="Medium",
        metrics=["Pearson Correlation"],
    ),
    TaskInfo(
        task_id="BM-PROSODY-INTENSITY",
        name="Intensity Tracking",
        target="Intensity per TR",
        task_type="Timeseries Regression",
        description="음성 강도(loudness) 변화 추적. 주의(attention)와 관련된 청각 처리 평가. 중요한 소리에 더 반응하는 gain control 메커니즘 반영.",
        difficulty="Medium",
        metrics=["Pearson Correlation"],
    ),
    # Lexical Tasks
    TaskInfo(
        task_id="BM-LOGFREQ",
        name="Word Frequency",
        target="Log Word Frequency",
        task_type="Timeseries Regression",
        description="단어 빈도(word frequency)를 뇌가 implicit하게 추적하는지 평가. 드문 단어 → 어휘 접근(lexical access) 비용 증가 → 좌측 측두엽 활동 증가.",
        difficulty="Hard",
        metrics=["Pearson Correlation"],
    ),
    TaskInfo(
        task_id="BM-POS",
        name="Part-of-Speech",
        target="POS Tag (10+ classes)",
        task_type="Timeseries Classification",
        description="뇌가 문법 범주(명사, 동사, 형용사 등)를 구분하는지 평가. 품사별로 다른 뇌 영역 활성화. Broca 영역 관련.",
        difficulty="Very Hard",
        metrics=["Accuracy", "F1-macro"],
    ),
    # Syntactic Tasks
    TaskInfo(
        task_id="BM-SYNTAX-TOPDOWN",
        name="Top-Down Complexity",
        target="Top-Down Parser Score (1-6)",
        task_type="Timeseries Regression",
        description="하향식(top-down) 구문 예측 부담을 뇌가 반영하는지 평가. 문장 전체 구조에서 세부로 내려가는 파싱 전략의 인지적 비용.",
        difficulty="Hard",
        metrics=["Pearson Correlation"],
    ),
    TaskInfo(
        task_id="BM-SYNTAX-BOTTOMUP",
        name="Bottom-Up Complexity",
        target="Bottom-Up Parser Score (1-24)",
        task_type="Timeseries Regression",
        description="상향식(bottom-up) 구문 통합 부담을 뇌가 반영하는지 평가. 개별 단어에서 상위 구조로 올라가는 파싱 전략. 가장 변동 범위가 큼.",
        difficulty="Hard",
        metrics=["Pearson Correlation"],
    ),
    TaskInfo(
        task_id="BM-SYNTAX-LEFTCORNER",
        name="Left-Corner Complexity",
        target="Left-Corner Parser Score (1-5)",
        task_type="Timeseries Regression",
        description="좌측 코너(left-corner) 파싱 복잡도 예측. Top-down + Bottom-up 혼합 전략으로 인간의 실제 구문 처리와 가장 유사.",
        difficulty="Hard",
        metrics=["Pearson Correlation"],
    ),
    # Semantic Tasks
    TaskInfo(
        task_id="BM-SEMANTIC-BERT",
        name="BERT Embeddings",
        target="BERT 768-dim → PCA 50-dim",
        task_type="Timeseries Regression (Multivariate)",
        description="뇌가 문맥적 의미(contextual semantics)를 인코딩하는지 평가. LLM-Brain alignment 연구의 핵심! 같은 단어도 문맥에 따라 다른 표상.",
        difficulty="Very Hard",
        metrics=["Correlation", "CKA", "RSA"],
    ),
    TaskInfo(
        task_id="BM-SEMANTIC-GLOVE",
        name="GloVe Embeddings",
        target="GloVe 300-dim → PCA 50-dim",
        task_type="Timeseries Regression (Multivariate)",
        description="정적 의미(static semantics) 표상 예측. BERT와 비교하여 뇌가 문맥적 vs 정적 의미 중 어느 쪽에 더 가까운지 평가.",
        difficulty="Hard",
        metrics=["Correlation", "CKA", "RSA"],
    ),
    # Discourse Tasks
    TaskInfo(
        task_id="BM-COREFERENCE",
        name="Coreference Distance",
        target="Pronoun-Antecedent Distance",
        task_type="Timeseries Regression",
        description="대명사 해소(anaphora resolution) 처리 평가. 대명사 등장 시 뇌가 선행사를 '재활성화'하는지. Precuneus, angular gyrus 관여.",
        difficulty="Very Hard",
        metrics=["Pearson Correlation"],
    ),
    TaskInfo(
        task_id="BM-DEPENDENCY",
        name="Dependency Distance",
        target="Head-Dependent Distance",
        task_type="Timeseries Regression",
        description="장거리 의존 관계(long-distance dependency) 처리 시 working memory 부하 평가. 의존 거리 ↑ → Broca 영역 활동 ↑.",
        difficulty="Very Hard",
        metrics=["Pearson Correlation"],
    ),
]

# Pre-defined dataset catalog
DATASETS = [
    DatasetInfo(
        dataset_id="lepetitprince",
        name="Le Petit Prince",
        description="다국어 오디오북(어린왕자)을 들으며 수집한 naturalistic fMRI. 14개 이상의 다양한 task 정의 가능. Low-level(prosody) → High-level(semantics) 전 범위 커버.",
        n_subjects=112,
        paradigm="Audio Story",
        tr=2.0,
        status="ready",
        tasks=["Sex", "Age", "Prosody", "Syntax", "Semantics"],
        detailed_tasks=LPP_TASKS,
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
