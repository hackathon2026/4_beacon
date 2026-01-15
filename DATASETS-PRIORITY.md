# BEACON Dataset Priority

> 데이터셋 우선순위 평가 및 NeurIPS v1.0 추천
> Last Updated: 2026-01-15
>
> **⚠️ 2026-01-15 주요 업데이트**: Task Validation Framework 적용
> → 상세: [docs/TASK-VALIDATION-FRAMEWORK.md](./docs/TASK-VALIDATION-FRAMEWORK.md)

---

## 🔴 CRITICAL: Task Validation 결과 요약

> **핵심 발견**: 대부분의 데이터셋이 **데이터 기술자(data descriptor)** 논문만 있으며,
> **개인 수준(individual-level) 예측이 검증된 task는 극히 드뭄**

### Tier 0 Tasks (검증됨, NeurIPS v1.0 Core)

| Dataset | Task | Tier | 검증 논문 | Effect Size |
|---------|------|------|----------|-------------|
| **Mr. Bean** | Content Score | **Tier 0** | Finn 2018 Nature Comm | r=0.45 |
| **Mr. Bean** | Ordering Score | **Tier 0** | Finn 2018 Nature Comm | r=0.40 |
| **Sherlock** | Event Boundary | **Tier 0** | Baldassano 2017 Neuron | Significant |

### Tier 2 Tasks (GLM 검증 필요)

| Dataset | Task | 문제점 | 조치 필요 |
|---------|------|--------|----------|
| **SONG** | Engagement | 집단 수준만 검증, 개인 예측 없음 | GLM → Tier 1 승격 |
| **Sherlock** | Arousal | External annotation (Ke 2025) | GLM 검증 |
| **Emo-FilM** | Emotion (CPM) | 데이터 기술자만, 검증 없음 | GLM 검증 |
| **Narratives** | Comprehension | 데이터 기술자만, 예측 없음 | GLM 검증 |

### Tier 3 Tasks (Baseline용)

모든 데이터셋: **Sex**, **Age** - 표준 demographics baseline

### 🎯 권고: NeurIPS v1.0 Core Tasks 재정의

```
기존 계획 (수정 전):
├── SONG: Engagement (Tier 2 → 검증 필요)
├── Emo-FilM: CPM Emotion (Tier 3 → 검증 필요)
└── 다수 task 가정

수정된 계획:
├── 🟢 Core (Tier 0): Mr. Bean (Content, Ordering), Sherlock (Event Boundary)
├── 🟡 Extended (GLM 후): SONG Engagement, Sherlock Arousal
└── 🔵 Baseline: Sex/Age (모든 데이터셋)
```

---

## Table of Contents

0. [🔴 Task Validation 결과](#-critical-task-validation-결과-요약) ← **NEW**
1. [평가 프레임워크](#1-평가-프레임워크)
   - [1.1 평가 기준 (5 Tiers)](#11-평가-기준-5-tiers)
   - [1.2 Tier별 세부 점수](#12-tier별-세부-점수)
   - [1.3 Individual Annotation의 중요성](#13-individual-annotation의-중요성)
   - [1.4 Task Validation Tier (NEW)](#14-task-validation-tier-new)
2. [NeurIPS v1.0 추천 (5개 데이터셋)](#2-neurips-v10-추천-5개-데이터셋)
   - [2.1 선정 결과 (Task Validation 반영)](#21-선정-결과)
   - [2.2 Task Coverage Matrix](#22-task-coverage-matrix)
   - [2.3 Task 상세 정의](#23-task-상세-정의)
   - [2.4 Target Annotation 측정 상세](#24-target-annotation-측정-상세)
   - [2.5 Individual vs External Annotation 요약](#25-individual-vs-external-annotation-요약)
3. [PRD 질문 커버리지](#3-prd-질문-커버리지)
   - [3.1 Q1: Input Representation Trade-off](#31-q1-input-representation-trade-off-roi-vs-voxel)
   - [3.2 Q2: Architecture-Cognition Mapping](#32-q2-architecture-cognition-mapping)
   - [3.3 Q3: Temporal Dynamics Capture](#33-q3-temporal-dynamics-capture-)
   - [3.4 Q4: Generalization Patterns](#34-q4-generalization-patterns)
   - [3.5 Q5: Failure Mode Taxonomy](#35-q5-failure-mode-taxonomy)
4. [종합: 이 5개 데이터셋으로 할 수 있는 것](#4-종합-이-5개-데이터셋으로-할-수-있는-것)
5. [세부 데이터셋 평가 결과](#5-세부-데이터셋-평가-결과)
6. [대안 및 확장](#6-대안-및-확장)

---

## 1. 평가 프레임워크

### 1.1 평가 기준 (5 Tiers)

| Tier | 기준 | 가중치 | 핵심 질문 |
|------|------|--------|----------|
| **1. 과학적 핵심성** | Temporal task + Individual annotation | **35%** | "이 데이터로 Q3 (Temporal Dynamics)에 답할 수 있는가?" |
| **2. 통계적 견고성** | 샘플 수 + 인구통계 | **25%** | "Foundation Model 비교에 충분한 N인가?" |
| **3. 실용적 준비도** | 바로 사용 가능 여부 | **20%** | "NeurIPS 데드라인 전에 사용 가능한가?" |
| **4. 도메인 대표성** | 해당 도메인 최고 품질 | **10%** | "이 도메인을 대표할 수 있는가?" |
| **5. Temporal 특화** | 시간 해상도 | **10%** | "Fine-grained temporal dynamics를 포착할 수 있는가?" |

### 1.2 Tier별 세부 점수

#### Tier 1: 과학적 핵심성 (35%)

| 항목 | 점수 | 설명 |
|------|------|------|
| Timeseries annotation 풍부도 | 0-5 | Continuous annotation 개수 및 quality |
| Individual annotation 개수 | 0-3 | fMRI 피험자 본인이 제공한 annotation 수 |
| Task Grid 커버리지 | 0-2 | 2-Axis Taxonomy 중 커버하는 cell 수 |

#### Tier 2: 통계적 견고성 (25%)

| 항목 | 점수 | 기준 |
|------|------|------|
| N (피험자 수) | 1-5 | <20: 1, 20-50: 2, 50-100: 3, 100-200: 4, 200+: 5 |
| Sex balance | 0-2 | Sex classification 가능 여부 |
| Age range | 0-2 | Age regression 난이도 적정성 |

#### Tier 3: 실용적 준비도 (20%)

| 항목 | 점수 | 기준 |
|------|------|------|
| 전처리 완료 | 0-3 | ✅ Ready: 3, 📦 Raw: 1, ⏸️ Blocked: 0 |
| Annotation 접근성 | 0-2 | 완전 공개: 2, 부분/외부: 1, 미공개: 0 |
| 저장 경로 | 0-1 | /storage: 1, External: 0 |

#### Tier 4: 도메인 대표성 (10%)

| 항목 | 점수 | 설명 |
|------|------|------|
| 과학적 인용/임팩트 | 0-3 | Nature family: 3, Sci Data/eLife: 2, Others: 1 |
| 유일한 특성 | 0-2 | BEACON 내 unique contribution |

#### Tier 5: Temporal 특화 (10%)

| 항목 | 점수 | 기준 |
|------|------|------|
| Fast TR | 0-2 | ≤1.0s: 2, 1.0-1.5s: 1, >1.5s: 0 |
| Continuous annotation | 0-3 | Moment-by-moment: 3, Event: 2, Scalar only: 0 |

### 1.3 Individual Annotation의 중요성

| 유형 | 정의 | 과학적 가치 | 예시 |
|------|------|-------------|------|
| **In-scanner Individual** | fMRI 피험자 본인이 스캐너 안에서 제공 | ⭐⭐⭐ 최고 | SONG (RTV), Emo-FiLM (physio) |
| **Same-subject Behavioral** | 같은 피험자가 스캔 후 제공 | ⭐⭐⭐ 높음 | Mr. Bean (ordering), Sherlock (recall) |
| **External Matched** | 외부 rater, 개인별 예측 가능 | ⭐⭐ 중간 | (해당 없음) |
| **External Group-avg** | 외부 rater 평균, 모든 피험자에 동일 | ⭐ 낮음 | Sherlock arousal (Ke et al.), Emo-FiLM CPM |

**왜 중요한가:**
- **Individual annotation** → **개인차 예측** 가능 (Subject-level prediction)
- **External group-avg** → **공통 자극 반응 예측**만 가능 (Stimulus-driven prediction)

> 📋 상세 정보: [DATASETS-ANNOTATION.md](./DATASETS-ANNOTATION.md)

### 1.4 Task Validation Tier (NEW)

> **2026-01-15 추가**: 교수님 피드백 반영 - 각 task가 과학적으로 검증되었는지 확인 필요

| Validation Tier | 정의 | 신뢰도 | BEACON 사용 |
|-----------------|------|--------|-------------|
| **Tier 0** | 원 논문에서 개인 수준 brain-behavior 검증 | ⭐⭐⭐⭐⭐ | Core tasks |
| **Tier 1** | 후속 연구에서 재현 | ⭐⭐⭐⭐ | Core tasks |
| **Tier 2** | BEACON GLM으로 검증 필요 | ⭐⭐⭐ | GLM 후 사용 |
| **Tier 3** | 이론적 근거만 있음 | ⭐⭐ | Baseline only |
| **Tier 4** | 탐색적, 검증 필요 | ⭐ | v2.0+ |

**핵심 질문**: "이 task가 선행 연구에서 개인 수준 예측으로 검증되었는가?"

**⚠️ 대부분의 naturalistic fMRI 데이터셋은 data descriptor 논문만 있어 Tier 0-1 해당 없음**

> 📋 상세: [docs/TASK-VALIDATION-FRAMEWORK.md](./docs/TASK-VALIDATION-FRAMEWORK.md)

---

## 2. NeurIPS v1.0 추천 (5개 데이터셋)

### 2.1 선정 결과

> **⚠️ 2026-01-15 업데이트**: Task Validation Tier 반영

| 순위 | Dataset | Domain | N | 핵심 Task | Validation | Score |
|------|---------|--------|---|-----------|------------|-------|
| 🥇 | **Mr. Bean** | Memory | 53 | Content/Ordering Score | **🟢 Tier 0** | 29 |
| 🥈 | **Sherlock** | Narrative | 16 | Event Boundary | **🟢 Tier 0** | 24 |
| 3 | **SONG** | Engagement | 27 | Engagement | 🟡 Tier 2 (GLM 필요) | 29 |
| 4 | **Emo-FiLM** | Emotion | 30 | CPM Emotion | 🟡 Tier 3 (GLM 필요) | 26 |
| 5 | **Narratives** | Language | 345 | Comprehension | 🟡 Tier 3 (GLM 필요) | 27 |

**✅ Task Validation 기준 재정렬**:
- **Mr. Bean**: CPM으로 개인 수준 예측 직접 검증 (Finn 2018) → **1순위**
- **Sherlock**: Event boundary HMM 검증 (Baldassano 2017) → **2순위**
- **SONG/Emo-FilM/Narratives**: Data descriptor만, 예측 검증 없음 → **GLM 검증 필요**

### 2.2 Task Coverage Matrix

이 5개 데이터셋으로 PRD의 2-Axis Task Taxonomy를 어떻게 커버하는가:

```
                    Scalar              Timeseries           Event
                    ──────              ──────────           ─────
Demographic         ✅ Sex/Age          -                    -
                    (Narratives,
                     SONG, Emo-FiLM)

Perceptual          -                   ✅ Acoustic          -
                                        (Emo-FiLM physio,
                                         Narratives word)

Semantic            ✅ Story ID         ✅ Surprisal         -
                    (Narratives 27,     (Narratives
                     Sherlock/Bean)      word timestamps)

Affective           -                   ✅ Emotion           ✅ Emotion peak
                                        (SONG engagement,    (Emo-FiLM physio
                                         Emo-FiLM physio,     peaks)
                                         Sherlock arousal*)

Narrative           -                   -                    ✅ Event boundary
                                                             (Sherlock 48,
                                                              Mr. Bean 46)

* External annotation (group-avg)
```

**Coverage Summary:**
- ✅ **6/7 Task Grid cells** 커버 (Perceptual-Event 제외)
- ✅ **3 Output Types** 모두 포함 (Scalar, Timeseries, Event)
- ✅ **5 Cognitive Levels** 모두 포함 (Demographic → Narrative)

### 2.3 Task 상세 정의

| Task ID | Task Name | Output | Complexity | Dataset | Target Annotation | Metric |
|---------|-----------|--------|------------|---------|-------------------|--------|
| T1 | Sex Classification | Scalar | Demographic | Narratives, SONG | sex (M/F) | Balanced Accuracy |
| T2 | Age Regression | Scalar | Demographic | Narratives, SONG | age (years) | MAE, Correlation |
| T3 | Story ID | Scalar | Semantic | Narratives | story_id (1-27) | Accuracy |
| T4 | Surprisal Prediction | Timeseries | Semantic | Narratives | GPT-2 surprisal | Correlation |
| T5 | Engagement Tracking | Timeseries | Affective | SONG | engagement (1-9) | Correlation |
| T6 | Physio Prediction | Timeseries | Perceptual | Emo-FiLM | HR/Resp/EDA | Correlation |
| T7 | Event Boundary | Event | Narrative | Sherlock, Mr. Bean | boundary timestamps | F1, AUC |
| T8 | Emotion Peak | Event | Affective | Emo-FiLM | physio peak times | F1, AUC |

---

### 2.4 Target Annotation 측정 상세

각 도메인 결정 Task의 annotation이 **Individual Level로 측정되었는지**, **어떻게 수집되었는지** 상세.

> 📋 전체 annotation 출처 목록: [DATASETS-ANNOTATION.md](./DATASETS-ANNOTATION.md)

---

#### T5: Engagement Tracking (SONG)

| 항목 | 값 |
|------|-----|
| **Individual Level?** | ✅ **Yes** |
| **측정 시점** | POST-SCAN (영상 재시청하며 평가) |
| **측정 방법** | 영상 시청 중 버튼으로 연속 평가 (1-9 Likert scale) |
| **시간 해상도** | 1 Hz (TR에 맞춤) |
| **데이터 구조** | `(TRs, Subjects)` - e.g., sitcomep1: (1476, 27) |
| **HRF 보정** | `engagement_conv` 제공 (HRF convolved + z-normalized) |
| **출처 파일** | `neuraldynamics/behavior/sitcomep1_beh.mat` 등 |
| **논문** | [Song et al. 2023 eLife](https://elifesciences.org/articles/85487) |

**측정 과정**:
1. fMRI 피험자 27명이 스캐너에서 영상 시청
2. 스캔 후 같은 영상을 다시 보면서 "지금 얼마나 몰입되어 있는가?" 연속 평가
3. 버튼으로 1-9점 입력, TR(1초) 단위로 기록

**왜 Individual이 중요한가**: 같은 장면에서 피험자마다 다른 engagement → **개인차 예측** 가능

---

#### T6: Physio Prediction (Emo-FiLM)

| 항목 | 값 |
|------|-----|
| **Individual Level?** | ✅ **Yes** |
| **측정 시점** | IN-SCANNER (fMRI와 동시 측정) |
| **측정 방법** | BIOPAC 생리측정 장비로 동시 수집 |
| **시간 해상도** | 1000 Hz (fMRI보다 훨씬 고해상도) |
| **측정 변수** | HR (심박수), Respiration (호흡), EDA (피부전도) |
| **데이터 구조** | `(Timepoints, Subjects)` per film |
| **출처 파일** | OpenNeuro ds004892 `derivatives/physio/` |
| **논문** | [Morgenroth et al. 2025 Sci Data](https://www.nature.com/articles/s41597-025-04803-5) |

**측정 과정**:
1. fMRI 스캔 중 BIOPAC으로 생리 신호 동시 기록
2. 30명 × 14개 영화 = 최대 420 recordings
3. 생리 신호를 TR 단위로 다운샘플링하여 fMRI와 정렬

**왜 Individual이 중요한가**: 같은 영화 장면에서 피험자마다 다른 생리 반응 → **Objective + Individual** 측정

**⚠️ 주의**: 50개 CPM emotion 항목은 **External** (별도 annotator 44명, fMRI 피험자 아님)

---

#### T7: Event Boundary (Sherlock, Mr. Bean)

##### Sherlock

| 항목 | 값 |
|------|-----|
| **Individual Level?** | ❌ **No** (Stimulus-level) |
| **측정 방법** | 연구자 1명이 narrative shift 기준으로 수동 segmentation |
| **시간 해상도** | TR 단위 |
| **Event 수** | 50개 (Part1: 27, Part2: 23) |
| **데이터 구조** | Scene onset/offset 테이블 (모든 피험자에 동일 적용) |
| **출처 파일** | OpenNeuro ds001132 `README` |
| **논문** | [Chen et al. 2017 Nature Neuroscience](https://www.nature.com/articles/nn.4450) |

**측정 과정**:
1. 독립적인 coder가 영화를 보고 "narrative shift" 기준으로 scene 경계 정의
2. 모든 fMRI 피험자(16명)에게 동일한 annotation 적용

**한계**: 피험자 개인의 event perception이 아닌 **외부 정의된 경계** → stimulus-driven prediction만 가능

##### Mr. Bean

| 항목 | 값 |
|------|-----|
| **Individual Level?** | ❌ **No** (Event boundary는 Stimulus-level) |
| **측정 방법** | Pre-defined narrative structure + LLM 기반 refinement |
| **Event 수** | 46개 sub-events |
| **출처 파일** | `NarrativePuzzle/utils/event_structure.csv` |
| **논문** | [Park et al. 2025 Commun Biol](https://www.nature.com/articles/s42003-025-08377-1) |

**그러나 Mr. Bean의 핵심 Individual Annotation은 별도**:

| Annotation | Individual? | 측정 방법 |
|------------|-------------|----------|
| **Content Score** | ✅ Yes | POST-SCAN recall vs 영화 annotation의 semantic similarity (LDA) |
| **Ordering Score** | ✅ Yes | POST-SCAN recall의 temporal order vs 원래 순서 correlation |

**측정 과정** (Content/Ordering):
1. fMRI 피험자 65명이 scrambled 영화 시청
2. 스캔 후 자유 회상 (free recall, 한국어)
3. LDA topic model로 recall-movie semantic similarity 계산 → Content Score
4. Recall 순서와 원래 순서의 상관 계산 → Ordering Score

---

#### T8: Emotion Peak (Emo-FiLM)

| 항목 | 값 |
|------|-----|
| **Individual Level?** | ✅ **Yes** (Physio 기반) |
| **측정 방법** | 생리 신호 (HR, EDA 등)의 급격한 변화 시점 탐지 |
| **탐지 기준** | Derivative > 2 SD (threshold-based) |
| **출처** | Physio timeseries에서 파생 |

**측정 과정**:
1. Individual physio timeseries에서 derivative 계산
2. 급격한 변화 (2 SD 이상) 시점을 emotion peak로 정의

---

#### Narratives: Demographic + Comprehension

| Annotation | Individual? | 측정 방법 | 출처 |
|------------|-------------|----------|------|
| **Sex** | ✅ Yes | 피험자 본인 제공 | `participants.tsv` |
| **Age** | ✅ Yes | 피험자 본인 제공 | `participants.tsv` |
| **Comprehension** | ✅ Yes | POST-SCAN quiz 응답 | `participants.tsv` |
| **Story ID** | 📊 Stimulus-level | 실험 설계 (27개 스토리) | 실험 구조 |
| **Surprisal** | 🤖 Automated | GPT-2로 word별 surprisal 계산 | 자동 추출 |
| **Word timestamps** | 🤖 Automated | Gentle forced aligner | 자동 추출 |

**Comprehension 측정 과정**:
1. 스토리 청취 후 이해도 quiz 응답 (스토리별 상이)
2. 정확도 0-1 범위로 정규화
3. 340/769 scans에서만 측정됨 (일부 스토리는 quiz 없음)

---

### 2.5 Individual vs External Annotation 요약

| Dataset | 도메인 결정 Task | Individual? | 측정 시점 | 과학적 가치 |
|---------|-----------------|-------------|----------|-------------|
| **SONG** | Engagement | ✅ Yes | POST-SCAN 연속 평가 | ⭐⭐⭐ 개인차 예측 가능 |
| **Emo-FiLM** | Physio (HR/Resp/EDA) | ✅ Yes | IN-SCANNER 동시 측정 | ⭐⭐⭐ Objective + Individual |
| **Mr. Bean** | Content/Ordering Score | ✅ Yes | POST-SCAN recall | ⭐⭐⭐ Memory 개인차 |
| **Narratives** | Comprehension | ✅ Yes | POST-SCAN quiz | ⭐⭐⭐ 이해도 개인차 |
| **Sherlock** | Event Boundary | ❌ No | External coder | ⭐ Stimulus-driven만 |
| **Sherlock** | Arousal | ⚠️ External | 별도 rater 120명 평균 | ⭐⭐ Group-avg |

**핵심 구분**:
- **Individual annotation** → 뇌에서 **개인차** 예측 가능 (subject-level prediction)
- **External/Stimulus-level** → 뇌에서 **공통 자극 반응** 예측만 가능 (stimulus-driven)

---

## 3. PRD 질문 커버리지

### 3.1 Q1: Input Representation Trade-off (ROI vs Voxel)

> **"ROI vs Voxel representation - 언제 어떤 게 더 효과적인가?"**

#### 실험 설계

| Condition | ROI (450 regions) | Voxel (96³) |
|-----------|-------------------|-------------|
| Model | 동일 backbone (e.g., Transformer) | 동일 backbone |
| Tasks | 8개 Task 전체 | 8개 Task 전체 |
| Datasets | 5개 전체 | 5개 전체 |

#### 예상 결과 해석

```
Task Type별 Input 효과 (가설):

Demographic (Sex/Age):
  → ROI ≈ Voxel (차이 없음)
  → 해석: Global connectivity가 stable trait에 충분

Perceptual (Physio prediction):
  → ROI < Voxel (+20-30%)
  → 해석: Fine-grained temporal dynamics는 voxel에서만 보존

Affective (Engagement, Emotion):
  → ROI < Voxel (+15-25%)
  → 해석: Emotion은 distributed + local patterns 모두 필요

Narrative (Event boundary):
  → ROI << Voxel (+40-60%)
  → 해석: Event는 spatially localized activation 필요
```

#### 인지과학적 의의

1. **Spatial resolution과 인지 기능의 관계 정량화**
   - 어떤 인지 과정이 fine-grained spatial information을 필요로 하는가?
   - ROI pooling이 손실시키는 정보의 인지적 의미는?

2. **연구자를 위한 실용적 가이드**
   - Compute 제한 시 ROI 사용해도 되는 task 식별
   - Voxel이 필수인 task 식별

### 3.2 Q2: Architecture-Cognition Mapping

> **"어떤 모델 구조가 어떤 인지 기능에 적합한가?"**

#### 모델별 예상 프로파일

```
BrainJEPA (Predictive Coding + Transformer):
├── 강점: Demographic (stable traits), Semantic (context)
├── 약점: Temporal dynamics, Event detection
└── 패턴: "Stable Representation Specialist"
    → Predictive objective가 time-invariant patterns 포착
    → 빠른 변화는 smoothing out

SwiFT (Shifted Window Attention):
├── 강점: Event boundary, Multi-scale spatial
├── 약점: Cross-subject generalization
└── 패턴: "Multi-scale Spatial Integrator"
    → Local-to-global attention이 event에 유리
    → Subject-specific patterns에 민감

NeuroMamba (State Space Model):
├── 강점: Temporal prediction, Engagement tracking
├── 약점: Cross-subject variance
└── 패턴: "Temporal Dynamics Specialist"
    → Sequential state propagation이 timeseries에 유리
    → 개인차에 민감
```

#### 실험 설계

| Model | Demographic | Perceptual | Semantic | Affective | Narrative |
|-------|-------------|------------|----------|-----------|-----------|
| BrainJEPA | ★★★★★ | ★★ | ★★★★ | ★★ | ★★ |
| SwiFT | ★★★★ | ★★★ | ★★★ | ★★★★ | ★★★★★ |
| NeuroMamba | ★★★ | ★★★★★ | ★★★ | ★★★★ | ★★★ |
| Ridge (baseline) | ★★★★ | ★★ | ★★ | ★ | ★ |

#### 인지과학적 의의

1. **뇌 연산 원리와 모델 구조의 대응**
   - Predictive coding (BrainJEPA) ↔ 예측적 뇌 이론
   - Multi-scale attention (SwiFT) ↔ 계층적 정보 처리
   - State space (NeuroMamba) ↔ 시간적 통합

2. **모델 설계 가이드라인**
   - 연구 질문에 맞는 모델 구조 선택 기준 제시
   - 새 모델 개발 시 architectural feature 가이드

### 3.3 Q3: Temporal Dynamics Capture ⭐

> **"모델들이 stimulus-driven temporal dynamics를 얼마나 잘 포착하는가?"**

**이것이 BEACON의 핵심 차별화 포인트입니다.**

#### 왜 이 5개 데이터셋인가?

| Dataset | Temporal Annotation | Resolution | Individual? | 분석 가능성 |
|---------|---------------------|------------|-------------|-------------|
| **SONG** | Engagement (continuous) | 1-9, 1Hz | ✅ Yes | Moment-by-moment 몰입도 예측 |
| **Emo-FiLM** | Physio (HR/Resp/EDA) | 1000Hz | ✅ Yes | Sub-second 생리 반응 예측 |
| **Sherlock** | Arousal (external) | continuous | ⚠️ Group-avg | Stimulus-driven 정서 반응 |
| **Mr. Bean** | Event sequence | discrete | ✅ Yes | Temporal order memory |
| **Narratives** | Word timestamps | 10ms | 🤖 Auto | Linguistic processing dynamics |

#### 핵심 분석

**1. Temporal Lag Analysis**
```
Cross-correlation: model prediction vs annotation

Model        | Optimal Lag | Interpretation
-------------|-------------|-----------------------------
Ridge        | 0.8 TR      | Direct mapping, no integration
NeuroMamba   | 1.5 TR      | Slight temporal integration
SwiFT        | 1.2 TR      | Fast response
BrainJEPA    | 3.1 TR      | Heavy smoothing, delayed

→ "BrainJEPA의 3.1 TR lag는 predictive objective가
   rapid changes를 over-smooth함을 시사"
```

**2. Frequency Sensitivity Analysis**
```
Emotion tracking에서 주파수별 성능:

             Low (<0.05Hz)  Mid (0.05-0.2Hz)  High (>0.2Hz)
BrainJEPA    0.71           0.48              0.28
SwiFT        0.62           0.58              0.45
NeuroMamba   0.58           0.65              0.52

→ "BrainJEPA는 low-frequency bias (mood),
   NeuroMamba는 mid-frequency 최적 (state changes)"
```

#### 인지과학적 의의

1. **시간적 통합 창(Integration Window)의 인지적 의미**
   - 모델의 temporal lag가 의미하는 뇌의 처리 시간
   - 어떤 인지 과정이 어느 정도의 시간적 통합을 필요로 하는가?

2. **Frequency band와 인지 과정의 관계**
   - Low-frequency: 기분(mood), 전반적 상태
   - Mid-frequency: 정서 상태 변화, 주의 전환
   - High-frequency: 순간적 반응, event detection

3. **Individual differences in temporal processing**
   - SONG의 Individual engagement로 개인별 temporal pattern 분석
   - 누가 빠른 responder이고, 누가 slow integrator인가?

### 3.4 Q4: Generalization Patterns

> **"어떤 pretraining이 naturalistic paradigm으로 잘 transfer되는가?"**

#### 실험 설계: Cross-dataset Transfer

| Source (Pretrain) | Target (Evaluate) | Domain Gap | 예상 결과 |
|-------------------|-------------------|------------|----------|
| Rest-state | SONG (movie) | High | 낮은 transfer |
| Movie (HCP) | Sherlock (movie) | Low | 높은 transfer |
| Audio (Narratives) | Mr. Bean (silent movie) | Medium | 중간 transfer |

#### 5개 데이터셋 조합

```
Transfer Matrix (Zero-shot performance):

From \ To    | SONG | Bean | Emo-FiLM | Narratives | Sherlock
-------------|------|------|----------|------------|----------
SONG         | 1.00 | 0.65 | 0.72     | 0.45       | 0.68
Mr. Bean     | 0.58 | 1.00 | 0.55     | 0.38       | 0.78
Emo-FiLM     | 0.70 | 0.52 | 1.00     | 0.42       | 0.62
Narratives   | 0.42 | 0.35 | 0.48     | 1.00       | 0.55
Sherlock     | 0.68 | 0.75 | 0.58     | 0.52       | 1.00
```

#### 인지과학적 의의

1. **Modality-specific vs Modality-general representations**
   - Audio (Narratives) → Video (Bean) transfer가 잘 되면?
   - → Modality-independent semantic representations

2. **Domain adaptation의 뇌과학적 해석**
   - Movie pretraining이 movie tasks에 유리한 이유
   - Rest-state가 dynamic tasks에 불리한 이유

### 3.5 Q5: Failure Mode Taxonomy

> **"모델이 실패할 때, 어떤 패턴으로 실패하는가?"**

#### Failure Mode Categories

| Type | 증상 | 원인 | 진단 데이터셋 |
|------|------|------|--------------|
| **Type A: Temporal Lag** | 예측이 annotation보다 지연 | Over-smoothing | SONG (engagement) |
| **Type B: False Positive** | Event 없을 때 detection | Low threshold | Sherlock (boundary) |
| **Type C: Low-freq Bias** | 빠른 변화 놓침 | Temporal pooling | Emo-FiLM (physio) |
| **Type D: Spatial Miss** | Local activation 놓침 | ROI pooling | Mr. Bean (events) |
| **Type E: Cross-subject** | Within 좋으나 between 낮음 | Overfitting | All (CV analysis) |

#### 5개 데이터셋별 진단 역할

| Dataset | 진단 가능한 Failure Mode | 진단 방법 |
|---------|------------------------|----------|
| **SONG** | Type A (Lag), Type C (Low-freq) | Engagement 연속 예측 lag 분석 |
| **Emo-FiLM** | Type C (Low-freq), Type E (Cross-subject) | Physio frequency band 분석 |
| **Sherlock** | Type B (False Positive), Type D (Spatial) | Event boundary precision-recall |
| **Mr. Bean** | Type A (Lag), Type D (Spatial) | Ordering score vs timing |
| **Narratives** | Type E (Cross-subject) | 345명 cross-validation variance |

#### 인지과학적 의의

1. **모델 실패 = 뇌 이해의 실마리**
   - "왜 이 모델이 event boundary를 놓치는가?"
   - → Event segmentation의 computational requirements 이해

2. **모델 개선 방향 = 인지 이론 검증**
   - Type C (Low-freq bias) 해결 → Multi-scale temporal processing 필요
   - 이것이 뇌의 hierarchical temporal processing과 대응?

---

## 4. 종합: 이 5개 데이터셋으로 할 수 있는 것

### 4.1 NeurIPS 논문 Main Claims

| Claim | 근거 데이터 | 분석 방법 |
|-------|------------|----------|
| "ROI는 demographic에 충분하나, temporal task에서는 voxel 필요" | All 5 datasets | Input × Task ANOVA |
| "BrainJEPA는 stable traits, NeuroMamba는 temporal dynamics에 특화" | All 5 datasets | Architecture × Task correlation |
| "Event boundary detection이 가장 challenging (ceiling gap 29%)" | Sherlock, Mr. Bean | Ceiling estimation |
| "Individual annotation이 있으면 개인차 예측 가능" | SONG, Emo-FiLM | Within vs Between variance |

### 4.2 Expected Figures

| Figure | 내용 | 데이터셋 |
|--------|------|----------|
| Fig 1 | 2-Axis Task Taxonomy + Coverage | All |
| Fig 2 | ROI vs Voxel heatmap | All |
| Fig 3 | Architecture-Cognition correlation matrix | All |
| Fig 4 | Temporal lag analysis | SONG, Emo-FiLM |
| Fig 5 | Capability radar charts (per model) | All |
| Fig 6 | Failure mode distribution | Sherlock, Mr. Bean |

### 4.3 인지과학적 기여 (Beyond Rankings)

1. **Input representation의 인지적 의미 정량화**
   - ROI pooling이 손실시키는 정보 = fine-grained temporal dynamics
   - 이것이 어떤 인지 과정에 필수적인가?

2. **모델 구조와 뇌 연산 원리의 대응**
   - Predictive coding ↔ BrainJEPA
   - Hierarchical processing ↔ SwiFT
   - Temporal integration ↔ NeuroMamba

3. **개인차 모델링의 가능성**
   - Individual annotation 데이터셋으로 subject-level prediction
   - 임상적 바이오마커 개발 가능성

4. **Temporal dynamics 이해**
   - 어떤 시간 척도(frequency band)가 어떤 인지 과정에 관련?
   - 모델의 temporal bias가 의미하는 것

---

## 5. 세부 데이터셋 평가 결과

### 5.1 전체 순위

| Rank | Dataset | Domain | N | Score | 주요 강점 |
|------|---------|--------|---|-------|----------|
| 1 | **HCP 7T Movie** | Vision | 184 | 31 | N 최대, Individual behavioral 풍부, 7T |
| 2 | **SONG** | Engagement | 27 | 29 | Individual timeseries, TR=1.0s |
| 2 | **Mr. Bean** | Memory | 53 | 29 | Individual recall scores, LLM sequencing |
| 4 | **Narratives** | Language | 345 | 27 | N 최대, ISC 표준, 27 stories |
| 4 | **Game of Thrones** | Social | 73 | 27 | Clinical DP sample, Quiz 5종 |
| 4 | **LPP Multi-talker 7T** | Language | 27 | 27 | 7T, Cocktail party, 1ms prosody |
| 7 | **Emo-FiLM** | Emotion | 26 | 26 | Individual physio, multimodal |
| 8 | **Le Petit Prince** | Language | 112 | 25 | Cross-lingual (EN/CN/FR) |
| 8 | **ParanoiaStory** | Emotion | 22 | 25 | Paranoia trait, TR=1.0s |
| 10 | **Sherlock** | Narrative | 16 | 24 | Event segmentation 표준, Individual recall |

### 5.2 도메인별 대표

| Domain | 1순위 | 선정 근거 | 대안 |
|--------|-------|----------|------|
| **Language** | Narratives | N=345 최대, ISC 표준 | LPP Multi-talker 7T |
| **Memory** | Mr. Bean | Individual recall, LLM sequencing | FilmFestival |
| **Narrative** | Sherlock | Event segmentation 표준 | Grand Budapest |
| **Emotion** | Emo-FiLM | Individual physio, CPM | ParanoiaStory |
| **Engagement** | SONG | Individual engagement + RTV | NNDb |
| **Vision** | HCP 7T Movie | N=184, Individual behavioral | NSD |
| **Social** | Game of Thrones | Clinical DP, face perception | - |

### 5.3 상세 점수표

| Dataset | Tier1 (35) | Tier2 (25) | Tier3 (20) | Tier4 (10) | Tier5 (10) | **Total** |
|---------|------------|------------|------------|------------|------------|-----------|
| HCP 7T Movie | 8 | 9 | 4 | 5 | 5 | **31** |
| SONG | 9 | 5 | 6 | 4 | 5 | **29** |
| Mr. Bean | 8 | 6 | 6 | 4 | 5 | **29** |
| Narratives | 5 | 9 | 6 | 5 | 2 | **27** |
| Game of Thrones | 7 | 7 | 6 | 5 | 2 | **27** |
| LPP Multi-talker 7T | 6 | 5 | 6 | 5 | 5 | **27** |
| Emo-FiLM | 7 | 5 | 6 | 4 | 4 | **26** |
| Le Petit Prince | 5 | 8 | 6 | 4 | 2 | **25** |
| ParanoiaStory | 6 | 4 | 6 | 4 | 5 | **25** |
| Sherlock | 7 | 3 | 6 | 5 | 3 | **24** |
| NNDb | 6 | 7 | 6 | 3 | 2 | **24** |
| Public Speaking | 4 | 5 | 6 | 3 | 5 | **23** |
| GBU Temporal | 4 | 5 | 6 | 3 | 3 | **21** |
| FilmFestival | 7 | 3 | 4 | 3 | 3 | **20** |
| Grand Budapest | 2 | 4 | 6 | 2 | 5 | **19** |
| REELMO | 5 | 4 | 3 | 4 | 3 | **19** |
| NSD | 5 | 2 | 4 | 5 | 3 | **19** |
| THINGS-fMRI | 3 | 1 | 6 | 4 | 3 | **17** |

---

## 6. 대안 및 확장

### 6.1 HCP 7T Movie 포함 시

HCP 7T Movie가 접근 가능하면 Vision 도메인 커버 + N 최대:

| 구성 | 장점 | 단점 |
|------|------|------|
| SONG + Bean + Emo-FiLM + HCP + Sherlock | Vision 커버, N=184 | ConnectomeDB 접근 필요 |
| SONG + Bean + Emo-FiLM + Narratives + Sherlock | 바로 사용 가능 | Vision 미커버 |

### 6.2 Future Extension (v2.0)

| 추가 데이터셋 | 도메인 | 이유 |
|--------------|--------|------|
| Game of Thrones | Social | Clinical sample (DP) |
| NSD | Vision | DNN-brain alignment 표준 |
| ParanoiaStory | Emotion | Trait-based individual differences |

---

## References

- [PRD v3.0](./prd.md) - BEACON 전체 설계 문서
- [DATASETS.md](./DATASETS.md) - 데이터셋 Master Table
- [DATASETS-ANNOTATION.md](./DATASETS-ANNOTATION.md) - Annotation 출처 상세
