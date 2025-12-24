# Emo-FilM: A multimodal dataset for affective neuroscience using naturalistic stimuli

> Morgenroth, E., Moia, S., Vilaclara, L. et al. (2025)
> Scientific Data, Nature
> https://doi.org/10.1038/s41597-025-04803-5

---

## 기본 정보

| 항목 | 내용 |
|------|------|
| OpenNeuro (Annotations) | ds004872 |
| OpenNeuro (fMRI) | ds004892 |
| Annotation 피험자 수 | 44명 |
| fMRI 피험자 수 | 30명 |
| Films 수 | 14개 (신뢰도 낮은 2개 제외) |
| 총 자극 길이 | ~2.5시간 |
| 평균 Film 길이 | 11분 26초 (6분 42초 ~ 17분 8초) |
| Annotation Items | 50개 (5개 제외 후) |
| Annotation Sampling | 1 Hz |
| TR | 1.3초 |
| 스캐너 | 3T Siemens Magnetom TIM Trio |
| 해상도 | 2.5 × 2.5 × 2.5 mm |
| Physiological | HR, Respiration, EDA |
| 출판일 | 2025년 4월 |

**Links:**
- [Paper](https://www.nature.com/articles/s41597-025-04803-5)
- [OpenNeuro Annotations](https://openneuro.org/datasets/ds004872)
- [OpenNeuro fMRI](https://openneuro.org/datasets/ds004892)
- [GitHub](https://github.com/EllieMo/Emo-FilM)

---

## Abstract 요약

Emo-FilM = Emotion research using Films and fMRI in healthy participants

**제공 항목:**
- 14개 short films에 대한 emotion annotations (44명 raters)
- 30명의 fMRI + 생리학적 기록 (HR, respiration, EDA)
- 50개 annotation items (discrete emotions + CPM components)

**데이터셋의 특징:**
- 높은 시간 해상도의 annotations (1Hz)
- 이론 기반 (Component Process Model)
- fMRI 샘플에 의한 annotation validation 포함
- Multimodal: fMRI + physiological + behavioral

**NBB 관점에서 핵심:**

| 항목 | 내용 | NBB 의미 |
|------|------|----------|
| 50 annotation items | 매우 풍부한 emotion 표상 | 다양한 task 정의 가능 |
| 1Hz annotations | 높은 시간 해상도 | TR(1.3s)와 잘 맞음 |
| 이론 기반 (CPM) | 심리학적 해석 가능 | 뇌-행동 연결 연구 |
| fMRI validation | 품질 보장 | 신뢰할 수 있는 ground truth |

---

## Part A: Background & Motivation

### 1. 왜 이 데이터를 만들었나?

#### Film fMRI의 장점

**전통적 실험 패러다임의 한계:**
- 고립된 자극 (isolated pictures, sounds)
- 통제는 되지만 **생태학적 타당성(ecological validity) 부족**
- 일상적 감정 경험을 반영하지 못함

**Film fMRI의 강점:**
1. **더 강한 감정 유발**: 정적 이미지보다 영상이 더 강한 감정 반응 유도
2. **생태학적 타당성**: 시간에 따라 동적으로 전개되는 자연스러운 감정 경험
3. **복잡한 맥락**: 서사, 캐릭터, 음악 등 다층적 요소 포함
4. **피험자 compliance 향상**: 지루함 감소, 머리 움직임 감소 (일부 연구)

```
전통적 실험                    Film fMRI
─────────────                  ──────────
[😀] → 측정                    🎬 영화 시청 → 연속적 측정
[😢] → 측정                    시간에 따른 감정 dynamics
                               맥락 의존적 반응 포착
```

#### 기존 데이터셋의 한계

**공개된 film fMRI 데이터셋들:**
- Grand Budapest Hotel: 사회 인지 중심, emotion annotation 없음
- StudyForrest (Forrest Gump): 묘사된(portrayed) 감정만, 경험된(experienced) 감정 없음
- HCP 7T Movie: emotion annotation 전무

**핵심 gap:**
> 기존 데이터셋들은 **emotion annotation이 부족**하거나,
> **이론 기반의 풍부한 emotion 표상**을 제공하지 않음

#### 이론과 경험적 연구 간 Gap

**심리학 이론:**
- Appraisal theories가 점점 주목받음
- 감정은 자극에 대한 인지적 평가(appraisal)에 의해 결정
- 다차원적 감정 표상 (valence-arousal 넘어서)

**신경과학 연구:**
- 여전히 bidimensional 모델 (valence, arousal) 의존
- 또는 기본 감정 (basic emotions) 접근
- Appraisal 기반 연구는 매우 드물음

```
심리학                         신경과학
────────                       ───────────
Appraisal Theories             Valence-Arousal
Component Process Model        Basic Emotions
다차원 감정                     ↓
     ↓                         Emo-FilM이
  이론 발전                     이 gap을 메움
```

---

### 2. Component Process Model (CPM)

#### CPM이란?

Klaus Scherer가 제안한 감정 이론으로, 감정을 **5가지 component의 동시적 변화**로 정의:

```
         ┌─────────────────────────────────────────┐
         │           EMOTION EPISODE                │
         │                                          │
         │  ┌─────────┐   ┌─────────┐   ┌─────────┐│
         │  │Appraisal│   │Motivation│  │Expression││
         │  │         │   │         │   │         ││
         │  │평가/해석 │   │행동 경향 │   │표현      ││
         │  └─────────┘   └─────────┘   └─────────┘│
         │                                          │
         │  ┌─────────┐   ┌─────────┐              │
         │  │Physiology│  │ Feeling │              │
         │  │         │   │         │              │
         │  │신체 반응 │   │주관 경험 │              │
         │  └─────────┘   └─────────┘              │
         └─────────────────────────────────────────┘
```

| Component | 설명 | 예시 |
|-----------|------|------|
| **Appraisal** | 자극에 대한 인지적 평가 | "이것이 나에게 좋은가?" "예상했는가?" |
| **Motivation** | 행동 경향성 | 접근 vs 회피, 멈추고 싶음 |
| **Expression** | 외적 표현 | 미소, 울음, 찡그림 |
| **Physiology** | 신체 반응 | 심박수 증가, 떨림, 땀 |
| **Feeling** | 주관적 경험 | 기분 좋음/나쁨, 감정적 느낌 |

#### 왜 CPM인가?

**Valence-Arousal 모델의 한계:**
- 2차원으로는 감정의 풍부함을 표현하기 어려움
- "행복"과 "흥분"이 같은 사분면에 위치
- 미세한 감정 차이 구분 불가

**CPM의 장점:**
1. **다차원적**: 5개 component × 다수의 items = 풍부한 표상
2. **과정 중심**: 감정이 어떻게 발생하는지 설명
3. **실증 도구 존재**: GRID instrument로 측정 가능
4. **신경과학 적용 가능**: 각 component의 신경 기반 연구

#### GRID Instrument

Geneva Emotion Research Group이 개발한 감정 평가 도구:
- 142개 emotion features
- 24개 언어로 번역
- 다양한 감정 단어에 대한 표준화된 프로파일

**Emo-FilM에서 사용한 GRID items (발췌):**

| Component | Items 예시 |
|-----------|------------|
| Appraisal | Pleasant, Unpleasant, Expect, SuddenEvent, FamiliarEvent, Consequences |
| Motivation | Stop, Approach, Undo, Destroy, Flee |
| Expression | Smile, Frown, Cry, OpenMouth, Gesture |
| Physiology | HeartRace, Tremble, Sweat, LumpThroat |
| Feeling | Good, Bad, Emotional, Intense, InControl |

---

### 3. NBB 관점: 왜 이 데이터가 중요한가?

#### Emotion Tracking Task 정의 가능

```
fMRI Signal (t)  ────────────────────────────────>
                      ↑         ↑         ↑
Annotation (1Hz)  ────┴─────────┴─────────┴────────>
                   Joy=0.2    Joy=0.8    Joy=0.3
                   Fear=0.1   Fear=0.4   Fear=0.1

Task: fMRI → Emotion Timeseries 예측
```

**NBB Task Taxonomy 매핑:**
| NBB Task | Output Type | Target Complexity | 가능 여부 |
|----------|-------------|-------------------|----------|
| Emotion Tracking | **Timeseries** | **Affective** | O |
| Emotion Peak Detection | **Event** | **Affective** | O |
| CPM Component Prediction | Timeseries | Affective | O |
| Film Classification | Scalar | Semantic | O |
| Demographics | Scalar | Demographic | O |

#### 다른 데이터셋과의 비교

| 데이터셋                | Emotion Annotation        | 이론 기반 | Temporal Resolution | fMRI |
| ------------------- | ------------------------- | ----- | ------------------- | ---- |
| **Emo-FilM**        | 50 items (CPM + discrete) | CPM   | 1Hz                 | O    |
| Sherlock            | 후속 ratings                | 없음    | 이벤트별                | O    |
| Narratives          | 없음                        | -     | -                   | O    |
| StudyForrest        | 묘사된 감정만                   | 없음    | 변동                  | O    |
| HBN (Despicable Me) | 7 emotions                | 없음    | 1.2Hz               | O    |

**Emo-FilM의 차별점:**
1. **가장 풍부한 emotion annotation** (50 items)
2. **이론 기반** (CPM → 해석 가능성)
3. **높은 시간 해상도** (1Hz, TR과 매칭 용이)
4. **Validation 포함** (fMRI 샘플이 다시 평가)

---

## Part B: Experimental Design

### 4. Annotation Study

#### 참가자

| 항목 | 내용 |
|------|------|
| 인원 | 44명 (23 female) |
| 평균 나이 | 25.31세 (range: 20-39) |
| 모집 지역 | Geneva 대학 및 주변 지역 |
| 수행 방식 | **원격 (remote)**, 개인 컴퓨터 사용 |
| 수집 기간 | 2020년 11월 - 2021년 2월 (COVID-19 기간) |
| 보상 | 20 CHF/hour |

**포함 기준:**
- 영어 높은 이해력
- 정신과/신경학적 질환 병력 없음
- 약물 사용 없음

**원격 수행 선택 이유:**
- COVID-19 pandemic 상황
- 로컬 모집으로 동기 부여 및 fMRI 샘플과의 매칭 보장

#### Films

**16개 short films** (LIRIS-ACCEDE database에서 선정)

| 특징 | 내용 |
|------|------|
| 출처 | LIRIS-ACCEDE database (이전에 valence-arousal 평가됨) |
| 라이선스 | Creative Commons (공유 가능) |
| 선정 기준 | 다양한 감정 유발, 적절한 길이, 내용 다양성 |
| 편집 | 시작/끝 credits 제거 |
| 길이 범위 | 6분 42초 ~ 17분 8초 |
| 평균 길이 | 11분 47초 |

**14 Films (fMRI에 사용, 신뢰도 낮은 2개 제외):**

```
최종 사용된 14개 films:
├── 드라마/감동
├── 스릴러/공포
├── 코미디
├── 실험적/예술적
└── 다큐멘터리
```

**제외된 2개 films:**
- *Damaged Kung Fu* (mean agreement r = 0.24)
- *Riding the Rails* (mean agreement r = 0.21)

→ 평균 inter-rater agreement가 r < 0.25여서 제외

#### Annotation Items

**총 55개 items → 50개 사용** (5개 신뢰도 낮아 제외)

**구성:**

| Category | Items 수 | 예시 |
|----------|---------|------|
| **Discrete Emotions** | 13개 | Joy, Fear, Anger, Sadness, Disgust, Surprise, Contempt, Shame, Guilt, Pride, Compassion, Anxiety, Awe |
| **Appraisal** | 12개 | Pleasant, Unpleasant, Expect, SuddenEvent, Consequences, ControlSelf, ControlOthers |
| **Motivation** | 8개 | Stop, Approach, Undo, Destroy, Flee, Sing, Dance, Help |
| **Expression** | 10개 | Smile, Frown, Cry, OpenMouth, Gesture, Speak, Scream |
| **Physiology** | 5개 | HeartRace, Tremble, Sweat, LumpThroat, Butterflies |
| **Feeling** | 7개 | Good, Bad, Emotional, Intense, InControl, Overwhelmed, Calm |

**제외된 5개 items (r < 0.15):**
- Breathing (r = 0.14)
- Consequences (r = 0.11)
- Movement (r = 0.07)
- EyesOpen (r = 0.06)
- Jaw (r = -0.01)

#### 절차

**1. Annotation Task 준비**

```
각 참가자에게 할당:
├── 6개 items × 16 films = 96 tasks
├── Item별로 block 구성 (같은 item으로 16개 film 연속 평가)
├── Film 순서는 랜덤
└── 각 item은 4명의 raters가 평가
```

**2. 소프트웨어: CARMA**

| 항목 | 내용 |
|------|------|
| 도구 | CARMA (Continuous Affect Rating and Media Annotation) |
| 방식 | 마우스로 슬라이더 조작 |
| 스케일 | 0-100 (연속) |
| Sampling rate | **1 Hz** |
| 극성 표시 | 상단/하단에 verbal descriptor |

```
영화 재생 화면
     │
     ▼
  ┌──────────────────────────────┐
  │                              │
  │      [영화 내용]              │
  │                              │
  └──────────────────────────────┘

  Pleasant ────────────────────────
            ▲
            │ 마우스로 조작
            ▼
  Unpleasant ────────────────────────
```

**1Hz 작동 원리 상세:**

> **중요**: 50개 items를 동시에 tracking하는 것이 아님!

```
참가자 1명의 작업 흐름:
────────────────────────────────────────────────────────
Item 1 (예: Joy)
├── Film A 시청하며 Joy 슬라이더 연속 조작 (~12분)
├── Film B 시청하며 Joy 슬라이더 연속 조작 (~10분)
├── ... (16개 films 모두)
└── Film P 시청하며 Joy 슬라이더 연속 조작 (~8분)

Item 2 (예: Fear)  ← 같은 영화들을 다시 봄!
├── Film A 시청하며 Fear 슬라이더 연속 조작
├── ...
└── Film P 시청하며 Fear 슬라이더 연속 조작

... (총 6개 items 반복)
────────────────────────────────────────────────────────
→ 1명이 같은 영화를 최대 6번 시청
→ 각 시청 시 1개 item만 rating
```

**1Hz sampling의 실제 의미:**

```
시간(초)   0    1    2    3    4    5    6    7    8
          │    │    │    │    │    │    │    │    │
슬라이더  ▁▂▃▄▅▆▇█▇▆▅▄▃▂▁▂▃▄  (마우스로 연속 조작)
          │    │    │    │    │    │    │    │    │
기록값    23   45   67   82   91   78   56   34   28
          ↑    ↑    ↑    ↑    ↑    ↑    ↑    ↑    ↑
       (1초마다 현재 슬라이더 위치를 샘플링)
```

- 참가자는 **연속적으로** 슬라이더를 움직임
- 소프트웨어가 **1초 간격으로** 현재 위치를 기록
- 이것이 "1Hz annotation"의 실체

**3. 품질 관리**

- 시각적 검사 (너무 "synthetic"한 패턴 = 상자 모양, 상수)
- Raters 간 agreement 분석
- 피드백 제공 (agreement 너무 낮으면)
- **Exclusion 없음** (annotation 품질로 참가자 제외 안 함)

**4. 반복 시청 및 순서 효과 (논문의 처리 방식)**

> **핵심 질문**: 같은 영화를 최대 6번 시청하면 반응이 바뀌지 않을까?

**논문의 답변:**
- 선행 연구 인용: Baveye et al. (2015) 등에서 반복 시청이 감정 반응에 "negligible effect" (무시할 만한 영향)
- **그러나**: 본 연구에서 직접적인 반복 시청 효과 분석은 수행되지 않음

```
반복 시청 설계:
────────────────────────────────────────────────────────
참가자가 할당받은 6개 items에 대해:

Item 1 (예: Joy): Film A → Film B → ... → Film P (16개)
                              ↓
Item 2 (예: Fear): Film A → Film B → ... → Film P (16개, 같은 영화!)
                              ↓
... (계속)
                              ↓
Item 6: Film A → Film B → ... → Film P (16개)
────────────────────────────────────────────────────────
→ 결과: 1명이 같은 영화를 최대 6번 시청
→ 마지막 시청 시 novelty 감소, 예측 가능성 증가
→ 감정 반응 패턴이 달라질 가능성
```

**순서 효과 (Order Effects) 처리:**

| 종류 | 처리 방식 | 논문에서 언급 |
|------|----------|--------------|
| Film 순서 | **랜덤화** | O (명시적으로 언급) |
| Item 순서 | **불명확** | ✗ (언급 없음) |
| 세션 순서 | - | ✗ |

**⚠️ Item 순서 효과 우려:**
```
만약 모든 참가자가 Joy → Fear → ... 순서로 했다면:
- Joy: 첫 시청 (신선함)
- Fear: 두 번째 시청 (익숙해짐)
→ Joy ratings가 일관되게 Fear보다 반응성 높을 수 있음
→ Emotion 간 비교에 bias 발생 가능
```

**피로 효과 (Fatigue):**

| 측면 | 상황 | 논문의 대응 |
|------|------|------------|
| 세션당 시간 | 6 items × 16 films × ~11분 = **~18시간** (총) | 원격 수행으로 개인 페이스 |
| 하루 작업량 | 불명확 | 언급 없음 |
| 피로 측정 | 없음 | - |
| 보상 | 20 CHF/hour | 동기 부여 유지 |

**⚠️ NBB 사용 시 주의점:**

1. **반복 시청 효과**: 선행 연구 인용했지만 본 데이터에서 직접 검증 안 됨
2. **Item 순서 효과**: 어떤 item을 먼저 평가했는지에 따라 consensus가 달라졌을 수 있음
3. **개인차 분석 부재**: 이러한 효과의 크기를 알 수 없음 (systematic analysis 없음)
4. **피로 효과**: ~18시간의 원격 작업에서 일관성 유지 가정

#### Consensus Annotation 계산

```
Step 1: Z-scoring
        각 rater의 모든 annotation을 film 간 z-score
        → 개인 내 기준선 차이 보정

Step 2: Missing value 처리
        결측치 = 이웃 두 값의 평균으로 대체 (총 9개)

Step 3: Outlier 제거
        z > 15 또는 z < -15인 time series 제거

Step 4: 편차 큰 rater 제거
        해당 rater 제거 시 mean r이 0.20 이상 증가하면 제거
        (단, 남은 raters가 2명 이하면 유지)

Step 5: Consensus 계산
        남은 time series의 평균 = consensus annotation
```

**결과:**
- 2,840개 individual annotation time series
- 2개 constant → 제거
- 48개 outliers (z > 15) → 제거
- 126개 deviant → 제거
- 18개 worst of 5 → 제거
- 최종: **각 film × item 조합당 3~4명의 consensus**

---

### 5. fMRI Study

#### 참가자

| 항목 | 내용 |
|------|------|
| 인원 | 30명 (18 female) |
| 나이 | 25.83세 ± 3.60 (range: 18-35) |
| 손잡이 | 모두 오른손 (Edinburgh Inventory) |
| 시력 | 정상 또는 교정 |
| 색각 | 정상 |

**포함 기준:**
- Annotation study와 동일 + 오른손잡이
- Annotation study 참가자와 **중복 없음**

**제외 (스캔 중):**
- 1명: MRI scanner 못 견딤
- 1명: 치아 교정기로 인한 artifact

#### 실험 구조

```
총 4 sessions (각 ~2시간)
│
├── Session 1
│   ├── Resting-state (10분)
│   ├── Film runs (2-5개 films)
│   └── Offline behavioral rating
│
├── Session 2-4
│   ├── Film runs (2-5개 films)
│   └── Offline behavioral rating
│
총 14 films × 30 subjects = 420 scans
```

**Film 제시:**
- 순서: pseudo-random (세션 간 분산)
- 자극 제시: Psychtoolbox (MATLAB)
- Washout: 영화 전후 **90초** (fixation cross)
- 오디오: in-ear plugs

**Post-film questions (매 영화 후):**
1. Absorption: "I felt absorbed by this movie"
2. Enjoyment: "I enjoyed this movie"
3. Interest: "I thought this movie was interesting"
(0-100 slider)

#### MRI 획득 파라미터

**Scanner:**
- 3T Siemens Magnetom TIM Trio
- 32-channel head coil
- Brain and Behaviour Laboratory, University of Geneva

**Structural (T1w MPRAGE):**

| 항목 | 값 |
|------|-----|
| TR/TE | 1900/2.27 ms |
| TI | 900 ms |
| Flip angle | 9° |
| 해상도 | 1 × 1 × 1 mm³ |
| Slices | 192 sagittal |
| GRAPPA | 2 |
| Duration | ~5분 |

**Functional (Multiband EPI):**

| 항목 | 값 |
|------|-----|
| TR | **1.3초** |
| TE | 30 ms |
| Flip angle | 64° |
| 해상도 | **2.5 × 2.5 × 2.5 mm³** |
| Matrix | 84 × 84 |
| FoV | 210 mm |
| Slices | 54 axial |
| MB factor | **3** |
| 가속 | Multiband (CMRR sequence) |

**Resting-state:**
- 10분 (460 volumes)
- Eyes open, fixation

#### Physiological Recordings

| 신호 | 센서 | Sampling |
|------|------|----------|
| Cardiac (PPG) | BIOPAC TSD200_MRI | 1000 Hz |
| Respiration | BIOPAC TSD221-MRI (chest) | 1000 Hz |
| EDA | Cleartrace electrodes | 1000 Hz |

**전처리:**
- phys2bids: BIDS 변환
- peakdet: 피크 검출 (40Hz downsampling)
- phys2denoise: HBI, RV regressors 생성

#### fMRI 전처리

**파이프라인: FSL FEAT**

| 단계 | 도구/방법 |
|------|----------|
| Motion correction | MCFLIRT |
| Brain extraction | BET |
| Spatial smoothing | **6mm FWHM** Gaussian |
| Intensity normalization | Grand-mean scaling |
| High-pass filtering | σ = 50초 |
| Tissue segmentation | FAST (GM, WM, CSF) |
| Confound regression | 6 motion + WM + CSF |
| Co-registration | FLIRT |
| Defacing | pydeface 2.0.0 |

**표준 공간:**
- MNI152 (주로 사용)

**제공 형태:**
- BIDS format
- 전처리된 버전 (derivatives)

#### Validation Task (Offline Behavioral)

**목적:** fMRI 샘플이 annotation study의 consensus와 일치하는지 검증

**절차:**
1. fMRI 후, 같은 영화에서 선정된 clips 시청
2. 각 clip (~7초) 후 5개 items 순차 평가
3. 총 292 clips (전체 영화의 ~20.5%)
4. 각 item을 3-4명이 평가

**분석:**
- Clips ratings → linear interpolation → z-score
- 피험자 평균 → consensus annotation과 Pearson r

---

## Part C: Data Quality Validation

### 6. Inter-rater Agreement

#### 전체 요약

| 지표 | 값 |
|------|-----|
| 전체 평균 agreement | **r = 0.39** |
| Film별 범위 | 0.29 ~ 0.54 |
| Item별 범위 | 0.21 ~ 0.60 |
| 최고 agreement item | PleasantOther (r = 0.58) |
| 최저 agreement item | Jaw (r = -0.01) → 제외됨 |

#### Item별 Agreement

**높은 agreement (r > 0.45):**
- Pleasant, PleasantOther, Good, Positive discrete emotions

**낮은 agreement (r < 0.25):**
- 일부 Expression items, Physiology items
- 개인차가 큰 내적 경험 (신체 반응 등)

**해석:**
- Appraisal/Feeling: 상대적으로 높은 agreement (공유된 평가)
- Expression/Physiology: 낮은 agreement (개인 고유 반응)
- Discrete emotions: 중간 정도 (명확한 것은 높음, 미묘한 것은 낮음)

#### Film별 Agreement

**높은 agreement films:**
- 명확한 감정 유발 장면이 많은 films
- 서사가 명확한 films

**낮은 agreement films:**
- 모호하거나 예술적인 films
- 다양한 해석이 가능한 films

#### CPM Component별 분포

```
              Agreement (r)
              0.0    0.2    0.4    0.6
              ├──────┼──────┼──────┤
Appraisal     ├──────────────■────┤
Feeling       ├──────────────■────┤
Discrete      ├────────────■──────┤
Motivation    ├──────────■────────┤
Expression    ├────────■──────────┤
Physiology    ├──────■────────────┤
```

**발견:**
- Appraisal, Feeling: 가장 높은 agreement
- Physiology, Expression: 가장 낮은 agreement
- **이는 CPM 이론과 일치**: 평가/느낌은 공유되지만, 신체/표현은 개인차 큼

---

### 7. fMRI Validation

#### Consensus vs fMRI Sample Ratings

| 지표 | 값 |
|------|-----|
| 평균 상관 | **r = 0.41** |
| 범위 | 0.08 (Regard) ~ 0.70 (Stop) |
| 피크 분포 | 0.4 ~ 0.6 사이에 집중 |

**해석:**
- fMRI 샘플의 ratings가 독립적인 annotation study의 consensus와 잘 일치
- **Annotation의 신뢰성/일반화 가능성 확인**

#### Agreement 비교

```
Annotation Study (44명)        fMRI Study (30명)
       ↓                             ↓
Individual Ratings             Clip-based Ratings
       ↓                             ↓
  Consensus ─────────────────> Validation
     r = 0.39                    r = 0.41
     (inter-rater)               (vs consensus)
```

**흥미로운 발견:**
- fMRI validation agreement (0.41) > Annotation inter-rater agreement (0.39)
- **왜?** Consensus가 개인 noise를 평균으로 줄였기 때문

#### Item별 상관

```
Annotation에서 agreement 낮은 item
       ↓
fMRI validation에서도 agreement 낮음

Pearson r (inter-rater vs validation): 0.63
```

→ 일부 items는 **본질적으로 개인차가 큰 것**으로 보임 (자극 문제가 아님)

---

### 8. MRI Quality Control

#### MRIQC 지표

**도구:** MRIQC v0.16.1

**Structural (T1w):**

| 지표 | 상태 | 의미 |
|------|------|------|
| CJV (Coefficient of Joint Variation) | 양호 | 머리 움직임 적음 |
| INU (Intensity Non-Uniformity) | 차선 | field bias 존재 |
| EFC (Entropy Focus Criterion) | 대부분 < 0.58 | ghosting/blurring 적음 |
| CNR/SNR | 높음 | 양호한 대조/신호 품질 |

**Functional (BOLD):**

| 지표 | 값 | 의미 |
|------|-----|------|
| Mean FD | **0.16 mm** (SD = 0.10) | 낮은 움직임 |
| FD range | 0.09 ~ 0.55 mm | |
| EFC | 대부분 < 0.57 | 양호한 초점 |
| tSNR | 높음 | 양호한 시간적 신호 |
| Dummy scans | ≤ 2 volumes | 정상 |

#### Motion 비교: Film vs Rest

| 조건 | Mean FD | SD |
|------|---------|-----|
| Film | **0.17 mm** | 0.10 |
| Rest | **0.12 mm** | 0.04 |
| 차이 | t(448) = 2.72, p < 0.01 | |

**의외의 발견:**
- **Film에서 움직임이 더 많음** (기존 연구와 반대)
- 가능한 이유: 감정적 반응이 신체 움직임 유발?
- 그래도 전체적으로 FD는 낮은 편 (< 0.2mm)

#### 제외 기준

**논문에서는 MRI 품질로 피험자 제외하지 않음**

**권장 임계값 (연구자 선택):**

| 지표 | 권장 임계값 | 처리 |
|------|------------|------|
| FD | > 0.5 mm | time point censoring 또는 run 제외 |
| tSNR | < 30 | run 제외 고려 |
| DVARS | > 1.5 SD | time point flagging |

---

## Critical Discussion: 핵심 쟁점 및 한계

> 이 섹션은 Emo-FilM 데이터를 NBB에서 사용하기 전 반드시 이해해야 할 근본적 한계와 쟁점을 다룹니다.

### 핵심 쟁점 1: "개인이 경험한 정서"인가?

#### 근본적 문제

```
Annotation Study                    fMRI Study
──────────────                      ─────────
44명이 영화 보며                    30명이 영화 보며
emotion 평가                        fMRI 촬영
     ↓                                    ↓
Consensus Annotation           →    Brain Response
(44명의 평균)                         (30명 각자)
     ↓
   TARGET으로 사용

⚠️ 문제: 44명 ≠ 30명 (완전히 다른 사람들!)
```

**논문의 가정:**
> "평균적인 사람이라면 비슷한 감정 반응을 보일 것이다"

**이 가정이 맞다면:**
- Consensus annotation은 fMRI 피험자의 감정도 대표
- "Experienced emotion"이라 부를 수 있음

**이 가정이 틀리다면:**
- Consensus는 "평균적 반응"일 뿐, 특정 개인의 경험 아님
- fMRI 피험자 A가 특정 장면에서 슬펐는데, consensus가 "기쁨"이면 mismatch

#### Validation으로 충분한가?

**논문에서 한 것:**
- fMRI 피험자 30명이 **일부 clips에 대해** 사후 평가
- Consensus annotation과 r = 0.41 상관

**한계:**
1. **일부 clips만**: 전체 영화의 ~20.5%만 validation
2. **사후 평가**: 스캔 중이 아니라 스캔 후 (회상 기반)
3. **요약 통계**: 개인별 편차는 평균에 묻힘

```
개인차 예시 (가상):
───────────────────────────────────────
Clip X (슬픈 장면):
- Consensus (44명): Sadness = 0.72
- fMRI Subject 1: Sadness = 0.90 (더 강하게 반응)
- fMRI Subject 2: Sadness = 0.30 (둔감)
- fMRI Subject 3: Sadness = 0.80 (비슷)
- 평균 상관 = 0.65 (괜찮아 보임)

하지만 Subject 2의 뇌 활동은 Consensus와 안 맞음!
→ 이런 개인차가 모델 학습에 noise로 작용
```

#### NBB 관점에서의 의미

| 관점 | 해석 |
|------|------|
| **긍정적** | Consensus는 "평균적인 인간 반응"의 proxy로 사용 가능 |
| **부정적** | 개인의 실제 경험과 괴리 → noise ceiling 낮음 |
| **현실적** | 완벽한 "개인 경험" 데이터는 어차피 얻기 어려움 |

**결론:**
> Emo-FilM은 **"대표적/평균적 정서 반응"**을 제공하지만,
> **"개인이 경험한 정서"**라고 주장하기는 어려움.
> NBB에서는 이 한계를 인식하고, noise ceiling을 적절히 설정해야 함.

---

### 핵심 쟁점 2: "묘사된 감정" vs "경험된 감정"

#### 개념 구분

```
영화 장면: 주인공이 울고 있음
           ↓
      ┌────────────────┬────────────────┐
      ↓                ↓                ↓
묘사된 감정      경험된 감정       CPM 기반 경험
(Portrayed)    (Experienced)      (Emo-FilM)
      ↓                ↓                ↓
"캐릭터가       "나는 슬프다"     "나는 슬픔을 느낀다"
 슬퍼 보인다"                     + 평가(Appraisal)
                                  + 동기(Motivation)
                                  + 표현(Expression)
                                  + 신체(Physiology)
                                  + 느낌(Feeling)
```

| 유형 | 정의 | 예시 데이터셋 |
|------|------|--------------|
| **Portrayed** | 화면에 표현된 감정 (캐릭터, 음악 등) | StudyForrest |
| **Experienced** | 시청자가 실제로 느낀 감정 | HBN (7 emotions) |
| **CPM-based Experienced** | 이론적 프레임워크로 측정한 경험 | **Emo-FilM** |

#### Emo-FilM의 위치

**Emo-FilM은 "Portrayed"가 아닌 "Experienced"를 측정:**

```
Annotation 지시문 (추정):
"당신이 느끼는 감정의 강도를 표시하세요"
     ↓
"캐릭터가 느끼는 감정"이 아님!
     ↓
하지만 44명 consensus = 개인 경험의 평균화
```

**CPM 기반의 장점:**
1. 단순 감정 라벨 (Happy, Sad)보다 풍부한 정보
2. "왜" 그렇게 느꼈는지 추론 가능 (Appraisal component)
3. 행동/생리적 측면까지 포착

**CPM 기반의 한계:**
1. 50개 items가 실제 경험을 완전히 포착하는지 불분명
2. "내가 떨고 있다"는 자기 보고 ≠ 실제 떨림 측정

---

### 핵심 쟁점 3: 사후 ratings와의 차이

#### 비교

| 측면 | 사후 Ratings (Retrospective) | Emo-FilM (CARMA) |
|------|------------------------------|------------------|
| **시점** | 시청 후 | 시청 중 (실시간) |
| **기억 의존** | 높음 (회상 필요) | 낮음 (즉각 반응) |
| **시간 해상도** | 낮음 (이벤트별 또는 전체) | **높음 (1Hz)** |
| **인지 부하** | 낮음 (시청에 집중) | **중간** (rating하며 시청) |
| **Emotional Memory Bias** | 피크/끝 편향 | 실시간이라 적음 |

#### Emo-FilM의 trade-off

**장점 (vs 사후 ratings):**
- Peak-end bias 감소
- 시간적 dynamics 포착
- 미세한 변화 기록 가능

**단점 (vs 사후 ratings):**
- Dual-task 상황: 영화 시청 + rating
- 자연스러운 몰입 방해 가능성
- 반복 시청으로 인한 habituation

```
Dual-task 문제:
───────────────────────────────────────
일반 시청: 영화에 100% 몰입
                    ↓
            자연스러운 감정 반응

CARMA 시청: 영화 ~70% + Rating ~30% (추정)
                    ↓
            부분적으로 분산된 주의
            → 감정 반응이 약화되었을 수 있음
            → 또는 반응이 메타인지적으로 변형
```

---

### 핵심 쟁점 4: Consensus의 한계

#### 4명 합의의 통계적 의미

```
각 item × film 조합당:
- 원래 4~5명 할당
- Outlier 제거 후 3~4명 남음
- 이들의 평균 = Consensus
```

**문제점:**

| 이슈 | 설명 |
|------|------|
| **표본 크기** | 3~4명은 통계적으로 불안정 |
| **이상치 영향** | 1명만 달라도 consensus 크게 변함 |
| **개인차 손실** | 평균화로 개인 variability 사라짐 |

**예시:**
```
Item: Joy, Film: A
───────────────────────────────────────
Rater 1: [0.8, 0.7, 0.9, 0.6, ...]
Rater 2: [0.2, 0.3, 0.4, 0.2, ...]  ← 이 사람이 우울한 성향?
Rater 3: [0.7, 0.8, 0.8, 0.7, ...]
Rater 4: [0.6, 0.5, 0.7, 0.5, ...]
───────────────────────────────────────
Consensus: [0.58, 0.58, 0.70, 0.50, ...]

질문: Rater 2가 "틀린" 건가, 아니면 개인차인가?
→ 현재 방식은 Rater 2를 noise로 취급
```

#### 개인차 분석 부재

**논문에서 하지 않은 것:**
- 개인별 agreement 패턴 분석
- 특정 개인이 특정 item에서 일관되게 다른지
- 개인 특성 (성격, 정서 민감성)과 rating 패턴 관계

**NBB 시사점:**
- 개인 맞춤형 예측은 어려움
- 모델은 "평균적 반응자"를 예측하게 됨

---

### 종합: NBB에서 Emo-FilM 사용 시 인식해야 할 점

| 쟁점 | 현실 | 대응 방안 |
|------|------|----------|
| 개인 경험 vs 평균 | 평균적 반응임 | Noise ceiling을 낮게 설정 (r = 0.38~0.41) |
| 묘사 vs 경험 | 경험 기반이지만 완벽하지 않음 | CPM의 이론적 해석 활용 |
| 실시간 vs 사후 | 실시간이지만 dual-task 부담 | 장단점 인식하고 해석 |
| 4명 합의 | 통계적으로 불안정 | Item별 agreement 가중치 고려 |

**핵심 메시지:**

> Emo-FilM은 현존하는 emotion fMRI 데이터셋 중 **가장 풍부하고 이론적으로 근거 있는 annotation**을 제공하지만,
> "개인이 경험한 진정한 정서"의 완벽한 proxy는 아니다.
>
> NBB에서는 이 데이터의 **noise ceiling (r ≈ 0.38~0.41)**을 인식하고,
> 모델 성능을 이 기준에 대해 **상대적으로 평가**해야 한다.
>
> 동시에, **같은 한계는 대부분의 emotion annotation 데이터셋에 존재**하며,
> Emo-FilM이 이를 명시적으로 측정하고 보고한 점은 오히려 강점이다.

---

### 비교 분석: Emo-FilM vs Horikawa et al. (2020)

> **참고 논문**: Horikawa, T., Cowen, A.S., Keltner, D., & Kamitani, Y. (2020).
> The Neural Representation of Visually Evoked Emotion Is High-Dimensional, Categorical, and Distributed across Transmodal Brain Regions.
> *iScience*, 23(5), 101060.

#### 왜 이 논문과 비교하는가?

두 연구 모두 **naturalistic visual stimuli**로 유발된 **정서의 신경 표상**을 연구하며,
비슷한 설계적 한계(annotators ≠ fMRI subjects)를 공유하면서도 다른 접근법을 취함.

---

#### 두 데이터셋의 공통 구조 이해

> **핵심 먼저**: **두 데이터셋 모두 fMRI 데이터가 있습니다!**
>
> 감정 annotation이 fMRI 피험자와 다른 사람에게서 온다는 한계를 강조하다 보면,
> 마치 fMRI 데이터가 없는 것처럼 오해할 수 있음. 이 섹션에서 구조를 명확히 정리.

##### 두 데이터셋의 공통 구조

```
┌─────────────────────────────────────────────────────────────────┐
│                    두 데이터셋의 공통 구조                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   [영상 자극]                                                    │
│       │                                                         │
│       ├──────────────> [fMRI 피험자] ──> 뇌 데이터 (있음!)        │
│       │                  (스캐너 안)                             │
│       │                                                         │
│       └──────────────> [Annotation 피험자] ──> 감정 라벨         │
│                          (스캐너 밖)        ↑                    │
│                                           │                     │
│                              ⚠️ 이 사람들이 다름!                 │
└─────────────────────────────────────────────────────────────────┘
```

##### Emo-FilM 상세 구조

| 구성 요소 | 내용 |
|----------|------|
| **자극** | 14개 short films (~11분 평균) |
| **fMRI 피험자** | **30명** (스캐너 안에서 영화 시청) |
| **fMRI 데이터** | **있음!** (TR=1.3s, 3T Siemens) |
| **Annotation 피험자** | 44명 (스캐너 **밖**에서 영화 시청) |
| **Annotation 방식** | 1Hz continuous rating (CARMA 소프트웨어) |
| **Annotation 항목** | 50개 (CPM 기반 42개 + discrete 13개 - 5개 제외) |

**데이터 흐름:**
```
Emo-FilM:
────────────────────────────────────────────────────────
Step 1: 30명이 MRI 스캐너 안에서 14개 영화 시청
        → fMRI 데이터 획득 (볼륨 ~600-800개/film)

Step 2: 44명(다른 사람!)이 집에서 같은 영화 시청
        → 1Hz로 감정 rating (1초마다 슬라이더 위치 기록)
        → 50개 항목 각각에 대해 별도 시청

Step 3: 44명의 ratings를 평균 → "consensus annotation"

Step 4: fMRI 데이터(30명) + consensus annotation(44명 평균)
        → 분석/모델링
────────────────────────────────────────────────────────
```

##### Horikawa et al. 상세 구조

| 구성 요소 | 내용 |
|----------|------|
| **자극** | 2,181개 short videos (~5초) |
| **fMRI 피험자** | **5명** (스캐너 안에서 비디오 시청) |
| **fMRI 데이터** | **있음!** (7T, 고해상도) |
| **Annotation 피험자** | 다수 (Cowen & Keltner 2017 데이터 재사용) |
| **Annotation 방식** | Video-level rating (영상 전체에 1개 라벨) |
| **Annotation 항목** | 34개 categories + 14개 dimensions |

**데이터 흐름:**
```
Horikawa et al.:
────────────────────────────────────────────────────────
Step 1: 5명이 7T MRI 스캐너 안에서 2,181개 비디오 시청
        → fMRI 데이터 획득 (각 영상당 수 TR)

Step 2: 감정 annotation은 Cowen & Keltner (2017) 논문에서 가져옴
        → 별도의 참가자 수백-수천명이 이미 rating
        → 각 비디오에 34개 감정 범주 점수 + 14개 차원 점수

Step 3: fMRI 데이터(5명) + 외부 annotation(다수)
        → Neural decoding 분석
────────────────────────────────────────────────────────
```

##### 핵심 차이점 요약

| 측면 | **Emo-FilM** | **Horikawa et al.** |
|------|-------------|---------------------|
| **fMRI 피험자 수** | **30명** (많음) | **5명** (적음) |
| **자극 수** | 14개 films | **2,181개** videos (많음) |
| **자극 길이** | ~11분 (긴 narrative) | ~5초 (짧은 clip) |
| **시간 해상도** | **1Hz** (초 단위 dynamics) | Video-level (시간 dynamics 없음) |
| **이론 기반** | **CPM** (Scherer, 5 components) | 범주+차원 혼합 |
| **Annotator = Subject?** | **❌** (44명 ≠ 30명) | **❌** (외부 데이터) |

---

#### 기본 비교표

| 측면 | **Emo-FilM** (2025) | **Horikawa et al.** (2020) |
|------|---------------------|---------------------------|
| **자극 유형** | 14개 short films (~11분 평균) | 2,181개 short videos (~5초) |
| **자극 총 길이** | ~2.5시간 | ~3시간 (짧은 클립 다수) |
| **fMRI 피험자** | 30명 | **5명** |
| **Annotation 피험자** | 44명 | 다수 (Cowen & Keltner, 2017 데이터) |
| **Annotators = Subjects?** | **✗** | **✗** |
| **Emotion 이론** | **CPM** (Scherer) | **High-dimensional categories** (Cowen & Keltner) |
| **Annotation 수** | 50 items (5 components + discrete) | 34 categories + 14 dimensions = **48 features** |
| **시간 해상도** | **1Hz** (continuous) | Video-level mean |
| **분석 초점** | 데이터셋 제공 | **신경 표상 분석** (decoding/encoding) |
| **OpenNeuro** | O (ds004872, ds004892) | O (ds002425) |

#### 개인차를 누가 더 잘 담는가?

```
                    개인차 포착 가능성
                    ├─────────────────────────────────────┤
                    낮음                                   높음
                    │                                      │
Horikawa et al.    ├──■────────────────────────────────────┤
(5명, 2181 videos)  │  5명 뇌 데이터 + 외부 ratings
                    │  → 개인차 분석 어려움 (N=5)
                    │  → 평균적 표상 연구에 최적화
                    │
Emo-FilM           ├───────■──────────────────────────────┤
(30명, 14 films)    │        30명 뇌 데이터 + 외부 ratings
                    │        → 개인차 분석 가능성 있음 (N=30)
                    │        → 하지만 논문에서 분석 안 함
                    │
이상적 데이터셋     ├───────────────────────────────────■──┤
(Annotators=Subjects)        같은 사람이 annotation + fMRI
                             → 진정한 개인 경험 포착
```

**핵심 인사이트:**

| 데이터셋 | 강점 | 약점 |
|----------|------|------|
| **Horikawa** | 자극 다양성 극대화 (2181개), 전뇌 encoding 분석 | N=5로 개인차 분석 불가, 시간 dynamics 없음 |
| **Emo-FilM** | 시간 dynamics (1Hz), N=30, 이론 기반 | 자극 14개로 제한, 개인차 분석 미수행 |

##### Horikawa N=5의 한계는 자극 다양성으로 커버되는가?

> **논의 포인트**: N=5라는 적은 피험자 수가 2,181개라는 많은 자극으로 보완될 수 있을까?

**답: 연구 목적에 따라 다름**

```
┌─────────────────────────────────────────────────────────────────┐
│   연구 목적                    N=5로 가능?      자극 다양성 도움?  │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   Stimulus-level 표상 연구        ✅             ✅✅✅          │
│   "어떤 자극이 어떤 감정?"                                       │
│   → 2181개 자극 각각의 neural signature                         │
│   → Horikawa 논문이 성공적으로 검증                              │
│                                                                 │
│   Subject-level 일반화           ❌             ❌              │
│   "새로운 사람에게도 적용?"                                      │
│   → N=5로는 개인차 분석 불가                                     │
│   → 자극 수를 늘려도 새 피험자 예측 어려움                        │
│                                                                 │
│   Population-level 추론          ❌             ❌              │
│   "인간 일반에게 적용?"                                          │
│   → 통계적 검정력 부족                                           │
│   → 5명이 인류 대표라고 볼 수 없음                                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Horikawa et al.이 N=5로 성공한 이유:**

1. **연구 질문이 달랐음**: "개인차"가 아니라 "공통 표상"을 찾음
2. **자극당 충분한 데이터**: 5명 × 2181개 = 10,905 data points
3. **Cross-validation 전략**: 자극 기반 train/test split
4. **개인 내 분석**: 각 피험자 내에서 encoding/decoding 검증

**NBB 관점에서:**

| 평가 목적 | Horikawa (N=5) | Emo-FilM (N=30) |
|----------|----------------|-----------------|
| **Stimulus generalization** | ✅ 강함 (2181개) | 제한적 (14개) |
| **Subject generalization** | ❌ 약함 | 가능 (leave-subject-out) |
| **Cross-dataset transfer** | 어려움 | 더 현실적 |
| **개인 맞춤 모델** | 불가 | 제한적으로 가능 |

**결론:**

> Horikawa의 N=5는 **"emotion representation의 구조"**를 밝히는 데는 충분했지만,
> **"개인차를 예측하는 모델"**을 만드는 데는 적합하지 않음.
>
> NBB가 Brain Foundation Model의 **일반화 성능**을 평가하려면,
> **Emo-FilM (N=30)**이 더 적합한 benchmark가 될 수 있음.
>
> 두 데이터셋은 **다른 질문에 답하는** 상보적 자원이며,
> N=5 한계가 자극 다양성으로 "커버"된다기보다 **다른 종류의 강점**을 가진 것.

---

#### 사회적 정서 vs 기본 정서

**Horikawa et al.의 27 emotion categories:**
```
Aesthetic appreciation, Adoration, Amusement, Anxiety, Awe,
Awkwardness, Boredom, Calmness, Confusion, Craving, Disgust,
Empathic pain, Entrancement, Excitement, Fear, Horror, Interest,
Joy, Nostalgia, Relief, Romance, Sadness, Satisfaction,
Sexual desire, Surprise, Sympathy, Triumph
```

**Emo-FilM의 50 items (13 discrete + 37 CPM):**
- **Discrete**: Joy, Fear, Anger, Sadness, Disgust, Surprise, Contempt, Shame, Guilt, Pride, Compassion, Anxiety, Awe
- **CPM components**: Appraisal (12), Motivation (8), Expression (10), Physiology (5), Feeling (7)

**사회적 정서 측면:**

| 사회적 정서 | Horikawa | Emo-FilM |
|-------------|----------|----------|
| Empathy/Compassion | Empathic pain, Sympathy | Compassion |
| Social evaluation | Awkwardness | Shame, Guilt, Contempt |
| Relational | Romance, Adoration | (제한적) |
| Self-conscious | (제한적) | Shame, Guilt, Pride |

**인사이트:**
- Horikawa는 **relational emotions** (Romance, Adoration, Sympathy)가 더 풍부
- Emo-FilM은 **self-conscious emotions** (Shame, Guilt, Pride)와 **CPM components**가 더 상세
- **사회적 인지 연구**에는 Horikawa가 더 적합할 수 있음
- **정서 component 분석**에는 Emo-FilM이 더 적합

#### Transmodal Regions & Default Mode Network

**Horikawa et al.의 핵심 발견:**

```
Emotion representations are distributed across transmodal regions:
─────────────────────────────────────────────────────────────────
                    Unimodal                    Transmodal
                    (Visual)                    (DMN hub)
                       │                           │
                       ▼                           ▼
Visual Object ───────■─────────────────────────────────────────
Semantic      ─────────────■───────────────────────────────────
Emotion       ─────────────────────────────■───────────────────
                                            ↑
                                    "Far end of gradient"
                                    IPL, VMPFC, DMPFC, OFC
                                    = Theory of Mind network
```

**NBB 시사점:**
- 정서 표상은 **default mode network**에서 가장 잘 decode됨
- 이는 **Theory of Mind** 영역과 중첩
- → 정서 decoding 모델은 **사회적 인지**와 분리하기 어려울 수 있음

#### 범주 vs 차원: 어느 쪽이 더 좋은가?

**Horikawa et al.의 결론:**
> "Emotion categories substantially outperform affective dimensions"
> (34 categories > 14 dimensions)

**Emo-FilM의 설계:**
> CPM components (5개 차원 × 다수 items) + discrete emotions (13개 범주)
> → 두 접근을 **통합**하려는 시도

**비교:**

| 측면 | Horikawa (Categories 우세) | Emo-FilM (CPM 기반) |
|------|---------------------------|---------------------|
| Brain activity 예측 | Categories > Dimensions | (미분석) |
| 해석 가능성 | 범주 라벨로 직관적 | Component로 "왜" 설명 가능 |
| 개인차 | 범주 간 차이로 나타남 | Component 조합으로 나타날 수 있음 |
| 신경과학 적용 | Decoding 최적화 | 과정 기반 분석 가능 |

**NBB 시사점:**
- **Emotion tracking task**에서는 두 접근을 모두 테스트해볼 가치
- Horikawa의 결론을 Emo-FilM 데이터로 검증 가능 (CPM components vs discrete emotions)

#### 개인 경험 문제: 두 연구의 공통 한계

```
Horikawa et al.                         Emo-FilM
─────────────                           ────────
다수의 외부 raters ──────┐       ┌────── 44명 외부 raters
                         ↓       ↓
                    ┌─────────────┐
                    │  Consensus  │
                    │  Annotation │
                    └─────────────┘
                          ↓
                    ┌─────────────┐
                    │  Brain Data │
                    │  5명 / 30명  │
                    └─────────────┘

⚠️ 공통 한계: Annotation 피험자 ≠ fMRI 피험자
   → "개인이 경험한" 정서의 직접적 측정 아님
```

**차이점:**
- **Horikawa**: 이 한계를 **Limitations**에서 명시적으로 논의
- **Emo-FilM**: Validation (r=0.41)으로 간접 검증했지만 근본적 한계 인정

**두 연구 모두 가정하는 것:**
> "평균적인 사람은 비슷한 감정 반응을 보인다"

이 가정의 타당성은 **inter-subject correlation (ISC)** 수준에 의존.

#### NBB에서 두 데이터셋 활용 전략

| 연구 목표 | 추천 데이터셋 | 이유 |
|----------|--------------|------|
| **Emotion decoding** (정확도 최적화) | Horikawa | 다양한 자극, 범주 기반 |
| **Emotion dynamics** (시간 추적) | **Emo-FilM** | 1Hz continuous annotation |
| **Component 분석** (왜 이 감정인가?) | **Emo-FilM** | CPM 5 components |
| **사회적 정서** (empathy, romance) | Horikawa | Relational emotions 풍부 |
| **개인차 분석** (N 필요) | **Emo-FilM** (N=30) > Horikawa (N=5) | 피험자 수 |
| **Cross-dataset generalization** | 두 데이터셋 모두 | 상호 검증 |

#### 종합: 두 데이터셋의 상보성

```
Horikawa et al. (2020)              Emo-FilM (2025)
═══════════════════════════════════════════════════════
"What emotions are represented"  vs  "How emotions unfold"

자극 다양성 ★★★★★                   자극 다양성 ★★☆☆☆
시간 해상도 ★☆☆☆☆                   시간 해상도 ★★★★★
피험자 수   ★☆☆☆☆ (N=5)            피험자 수   ★★★☆☆ (N=30)
이론 기반   ★★★☆☆ (data-driven)    이론 기반   ★★★★★ (CPM)
사회적 정서 ★★★★☆                   사회적 정서 ★★☆☆☆
Decoding 검증 ★★★★★                Decoding 검증 ☆☆☆☆☆
```

**NBB 핵심 결론:**
> 두 데이터셋은 **상보적**이며, NBB에서 **둘 다 포함**하는 것이 이상적.
>
> - **Emo-FilM**: Timeseries prediction task의 ground truth
> - **Horikawa**: Category-based decoding benchmark
>
> 두 데이터셋에서 **공통으로 작동하는 모델**이 더 일반화 가능한 emotion representation을 학습했다고 볼 수 있음.

---

## Part D: NBB Application

### 9. NBB Task 정의

#### Emotion Tracking (Primary Task)

**Output Type:** Timeseries
**Target Complexity:** Affective

```
Input: fMRI 시계열 (t=1, 2, 3, ..., T)
       ↓
Model: Foundation Model / Ridge / LSTM
       ↓
Output: 50개 emotion annotation 시계열 예측
```

**구현 고려사항:**

| 항목 | 값 | 비고 |
|------|-----|------|
| TR | 1.3초 | fMRI sampling |
| Annotation | 1Hz | TR과 약간 다름 |
| HRF delay | ~4-5 TRs (~5-6.5초) | BOLD 지연 |
| Alignment 방법 | Resampling + HRF modeling | |

**Temporal Alignment:**

```python
# Annotation (1Hz) → fMRI TR (1.3s) 변환
annotation_tr = resample(annotation_1hz,
                         source_rate=1.0,
                         target_rate=1/1.3)

# HRF 고려
hrf_lag_tr = 4  # ~5.2초
fmri_aligned = fmri_data[hrf_lag_tr:]
annotation_aligned = annotation_tr[:-hrf_lag_tr]
```

#### Multi-Target Emotion Prediction

| Task | Target | Items | 난이도 |
|------|--------|-------|--------|
| Valence | Pleasant vs Unpleasant | 2개 | 쉬움 |
| Arousal | Intense, Calm | 2개 | 쉬움 |
| Basic Emotions | Joy, Fear, Anger, Sadness, Disgust | 5개 | 중간 |
| Full CPM | 50개 items 전체 | 50개 | 어려움 |
| CPM Components | 5개 평균 | 5개 | 중간 |

#### Emotion Peak Detection (Event Task)

**Output Type:** Event
**Target Complexity:** Affective

```
Annotation 시계열에서 peaks 추출:
       ↓
Emotion peaks → Event onset times
       ↓
fMRI → Event prediction / Event boundary detection
```

**구현:**
```python
from scipy.signal import find_peaks

# Joy annotation에서 peaks 찾기
peaks, properties = find_peaks(joy_annotation,
                               height=0.5,  # threshold
                               distance=5)  # min 5초 간격

# Event onset times
event_onsets = peaks * 1.0  # 1Hz → seconds
```

#### Cross-Film Generalization

**목표:** 다른 film에서도 일반화되는 모델 학습

**Train/Test Split 전략:**

| Strategy | Train | Test | 목적 |
|----------|-------|------|------|
| Within-film | Same film, different subjects | Same film, held-out subjects | Subject generalization |
| Across-film | 10 films | 4 films | **Film generalization** |
| Leave-one-out | 13 films | 1 film | 강건성 테스트 |

---

### 10. 다른 데이터셋과의 통합

#### NBB 5-Dataset 구성에서 Emo-FilM의 역할

| 데이터셋 | Primary Task | Target Complexity | 상호 보완점 |
|---------|-------------|-------------------|------------|
| Narratives | Surprisal | Semantic | 언어 처리 |
| Sherlock | Event boundary | Narrative | 서사 이해 |
| **Emo-FilM** | **Emotion tracking** | **Affective** | **감정 처리** |
| 심원목 교수님 | Recall | Narrative | 기억/회상 |
| TBD | Social emotion? | Affective? | - |

#### Emo-FilM의 고유 기여

1. **가장 상세한 emotion annotation** (50 items)
2. **이론 기반** (CPM → 해석 가능)
3. **Physiological data 포함** (HR, respiration, EDA)
4. **Validation 내장** (신뢰할 수 있는 ground truth)

#### Cross-Dataset 평가 가능성

| 공통 Task | Emo-FilM | Sherlock | HBN |
|----------|----------|----------|-----|
| Age/Sex | O | ? | O |
| Emotion | O (50 items) | 제한적 | O (7 items) |
| Valence | O | ? | O |

**Normalized Performance:**
```
Emo-FilM noise ceiling (ISC) → 계산 필요
모델 성능 / ISC = 상대적 성능
→ Cross-dataset 공정 비교
```

---

### 11. 핵심 파일 구조

#### OpenNeuro ds004872 (Annotations)

```
ds004872/
├── participants.tsv           # 44 annotators 정보
├── sub-01/
│   ├── beh/
│   │   ├── sub-01_task-film01_beh.tsv  # annotation 시계열
│   │   └── ...
│   └── ...
├── stimuli/
│   ├── film01.mp4             # 실제 film 파일
│   └── ...
└── derivatives/
    └── consensus/
        ├── film01_consensus.tsv  # consensus annotations
        └── ...
```

#### OpenNeuro ds004892 (fMRI)

```
ds004892/
├── participants.tsv           # 30 subjects 정보
├── sub-01/
│   ├── anat/
│   │   └── sub-01_T1w.nii.gz
│   ├── func/
│   │   ├── sub-01_task-film01_bold.nii.gz
│   │   ├── sub-01_task-film01_events.tsv
│   │   └── sub-01_task-film01_physio.tsv.gz
│   └── ...
└── derivatives/
    ├── mriqc/                 # 품질 지표
    └── preprocessed/          # 전처리된 데이터
```

#### 핵심 파일 설명

| 파일 | 내용 | 용도 |
|------|------|------|
| `*_beh.tsv` | Individual annotation (0-100, 1Hz) | 원본 데이터 |
| `*_consensus.tsv` | Consensus annotation (z-scored) | **NBB Task target** |
| `*_events.tsv` | Film onset/offset | Temporal alignment |
| `*_physio.tsv.gz` | HR, respiration, EDA (1000Hz) | 추가 target/feature |
| `*_bold.nii.gz` | fMRI 시계열 | **NBB Task input** |

---

### 12. 제한점 & 주의사항

#### 샘플 크기

| 항목 | 수 | 한계 |
|------|-----|------|
| fMRI 피험자 | 30명 | Cross-subject 분석에 제한적 |
| Films | 14개 | Film 다양성 제한 |
| 총 fMRI 길이 | ~2.5시간 | Narratives (~4.6h)보다 짧음 |

**완화 방안:**
- Leave-one-out cross-validation
- 다른 데이터셋과 통합 분석

#### Annotation Agreement

| 제한 | 영향 | 완화 방안 |
|------|------|----------|
| 평균 r = 0.38 | 낮지 않지만 완벽하지 않음 | Consensus 사용, noise ceiling 고려 |
| 일부 items r < 0.2 | 개인차 큰 items | 해당 items 제외 또는 가중치 조정 |

**해석:**
- r = 0.38은 naturalistic emotion ratings에서 **일반적인 수준**
- HBN emotion ratings (내부 연구)도 비슷한 수준
- **Consensus를 target으로 사용하면 noise 감소**

#### 문화적/언어적 제한

| 항목 | 현재 | 영향 |
|------|------|------|
| 참가자 | Swiss/European | 문화권 일반화 제한 |
| 영화 언어 | 영어 | 비영어권 확장 필요 |
| Annotation 언어 | 영어 items | 번역 시 미묘한 차이 가능 |

#### 기술적 고려사항

| 항목 | 주의점 |
|------|--------|
| TR mismatch | fMRI 1.3초 vs Annotation 1Hz → resampling 필요 |
| HRF delay | ~5-6초 delay 고려 |
| Film 편집 | Credits 제거됨 → timing 확인 필요 |
| Smoothing | 이미 6mm FWHM → 추가 smoothing 불필요 |

#### 근본적 한계 (Critical Discussion 참조)

> 상세 논의: [Critical Discussion](#critical-discussion-핵심-쟁점-및-한계) 섹션

| 한계 | 설명 | NBB 대응 |
|------|------|----------|
| **Annotators ≠ fMRI Subjects** | 44명 annotators와 30명 fMRI 피험자가 다름 | Noise ceiling을 r ≈ 0.38~0.41로 설정 |
| **반복 시청 효과** | 같은 영화 최대 6번 시청, 직접 검증 안 됨 | 선행 연구 인용에 의존 |
| **Item 순서 효과** | Item 제시 순서 랜덤화 여부 불명확 | Item 간 비교 시 주의 |
| **4명 합의 한계** | 3~4명 평균은 통계적으로 불안정 | Item별 agreement 가중치 |
| **개인차 분석 부재** | 개인 특성 - rating 패턴 관계 미분석 | 개인 맞춤 예측 어려움 인식 |
| **Dual-task 부담** | 시청하며 rating → 몰입 방해 가능 | 다른 데이터와 비교 해석 |

#### 다른 emotion fMRI 데이터셋 대비 위치

| 한계 유형 | Emo-FilM | HBN | Sherlock |
|----------|----------|-----|----------|
| Annotators = Subjects? | **✗** (44 vs 30) | **O** (같은 사람) | **O** (같은 사람) |
| 이론 기반? | **O** (CPM) | ✗ | ✗ |
| 시간 해상도? | **1Hz** | 1.2Hz | 이벤트별 |
| Item 풍부도? | **50개** | 7개 | 제한적 |
| 품질 보고? | **명시적** (r=0.38) | 일부 | 제한적 |

**결론:**
> Emo-FilM의 한계는 명확히 존재하지만, **대부분의 한계는 다른 emotion fMRI 데이터셋에도 공통으로 적용**된다.
> 오히려 Emo-FilM은 이러한 한계를 **투명하게 보고**하고, **품질 지표를 제공**한 점에서 더 신뢰할 수 있다.
>
> NBB에서는 이 데이터를 사용하되:
> 1. **절대 성능보다 상대 성능**으로 모델 평가
> 2. **Noise ceiling (r ≈ 0.4)** 대비 성능 해석
> 3. **Item별 가중치** 적용 고려 (agreement 높은 items 우선)

---

## Summary: NBB에서 Emo-FilM 활용

### Quick Reference Card

| 항목 | 값 |
|------|-----|
| **Primary Task** | Emotion Tracking (Timeseries → Affective) |
| **Target** | 50 emotion annotations (CPM-based) |
| **Input** | fMRI 시계열 (30 subjects × 14 films) |
| **TR** | 1.3초 |
| **Annotation** | 1Hz, z-scored consensus |
| **Quality** | Inter-rater r = 0.38, fMRI validation r = 0.41 |

### NBB 구현 우선순위

| 순위 | Task | 산출물 |
|------|------|--------|
| P0 | Data loader | `nbb/datasets/emofilm.py` |
| P0 | Annotation 정렬 | `scripts/align_emofilm.py` |
| P1 | Emotion Tracking task | `nbb/tasks/emotion_tracking.py` |
| P1 | Baseline 모델 | Ridge, LSTM |
| P2 | Physiological integration | HR, respiration features |
| P2 | Cross-dataset eval | Emo-FilM vs HBN emotion 비교 |

### 핵심 메시지

> Emo-FilM은 **affective neuroscience를 위해 설계된** 최초의 이론 기반(CPM)
> naturalistic fMRI 데이터셋이다. 50개의 풍부한 emotion annotation과
> 높은 시간 해상도(1Hz)는 NBB의 Emotion Tracking task를 위한
> **ideal한 ground truth**를 제공한다.

---

## 체크리스트

### 논문 읽기
- [x] Abstract
- [x] Background & Summary
- [x] Methods: Annotation Study
- [x] Methods: fMRI Study
- [x] Technical Validation
- [ ] Supplementary Materials (상세 item 목록)
- [ ] Data Records (BIDS 구조)

### NBB 구현
- [ ] OpenNeuro 데이터 다운로드 테스트
- [ ] BIDS 구조 확인
- [ ] Consensus annotation 로드 테스트
- [ ] fMRI-annotation alignment 프로토타입
- [ ] Baseline 모델 (Ridge) 테스트

### 파생 연구 (별도 파일로)
- [ ] 이 데이터를 인용한 논문 검색
- [ ] 주요 분석 방법 정리
- [ ] 재현 가능한 결과 확인

---

## References

1. Morgenroth, E., Moia, S., Vilaclara, L. et al. (2025). Emo-FilM: A multimodal dataset for affective neuroscience using naturalistic stimuli. *Scientific Data*, 12, 684.

2. Scherer, K.R. (1984). On the nature and function of emotion: A component process approach. *Approaches to Emotion*, 2293(317), 31.

3. Scherer, K.R., Shuman, V., Fontaine, J., & Soriano, C. (2013). The GRID meets the wheel: Assessing emotional feeling via self-report. Oxford University Press.

4. Baveye, Y., Dellandrea, E., Chamaret, C., & Chen, L. (2015). LIRIS-ACCEDE: A Video Database for Affective Content Analysis. *IEEE Trans. Affect. Comput.*, 6(1), 43-55.

5. **Horikawa, T., Cowen, A.S., Keltner, D., & Kamitani, Y. (2020). The Neural Representation of Visually Evoked Emotion Is High-Dimensional, Categorical, and Distributed across Transmodal Brain Regions. *iScience*, 23(5), 101060.** → [비교 분석 섹션](#비교-분석-emo-film-vs-horikawa-et-al-2020)

6. Cowen, A.S., & Keltner, D. (2017). Self-report captures 27 distinct categories of emotion bridged by continuous gradients. *PNAS*, 114(38), E7900-E7909.

7. Margulies, D.S., Ghosh, S.S., Goulas, A. et al. (2016). Situating the default-mode network along a principal gradient of macroscale cortical organization. *PNAS*, 113(44), 12574-12579.

---

#nbb #emofilm #emotion #cpm #affective #literature #horikawa
