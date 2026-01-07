# BEACON: Product Requirements Document

> **BEACON**: Benchmark for Ecological Assessment of Cognitive/Neural function
> 버전: 2.1
> 최종 수정: 2025-12-24
> 상태: Approved
> 운영 모드: **랩 내부 연구용** (CLI 기반, 서버 없음)

---

## Executive Summary

### 한 줄 요약

> **"Brain Foundation Model을 위한 CASP 벤치마크"**

### 핵심 가치 제안

BEACON은 Brain Foundation Model의 cognitive capacity를 객관적으로 평가하는 **과학적 프레임워크**입니다.

**현재 필드의 문제:**
- 각 Foundation Model 논문이 "우리가 SOTA"라고 주장
- 다른 데이터셋, 다른 평가 지표, 다른 전처리로 비교 불가
- **"어떤 모델이 어떤 인지 기능에 적합한가"**에 답할 수 없음

**BEACON이 제공하는 것:**
- 통일된 데이터, 전처리, 평가 파이프라인
- 계층적 task 체계 (2-Axis Taxonomy)
- 자동화된 평가 및 Capability Report 생성
- 접근법별 task 적합성 가이드

---

## 1. Problem Statement

### 1.1 현재 상황 (As-Is)

**AlphaFold가 나온 배경 = CASP 벤치마크가 있었기 때문**

| CASP (단백질) | Brain FM (현재) |
|--------------|----------------|
| 1994년부터 2년마다 개최 | **아직 없음** |
| 명확한 평가 기준 | 각 논문이 다른 기준 사용 |
| 동일 테스트셋으로 공정 비교 | 공정한 비교 불가 |
| 2020년 AlphaFold2 혁명 | ??? |

### 1.2 문제점 (5가지)

| # | 문제 | 현재 상황 | 영향 |
|---|------|-----------|------|
| 1 | **비교 불가능** | Brain-JEPA: "UKB에서 SOTA", SwiFT: "HCP에서 SOTA" | 누가 진짜 잘 되는지 모름 |
| 2 | **Task 정의 부재** | "이 모델이 무엇을 할 수 있는가" 불명확 | 모델 선택 기준 없음 |
| 3 | **Temporal 평가 없음** | 대부분 Scalar task만 (age, sex) | Naturalistic의 핵심인 temporal dynamics 평가 불가 |
| 4 | **접근법 가이드 없음** | ROI vs Voxel 언제 쓰는지 모름 | 비효율적 연구 |
| 5 | **재현성 위기** | 각 논문마다 다른 전처리 | 결과 재현 어려움 |

### 1.3 해결하지 않으면? (So What?)

- Brain Foundation Model 연구가 **실제로 진보하는지 알 수 없음**
- 연구자들이 **불필요한 중복 작업**에 시간 낭비
- **임상 전환**을 위한 모델 선택 기준 없음
- 필드 전체의 **신뢰도 하락**

---

## 2. Target Users

### 2.1 Primary Users

#### Persona 1: Foundation Model 개발자 (진수)

| 항목 | 내용 |
|------|------|
| 배경 | CS PhD, 새로운 Brain Foundation Model 개발 |
| 목표 | 내 모델을 기존 모델들과 공정하게 비교하고 싶음 |
| 페인포인트 | 매번 다른 데이터셋, 전처리, 평가로 비교해야 함 |
| BEACON 가치 | 표준 벤치마크로 신뢰할 수 있는 결과 제시 |

#### Persona 2: Naturalistic Neuroscience 연구자 (민지)

| 항목 | 내용 |
|------|------|
| 배경 | 인지신경과학 PhD, 새로운 fMRI 데이터셋 구축 |
| 목표 | 기존 Foundation Model이 내 task에 맞는지 알고 싶음 |
| 페인포인트 | 각 모델 논문 읽고 코드 다운받아 직접 테스트해야 함 |
| BEACON 가치 | 모델별 task 적합성 가이드 제공 |

#### Persona 3: AI 연구자 - 뇌 데이터 입문 (현우)

| 항목 | 내용 |
|------|------|
| 배경 | AI PhD, fMRI 데이터에 새 아키텍처 적용하고 싶음 |
| 목표 | 표준화된 파이프라인으로 빠르게 시작하고 싶음 |
| 페인포인트 | 뇌 데이터 전처리가 복잡하고 표준화되어 있지 않음 |
| BEACON 가치 | 튜토리얼 + baseline + 데이터 로더 제공 |

### 2.2 Secondary Users

- **임상 연구자**: Depression 등 임상군에 naturalistic fMRI 적용
- **학생/교육**: fMRI + 딥러닝 학습하는 대학원생

### 2.3 Non-Users (누구를 위한 게 아닌가)

- Task-based fMRI만 사용하는 연구자
- 단일 모달리티 (EEG only, fNIRS only) 연구자
- 이미 자체 벤치마크가 있는 대형 랩

---

## 3. Solution Overview

### 3.1 BEACON이란?

> **뇌의 cognitive capacity를 정의하고 측정하는 과학적 프레임워크**

단순히 모델 순위를 매기는 게 아니라:
1. 뇌가 무엇을 할 수 있는지 정의 (Task Taxonomy)
2. 모델이 그것을 얼마나 잘 하는지 측정 (Evaluation)
3. 어떤 접근법이 어떤 기능에 적합한지 분석 (Suitability Guide)
4. 다음에 무엇을 해야 하는지 제시 (Gap Analysis)

### 3.2 핵심 컴포넌트

```
┌─────────────────────────────────────────────────────────────┐
│                         BEACON                               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐   ┌─────────────┐   ┌─────────────┐       │
│  │  Datasets   │   │    Tasks    │   │   Models    │       │
│  │ ─────────── │   │ ─────────── │   │ ─────────── │       │
│  │ Narratives  │   │ Scalar      │   │ Brain-JEPA  │       │
│  │ Sherlock    │   │ Timeseries  │   │ SwiFT       │       │
│  │ Emo-FilM    │   │ Event       │   │ NeuroMamba  │       │
│  │ Horikawa    │   │             │   │ Baselines   │       │
│  └─────────────┘   └─────────────┘   └─────────────┘       │
│         │                 │                 │               │
│         └────────────────┬┴─────────────────┘               │
│                          │                                  │
│                          ▼                                  │
│              ┌─────────────────────┐                       │
│              │  Evaluation Engine  │                       │
│              │ ─────────────────── │                       │
│              │ • Metrics           │                       │
│              │ • Cross-validation  │                       │
│              │ • Report generation │                       │
│              └─────────────────────┘                       │
│                          │                                  │
│                          ▼                                  │
│              ┌─────────────────────┐                       │
│              │     Leaderboard     │                       │
│              │ ─────────────────── │                       │
│              │ • Task별 순위       │                       │
│              │ • Capability Report │                       │
│              │ • Gap Analysis      │                       │
│              └─────────────────────┘                       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 3.3 2-Axis Task Taxonomy

BEACON의 핵심 차별화 요소: **Output Type × Target Complexity**

**Axis 1: Output Type** (모델링 난이도)
```
Scalar      → Timeseries    → Event
(단일 값)     (연속 예측)      (sparse discrete)
```

**Axis 2: Target Complexity** (인지적 수준)
```
Demographic → Perceptual → Semantic → Affective → Narrative
(trait)       (low-level)   (mid)      (high)      (highest)
```

**Task Grid:**
```
             Scalar      Timeseries     Event
             ──────      ──────────     ─────
Demographic  ✓ Sex/Age   -              -
Perceptual   -           ✓ Acoustic     -
Semantic     ✓ Story ID  ✓ Surprisal    -
Affective    -           ✓ Emotion      ✓ Emotion peak
Narrative    -           -              ✓ Event boundary
```

### 3.4 차별화 요소 (vs AI4H Hub)

| 측면 | AI4H Hub | BEACON |
|------|----------|--------|
| 범위 | Healthcare 전반 (넓게) | Naturalistic fMRI (깊게) |
| Task 유형 | Scalar only | **Scalar + Timeseries + Event** |
| Task 체계 | 단일 레벨 | **2-Axis Taxonomy** |
| Paradigm | Rest-state / Task-based | **Naturalistic** |
| Target | Binary label | **Time-aligned** (surprisal, emotion) |
| 분석 | 성능 비교만 | **접근법 적합성 + Capability Report** |

---

## 4. Scientific Value

### 4.1 필드 발전 촉진

CASP가 단백질 구조 예측 분야를 혁명적으로 발전시킨 것처럼:
- 명확한 목표 제공 → 연구 집중
- 공정한 경쟁 환경 → 실제 진보 측정 가능
- 반복적 개선 사이클 → 점진적 발전

### 4.2 과학적 질문 내포

BEACON은 단순 순위가 아닌, 다음 질문들에 답합니다:

| # | 질문 | BEACON이 제공하는 답 |
|---|------|---------------------|
| 1 | 어떤 모델 구조가 temporal dynamics에 적합한가? | Task별 성능 비교 |
| 2 | ROI vs Voxel이 task별로 어떤 차이를 만드는가? | 접근법별 분석 |
| 3 | 인지 계층 (Perceptual → Narrative)에서 성능 변화는? | 2-Axis Profile |
| 4 | 모델이 실패하는 task는 무엇이고 왜인가? | Gap Analysis |

### 4.3 도메인 지식 통합

```
심리학                  신경과학                AI
────────               ─────────             ────
인지 기능 계층          뇌 영역별 기능          모델 구조-기능
Perception →           Sensory →             Architecture →
Memory →               Association →         Performance
Reasoning              PFC
         \              |                    /
          \             |                   /
           └────────────┼──────────────────┘
                        │
                   ┌────┴────┐
                   │ BEACON  │
                   └─────────┘
```

### 4.4 재현 가능한 벤치마크

- 표준화된 전처리 → 결과 비교 가능
- eval.yaml 포맷 → 메타 분석 가능
- 오픈소스 → 누구나 재현 가능

### 4.5 임상 전환 가능성

- Naturalistic paradigm = 생태적 타당성
- 모델 성능 → 임상 적용 가능성 예측
- 어떤 task에 어떤 모델이 적합한가 → 임상 연구 가이드

---

## 5. Core Use Scenario (CLI 기반)

### 5.1 시나리오: "내 모델의 능력을 알고 싶다"

**상황**: 사용자가 resting-state로 pretrain한 모델 A가 있음.
Movie fMRI에서는 어떻게 작동할까? 어떤 cognitive function까지 할 수 있을까?

> **운영 환경**: 랩 서버 (CLI 기반, 웹 서비스 없음)

---

#### Step 1: 모델 래퍼 작성

```python
# beacon/models/wrappers/model_a.py
from beacon.models.base import BaseModel

class ModelA(BaseModel):
    """Resting-state pretrained model wrapper"""

    def __init__(self, checkpoint_path: str):
        self.model = load_pretrained(checkpoint_path)

    def fit(self, X, y):
        # Fine-tuning or linear probe
        pass

    def predict(self, X):
        return self.model(X)

    def get_params(self) -> dict:
        return {"name": "model_a", "pretrained": "ukb+hcp"}
```

---

#### Step 2: 벤치마크 실행 (CLI)

```bash
# 랩 서버에서 실행
$ cd /storage/connectome/kimbo/beacon

# 단일 벤치마크 실행
$ beacon run \
    --benchmark BM-SEX \
    --model model_a \
    --dataset narratives \
    --output results/evals/

# 전체 스위트 실행 (배치)
$ beacon run --suite full --model model_a

# 실행 로그
[BEACON] Running benchmark: BM-SEX
  Dataset: narratives (345 subjects)
  Model: model_a
  Task: Sex Classification (Scalar)
  CV: 5-fold

[Fold 1/5] Train: 276, Val: 69 | Acc: 0.88
[Fold 2/5] Train: 276, Val: 69 | Acc: 0.86
[Fold 3/5] Train: 276, Val: 69 | Acc: 0.89
[Fold 4/5] Train: 276, Val: 69 | Acc: 0.87
[Fold 5/5] Train: 276, Val: 69 | Acc: 0.88

[DONE] Results saved to: results/evals/model_a_BM-SEX_narratives_20251224.yaml
```

---

#### Step 3: 결과 파일 확인 (eval.yaml)

```yaml
# results/evals/model_a_BM-SEX_narratives_20251224.yaml
experiment_id: model_a_BM-SEX_narratives_20251224_143022
timestamp: "2025-12-24T14:30:22"

model:
  name: model_a
  params:
    pretrained: ukb+hcp

task:
  name: sex_classification
  output_type: scalar
  target_complexity: demographic
  dataset: narratives

metrics:
  accuracy: 0.876
  auroc: 0.912
  balanced_accuracy: 0.871

cv_results:
  n_folds: 5
  fold_metrics: [0.88, 0.86, 0.89, 0.87, 0.88]
  mean: 0.876
  std: 0.011
```

---

#### Step 4: 비교 리포트 생성 (CLI)

```bash
# 여러 모델 비교 리포트 생성
$ beacon report \
    --models ridge model_a brain_jepa \
    --output results/reports/comparison_20251224.md

# 결과: Markdown 리포트 생성
```

```markdown
# BEACON Comparison Report

Generated: 2025-12-24

## BM-SEX (Scalar / Demographic)

| Rank | Model      | Accuracy | AUROC | vs Ridge |
|------|------------|----------|-------|----------|
| 1    | brain_jepa | 0.912    | 0.945 | +4.1%    |
| 2    | model_a    | 0.876    | 0.912 | +0.5%    |
| 3    | ridge      | 0.871    | 0.903 | baseline |

## BM-SURPRISAL (Timeseries / Semantic)

| Rank | Model      | Corr  | vs Ridge |
|------|------------|-------|----------|
| 1    | brain_jepa | 0.45  | +28.6%   |
| 2    | model_a    | 0.36  | +2.9%    |
| 3    | ridge      | 0.35  | baseline |
```

---

#### Step 5: Capability Report 자동 생성

```bash
# Capability Report 생성 (Markdown)
$ beacon capability --model model_a --output results/reports/

# 결과 파일
$ cat results/reports/capability_model_a_20251224.md
```

```markdown
# BEACON CAPABILITY REPORT: Model A

Generated: 2025-12-24
Benchmarks: 6/6 completed

---

## 📊 PERFORMANCE SUMMARY

| Task Type   | Best  | Median | Yours | vs Median |
|-------------|-------|--------|-------|-----------|
| Scalar      | 0.91  | 0.85   | 0.88  | +0.03 ↑   |
| Timeseries  | 0.45  | 0.38   | 0.34  | -0.04 ↓   |
| Event       | 0.65  | 0.55   | 0.48  | -0.07 ↓   |

**Overall Rank: 5/12 models**

---

## 🎯 COGNITIVE FUNCTION PROFILE

| Target Complexity | Score | Level    |
|-------------------|-------|----------|
| Demographic       | 0.88  | Strong   |
| Perceptual        | 0.62  | Moderate |
| Semantic          | 0.52  | Moderate |
| Affective         | 0.34  | Weak     |
| Narrative         | 0.28  | Weak     |

> Model A shows DECREASING performance as cognitive complexity
> increases. This is consistent with resting-state pretraining.

---

## 💡 KEY INSIGHTS

1. **STRENGTH: Static Trait Prediction**
   - Near-SOTA on demographic tasks (sex: 0.89, age: 0.87)
   - Strong capture of stable structural/functional patterns

2. **WEAKNESS: Temporal Dynamics**
   - Performance drops on timeseries (Surprisal: 0.36, Emotion: 0.32)
   - Struggles with stimulus-driven moment-to-moment changes

3. **PATTERN: Resting-State Pretraining Signature**
   - Captures intrinsic connectivity but not stimulus-locked processing

---

## 🔬 RECOMMENDATIONS

✓ **SUITABLE FOR:**
- Demographic prediction (age, sex)
- Subject identification
- Static connectivity analysis

✗ **NOT SUITABLE FOR:**
- Emotion tracking (use Brain-JEPA instead)
- Event segmentation (use SwiFT instead)
- Fine-grained temporal analysis

---

## 📁 OUTPUT FILES

- `results/evals/model_a_*.yaml` - All evaluation results
- `results/reports/capability_model_a_20251224.md` - This report
- `results/figures/model_a_profile.png` - Visualization

**Citation:**
> Evaluated on BEACON (Kim et al., 2025)
```

---

### 5.2 운영 모드

| Phase | 실행 방식 | 결과 저장 | 대상 |
|-------|----------|----------|------|
| **Alpha~v1.0** | 랩 서버 CLI 실행 | eval.yaml + Markdown | 랩 내부 연구자 |
| **향후 확장** | (필요시) 웹 리더보드 추가 | 동일 + 웹 시각화 | 외부 공개 |

> 현재는 **랩 내부 연구용**으로 운영. 논문 발표 후 필요시 웹 확장 고려.

---

## 6. Feature Requirements

### 6.1 Core Features (P0 - Must Have)

| # | 기능 | 설명 |
|---|------|------|
| 1 | **Dataset Loaders** | Narratives, Sherlock, Emo-FilM 로딩 |
| 2 | **Task Definitions** | Scalar, Timeseries, Event task |
| 3 | **Model Interface** | `beacon.BaseModel` 추상 클래스 |
| 4 | **Evaluation Engine** | CV + Metrics 계산 |
| 5 | **CLI** | `beacon run --benchmark ...` |
| 6 | **eval.yaml Export** | 표준 결과 포맷 |

### 6.2 Differentiating Features (P1 - Should Have)

| # | 기능 | 설명 |
|---|------|------|
| 7 | **2-Axis Taxonomy** | Output Type × Target Complexity |
| 8 | **Temporal Metrics** | correlation, temporal_mse, peak_f1 |
| 9 | **Comparison Report** | 모델 간 비교 Markdown 리포트 |
| 10 | **Capability Report** | 모델별 Cognitive Profile 자동 생성 |
| 11 | **ISC Noise Ceiling** | 정규화된 성능 비교 |

### 6.3 Future Features (P2/P3 - Nice to Have)

| # | 기능 | 설명 | Priority |
|---|------|------|----------|
| 12 | **Auto Preprocessing** | 입력 형태 자동 변환 (ROI/Voxel) | P2 |
| 13 | **Model-based Track** | RL, Decision-making tasks | P2 |
| 14 | **ECoG Track** | Electrophysiology 지원 | P2 |
| 15 | **Web Leaderboard** | (필요시) 논문 발표 후 공개용 | P3 |

---

## 7. Technical Architecture

### 7.1 시스템 구조 (랩 내부용)

```
┌─────────────────────────────────────────────────────────────────┐
│                    BEACON System (Lab Internal)                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  [랩 서버]                                                       │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ /storage/connectome/kimbo/                               │   │
│  │ ─────────────────────────────────────────────────────── │   │
│  │ ├── datasets/                                            │   │
│  │ │   ├── ds002345/        # Narratives (OpenNeuro)       │   │
│  │ │   ├── ds001132/        # Sherlock                     │   │
│  │ │   └── internal/        # 내부 데이터                   │   │
│  │ │                                                        │   │
│  │ └── beacon/              # 프로젝트                      │   │
│  │     ├── beacon/          # Python 패키지                 │   │
│  │     ├── configs/         # 벤치마크 설정                 │   │
│  │     └── results/         # 결과 저장                     │   │
│  │         ├── evals/       # eval.yaml 파일들             │   │
│  │         └── reports/     # Markdown 리포트              │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────┐                                                │
│  │ beacon CLI  │    $ beacon run --benchmark BM-SEX ...        │
│  │ ─────────── │    $ beacon report --model ridge ...          │
│  │ • run       │    $ beacon capability --model swift          │
│  │ • report    │                                                │
│  │ • capability│         ↓                                      │
│  │ • list      │                                                │
│  └──────┬──────┘                                                │
│         │                                                       │
│         ▼                                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                    Results (파일 기반)                    │   │
│  │ ───────────────────────────────────────────────────────  │   │
│  │ • results/evals/*.yaml      (평가 결과)                  │   │
│  │ • results/reports/*.md      (비교 리포트)                │   │
│  │ • results/figures/*.png     (시각화)                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 7.2 패키지 구조

```
beacon/
├── __init__.py
├── __main__.py              # CLI entry point
├── cli.py                   # CLI commands
│
├── core/
│   ├── config.py            # YAML config loader
│   └── registry.py          # Dataset/Model/Task registry
│
├── datasets/
│   ├── base.py              # BaseDataset
│   ├── narratives.py
│   ├── sherlock.py
│   └── emofilm.py
│
├── tasks/
│   ├── base.py              # BaseTask
│   ├── scalar.py            # ScalarTask
│   ├── timeseries.py        # TimeseriesTask
│   └── event.py             # EventTask
│
├── models/
│   ├── base.py              # BaseModel (interface)
│   ├── ridge.py             # Ridge baseline
│   └── wrappers/            # Foundation model wrappers
│
├── evaluation/
│   ├── metrics.py           # Evaluation metrics
│   ├── results.py           # eval.yaml handling
│   └── report.py            # Capability report generation
│
└── runner.py                # Benchmark execution
```

### 7.3 기술 스택

| 레이어 | 기술 | 이유 |
|--------|------|------|
| Core | Python 3.10+ | 표준, 호환성 |
| Config | YAML (PyYAML) | 가독성, AI4H 호환 |
| ML | NumPy, scikit-learn | 기본, 가벼움 |
| DL | PyTorch (optional) | Foundation model 지원 |
| neuro | nibabel, nilearn | fMRI 표준 |
| CLI | argparse | 표준 라이브러리 |
| Report | Markdown, matplotlib | 파일 기반 리포트 |
| Storage | 파일 시스템 | eval.yaml, .md 파일 |

> **웹 없음**: 랩 내부용이므로 Streamlit/웹 서버 불필요. 필요시 향후 추가.

---

## 8. Output Artifact (Alpha)

### 8.1 단일 출력 파일 원칙

Alpha phase에서 BEACON은 **모든 실행에 대해 단일 표준 출력 파일을 생성해야 한다.**

- 각 벤치마크 실행은 **정확히 하나의 결과 파일**을 생성해야 함
- 결과 파일은 **수동 개입 없이 자동으로** 생성되어야 함
- 이 파일이 없으면 실행이 불완전하거나 실패한 것으로 간주

### 8.2 공식 출력 파일: `eval.yaml`

```
eval.yaml
```

이 파일은 전체 파이프라인 (dataset → task → model → evaluation)이 성공적으로 실행되었다는 **정식 증거**로 사용된다.

> **`eval.yaml`을 생성하지 않는 실행은 성공적인 Alpha 실행으로 간주되지 않는다.**

### 8.3 eval.yaml 최소 스키마 (Alpha)

Alpha에서 `eval.yaml`은 다음 최소 스키마를 준수해야 한다:

```yaml
dataset: <string>        # 사용된 데이터셋 이름
task: <string>           # Task 식별자
model: <string>          # Model 식별자

metrics:
  <metric_name>: <float> # 최소 1개의 scalar metric 필수

meta:
  timestamp: <string>    # 실행 시간
  n_samples: <int>       # 평가된 샘플/피험자 수
```

**참고:**
- 이후 Phase에서 추가 필드가 포함될 수 있으나, 위 필드는 **필수**
- Alpha 단계에서 metric 값은 최적화되거나 논문 수준일 필요 없음
- 이 스키마의 목적은 **end-to-end 실행 검증**이며, 과학적 타당성 검증이 아님

### 8.4 실행 인터페이스 (CLI)

BEACON은 **CLI (Command-Line Interface)**로 운영된다.

단일 CLI 명령으로 전체 벤치마크 파이프라인을 실행할 수 있어야 한다:

1. 지정된 데이터셋 로딩
2. Task 인스턴스화
3. 선택된 모델 실행
4. 평가 metric 계산
5. 결과를 `eval.yaml`로 내보내기

```bash
beacon run --dataset <DATASET> --task <TASK> --model <MODEL>
```

> **Alpha에서는 웹 인터페이스, API 서버, 데이터베이스 백엔드가 필요하지 않다.**
> 모든 실행은 랩 서버에서 배치 모드로 실행된다고 가정한다.

### 8.5 Alpha 성공 기준 (요약)

Alpha 실행은 다음 조건을 **모두 만족할 때만** 성공으로 간주된다:

1. ✅ 단일 CLI 명령이 **에러 없이 완료**됨
2. ✅ 위의 최소 스키마를 준수하는 **유효한 `eval.yaml` 파일이 생성**됨

---

## 9. Success Metrics

### 9.1 Milestone 정의

| Milestone | 달성 조건 | 검증 방법 |
|-----------|----------|----------|
| **Alpha** | CLI로 1개 데이터셋, 1개 task, 1개 baseline 평가 가능 | `beacon run` 동작 + eval.yaml 생성 |
| **Beta** | 3개 데이터셋, 3개 task, 2개 모델 평가 가능 | 비교 리포트 생성 |
| **v1.0** | Full benchmark suite + Capability Report 자동 생성 | 논문 제출 가능 수준 |
| **Adoption** | 외부 연구자 논문 10편+ 인용 | Citation 추적 |

### 9.2 v1.0 (논문 제출) 조건

- [ ] 3개+ Foundation Model 평가 완료 (Brain-JEPA, SwiFT, NeuroMamba)
- [ ] 5개 데이터셋 지원 (Narratives, Sherlock, Emo-FilM, Horikawa, 심원목)
- [ ] 6개 Task 구현 (Sex, Age, Story ID, Surprisal, Emotion, Event)
- [ ] Table 1 (Model × Task × Dataset) 완성
- [ ] Capability Report 자동 생성 (Markdown)
- [ ] GitHub 공개 + 문서화

### 9.3 Performance Tiers

| Score Range | Tier | 해석 |
|-------------|------|------|
| ≥ 0.45 | Excellent | SOTA 수준, 임상 적용 가능성 |
| 0.40 - 0.44 | Good | 경쟁력 있음, 연구 활용 적합 |
| 0.30 - 0.39 | Fair | Baseline 이상, 개선 필요 |
| < 0.30 | Developing | 초기 단계, 상당한 개선 필요 |

---

## 10. Key Risks

| 위험 | 영향 | 완화 방안 |
|------|------|----------|
| **데이터 접근성** | 높음 | OpenNeuro 공개 데이터 우선 (Narratives, Sherlock) |
| **Foundation Model 래핑 난이도** | 중간 | Baseline only로 MVP 시작, 점진적 확장 |
| **커뮤니티 채택** | 중간 | 논문 발표 + GitHub 공개 + 튜토리얼 제공 |
| **전처리 표준화 어려움** | 중간 | fMRIPrep 사전 처리된 데이터만 사용 |

---

## 11. Appendix

### A. Dataset Summary

| Dataset | Subjects | Paradigm | Key Task | TR |
|---------|----------|----------|----------|-----|
| Narratives | 345 | Audio stories | Surprisal | 1.5s |
| Sherlock | 16 | Movie | Event boundary | 1.5s |
| Emo-FilM | 30 | Movies | Emotion tracking | 1.3s |
| Horikawa | 5 | Short videos | Emotion classification | 2.0s |
| 심원목 | ~40 | Movie | Recall | TBD |

### B. Model Interface

```python
class beacon.BaseModel(ABC):
    """All models must implement this interface."""

    @abstractmethod
    def encode(self, x: Tensor) -> Tensor:
        """
        Encode fMRI data to representations.

        Args:
            x: (B, T, N_features) fMRI data
        Returns:
            (B, T, D) representations
        """
        pass

    @abstractmethod
    def predict_scalar(self, x: Tensor) -> Tensor:
        """
        Predict scalar target.

        Args:
            x: (B, T, N_features) fMRI data
        Returns:
            (B, C) predictions
        """
        pass

    @abstractmethod
    def predict_timeseries(self, x: Tensor) -> Tensor:
        """
        Predict timeseries target.

        Args:
            x: (B, T, N_features) fMRI data
        Returns:
            (B, T, C) predictions
        """
        pass
```

### C. 용어 정의

| 용어 | 정의 |
|------|------|
| Brain Foundation Model | 대규모 뇌 데이터로 pretrain된 딥러닝 모델 |
| Naturalistic paradigm | 영화, 오디오 등 자연스러운 자극으로 수행하는 실험 |
| ROI | Region of Interest, 뇌 영역 단위 신호 |
| Voxel | 3D 공간의 최소 단위 (2mm³) |
| ISC | Inter-Subject Correlation, 피험자 간 상관 |
| Surprisal | 언어 모델 기반 예측 불확실성 |
| Capability Report | 모델의 인지 기능별 성능 분석 리포트 |

### D. References

- [CASP (Critical Assessment of protein Structure Prediction)](https://predictioncenter.org/)
- [Narratives Dataset (OpenNeuro)](https://openneuro.org/datasets/ds002345)
- [Brain-JEPA](https://github.com/Eric-LRL/Brain-JEPA)
- [SwiFT](https://github.com/Transconnectome/SwiFT)
- [AI4H Benchmark Hub](https://github.com/allison-eunse/ai4h-inspired-fm-benchmark-hub)

---

#beacon #prd #service-overview
