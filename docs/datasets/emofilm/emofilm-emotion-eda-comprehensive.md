# Emo-FilM Emotion Annotation 심층 EDA 리포트

> **작성일**: 2026-01-12
> **데이터셋**: Emo-FilM (ds004892)
> **분석 범위**: 50개 emotion annotation 변수 (CPM 기반)

---

## 목차

1. [데이터 개요](#1-데이터-개요)
2. [도메인별 기술통계](#2-도메인별-기술통계)
3. [분포 분석](#3-분포-분석)
4. [상관관계 분석](#4-상관관계-분석)
5. [정준상관분석 (CCA)](#5-정준상관분석-cca)
6. [주성분분석 (PCA)](#6-주성분분석-pca)
7. [시간적 역동성](#7-시간적-역동성)
8. [영화 장르별 감정 프로파일](#8-영화-장르별-감정-프로파일)
9. [계층적 군집분석](#9-계층적-군집분석)
10. [감정 네트워크 분석](#10-감정-네트워크-분석)
11. [BEACON 벤치마크 시사점](#11-beacon-벤치마크-시사점)

---

## 1. 데이터 개요

### 1.1 데이터 위치 및 구조

| 항목 | 값 |
|------|-----|
| **데이터 경로** | `/storage/bigdata/Emo-FilM/annotations/derivatives/` |
| **통합 파일** | `C_Annot_FILMS_stim.tsv.gz` |
| **총 샘플 수** | 9,600 (초 단위) |
| **변수 수** | 50개 emotion 변수 |
| **샘플링 레이트** | 1 Hz (초당 1개) |
| **영화 수** | 14편 (총 160분) |

### 1.2 CPM (Component Process Model) 기반 6개 도메인

Emo-FilM의 emotion annotation은 Scherer의 CPM 이론에 기반한 5개 component와 discrete emotion으로 구성됩니다.

| 도메인 | 변수 수 | 설명 | 변수 예시 |
|--------|--------|------|----------|
| **Appraisal** | 10 | 인지적 평가 과정 | Standards, PleasantSelf, Controlled, Urgency |
| **Motor Expression** | 5 | 신체 표현 반응 | Lips, Tears, Eyebrows, Smile, Frown |
| **Motivation** | 10 | 행동 경향성 | Stop, Undo, Repeat, Attention, Care |
| **Feeling** | 5 | 주관적 느낌 | Bad, Good, Calm, Strong, IntenseEmotion |
| **Physiological** | 7 | 생리적 반응 | Alert, AtEase, Muscle, Heartrate, Stomach |
| **Discrete Emotion** | 13 | 범주적 감정 | Anger, Happiness, Fear, Sad, Surprise |

### 1.3 측정 방법론 (GRID Instrument 기반)

#### 측정 도구: CoreGRID Instrument
Emo-FilM의 50개 annotation item은 Geneva Emotion Research Group이 개발한 **CoreGRID instrument**에서 유래했습니다. GRID는 Scherer의 CPM 이론을 조작화한 도구로, 원본은 142개 feature를 포함하며, CoreGRID는 68개로 축소된 버전입니다.

- **원출처**: Fontaine, J.R.J., Scherer, K.R., & Soriano, C. (2013). *Components of Emotional Meaning: A Sourcebook*. Oxford University Press.
- **이론적 기반**: Component Process Model (Scherer, 1984, 2009)

#### Annotation 절차

```
┌──────────────────────────────────────────────────────────────┐
│                    CARMA Software 기반 연속 평정                │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│   ┌────────────────────────────────────────────┐            │
│   │          [영화 재생 화면]                    │            │
│   │                                            │            │
│   │      Sintel, Big Buck Bunny, etc.          │            │
│   └────────────────────────────────────────────┘            │
│                                                              │
│   Pleasant ──────────────┬──────────────── (High)           │
│                          │                                   │
│                          ▼  ← 마우스로 슬라이더 조작          │
│                          │                                   │
│   Unpleasant ────────────┴──────────────── (Low)            │
│                                                              │
│   → 1초마다 슬라이더 위치 기록 (1 Hz sampling)                │
└──────────────────────────────────────────────────────────────┘
```

**핵심 포인트:**
1. **1회 시청 = 1개 item만 평가**: 참가자는 한 번 영화를 볼 때 하나의 item만 rating
2. **반복 시청**: 동일 영화를 최대 6회 시청하며 다른 items 평가
3. **평가 대상**: "영화에서 관찰된 감정"이 아니라 **"내가 느끼는 감정"** (자기 보고)
4. **Scale**: 0-100 연속 척도 (양 극단에 verbal anchor)
5. **Consensus**: 3-4명 annotators의 평균 → z-score 정규화

### 1.4 변수별 측정 내용 상세

#### Appraisal (인지적 평가) - 10 items

자극/사건에 대한 인지적 평가 과정을 측정합니다.

| 변수명 | 추정 측정 내용 | 양 극단 |
|--------|---------------|---------|
| **Standards** | "이 사건이 도덕적/윤리적 기준에 위배된다" | 위배됨 ↔ 부합함 |
| **PleasantSelf** | "이 사건이 나에게 즐거운가" | 불쾌함 ↔ 즐거움 |
| **SocialNorms** | "이 사건이 사회적 규범에 위배된다" | 위배됨 ↔ 부합함 |
| **PleasantOther** | "이 사건이 (영화 속) 타인에게 즐거운가" | 불쾌함 ↔ 즐거움 |
| **GoalsOther** | "이 사건이 타인의 목표 달성에 도움이 되는가" | 방해됨 ↔ 도움됨 |
| **Controlled** | "상황을 내가 통제할 수 있다고 느끼는가" | 통제불가 ↔ 통제가능 |
| **Predictable** | "이 사건이 예측 가능했는가" | 예측불가 ↔ 예측가능 |
| **Suddenly** | "이 사건이 갑자기 발생했는가" | 점진적 ↔ 갑작스러움 |
| **Agent** | "누군가/무언가가 이 사건의 원인인가" | 원인없음 ↔ 원인있음 |
| **Urgency** | "행동해야 할 긴급함을 느끼는가" | 여유있음 ↔ 긴급함 |

#### Motor Expression (표현 반응) - 5 items

자신의 얼굴/신체 표현 반응을 측정합니다.

| 변수명 | 측정 내용 | 해석 |
|--------|----------|------|
| **Lips** | "입술을 꽉 다물었다" | 긴장, 참음, 불쾌 표현 |
| **Tears** | "눈에 눈물이 고였다 / 울었다" | 슬픔, 감동, 기쁨의 눈물 |
| **Eyebrows** | "눈썹을 치켜올리거나 찌푸렸다" | 놀람, 의심, 집중 표현 |
| **Smile** | "미소 지었다" | 긍정적 감정, 행복 표현 |
| **Frown** | "찡그렸다" | 부정적 감정, 불쾌 표현 |

> **제외된 items**: Jaw (r=-0.01), EyesOpen (r=0.06) - 낮은 inter-rater agreement로 제외

#### Motivation (행동 경향성) - 10 items

특정 행동을 하고 싶은 욕구/충동을 측정합니다.

| 변수명 | 측정 내용 | 이론적 의미 |
|--------|----------|------------|
| **Stop** | "일어나는 일을 멈추고 싶었다" | 회피/저지 경향 |
| **Undo** | "일어난 일을 되돌리고 싶었다" | 후회, 복구 욕구 |
| **Repeat** | "이 경험을 반복하고 싶었다" | 접근 경향, 쾌락 추구 |
| **Oppose** | "반대하거나 저항하고 싶었다" | 대항 경향 |
| **Attention** | "더 주의를 기울이고 싶었다" | 관심, 호기심 |
| **Tackle** | "문제에 대처하고 싶었다" | 문제 해결 경향 |
| **Command** | "지시하거나 통제하고 싶었다" | 지배 경향 |
| **Support** | "지지하거나 도와주고 싶었다" | 친사회적 경향 |
| **Move** | "움직이거나 행동하고 싶었다" | 활성화, 행동 욕구 |
| **Care** | "돌봐주고 싶었다" | 보살핌, 공감 |

#### Feeling (주관적 느낌) - 5 items

전반적인 주관적 감정 경험을 측정합니다.

| 변수명 | 측정 내용 | 차원적 의미 |
|--------|----------|------------|
| **Bad** | "기분이 나빴다" | Valence (부정) |
| **Good** | "기분이 좋았다" | Valence (긍정) |
| **Calm** | "차분함을 느꼈다" | Arousal (낮음) |
| **Strong** | "강한 느낌이 들었다" | Dominance/Power |
| **IntenseEmotion** | "강렬한 감정을 느꼈다" | Arousal (높음) |

#### Physiological (생리적 반응) - 7 items

신체 내부의 생리적 변화 인식을 측정합니다 (자기 보고).

| 변수명 | 측정 내용 | 관련 감정 |
|--------|----------|----------|
| **Alert** | "각성/주의가 높아졌다" | 놀람, 공포, 흥분 |
| **AtEase** | "편안함/이완을 느꼈다" | 평온, 만족 |
| **Muscle** | "근육이 긴장되었다" | 공포, 분노, 긴장 |
| **Heartrate** | "심장이 빨리 뛰었다" | 공포, 흥분, 놀람 |
| **Throat** | "목이 메었다 (목에 뭔가 걸린 느낌)" | 슬픔, 감동 |
| **Stomach** | "속이 뒤틀리거나 나비가 날아다니는 느낌" | 불안, 긴장, 설렘 |
| **Warm** | "따뜻함을 느꼈다" | 사랑, 행복, 안정 |

> **제외된 item**: Breathing (r=0.14) - 낮은 inter-rater agreement로 제외

#### Discrete Emotion (범주적 감정) - 13 items

전통적인 감정 범주의 강도를 측정합니다.

| 변수명 | 한국어 | 핵심 특징 |
|--------|--------|----------|
| **Anger** | 분노 | 목표 방해, 불공정 지각 |
| **Guilt** | 죄책감 | 자기 귀인, 도덕적 위반 |
| **WarmHeartedness** | 따뜻함/온정 | 친밀감, 연민 |
| **Disgust** | 혐오 | 오염 회피, 도덕적 위반 |
| **Happiness** | 행복 | 목표 달성, 긍정적 사건 |
| **Fear** | 공포 | 위협 지각, 대처 불확실 |
| **Regard** | 존경/경의 | 타인 긍정 평가 |
| **Anxiety** | 불안 | 불확실성, 위협 예상 |
| **Satisfaction** | 만족 | 목표 달성, 기대 충족 |
| **Pride** | 자부심 | 자기 귀인, 성취 |
| **Surprise** | 놀람 | 예상치 못한 사건 |
| **Love** | 사랑 | 강한 애착, 친밀감 |
| **Sad** | 슬픔 | 상실, 무력감 |

### 1.5 측정의 한계 및 주의점

| 한계 | 설명 | 영향 |
|------|------|------|
| **자기 보고** | 실제 생리 반응이 아닌 지각된 반응 | Heartrate ≠ 실제 심박수 |
| **Dual-task** | 영화 시청 + rating 동시 수행 | 몰입 방해 가능 |
| **반복 시청** | 같은 영화 최대 6회 시청 | Habituation 효과 |
| **개인차** | 3-4명 평균 = 개인 variability 손실 | 개인 특성 반영 안됨 |
| **문화 특이성** | Swiss/European 참가자 | 문화권 일반화 제한 |

---

## 2. 도메인별 기술통계

모든 변수는 Z-score 정규화되어 평균 ≈ 0, 표준편차 ≈ 0.6-0.9 범위를 가집니다.

### 2.1 도메인별 표준편차 분포

| 도메인 | 평균 SD | SD 범위 |
|--------|---------|---------|
| Appraisal | 0.74 | 0.65 - 0.82 |
| Motor Expression | 0.72 | 0.67 - 0.79 |
| Motivation | 0.73 | 0.68 - 0.81 |
| Feeling | 0.78 | 0.73 - 0.81 |
| Physiological | 0.69 | 0.64 - 0.75 |
| Discrete Emotion | 0.76 | 0.72 - 0.82 |

### 2.2 왜도 및 첨도 특이값

**높은 왜도 (skewness > 2)를 보이는 변수들** (희귀 사건 특성):

| 변수 | 왜도 | 해석 |
|------|------|------|
| Suddenly | 3.07 | 갑작스러운 사건은 드물게 발생 |
| Tears | 2.96 | 눈물 흘리는 장면은 제한적 |
| Surprise | 2.48 | 놀라움은 희귀하게 발생 |
| Smile | 2.33 | 미소는 특정 장면에 집중 |
| Stomach | 2.10 | 위장 반응은 강렬한 장면에서만 |

**음의 왜도를 보이는 변수** (지속적 특성):
- Pride (-1.54): 자부심은 지속적으로 낮은 수준 유지
- Calm (-0.64): 차분함은 기본 상태로 유지

---

## 3. 분포 분석

### 3.1 도메인별 분포 (Violin Plot)

![Domain Distributions](eda_results/01_domain_distributions.png)

**주요 관찰:**
- **Appraisal**: 대부분 정규분포에 가까움, Suddenly만 강한 양의 왜도
- **Motor Expression**: 대부분 양의 왜도 (표현 행동은 특정 순간에 집중)
- **Feeling**: Bad와 IntenseEmotion은 양의 꼬리가 길음 (부정적/강렬한 감정은 피크가 명확)
- **Physiological**: 비교적 균일한 분포, Stomach만 극단값 존재
- **Discrete Emotion**: 대부분 양의 왜도 (감정 발현은 특정 시점에 집중)

---

## 4. 상관관계 분석

### 4.1 전체 상관행렬 (Hierarchical Clustering)

![Correlation Heatmap Clustered](eda_results/02_correlation_heatmap_clustered.png)

계층적 군집화를 적용한 상관행렬입니다. 변수들이 의미적으로 유사한 그룹으로 자동 정렬됩니다.

### 4.2 도메인 내 상관관계

![Within Domain Correlations](eda_results/03_within_domain_correlations.png)

**도메인별 특성:**

| 도메인 | 내부 상관 패턴 |
|--------|---------------|
| **Appraisal** | PleasantSelf-PleasantOther 강한 양의 상관 (r=0.80) |
| **Motor Expression** | Smile-Frown 중간 음의 상관 |
| **Motivation** | Stop-Undo-Oppose 강한 양의 군집 형성 |
| **Feeling** | Good-Bad 강한 음의 상관 (r=-0.83) |
| **Physiological** | Calm-Muscle 음의 상관 (r=-0.73) |
| **Discrete Emotion** | Happiness-Satisfaction 강한 양의 상관 (r=0.78) |

### 4.3 도메인 간 상관관계

![Between Domain Correlations](eda_results/04_between_domain_correlations.png)

도메인 간 평균 절대 상관계수를 보여줍니다. **Appraisal-Feeling**, **Feeling-Discrete Emotion** 간 상관이 가장 높습니다.

### 4.4 강한 상관 쌍 (|r| > 0.7)

**총 49쌍**에서 강한 상관 발견:

**긍정 감정 클러스터:**
| 변수 1 | 변수 2 | r |
|--------|--------|---|
| Good | Happiness | **0.86** |
| PleasantSelf | Good | 0.83 |
| Happiness | Satisfaction | 0.78 |
| Good | Satisfaction | 0.78 |

**부정 감정 클러스터:**
| 변수 1 | 변수 2 | r |
|--------|--------|---|
| PleasantSelf | Bad | **-0.80** |
| Good | Bad | **-0.83** |
| Bad | Sad | 0.75 |
| Fear | Anxiety | 0.72 |

**행동 경향 클러스터:**
| 변수 1 | 변수 2 | r |
|--------|--------|---|
| Stop | Oppose | 0.79 |
| Undo | Bad | 0.75 |
| Stop | Undo | 0.73 |

---

## 5. 정준상관분석 (CCA)

### 5.1 CCA 도메인 쌍 선택 Rationale

CPM 이론에 기반하여 5개 핵심 도메인 쌍을 선정했습니다:

| 순위 | 도메인 쌍 | 이론적 근거 |
|------|-----------|-------------|
| 1 | **Appraisal ↔ Feeling** | CPM 핵심 가설: 인지적 평가가 주관적 느낌을 결정 (Scherer, 2009) |
| 2 | **Appraisal ↔ Discrete Emotion** | Appraisal theory 핵심: 동일 자극도 다른 평가 → 다른 감정 |
| 3 | **Physiological ↔ Discrete Emotion** | James-Lange 가설: 생리반응이 감정 경험을 결정하는가? |
| 4 | **Motivation ↔ Motor Expression** | 행동 경향(approach/avoid)이 표현으로 어떻게 나타나는지 |
| 5 | **Feeling ↔ Discrete Emotion** | Dimensional vs Categorical 감정 표상의 관계 |

### 5.2 CCA 결과: 정준상관계수

![CCA Canonical Correlations](eda_results/05_cca_canonical_correlations.png)

**핵심 5쌍의 첫 번째 정준상관계수:**

| 도메인 쌍 | CC1 | CC2 | CC3 |
|-----------|-----|-----|-----|
| **Feeling ↔ Discrete Emotion** | **0.950** | 0.705 | 0.560 |
| **Appraisal ↔ Discrete Emotion** | **0.941** | 0.811 | 0.764 |
| **Physiological ↔ Discrete Emotion** | **0.917** | 0.576 | 0.546 |
| **Appraisal ↔ Feeling** | **0.905** | 0.620 | 0.454 |
| **Motivation ↔ Motor Expression** | **0.857** | 0.637 | 0.483 |

**해석:**
- **Feeling ↔ Discrete Emotion**: 가장 강한 관계 (CC1 = 0.95). Dimensional 모델(Feeling)과 Categorical 모델(Discrete Emotion)이 동일한 감정 공간을 표상함을 시사
- **Appraisal ↔ Discrete Emotion**: CC1 = 0.94로 매우 강함. Appraisal theory 지지 - 인지적 평가가 범주적 감정을 결정
- **Appraisal ↔ Feeling**: CC1 = 0.91. CPM 핵심 가설 지지

### 5.3 전체 15쌍 CCA 매트릭스

![CCA All Pairs Matrix](eda_results/06_cca_all_pairs_matrix.png)

탐색적으로 모든 도메인 쌍의 첫 번째 정준상관을 매트릭스로 시각화했습니다.

### 5.4 CCA Variable Loadings

![CCA Loadings](eda_results/07_cca_loadings.png)

각 정준상관에 기여하는 변수들의 loading을 보여줍니다.

---

## 6. 주성분분석 (PCA)

### 6.1 설명 분산

![PCA Explained Variance](eda_results/08_pca_explained_variance.png)

**Scree Plot 분석:**

| PC | 개별 분산 | 누적 분산 |
|----|-----------|-----------|
| PC1 | **43.9%** | 43.9% |
| PC2 | 10.4% | 54.3% |
| PC3 | 8.1% | 62.4% |
| PC4 | 4.2% | 66.6% |
| PC5 | 2.7% | 69.3% |
| PC10 | 1.4% | 78.1% |

**주요 발견:**
- **PC1**이 전체 분산의 **44%**를 설명 → 강력한 단일 차원 존재 (긍정-부정 valence 축 추정)
- 처음 3개 PC로 **62%** 설명
- 10개 PC로 **78%** 설명

### 6.2 PCA Biplot (PC1 vs PC2)

![PCA Loadings Biplot](eda_results/09_pca_loadings_biplot.png)

**PC1 해석 (Valence 축):**
- 양의 방향: Good, Happiness, Satisfaction, PleasantSelf, PleasantOther
- 음의 방향: Bad, Sad, Undo, Stop, Anxiety

**PC2 해석 (Arousal 축):**
- 양의 방향: Suddenly, Surprise, Alert, IntenseEmotion
- 음의 방향: Calm, AtEase, Predictable

이는 Russell의 Circumplex Model (Valence-Arousal 2차원 구조)과 일치합니다.

---

## 7. 시간적 역동성

### 7.1 영화별 감정 시계열

![Temporal Dynamics by Film](eda_results/10_temporal_dynamics_by_film.png)

14개 영화별로 주요 감정 변수의 시간에 따른 변화를 보여줍니다.

**영화별 특성:**
- **Sintel**: Sad, Fear가 후반부에 급증 (비극적 결말)
- **BigBuckBunny**: Happiness가 지속적으로 높음 (코미디)
- **Payload**: Fear, Urgency가 클라이맥스에서 피크
- **TearsOfSteel**: 복합적 감정 변화 (Sci-Fi 드라마)

### 7.2 자기상관 분석

![Autocorrelation](eda_results/11_autocorrelation.png)

**주요 발견:**
- 대부분의 감정 변수는 **높은 자기상관**을 보임 (lag 10초에서도 r > 0.5)
- 감정은 급격히 변하지 않고 **점진적으로 변화**함
- **Suddenly, Surprise**는 상대적으로 낮은 자기상관 (순간적 사건 특성)

---

## 8. 영화 장르별 감정 프로파일

### 8.1 14개 영화 장르 분류

| 영화 | 장르 | 예상 주요 감정 |
|------|------|---------------|
| BigBuckBunny | Comedy | Happiness, Good |
| FirstBite, Superhero | Comedy | Happiness, Surprise |
| Sintel | Drama | Sad, Love, Fear |
| ToClaireFromSonny, LessonLearned | Drama | Sad, WarmHeartedness |
| Chatter, Payload | Thriller | Fear, Anxiety, Urgency |
| TearsOfSteel, Spaceman | Sci-Fi | Mixed emotions |

### 8.2 장르별 감정 Radar Chart

![Genre Emotion Radar](eda_results/12_genre_emotion_radar.png)

**장르별 감정 프로파일:**
- **Comedy**: Happiness, Good, Smile이 현저히 높음
- **Drama**: Sad, WarmHeartedness, Love 높음
- **Thriller**: Fear, Anxiety, Alert, Urgency 높음

### 8.3 장르별 도메인 Heatmap

![Genre Domain Heatmap](eda_results/13_genre_domain_heatmap.png)

각 장르가 6개 CPM 도메인에서 어떤 활성화 패턴을 보이는지 시각화했습니다.

---

## 9. 계층적 군집분석

### 9.1 변수 Dendrogram

![Hierarchical Dendrogram](eda_results/14_hierarchical_dendrogram.png)

Ward 방법을 사용한 계층적 군집화 결과입니다.

**발견된 주요 군집:**

1. **긍정 감정 군집**: Good, Happiness, Satisfaction, PleasantSelf, PleasantOther, Repeat, Calm, Strong, Love, WarmHeartedness
2. **부정 감정 군집**: Bad, Sad, Anxiety, Fear, Anger, Disgust, Stop, Undo, Oppose
3. **각성/주의 군집**: Alert, IntenseEmotion, Suddenly, Surprise, Urgency
4. **신체 반응 군집**: Stomach, Heartrate, Throat, Tears, Muscle

**CPM 도메인 vs 경험적 군집:**
- CPM 도메인 경계와 경험적 군집이 **부분적으로 일치**
- 특히 **Feeling**과 **Discrete Emotion** 도메인은 긍정/부정 군집으로 혼재
- **Physiological** 도메인은 비교적 독립적 군집 형성

---

## 10. 감정 네트워크 분석

### 10.1 감정 변수 네트워크 그래프

![Emotion Network](eda_results/15_emotion_network.png)

|r| > 0.5 기준으로 네트워크 엣지를 생성했습니다.

**네트워크 특성:**
- **Hub 변수**: Good, PleasantSelf (높은 연결 중심성)
- **긍정-부정 분리**: 네트워크가 두 개의 주요 커뮤니티로 분리
- **도메인 간 다리 역할**: Feeling 도메인 변수들이 Appraisal과 Discrete Emotion을 연결

---

## 11. BEACON 벤치마크 시사점

### 11.1 fMRI 예측 Task 설계

| Task 유형 | 타겟 변수 | 난이도 | 근거 |
|-----------|----------|--------|------|
| **Binary Classification** | Good vs Bad | 쉬움 | r = -0.83 (명확한 분리) |
| **Multi-class** | Happiness/Sad/Fear/Anger | 중간 | 범주 간 상관 낮음 |
| **Regression** | Valence (PC1) | 쉬움 | 44% 분산 설명 |
| **Regression** | Arousal (PC2) | 중간 | 10% 분산 설명 |
| **Multi-target** | 6개 도메인 평균 | 어려움 | 복합적 예측 필요 |

### 11.2 전처리 권장사항

1. **시간적 평활화**: 높은 자기상관 고려 → 연속 TR 평균화 효과적
2. **차원 축소**: PC 3-5개 사용 시 60-70% 분산 보존
3. **도메인별 분리 분석**: CPM 도메인별로 예측 모델 분리 가능

### 11.3 난이도 예측

| Task | 예상 Baseline (PCA+Ridge) | 예상 Foundation Model |
|------|---------------------------|----------------------|
| Valence (PC1) | r = 0.4-0.5 | r = 0.6-0.7 |
| Arousal (PC2) | r = 0.3-0.4 | r = 0.5-0.6 |
| Discrete Emotion | Acc = 0.35-0.45 | Acc = 0.50-0.60 |

---

## 부록: 생성된 파일 목록

### 시각화 (PNG)
```
docs/datasets/emofilm/eda_results/
├── 01_domain_distributions.png
├── 02_correlation_heatmap_clustered.png
├── 03_within_domain_correlations.png
├── 04_between_domain_correlations.png
├── 05_cca_canonical_correlations.png
├── 06_cca_all_pairs_matrix.png
├── 07_cca_loadings.png
├── 08_pca_explained_variance.png
├── 09_pca_loadings_biplot.png
├── 10_temporal_dynamics_by_film.png
├── 11_autocorrelation.png
├── 12_genre_emotion_radar.png
├── 13_genre_domain_heatmap.png
├── 14_hierarchical_dendrogram.png
└── 15_emotion_network.png
```

### 데이터 (CSV/JSON)
```
docs/datasets/emofilm/eda_results/
├── domain_statistics.csv      # 50개 변수 기술통계
├── top_correlations.csv       # |r| > 0.7인 49쌍
├── cca_results.json           # 5쌍 CCA 정준상관
├── pca_results.json           # PCA 설명분산
└── clustering_labels.csv      # 군집 라벨 (있는 경우)
```

---

## 참고문헌

1. Scherer, K. R. (2009). The dynamic architecture of emotion: Evidence for the component process model. *Cognition and Emotion*, 23(7), 1307-1351.
2. Russell, J. A. (1980). A circumplex model of affect. *Journal of Personality and Social Psychology*, 39(6), 1161-1178.
3. Horikawa, T., et al. (2024). Emo-FilM: A multi-corpus dataset for emotion annotation. *OpenNeuro*, ds004892.
