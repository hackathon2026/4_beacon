# BEACON 플랫폼 5일 MVP 구축 계획 (v2)

> 작성일: 2025-12-22
> 수정일: 2025-12-24 (AI4H Hub 분석 반영 + BEACON 네이밍 확정)
> 목표: Python 라이브러리 + CLI + 웹 플랫폼 + Scalar/Timeseries Task
> 기간: 5일 (12/23-27)
> 패키지명: `beacon` (pip install beacon-benchmark)

---

## 변경 이력

| 버전 | 날짜 | 변경 내용 |
|------|------|-----------|
| v1 | 12/22 | 초기 계획 |
| v2 | 12/23 | AI4H Hub 분석 반영: YAML config, eval.yaml, CLI 추가 |
| **v3** | **12/24** | **BEACON 네이밍 확정, nbb → beacon 변경** |

---

## 1. 배경 및 목표

### 교수님 요구사항 (12/22 팀미팅)

1. **웹 플랫폼**: 모델 올려서 평가, 결과 시각화 (WandB처럼)
2. **Python 라이브러리**: `beacon.datasets.load()`, `beacon.train()`
3. **전처리 통일**: ROI extractor 등
4. **확장 가능**: Naturalistic → Model-based → EPhys

### AI4H Hub 분석에서 배운 것 (12/23)

| 가져올 것 | 이유 |
|-----------|------|
| **YAML Config** | 코드 수정 없이 벤치마크/데이터셋 추가 |
| **eval.yaml** | 표준화된 결과 포맷, 자동 리더보드 |
| **CLI** | 사용자 친화적 인터페이스 |
| **GitHub Actions** | 자동 리더보드 업데이트 |

### 5일 MVP 범위 (수정)

| 항목 | MVP 범위 | 향후 확장 |
|------|----------|----------|
| 데이터셋 | Narratives | Sherlock, Emo-FilM |
| Task | Sex (Scalar) + Surprisal (Timeseries) | Age, Story ID, Emotion |
| 모델 | Ridge baseline | Brain-JEPA, SwiFT |
| **Config** | **YAML 기반** | - |
| **CLI** | **`beacon run`** | - |
| **결과** | **eval.yaml** | - |
| 웹 | Streamlit 리더보드 | 모델 업로드, 실시간 로깅 |

---

## 2. 핵심 설계 결정 (v2)

### 2.1 아키텍처 원칙

```
[사용자 로컬]                      [웹사이트]
    │                                 │
    ▼                                 ▼
beacon run --benchmark ...          Streamlit App
    │                                 │
    ▼                                 ▼
evals/*.yaml 생성  ────────────>  리더보드 + 차트
reports/*.md 생성
```

**핵심 결정:**
- **학습은 사용자 로컬**에서 실행 (GPU 서버 불필요)
- **웹은 결과 시각화**만 담당
- **YAML 파일**로 설정 관리 (코드 수정 최소화)
- **eval.yaml**로 결과 표준화

### 2.2 기술 스택 (수정)

| 레이어 | 기술 | 이유 |
|--------|------|------|
| Python Library | Pure Python + NumPy + scikit-learn | 간단, 의존성 최소 |
| **Config** | **YAML (PyYAML)** | AI4H 패턴 채택 |
| **CLI** | **argparse** | 표준 라이브러리 |
| Deep Learning | PyTorch (향후) | SwiFT 호환 |
| 웹 프레임워크 | Streamlit | Python만으로 빠른 구현 |
| 호스팅 | Streamlit Cloud | 무료, GitHub 연동 |
| **결과** | **YAML (eval.yaml)** | 표준화, 자동화 |

---

## 3. 디렉토리 구조 (v2)

```
naturalistic-brain-benchmark/
│
├── beacon/                       # Python 라이브러리 (핵심)
│   ├── __init__.py
│   ├── __main__.py               # CLI 진입점 (NEW)
│   ├── cli.py                    # CLI 명령어 정의 (NEW)
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py             # YAML 로더 (NEW)
│   │   └── registry.py           # 데이터셋/모델 등록
│   │
│   ├── datasets/
│   │   ├── __init__.py
│   │   ├── base.py               # BaseDataset
│   │   └── narratives.py         # NarrativesDataset
│   │
│   ├── preprocessing/
│   │   ├── __init__.py
│   │   ├── roi_extract.py        # ROI extraction
│   │   └── normalize.py          # Z-score 등
│   │
│   ├── tasks/
│   │   ├── __init__.py
│   │   ├── base.py               # BaseTask
│   │   ├── scalar.py             # ScalarTask (Sex, Age)
│   │   └── timeseries.py         # TimeseriesTask (Surprisal)
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py               # BaseModel
│   │   └── ridge.py              # RidgeModel
│   │
│   ├── evaluation/
│   │   ├── __init__.py
│   │   ├── metrics.py            # 평가 지표
│   │   └── results.py            # eval.yaml 저장/로드 (NEW)
│   │
│   └── runner.py                 # 벤치마크 실행 로직 (NEW)
│
├── configs/                      # YAML 설정 파일들 (NEW - 중요!)
│   ├── datasets/
│   │   └── narratives.yaml
│   ├── benchmarks/
│   │   ├── BM-SEX-CLASS.yaml
│   │   └── BM-SURPRISAL.yaml
│   └── models/
│       └── ridge.yaml
│
├── evals/                        # 평가 결과 저장 (NEW)
│   └── .gitkeep
│
├── reports/                      # 마크다운 리포트 (NEW)
│   └── .gitkeep
│
├── app/                          # Streamlit 웹앱
│   ├── app.py
│   ├── pages/
│   │   ├── leaderboard.py
│   │   ├── experiment.py
│   │   └── submit.py
│   └── components/
│       ├── charts.py
│       └── tables.py
│
├── scripts/
│   ├── download_data.py          # 데이터 다운로드
│   └── build_leaderboard.py      # 리더보드 빌드
│
├── tests/
│   ├── test_datasets.py
│   ├── test_tasks.py
│   └── test_cli.py
│
├── pyproject.toml                # 패키지 설정 (NEW - setup.py 대신)
├── requirements.txt
└── README.md
```

---

## 4. YAML Config 스키마 (NEW)

### 4.1 Dataset Config

```yaml
# configs/datasets/narratives.yaml
dataset_id: DS-NARRATIVES
name: "Narratives (Nastase et al. 2021)"
description: "345 subjects listening to 27 naturalistic stories"

# 데이터 정보
modality: fMRI
paradigm: naturalistic
n_subjects: 345
n_stories: 27
tr_seconds: 1.5
total_duration_hours: 4.6

# 경로 (환경변수 지원)
data_root: "${NBB_DATA_ROOT}/ds002345"
derivatives:
  fmriprep: "derivatives/fmriprep-20.0.5"
  afni_smooth: "derivatives/afni-smooth"
  afni_nosmooth: "derivatives/afni-nosmooth"

# 사용 가능한 annotation
annotations:
  - surprisal
  - word_onset
  - phoneme_rate

# 메타데이터 컬럼
metadata_columns:
  - subject_id
  - sex
  - age
  - story_id
```

### 4.2 Benchmark Config

```yaml
# configs/benchmarks/BM-SURPRISAL.yaml
benchmark_id: BM-SURPRISAL
name: "Surprisal Prediction"
description: "Predict word surprisal from fMRI timeseries"

# Task 분류 (NBB 2-Axis Taxonomy)
output_type: timeseries          # scalar | timeseries | event
target_complexity: semantic      # demographic | perceptual | semantic | affective | narrative

# 평가 설정
primary_metric: correlation
secondary_metrics:
  - temporal_mse
  - peak_f1
performance_tiers:
  excellent: 0.5
  good: 0.3
  fair: 0.2

# 데이터 설정
datasets:
  - DS-NARRATIVES
preprocessing:
  roi_atlas: schaefer_400
  normalize: zscore

# 학습 설정
cv_folds: 5
test_size: 0.2
random_seed: 42
```

### 4.3 Model Config

```yaml
# configs/models/ridge.yaml
model_id: ridge
name: "Ridge Regression"
type: sklearn
class_path: sklearn.linear_model.Ridge

# 하이퍼파라미터
params:
  alpha: 1.0
  fit_intercept: true

# 입력 형태
input_type: roi   # roi | voxel
```

### 4.4 eval.yaml 결과 스키마

```yaml
# evals/BM-SURPRISAL-ridge-20251223-143022.yaml
schema_version: "1.0"

# 실험 식별
experiment_id: "BM-SURPRISAL-ridge-20251223-143022"
timestamp: "2025-12-23T14:30:22"

# 참조
benchmark_id: BM-SURPRISAL
model_id: ridge
dataset_id: DS-NARRATIVES

# 메트릭
metrics:
  correlation: 0.38
  temporal_mse: 0.15
  peak_f1: 0.42

# CV 결과
cv_results:
  n_folds: 5
  fold_scores:
    - {fold: 0, correlation: 0.35, temporal_mse: 0.16}
    - {fold: 1, correlation: 0.40, temporal_mse: 0.14}
    # ...
  mean:
    correlation: 0.38
    temporal_mse: 0.15
  std:
    correlation: 0.03
    temporal_mse: 0.01

# 메타데이터
metadata:
  input_type: roi
  n_subjects: 345
  preprocessing: "schaefer_400 + zscore"
  compute_time_seconds: 120

# 환경
environment:
  python_version: "3.10.0"
  beacon_version: "0.1.0"
  platform: "Linux"
```

---

## 5. CLI 명령어 (NEW)

```bash
# 사용 가능한 벤치마크 목록
python -m beacon list-benchmarks

# 사용 가능한 데이터셋 목록
python -m beacon list-datasets

# 벤치마크 실행 (핵심!)
python -m beacon run \
    --benchmark BM-SURPRISAL \
    --model configs/models/ridge.yaml \
    --out evals/

# 리더보드 빌드
python -m beacon build-leaderboard \
    --evals-dir evals/ \
    --output app/data/leaderboard.json

# 데이터 다운로드 (향후)
python -m beacon download --dataset narratives
```

---

## 6. 5일 상세 일정 (v2)

### Day 1 (12/23): 프로젝트 셋업 + 데이터셋

**목표**: 프로젝트 구조 + Narratives 로딩 동작

**산출물**:
```
beacon/
├── __init__.py
├── core/config.py          # YAML 로더
├── datasets/base.py        # BaseDataset
├── datasets/narratives.py  # NarrativesDataset
configs/
├── datasets/narratives.yaml
pyproject.toml
```

**테스트**:
```python
from beacon.datasets import NarrativesDataset
from beacon.core.config import load_config

config = load_config("configs/datasets/narratives.yaml")
ds = NarrativesDataset(config)
print(len(ds))  # 345
fmri, meta = ds[0]
print(fmri.shape)  # (T, n_voxels) or (T, n_rois)
```

---

### Day 2 (12/24): Task + Benchmark 정의

**목표**: Scalar + Timeseries Task 동작

**산출물**:
```
beacon/
├── tasks/base.py
├── tasks/scalar.py
├── tasks/timeseries.py
├── evaluation/metrics.py
configs/
├── benchmarks/BM-SEX-CLASS.yaml
├── benchmarks/BM-SURPRISAL.yaml
```

**테스트**:
```python
from beacon.tasks import SexClassificationTask, SurprisalTask

task = SexClassificationTask(dataset)
X, y = task.prepare_data()
metrics = task.evaluate(predictions, y)
print(metrics)  # {"accuracy": 0.85, "auroc": 0.91}
```

---

### Day 3 (12/25): 모델 + Runner + CLI

**목표**: End-to-end 파이프라인 동작

**산출물**:
```
beacon/
├── __main__.py
├── cli.py
├── runner.py
├── models/base.py
├── models/ridge.py
├── evaluation/results.py
configs/
├── models/ridge.yaml
```

**테스트**:
```bash
# CLI로 벤치마크 실행!
python -m beacon run \
    --benchmark BM-SEX-CLASS \
    --model configs/models/ridge.yaml \
    --out evals/

# 결과 확인
cat evals/BM-SEX-CLASS-ridge-20251225-*.yaml
```

---

### Day 4 (12/26): 웹 플랫폼

**목표**: Streamlit 리더보드 동작

**산출물**:
```
app/
├── app.py
├── pages/leaderboard.py
├── pages/experiment.py
├── data/leaderboard.json
```

**기능**:
1. Task별 리더보드 테이블
2. 모델별 성능 비교 차트
3. eval.yaml 업로드 → 리더보드 반영

---

### Day 5 (12/27): 통합 + 배포

**목표**: 전체 플로우 + 배포

**산출물**:
- README.md (Quick Start 포함)
- Streamlit Cloud 배포
- GitHub Actions (리더보드 자동 빌드)

**최종 테스트**:
```bash
# 1. 설치
pip install -e .

# 2. 벤치마크 실행
python -m beacon run --benchmark BM-SEX-CLASS --model configs/models/ridge.yaml

# 3. 리더보드 빌드
python -m beacon build-leaderboard

# 4. 웹 확인
streamlit run app/app.py
```

---

## 7. 핵심 인터페이스 설계 (v2)

### 7.1 Config Loader

```python
# beacon/core/config.py
import yaml
import os
from pathlib import Path

def load_config(path: str) -> dict:
    """YAML 설정 파일 로드 (환경변수 치환 지원)"""
    with open(path, 'r') as f:
        content = f.read()

    # 환경변수 치환: ${VAR} → os.environ['VAR']
    for match in re.findall(r'\$\{(\w+)\}', content):
        content = content.replace(f'${{{match}}}', os.environ.get(match, ''))

    return yaml.safe_load(content)
```

### 7.2 BaseDataset

```python
# beacon/datasets/base.py
from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any

class BaseDataset(ABC):
    def __init__(self, config: dict):
        self.config = config
        self.dataset_id = config['dataset_id']

    @abstractmethod
    def __len__(self) -> int:
        pass

    @abstractmethod
    def __getitem__(self, idx: int) -> Tuple[Any, Dict]:
        """Returns (fmri_data, metadata)"""
        pass

    @abstractmethod
    def get_subjects(self) -> list:
        pass

    @property
    def modality(self) -> str:
        return self.config.get('modality', 'fmri')
```

### 7.3 BaseTask

```python
# beacon/tasks/base.py
from abc import ABC, abstractmethod
from typing import Tuple, Dict

class BaseTask(ABC):
    def __init__(self, dataset, config: dict):
        self.dataset = dataset
        self.config = config
        self.benchmark_id = config['benchmark_id']

    @abstractmethod
    def prepare_data(self) -> Tuple:
        """Returns (X, y)"""
        pass

    @abstractmethod
    def evaluate(self, predictions, targets) -> Dict[str, float]:
        """Returns metrics dict"""
        pass

    @property
    def output_type(self) -> str:
        return self.config.get('output_type', 'scalar')

    @property
    def target_complexity(self) -> str:
        return self.config.get('target_complexity', 'demographic')
```

### 7.4 Runner

```python
# beacon/runner.py
def run_benchmark(benchmark_config: dict, model_config: dict, output_dir: str):
    """벤치마크 실행 메인 로직"""
    # 1. 데이터셋 로드
    dataset = load_dataset(benchmark_config['datasets'][0])

    # 2. Task 생성
    task = create_task(benchmark_config, dataset)

    # 3. 모델 생성
    model = create_model(model_config)

    # 4. CV 학습 + 평가
    results = cross_validate(model, task, n_folds=benchmark_config['cv_folds'])

    # 5. eval.yaml 저장
    save_eval_yaml(results, benchmark_config, model_config, output_dir)

    return results
```

---

## 8. 코드 구현 시작 가이드

> **현재 상태**: 데이터만 있음 (`/storage/connectome/kimbo/ds002345/`)

### Step 0: 개발 환경 준비 (30분)

```bash
# 1. 프로젝트 디렉토리 이동
cd ~/Documents/MySecondBrain/Projects/naturalistic-brain-benchmark

# 2. Git 초기화 (이미 되어있으면 skip)
git status

# 3. Python 가상환경 (권장)
python -m venv .venv
source .venv/bin/activate

# 4. 기본 의존성 설치
pip install numpy pandas scikit-learn pyyaml nibabel nilearn
pip install streamlit  # 나중에
```

### Step 1: 뼈대 만들기 (1시간)

**이 순서로 파일 생성:**

```bash
# 디렉토리 구조 생성
mkdir -p beacon/{core,datasets,tasks,models,evaluation}
mkdir -p configs/{datasets,benchmarks,models}
mkdir -p evals reports app/pages tests

# 빈 __init__.py 생성
touch beacon/__init__.py
touch beacon/core/__init__.py
touch beacon/datasets/__init__.py
touch beacon/tasks/__init__.py
touch beacon/models/__init__.py
touch beacon/evaluation/__init__.py

# .gitkeep for empty dirs
touch evals/.gitkeep reports/.gitkeep
```

### Step 2: pyproject.toml 작성

```toml
# pyproject.toml
[build-system]
requires = ["setuptools>=61.0"]
build-backend = "setuptools.build_meta"

[project]
name = "beacon-benchmark"
version = "0.1.0"
description = "BEACON: Benchmark for Ecological Assessment of Cognitive/Neural function"
readme = "README.md"
requires-python = ">=3.9"
dependencies = [
    "numpy>=1.20",
    "pandas>=1.3",
    "scikit-learn>=1.0",
    "pyyaml>=6.0",
    "nibabel>=4.0",
    "nilearn>=0.10",
]

[project.optional-dependencies]
dev = ["pytest", "black", "ruff"]
web = ["streamlit>=1.20"]

[project.scripts]
beacon = "beacon.cli:main"
```

### Step 3: Config Loader 먼저

```python
# beacon/core/config.py
"""YAML 설정 로더 - 모든 것의 시작점"""
import os
import re
import yaml
from pathlib import Path

def load_config(path: str | Path) -> dict:
    """Load YAML config with environment variable substitution."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Config not found: {path}")

    with open(path, 'r') as f:
        content = f.read()

    # ${VAR} → os.environ['VAR']
    for match in re.findall(r'\$\{(\w+)\}', content):
        value = os.environ.get(match, '')
        content = content.replace(f'${{{match}}}', value)

    return yaml.safe_load(content)


def get_config_dir() -> Path:
    """Get configs directory path."""
    return Path(__file__).parent.parent.parent / "configs"


def list_configs(config_type: str) -> list[Path]:
    """List all configs of a type (datasets, benchmarks, models)."""
    config_dir = get_config_dir() / config_type
    if not config_dir.exists():
        return []
    return list(config_dir.glob("*.yaml"))
```

### Step 4: 데이터셋 탐색 먼저! (중요)

**코드 작성 전에 데이터 구조를 파악해야 함:**

```python
# scripts/explore_narratives.py
"""Narratives 데이터 구조 탐색 스크립트"""
from pathlib import Path
import json

DATA_ROOT = Path("/storage/connectome/kimbo/ds002345")

# 1. 전체 구조 확인
print("=== Directory Structure ===")
for item in sorted(DATA_ROOT.iterdir()):
    if item.is_dir():
        n_files = len(list(item.rglob("*")))
        print(f"  {item.name}/ ({n_files} files)")
    else:
        print(f"  {item.name}")

# 2. participants.tsv 확인 (메타데이터)
participants = DATA_ROOT / "participants.tsv"
if participants.exists():
    import pandas as pd
    df = pd.read_csv(participants, sep='\t')
    print(f"\n=== Participants ({len(df)} subjects) ===")
    print(df.head())
    print(f"\nColumns: {list(df.columns)}")

# 3. 한 subject의 데이터 구조
sub_dirs = sorted(DATA_ROOT.glob("sub-*"))
if sub_dirs:
    example_sub = sub_dirs[0]
    print(f"\n=== Example Subject: {example_sub.name} ===")
    for item in example_sub.rglob("*"):
        if item.is_file():
            print(f"  {item.relative_to(example_sub)}")

# 4. derivatives 확인
derivatives = DATA_ROOT / "derivatives"
if derivatives.exists():
    print(f"\n=== Derivatives ===")
    for item in derivatives.iterdir():
        print(f"  {item.name}/")

# 5. stimuli 확인 (transcript, surprisal)
stimuli = DATA_ROOT / "stimuli"
if stimuli.exists():
    print(f"\n=== Stimuli ===")
    for item in sorted(stimuli.iterdir())[:10]:
        print(f"  {item.name}")
```

### Step 5: 데이터 구조 확인 후 Dataset 구현

데이터 구조를 파악한 후에야 제대로 된 Dataset 클래스를 작성할 수 있음.

```python
# beacon/datasets/narratives.py
"""Narratives 데이터셋 로더 (구조 파악 후 완성)"""
from pathlib import Path
import numpy as np
import pandas as pd
from .base import BaseDataset

class NarrativesDataset(BaseDataset):
    """Narratives dataset (Nastase et al., 2021)"""

    def __init__(self, config: dict):
        super().__init__(config)
        self.data_root = Path(config['data_root'])

        # participants.tsv 로드
        self.participants = pd.read_csv(
            self.data_root / "participants.tsv", sep='\t'
        )
        self.subject_ids = self.participants['participant_id'].tolist()

    def __len__(self):
        return len(self.subject_ids)

    def __getitem__(self, idx):
        subject_id = self.subject_ids[idx]

        # fMRI 데이터 로드 (구조 파악 후 수정 필요)
        fmri_path = self._get_fmri_path(subject_id)
        fmri_data = self._load_fmri(fmri_path)

        # 메타데이터
        metadata = self.participants.iloc[idx].to_dict()

        return fmri_data, metadata

    def _get_fmri_path(self, subject_id: str) -> Path:
        """Get fMRI file path for a subject (구조 파악 후 수정)"""
        # TODO: 실제 경로 구조에 맞게 수정
        deriv = self.config.get('derivative', 'afni-smooth')
        return self.data_root / "derivatives" / deriv / subject_id / "func" / "*.nii.gz"

    def _load_fmri(self, path: Path) -> np.ndarray:
        """Load fMRI data"""
        import nibabel as nib
        # TODO: 실제 데이터 형식에 맞게 수정
        img = nib.load(path)
        return img.get_fdata()

    def get_subjects(self) -> list:
        return self.subject_ids
```

---

## 9. 개발 순서 체크리스트

### Day 1 상세 (12/23)

```
□ Step 0: 환경 준비
  □ 가상환경 생성
  □ 기본 패키지 설치

□ Step 1: 뼈대 생성
  □ 디렉토리 구조 생성
  □ __init__.py 파일들 생성
  □ pyproject.toml 작성
  □ pip install -e . 확인

□ Step 2: Config 시스템
  □ beacon/core/config.py 작성
  □ configs/datasets/narratives.yaml 작성
  □ 테스트: load_config() 동작 확인

□ Step 3: 데이터 탐색 (중요!)
  □ scripts/explore_narratives.py 실행
  □ 디렉토리 구조 문서화
  □ participants.tsv 컬럼 확인
  □ fMRI 파일 경로 패턴 파악
  □ derivatives 구조 파악
  □ surprisal target 위치 확인

□ Step 4: Dataset 구현
  □ beacon/datasets/base.py
  □ beacon/datasets/narratives.py
  □ 테스트: ds[0] 동작 확인
```

---

## 10. 위험 요소 및 대응 (v2)

| 위험 | 확률 | 영향 | 대응 |
|------|------|------|------|
| **데이터 구조 파악 시간** | 높음 | 높음 | Day 1 첫 작업으로 탐색 |
| Surprisal target 없음 | 중간 | 높음 | GPT-2로 직접 계산 (추가 시간) |
| YAML 설정 복잡도 | 낮음 | 중간 | 최소한으로 시작 |
| CLI 구현 시간 | 중간 | 낮음 | argparse 표준 사용 |
| 5일 내 완료 불가 | 중간 | 높음 | Timeseries 제외 가능 |

---

## 11. Fallback Plan (v2)

| 상황 | 대응 |
|------|------|
| Day 1: 데이터 구조 복잡 | 한 story만 먼저 처리 |
| Day 3: CLI 못 끝냄 | Python 스크립트로 대체 |
| Day 4: 웹 시간 부족 | 로컬 Streamlit만 (배포 생략) |
| 전체 지연 | Scalar task만으로 MVP |

---

## 12. 성공 기준 (v2)

### 필수 (Must Have)
- [ ] `pip install -e .` 동작
- [ ] `configs/datasets/narratives.yaml` 존재
- [ ] `NarrativesDataset` 데이터 로딩 동작
- [ ] Sex classification 학습 + eval.yaml 생성

### 권장 (Should Have)
- [ ] `python -m beacon run` CLI 동작
- [ ] Surprisal tracking 동작
- [ ] Streamlit 리더보드 로컬 동작

### 선택 (Nice to Have)
- [ ] Streamlit Cloud 배포
- [ ] GitHub Actions 자동 빌드
- [ ] 2개 이상 모델 비교

---

## 다음 단계

**지금 바로 시작:**
1. 터미널 열고 프로젝트 디렉토리 이동
2. `scripts/explore_narratives.py` 작성 & 실행
3. 데이터 구조 파악 → 문서화
4. 그 다음 코드 작성 시작

---

#beacon #mvp #platform #5day-plan #v3
