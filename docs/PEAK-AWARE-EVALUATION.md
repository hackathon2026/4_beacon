# Peak-Aware Evaluation for Naturalistic fMRI Timeseries

> Created: 2025-01-04
> Updated: 2025-01-11
> Status: Research Plan + Empirical Evidence
> Related: SEED paper (arXiv:2503.06437)

---

## 목차 (Table of Contents)

0. [실증 증거: Flat Prediction 문제](#0-실증-증거-flat-prediction-문제) ⭐ NEW
   - 0.1 실험 배경
   - 0.2 Zero-Inflation 분포
   - 0.3 Flat Prediction 현상
   - 0.4 Metric의 모순: 좋은 MSE, 나쁜 예측
   - 0.5 핵심 질문: Human Alignment란?

1. [문제 정의](#1-문제-정의)
   - 1.1 현재 Metric의 한계
   - 1.2 Correlation의 숨겨진 문제
   - 1.3 신경과학적 관점

2. [관련 키워드 & 문헌](#2-관련-키워드--문헌)
   - 2.1 Core Keywords
   - 2.2 Deep Imbalanced Regression: 연구 발전 과정 (LDS → ConR **SOTA**)
   - 2.3 현재 SOTA: ConR (ICLR 2024)
   - 2.4 Must-Read Papers
   - 2.5 Key Insights (DTW, SoftED, Peak Detection Taxonomy)

3. [제안: Peak-Aware Evaluation Framework](#3-제안-peak-aware-evaluation-framework)
   - 3.1 Multi-Component Metric (SEED 스타일)
   - 3.2 Peak-Weighted Correlation
   - 3.3 Phase-Tolerant Correlation
   - 3.4 Few-Shot Region Analysis

4. [신경과학적 정당화](#4-신경과학적-정당화)
   - 4.1 왜 Peak가 중요한가?
   - 4.2 HRF와 Phase Shift
   - 4.3 Temporal Receptive Window

5. [잠재적 협업: SEED 저자 (M.IN.D Lab)](#5-잠재적-협업-seed-저자-mind-lab)
   - 5.1 협업 배경
   - 5.2 협업 제안 방향 (Option A/B/C)

6. [구체적 실험 계획](#6-구체적-실험-계획)
   - Phase 1: Baseline Metric 문제 확인
   - Phase 2: Peak-Aware Metric 개발
   - Phase 3: Human Alignment 검증
   - Phase 4: Loss Function 개선

7. [Expected Outcomes](#7-expected-outcomes)
   - 7.1 학술적 기여
   - 7.2 BEACON 벤치마크 개선
   - 7.3 잠재적 논문

8. [References](#8-references)

---

## 0. 실증 증거: Flat Prediction 문제 ⭐

> **핵심 발견**: SwiFT Foundation Model이 Healthy Brain Network 데이터에서 emotion timeseries를 예측할 때,
> **Peak를 전혀 맞추지 못하고 평평한 선(flat prediction)을 출력**한다.
> 그런데 **MSE는 낮고, Correlation도 있다**. 이게 문제다.

### 0.1 실험 배경

**데이터셋**: Healthy Brain Network (HBN)
- Task: 영화 시청 중 fMRI → 감정 강도 예측
- 7가지 감정: Anger, Happy, Fear, Sad, Excited, Positive, Negative
- 피험자: 200+ subjects
- 시간: 750 TRs (~10분 영화)

**모델**: SwiFT (Swin Transformer for fMRI)
- Pretrained on large-scale fMRI
- Fine-tuned for emotion regression

**실험 위치**: `/scratch/connectome/kimbo/SwiFT-IO-4-v9/SwiFT-IO/`

### 0.2 Zero-Inflation 분포

**감정 annotation의 대부분이 0이다 (Zero-Inflated Data)**

| Emotion | Zero % | Non-Zero % | 난이도 |
|---------|--------|------------|--------|
| **Sad** | **90.1%** | 9.9% | 극히 어려움 |
| Excited | 78.1% | 21.9% | 어려움 |
| Happy | 76.0% | 24.0% | 어려움 |
| Fear | 75.3% | 24.7% | 어려움 |
| Negative | 66.4% | 33.6% | 보통 |
| Anger | 64.4% | 35.6% | 보통 |
| **Positive** | **38.7%** | 61.3% | 비교적 쉬움 |

**시각화**: `SwiFT-IO/analysis/target_distribution/zero_inflation_bar.png`

**의미**:
- Sad의 경우, 750 TRs 중 676개가 0, 단 74개만 non-zero
- 모델이 "항상 0을 예측"해도 90%는 맞음
- 이게 **Lazy Predictor**가 가능한 이유

### 0.3 Flat Prediction 현상

**실제 예측 결과를 보면**:

#### Case 1: Sad 감정 (90% zero)

```
시각화: SwiFT-IO/analysis/plots/top1_subjects/opr6oq97_Sad_NDARTK357VHL_prediction_vs_target.png

Ground Truth (파란색):
   │
27 │                    ████
   │                   █    █
15 │ ██                █
   │█  █    ██
 0 │────────────────────────────────────────> time

Prediction (빨간색):
   │
 1 │ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 0 │────────────────────────────────────────> time
   (거의 평평한 선)

Metrics:
- MSE: 10.59
- MAE: 0.97
- Correlation: 0.54  ← "괜찮아 보이는" 수치
```

**문제**:
- Ground truth에 intensity 27까지 치솟는 peak가 있음
- 모델은 그냥 0~1 사이에서 약간 변동
- **Peak를 전혀 못 맞추는데 Correlation이 0.54?**

#### Case 2: Positive 감정 (39% zero)

```
시각화: SwiFT-IO/analysis/plots/top1_subjects/opr6oq97_Positive_NDARMZ366UY8_prediction_vs_target.png

Ground Truth (파란색):
   │    █
 7 │   ██  █    █ █   █  █       █
   │ █    █ █  █   █ █  █ █   █ █
 3 │█ █  █   ██  █   █    █ ██ █  █
   │  █        █           █
 0 │────────────────────────────────────────> time

Prediction (빨간색):
   │
0.5│ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
0.2│
 0 │────────────────────────────────────────> time
   (평평한 선)

Metrics:
- MSE: 2.94
- MAE: 1.10
- Correlation: 0.18
```

**문제**:
- Ground truth는 0~7.4 사이로 변동
- 모델은 0.2~0.5 사이에서 **평평하게** 예측
- 변동 자체를 포착하지 못함

### 0.4 Metric의 모순: 좋은 MSE, 나쁜 예측

**왜 이런 일이 발생하는가?**

```python
# Sad 예시 (90% zero)
ground_truth = [0, 0, 0, 0, 27, 0, 0, 0, 0, 0]  # 1개만 non-zero
prediction   = [0, 0, 0, 0,  0, 0, 0, 0, 0, 0]  # 전부 0 (lazy)

# MSE 계산
mse = mean((ground_truth - prediction)²)
    = (0 + 0 + 0 + 0 + 729 + 0 + 0 + 0 + 0 + 0) / 10
    = 72.9

# 이게 "나쁜" MSE인가?
# 만약 모델이 평균값(2.7)을 예측했다면:
prediction_mean = [2.7, 2.7, 2.7, 2.7, 2.7, 2.7, 2.7, 2.7, 2.7, 2.7]
mse_mean = mean((ground_truth - prediction_mean)²)
         = (7.29 * 9 + (27-2.7)²) / 10
         = (65.61 + 591.36) / 10
         = 65.7

# 평균 예측이 MSE 더 낮음!
```

**핵심 문제**:

| Metric | Lazy Predictor | 실제 좋은 예측 | 누가 이기나? |
|--------|----------------|---------------|--------------|
| **MSE** | 낮음 (0 맞춤) | 높을 수 있음 (peak에서 오차) | **Lazy 승** |
| **MAE** | 낮음 | 높을 수 있음 | **Lazy 승** |
| **Correlation** | 정의 안됨 or 낮음 | 높음 | 좋은 예측 승 |

**결론**: MSE/MAE는 zero-inflated data에서 **lazy predictor를 선호**한다.

### 0.5 핵심 질문: Human Alignment란?

**SEED 논문이 한 것**:
```
Vision Domain:
- Ground truth: 원본 이미지
- Prediction: 재구성 이미지
- Human Question: "이 두 이미지가 얼마나 비슷한가?" (1-5점)
- Metric Validation: 어떤 metric이 human 점수와 잘 맞는가?
```

**우리 상황이 다른 점**:
```
fMRI Domain:
- Ground truth: 감정 annotation (이미 사람이 만든 것)
- Prediction: 모델이 예측한 감정 시계열
- Human Question: ???
```

**핵심 insight**:

감정 annotation 자체가 **"이 시점에 이런 감정이 있다"는 사람의 판단**이다.

그래서 **좋은 metric**이란:
- **"사람의 감정 판단에서 중요한 것"을 잘 측정하는 metric**

**사람의 감정 인식에서 중요한 것은 무엇인가?**

| 측면 | 설명 | 기존 Metric | 우리의 가설 |
|------|------|-------------|-------------|
| **Peak 발생** | "이 순간에 감정이 있었다" | MSE는 무시 | Detection F1 |
| **Peak 강도** | "얼마나 강한 감정이었나" | MSE는 평균화 | NonZero MAE |
| **Peak 시점** | "정확히 언제?" | Correlation이 예민 | Phase-Tolerant |

**Human Alignment의 진짜 의미**:

```
질문: "Peak를 맞추는 게 중요하다"는 가정이 맞는가?

검증 방법:
1. 두 prediction을 사람에게 보여줌
   - Prediction A: Peak 시점은 맞지만 강도가 다름
   - Prediction B: 전체적으로 평평하지만 MSE가 낮음

2. "어느 게 더 좋은 예측인가?" 물어봄

3. 사람이 A를 선호하면 → Peak-aware metric이 human-aligned
   사람이 B를 선호하면 → MSE가 human-aligned
```

**우리의 강한 가설**:
> 사람은 "중요한 순간(peak)의 오차"에 더 민감하다.
> MSE는 "평균적 오차"를 측정하지만, 사람은 그렇게 판단하지 않는다.
> 따라서 **Peak-aware metric이 human judgment와 더 일치**할 것이다.

**이 가설을 검증하는 것이 SEED 저자와의 협업 핵심**이다.

### 0.6 요약: 왜 새로운 Metric이 필요한가

```
현재 상황:
┌─────────────────────────────────────────────────────┐
│ SwiFT Model → Flat Prediction → MSE 낮음           │
│                                 ↓                   │
│                          "좋은 모델"로 평가됨        │
│                                 ↓                   │
│                    실제로는 Peak를 전혀 못 맞춤      │
└─────────────────────────────────────────────────────┘

필요한 것:
┌─────────────────────────────────────────────────────┐
│ 새로운 Metric이 Peak를 맞추는지 평가해야 함         │
│                                                     │
│ 후보:                                               │
│ - NonZero MAE: Peak 값에서만 오차 측정              │
│ - Detection F1: Peak 발생 여부 측정                 │
│ - Phase-Tolerant Corr: 시점 오차 허용               │
│                                                     │
│ 검증 필요:                                          │
│ - 이 metrics가 human judgment와 일치하는가?         │
└─────────────────────────────────────────────────────┘
```

---

## 1. 문제 정의

### 1.1 현재 Metric의 한계

BEACON에서 prosody, word features 같은 **sparse timeseries**를 예측할 때:

```
Ground Truth:  [0, 0, 0, 0.8, 0.9, 0, 0, 0, 0.7, 0, 0, ...]
                        ↑ peak      ↑ peak
Model Output:  [0, 0, 0, 0,   0,   0, 0, 0, 0,   0, 0, ...]  ← "Lazy predictor"
```

| Metric | Lazy Predictor Score | 문제점 |
|--------|---------------------|--------|
| **MSE** | 낮음 (좋아 보임) | 0만 맞춰도 대부분 맞음 |
| **Correlation** | 정의 안됨 or 낮음 | 분산이 없으면 계산 불가 |

### 1.2 Correlation의 숨겨진 문제

```
Ground Truth:  [0, 1, 0, 0, 0]
Prediction A:  [0, 0.5, 0, 0, 0]  ← 패턴 맞음, amplitude 다름 → r = 1.0
Prediction B:  [0, 0, 1, 0, 0]    ← 위상 틀림 (1 TR shift) → r = -0.25
```

**Correlation은 위상(phase) 오차에 매우 민감하지만, amplitude 오차에는 둔감**

→ HRF 지연(4-6초)으로 인해 phase shift가 자연스럽게 발생하는 fMRI에서 문제

### 1.3 신경과학적 관점

**인간의 인지는 salient event에 민감:**
- Saliency map: 뇌가 자동으로 중요한 것에 주의 집중
- Peak response: 감정적 각성, 의미적 놀라움에서 강한 반응
- Temporal tolerance: 정확한 타이밍보다 "대략 그 시점"이 중요

> "If saliency maps are indeed the underlying representation... then their neural signature can be detected even in the absence of eye movements" - Saliency encoding model 연구

---

## 2. 관련 키워드 & 문헌

### 2.1 Core Keywords

| Category | Keywords |
|----------|----------|
| **Imbalanced Regression** | Deep Imbalanced Regression (DIR), Label Distribution Smoothing (LDS), Feature Distribution Smoothing (FDS) |
| **Loss Functions** | Focal Loss, Weighted MSE, Cost-sensitive learning |
| **Temporal Metrics** | Dynamic Time Warping (DTW), SoftED, Lag Penalized Weighted Correlation (LPWC) |
| **fMRI Specific** | HRF variability, Phase shift, Temporal receptive window |
| **Evaluation** | Peak-weighted metrics, Geometric Mean Error, Few-shot region analysis |
| **Saliency** | Saliency map, Predictive coding, Event detection |

### 2.2 Deep Imbalanced Regression: 연구 발전 과정

```
2021 ──────────────────────────────────────────────────────────────────────
     │
     ├── [ICML 2021] Yang et al. - "Delving into Deep Imbalanced Regression"
     │   └── LDS, FDS 제안 → 40%+ 성능 향상 (few-shot)
     │   └── 문제: label density estimation만으로는 한계
     │
2022 ──────────────────────────────────────────────────────────────────────
     │
     ├── [CVPR 2022 Oral] Ren et al. - "Balanced MSE" ⭐
     │   └── MSE를 통계적으로 재해석
     │   └── BMC: label prior 없이도 동작
     │   └── 고차원 regression에도 적용 가능
     │
     ├── [ICML 2022 Spotlight] Gong et al. - "RankSim" ⭐
     │   └── Ranking similarity regularizer
     │   └── "label space 순서 = feature space 순서"
     │   └── LDS/FDS와 상호보완적
     │
2024 ──────────────────────────────────────────────────────────────────────
     │
     ├── [ICLR 2024] Keramati et al. - "ConR" ⭐⭐ (SOTA)
     │   └── Contrastive regularizer
     │   └── Minority sample collapse 방지
     │   └── 모든 기존 방법과 결합 가능
     │
     ├── [AI Review 2024] Survey 논문 2편 출간
     │   └── "A Comprehensive Survey on Imbalanced Regression" (최초 전용 서베이)
     │   └── "Resampling strategies for imbalanced regression"
     │
2025 ──────────────────────────────────────────────────────────────────────
     │
     ├── [ICML 2025] Lim et al. - "PRIME"
     │   └── Proxy-based deep imbalanced regression
     │
     ├── [arXiv 2025] "LatentDiff" - Diffusion augmentation
     │   └── LDS + LatentDiff → 42% 추가 향상
     │
     └── [Pattern Recog 2025] "Calibrated Mixup"
         └── 10-20% MAE reduction on tabular data
```

### 2.3 현재 SOTA: ConR (ICLR 2024)

| 방법 | 핵심 아이디어 | LDS와 결합 | Few-shot 성능 |
|------|-------------|-----------|---------------|
| LDS (2021) | Label density smoothing | - | baseline |
| FDS (2021) | Feature smoothing | + LDS | +40% |
| Balanced MSE (2022) | Statistical reformulation | 가능 | +α |
| RankSim (2022) | Ranking order 보존 | 상호보완 | +α |
| **ConR (2024)** | Contrastive + minority protection | **All 결합** | **SOTA** |

### 2.4 Must-Read Papers (업데이트)

| Priority | Paper | Year | Venue | Key Contribution |
|----------|-------|------|-------|------------------|
| ⭐⭐⭐ | **ConR** - Contrastive Regularizer | 2024 | ICLR | 현재 SOTA, 모든 방법과 결합 가능 |
| ⭐⭐ | **RankSim** - Ranking Similarity | 2022 | ICML | LDS/FDS와 상호보완, 순서 보존 |
| ⭐⭐ | **Balanced MSE** | 2022 | CVPR Oral | 통계적 관점, prior-free |
| ⭐ | **LDS/FDS** (Yang et al.) | 2021 | ICML | 기초 논문, 40% 향상 |
| ⭐ | **Survey** (Stocksieker) | 2025 | HAL | 최초 imbalanced regression 전용 서베이 |
| Ref | **SEED** | 2025 | arXiv | Human-aligned metric (우리 랩) |
| Ref | **SoftED** | 2023 | arXiv | Temporal tolerance metric |
| Ref | **DTW for Forecast** | 2020 | Frontiers | Phase-tolerant evaluation |

### 2.5 Key Insights from Literature

#### Deep Imbalanced Regression (Yang et al., ICML 2021)

```
문제: Continuous target에서 empirical density ≠ effective density
해결: Label Distribution Smoothing (LDS)
     - Gaussian kernel로 label density를 smoothing
     - 실제 모델이 느끼는 imbalance를 더 정확히 추정
     - Few-shot region에서 40%+ 성능 향상
```

**BEACON 적용**: Prosody peak가 rare한 경우, LDS로 loss weight 조정

#### Dynamic Time Warping (DTW): 연구 발전 과정

```
2012 ──────────────────────────────────────────────────────────────────────
     │
     ├── [KDD 2012] UCR Suite - "Mining Trillions of Time Series"
     │   └── Early abandoning + LB_Keogh lower bound
     │   └── DTW search가 Euclidean보다 빠를 수 있음 증명
     │
2019 ──────────────────────────────────────────────────────────────────────
     │
     ├── [NeurIPS 2019] Soft-DTW (Cuturi & Blondel)
     │   └── Differentiable DTW → neural network에 적용 가능
     │   └── 단점: O(n²) 계산량 여전
     │
2024 ──────────────────────────────────────────────────────────────────────
     │
     ├── [SODA 2024] Dynamic Dynamic Time Warping
     │   └── Online/streaming 환경에서 DTW 유지
     │   └── Conditional optimal 증명
     │
     ├── [Applied Sciences 2024] Audio sync용 robust DTW
     │   └── Global time warping에 강건한 개선
     │
2025 ──────────────────────────────────────────────────────────────────────
     │
     ├── [Expert Systems 2025] G-WVDTW ⭐
     │   └── Generalised Weighted Variance DTW
     │   └── Multivariate time series에 특화
     │   └── 최대 19% AUC 향상
     │
     └── [Scientific Reports 2025] Angle-Distance Penalized DTW
         └── 각도-거리 기반 유사도 측정
         └── Pathological warping 감소
```

**DTW의 장단점:**
- 장점: Phase shift에 robust, 비선형 정렬
- 단점: Metric 조건 불만족 (삼각부등식 X), O(n²) 계산량
- 해결 방향: Soft-DTW (differentiable), G-WVDTW (multivariate)

**BEACON 적용**: HRF delay로 인한 1-3 TR shift 허용, Soft-DTW를 loss에 사용 가능

#### SoftED (Soft Event Detection): 연구 발전 과정

```
2018 ──────────────────────────────────────────────────────────────────────
     │
     ├── [KDD 2018] Xu et al. - Partial detection 개념 도입
     │   └── "운영자가 alert 받으면 수동 조사 → 정확한 시점보다 감지 자체가 중요"
     │
2020 ──────────────────────────────────────────────────────────────────────
     │
     ├── [SODA 2020] Temporal bias in event detection 연구
     │   └── 기존 classification metrics의 한계 분석
     │
2023-2024 ─────────────────────────────────────────────────────────────────
     │
     ├── [arXiv 2023 → C&IE 2024] SoftED ⭐⭐ (핵심 논문)
     │   └── Salles, Lima, Coutinho, Pacitti, Masseglia
     │   └── Fuzzy set 개념을 시간 축에 적용
     │   └── 기존 metric 대비 36%+ 평가 개선
     │   └── Hard metrics (P/R/F1)과 일관성 유지
     │   └── temporal tolerance k = 15~60 (도메인 의존)
     │
2024 ──────────────────────────────────────────────────────────────────────
     │
     └── [ResearchGate 2024] Online Event Detection Metrics
         └── Detection probability + Detection lag 제안
         └── Streaming 환경 특화
```

**SoftED 핵심:**
- 기존: Exact match만 True Positive → 나머지 모두 오답
- 개선: Temporal tolerance 내 detection도 부분 점수 인정
- 36%+ 평가 개선 (기존 metrics로는 놓치는 부분)

**BEACON 적용**: Peak detection task에서 ±k TR (예: k=2, ~4초) 허용하는 soft metric

#### Peak/Anomaly Detection Metrics: Taxonomy (2023-2025)

```
2023 ──────────────────────────────────────────────────────────────────────
     │
     ├── [DMKD 2023] "Navigating the Metric Maze" ⭐⭐ (Taxonomy 논문)
     │   └── 20개 time series anomaly detection metrics 분석
     │   └── Accuracy는 imbalanced class에서 쓰면 안됨
     │   └── "Partial detection" 개념: 일부만 맞춰도 유용
     │   └── Point-wise vs Range-wise metrics 분류
     │
2024 ──────────────────────────────────────────────────────────────────────
     │
     ├── [ScienceDirect 2024] AutoML for Peak Detection
     │   └── TCN, InceptionTime, MiniRocket, ResNet, LSTM 비교
     │   └── Synthetic peak injection으로 labeled data 생성
     │
2025 ──────────────────────────────────────────────────────────────────────
     │
     ├── [ScienceDirect 2025] Class-Imbalanced Time Series
     │   └── Under-sampling이 rare event detection 향상
     │   └── 단, threshold 이후 성능 정체/하락
     │
     └── [Real-time deployment 2024-2025]
         └── 98% onset detection, 97% peak detection 달성
         └── PPV > 82%, 2-5주 lead time
```

**Anomaly Detection Metrics의 핵심 교훈:**
- Accuracy는 절대 쓰지 마라 (imbalanced → 0만 맞춰도 높음)
- Partial detection 인정: 정확한 시점보다 "감지 자체"가 중요
- Under-sampling이 rare event에 효과적 (but 과하면 역효과)

---

## 3. 제안: Peak-Aware Evaluation Framework

### 3.1 Multi-Component Metric (SEED 스타일)

SEED가 visual decoding에서 한 것처럼, **여러 측면을 포착하는 복합 metric**:

```
BEACON-Timeseries Metric = α·Peak_F1 + β·Pattern_Sim + γ·Amplitude_Corr

where:
- Peak_F1: Peak detection accuracy (±k TR tolerance)
- Pattern_Sim: DTW-based pattern similarity
- Amplitude_Corr: Peak amplitude correlation
```

### 3.2 Peak-Weighted Correlation

```python
def peak_weighted_correlation(y_true, y_pred, threshold=0.5):
    """
    Peak 시점에 더 큰 가중치를 주는 correlation
    """
    # 1. Peak mask 생성
    peaks = y_true > threshold * y_true.max()

    # 2. Weight 계산 (peak 시점에 높은 weight)
    weights = np.where(peaks, 10.0, 1.0)  # peak에 10배 가중치

    # 3. Weighted correlation
    return weighted_pearsonr(y_true, y_pred, weights)
```

### 3.3 Phase-Tolerant Correlation

```python
def phase_tolerant_correlation(y_true, y_pred, max_lag=3):
    """
    ±max_lag TR 범위에서 최대 correlation 찾기
    """
    best_corr = -1
    for lag in range(-max_lag, max_lag + 1):
        if lag < 0:
            corr = np.corrcoef(y_true[-lag:], y_pred[:lag])[0,1]
        elif lag > 0:
            corr = np.corrcoef(y_true[:-lag], y_pred[lag:])[0,1]
        else:
            corr = np.corrcoef(y_true, y_pred)[0,1]
        best_corr = max(best_corr, corr)
    return best_corr
```

### 3.4 Few-Shot Region Analysis (DIR 스타일)

```
Target 값 분포를 구간으로 나눔:
- Many-shot: 0 근처 (대부분의 시점)
- Few-shot: Peak 영역 (드문 시점)

각 구간별로 따로 metric 계산 → 모델이 peak를 잘 예측하는지 확인
```

---

## 4. 신경과학적 정당화

### 4.1 왜 Peak가 중요한가?

| 현상 | 설명 | 관련 연구 |
|------|------|-----------|
| **Saliency** | 뇌는 눈에 띄는 자극에 자동 집중 | Itti & Koch, 2001 |
| **Prediction Error** | 예상과 다른 자극에서 강한 반응 | Predictive coding theory |
| **Emotional Peak** | 감정적 각성 시점이 기억/행동에 중요 | Arousal studies |
| **Event Boundary** | 이야기 전환점에서 뇌 상태 변화 | Event segmentation |

### 4.2 HRF와 Phase Shift

```
Neural event → HRF convolution → BOLD signal
              (4-6초 delay)

문제: 자극 onset과 BOLD peak가 시간적으로 불일치
→ 순수 correlation은 이 delay에 민감
→ Phase-tolerant metric 필요
```

### 4.3 Temporal Receptive Window

Hasson 연구에서:
- 감각 영역: 짧은 통합 창 (초 단위)
- 고차 영역: 긴 통합 창 (분 단위)

→ **영역에 따라 다른 temporal tolerance 적용 가능**

---

## 5. 잠재적 협업: SEED 저자 (M.IN.D Lab)

### 5.1 협업 배경

**SEED 저자진**: 문태섭 교수님 연구실 (M.IN.D Lab, ECE SNU)
- 우리 연구실(Connectome Lab)과 같은 SNU 내 연구실
- SwiFT 공동 연구 이력 있음 (Kim et al., 2023)
- Brain decoding 평가 방법론에서 SOTA

**왜 협업이 유리한가:**
- SEED의 human-aligned metric 철학이 BEACON timeseries 평가에 적합
- 두 연구실 모두 naturalistic fMRI + foundation model 경험
- SNU 내 collaboration으로 미팅/논의 용이

### 5.2 협업 제안 방향

#### Option A: SEED를 BEACON에 적용

```
SEED의 3-component metric (Object F1, Cap-Sim, EffNet)을
Timeseries 버전으로 변환:

SEED-Timeseries:
- Peak_F1: Object F1 → Peak detection F1
- Pattern_Sim: Cap-Sim → DTW-based similarity
- Amplitude_Corr: EffNet → Amplitude correlation
```

#### Option B: Human Evaluation 확장

SEED가 MTurk로 human judgment 수집한 것처럼:
```
BEACON에서도:
1. Prosody prediction 결과를 시각화
2. 사람에게 "어느 모델이 더 자연스러운가?" 평가
3. Metric-Human alignment 측정
```

#### Option C: Pairwise Loss Function

SEED가 제안한 pairwise cosine similarity loss:
```
기존: MSE(y_true, y_pred)
제안: Pairwise_Loss(rank(y_true), rank(y_pred))

→ "A가 B보다 높다"는 순서만 맞추면 됨
→ Absolute value보다 relative ranking이 중요한 경우
```

---

## 6. 구체적 실험 계획

### Phase 1: Baseline Metric 문제 확인

```python
# 1. Prosody prediction 결과 분석
# 2. MSE vs Correlation 비교
# 3. Peak 시점에서의 error 분석
# 4. "Lazy predictor" 현상 확인
```

### Phase 2: Peak-Aware Metric 개발

```python
# 1. Peak detection F1 구현
# 2. Phase-tolerant correlation 구현
# 3. DTW-based similarity 구현
# 4. 복합 metric (BEACON-TS) 설계
```

### Phase 3: Human Alignment 검증

```
# 1. 예측 결과 시각화 (waveform comparison)
# 2. 내부 평가 (lab members)
# 3. Metric-Human correlation 계산
# 4. SEED 저자들과 방법론 논의
```

### Phase 4: Loss Function 개선

```python
# 1. LDS (Label Distribution Smoothing) 적용
# 2. Peak-weighted loss 실험
# 3. Focal loss for regression 실험
# 4. Foundation model fine-tuning에 적용
```

---

## 7. Expected Outcomes

### 7.1 학술적 기여

1. **Naturalistic fMRI용 evaluation metric** 제안
2. **Sparse timeseries prediction** 문제 정의
3. **Human-aligned metric** for brain decoding

### 7.2 BEACON 벤치마크 개선

```
현재: MSE, Correlation만 사용
개선:
- Peak_F1 (salient event detection)
- Phase-tolerant_r (HRF delay 허용)
- Few-shot_MSE (rare target 구간)
- BEACON-TS (복합 metric)
```

### 7.3 잠재적 논문

| 논문 | 내용 | 저자 |
|------|------|------|
| **BEACON Benchmark** | Main benchmark paper | Full team |
| **Peak-Aware Evaluation** | Metric 제안 논문 | + SEED 저자 |
| **DIR for fMRI** | LDS 적용 논문 | + Yang et al.? |

---

## 8. References

### Core Papers (Priority Order)

#### Deep Imbalanced Regression

1. **Keramati et al. (2024)** - ConR: Contrastive Regularizer for Deep Imbalanced Regression. *ICLR 2024*. ⭐⭐⭐ **SOTA**

2. **Gong et al. (2022)** - RankSim: Ranking Similarity Regularization. *ICML 2022 Spotlight*. ⭐⭐

3. **Ren et al. (2022)** - Balanced MSE for Imbalanced Visual Regression. *CVPR 2022 Oral*. ⭐⭐

4. **Yang et al. (2021)** - Delving into Deep Imbalanced Regression (LDS, FDS). *ICML 2021*. ⭐ [GitHub](https://github.com/YyzHarry/imbalanced-regression)

#### Temporal Metrics

5. **Salles et al. (2024)** - SoftED: Metrics for Soft Evaluation of Time Series Event Detection. *C&IE 2024*. ⭐⭐ [arXiv](https://arxiv.org/abs/2304.00439)

6. **Cao (2025)** - G-WVDTW: Generalised Weighted Variance DTW for Multivariate Time Series. *Expert Systems 2025*. ⭐

7. **Liu et al. (2025)** - Angle-Distance Penalized Metric DTW. *Scientific Reports 2025*.

8. **Cuturi & Blondel (2019)** - Soft-DTW: Differentiable DTW. *NeurIPS 2019*. ⭐

#### Anomaly/Peak Detection

9. **DMKD (2023)** - Navigating the Metric Maze: Taxonomy of Evaluation Metrics for Anomaly Detection in Time Series. *Data Mining and Knowledge Discovery*. ⭐⭐

#### Semantic Evaluation

10. **Park et al. (2025)** - SEED: Towards More Accurate Semantic Evaluation for Visual Brain Decoding. *arXiv:2503.06437*. ⭐

#### HRF & fMRI

11. **Frontiers (2023)** - The confound of hemodynamic response function variability in human resting-state functional MRI studies.

### Keyword Index

```
#deep-imbalanced-regression #LDS #FDS #ConR #RankSim #BalancedMSE
#DTW #Soft-DTW #G-WVDTW #temporal-tolerance #SoftED
#peak-detection #sparse-target #weighted-loss #anomaly-detection
#HRF-variability #phase-shift #saliency
#semantic-evaluation #human-alignment
```
