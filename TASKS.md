# TASKS.md

BEACON Benchmark Task의 과학적 의미와 평가 방법입니다.

> **Last Updated**: 2026-01-07

---

## Task Categories

| Category | Description | Examples |
|----------|-------------|----------|
| **Demographic** | 피험자 특성 예측 | Sex, Age |
| **Perceptual** | 저수준 자극 특성 | Prosody (f0, intensity) |
| **Linguistic** | 언어 처리 | Word frequency, Syntax |
| **Semantic** | 의미 표상 | BERT/GloVe embeddings |
| **Affective** | 감정/주관적 경험 | Engagement, Arousal |
| **Cognitive** | 인지 기능 | Attention (RTV), Working Memory |
| **Neural Dynamics** | 뇌 상태 변화 | HMM States |
| **Context** | 인지 맥락 | Movie vs Task vs Rest, Temporal Structure |

---

## Demographic Tasks

### BM-SEX: Sex Classification

#### What
- **Input**: fMRI temporal mean (run-averaged)
- **Output**: Binary classification (M/F)

#### Why
- **뇌과학적 의미**: 뇌 구조/기능의 성차(sex differences)가 fMRI에 반영되는지 검증
- **관련 영역**: 전두엽 크기, 백질 연결성, 편도체 반응성 등에서 성차 보고됨
- **Baseline task**: 모든 fMRI 모델의 기본 검증용 (쉬운 task)

#### How
- **Metric**: Balanced Accuracy, AUC
- **Chance**: 50%
- **Expected**: 70-85% (linear model)

#### Datasets
- Le Petit Prince (112 subjects)
- SONG (27 subjects, F:15, M:12)
- GBU Temporal Learning (30 subjects, F:18, M:12)
- Narratives, Sherlock, Mr. Bean

#### References
- Ritchie et al. (2018) Cerebral Cortex - Sex differences in brain volume
- Joel et al. (2015) PNAS - Sex beyond the genitalia

---

### BM-AGE: Age Regression

#### What
- **Input**: fMRI temporal mean
- **Output**: Continuous age (years)

#### Why
- **뇌과학적 의미**: Brain Age Gap 연구의 기초
- **임상적 가치**: 뇌 노화 가속 → 신경퇴행성 질환 조기 발견
- **관련 변화**: Gray matter 감소, 백질 변성, 네트워크 효율성 감소

#### How
- **Metric**: MAE, Pearson Correlation
- **Expected MAE**: 5-8 years (linear model)

#### Datasets
- Le Petit Prince (18-40세)
- SONG (18-30세)

#### References
- Cole & Franke (2017) Trends in Neurosciences - Brain age prediction
- Kaufmann et al. (2019) Nature Neuroscience - Brain aging in 40,000 subjects

---

## Perceptual Tasks

### BM-PROSODY-F0: Pitch Tracking

#### What
- **Input**: fMRI timeseries
- **Output**: Fundamental frequency (f0) per TR

#### Why
- **뇌과학적 의미**: 청각 피질이 음성의 pitch 변화를 실시간 추적하는지 검증
- **관련 영역**: 우반구 청각 피질 (prosody 처리), 상측두회
- **언어 기능**: 억양, 감정, 강세 인식에 필수

#### How
- **Metric**: Pearson Correlation
- **HRF Correction**: Convolution (5s delay)
- **Expected r**: 0.1-0.3

#### Datasets
- Le Petit Prince (audio story)

#### References
- Poeppel (2003) Speech Communication - Asymmetry in speech processing
- Zatorre & Belin (2001) Cerebral Cortex - Spectral and temporal processing

---

### BM-PROSODY-INTENSITY: Intensity Tracking

#### What
- **Input**: fMRI timeseries
- **Output**: Sound intensity (dB) per TR

#### Why
- **뇌과학적 의미**: 주의(attention)와 관련된 청각 gain control 메커니즘
- **관련 현상**: 중요한 소리에 더 강하게 반응 (cocktail party effect)

#### How
- **Metric**: Pearson Correlation
- **Expected r**: 0.1-0.2

#### Datasets
- Le Petit Prince

---

## Linguistic Tasks

### BM-LOGFREQ: Word Frequency Tracking

#### What
- **Input**: fMRI timeseries
- **Output**: Log word frequency per word onset

#### Why
- **뇌과학적 의미**: 어휘 접근(lexical access) 비용이 뇌 활동에 반영되는지
- **관련 영역**: 좌측 측두엽, 하전두회
- **예측**: 드문 단어 → 더 강한 뇌 활동 (처리 비용 증가)

#### How
- **Metric**: Pearson Correlation
- **Expected r**: 0.05-0.15 (약한 효과)

#### Datasets
- Le Petit Prince

#### References
- Hauk et al. (2008) Brain and Language - Word frequency effects in fMRI

---

### BM-SYNTAX: Syntactic Complexity

#### What
- **Input**: fMRI timeseries
- **Output**: Parser complexity score per word
- **Variants**: Top-down, Bottom-up, Left-corner parsing

#### Why
- **뇌과학적 의미**: 문장 구조 처리 시 인지적 부하가 뇌에 반영되는지
- **관련 영역**: Broca 영역 (BA44/45), 상측두구
- **이론적 의미**: 어떤 parsing 전략이 인간 뇌와 가장 유사한가?

#### How
- **Metric**: Pearson Correlation
- **Expected r**: 0.05-0.15

#### Datasets
- Le Petit Prince

#### References
- Brennan et al. (2016) PLOS ONE - Syntactic complexity in naturalistic fMRI

---

## Semantic Tasks

### BM-SEMANTIC-BERT: BERT Embedding Prediction

#### What
- **Input**: fMRI timeseries
- **Output**: BERT embeddings (768→50 via PCA) per word

#### Why
- **뇌과학적 의미**: 뇌가 문맥적 의미(contextual semantics)를 인코딩하는지
- **LLM-Brain Alignment**: 언어 모델과 뇌 표상의 유사성 연구 핵심!
- **핵심 발견**: 같은 단어도 문맥에 따라 다른 뇌 표상

#### How
- **Metric**: Correlation, CKA, RSA
- **Expected r**: 0.1-0.3 (언어 영역)

#### Datasets
- Le Petit Prince
- Narratives

#### References
- Caucheteux & King (2022) Communications Biology - Language models and brain
- Schrimpf et al. (2021) PNAS - Neural language models predict brain activity

---

### BM-SEMANTIC-ENCODE: Voxelwise Semantic Encoding

#### What
- **Input**: Word embeddings (BERT/GloVe) timeseries
- **Output**: Predicted fMRI timeseries (voxelwise)
- **Direction**: Language model → Brain

#### Why
- **뇌과학적 의미**: 언어 모델의 의미 표상이 뇌 활동을 얼마나 잘 예측하는가?
- **Encoding Model 패러다임**: Stimulus → Brain response 매핑
- **핵심 질문**: 어떤 언어 모델이 뇌와 가장 잘 정렬되는가?
- **관련 영역**: STG (청각), Angular gyrus (의미), IFG (통합)

#### How
- **Metric**: Voxelwise correlation, Noise-corrected R²
- **Model**: Ridge regression (word embeddings → fMRI)
- **Noise ceiling**: Test story 반복 측정으로 계산
- **Expected r**: 0.1-0.4 (언어 영역), 0.05-0.2 (전체 cortex)

#### Datasets
- **UT Austin NL (ds003020)** ⭐ — 최적 (9 subjects × 84 stories, noise ceiling 가능)
- Le Petit Prince
- Narratives

#### Special Notes
- UT Austin NL이 이 task에 최적화된 데이터셋
- "wheretheressmoke" 반복으로 noise ceiling 계산 가능
- english1000sm.hf5에 사전 계산된 semantic feature space 포함

#### References
- LeBel et al. (2023) Scientific Data - UT Austin NL dataset
- Huth et al. (2016) Nature - Semantic maps in human cortex

---

### BM-SEMANTIC-DECODE: Brain-to-Text Semantic Decoding

#### What
- **Input**: fMRI timeseries
- **Output**: Predicted word embeddings
- **Direction**: Brain → Language model

#### Why
- **뇌과학적 의미**: 뇌 활동에서 언어적 의미를 복원할 수 있는가?
- **BCI 응용**: 의사소통 장애 환자를 위한 brain-to-text interface
- **핵심 발견**: GPT-4 수준 모델로 연속 언어 재구성 가능 (Tang et al. 2023)

#### How
- **Metric**: 2-Alternative Forced Choice (2AFC) accuracy, Cosine similarity
- **Model**: Ridge regression (fMRI → word embeddings) + GPT decoder
- **Expected 2AFC**: 70-80% (chance: 50%)

#### Datasets
- **UT Austin NL (ds003020)** ⭐ — 유일하게 검증된 데이터셋
- (다른 데이터셋: 피험자당 데이터 부족으로 어려움)

#### Special Notes
- ⚠️ **Very Hard Task**: 피험자당 ~6h+ 데이터 필요
- Tang et al. (2023)의 GPT decoder 재현용
- 개인화 모델 필수 (cross-subject 일반화 어려움)

#### References
- Tang et al. (2023) Nature Neuroscience - Semantic reconstruction from brain recordings (landmark)
- LeBel et al. (2023) Scientific Data - Dataset paper

---

### BM-WORDRATE: Word Rate Tracking

#### What
- **Input**: fMRI timeseries
- **Output**: Words per TR (from TextGrid alignment)

#### Why
- **뇌과학적 의미**: 청각 피질이 발화 속도를 실시간 추적하는지
- **관련 영역**: Superior temporal gyrus (STG), auditory cortex
- **저수준 통제 변수**: Semantic 분석의 기저 효과 제거용

#### How
- **Metric**: Pearson Correlation
- **HRF Correction**: Convolution (5s delay)
- **Expected r**: 0.2-0.4

#### Datasets
- UT Austin NL (ds003020)
- Le Petit Prince
- Narratives

#### References
- Brennan & Hale (2019) Cognition - Hierarchical structure in speech

---

## Affective Tasks

### BM-ENGAGE-TS: Continuous Engagement Prediction

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: Engagement rating (1-9) per TR

#### Why
- **뇌과학적 의미**: 주관적 몰입 경험이 뇌 활동에서 해독 가능한지
- **Affective Computing 핵심**: "뇌에서 주관적 경험을 읽을 수 있는가?"
- **관련 영역**: DMN (self-referential), 전전두엽 (평가), 측좌핵 (보상)

#### How
- **Metric**: Correlation, CCC (Concordance Correlation Coefficient)
- **HRF**: 이미 convolved 버전 제공
- **Expected r**: 0.2-0.4

#### Datasets
- SONG (sitcomep1, sitcomep2, documentary)
- Sherlock (engagement ratings available)

#### References
- Song et al. (2023) eLife - Neural dynamics and engagement

---

### BM-RTV: Attention (Response Time Variability)

#### What
- **Input**: fMRI timeseries (gradCPT)
- **Output**: 1/RTV (inverse response time variability) per TR

#### Why
- **뇌과학적 의미**: 주의력 변동이 뇌 활동에 반영되는지
- **장점**: 자기보고가 아닌 **객관적** 행동 측정치
- **임상적 연관**: ADHD, 수면장애, 뇌손상 환자에서 RTV 증가

#### How
- **Metric**: Pearson Correlation
- **Expected r**: 0.1-0.3

#### Datasets
- SONG (gradCPTface, gradCPTscene)

#### References
- Rosenberg et al. (2016) Nature Neuroscience - Sustained attention prediction
- Esterman et al. (2013) NeuroImage - gradCPT paradigm

---

## Neural Dynamics Tasks

### BM-STATE-TS: HMM State Decoding

#### What
- **Input**: fMRI timeseries
- **Output**: HMM state (1-4) per TR

#### Why
- **뇌과학적 의미**: 뇌가 이산적인 상태(discrete states)를 오가는지
- **Data-driven ground truth**: HMM으로 추론한 "실제" 뇌 상태
- **State 해석**:
  - State 1: DMN (내적 사고, mind-wandering)
  - State 2: DAN (외부 주의, task-focused)
  - State 3: SM (감각운동, 주의 산만)
  - State 4: Base (전환 허브, transition)

#### How
- **Metric**: Accuracy, F1-macro
- **Chance**: 25% (4 classes)
- **Expected**: 40-60%

#### Datasets
- SONG (all runs)

#### References
- Song et al. (2023) eLife - Large-scale neural dynamics
- Vidaurre et al. (2017) Nature Communications - Brain network dynamics

---

## Context Tasks

### BM-CONTEXT-7: 7-way Context Classification

#### What
- **Input**: fMRI temporal mean (run-level)
- **Output**: 7 context classes

#### Why
- **뇌과학적 의미**: 다른 인지 맥락이 뇌에 고유한 '지문(signature)'을 남기는지
- **응용**: Brain state decoding, BCI, 의식 모니터링
- **Network Reconfiguration**: 맥락에 따라 뇌 네트워크가 재구성되는지 검증

#### Classes
1. `sitcomep1` - 시트콤 ep1 (Movie)
2. `sitcomep2` - 시트콤 ep2 (Movie)
3. `documentary` - 다큐멘터리 (Movie)
4. `gradCPTface` - 얼굴 CPT (Task)
5. `gradCPTscene` - 장면 CPT (Task)
6. `rest1` - 휴식 1 (Rest)
7. `rest2` - 휴식 2 (Rest)

#### How
- **Metric**: Accuracy, Balanced Accuracy
- **Chance**: 14.3%
- **Expected**: 60-80%

#### Datasets
- SONG

#### References
- Gonzalez-Castillo et al. (2015) NeuroImage - Task vs rest classification

---

### BM-CONTEXT-3: 3-way Context Classification

#### What
- **Input**: fMRI temporal mean
- **Output**: Movie / Task / Rest

#### Why
- **뇌과학적 의미**: Naturalistic vs Task-based vs Resting 상태 구분
- **기본적 검증**: 맥락 구분 능력의 하한선

#### How
- **Chance**: 33.3%
- **Expected**: 80-95%

#### Datasets
- SONG

---

### BM-TEMPORAL-CONDITION: Temporal Structure Condition Classification ⭐

#### What
- **Input**: fMRI timeseries (90s movie clip = 60 volumes at TR=1.5s)
- **Output**: 3 classes (Intact, Scrambled-Fixed, Scrambled-Random)

#### Why
- **뇌과학적 의미**: Posterior Medial Network(PMN)가 시간 구조를 어떻게 인코딩하는지 검증
- **핵심 질문**: 같은 content, 다른 시간 순서 → 뇌 활동 패턴 차이?
- **학습 추적**: Scrambled-Fixed 조건에서 반복에 따른 학습 효과
- **관련 영역**: Precuneus, PCC, Angular Gyrus, Hippocampus

#### Classes
1. `Intact` - 원본 영화 순서 유지 (coherent narrative)
2. `Scrambled-Fixed` - 무작위 순서, 6회 동일 (learnable structure)
3. `Scrambled-Random` - 무작위 순서, 매번 다름 (no consistent structure)

#### How
- **Metric**: Balanced Accuracy, F1-macro
- **Chance**: 33.3%
- **Expected**: 50-70% (linear model), 70-85% (deep model)
- **Note**: 6 repetitions per clip → leave-repetition-out CV 가능

#### Datasets
- **GBU Temporal Learning (ds001545)** ⭐ — 유일한 해당 task 데이터셋

#### Implementation
```python
# Parse trial_type from events.tsv
def get_condition_label(trial_type):
    if trial_type.startswith("Intact"):
        return 0  # Intact
    elif trial_type.startswith("Scramble Fix"):
        return 1  # Scrambled-Fixed
    elif trial_type.startswith("Scramble Rnd"):
        return 2  # Scrambled-Random

# Data: 90s clip = 60 volumes (TR=1.5s)
# Volume mapping (after discarding first 3):
# Clip 1: volumes 5-64, Clip 2: 71-130, ...
```

#### References
- Aly et al. (2018) J Cogn Neurosci - Learning Naturalistic Temporal Structure in the PMN

---

## Event Tasks

### BM-EVENT-BOUNDARY: Event Boundary Detection

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: Binary boundary indicator per TR (1=boundary, 0=within-event)

#### Why
- **뇌과학적 의미**: 뇌가 연속적 경험을 discrete event로 분절(segmentation)하는지 검증
- **관련 영역**: Angular gyrus, Posterior Cingulate Cortex (PCC), Hippocampus
- **이론적 배경**: Event Segmentation Theory (Zacks & Swallow, 2007)
- **메커니즘**: Event boundary에서 DMN 활동 급증 → 기억 업데이트 신호

#### How
- **Metric**: F1, Precision, Recall, IoU (Intersection over Union)
- **Chance F1**: ~0.05 (sparse events)
- **Expected F1**: 0.3-0.5 (HMM baseline)

#### Datasets
- **Sherlock** (50 scenes, manually segmented) ⭐
- Mr. Bean (46 sub-events)

#### Special Notes (Sherlock)
- Scene annotation이 README에 TR 단위로 제공
- **Cropping 필수**: 피험자별로 시작/끝 TR crop 필요
- Part 1: 27 scenes, 946 TRs (cropped)
- Part 2: 23 scenes, 1030 TRs (cropped)

#### References
- Baldassano et al. (2017) Neuron - Discovering event structure (HMM 방법론)
- Zacks et al. (2001) Nature Neuroscience - Human brain activity time-locked to perceptual event boundaries

---

### BM-AROUSAL: Continuous Arousal Prediction

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: Arousal rating (1-9) per TR

#### Why
- **뇌과학적 의미**: 정서적 강도(emotional intensity)가 뇌 활동에서 해독 가능한지
- **이론적 배경**: Russell's Circumplex Model의 vertical axis
- **관련 영역**: Sensory cortex, frontal areas (arousal network)
- **임상적 가치**: 정서 장애(anxiety, PTSD) 바이오마커 연구

#### How
- **Metric**: Pearson Correlation, MSE
- **HRF Correction**: 외부 annotation은 이미 연속 시간에 정렬됨 → TR 단위 다운샘플링 필요
- **Expected r**: 0.27-0.58 (CPM baseline, Ke et al. 2025)

#### Datasets
- **Sherlock** (Ke et al. 2025 annotation) ⭐

#### Special Notes (Sherlock)
- **외부 Annotation 필요**: `github.com/jinke828/AffectPrediction`
- 120명 별도 평정자 (fMRI 피험자 아님) → Group-average 방식
- Arousal ISC: r = 0.502 (높은 피험자 간 일치도)
- ❌ participants.tsv 없음 → Sex/Age prediction 불가

#### References
- Ke et al. (2025) PLOS Computational Biology - Dynamic brain connectivity predicts emotional arousal
- Russell (1980) Journal of Personality and Social Psychology - Circumplex model of affect

---

### BM-VALENCE: Continuous Valence Prediction

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: Valence rating (1-9) per TR (positive-negative)

#### Why
- **뇌과학적 의미**: 정서적 유인가(positive vs negative)가 뇌에서 구분되는지
- **이론적 배경**: Russell's Circumplex Model의 horizontal axis
- **도전적 task**: Arousal과 달리 fMRI 예측이 어려움

#### How
- **Metric**: Pearson Correlation, MSE
- **Expected r**: 낮음 (Ke et al. 2025에서 일반화 실패)

#### Datasets
- **Sherlock** (Ke et al. 2025 annotation)

#### Special Notes
- ⚠️ **Hard Task**: Valence는 arousal과 달리 다른 영화로 일반화 실패
- Valence ISC: r = 0.700 (높지만 예측 어려움)
- 개인차가 크고 neural signature가 약함
- 연구용/도전 task로 적합

#### References
- Ke et al. (2025) PLOS Computational Biology - Arousal vs Valence double dissociation

---

### BM-SCENE: Scene Classification

#### What
- **Input**: fMRI segment (scene 단위 평균)
- **Output**: Scene ID (50 classes)

#### Why
- **뇌과학적 의미**: 각 narrative scene이 고유한 brain pattern을 가지는지
- **관련 연구**: Scene-specific reinstatement (Chen et al. 2017)

#### How
- **Metric**: Accuracy, F1-macro
- **Chance**: 2% (50 classes)
- **Expected**: 10-30% (위 chance)

#### Datasets
- Sherlock (50 scenes)

#### Special Notes
- ⚠️ **N수 제한**: 16명으로 50-class 분류는 과적합 위험 높음
- 연구 목적보다는 pilot/feasibility 수준
- Leave-one-subject-out CV 권장

#### References
- Chen et al. (2017) Nature Neuroscience - Shared memories reveal shared structure

---

### BM-RECALL: Memory Reinstatement

#### What
- **Input**: Movie watching fMRI + Recall fMRI
- **Output**: Pattern similarity (Movie-Recall correlation)

#### Why
- **뇌과학적 의미**: 기억 인출 시 인코딩 패턴이 재활성화되는지
- **핵심 현상**: Neural reinstatement (기억 재현)
- **관련 영역**: PCC, Angular gyrus, Hippocampus

#### How
- **Metric**: Correlation (scene-level pattern matching)
- **Expected r**: 0.08-0.25 (PCC ROI, Chen et al. 2017)

#### Datasets
- Sherlock (Movie + Free Recall)

#### Special Notes
- ⚠️ **고급 Task**: 복잡한 encoding-retrieval alignment 필요
- Recall 길이가 피험자마다 다름 (자유 회상)
- 각 피험자가 기억한 scene만 분석 가능
- Chen et al. (2017) 원본 연구 재현용

#### References
- Chen et al. (2017) Nature Neuroscience - Shared memories reveal shared structure

---

## Cognitive Tasks

### BM-WM: Working Memory Capacity

#### What
- **Input**: fMRI temporal mean (any run)
- **Output**: WM K score (1.5-4.4)

#### Why
- **뇌과학적 의미**: 휴식/과제 상태 fMRI에서 인지 능력 예측 가능한지
- **Brain-behavior relationship**: 개인차 연구의 핵심
- **관련 영역**: 전두-두정엽 네트워크, 해마

#### How
- **Metric**: Pearson Correlation
- **Expected r**: 0.2-0.4

#### Datasets
- SONG

#### References
- Finn et al. (2015) Nature Neuroscience - Functional connectome fingerprinting

---

## Quick Reference

### By Difficulty

| Difficulty | Tasks |
|------------|-------|
| **Easy** | BM-SEX, BM-CONTEXT-3, BM-SITCOM-EP, BM-WORDRATE |
| **Medium** | BM-AGE, BM-CONTEXT-7, BM-TEMPORAL-CONDITION, BM-WM, BM-AROUSAL, BM-EVENT-BOUNDARY, BM-SEMANTIC-ENCODE |
| **Hard** | BM-PROSODY, BM-ENGAGE-TS, BM-RTV, BM-STATE-TS, BM-VALENCE |
| **Very Hard** | BM-SEMANTIC-BERT, BM-SYNTAX, BM-SCENE, BM-RECALL, BM-SEMANTIC-DECODE |

### By Output Type

| Type | Tasks |
|------|-------|
| **Scalar Classification** | SEX, CONTEXT-7, CONTEXT-3, SITCOM-EP, SCENE |
| **Scalar Regression** | AGE, WM, ENGAGE-TRAIT, RECALL |
| **Timeseries Regression** | PROSODY, LOGFREQ, SYNTAX, ENGAGE-TS, RTV, AROUSAL, VALENCE, WORDRATE |
| **Timeseries Classification** | STATE-TS |
| **Event Detection** | EVENT-BOUNDARY |
| **Multivariate Timeseries** | SEMANTIC-BERT, SEMANTIC-GLOVE, STATE-PROB |
| **Encoding (Stim → Brain)** | SEMANTIC-ENCODE |
| **Decoding (Brain → Stim)** | SEMANTIC-DECODE |

### By Dataset

| Dataset | Tasks |
|---------|-------|
| **Le Petit Prince** | SEX, AGE, PROSODY, LOGFREQ, SYNTAX, SEMANTIC-BERT, SEMANTIC-ENCODE, WORDRATE |
| **Narratives** | SEX, AGE, STORY, COMPREHENSION, PROSODY, SEMANTIC-BERT, SEMANTIC-ENCODE, WORDRATE |
| **Sherlock** | AROUSAL, VALENCE, EVENT-BOUNDARY, SCENE, RECALL |
| **SONG** | SEX, AGE, ENGAGE-TS, ENGAGE-TRAIT, RTV, WM, STATE-TS, CONTEXT |
| **Mr. Bean** | EVENT-BOUNDARY, CONTENT, ORDERING |
| **UT Austin NL** | SEMANTIC-ENCODE ⭐, SEMANTIC-DECODE ⭐, WORDRATE |
| **Grand Budapest Hotel** | SEX ✅, AGE ⚠️, FACE-ONSET*, SCENE-BOUNDARY* |

*: 외부 annotation 필요
