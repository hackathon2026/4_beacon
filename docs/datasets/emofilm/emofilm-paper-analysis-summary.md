# Emo-FilM 원본 논문 분석 요약

> **원본 논문**: Morgenroth, E., Moia, S., Vilaclara, L. et al. (2025). Emo-FilM: A multimodal dataset for affective neuroscience using naturalistic stimuli. *Scientific Data*, Nature.
>
> **목적**: 원본 논문의 분석 방법과 저자들의 해석을 정확하게 정리

---

## 목차

1. [연구 개요](#1-연구-개요)
2. [데이터 수집 방법론](#2-데이터-수집-방법론)
3. [저자들이 수행한 분석](#3-저자들이-수행한-분석)
4. [저자들의 핵심 해석](#4-저자들의-핵심-해석)
5. [논문에서 수행하지 않은 분석](#5-논문에서-수행하지-않은-분석)
6. [데이터 품질 및 한계](#6-데이터-품질-및-한계)

---

## 1. 연구 개요

### 1.1 연구 목표

Emo-FilM(Emotion research using Films and fMRI)은 다음을 제공하기 위해 설계되었습니다:

```
┌────────────────────────────────────────────────────────────┐
│  기존 Film fMRI 데이터셋의 Gap                               │
│  ─────────────────────────────────────────────────────────  │
│  • Emotion annotation 부재 또는 빈약                         │
│  • 이론 기반 없이 단순 valence-arousal만 측정                 │
│  • "묘사된 감정"만 있고 "경험된 감정" 없음                     │
│                                                            │
│                         ↓                                  │
│                                                            │
│  Emo-FilM의 해결책                                          │
│  ─────────────────────────────────────────────────────────  │
│  • CPM 이론 기반 50개 emotion items                         │
│  • 시청자가 "경험한" 감정 (자기보고)                          │
│  • 1Hz 연속 annotation + fMRI validation                   │
└────────────────────────────────────────────────────────────┘
```

### 1.2 이론적 기반: Component Process Model (CPM)

저자들은 Klaus Scherer의 CPM을 채택했습니다.

**왜 CPM인가?**

| 모델 | 문제점 | CPM의 장점 |
|------|--------|-----------|
| Valence-Arousal | 2차원으로 감정의 풍부함 표현 불가 | 5개 component로 다차원 표상 |
| Basic Emotions | 6개 범주로 미묘한 감정 구분 어려움 | 50개 items로 세밀한 구분 |
| 신경과학 전통 | 이론 없이 데이터 중심 | 이론-뇌 연결 연구 가능 |

**CPM 5 Components:**

| Component | 설명 | 예시 items |
|-----------|------|-----------|
| **Appraisal** | 자극에 대한 인지적 평가 | Pleasant, Controlled, Sudden |
| **Motivation** | 행동 경향성 (접근/회피) | Stop, Undo, Repeat |
| **Expression** | 외적 표현 반응 | Smile, Frown, Tears |
| **Physiology** | 신체 반응 인식 | Heartrate, Stomach, Muscle |
| **Feeling** | 주관적 감정 경험 | Good, Bad, Calm, Intense |

+ **Discrete Emotions**: 13개 범주적 감정 (Happiness, Fear, Anger 등)

---

## 2. 데이터 수집 방법론

### 2.1 Annotation Study (44명)

| 항목 | 내용 |
|------|------|
| 참가자 | 44명 (23 female), 평균 25.3세 |
| 수행 방식 | 원격 (COVID-19 기간) |
| 도구 | CARMA 소프트웨어 (마우스 슬라이더) |
| Sampling rate | **1 Hz** |

**핵심 절차:**

```
1회 시청 = 1개 item만 rating
─────────────────────────────────────────────
참가자 A:
├── Joy로 Film 1~16 시청 (1차 시청)
├── Fear로 Film 1~16 시청 (2차 시청, 같은 영화!)
├── Anger로 Film 1~16 시청 (3차 시청)
├── ... (총 6개 items)
└── 같은 영화를 최대 6번 시청
─────────────────────────────────────────────
```

**Consensus 계산:**
1. 각 rater의 annotation → z-score 정규화
2. Outlier 제거 (|z| > 15)
3. 편차 큰 rater 제거 (제거 시 mean r이 0.20↑ 증가하면)
4. 남은 3-4명의 평균 = **consensus annotation**

### 2.2 fMRI Study (30명)

| 항목 | 내용 |
|------|------|
| 참가자 | 30명 (18 female), 평균 25.8세 |
| 세션 | 4 sessions, 각 ~2시간 |
| Films | 14개 (신뢰도 낮은 2개 제외) |
| TR | 1.3초 |
| 해상도 | 2.5 × 2.5 × 2.5 mm |

**중요**: Annotation study 참가자 44명 ≠ fMRI study 참가자 30명 (완전히 다른 사람들)

### 2.3 Validation Study (fMRI 후)

| 항목 | 내용 |
|------|------|
| 목적 | fMRI 샘플이 consensus annotation과 일치하는지 검증 |
| 방법 | fMRI 후, 선정된 clips (~7초) 시청 후 5개 items 평가 |
| Clips 수 | 292개 (전체의 ~20.5%) |
| 참가자 | fMRI 참가자 30명 |

---

## 3. 저자들이 수행한 분석

### 3.1 Inter-rater Agreement 분석

**저자들이 측정한 것:**
- 같은 item에 대해 여러 raters가 얼마나 일치하는가?

**전체 결과:**

| 지표 | 값 |
|------|-----|
| **전체 평균** | **r = 0.39** |
| Film별 범위 | 0.29 ~ 0.54 |
| Item별 범위 | 0.21 ~ 0.60 |

**Item별 Agreement:**

| 순위 | Agreement가 높은 items (r > 0.45) | Agreement가 낮은 items (r < 0.25) |
|------|----------------------------------|----------------------------------|
| 예시 | PleasantOther (0.58), Good, Pleasant | Jaw (-0.01), EyesOpen (0.06), Breathing (0.14) |

**CPM Component별 Agreement (저자 제시 순위):**

```
              Agreement (r)
              0.0    0.2    0.4    0.6
              ├──────┼──────┼──────┤
Appraisal     ├──────────────■────┤  ← 가장 높음
Feeling       ├──────────────■────┤  ← 높음
Discrete      ├────────────■──────┤  ← 중간
Motivation    ├──────────■────────┤  ← 중간-낮음
Expression    ├────────■──────────┤  ← 낮음
Physiology    ├──────■────────────┤  ← 가장 낮음
```

### 3.2 fMRI Validation 분석

**저자들이 측정한 것:**
- fMRI 참가자들의 사후 평가가 독립적인 consensus annotation과 일치하는가?

**결과:**

| 지표 | 값 |
|------|-----|
| **평균 상관** | **r = 0.41** |
| 범위 | 0.08 (Regard) ~ 0.70 (Stop) |

**흥미로운 발견:**
- fMRI validation (r = 0.41) > Annotation inter-rater (r = 0.39)
- 저자 해석: Consensus가 개인 noise를 평균화하여 더 신뢰할 수 있음

**Item별 패턴:**
```
Annotation에서 agreement 낮은 item
       ↓
fMRI validation에서도 agreement 낮음

상관: r = 0.63
```

### 3.3 MRI Quality Control

**도구:** MRIQC v0.16.1

**Functional (BOLD) 품질:**

| 지표 | 값 | 해석 |
|------|-----|------|
| Mean FD | **0.16 mm** (SD = 0.10) | 낮은 움직임 (양호) |
| FD 범위 | 0.09 ~ 0.55 mm | |
| tSNR | 높음 | 양호한 시간적 신호 |

**Film vs Resting-state 움직임:**

| 조건 | Mean FD |
|------|---------|
| Film | 0.17 mm |
| Rest | 0.12 mm |
| 차이 | t(448) = 2.72, p < 0.01 |

**의외의 발견:** Film에서 움직임이 더 많음 (기존 연구와 반대)
- 저자 추정: 감정적 반응이 신체 움직임 유발?

---

## 4. 저자들의 핵심 해석

### 4.1 CPM Component별 Agreement 차이의 의미

**저자들의 해석:**

> "Appraisal과 Feeling은 상대적으로 높은 agreement를 보인다. 이는 인지적 평가와 주관적 느낌이 **공유된(shared)** 특성을 가짐을 시사한다."

> "Physiology와 Expression은 낮은 agreement를 보인다. 이는 신체 반응과 표현이 **개인 고유(individual-specific)** 특성을 가짐을 시사한다."

```
┌─────────────────────────────────────────────────────┐
│  저자들의 CPM 해석                                    │
├─────────────────────────────────────────────────────┤
│                                                     │
│   공유된 (Shared)              개인 고유 (Individual)│
│   ────────────────            ────────────────────  │
│   • Appraisal                 • Physiology          │
│   • Feeling                   • Expression          │
│                                                     │
│   "같은 영화를 보면              "같은 영화를 봐도     │
│    비슷하게 평가하고              신체 반응과 표현은   │
│    비슷하게 느낀다"               개인마다 다르다"     │
│                                                     │
└─────────────────────────────────────────────────────┘
```

**이론적 일관성:**
- 저자들은 이 결과가 CPM 이론과 일치한다고 주장
- Appraisal → Feeling은 자극에 의해 결정되므로 공유됨
- Physiology/Expression은 개인의 반응 양식에 의존하므로 개인차가 큼

### 4.2 Validation 결과의 의미

**저자들의 해석:**

> "fMRI validation agreement (r = 0.41)가 annotation inter-rater agreement (r = 0.39)보다 높다. 이는 consensus annotation이 **개인 noise를 효과적으로 줄였음**을 의미한다."

```
Annotation Study (44명)         fMRI Study (30명)
       ↓                              ↓
Individual Ratings              Clip-based Ratings
(개인별 편차 존재)               (다른 사람들)
       ↓                              ↓
  Consensus                      vs Consensus
  r = 0.39                         r = 0.41
  (inter-rater)                   (vs consensus)
       ↓
   "Consensus가 noise를 줄여
    더 일반화 가능한 annotation 제공"
```

### 4.3 데이터셋의 한계 인정

**저자들이 명시적으로 인정한 한계:**

| 한계 | 저자들의 설명 |
|------|-------------|
| **Annotators ≠ fMRI Subjects** | 44명 ≠ 30명, 완전히 다른 사람들 |
| **가정** | "평균적인 사람이라면 비슷한 감정 반응을 보일 것" |
| **Validation 범위** | 전체의 ~20.5%만 clips로 검증 |
| **사후 평가** | 스캔 중이 아니라 스캔 후 회상 기반 |

**저자들의 입장:**
> "Consensus annotation은 **'대표적/평균적 정서 반응'**을 제공한다. 이는 완벽한 '개인의 경험'은 아니지만, 합리적인 proxy로 사용할 수 있다."

---

## 5. 논문에서 수행하지 않은 분석

**중요**: 원본 논문은 **데이터 품질 검증**에 초점을 맞추었으며, annotation 데이터 자체에 대한 심층 분석은 수행하지 않았습니다.

### 수행되지 않은 분석 목록

| 분석 유형 | 설명 | 우리 EDA에서 수행 여부 |
|----------|------|---------------------|
| **50×50 상관행렬** | 모든 item 쌍의 상관관계 | ✅ 수행 |
| **도메인 간 CCA** | Canonical Correlation Analysis | ✅ 수행 |
| **PCA** | 차원 축소, latent 구조 발견 | ✅ 수행 |
| **Hierarchical Clustering** | 변수 군집화 | ✅ 수행 |
| **Temporal Dynamics** | 시간에 따른 감정 변화 패턴 | ✅ 수행 |
| **Genre-based Analysis** | 영화 장르별 감정 프로파일 | ✅ 수행 |
| **Network Analysis** | 감정 네트워크 구조 | ✅ 수행 |

### 왜 이 분석들이 수행되지 않았나?

**논문의 초점:**
- Scientific Data 저널의 특성상 **데이터 기술(description)**과 **품질 검증(validation)**에 집중
- 데이터를 **활용한 연구**는 향후 연구자들에게 맡김

**우리 EDA의 기여:**
```
┌─────────────────────────────────────────────────────┐
│  원본 논문                                           │
│  ──────────                                         │
│  "이 데이터의 품질은 검증되었다.                       │
│   연구자들이 활용하길 바란다."                         │
│                                                     │
│                    ↓                               │
│                                                     │
│  우리 EDA                                           │
│  ────────                                          │
│  "이 데이터의 구조는 이렇다.                          │
│   CPM 이론과 이렇게 연결된다.                         │
│   fMRI 예측 task는 이렇게 설계할 수 있다."            │
└─────────────────────────────────────────────────────┘
```

---

## 6. 데이터 품질 및 한계

### 6.1 저자들이 제시한 품질 지표

| 지표 | 값 | 해석 |
|------|-----|------|
| Inter-rater agreement | r = 0.39 | 중간 수준 (emotion 연구에서 일반적) |
| fMRI validation | r = 0.41 | Consensus 신뢰성 확인 |
| Mean FD | 0.16 mm | 낮은 움직임 |
| 제외 items | 5개 | r < 0.15인 items 제외 |
| 제외 films | 2개 | r < 0.25인 films 제외 |

### 6.2 주의해야 할 한계

| 한계 | 영향 | 대응 방안 |
|------|------|----------|
| **Annotators ≠ fMRI Subjects** | 개인 경험 mismatch 가능 | Noise ceiling을 보수적으로 설정 |
| **반복 시청 효과** | 직접 검증되지 않음 | 주의하여 해석 |
| **Item 순서 효과** | 언급 없음, bias 가능 | 주의하여 해석 |
| **자기보고** | Physiology ≠ 실제 반응 | 제한적 해석 |
| **원격 annotation** | 환경 통제 부족 | 품질 관리로 보완됨 |

### 6.3 저자들의 권장 사용법

> "Emo-FilM은 emotion과 뇌 활동의 관계를 연구하기 위한 풍부한 자원을 제공한다. 연구자들은 특정 item을 선택하거나, component별로 분석하거나, 전체 50개 item을 활용할 수 있다."

---

## 요약

### 저자들이 한 것

1. **데이터 수집**: 44명 annotation + 30명 fMRI
2. **품질 검증**: Inter-rater agreement, fMRI validation, MRI QC
3. **이론적 프레임워크 제공**: CPM 기반 50개 items

### 저자들의 핵심 주장

1. Appraisal/Feeling은 **공유된** 특성 (높은 agreement)
2. Physiology/Expression은 **개인 고유** 특성 (낮은 agreement)
3. Consensus annotation은 **신뢰할 수 있는 proxy** (validation r = 0.41)

### 저자들이 하지 않은 것

- 50개 item 간의 상관/구조 분석
- 도메인 간 관계 분석 (CCA)
- 차원 축소/군집화
- 시간적/장르별 패턴 분석

→ 이것들이 **우리 EDA의 기여점**입니다.

---

## 참고문헌

- Morgenroth, E., Moia, S., Vilaclara, L. et al. (2025). Emo-FilM: A multimodal dataset for affective neuroscience using naturalistic stimuli. Scientific Data, Nature.
- Scherer, K. R. (2009). The dynamic architecture of emotion: Evidence for the component process model. Cognition and Emotion, 23(7), 1307-1351.
- Fontaine, J. R. J., Scherer, K. R., & Soriano, C. (2013). Components of emotional meaning: A sourcebook. Oxford University Press.
