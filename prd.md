# BEACON: Product Requirements Document

> **BEACON**: Benchmark for Ecological Assessment of Cognitive/Neural function
> 버전: 3.1
> 최종 수정: 2026-01-15
> 상태: Major Revision
> 운영 모드: **랩 내부 연구용** (CLI 기반, 서버 없음)
>
> **Related Docs**:
> - [Task Validation Framework](docs/TASK-VALIDATION-FRAMEWORK.md) - Task 선택 기준
> - [Naturalistic Neuroscience Guide](docs/literature/NATURALISTIC-NEUROSCIENCE-GUIDE.md) - 문헌 근거

---

## Executive Summary

### 한 줄 요약

> **"Brain Foundation Model의 능력을 이해하기 위한 Insight-Driven 벤치마크"**

### 핵심 가치 제안

BEACON은 Brain Foundation Model을 단순히 **순위 매기는** 벤치마크가 아닙니다.
**"언제, 왜 특정 모델이 특정 task에서 성공하거나 실패하는가"**에 답하는 **과학적 분석 프레임워크**입니다.

**기존 벤치마크의 한계:**
```
❌ "Model A: 0.85, Model B: 0.82, Model C: 0.79"
   → So what? 순위 말고 뭘 배웠나?
```

**BEACON이 제공하는 것:**
```
✅ "ROI input은 demographic tasks에서 voxel과 동등하나,
    perceptual tasks에서는 24% 낮다. 이는 fine-grained
    temporal dynamics가 voxel representation에서만
    보존되기 때문이다."
```

### 3대 Scientific Contribution

| # | Contribution | 설명 |
|---|-------------|------|
| 1 | **2-Axis Task Taxonomy** | Output Type × Cognitive Complexity로 task 체계화 |
| 2 | **Input Trade-off Analysis** | ROI vs Voxel의 task-dependent 효과 정량화 |
| 3 | **Architecture-Cognition Mapping** | 모델 구조와 인지 기능 간 관계 규명 |

### NeurIPS D&B Framing

> "Beyond ranking models, BEACON provides systematic analysis of **when and why** different architectural choices succeed or fail across cognitive tasks."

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

### 1.2 문제점 (7가지)

| # | 문제 | 현재 상황 | 영향 |
|---|------|-----------|------|
| 1 | **비교 불가능** | Brain-JEPA: "UKB에서 SOTA", SwiFT: "HCP에서 SOTA" | 누가 진짜 잘 되는지 모름 |
| 2 | **Task 정의 부재** | "이 모델이 무엇을 할 수 있는가" 불명확 | 모델 선택 기준 없음 |
| 3 | **Temporal 평가 없음** | 대부분 Scalar task만 (age, sex) | Naturalistic의 핵심인 temporal dynamics 평가 불가 |
| 4 | **Input 가이드 없음** | ROI vs Voxel 언제 쓰는지 모름 | 비효율적 연구 |
| 5 | **Architecture 이해 부족** | 어떤 구조가 어떤 기능에 적합한지 모름 | 맹목적 모델 선택 |
| 6 | **재현성 위기** | 각 논문마다 다른 전처리 | 결과 재현 어려움 |
| **7** | **⭐ Naturalistic 고유 가치 미활용** | Sex/Age (temporal mean)만 평가 | Rest에서도 가능한 task → naturalistic 의미 없음 |

### 1.2.1 ⭐ 핵심 문제: Naturalistic의 고유 가치

> **문헌 근거**: [Naturalistic Neuroscience Guide - Part 0](docs/literature/NATURALISTIC-NEUROSCIENCE-GUIDE.md#part-0-naturalistic의-고유-가치-positive-case)

**Naturalistic fMRI가 Resting-state보다 나은 점** ([Finn & Bandettini 2021](https://doi.org/10.1016/j.neuroimage.2021.117963)):
- Movie FC가 Rest FC보다 cognition/emotion 예측 더 잘함
- 이유: **Temporal dynamics**, **stimulus-locked processing**

**문제**: 현재 대부분의 벤치마크는 Sex/Age prediction (temporal mean) 위주
- Temporal mean = 시간 정보 버림 = Rest에서도 동등하게 가능
- → **Naturalistic paradigm의 고유 가치를 활용하지 않음**

**BEACON의 차별화**:
- **Naturalistic-Specific tasks** 우선: Event boundary, Arousal tracking, Memory encoding 등
- **Naturalistic-Neutral tasks** (Sex/Age)는 baseline으로만 사용

### 1.3 기존 벤치마크의 한계

| 벤치마크 | 제공하는 것 | 제공하지 않는 것 |
|---------|-----------|----------------|
| AI4H Hub | Healthcare 전반 순위표 | Temporal tasks, Input 분석 |
| BrainScore | Visual cortex 모델 평가 | Naturalistic paradigm |
| 각 논문들 | 자체 기준 비교 | 통일된 기준, 체계적 분석 |

### 1.4 해결하지 않으면? (So What?)

- Brain Foundation Model 연구가 **실제로 진보하는지 알 수 없음**
- 연구자들이 **불필요한 중복 작업**에 시간 낭비
- **"왜 이 모델이 이 task에서 실패하는가"**에 답할 수 없음
- 필드 전체의 **과학적 이해 정체**

---

## 2. Target Users

### 2.1 Primary Users

#### Persona 1: Foundation Model 개발자 (진수)

| 항목 | 내용 |
|------|------|
| 배경 | CS PhD, 새로운 Brain Foundation Model 개발 |
| 목표 | 내 모델의 강점/약점을 체계적으로 이해하고 싶음 |
| 페인포인트 | 순위표만 봐서는 왜 특정 task에서 낮은지 모름 |
| BEACON 가치 | Failure mode 분석 + 개선 방향 제시 |

#### Persona 2: Naturalistic Neuroscience 연구자 (민지)

| 항목 | 내용 |
|------|------|
| 배경 | 인지신경과학 PhD, Movie fMRI 분석 |
| 목표 | 내 연구 질문에 맞는 모델을 선택하고 싶음 |
| 페인포인트 | ROI vs Voxel, 어떤 모델 써야 하는지 기준 없음 |
| BEACON 가치 | Task-specific 추천 + Input 가이드 |

#### Persona 3: AI 연구자 - 뇌 데이터 입문 (현우)

| 항목 | 내용 |
|------|------|
| 배경 | AI PhD, fMRI 데이터에 새 아키텍처 적용하고 싶음 |
| 목표 | 어떤 architectural choice가 왜 효과적인지 알고 싶음 |
| 페인포인트 | 뇌 데이터 특성과 모델 구조 간 관계 이해 부족 |
| BEACON 가치 | Architecture-Cognition mapping + 설계 가이드 |

### 2.2 Secondary Users

- **임상 연구자**: Naturalistic fMRI로 biomarker 개발
- **학생/교육**: fMRI + 딥러닝 학습하는 대학원생

### 2.3 Non-Users (누구를 위한 게 아닌가)

- Task-based fMRI만 사용하는 연구자
- 단일 모달리티 (EEG only, fNIRS only) 연구자
- 순위표만 원하는 사용자 (→ 기존 벤치마크 이용)

---

## 3. Core Scientific Questions

> **BEACON의 핵심 차별화**: 단순 순위가 아닌 **과학적 질문에 대한 정량적 답변**

### 3.1 Q1: Input Representation Trade-off

#### 질문
> **"ROI vs Voxel representation - 언제 어떤 게 더 효과적인가?"**

#### 배경
- **ROI (Region of Interest)**: Schaefer 400 + Tian 50 = 450 regions
  - 장점: Compact, noise 감소, anatomically informed
  - 단점: Spatial information 손실, fine-grained dynamics 제거

- **Voxel**: 96 × 96 × 96 resolution
  - 장점: Full spatial information, local activation patterns 보존
  - 단점: High-dimensional, noisy, computationally expensive

#### BEACON 분석 방법

```
1. Controlled Comparison
   - 동일 backbone architecture
   - ROI input vs Voxel input
   - 모든 task에서 성능 비교

2. Statistical Analysis
   - 2-way ANOVA: Input Type × Task Type
   - Post-hoc: Bonferroni correction
   - Effect size: Cohen's d

3. Visualization
   - Heatmap: Input × Task performance matrix
   - Interaction plot: Task complexity vs Input advantage
```

#### 예상 Insight

| Task Type | ROI | Voxel | Gap | Statistical | Interpretation |
|-----------|-----|-------|-----|-------------|----------------|
| Demographic | 0.85 | 0.86 | +1% | n.s. | Global connectivity suffices for stable traits |
| Perceptual | 0.42 | 0.52 | +24% | p<0.01 | Fine-grained temporal dynamics require voxel |
| Semantic | 0.48 | 0.53 | +10% | p<0.05 | Mixed: some semantic info in global, some local |
| Affective | 0.38 | 0.48 | +26% | p<0.01 | Emotion involves distributed + local patterns |
| Event | 0.35 | 0.55 | +57% | p<0.001 | Event boundaries are spatially localized |

#### Actionable Output

```yaml
# beacon recommend output
recommendation:
  task: emotion_tracking
  preferred_input: voxel
  confidence: high
  reason: "Affective tasks show 26% improvement with voxel (p<0.01)"
  alternative: "If compute-limited, ROI acceptable with ~0.10 performance drop"
```

---

### 3.2 Q2: Architecture-Cognition Mapping

#### 질문
> **"어떤 모델 구조가 어떤 인지 기능에 적합한가?"**

#### 배경: 현재 모델들의 구조적 특성

| Model | Architecture | Key Mechanism | Hypothesized Strength |
|-------|-------------|---------------|----------------------|
| **BrainJEPA** | JEPA + Transformer | Predictive coding, global context | Stable representations |
| **SwiFT** | Swin Transformer | Shifted window attention | Multi-scale spatial integration |
| **NeuroMamba** | State Space Model | Sequential state propagation | Temporal dynamics |

#### BEACON 분석 방법

```
1. Architecture Feature Matrix 구축
   features:
     - has_attention: boolean
     - attention_type: [global, local, shifted_window]
     - sequential_processing: boolean
     - predictive_objective: boolean
     - spatial_hierarchy: boolean
     - input_type: [roi, voxel]

2. Feature-Performance Regression
   - Multiple regression: features → task performance
   - Feature importance ranking
   - Interaction effects

3. Cognitive Function Profiling
   - 각 모델의 cognitive capability radar chart
   - Strength/Weakness pattern identification
```

#### 예상 Insight

**Feature-Cognition Correlations:**

| Architectural Feature | Demographic | Perceptual | Semantic | Affective | Narrative |
|----------------------|-------------|------------|----------|-----------|-----------|
| Global Attention | 0.72** | 0.31 | 0.65** | 0.45* | 0.58* |
| Local Attention | 0.28 | 0.68** | 0.42 | 0.52* | 0.71** |
| Sequential Processing | 0.35 | 0.75** | 0.48* | 0.62** | 0.55* |
| Predictive Objective | 0.78** | 0.38 | 0.72** | 0.41 | 0.45 |
| Spatial Hierarchy | 0.42 | 0.71** | 0.55* | 0.68** | 0.82** |

*p<0.05, **p<0.01

**Model-Specific Profiles:**

```
BrainJEPA Profile:
├── Strength: Demographic (0.89), Semantic (0.72)
├── Weakness: Event detection (0.38), Fine temporal (0.42)
└── Pattern: "Stable trait specialist"
    Interpretation: Predictive coding captures time-invariant patterns
                   but smooths over rapid temporal changes

SwiFT Profile:
├── Strength: Event (0.68), Affective (0.62)
├── Weakness: Demographic (0.82 - not weakness, but not best)
└── Pattern: "Multi-scale integrator"
    Interpretation: Shifted window attention captures local-to-global
                   spatial patterns important for events

NeuroMamba Profile:
├── Strength: Perceptual (0.71), Temporal prediction (0.75)
├── Weakness: Cross-subject (higher variance)
└── Pattern: "Temporal dynamics specialist"
    Interpretation: SSM excels at sequential state tracking
                   but sensitive to individual differences
```

#### Actionable Output

```yaml
# beacon architecture-guide output
guide:
  research_question: "Track moment-to-moment emotion changes"
  recommended_architectures:
    - name: NeuroMamba
      reason: "Sequential processing captures temporal dynamics"
      expected_performance: 0.62-0.68
    - name: SwiFT
      reason: "Multi-scale attention captures distributed emotion networks"
      expected_performance: 0.58-0.64
  not_recommended:
    - name: BrainJEPA
      reason: "Predictive objective smooths rapid changes"
      expected_gap: "-15% vs NeuroMamba"
```

---

### 3.3 Q3: Temporal Dynamics Capture

#### 질문
> **"모델들이 stimulus-driven temporal dynamics를 얼마나 잘 포착하는가?"**

#### 배경

Naturalistic paradigm의 핵심은 **시간에 따른 뇌 반응 변화**입니다.
- 영화의 감정 곡선
- 언어의 surprisal 변화
- Event boundaries

기존 벤치마크는 이를 평가하지 않습니다 (scalar only).

#### BEACON 분석 방법

```
1. Temporal Lag Analysis
   - Cross-correlation: prediction vs annotation
   - Optimal lag 찾기 (TR 단위)
   - Lag distribution across subjects/tasks

2. Frequency Sensitivity Analysis
   - Annotation을 frequency band로 분해
   - 모델이 어떤 frequency를 잘 포착하는가?
   - Low-frequency bias 측정

3. Temporal Resolution Test
   - Annotation을 다양한 resolution으로 downsample
   - 성능 degradation curve
   - Critical temporal resolution 식별
```

#### 예상 Insight

**Temporal Lag Analysis:**

| Model | Optimal Lag | Lag Std | Interpretation |
|-------|-------------|---------|----------------|
| SwiFT | 1.2 TR | 0.3 | Fast responder, captures immediate changes |
| NeuroMamba | 1.5 TR | 0.4 | Slight integration window |
| BrainJEPA | 3.1 TR | 0.8 | Smoothed representation, delayed response |
| Ridge Baseline | 0.8 TR | 0.2 | Direct mapping, no temporal integration |

**Frequency Sensitivity:**

```
Frequency Band Analysis (emotion tracking):

           Low (<0.05Hz)  Mid (0.05-0.2Hz)  High (>0.2Hz)
SwiFT         0.62            0.58             0.45
NeuroMamba    0.58            0.65             0.52
BrainJEPA     0.71            0.48             0.28
Ridge         0.52            0.55             0.48

Insight: "BrainJEPA shows strong low-frequency bias (r=0.71 vs 0.28)
         NeuroMamba best captures mid-frequency fluctuations
         All models struggle with high-frequency (>0.2Hz) changes"
```

#### Actionable Output

```yaml
# beacon temporal-analysis output
analysis:
  model: brain_jepa
  task: emotion_tracking
  findings:
    - "Optimal prediction lag: 3.1 TR (4.65 seconds)"
    - "Strong low-frequency bias: captures mood, misses rapid changes"
    - "High-frequency correlation: 0.28 (vs 0.52 for NeuroMamba)"
  recommendation: |
    BrainJEPA is suitable for tracking slow emotional states (mood)
    but not recommended for rapid affective changes.
    Consider NeuroMamba or SwiFT for fine-grained temporal analysis.
```

---

### 3.4 Q4: Generalization Patterns

#### 질문
> **"어떤 pretraining이 naturalistic paradigm으로 잘 transfer되는가?"**

#### 배경

Foundation model들은 다양한 데이터로 pretrain됩니다:
- **Rest-state**: Intrinsic connectivity patterns
- **Task-based**: Stimulus-response mappings
- **Naturalistic (movie)**: Ecological, temporal patterns

어떤 pretraining이 downstream naturalistic tasks에 유리한가?

#### BEACON 분석 방법

```
1. Transfer Matrix 구축
   - Source: Pretraining type (rest, task, movie)
   - Target: BEACON tasks
   - Measure: Zero-shot / Few-shot / Full fine-tune 성능

2. Domain Gap Analysis
   - Source-target similarity metrics
   - Performance vs similarity correlation

3. Few-shot Learning Curves
   - N samples → performance curve
   - Sample efficiency comparison
```

#### 예상 Insight

**Transfer Performance Matrix:**

| Pretraining | → Demographic | → Perceptual | → Semantic | → Affective | → Event |
|-------------|---------------|--------------|------------|-------------|---------|
| Rest-state | 0.85 | 0.42 | 0.55 | 0.38 | 0.32 |
| Task-based | 0.82 | 0.48 | 0.58 | 0.45 | 0.42 |
| Movie | 0.83 | 0.58 | 0.62 | 0.55 | 0.58 |

**Key Insight:**
```
"Movie pretraining shows +16% average improvement over rest-state
 for temporal tasks (perceptual, affective, event).

 Rest-state pretraining is sufficient for demographic tasks
 but creates a 'temporal dynamics gap' for naturalistic analysis.

 Recommendation: For naturalistic neuroscience applications,
 prefer models pretrained on movie/story data when available."
```

---

### 3.5 Q5: Failure Mode Taxonomy

#### 질문
> **"모델이 실패할 때, 어떤 패턴으로 실패하는가?"**

#### 배경

모델 개선을 위해서는 **왜 실패하는지** 이해해야 합니다.
단순히 "성능이 낮다"가 아닌 "어떤 유형의 실패인가"를 분류합니다.

#### BEACON Failure Mode Categories

```
Type A: Temporal Lag Failure
- 증상: Prediction이 annotation보다 지연됨
- 원인: Over-smoothing, 긴 integration window
- 해결: Shorter context, causal attention

Type B: False Positive Failure
- 증상: 실제 event 없을 때 event 예측
- 원인: Low threshold, noise sensitivity
- 해결: Calibration, threshold tuning

Type C: Low-Frequency Bias
- 증상: Slow changes만 포착, rapid changes 무시
- 원인: Temporal pooling, predictive objective
- 해결: Multi-scale temporal processing

Type D: Spatial Localization Failure
- 증상: Distributed patterns 포착, local 놓침
- 원인: ROI pooling, global attention only
- 해결: Voxel input, local attention

Type E: Cross-Subject Generalization Failure
- 증상: Within-subject 좋으나 cross-subject 낮음
- 원인: Subject-specific patterns overfitting
- 해결: Subject normalization, contrastive learning
```

#### BEACON 분석 방법

```
1. Error Pattern Classification
   - 각 prediction error를 failure type으로 분류
   - Type별 비율 계산
   - Model × Failure Type matrix

2. Diagnostic Tests
   - Type A: Lag correlation test
   - Type B: Precision-recall curve
   - Type C: Frequency band analysis
   - Type D: ROI-level vs Voxel-level comparison
   - Type E: Within vs Between subject variance ratio

3. Remediation Suggestions
   - Failure type → Suggested architectural fix
   - Priority based on prevalence
```

#### 예상 Insight

**Model Failure Profiles:**

| Model | Type A | Type B | Type C | Type D | Type E |
|-------|--------|--------|--------|--------|--------|
| BrainJEPA | 35% | 10% | 40% | 12% | 3% |
| SwiFT | 15% | 25% | 20% | 5% | 35% |
| NeuroMamba | 20% | 20% | 15% | 8% | 37% |

**Actionable Recommendations:**

```yaml
# beacon failure-analysis output for BrainJEPA
model: brain_jepa
task: event_boundary
overall_performance: 0.38 (below median)

failure_breakdown:
  type_c_low_frequency_bias: 40%
  type_a_temporal_lag: 35%
  type_d_spatial_localization: 12%
  type_b_false_positive: 10%
  type_e_cross_subject: 3%

primary_issue: "Low-frequency bias (40%)"
diagnosis: |
  BrainJEPA's predictive objective encourages learning slow-varying
  representations. Event boundaries are rapid transitions that
  get smoothed out in the learned representation.

suggested_improvements:
  - priority: 1
    action: "Add multi-scale temporal processing"
    expected_gain: "+8-12%"
  - priority: 2
    action: "Use voxel input for local activation"
    expected_gain: "+5-8%"
  - priority: 3
    action: "Fine-tune with shorter context windows"
    expected_gain: "+3-5%"
```

---

## 4. Systematic Analysis Framework

> **BEACON은 Leaderboard를 넘어 분석 프레임워크를 제공합니다**

### 4.1 Noise Ceiling Estimation

#### 목적
각 task의 **이론적 성능 상한선**을 추정하여 모델 성능을 정규화합니다.

#### 방법: ISC-based Ceiling

```
Inter-Subject Correlation (ISC):
- 동일 stimulus를 본 피험자들 간 뇌 반응 상관
- ISC가 높으면 → stimulus-driven signal 많음 → ceiling 높음
- ISC가 낮으면 → individual noise 많음 → ceiling 낮음

Ceiling Estimation:
ceiling = sqrt(mean(ISC_pairwise))

Normalized Performance:
normalized_score = raw_score / ceiling
```

#### Task별 Ceiling

| Task | Raw Best | ISC Ceiling | Normalized | Remaining Gap |
|------|----------|-------------|------------|---------------|
| Sex Classification | 0.89 | 0.95 | 94% | 6% |
| Emotion Tracking | 0.55 | 0.68 | 81% | 19% |
| Surprisal Prediction | 0.52 | 0.72 | 72% | 28% |
| Event Boundary | 0.58 | 0.82 | 71% | 29% |

**Insight**: "Event boundary detection has 29% room for improvement,
suggesting this is a high-value target for model development."

### 4.2 Task Difficulty Calibration

#### 목적
Task 간 난이도를 표준화하여 **cross-task 비교**를 가능하게 합니다.

#### 방법: 3-Point Calibration

```
For each task:
1. Chance Level: Random baseline performance
2. Linear Baseline: Ridge regression performance
3. Foundation Best: Best foundation model performance

Difficulty Score = (Linear - Chance) / (Best - Chance)
- Low difficulty: Linear ≈ Best (simple linear suffices)
- High difficulty: Linear << Best (requires complex modeling)
```

#### Task Difficulty Ranking

| Task | Chance | Ridge | Best FM | Difficulty | Category |
|------|--------|-------|---------|------------|----------|
| Sex | 0.50 | 0.82 | 0.89 | 0.82 | Easy |
| Age | 0.00* | 0.71 | 0.78 | 0.91 | Easy |
| Story ID | 0.14 | 0.45 | 0.72 | 0.53 | Medium |
| Surprisal | 0.00* | 0.35 | 0.52 | 0.67 | Medium |
| Emotion | 0.00* | 0.28 | 0.55 | 0.51 | Hard |
| Event | 0.10 | 0.25 | 0.58 | 0.31 | Hard |

*Correlation tasks: chance = 0

**Insight**: "Event detection has lowest difficulty score (0.31),
meaning foundation models provide largest improvement over linear baseline.
This suggests event detection requires complex temporal-spatial integration."

### 4.3 Capability Profile Generation

#### 목적
각 모델의 **cognitive capability radar chart**를 자동 생성합니다.

#### Profile Components

```yaml
capability_profile:
  model: brain_jepa

  # Performance by cognitive complexity
  cognitive_axis:
    demographic: 0.89  # Strong
    perceptual: 0.48   # Moderate
    semantic: 0.72     # Strong
    affective: 0.42    # Weak
    narrative: 0.38    # Weak

  # Performance by output type
  output_axis:
    scalar: 0.85       # Strong
    timeseries: 0.45   # Weak
    event: 0.38        # Weak

  # Derived insights
  pattern: "Static Trait Specialist"
  strength: ["demographic", "semantic", "scalar"]
  weakness: ["affective", "narrative", "temporal"]

  interpretation: |
    BrainJEPA excels at capturing stable, time-invariant patterns
    (demographic traits, semantic categories) but struggles with
    dynamic, moment-to-moment changes. This is consistent with
    its predictive coding objective that encourages smooth representations.
```

#### Visualization

```
                    Demographic
                        ★★★★★
                       /      \
             Scalar ★★★★★      ★★★★ Semantic
                    |            |
                    |   Brain    |
                    |   JEPA     |
                    |            |
          Timeseries ★★        ★★ Affective
                       \      /
                        ★★
                      Narrative

Legend: ★★★★★ = 0.8+, ★★★★ = 0.6-0.8, ★★★ = 0.4-0.6, ★★ = 0.2-0.4, ★ = <0.2
```

### 4.4 Recommendation Engine

#### 목적
연구자의 요구사항에 맞는 **최적 모델/설정**을 자동 추천합니다.

#### Input Parameters

```bash
beacon recommend \
    --task "emotion tracking" \
    --temporal-resolution "high" \
    --data-size "small" \
    --compute-budget "medium"
```

#### Recommendation Logic

```python
def recommend(task, temporal_resolution, data_size, compute_budget):
    candidates = all_models

    # Filter by task performance
    candidates = filter_by_task_performance(candidates, task, threshold=0.5)

    # Weight by temporal resolution requirement
    if temporal_resolution == "high":
        candidates = weight_by_temporal_sensitivity(candidates)

    # Consider data efficiency
    if data_size == "small":
        candidates = weight_by_few_shot_performance(candidates)

    # Consider compute
    if compute_budget == "low":
        candidates = filter_by_compute(candidates, max_params=10M)

    return rank_and_explain(candidates)
```

#### Output Example

```yaml
# beacon recommend output
query:
  task: emotion_tracking
  temporal_resolution: high
  data_size: small (N<50)
  compute_budget: medium

recommendations:
  - rank: 1
    model: neuromamba
    config:
      input: voxel
      pretrained: true
      fine_tune_epochs: 30
    expected_performance: 0.52-0.58
    reasoning:
      - "Best temporal sensitivity among foundation models"
      - "Good few-shot performance (small data friendly)"
      - "Medium compute requirement fits budget"

  - rank: 2
    model: swift
    config:
      input: voxel
      pretrained: true
    expected_performance: 0.48-0.55
    reasoning:
      - "Strong multi-scale integration"
      - "Slightly lower temporal sensitivity than NeuroMamba"

  - rank: 3
    model: pca_ridge
    config:
      n_components: 50
    expected_performance: 0.28-0.35
    reasoning:
      - "Baseline option if foundation models unavailable"
      - "Fast, interpretable, but limited temporal modeling"

not_recommended:
  - model: brain_jepa
    reason: "High temporal lag (3+ TR) unsuitable for high-resolution emotion tracking"
```

### 4.5 Gap Analysis

#### 목적
각 task에서 **현재 성능과 ceiling 사이의 gap**을 분석하고 개선 방향을 제시합니다.

#### Analysis Components

```yaml
gap_analysis:
  task: event_boundary

  performance_ladder:
    chance: 0.10
    ridge_baseline: 0.25
    best_foundation: 0.58
    isc_ceiling: 0.82
    human_ceiling: 0.91

  gaps:
    baseline_to_foundation: 0.33  # FM contribution
    foundation_to_ceiling: 0.24   # Room for improvement
    ceiling_to_human: 0.09        # Theoretical maximum gap

  gap_decomposition:
    temporal_resolution: 35%  # Model can't capture fast changes
    spatial_localization: 30% # Misses local activation patterns
    cross_subject: 20%        # Generalization issues
    annotation_noise: 15%     # Inherent task ambiguity

  prioritized_improvements:
    - area: temporal_resolution
      potential_gain: 0.08-0.12
      suggested_approach: "Multi-scale temporal attention"

    - area: spatial_localization
      potential_gain: 0.06-0.09
      suggested_approach: "Voxel-level processing with local attention"
```

---

## 5. Solution Architecture

### 5.1 System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                         BEACON System                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────┐   ┌─────────────┐   ┌─────────────┐               │
│  │  Datasets   │   │    Tasks    │   │   Models    │               │
│  │ ─────────── │   │ ─────────── │   │ ─────────── │               │
│  │ Narratives  │   │ Scalar      │   │ Brain-JEPA  │               │
│  │ Sherlock    │   │ Timeseries  │   │ SwiFT       │               │
│  │ Emo-FilM    │   │ Event       │   │ NeuroMamba  │               │
│  └─────────────┘   └─────────────┘   └─────────────┘               │
│         │                 │                 │                       │
│         └────────────────┬┴─────────────────┘                       │
│                          │                                          │
│                          ▼                                          │
│              ┌─────────────────────┐                               │
│              │  Evaluation Engine  │                               │
│              └──────────┬──────────┘                               │
│                         │                                          │
│         ┌───────────────┼───────────────┐                          │
│         │               │               │                          │
│         ▼               ▼               ▼                          │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐                  │
│  │ Leaderboard │ │  Analysis   │ │  Insights   │                  │
│  │ ─────────── │ │ ─────────── │ │ ─────────── │                  │
│  │ • Rankings  │ │ • Ceiling   │ │ • Profiles  │                  │
│  │ • Metrics   │ │ • Failure   │ │ • Recommend │                  │
│  │             │ │ • Trade-off │ │ • Gap       │                  │
│  └─────────────┘ └─────────────┘ └─────────────┘                  │
│        │               │               │                          │
│        └───────────────┴───────────────┘                          │
│                        │                                          │
│                        ▼                                          │
│              ┌─────────────────────┐                               │
│              │   Output Artifacts  │                               │
│              │ ─────────────────── │                               │
│              │ • eval.yaml         │                               │
│              │ • capability.md     │                               │
│              │ • analysis.md       │                               │
│              │ • figures/          │                               │
│              └─────────────────────┘                               │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### 5.2 2-Axis Task Taxonomy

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

### 5.3 패키지 구조 (Updated)

```
beacon/
├── __init__.py
├── __main__.py
├── cli.py
│
├── core/
│   ├── config.py
│   └── registry.py
│
├── datasets/
│   ├── base.py
│   ├── narratives.py
│   ├── sherlock.py
│   └── emofilm.py
│
├── tasks/
│   ├── base.py
│   ├── scalar.py
│   ├── timeseries.py
│   └── event.py
│
├── models/
│   ├── base.py
│   ├── baselines/
│   │   └── pca_ridge.py
│   └── foundation/
│       ├── brain_jepa.py
│       ├── swift.py
│       └── neuromamba.py
│
├── evaluation/
│   ├── metrics.py
│   ├── results.py
│   └── report.py
│
├── analysis/                    # NEW: Analysis Framework
│   ├── __init__.py
│   ├── ceiling.py               # ISC-based ceiling estimation
│   ├── difficulty.py            # Task difficulty calibration
│   ├── input_comparison.py      # ROI vs Voxel analysis
│   ├── architecture.py          # Architecture-cognition mapping
│   ├── temporal.py              # Temporal dynamics analysis
│   ├── failure.py               # Failure mode classification
│   ├── transfer.py              # Transfer learning analysis
│   ├── gap.py                   # Gap analysis
│   └── recommend.py             # Recommendation engine
│
└── runner.py
```

---

## 6. Feature Requirements

### 6.1 Core Features (P0 - Must Have)

| # | 기능 | 설명 | Status |
|---|------|------|--------|
| 1 | **Dataset Loaders** | Narratives, Sherlock, Emo-FilM 로딩 | ✓ |
| 2 | **Task Definitions** | Scalar, Timeseries, Event task | ✓ |
| 3 | **Model Interface** | `beacon.BaseModel` 추상 클래스 | ✓ |
| 4 | **Evaluation Engine** | CV + Metrics 계산 | ✓ |
| 5 | **CLI** | `beacon run --benchmark ...` | ✓ |
| 6 | **eval.yaml Export** | 표준 결과 포맷 | ✓ |

### 6.2 Analysis Features (P0.5 - Critical for NeurIPS)

| # | 기능 | 설명 | Priority |
|---|------|------|----------|
| 7 | **Input Comparison** | ROI vs Voxel 체계적 비교 | Critical |
| 8 | **Ceiling Estimation** | ISC-based noise ceiling | Critical |
| 9 | **Architecture Profile** | Model capability radar chart | Critical |
| 10 | **Failure Analysis** | Failure mode 분류 | Critical |

### 6.3 Insight Features (P1 - Should Have)

| # | 기능 | 설명 | Priority |
|---|------|------|----------|
| 11 | **Temporal Analysis** | Lag, frequency sensitivity | High |
| 12 | **Difficulty Calibration** | Task difficulty standardization | High |
| 13 | **Recommendation Engine** | 자동 모델/설정 추천 | High |
| 14 | **Gap Analysis** | Ceiling gap 분석 | High |
| 15 | **Capability Report** | 종합 capability 리포트 | High |

### 6.4 Future Features (P2 - Nice to Have)

| # | 기능 | 설명 | Priority |
|---|------|------|----------|
| 16 | **Transfer Analysis** | Pretraining source 분석 | Medium |
| 17 | **Few-shot Curves** | Sample efficiency 분석 | Medium |
| 18 | **Interactive Explorer** | Web-based 분석 도구 | Low |

---

## 7. CLI Interface (Updated)

### 7.1 기본 실행

```bash
# 단일 벤치마크 실행
beacon run --benchmark BM-SEX --model swift --dataset narratives

# 전체 스위트 실행
beacon run --suite full --model swift
```

### 7.2 분석 명령어 (NEW)

```bash
# Input comparison
beacon analyze input-comparison \
    --backbone transformer \
    --datasets "narratives sherlock" \
    --output results/analysis/

# Ceiling estimation
beacon analyze ceiling \
    --dataset narratives \
    --task emotion_ts \
    --output results/analysis/

# Architecture profiling
beacon analyze architecture \
    --models "brain_jepa swift neuromamba" \
    --output results/analysis/

# Failure analysis
beacon analyze failure \
    --model brain_jepa \
    --task event_boundary \
    --output results/analysis/

# Temporal analysis
beacon analyze temporal \
    --model swift \
    --task emotion_ts \
    --output results/analysis/
```

### 7.3 리포트 생성

```bash
# Capability report (단일 모델)
beacon report capability \
    --model swift \
    --output results/reports/

# Comparison report (다중 모델)
beacon report comparison \
    --models "ridge brain_jepa swift neuromamba" \
    --output results/reports/

# Full analysis report (논문용)
beacon report full \
    --output results/reports/paper/
```

### 7.4 추천 시스템

```bash
# 모델 추천
beacon recommend \
    --task "emotion tracking" \
    --temporal-resolution "high" \
    --data-size "small"

# Input 추천
beacon recommend input \
    --task "event detection" \
    --model swift
```

---

## 8. Output Artifacts

### 8.1 eval.yaml (기존)

```yaml
experiment_id: swift_emotion_narratives_20250110
timestamp: "2025-01-10T14:30:22"

model:
  name: swift
  input_type: voxel
  params: {...}

task:
  name: emotion_tracking
  output_type: timeseries
  target_complexity: affective

metrics:
  correlation: 0.55
  mse: 0.12
```

### 8.2 analysis.yaml (NEW)

```yaml
analysis_id: input_comparison_20250110
type: input_comparison

results:
  roi_vs_voxel:
    demographic:
      roi: 0.85
      voxel: 0.86
      gap: 0.01
      significant: false
    perceptual:
      roi: 0.42
      voxel: 0.52
      gap: 0.10
      significant: true
      p_value: 0.003

  statistical_tests:
    anova:
      interaction_f: 12.3
      interaction_p: 0.001

  insights:
    - "Voxel input shows significant advantage for perceptual tasks (+24%)"
    - "ROI is sufficient for demographic tasks (no significant difference)"
```

### 8.3 capability_report.md (Enhanced)

```markdown
# BEACON Capability Report: SwiFT

Generated: 2025-01-10
Benchmarks: 6/6 completed

---

## Executive Summary

SwiFT is a **multi-scale spatial integrator** that excels at tasks
requiring local-to-global pattern integration (event detection, emotion).
It shows moderate performance on demographic tasks and struggles with
fine-grained temporal prediction.

**Overall Rank: 2/5** (among foundation models)

---

## Cognitive Function Profile

[Radar Chart Image]

| Cognitive Level | Score | vs. Best | vs. Ridge |
|-----------------|-------|----------|-----------|
| Demographic | 0.84 | -5% | +3% |
| Perceptual | 0.58 | +2% | +42% |
| Semantic | 0.65 | -7% | +30% |
| Affective | 0.62 | +8% | +121% |
| Narrative | 0.58 | Best | +132% |

---

## Failure Mode Analysis

| Failure Type | Prevalence | Impact |
|--------------|------------|--------|
| Cross-subject generalization | 35% | High |
| False positives | 25% | Medium |
| Temporal lag | 15% | Low |

**Primary Issue**: Cross-subject variance
**Root Cause**: Shifted window attention captures subject-specific patterns
**Suggested Fix**: Subject-level normalization or contrastive pretraining

---

## Recommendations

**Best suited for:**
- Event boundary detection
- Emotion tracking (continuous)
- Multi-scale spatial analysis

**Not recommended for:**
- Tasks with small N (cross-subject issues)
- Fine-grained temporal prediction (<1 TR resolution)

**When to use SwiFT over alternatives:**
- Use SwiFT over BrainJEPA when temporal dynamics matter
- Use SwiFT over NeuroMamba when spatial patterns are complex
- Use Ridge when data is limited (N<30) and interpretability needed
```

---

## 9. Success Metrics

### 9.1 Milestone 정의 (Updated)

| Milestone | 달성 조건 | 검증 방법 |
|-----------|----------|----------|
| **Alpha** | CLI로 1 dataset, 1 task, 1 baseline 평가 | eval.yaml 생성 |
| **Beta** | 3 datasets, 3 tasks, 3 models + Basic analysis | 비교 리포트 |
| **v1.0** | Full suite + **Core Scientific Questions 답변** | 논문 제출 가능 |
| **Adoption** | 외부 인용 10편+ | Citation 추적 |

### 9.2 v1.0 (NeurIPS 제출) 필수 조건

**Benchmark Completion:**
- [ ] 3개+ Foundation Model 평가 완료
- [ ] 5개 데이터셋 지원
- [ ] 6개 Task 구현

**Scientific Analysis:**
- [ ] **Q1 Answer**: ROI vs Voxel trade-off 정량화 완료
- [ ] **Q2 Answer**: Architecture-Cognition mapping 완료
- [ ] **Q3 Answer**: Temporal dynamics 분석 완료
- [ ] **Q5 Answer**: Failure mode taxonomy 완료

**Output Artifacts:**
- [ ] Table 1: Model × Task × Dataset (with insights)
- [ ] Figure 1: 2-Axis Task Taxonomy visualization
- [ ] Figure 2: Input comparison heatmap
- [ ] Figure 3: Architecture-Cognition correlation matrix
- [ ] Figure 4: Capability radar charts (per model)

### 9.3 Insight Quality Metrics

| Metric | Target | 측정 방법 |
|--------|--------|----------|
| Actionability | 80%+ | 추천이 실제 결정에 도움되는 비율 |
| Reproducibility | 100% | 동일 설정으로 동일 결과 재현 |
| Statistical Rigor | p<0.05 | 주요 claim의 statistical significance |
| Coverage | 90%+ | 주요 질문에 답변 가능한 비율 |

---

## 10. Key Risks

| 위험 | 영향 | 완화 방안 |
|------|------|----------|
| **분석 결과가 trivial** | 높음 | 사전 파일럿으로 interesting insight 확인 |
| **데이터 접근성** | 높음 | OpenNeuro 공개 데이터 우선 |
| **Foundation Model 래핑** | 중간 | Baseline only로 MVP, 점진적 확장 |
| **Statistical power 부족** | 중간 | Bootstrap, permutation test 활용 |
| **Ceiling 추정 불확실성** | 중간 | Multiple methods 비교, confidence interval |

---

## 11. Timeline (Milestone-based, No Dates)

### Phase 1: Foundation
- [ ] 기존 벤치마크 코드 안정화
- [ ] 3개 Foundation Model 래핑 완료
- [ ] 5개 데이터셋 로더 완료

### Phase 2: Analysis Framework
- [ ] Input comparison 모듈 구현
- [ ] Ceiling estimation 모듈 구현
- [ ] Architecture profiling 모듈 구현
- [ ] Failure analysis 모듈 구현

### Phase 3: Experiments
- [ ] Full benchmark run (all models × all tasks)
- [ ] ROI vs Voxel comparison experiments
- [ ] Architecture-cognition correlation analysis
- [ ] Temporal dynamics analysis

### Phase 4: Paper
- [ ] Main results table 완성
- [ ] Figures 생성 (heatmaps, radar charts)
- [ ] Capability reports 검증
- [ ] Paper draft 작성

---

## 12. Appendix

### A. Dataset Summary

| Dataset | Subjects | Paradigm | Key Task | TR |
|---------|----------|----------|----------|-----|
| Narratives | 345 | Audio stories | Surprisal | 1.5s |
| Sherlock | 16 | Movie | Event boundary | 1.5s |
| Emo-FilM | 30 | Movies | Emotion tracking | 1.3s |
| LePetitPrince | 100+ | Audio story | Prosody, Word features | 2.0s |
| Mr. Bean | TBD | Movie | Emotion, Humor | TBD |

### B. Model Interface

```python
class BaseModel(ABC):
    """All models must implement this interface."""

    input_type: Literal["roi", "voxel"]  # Required

    @abstractmethod
    def fit(self, X, y) -> None:
        """Train the model."""
        pass

    @abstractmethod
    def predict(self, X) -> np.ndarray:
        """Make predictions."""
        pass

    @abstractmethod
    def get_params(self) -> dict:
        """Return model parameters for logging."""
        pass
```

### C. Analysis Module Interface

```python
class BaseAnalyzer(ABC):
    """All analyzers must implement this interface."""

    @abstractmethod
    def analyze(self, results: List[EvalResult]) -> AnalysisResult:
        """Run analysis on evaluation results."""
        pass

    @abstractmethod
    def to_yaml(self) -> str:
        """Export analysis to YAML."""
        pass

    @abstractmethod
    def to_markdown(self) -> str:
        """Export analysis to Markdown report."""
        pass
```

### D. 용어 정의

| 용어 | 정의 |
|------|------|
| Brain Foundation Model | 대규모 뇌 데이터로 pretrain된 딥러닝 모델 |
| Naturalistic paradigm | 영화, 오디오 등 자연스러운 자극 실험 |
| ROI | Region of Interest, 뇌 영역 단위 신호 (450 regions) |
| Voxel | 3D 공간 최소 단위 (96×96×96 resolution) |
| ISC | Inter-Subject Correlation, 피험자 간 상관 |
| Ceiling | ISC 기반 이론적 성능 상한선 |
| Capability Profile | 모델의 인지 기능별 성능 프로파일 |
| Failure Mode | 모델 실패 패턴 유형 (A-E) |

### E. References

- [CASP](https://predictioncenter.org/) - Protein structure prediction benchmark
- [Narratives Dataset](https://openneuro.org/datasets/ds002345)
- [Brain-JEPA](https://github.com/Eric-LRL/Brain-JEPA)
- [SwiFT](https://github.com/Transconnectome/SwiFT)
- [Mamba](https://github.com/state-spaces/mamba)

---

#beacon #prd #insight-driven-benchmark
