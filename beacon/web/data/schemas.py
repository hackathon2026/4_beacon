"""Data schemas for BEACON web platform."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional


@dataclass
class BenchmarkResult:
    """Parsed result from eval.yaml.

    Supports schema v1.2 with reproducibility tracking.
    """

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
    cv_fold_details: List[Dict[str, Any]] = field(default_factory=list)  # v1.2: per-fold metrics

    # Metadata
    n_train: int = 0
    n_test: int = 0
    train_time_seconds: Optional[float] = None
    model_config: Optional[Dict[str, Any]] = None

    # === v1.2 fields for reproducibility ===
    schema_version: str = "1.0"
    status: str = "completed"  # completed, failed, running

    # Git tracking
    git_commit: Optional[str] = None
    git_branch: Optional[str] = None
    git_dirty: Optional[bool] = None

    # Environment
    python_version: Optional[str] = None
    torch_version: Optional[str] = None
    gpu_name: Optional[str] = None

    # Hyperparameters (full config)
    hyperparameters: Optional[Dict[str, Any]] = None

    # Resources (compute budget)
    resources: Optional[Dict[str, Any]] = None
    # e.g., {'train_time_seconds': 399, 'gpu_memory_peak_gb': 12.4, 'total_params': 2988026}

    # Training history (epoch-by-epoch, wandb-style)
    training_history: Optional[Dict[str, Any]] = None
    # e.g., {'epochs': [{'epoch': 0, 'train_loss': 0.9, 'val_loss': 0.85}, ...], 'best_epoch': 15}

    # Data versioning
    data_version: Optional[Dict[str, Any]] = None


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
    # fMRI technical specs
    voxel_size: str = "2×2×2 mm"  # Voxel dimensions
    mni_space: str = "MNI152NLin2009cAsym"  # MNI template space
    matrix_size: str = "97×115×97"  # Volume dimensions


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

# Narratives detailed tasks (from EDA report)
NARRATIVES_TASKS = [
    # === Ready to use (즉시 사용 가능) ===
    TaskInfo(
        task_id="BM-SEX",
        name="Sex Classification",
        target="Sex (F:465, M:304 scans)",
        task_type="Scalar Classification",
        description="fMRI temporal mean에서 성별 분류. 769 scans, 균형 잡힌 클래스. 다른 데이터셋과 비교 가능한 표준 baseline task.",
        difficulty="Easy",
        metrics=["Accuracy", "Balanced Accuracy", "AUC"],
    ),
    TaskInfo(
        task_id="BM-AGE",
        name="Age Regression",
        target="Age (18-53)",
        task_type="Scalar Regression",
        description="fMRI temporal mean에서 연령 예측. 760 scans (n/a 제외), 평균 22.2±5.1세. 넓은 연령 범위로 brain age 연구에 적합.",
        difficulty="Easy",
        metrics=["MAE", "Correlation"],
    ),
    TaskInfo(
        task_id="BM-STORY",
        name="Story Classification ⭐",
        target="19 Unique Stories",
        task_type="Scalar Classification",
        description="19개 spoken story 중 어떤 story를 들었는지 분류. 769 scans. 데이터셋 특화 task로 story-specific brain pattern 평가.",
        difficulty="Easy",
        metrics=["Accuracy", "F1-macro"],
    ),
    TaskInfo(
        task_id="BM-COMPREHENSION",
        name="Comprehension Score",
        target="Quiz Score (0-1)",
        task_type="Scalar Regression",
        description="story 이해도 퀴즈 점수 예측. 340 scans (일부 story만 있음). 평균 0.695±0.242. 행동 데이터 기반 예측으로 교육적/응용적 가치.",
        difficulty="Medium",
        metrics=["Correlation", "MSE"],
    ),
    # === Prosody Tasks (추출 완료) ===
    TaskInfo(
        task_id="BM-PROSODY-F0",
        name="Pitch Tracking",
        target="f0 (Hz) per TR",
        task_type="Timeseries Regression",
        description="청각 피질의 pitch 추적 평가. 29개 story 전체 추출 완료. 10ms 해상도 → TR 정렬 필요. Le Petit Prince와 비교 가능.",
        difficulty="Medium",
        metrics=["Pearson Correlation"],
    ),
    TaskInfo(
        task_id="BM-PROSODY-INTENSITY",
        name="Intensity Tracking",
        target="Intensity (dB) per TR",
        task_type="Timeseries Regression",
        description="음성 강도 변화 추적. 29개 story 전체 추출 완료. 청각 피질의 gain control 메커니즘 평가.",
        difficulty="Medium",
        metrics=["Pearson Correlation"],
    ),
    TaskInfo(
        task_id="BM-SEMANTIC",
        name="Semantic Embeddings [⚠️ 추출 필요]",
        target="GPT-2 Embeddings",
        task_type="Timeseries Regression (Multivariate)",
        description="word-level semantic embedding 예측. Transcript + Gentle forced alignment + GPT embedding 추출 필요. Le Petit Prince와 비교 가능.",
        difficulty="Hard",
        metrics=["Correlation", "CKA"],
    ),
]

# Sherlock detailed tasks (from EDA report)
SHERLOCK_TASKS = [
    # === Ready to use (즉시 사용 가능) ===
    TaskInfo(
        task_id="BM-AROUSAL",
        name="Arousal Tracking ⭐",
        target="Continuous Arousal (1-9)",
        task_type="Timeseries Regression",
        description="정서적 강도(arousal) 연속 예측. Ke et al. (2025)의 외부 annotation 사용. ISC r=0.502로 높은 신뢰도. CPM baseline r≈0.27-0.58. 외부에서 다운로드 필요.",
        difficulty="Medium",
        metrics=["Pearson Correlation", "MSE"],
    ),
    TaskInfo(
        task_id="BM-EVENT-BOUNDARY",
        name="Event Boundary Detection ⭐",
        target="Scene Boundary (Binary)",
        task_type="Event Detection",
        description="50개 scene boundary 탐지. README에 TR 단위 annotation 내장. Angular gyrus, PCC에서 boundary 신호 검출. Baldassano et al. (2017) 방법론 활용 가능.",
        difficulty="Medium",
        metrics=["F1", "Precision", "Recall", "IoU"],
    ),
    # === Needs preprocessing or Hard (추가 작업/어려움) ===
    TaskInfo(
        task_id="BM-VALENCE",
        name="Valence Tracking [⚠️ Hard]",
        target="Continuous Valence (1-9)",
        task_type="Timeseries Regression",
        description="정서적 유인가(valence: positive-negative) 예측. ISC r=0.700으로 높지만 CPM 일반화 실패. fMRI에서 직접 예측하기 어려운 도전적 task.",
        difficulty="Hard",
        metrics=["Pearson Correlation", "MSE"],
    ),
    TaskInfo(
        task_id="BM-SCENE",
        name="Scene Classification [⚠️ N수 제한]",
        target="Scene ID (50 classes)",
        task_type="Scalar Classification",
        description="50개 movie scene 중 어느 scene인지 분류. N=16으로 50-class 분류는 과적합 위험 높음. 연구 목적보다는 pilot/feasibility 수준.",
        difficulty="Very Hard",
        metrics=["Accuracy", "F1-macro"],
    ),
    TaskInfo(
        task_id="BM-RECALL",
        name="Memory Reinstatement [⚠️ 고급]",
        target="Movie-Recall Pattern Similarity",
        task_type="Scalar Regression",
        description="영화 시청 패턴과 자유 회상 패턴의 유사도 예측. Chen et al. (2017) 원본 연구 재현. 복잡한 encoding-retrieval alignment 필요. 고급 연구자용.",
        difficulty="Very Hard",
        metrics=["Correlation"],
    ),
]

# GBU (Grand Budapest Hotel) Temporal Learning detailed tasks
GBU_TASKS = [
    TaskInfo(
        task_id="BM-SEX",
        name="Sex Classification",
        target="Sex (F:18, M:12)",
        task_type="Scalar Classification",
        description="성별에 따른 뇌 구조/기능 차이 검증. 균형 잡힌 클래스(60:40). Movie watching paradigm에서 cross-dataset 비교 가능.",
        difficulty="Easy",
        metrics=["Accuracy", "Balanced Accuracy", "AUC"],
    ),
    TaskInfo(
        task_id="BM-TEMPORAL-CONDITION",
        name="Temporal Structure Condition ⭐",
        target="3 Classes (Intact, Scrambled-Fixed, Scrambled-Random)",
        task_type="Scalar Classification",
        description="시간적 구조(temporal structure) 학습 평가. Intact=정상순서, Scrambled-Fixed=고정셔플, Scrambled-Random=랜덤셔플. Posterior Medial Network의 temporal integration 능력 측정. Aly et al. (2018) J Cogn Neurosci.",
        difficulty="Medium",
        metrics=["Accuracy", "Balanced Accuracy", "F1-macro"],
    ),
]

# Grand Budapest Hotel (ds003017) detailed tasks
GBH_TASKS = [
    TaskInfo(
        task_id="BM-SEX",
        name="Sex Classification",
        target="Sex (M/F)",
        task_type="Scalar Classification",
        description="성별에 따른 뇌 구조/기능 차이 검증. Movie watching paradigm에서 cross-dataset 비교 가능.",
        difficulty="Easy",
        metrics=["Accuracy", "Balanced Accuracy", "AUC"],
    ),
    TaskInfo(
        task_id="BM-AGE",
        name="Age Regression",
        target="Age",
        task_type="Scalar Regression",
        description="뇌 노화(brain aging) 지표를 모델이 포착하는지 평가. fMRI의 temporal mean을 input으로 사용.",
        difficulty="Medium",
        metrics=["MAE", "Correlation"],
    ),
]

# SONG detailed tasks (from EDA report)
SONG_TASKS = [
    # Demographic Tasks
    TaskInfo(
        task_id="BM-SEX",
        name="Sex Classification",
        target="Sex (F:15, M:12)",
        task_type="Scalar Classification",
        description="성별에 따른 뇌 구조/기능 차이 검증. 균형 잡힌 클래스(55:45)로 baseline 평가에 적합. Cross-run generalization 테스트 가능.",
        difficulty="Easy",
        metrics=["Accuracy", "AUC", "F1"],
    ),
    TaskInfo(
        task_id="BM-AGE",
        name="Age Regression",
        target="Age (18-30)",
        task_type="Scalar Regression",
        description="뇌 연령 예측(brain age gap) 연구의 기초. 12년 범위로 적당한 변동성 제공. N=27로 pilot 수준.",
        difficulty="Medium",
        metrics=["MAE", "Correlation"],
    ),
    # Affective Tasks
    TaskInfo(
        task_id="BM-ENGAGE-TS",
        name="Engagement Prediction ⭐",
        target="Continuous Engagement (1-9)",
        task_type="Timeseries Regression",
        description="시청 중 연속 평가한 주관적 몰입도(1-9 Likert) 예측. Affective Computing 핵심: '뇌에서 주관적 경험을 해독할 수 있는가?' HRF convolved 버전 사용.",
        difficulty="Hard",
        metrics=["Correlation", "CCC", "MSE"],
    ),
    TaskInfo(
        task_id="BM-ENGAGE-TRAIT",
        name="Trait Engagement",
        target="Overall Engagement (1-9)",
        task_type="Scalar Regression",
        description="콘텐츠별 전체 몰입도 예측. Run-averaged fMRI에서 trait-level 예측. 휴식 상태 → trait engagement 예측 가능성 탐색.",
        difficulty="Medium",
        metrics=["Correlation"],
    ),
    # Cognitive Tasks
    TaskInfo(
        task_id="BM-RTV",
        name="Attention (RTV)",
        target="1/RTV (Response Time Variability)",
        task_type="Timeseries Regression",
        description="gradCPT에서 측정한 반응시간 변동성의 역수(높을수록 높은 주의력). 자기보고가 아닌 행동 측정치(objective). ADHD, 수면장애 등 임상 연관.",
        difficulty="Hard",
        metrics=["Correlation"],
    ),
    TaskInfo(
        task_id="BM-WM",
        name="Working Memory",
        target="Working Memory K (1.5-4.4)",
        task_type="Scalar Regression",
        description="색상 작업기억 과제에서 측정한 인지 용량(K). 휴식 상태 fMRI에서 인지 능력 예측. Brain-behavior relationship의 핵심.",
        difficulty="Medium",
        metrics=["Correlation"],
    ),
    # Neural Dynamics Tasks
    TaskInfo(
        task_id="BM-STATE-TS",
        name="HMM State Decoding ⭐",
        target="HMM State (1-4) per TR",
        task_type="Timeseries Classification",
        description="HMM으로 추론한 4가지 신경 상태 해독. State1=DMN(내적사고), State2=DAN(외부주의), State3=SM(주의산만), State4=Base(전환허브). Data-driven ground truth로 neural dynamics 평가.",
        difficulty="Hard",
        metrics=["Accuracy", "F1-macro"],
    ),
    TaskInfo(
        task_id="BM-STATE-PROB",
        name="State Probability",
        target="4-dim Probability Vector",
        task_type="Timeseries Regression (Multivariate)",
        description="각 TR에서 4개 상태의 확률 분포 예측. Hard label 대신 soft probability로 상태 전환의 불확실성 포착.",
        difficulty="Hard",
        metrics=["KL Divergence", "Correlation"],
    ),
    # Context Tasks
    TaskInfo(
        task_id="BM-CONTEXT-7",
        name="7-way Context",
        target="7 Classes (sitcom×2, docu, CPT×2, rest×2)",
        task_type="Scalar Classification",
        description="7가지 인지 맥락 구분. 다른 맥락이 뇌에 남기는 '지문(signature)' 평가. Confusion pattern 분석으로 유사 맥락 파악.",
        difficulty="Medium",
        metrics=["Accuracy"],
    ),
    TaskInfo(
        task_id="BM-CONTEXT-3",
        name="3-way Context",
        target="Movie / Task / Rest",
        task_type="Scalar Classification",
        description="Naturalistic(movie) vs Task-based(CPT) vs Resting 구분. 기본적인 맥락 구분 능력 평가.",
        difficulty="Easy",
        metrics=["Accuracy"],
    ),
    # Cross-run Tasks
    TaskInfo(
        task_id="BM-SITCOM-EP",
        name="Episode Classification",
        target="Sitcom Ep1 vs Ep2",
        task_type="Scalar Classification",
        description="같은 장르(시트콤)의 다른 에피소드 구분. 콘텐츠 특이적 brain pattern 평가.",
        difficulty="Easy",
        metrics=["Accuracy"],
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
        storage_path="/storage/connectome/kimbo/ds003643/derivatives/",
        voxel_size="2×2×2 mm",
        mni_space="MNIColin27",
        matrix_size="73×90×74",
    ),
    DatasetInfo(
        dataset_id="narratives",
        name="Narratives",
        description="19개 spoken story를 들으며 수집한 대규모 naturalistic fMRI. BEACON 최대 규모(345 subjects, 809 scans). Story classification(19-class), Comprehension score 등 즉시 사용 가능. Prosody/Semantic은 추출 필요.",
        n_subjects=345,
        paradigm="Audio Stories",
        tr=1.5,
        status="ready",
        tasks=["Sex", "Age", "Story", "Comprehension", "Prosody", "Semantic"],
        detailed_tasks=NARRATIVES_TASKS,
        openneuro_id="ds002345",
        storage_path="/storage/connectome/kimbo/ds002345/derivatives/",
        voxel_size="2×2×2 mm",
        mni_space="MNI152NLin2009cAsym",
        matrix_size="97×115×97",
    ),
    DatasetInfo(
        dataset_id="sherlock",
        name="Sherlock",
        description="BBC Sherlock 영화 시청 fMRI (50분). Arousal/Valence 연속 평가(Ke et al. 2025) + 50개 scene annotation 내장. Event segmentation, emotion tracking의 Gold Standard. N=16으로 pilot용 적합. ⚠️ Demographic 정보(Sex/Age) 없음.",
        n_subjects=16,
        paradigm="Movie",
        tr=1.5,
        status="ready",
        tasks=["Arousal", "Valence", "Event Boundary", "Scene", "Recall"],
        detailed_tasks=SHERLOCK_TASKS,
        openneuro_id="ds001132",
        storage_path="/storage/connectome/kimbo/Sherlock/derivatives/",
        voxel_size="2×2×2 mm",
        mni_space="MNI152NLin2009cAsym",
        matrix_size="97×115×97",
    ),
    DatasetInfo(
        dataset_id="mrbean",
        name="Mr. Bean",
        description="Visual narrative comprehension with Mr. Bean videos. Non-verbal story understanding with temporal scrambling.",
        n_subjects=53,
        paradigm="Silent Movie",
        tr=1.0,
        status="ready",
        tasks=["Content", "Ordering", "Event", "Coherence"],
        openneuro_id="ds005215",
        storage_path="/storage/connectome/kimbo/Mr_Bean/derivatives/",
        voxel_size="2×2×2 mm",
        mni_space="MNI152NLin2009cAsym",
        matrix_size="97×115×97",
    ),
    DatasetInfo(
        dataset_id="song",
        name="SONG",
        description="다중맥락(시트콤/다큐/CPT/Rest) fMRI. 연속 engagement 평가 + gradCPT 객관적 주의력 측정 + HMM 신경 상태 레이블 제공. TR 1.0s로 temporal dynamics 포착에 최적.",
        n_subjects=27,
        paradigm="Movie + CPT + Rest",
        tr=1.0,
        status="ready",
        tasks=["Engagement", "Attention", "HMM State", "Context"],
        detailed_tasks=SONG_TASKS,
        openneuro_id="ds004592",
        storage_path="/storage/connectome/kimbo/ds004592/derivatives/",
        voxel_size="2×2×2 mm",
        mni_space="MNI152NLin2009cAsym",
        matrix_size="97×115×97",
    ),
    DatasetInfo(
        dataset_id="gbu",
        name="GBU Temporal Learning",
        description="Grand Budapest Hotel 영화 클립을 이용한 시간적 구조 학습 연구. Intact/Scrambled-Fixed/Scrambled-Random 3가지 조건으로 Posterior Medial Network의 temporal integration 평가. Aly et al. (2018) J Cogn Neurosci.",
        n_subjects=30,
        paradigm="Movie",
        tr=1.5,
        status="preprocessing",
        tasks=["Sex", "Temporal Condition"],
        detailed_tasks=GBU_TASKS,
        openneuro_id="ds001545",
        storage_path="/storage/connectome/kimbo/ds001545/derivatives/",
        voxel_size="2×2×2 mm",
        mni_space="MNI152NLin2009cAsym",
        matrix_size="97×115×97",
    ),
    DatasetInfo(
        dataset_id="budapest",
        name="Grand Budapest Hotel",
        description="Grand Budapest Hotel 영화 시청 fMRI. 얼굴 처리(face processing)와 이벤트 구조(event structure) 연구. Visconti di Oleggio Castello et al. (2020). 최소한의 annotation(onset/duration)만 제공되어 Sex/Age 기본 task 위주.",
        n_subjects=25,
        paradigm="Movie",
        tr=1.0,
        status="preprocessing",
        tasks=["Sex", "Age"],
        detailed_tasks=GBH_TASKS,
        openneuro_id="ds003017",
        storage_path="/storage/connectome/kimbo/ds003017/derivatives/",
        voxel_size="2×2×2 mm",
        mni_space="MNI152NLin2009cAsym",
        matrix_size="97×115×97",
    ),
]

# Model type classification
FOUNDATION_MODELS = {"brain_jepa", "swift", "neuromamba"}
BASELINE_MODELS = {"pca_ridge"}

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
