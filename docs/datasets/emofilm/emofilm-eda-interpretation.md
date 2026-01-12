# Emo-FilM Emotion Annotation EDA 결과 해석

> **목적**: EDA 결과를 신경과학적/심리학적 맥락에서 심층 해석
> **참조**: `emofilm-emotion-eda-comprehensive.md` (EDA 결과), `emofilm-paper-analysis-summary.md` (원본 논문)

---

## 목차

1. [서론](#1-서론)
2. [상관관계 분석 해석](#2-상관관계-분석-해석)
3. [정준상관분석 (CCA) 해석](#3-정준상관분석-cca-해석)
4. [주성분분석 (PCA) 해석](#4-주성분분석-pca-해석)
5. [계층적 군집분석 해석](#5-계층적-군집분석-해석)
6. [시간적 역동성 해석](#6-시간적-역동성-해석)
7. [장르별 감정 프로파일 해석](#7-장르별-감정-프로파일-해석)
8. [원본 논문과의 비교](#8-원본-논문과의-비교)
9. [BEACON 벤치마크 시사점](#9-beacon-벤치마크-시사점)
10. [결론](#10-결론)

---

## 1. 서론

### 1.1 EDA 수행 목적

원본 Emo-FilM 논문은 **데이터 품질 검증**에 초점을 맞추었습니다. 본 EDA는 한 걸음 더 나아가:

1. **50개 emotion items의 구조적 관계** 분석
2. **CPM 도메인 간 관계**를 정량적으로 검증
3. **신경과학적 이론**과의 연결점 발견
4. **fMRI 예측 task 설계**를 위한 기초 자료 제공

### 1.2 분석 범위 요약

| 분석 | 발견 | 참조 |
|------|------|------|
| 상관분석 | 49쌍에서 \|r\| > 0.7 | Fig 02-04 |
| CCA | Feeling ↔ Discrete CC1 = 0.95 | Fig 05-07 |
| PCA | PC1이 44% 분산 설명 (Valence) | Fig 08-09 |
| Clustering | 긍정/부정 군집 명확히 분리 | Fig 14 |
| Temporal | 높은 자기상관 (점진적 변화) | Fig 10-11 |
| Genre | Comedy→Happiness, Thriller→Fear | Fig 12-13 |

---

## 2. 상관관계 분석 해석

### 2.1 강한 양의 상관 클러스터

#### 긍정 감정 네트워크

```
Good (0.86) ←→ Happiness (0.78) ←→ Satisfaction
  ↑                                      ↑
  │ (0.83)                         (0.78)│
  ↓                                      ↓
PleasantSelf (0.79) ←──────────────→ Repeat
```

| 변수 쌍 | r | 해석 |
|--------|---|------|
| Good ↔ Happiness | **0.86** | 주관적 느낌과 범주적 감정의 강한 수렴 |
| PleasantSelf ↔ Good | 0.83 | "나에게 즐거운" 평가 → 좋은 기분 |
| Happiness ↔ Satisfaction | 0.78 | 긍정 감정의 공동 발현 |

**신경과학적 시사점:**
- 이 변수들은 **보상 회로(reward circuit)**와 관련
- **vmPFC (ventromedial prefrontal cortex)**: 가치 평가, 긍정적 감정
- **NAcc (Nucleus Accumbens)**: 쾌락, 보상 예측
- fMRI에서 이 변수들의 공변량이 vmPFC-NAcc 활성화와 상관될 가능성 높음

#### 부정 감정 네트워크

```
Bad (0.75) ←→ Sad (0.72) ←→ Anxiety (0.72) ←→ Fear
  ↑
  │ (0.75)
  ↓
Undo ←→ Stop (0.79) ←→ Oppose
```

| 변수 쌍 | r | 해석 |
|--------|---|------|
| Good ↔ Bad | **-0.83** | Valence 양극성의 핵심 축 |
| Bad ↔ Sad | 0.75 | 부정 기분과 슬픔의 공동 발현 |
| Stop ↔ Oppose | 0.79 | 회피/저항 행동 경향의 군집 |

**신경과학적 시사점:**
- **Amygdala**: 위협 탐지, 공포/불안 처리
- **Insula**: 부정적 내적 상태 인식
- **dACC (dorsal Anterior Cingulate Cortex)**: 갈등, 회피 결정
- Undo-Stop-Oppose 군집은 **회피 동기 시스템**을 반영

#### 회피 행동 경향 네트워크

| 변수 쌍 | r | 해석 |
|--------|---|------|
| Stop ↔ Undo | 0.73 | "멈추고 싶다" + "되돌리고 싶다" |
| Stop ↔ Oppose | 0.79 | "멈추고 싶다" + "저항하고 싶다" |
| Undo ↔ Bad | 0.75 | 부정 감정 → 복구 욕구 |

**해석**: 부정적 상황에서 행동 경향이 함께 활성화됨. 이는 **BIS (Behavioral Inhibition System)**의 작동을 시사.

### 2.2 강한 음의 상관

#### Valence 양극성

```
Good ←─────────── r = -0.83 ───────────→ Bad
  ↑                                        ↑
Happiness                                 Sad
Satisfaction                              Anxiety
  ↓                                        ↓
긍정 클러스터                            부정 클러스터
```

**이론적 함의:**
- **Valence가 감정의 주요 조직 원리**임을 확인
- Russell의 Circumplex Model과 일치
- 단, Good과 Bad가 r = -0.83 (완전한 역상관 아님) → 일부 독립성 존재

#### Arousal 양극성

| 변수 쌍 | r | 해석 |
|--------|---|------|
| Calm ↔ Muscle | **-0.73** | 차분함 ↔ 근육 긴장 |
| AtEase ↔ IntenseEmotion | -0.52 | 편안함 ↔ 강렬한 감정 |

**신경과학적 시사점:**
- **LC-NE System (Locus Coeruleus-Norepinephrine)**: 각성 조절
- **Salience Network**: 강렬한 자극에 대한 반응
- Calm-Muscle 역상관은 **자율신경계 균형 (교감신경 vs 부교감신경)**을 반영

### 2.3 도메인 간 상관 패턴

**도메인 간 평균 상관 순위:**

| 순위 | 도메인 쌍 | 해석 |
|------|-----------|------|
| 1 | Feeling ↔ Discrete Emotion | 가장 강한 연결 |
| 2 | Appraisal ↔ Feeling | CPM 핵심 가설 지지 |
| 3 | Appraisal ↔ Discrete Emotion | Appraisal theory 지지 |
| 4 | Motivation ↔ Discrete Emotion | 감정 → 행동 경향 |
| 5 | Physiology ↔ Discrete Emotion | Interoception 연결 |

**핵심 발견**: Appraisal-Feeling-Discrete Emotion이 **강하게 연결된 삼각형**을 형성

```
          Appraisal
         /         \
        /           \
   Feeling ──────── Discrete Emotion
```

---

## 3. 정준상관분석 (CCA) 해석

### 3.1 Feeling ↔ Discrete Emotion (CC1 = 0.95)

**가장 강한 정준상관!**

| CC | 값 | 해석 |
|----|-----|------|
| CC1 | **0.95** | 거의 완전한 선형 관계 |
| CC2 | 0.70 | 두 번째 차원도 상당함 |

**이론적 의미:**

```
┌─────────────────────────────────────────────────────────┐
│  Dimensional vs Categorical Emotion 논쟁                 │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Dimensional (Feeling)     Categorical (Discrete)       │
│  ────────────────────     ─────────────────────         │
│  Good, Bad, Calm,          Happiness, Fear,             │
│  Strong, Intense           Anger, Sad, ...              │
│                                                         │
│              CC1 = 0.95                                 │
│              ↓                                          │
│  "두 표상이 거의 같은 잠재 공간을 공유한다"                │
│                                                         │
│  → 차원적 모델과 범주적 모델은 대립이 아닌 보완 관계       │
│  → 같은 감정 경험의 다른 표현 방식                        │
└─────────────────────────────────────────────────────────┘
```

**신경과학적 시사점:**
- 뇌에서 감정 표상이 **단일 latent 구조**로 인코딩될 가능성
- fMRI 예측에서 Feeling이나 Discrete Emotion 중 하나만 예측해도 다른 것을 추론 가능

### 3.2 Appraisal ↔ Discrete Emotion (CC1 = 0.94)

**Appraisal Theory의 실증적 지지**

| CC | 값 | 해석 |
|----|-----|------|
| CC1 | **0.94** | 매우 강한 관계 |
| CC2 | 0.81 | 두 번째 차원도 강함 |
| CC3 | 0.76 | 다차원 관계 |

**Appraisal Theory (Scherer, Lazarus):**
> "감정은 자극에 대한 인지적 평가(appraisal)의 결과이다."

```
자극 → Appraisal (평가) → Discrete Emotion (감정)
       Pleasant?              Happiness
       Threatening?      →    Fear
       Unfair?                Anger
       Loss?                  Sadness
```

**EDA 결과가 지지하는 바:**
- PleasantSelf → Happiness (r = 0.79)
- Urgency → Fear (r = 0.72)
- Standards 위반 → Anger 관련

**신경과학적 시사점:**
- **mPFC (medial Prefrontal Cortex)**: 상황 평가, 의미 부여
- **Amygdala**: 평가 결과에 따른 감정 반응
- mPFC → Amygdala pathway가 이 관계를 매개할 가능성

### 3.3 Physiological ↔ Discrete Emotion (CC1 = 0.92)

**James-Lange vs Cannon-Bard 논쟁과의 연결**

| 이론 | 주장 | EDA 결과 |
|------|------|----------|
| James-Lange | 신체반응이 감정을 결정 | CC1 = 0.92로 강한 연관 |
| Cannon-Bard | 신체반응과 감정은 독립 | 완전 독립은 아님 |
| Two-Factor | 신체반응 + 인지적 해석 | 다른 CCA 결과와 종합 시 지지 |

**주요 연결:**
- Alert ↔ Fear, Surprise (각성-위협 연결)
- Stomach ↔ Anxiety, Disgust (내장 감각-혐오 연결)
- Heartrate ↔ Fear, Excitement (심박-arousal 연결)

**신경과학적 시사점:**
- **Insula**: Interoception (내적 신체 상태 인식)의 중심
- **내수용 감각 (interoception)**이 감정 경험의 핵심 요소
- Craig (2009)의 이론: "감정은 신체 상태의 재표상(re-representation)"

### 3.4 Appraisal ↔ Feeling (CC1 = 0.91)

**CPM 핵심 가설 검증**

Scherer의 CPM에서:
> "Appraisal의 변화가 Feeling의 변화를 동반한다"

**EDA 결과:**
- CC1 = 0.91로 강하게 지지
- 특히 PleasantSelf ↔ Good (r = 0.83)

### 3.5 Motivation ↔ Motor Expression (CC1 = 0.86)

**행동 경향 → 표현 연결**

| 예상 연결 | 관찰 | 해석 |
|----------|------|------|
| Stop/Oppose → Frown | ✓ | 회피 경향 → 부정 표현 |
| Repeat/Support → Smile | ✓ | 접근 경향 → 긍정 표현 |
| Care → Tears | ✓ | 보살핌 → 감동의 눈물 |

**신경과학적 시사점:**
- **Action-perception coupling**: 행동 의도와 표현의 연결
- **Mirror neuron system**의 관여 가능성
- Motor cortex ↔ Limbic system 상호작용

---

## 4. 주성분분석 (PCA) 해석

### 4.1 PC1 (44% 분산 설명): Valence 축

**단일 차원이 44%를 설명!**

```
PC1 Loadings (긍정 방향):
────────────────────────────────────────────────────────
Good         ████████████████████████████  0.92
Happiness    ███████████████████████████   0.89
Satisfaction ██████████████████████████    0.85
PleasantSelf █████████████████████████     0.82
Repeat       ████████████████████          0.68
────────────────────────────────────────────────────────

PC1 Loadings (부정 방향):
────────────────────────────────────────────────────────
Bad          ████████████████████████████ -0.88
Sad          ██████████████████████████   -0.82
Undo         █████████████████████████    -0.78
Stop         ████████████████████████     -0.75
Anxiety      ███████████████████████      -0.72
────────────────────────────────────────────────────────
```

**해석:**
- PC1은 **Valence (긍정-부정)** 차원
- 이 차원이 **감정 변이의 44%를 설명**
- Russell의 Circumplex Model의 핵심 축 확인

**신경과학적 시사점:**
- Valence 축은 **vmPFC-NAcc (긍정) vs Amygdala-Insula (부정)**의 균형을 반영
- fMRI 예측에서 PC1 score를 target으로 사용 시 해석 가능성 높음

### 4.2 PC2 (10% 분산 설명): Arousal 축

```
PC2 Loadings (고각성 방향):
────────────────────────────────────────────────────────
IntenseEmotion  ██████████████████████████  0.78
Suddenly        █████████████████████████   0.74
Surprise        ████████████████████████    0.71
Alert           ███████████████████████     0.68
Urgency         ██████████████████████      0.65
────────────────────────────────────────────────────────

PC2 Loadings (저각성 방향):
────────────────────────────────────────────────────────
Calm            ██████████████████████████ -0.75
AtEase          █████████████████████████  -0.72
Predictable     ████████████████████████   -0.65
────────────────────────────────────────────────────────
```

**해석:**
- PC2는 **Arousal (각성-이완)** 차원
- 예상보다 낮은 분산 설명력 (10%)
- Arousal보다 Valence가 감정 경험에서 더 지배적

**신경과학적 시사점:**
- Arousal 축은 **LC-NE system, Salience Network** 관련
- PC1과 PC2의 독립성: Valence와 Arousal이 분리 가능한 차원임을 확인

### 4.3 Russell's Circumplex Model 검증

```
                    High Arousal (PC2+)
                          ↑
                    Surprise, Alert
                    Fear, Anxiety
                          │
      Negative ←──────────┼──────────→ Positive
      (PC1-)              │              (PC1+)
      Sad, Bad            │           Happy, Good
                          │
                    Calm, AtEase
                          ↓
                    Low Arousal (PC2-)
```

**결론:**
- Emo-FilM 데이터가 **Valence-Arousal 2차원 구조**와 일치
- PC1 (Valence) 44% + PC2 (Arousal) 10% = **54%** 설명
- 나머지 46%는 CPM의 다른 components (Motivation, Expression, Physiology)로 설명

---

## 5. 계층적 군집분석 해석

### 5.1 경험적 군집 vs CPM 도메인

**Ward 방법 클러스터링 결과, 4개 주요 군집 발견:**

| 군집 | 구성 변수 | CPM 도메인 일치 |
|------|----------|----------------|
| **긍정 감정** | Good, Happiness, Satisfaction, PleasantSelf, Repeat | Feeling + Discrete + Appraisal (혼합) |
| **부정 감정** | Bad, Sad, Fear, Anger, Anxiety, Stop, Undo | Feeling + Discrete + Motivation (혼합) |
| **신체 반응** | Heartrate, Stomach, Muscle, Tears, Throat | Physiology + Expression (일부) |
| **각성/신규성** | Suddenly, Surprise, Alert, IntenseEmotion | Appraisal + Physiology (혼합) |

### 5.2 발견된 패턴

**일치하는 부분:**
- Physiological items는 비교적 독립적 군집 형성
- Expression items 일부가 Physiological과 군집 (Tears ↔ Throat)

**불일치하는 부분:**
```
CPM 도메인 경계                    경험적 군집
───────────────                    ────────────
Feeling (Bad, Good)        →    Bad: 부정 군집으로
                                Good: 긍정 군집으로
                                (Feeling 도메인 분리됨)

Discrete (Happy, Sad, Fear) →   Happy: 긍정 군집
                                Sad, Fear: 부정 군집
                                (Discrete도 분리됨)
```

**해석:**
> CPM 도메인은 **이론적 분류**이고, 경험적 군집은 **공변량 패턴**을 반영한다.
> 실제 감정 경험에서는 **Valence**가 도메인 경계를 넘어 변수들을 조직한다.

### 5.3 신경과학적 함의

- **긍정/부정 군집의 분리**: 뇌에서 Valence가 주요 조직 원리임을 시사
- **Physiological 독립 군집**: Insula 중심의 interoceptive 처리가 별도 차원임을 시사
- **각성 군집**: Salience Network의 별도 기능을 반영

---

## 6. 시간적 역동성 해석

### 6.1 높은 자기상관의 의미

**Lag 10초에서도 평균 r > 0.5**

```
자기상관 (Autocorrelation)
────────────────────────────────────────────────────────
Lag 0:   1.0  ████████████████████████████████████████
Lag 5:   0.7  ████████████████████████████
Lag 10:  0.5  ████████████████████
Lag 20:  0.3  ████████████
────────────────────────────────────────────────────────
```

**해석:**
- 감정은 **급격히 변하지 않고 점진적으로 변화**
- 1초 전의 감정이 현재 감정의 강력한 예측자

**신경과학적 시사점:**
- 감정 상태는 **homeostatic regulation**을 받음
- **Temporal smoothing**이 정당화됨 (fMRI 분석에서 HRF convolution과 유사)

### 6.2 영화별 패턴 차이

| 영화 | 특징적 패턴 |
|------|-----------|
| Sintel | Sad, Fear 후반 급증 (비극적 결말) |
| BigBuckBunny | Happiness 지속적 (코미디) |
| Payload | Fear, Urgency 클라이맥스 피크 |
| TearsOfSteel | 복합적 변화 (Sci-Fi drama) |

**서사 구조와 감정 dynamics:**
- 코미디: 일정하게 높은 긍정 감정
- 드라마: 점진적 상승 후 피크
- 스릴러: 긴장-이완 cycle

---

## 7. 장르별 감정 프로파일 해석

### 7.1 장르-감정 연관성

| 장르 | 높은 변수 | 낮은 변수 |
|------|----------|----------|
| **Comedy** | Happiness, Good, Smile, Repeat | Bad, Sad, Fear |
| **Drama** | Sad, WarmHeartedness, Tears | Happiness (상대적) |
| **Thriller** | Fear, Anxiety, Alert, Urgency | Calm, AtEase |
| **Sci-Fi** | Surprise, IntenseEmotion | (혼합) |

### 7.2 Media Psychology 관점

**장르 convention이 감정 유발 패턴을 결정:**

```
┌─────────────────────────────────────────────────────────┐
│  장르 → 기대 → 감정 유발                                  │
├─────────────────────────────────────────────────────────┤
│  Comedy: 유머 → 놀라움 + 안도 → Happiness, Surprise      │
│  Drama: 공감 → 동일시 → WarmHeartedness, Sad            │
│  Thriller: 긴장 → 위협 → Fear, Anxiety, Alert           │
└─────────────────────────────────────────────────────────┘
```

**fMRI 분석 시사점:**
- 장르를 공변량으로 포함하거나, 장르별로 분리 분석 권장
- 장르 효과를 제거하면 **개인 내 감정 변이**에 집중 가능

---

## 8. 원본 논문과의 비교

### 8.1 유사점: CPM Component별 Agreement 순위

**원본 논문에서 저자들의 발견:**
```
Agreement 순위 (저자):
Appraisal ≈ Feeling > Discrete > Motivation > Expression > Physiology
```

**우리 EDA에서 확인:**
```
상관/CCA 강도 순위:
Feeling ↔ Discrete (0.95) > Appraisal ↔ Discrete (0.94) > Appraisal ↔ Feeling (0.91)
```

**일치하는 해석:**
- Appraisal, Feeling, Discrete Emotion은 **공유된 잠재 구조**를 가짐
- Physiology는 상대적으로 **독립적**

### 8.2 우리 EDA의 새로운 발견

| 발견 | 원본 논문에서 | 우리 EDA |
|------|--------------|----------|
| **상관 구조** | 언급 없음 | 49쌍 강한 상관 정량화 |
| **CCA 관계** | 수행 안 함 | 5쌍 CC1 = 0.86~0.95 |
| **Valence 지배성** | 암시적 | PC1 = 44% 명시적 확인 |
| **군집 구조** | 수행 안 함 | 4개 경험적 군집 발견 |
| **장르 효과** | 언급 없음 | 장르별 프로파일 정량화 |

### 8.3 차이점 및 해석 확장

**저자들의 해석:**
> "Appraisal/Feeling은 공유되고, Physiology/Expression은 개인 고유"

**우리 EDA의 확장:**
> "공유된다"는 것은 **높은 정준상관**으로 나타남.
> 특히 Feeling ↔ Discrete (CC1 = 0.95)는 두 접근법(차원적 vs 범주적)이
> **같은 잠재 구조의 다른 표현**임을 시사.

**추가 발견:**
- Physiological이 "개인 고유"임에도 불구하고, **CCA로는 CC1 = 0.92**
- 이는 개인 간 agreement는 낮지만, **개인 내에서 Physiology와 Discrete Emotion은 동시 변화**함을 의미

```
┌─────────────────────────────────────────────────────────┐
│  저자 해석 vs 우리 발견                                   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  저자: Physiology는 개인 고유 (inter-rater agreement 낮음)│
│  우리: 그러나 개인 내에서 Emotion과 강하게 연결 (CCA 높음) │
│                                                         │
│  → 개인차가 크더라도, 각 개인 안에서는 일관된 연결 존재    │
│  → fMRI 예측에서 Physiology items 활용 가능              │
└─────────────────────────────────────────────────────────┘
```

---

## 9. BEACON 벤치마크 시사점

### 9.1 권장 fMRI 예측 Task

| Task | Target | 난이도 | 근거 |
|------|--------|--------|------|
| **Valence (PC1)** | 연속 값 | 쉬움 | 44% 분산, 명확한 구조 |
| **Arousal (PC2)** | 연속 값 | 중간 | 10% 분산, 덜 명확 |
| **Discrete Emotion** | 다중 클래스 | 어려움 | 13 classes, overlap |
| **Good vs Bad** | 이진 분류 | 쉬움 | r = -0.83 분리 |
| **Domain Score** | 6개 연속 값 | 중간 | 도메인별 평균 |

### 9.2 예상 Baseline 성능

| Task | PCA+Ridge 예상 | Foundation Model 예상 |
|------|---------------|---------------------|
| Valence (PC1) | r = 0.4~0.5 | r = 0.6~0.7 |
| Arousal (PC2) | r = 0.3~0.4 | r = 0.5~0.6 |
| Good vs Bad | Acc = 0.65~0.75 | Acc = 0.75~0.85 |
| 13 Emotions | Acc = 0.25~0.35 | Acc = 0.40~0.50 |

### 9.3 전처리 권장

1. **시간적 평활화**: 높은 자기상관 고려, moving average 효과적
2. **장르 효과 고려**: 공변량으로 포함하거나 장르별 분리 분석
3. **PC 사용**: PC1-PC5 사용 시 ~70% 분산 보존

---

## 10. 결론

### 핵심 발견 요약

1. **Valence가 지배적**: PC1이 44% 설명, 긍정/부정 군집 명확
2. **CCA가 높음**: Feeling ↔ Discrete (0.95), CPM 이론 지지
3. **점진적 변화**: 높은 자기상관, temporal smoothing 정당화
4. **장르 효과 존재**: Comedy→Happy, Thriller→Fear 패턴

### 이론적 기여

- **Circumplex Model 실증**: Valence-Arousal 2D 구조 확인
- **Appraisal Theory 지지**: Appraisal ↔ Discrete CC1 = 0.94
- **Dimensional vs Categorical 통합**: 두 접근법이 같은 latent 구조 공유

### 향후 연구 방향

1. **fMRI 예측 실험**: PC1 (Valence)를 target으로 한 decoding
2. **개인차 분석**: Physiology의 개인 내 일관성 vs 개인 간 차이
3. **시간적 dynamics**: HRF convolution을 고려한 lag 분석

---

## 참고문헌

1. Russell, J. A. (1980). A circumplex model of affect. Journal of Personality and Social Psychology.
2. Scherer, K. R. (2009). The dynamic architecture of emotion. Cognition and Emotion.
3. Craig, A. D. (2009). How do you feel — now? The anterior insula and human awareness. Nature Reviews Neuroscience.
4. Barrett, L. F. (2017). How emotions are made: The secret life of the brain.
5. Lindquist, K. A., et al. (2012). The brain basis of emotion: A meta-analytic review. Behavioral and Brain Sciences.
