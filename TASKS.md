# TASKS.md

BEACON Benchmark Task의 과학적 의미와 평가 방법입니다.

> **Last Updated**: 2026-01-10

---

## Task Categories

| Category | Description | Examples |
|----------|-------------|----------|
| **Demographic** | 피험자 특성 예측 | Sex, Age |
| **Psychological** | 심리 특성 예측 | Paranoia trait, Personality, Empathy |
| **Perceptual** | 저수준 자극 특성 | Prosody (f0, intensity) |
| **Linguistic** | 언어 처리 | Word frequency, Syntax |
| **Semantic** | 의미 표상 | BERT/GloVe embeddings |
| **Affective** | 감정/주관적 경험 | Engagement, Arousal, Valence |
| **Emotion** ⭐ | 다차원 정서 표상 | Discrete Emotion, 20D Emotion, Valence-TS, Arousal-TS |
| **Cognitive** | 인지 기능 | Attention (RTV), Working Memory, Fluid Intelligence |
| **Physiological** ⭐ | 뇌-신체 연결 | Heart Rate, Skin Conductance |
| **Neural Dynamics** | 뇌 상태 변화 | HMM States |
| **Context** | 인지 맥락 | Movie vs Task vs Rest, Temporal Structure |
| **Vision** | 시각 객체 표상 | Object classification, Animacy, Size, RSA |
| **Video Vision** ⭐ | 동적 시각 표상 | Action classification, Memorability, Video DNN encoding |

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
- Grand Budapest Hotel (25 subjects, F:13, M:12)
- **ParanoiaStory (22 subjects, F:11, M:11)** — 완벽한 1:1 균형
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

## Psychological Tasks

### BM-PARANOIA: Paranoia Trait Regression ⭐

#### What
- **Input**: fMRI temporal mean or timeseries features
- **Output**: Continuous GPTS-A score (16-40)

#### Why
- **뇌과학적 의미**: Trait-level paranoia가 뇌 활동 패턴에 반영되는지 검증
- **관련 영역**: TPJ, mPFC, precuneus (Theory of Mind 네트워크)
- **임상적 가치**: Psychosis spectrum 연구, 정신분열증 prodrome 탐지
- **핵심 발견**: 높은 paranoia 성향 → 모호한 사회적 상황에서 mentalizing 영역 활동 증가 (Finn et al. 2018)

#### How
- **Metric**: Pearson Correlation, MAE, MSE
- **Score Range**: 16-40 (GPTS-A subscale)
- **Expected r**: 0.2-0.4 (exploratory)

#### Datasets
- **ParanoiaStory (ds001338)** ⭐ — 유일한 데이터셋 (22 subjects, GPTS-A score)

#### Implementation
```python
from beacon.tasks import ParanoiaRegressionTask

task = ParanoiaRegressionTask(dataset)
X_train, y_train, X_test, y_test = task.prepare_data()
# y: GPTS-A score (continuous, 16-40)

model.fit(X_train, y_train)
predictions = model.predict(X_test)
r = pearson_correlation(predictions, y_test)
```

#### Scientific Background

**GPTS-A (Green Paranoid Thoughts Scale - Subscale A)**:
- 16문항으로 "타인이 나를 주목/관찰한다는 믿음" 측정
- 일반 인구에서 연속체로 분포 (임상적 paranoia ↔ 정상 범위)
- 본 데이터셋 범위: 16-40 (건강한 성인)

**연구 설계의 독창성**:
- 의도적으로 모호한 사회적 narrative 사용
- 동일 자극에 대해 개인마다 다른 해석 (신뢰 vs 의심)
- ISC 분석으로 paranoia 성향에 따른 뇌 동기화 차이 발견

#### References
- Finn et al. (2018) Nature Communications - Trait paranoia shapes ISC
- Green et al. (2008) Psychological Medicine - GPTS scale development

---

### BM-PARANOIA-CLASS: Paranoia Binary Classification

#### What
- **Input**: fMRI temporal mean
- **Output**: Binary (Low ≤18 vs High ≥19)

#### Why
- 원 논문(Finn et al. 2018)의 분석 방식 재현
- Continuous score → binary split으로 해석 용이

#### How
- **Metric**: Balanced Accuracy, AUC
- **Chance**: 50%
- **Expected**: 60-75%

#### Datasets
- **ParanoiaStory (ds001338)** — 완벽한 균형 (Low: 11, High: 11)

#### References
- Finn et al. (2018) Nature Communications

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

### BM-SPEECH-EFFECTIVENESS: Speech Effectiveness Classification ⭐

#### What
- **Input**: fMRI temporal mean (per run)
- **Output**: Binary classification (High vs Low effectiveness speech)

#### Why
- **뇌과학적 의미**: 연설의 전달력이 청중 뇌 활동에 차별적 패턴을 만드는지 검증
- **Neural synchrony 연구**: 효과적 연설이 청중 간 더 높은 ISC를 유발하는지
- **관련 영역**: Language network, attention network, social cognition areas
- **응용**: 교육, 커뮤니케이션, 프레젠테이션 효과성 연구

#### How
- **Metric**: Balanced Accuracy, AUC
- **Chance**: 50%
- **Expected**: 60-75%

#### Classes
1. `HSS` - High-Scoring Speech (높은 전달력)
2. `LSS` - Low-Scoring Speech (낮은 전달력)

#### Datasets
- **Public Speaking (ds005920)** ⭐ — 유일한 해당 task 데이터셋

#### Implementation
```python
# participants.tsv에서 조건 추출
def get_effectiveness_label(subject_id, run):
    # run1, run2 컬럼에서 HSS/LSS 확인
    condition = participants.loc[subject_id, f'run{run}']
    return 1 if condition == 'HSS' else 0

# N = 60 samples (29 complete × 2 + 2 partial)
```

#### References
- Wang et al. (2025) Scientific Data - Public speaking dataset

---

### BM-ENGAGE-18D: Multi-dimensional Engagement Prediction ⭐

#### What
- **Input**: fMRI temporal mean (per run)
- **Output**: 18-dimensional engagement rating vector

#### Why
- **뇌과학적 의미**: 세분화된 engagement 차원이 각각 다른 뇌 영역/네트워크와 연관되는지
- **기존 연구 확장**: 단일 engagement (SONG) vs 18차원 (Public Speaking)
- **Factor analysis**: 잠재 engagement 구조와 neural basis 추출
- **관련 영역**: DMN, attention network, reward circuit, language areas

#### How
- **Metric**: Mean Pearson Correlation across 18 dimensions
- **Alternative Metric**: Multi-target R², individual dimension correlations
- **Expected r**: 0.1-0.3 (average across dimensions)

#### Dimensions (예상)
1. Attention
2. Comprehension
3. Interest
4. Enjoyment
5. Emotional engagement
6. Narrative transport
7. Presence
8. Speaker credibility
9. Persuasion
10. Informativeness
11. Clarity
12. Delivery quality
13. Vocal variety
14. Body language
15. Eye contact
16. Audience connection
17. Overall effectiveness
18. Memorability

#### Datasets
- **Public Speaking (ds005920)** ⭐ — 유일한 해당 task 데이터셋

#### Special Notes
- ⚠️ External annotation 필요: [Figshare Collection](https://doi.org/10.6084/m9.figshare.c.7734407.v1)
- Post-hoc rating (timeseries 아님, run-level scalar)
- Multi-target regression task

#### Variants
- BM-ENGAGE-SPEAKER: Speaker-related dimensions (credibility, delivery, etc.)
- BM-ENGAGE-CONTENT: Content-related dimensions (informativeness, clarity, etc.)
- BM-ENGAGE-AUDIENCE: Audience response dimensions (connection, persuasion, etc.)

#### References
- Wang et al. (2025) Scientific Data - Public speaking dataset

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

## Vision Tasks

### BM-OBJECT-720: 720-way Object Classification

#### What
- **Input**: Single-trial fMRI beta (from GLMsingle)
- **Output**: 720-class object concept prediction

#### Why
- **뇌과학적 의미**: 시각 피질이 720개 객체 카테고리를 분별 가능한 수준으로 인코딩하는지 검증
- **Visual Object Recognition**: 인간 시각 시스템의 객체 표상 분별력 측정
- **관련 영역**: Inferior temporal cortex (IT), Lateral occipital complex (LOC), Fusiform gyrus
- **Foundation Model 평가**: 시각 모델의 brain alignment 평가 핵심 task

#### How
- **Metric**: Top-1 Accuracy, Top-5 Accuracy, F1-macro
- **Chance**: 0.14% (1/720)
- **Expected Top-1**: 5-15%, Top-5: 15-35%
- **Model**: Logistic regression (multinomial), SVM, Ridge classifier

#### Datasets
- **THINGS-fMRI (ds004192)** ⭐ — 유일한 해당 task 데이터셋

#### Implementation
```python
from sklearn.linear_model import LogisticRegression
import numpy as np

# Load GLMsingle betas: (n_trials, n_voxels)
# Labels: concept_id (0-719)

clf = LogisticRegression(
    multi_class='multinomial',
    solver='lbfgs',
    max_iter=1000,
    C=1.0
)
clf.fit(X_train, y_train)

# Top-1 Accuracy
top1_acc = clf.score(X_test, y_test)

# Top-5 Accuracy
proba = clf.predict_proba(X_test)
top5 = np.argsort(proba, axis=1)[:, -5:]
top5_acc = np.mean([y_test[i] in top5[i] for i in range(len(y_test))])
```

#### Special Notes
- ⚠️ **Dense sampling**: 3명 × 8,740 images → subject-specific model
- Cross-validation: Leave-session-out (12 sessions) or Leave-image-out
- Noise ceiling 제공됨 → 최대 예측 가능성 평가 가능
- Visual cortex ROI mask 사용 권장 (whole-brain보다 효율적)

#### References
- Hebart et al. (2023) eLife - THINGS-data
- Kriegeskorte et al. (2008) Neuron - Representational similarity analysis

---

### BM-ANIMACY: Animate vs Inanimate Classification

#### What
- **Input**: Single-trial fMRI beta
- **Output**: Binary classification (Animate/Inanimate)

#### Why
- **뇌과학적 의미**: Animacy가 시각 객체 표상의 핵심 차원인지 검증
- **검증된 조직화**: IT cortex에서 animate/inanimate 축이 잘 확립됨
- **관련 영역**: Ventral temporal cortex, Superior temporal sulcus (STS)
- **이론적 배경**: Animate 객체는 agency, biological motion 처리와 연결

#### How
- **Metric**: Balanced Accuracy, AUC-ROC
- **Chance**: 50%
- **Expected**: 70-85% (linear model)

#### Classes
1. `Animate` - 동물, 사람, 곤충 등 살아있는 존재
2. `Inanimate` - 도구, 차량, 가구 등 무생물

#### Datasets
- **THINGS-fMRI (ds004192)** ⭐

#### Implementation
```python
# Animacy labels from THINGS database
# 720 concepts → binary animacy coding

from sklearn.svm import SVC

clf = SVC(kernel='linear', C=1.0)
clf.fit(X_train, y_animacy_train)
balanced_acc = balanced_accuracy_score(y_animacy_test, clf.predict(X_test))
```

#### Special Notes
- THINGS database에 animacy coding 포함
- 상대적으로 쉬운 baseline task
- IT cortex ROI에서 높은 성능 기대

#### References
- Konkle & Caramazza (2013) Journal of Neuroscience - Animate/Inanimate organization
- Hebart et al. (2023) eLife - THINGS-data

---

### BM-SIZE: Real-world Size Regression

#### What
- **Input**: Single-trial fMRI beta
- **Output**: Log real-world object size (continuous)

#### Why
- **뇌과학적 의미**: 객체의 실제 크기(real-world size)가 시각 피질에 인코딩되는지
- **핵심 발견**: Size는 animacy와 직교하는 IT cortex의 두 번째 주요 축
- **관련 영역**: Occipitotemporal cortex (medial-lateral gradient)
- **이론적 의미**: Retinal size와 무관하게 canonical size 인코딩

#### How
- **Metric**: Pearson Correlation, R², MAE
- **Expected r**: 0.2-0.4

#### Datasets
- **THINGS-fMRI (ds004192)** ⭐

#### Implementation
```python
from sklearn.linear_model import Ridge
from scipy.stats import pearsonr

# Log real-world size (cm → log scale)
reg = Ridge(alpha=1.0)
reg.fit(X_train, y_size_train)
predictions = reg.predict(X_test)
r, p = pearsonr(predictions, y_size_test)
```

#### Special Notes
- Size annotation: THINGS database 또는 외부 norms (Konkle & Oliva, 2012)
- Log 변환 권장 (spanning multiple orders of magnitude)
- Medial-lateral gradient in occipitotemporal cortex

#### References
- Konkle & Oliva (2012) Neuron - Real-world size organization
- Hebart et al. (2023) eLife - THINGS-data

---

### BM-RSA-SIMILARITY: Representational Similarity Analysis

#### What
- **Input**: Neural RDM (from GLMsingle betas)
- **Output**: Correlation with behavioral similarity matrix
- **Direction**: Neural → Behavioral

#### Why
- **뇌과학적 의미**: 시각 피질의 표상 구조가 인간 지각적 유사성과 일치하는지
- **RSA 패러다임**: Representational geometry 비교의 표준 방법
- **Behavioral ground-truth**: 4.7M 유사성 판단 (THINGS-behavior)
- **핵심 질문**: 어떤 뇌 영역이 행동과 가장 잘 정렬되는가?

#### How
- **Metric**: Spearman r (neural RDM vs behavioral RDM)
- **Noise ceiling**: Upper/lower bound 계산
- **Expected r**: 0.3-0.5 (IT cortex)

#### Implementation
```python
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

# Neural RDM (1 - correlation distance)
neural_rdm = 1 - squareform(pdist(betas, metric='correlation'))

# Behavioral RDM (from THINGS-behavior)
behavioral_rdm = load_things_similarity_matrix()

# RSA: Spearman correlation between RDMs
# Only upper triangular (excluding diagonal)
mask = np.triu_indices(n_concepts, k=1)
r, p = spearmanr(neural_rdm[mask], behavioral_rdm[mask])
```

#### Datasets
- **THINGS-fMRI (ds004192)** ⭐ — 유일한 대규모 RSA 데이터셋

#### Special Notes
- ⚠️ **External data 필요**: THINGS-behavior similarity matrix
- 720×720 RDM → 259,560 unique pairs
- ROI-level 또는 searchlight RSA 가능
- Noise ceiling으로 explainable variance 평가

#### References
- Hebart et al. (2023) eLife - THINGS-data
- Kriegeskorte et al. (2008) Frontiers - RSA tutorial
- Hebart et al. (2020) PNAS - THINGS similarity judgments

---

### BM-DNN-ENCODING: DNN Visual Encoding Model

#### What
- **Input**: DNN features (e.g., ResNet, CLIP, DINO, ViT)
- **Output**: Predicted fMRI response (voxelwise)
- **Direction**: DNN → Brain

#### Why
- **뇌과학적 의미**: 어떤 시각 모델이 뇌와 가장 잘 정렬되는가?
- **Foundation Model 평가**: Visual foundation models의 brain alignment
- **핵심 질문**: CLIP vs DINO vs ViT vs ConvNet 비교
- **Layer-wise 분석**: Early layers → low-level areas, Late layers → high-level areas

#### How
- **Metric**: Noise-normalized R² (fraction of explainable variance)
- **Model**: Ridge regression (DNN features → fMRI)
- **Noise ceiling**: Split-half reliability
- **Expected R²**: 0.1-0.3 (visual cortex)

#### Implementation
```python
from sklearn.linear_model import RidgeCV
import torch

# Extract DNN features
model = torch.hub.load('facebookresearch/dinov2', 'dinov2_vitb14')
features = model(images)  # (n_images, feature_dim)

# Encoding model
alphas = np.logspace(-3, 3, 10)
reg = RidgeCV(alphas=alphas)
reg.fit(features_train, fmri_train)

# Noise-normalized R²
predictions = reg.predict(features_test)
r2 = 1 - np.sum((fmri_test - predictions)**2) / np.sum((fmri_test - fmri_test.mean())**2)
r2_normalized = r2 / noise_ceiling  # fraction of explainable variance
```

#### Datasets
- **THINGS-fMRI (ds004192)** ⭐

#### Special Notes
- ⚠️ **Hard Task**: 많은 이미지 feature 추출 필요
- DNN feature 추출: 8,740 images × 여러 모델
- Layer-wise 분석: 각 layer별로 encoding 성능 비교
- Cortical hierarchy mapping: Early visual → V1-V4, High-level → IT

#### References
- Hebart et al. (2023) eLife - THINGS-data
- Conwell et al. (2023) PNAS - Comparing vision models
- Guclu & van Gerven (2015) Journal of Neuroscience - Deep learning and visual cortex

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

### BM-COGNITION-FLUID: Fluid Intelligence Prediction ⭐

#### What
- **Input**: fMRI temporal mean (7T movie-watching)
- **Output**: Fluid intelligence composite score (HCP behavioral)

#### Why
- **뇌과학적 의미**: 유동지능(fluid intelligence)이 영화 시청 중 뇌 활동에서 예측 가능한지
- **Brain-behavior link**: 일상적 자극 처리에서 인지 능력 반영
- **관련 영역**: Frontoparietal network, default mode network
- **임상적 가치**: 인지 저하 조기 발견 가능성

#### How
- **Metric**: Pearson Correlation, R², MAE
- **Components**: PMAT24, ListSort, CardSort (HCP measures)
- **Expected r**: 0.2-0.4

#### Datasets
- **HCP 7T Movie** ⭐ — 유일한 대규모 N (178명) + 광범위한 인지 데이터

#### Implementation
```python
from beacon.tasks import FluidIntelligenceTask

# HCP behavioral data에서 fluid intelligence 점수 추출
# CogFluidComp_Unadj 또는 개별 변수 (PMAT24, ListSort 등)
task = FluidIntelligenceTask(
    dataset=hcp_movie_dataset,
    measure='CogFluidComp_Unadj'  # Composite score
)
```

#### Special Notes
- ⚠️ **Data Access**: ConnectomeDB 등록 + Restricted data 동의 필요
- HCP Pipeline으로 전처리 완료된 데이터 사용
- 7T ultra-high resolution (1.6mm) → 세밀한 패턴 분석 가능
- 3T 데이터와 비교 연구 가능

#### References
- Finn et al. (2015) Nature Neuroscience - Individual prediction from connectome
- Dubois et al. (2018) Psychological Science - Cognitive measures from HCP

---

### BM-PROCSPEED: Processing Speed Prediction

#### What
- **Input**: fMRI temporal mean (7T movie-watching)
- **Output**: Processing speed composite score (HCP behavioral)

#### Why
- **뇌과학적 의미**: 처리 속도가 뇌 활동 패턴에서 예측 가능한지
- **관련 영역**: White matter integrity, frontoparietal efficiency
- **임상적 가치**: 노화, 인지저하 연구의 핵심 지표

#### How
- **Metric**: Pearson Correlation, R²
- **Components**: ProcSpeed, Pattern Comparison (HCP measures)
- **Expected r**: 0.15-0.35

#### Datasets
- **HCP 7T Movie** ⭐

#### References
- Salthouse (1996) Psychological Review - Processing speed theory
- HCP behavioral documentation

---

## Physiological Tasks

### BM-PHYSIO-HR: Heart Rate Prediction from fMRI ⭐

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: Heart rate timeseries (continuous bpm)

#### Why
- **뇌과학적 의미**: 뇌-심장 연결(brain-heart coupling)이 정서 처리에서 어떻게 나타나는지
- **Interoception 연구**: 신체 상태 인식의 신경 기반
- **관련 영역**: Insula, anterior cingulate cortex (ACC), amygdala
- **임상적 가치**: 불안장애, PTSD에서 brain-body coupling 이상

#### How
- **Metric**: Pearson Correlation, MSE
- **HRF Correction**: 생리 신호와 BOLD 시간 지연 고려
- **Expected r**: 0.1-0.3

#### Datasets
- **Emo-FiLM (ds004892)** ⭐ — HR, Respiration, EDA 동시 측정
- SONG (일부)

#### Implementation
```python
from beacon.tasks import PhysioHRTask

task = PhysioHRTask(
    dataset=emofilm_dataset,
    hr_column='heart_rate',
    resample_to_tr=True
)
```

#### Special Notes
- ⚠️ Emo-FiLM에서 fMRI와 동시 측정된 생리 데이터 사용
- 주관적 정서 보고와 객관적 생리 반응의 불일치 연구 가능
- Arousal과의 관련성 분석

#### References
- Critchley & Harrison (2013) Nature Reviews Neuroscience - Visceral influences on brain and behavior
- Mulcahy et al. (2019) NeuroImage - Heart-brain coupling

---

### BM-PHYSIO-EDA: Skin Conductance Prediction from fMRI

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: Electrodermal activity (skin conductance) timeseries

#### Why
- **뇌과학적 의미**: 자율신경계 반응(arousal)이 뇌 활동에서 예측 가능한지
- **관련 영역**: Insula, amygdala, ventromedial PFC
- **Arousal 지표**: Sympathetic nervous system 활성화 반영

#### How
- **Metric**: Pearson Correlation
- **Expected r**: 0.1-0.25

#### Datasets
- **Emo-FiLM (ds004892)** ⭐

#### References
- Nagai et al. (2004) NeuroImage - Insular cortex and skin conductance

---

## Emotion Tasks (신규)

### BM-EMOTION-20: 20-dimensional Emotion Timeseries Prediction ⭐

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: 20-dimensional affective state vector per TR

#### Why
- **뇌과학적 의미**: 정서가 단일 차원(valence-arousal)을 넘어 다차원적으로 표상되는지
- **Affective Computing**: 세분화된 정서 상태 예측
- **관련 영역**: Limbic system, prefrontal cortex, insula
- **이론적 의의**: 정서 구성주의(constructionism) vs 기본정서(basic emotions) 논쟁

#### How
- **Metric**: Mean correlation across 20 dimensions, Multi-target R²
- **Expected r**: 0.1-0.3 (average across dimensions)

#### 20 Affective States
1. Happy, Sad, Fear, Anger, Surprise, Disgust (Basic 6)
2. Anxiety, Excitement, Calm, Tension, Hope, Frustration (Extended)
3. Love, Contempt, Shame, Pride, Guilt, Empathy, Nostalgia, Awe (Complex)

#### Datasets
- **REELMO** ⭐ — 1,060시간 annotation, 20D 정서 측정
- (fMRI: 20명, Jojo Rabbit movie)

#### Implementation
```python
from beacon.tasks import MultiEmotionTimeseriesTask

task = MultiEmotionTimeseriesTask(
    dataset=reelmo_dataset,
    n_dimensions=20,
    aggregate_method='group_mean'  # 161 raters 평균
)
```

#### Special Notes
- ⚠️ **Hard Task**: 20차원 동시 예측
- Behavioral annotation (161명)과 fMRI (20명) 분리
- DNN features (Visual, Acoustic, Semantic) 제공 → Multimodal 연구 가능
- 개인차 (성격, 공감)와 정서 동기화 연구 가능

#### References
- Sampaolo et al. (2025) Scientific Data - REELMO dataset
- Cowen & Keltner (2017) PNAS - Self-report captures 27 distinct categories of emotion

---

### BM-DISCRETE-EMOTION: 6-way Discrete Emotion Classification ⭐

#### What
- **Input**: fMRI segment (영화 장면 단위)
- **Output**: 6개 기본 정서 중 하나 (Classification)

#### Why
- **뇌과학적 의미**: 기본 정서(basic emotions)가 고유한 뇌 패턴을 가지는지
- **이론적 배경**: Ekman의 기본 정서 이론 검증
- **관련 영역**: Amygdala, insula, orbitofrontal cortex
- **응용**: Affective BCI, 정서 장애 진단

#### How
- **Metric**: Balanced Accuracy, F1-macro
- **Chance**: 16.7% (6 classes)
- **Expected**: 25-40% (위 chance)

#### Classes
1. `Joy/Happiness` — 기쁨
2. `Sadness` — 슬픔
3. `Fear` — 공포
4. `Anger` — 분노
5. `Surprise` — 놀람
6. `Disgust` — 혐오

#### Datasets
- **Emo-FiLM (ds004892)** ⭐ — CPM 기반 50개 정서 항목 (6개 기본 정서 포함)

#### Implementation
```python
from beacon.tasks import DiscreteEmotionTask

task = DiscreteEmotionTask(
    dataset=emofilm_dataset,
    categories=['joy', 'sadness', 'fear', 'anger', 'surprise', 'disgust'],
    aggregation='peak'  # 장면 내 최대 정서
)
```

#### Special Notes
- ⚠️ Annotation은 연속 평정 → 이산 분류로 변환 필요
- Inter-rater agreement (44 raters, mean r=0.38) 고려
- Component Process Model (CPM) 기반 다차원 정서 분석 가능

#### References
- Scherer (2005) Social Science Information - Component Process Model
- Morgenroth et al. (2024) - Emo-FiLM dataset

---

### BM-VALENCE-TS: Valence Timeseries Prediction (연속) ⭐

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: Valence rating (1-9) per TR (continuous positive-negative)

#### Why
- **뇌과학적 의미**: 정서적 유인가(positive vs negative)의 연속적 추적
- **핵심 정서 차원**: Russell's Circumplex Model의 horizontal axis
- **관련 영역**: Ventromedial PFC, orbitofrontal cortex, striatum

#### How
- **Metric**: Pearson Correlation, MSE
- **Expected r**: 0.15-0.35

#### Datasets
- **Emo-FiLM (ds004892)** ⭐ — CPM 기반 연속 valence 측정
- **REELMO** — 20D 정서 중 valence 차원
- Sherlock (Ke et al. 2025)

#### Special Notes
- Emo-FiLM과 REELMO에서 더 정밀한 연속 측정 가능
- BM-VALENCE (Event Tasks)와 유사하나 더 세분화된 annotation

#### References
- Russell (1980) - Circumplex model
- Morgenroth et al. (2024) - Emo-FiLM

---

### BM-AROUSAL-TS: Arousal Timeseries Prediction (연속) ⭐

#### What
- **Input**: fMRI timeseries (movie watching)
- **Output**: Arousal rating (1-9) per TR (continuous intensity)

#### Why
- **뇌과학적 의미**: 정서적 강도(emotional intensity)의 연속적 추적
- **핵심 정서 차원**: Russell's Circumplex Model의 vertical axis
- **관련 영역**: Sensory cortex, insula, locus coeruleus

#### How
- **Metric**: Pearson Correlation, MSE
- **Expected r**: 0.2-0.5

#### Datasets
- **Emo-FiLM (ds004892)** ⭐ — CPM 기반 연속 arousal 측정
- **REELMO** — 20D 정서 중 arousal 차원
- Sherlock (Ke et al. 2025)

#### Special Notes
- Arousal이 valence보다 예측 용이 (Ke et al. 2025 확인)
- Physiological data (HR, EDA)와 비교 가능 (Emo-FiLM)

#### References
- Ke et al. (2025) PLOS Comp Bio - Arousal prediction
- Morgenroth et al. (2024) - Emo-FiLM

---

### BM-PERSONALITY: Personality Trait Prediction ⭐

#### What
- **Input**: fMRI temporal mean (movie watching)
- **Output**: Big Five personality scores (5 dimensions)

#### Why
- **뇌과학적 의미**: 성격 특성이 영화 시청 중 뇌 활동 패턴에 반영되는지
- **개인차 연구**: Trait-level 신경 기반
- **관련 영역**: DMN (personality와 self-referential processing 연관)

#### How
- **Metric**: Pearson Correlation per dimension, Mean r
- **Expected r**: 0.1-0.3

#### Dimensions
1. `Openness` — 개방성
2. `Conscientiousness` — 성실성
3. `Extraversion` — 외향성
4. `Agreeableness` — 친화성
5. `Neuroticism` — 신경증

#### Datasets
- **HCP 7T Movie** ⭐ — NEO-FFI 측정, N=178
- **REELMO** — Big Five 측정, N=161 (behavioral) / N=20 (fMRI)

#### Implementation
```python
from beacon.tasks import PersonalityTask

task = PersonalityTask(
    dataset=hcp_movie_dataset,
    traits=['O', 'C', 'E', 'A', 'N'],
    measure='NEO_FFI'
)
```

#### Special Notes
- ⚠️ **Hard Task**: 성격-뇌 연결은 효과 크기 작음
- HCP의 대규모 N (178명)으로 신뢰도 높은 분석 가능
- REELMO에서 정서 동기화(affective synchrony)와 성격의 관계 연구 가능

#### References
- Dubois et al. (2018) Psychological Science - Personality from brain connectivity
- DeYoung et al. (2010) Psychological Science - Brain structure and Big Five

---

### BM-EMPATHY: Empathy Score Prediction

#### What
- **Input**: fMRI temporal mean (movie watching)
- **Output**: Empathy score (cognitive + affective)

#### Why
- **뇌과학적 의미**: 공감 능력이 영화 시청 중 뇌 활동에 반영되는지
- **관련 영역**: TPJ, mPFC, anterior insula (mentalizing network)
- **임상적 가치**: 자폐 스펙트럼, 사이코패시 연구

#### How
- **Metric**: Pearson Correlation
- **Expected r**: 0.1-0.25

#### Datasets
- **REELMO** — Empathy 측정 포함

#### References
- Decety & Jackson (2004) BBS - Empathy neural mechanisms

---

## Video Vision Tasks (신규)

### BM-ACTION-339: 339-way Action Classification ⭐

#### What
- **Input**: Single-trial fMRI beta (3초 동영상 시청)
- **Output**: 339-class action category prediction

#### Why
- **뇌과학적 의미**: 시각 피질이 339개 행동 카테고리를 분별 가능한 수준으로 인코딩하는지
- **Action Recognition**: 동적 시각 이벤트의 신경 표상
- **관련 영역**: Superior temporal sulcus (STS), premotor cortex, MT/MST
- **Video Understanding**: 정적 이미지를 넘어 동적 패턴 분석

#### How
- **Metric**: Top-1 Accuracy, Top-5 Accuracy, F1-macro
- **Chance**: 0.3% (1/339)
- **Expected Top-1**: 3-10%, Top-5: 10-25%

#### Datasets
- **BOLD Moments (ds005165)** ⭐ — 1,102 videos, 339 Moments in Time categories

#### Implementation
```python
from sklearn.linear_model import LogisticRegression

# Load GLMsingle betas for 3-second video trials
# Labels: action_category (0-338)

clf = LogisticRegression(
    multi_class='multinomial',
    solver='lbfgs',
    max_iter=1000
)
clf.fit(X_train, y_train)

# Top-5 Accuracy
proba = clf.predict_proba(X_test)
top5 = np.argsort(proba, axis=1)[:, -5:]
top5_acc = np.mean([y_test[i] in top5[i] for i in range(len(y_test))])
```

#### Special Notes
- ⚠️ **Very Hard Task**: 339개 클래스, 불균형 분포
- 3초 짧은 동영상 → 빠른 시각 이벤트 처리 연구
- Moments in Time dataset의 action categories 사용
- TSM ResNet50 baseline features 제공

#### References
- Lahner et al. (2024) Nature Communications - BOLD Moments
- Monfort et al. (2019) TPAMI - Moments in Time dataset

---

### BM-MEMORABILITY: Video Memorability Prediction ⭐

#### What
- **Input**: Single-trial fMRI beta (3초 동영상 시청)
- **Output**: Memorability score (continuous, 0-1)

#### Why
- **뇌과학적 의미**: 기억되기 쉬운 동영상의 고유한 신경 패턴이 있는지
- **Memory Encoding**: 효과적 기억 인코딩의 신경 기반
- **관련 영역**: Hippocampus, parahippocampal cortex, prefrontal cortex
- **실용적 가치**: 광고, 교육 콘텐츠 최적화

#### How
- **Metric**: Pearson Correlation, Spearman r
- **Expected r**: 0.15-0.35

#### Datasets
- **BOLD Moments (ds005165)** ⭐ — Memento10k에서 memorability score 제공

#### Implementation
```python
from beacon.tasks import MemorabilityTask

task = MemorabilityTask(
    dataset=boldmoments_dataset,
    score_type='memento10k'  # Pre-computed memorability scores
)
```

#### Special Notes
- Memento10k dataset에서 사전 계산된 memorability score 사용
- 동영상 내용(action, object)과 독립적인 기억 효과 분석 가능
- Within-subject consistency 높음 → 신뢰할 수 있는 target

#### References
- Lahner et al. (2024) Nature Communications - BOLD Moments
- Newman et al. (2020) CVPR - Memento10k dataset

---

### BM-VIDEO-DNN-ENCODING: Video DNN Encoding Model ⭐

#### What
- **Input**: Video DNN features (TSM, I3D, SlowFast 등)
- **Output**: Predicted fMRI response (voxelwise)
- **Direction**: Video DNN → Brain

#### Why
- **뇌과학적 의미**: 어떤 비디오 모델이 뇌와 가장 잘 정렬되는가?
- **Temporal processing**: 시간적 역동성 처리의 신경 기반
- **Foundation Model 평가**: Video foundation models의 brain alignment
- **Layer-wise 분석**: Temporal hierarchy와 cortical hierarchy 매핑

#### How
- **Metric**: Noise-normalized R², voxelwise correlation
- **Model**: Ridge regression (DNN features → fMRI)
- **Expected R²**: 0.05-0.2 (visual cortex)

#### DNN Models
- **TSM ResNet50**: Temporal Shift Module (제공됨)
- **I3D**: Inflated 3D ConvNet
- **SlowFast**: Two-pathway video understanding
- **VideoMAE**: Video masked autoencoder

#### Datasets
- **BOLD Moments (ds005165)** ⭐ — TSM ResNet50 features 제공

#### Implementation
```python
from sklearn.linear_model import RidgeCV

# TSM ResNet50 features provided in BOLD Moments
features = load_tsm_features()  # (n_videos, feature_dim)

# Encoding model
reg = RidgeCV(alphas=np.logspace(-3, 3, 10))
reg.fit(features_train, fmri_train)

predictions = reg.predict(features_test)
r2 = compute_r2(predictions, fmri_test)
```

#### Special Notes
- BM-DNN-ENCODING (THINGS-fMRI)의 비디오 버전
- 3초 동영상 → 시간적 역동성 모델링 중요
- TSM features 제공으로 빠른 baseline 구축 가능

#### References
- Lahner et al. (2024) Nature Communications - BOLD Moments
- Lin et al. (2019) ICCV - TSM: Temporal Shift Module

---

### BM-VIDEO-SENTENCE: Sentence-level Semantic Prediction ⭐

#### What
- **Input**: fMRI response (3초 동영상 시청)
- **Output**: Sentence embedding (이벤트 기술 문장)

#### Why
- **뇌과학적 의미**: 시각 이벤트가 언어적 의미로 어떻게 표상되는지
- **Visual-Semantic Link**: 시각 → 언어 변환의 신경 기반
- **Event Understanding**: 이벤트 수준 의미 처리
- **BCI 응용**: Brain-to-text video captioning

#### How
- **Metric**: Cosine similarity, 2AFC accuracy
- **Expected r**: 0.1-0.25

#### Datasets
- **BOLD Moments (ds005165)** ⭐ — Sentence-level video descriptions

#### Implementation
```python
from sentence_transformers import SentenceTransformer

# Encode sentence descriptions
encoder = SentenceTransformer('all-MiniLM-L6-v2')
sentence_embeddings = encoder.encode(descriptions)

# Train decoder: fMRI → sentence embedding
from sklearn.linear_model import Ridge
decoder = Ridge(alpha=1.0)
decoder.fit(fmri_betas, sentence_embeddings)
```

#### Special Notes
- Word-level (BM-VIDEO-WORD)보다 더 높은 수준의 의미 표상
- 이벤트 기술의 세분화 수준 연구 가능
- 다중 문장 descriptions으로 variability 분석 가능

#### References
- Lahner et al. (2024) Nature Communications - BOLD Moments

---

### BM-OBJECT-80: COCO 80-way Object Classification ⭐

#### What
- **Input**: Single-trial fMRI beta (이미지 시청)
- **Output**: 80-class COCO object category prediction

#### Why
- **뇌과학적 의미**: COCO의 80개 객체 카테고리가 시각 피질에서 분별되는지
- **THINGS와 비교**: 720 vs 80 classes, 다른 이미지 세트
- **Natural Scenes**: 자연 장면 내 객체 인식
- **관련 영역**: Ventral visual stream, LOC, IT cortex

#### How
- **Metric**: Top-1 Accuracy, Top-5 Accuracy, F1-macro
- **Chance**: 1.25% (1/80)
- **Expected Top-1**: 10-25%, Top-5: 30-50%

#### Datasets
- **NSD (Natural Scenes Dataset)** ⭐ — 73,000 COCO images, 8 subjects

#### Implementation
```python
# COCO 80 categories from image annotations
# Each image may have multiple objects → multi-label or dominant label

from sklearn.linear_model import LogisticRegression

clf = LogisticRegression(
    multi_class='multinomial',
    solver='lbfgs',
    C=1.0
)
clf.fit(X_train, y_dominant_object)
```

#### Special Notes
- THINGS-fMRI (720 classes)보다 적은 클래스지만 더 많은 데이터
- NSD의 dense sampling (9,000-10,000 images/subject) 활용
- Multi-label 변형 가능 (여러 객체가 있는 이미지)
- Shared 1000 images로 피험자 간 비교 가능

#### References
- Allen et al. (2022) Nature Neuroscience - NSD
- Lin et al. (2014) ECCV - Microsoft COCO

---

### BM-RSA-COCO: Representational Similarity Analysis with COCO ⭐

#### What
- **Input**: Neural RDM (from GLMsingle betas)
- **Output**: Correlation with COCO-based similarity (category, semantic, visual)
- **Direction**: Neural → Model comparison

#### Why
- **뇌과학적 의미**: 시각 피질의 표상 구조가 COCO 카테고리 구조와 일치하는지
- **RSA 패러다임**: Representational geometry 비교
- **다중 모델 비교**: Category hierarchy, semantic similarity, visual features
- **NSD ↔ THINGS 비교**: 다른 이미지 세트에서의 표상 구조

#### How
- **Metric**: Spearman r (neural RDM vs model RDM)
- **Models**: COCO category hierarchy, Word2Vec embeddings, DNN features
- **Expected r**: 0.2-0.4 (IT cortex)

#### Datasets
- **NSD (Natural Scenes Dataset)** ⭐

#### Implementation
```python
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr

# Neural RDM
neural_rdm = 1 - squareform(pdist(betas, metric='correlation'))

# COCO category-based RDM
category_rdm = compute_category_distance(coco_labels)

# Semantic RDM (Word2Vec)
semantic_rdm = compute_semantic_distance(coco_captions)

# RSA
r_category, _ = spearmanr(neural_rdm[mask], category_rdm[mask])
r_semantic, _ = spearmanr(neural_rdm[mask], semantic_rdm[mask])
```

#### Special Notes
- THINGS-fMRI의 BM-RSA-SIMILARITY와 다른 이미지 세트에서 비교 가능
- COCO captions 활용한 semantic similarity 분석
- DNN features (CLIP, ResNet 등)과의 정렬 비교

#### References
- Allen et al. (2022) Nature Neuroscience - NSD
- Kriegeskorte et al. (2008) Frontiers - RSA

---

## Quick Reference

### By Difficulty

| Difficulty | Tasks |
|------------|-------|
| **Easy** | BM-SEX, BM-CONTEXT-3, BM-SITCOM-EP, BM-WORDRATE, BM-PARANOIA-CLASS ⭐, BM-ANIMACY ⭐ |
| **Medium** | BM-AGE, BM-CONTEXT-7, BM-TEMPORAL-CONDITION, BM-WM, BM-AROUSAL, BM-EVENT-BOUNDARY, BM-SEMANTIC-ENCODE, BM-SPEECH-EFFECTIVENESS ⭐, BM-PARANOIA ⭐, BM-SIZE ⭐, BM-RSA-SIMILARITY ⭐, BM-VALENCE-TS ⭐, BM-AROUSAL-TS ⭐, BM-PHYSIO-HR ⭐, BM-COGNITION-FLUID ⭐, BM-VIDEO-DNN-ENCODING ⭐ |
| **Hard** | BM-PROSODY, BM-ENGAGE-TS, BM-RTV, BM-STATE-TS, BM-VALENCE, BM-ENGAGE-18D ⭐, BM-OBJECT-720 ⭐, BM-DNN-ENCODING ⭐, BM-DISCRETE-EMOTION ⭐, BM-EMOTION-20 ⭐, BM-PERSONALITY ⭐, BM-MEMORABILITY ⭐, BM-OBJECT-80 ⭐, BM-VIDEO-SENTENCE ⭐ |
| **Very Hard** | BM-SEMANTIC-BERT, BM-SYNTAX, BM-SCENE, BM-RECALL, BM-SEMANTIC-DECODE, BM-ACTION-339 ⭐ |

### By Output Type

| Type | Tasks |
|------|-------|
| **Scalar Classification** | SEX, CONTEXT-7, CONTEXT-3, SITCOM-EP, SCENE, SPEECH-EFFECTIVENESS ⭐, PARANOIA-CLASS ⭐, ANIMACY ⭐, DISCRETE-EMOTION ⭐ |
| **Scalar Regression** | AGE, WM, ENGAGE-TRAIT, RECALL, PARANOIA ⭐, SIZE ⭐, COGNITION-FLUID ⭐, PROCSPEED, PERSONALITY ⭐, EMPATHY, MEMORABILITY ⭐ |
| **Multi-class Classification** | OBJECT-720 ⭐, OBJECT-80 ⭐, ACTION-339 ⭐ |
| **RSA (Representational Similarity)** | RSA-SIMILARITY ⭐, RSA-COCO ⭐ |
| **Multi-target Regression** | ENGAGE-18D ⭐, EMOTION-20 ⭐ |
| **Timeseries Regression** | PROSODY, LOGFREQ, SYNTAX, ENGAGE-TS, RTV, AROUSAL, VALENCE, WORDRATE, VALENCE-TS ⭐, AROUSAL-TS ⭐, PHYSIO-HR ⭐, PHYSIO-EDA |
| **Timeseries Classification** | STATE-TS |
| **Event Detection** | EVENT-BOUNDARY |
| **Multivariate Timeseries** | SEMANTIC-BERT, SEMANTIC-GLOVE, STATE-PROB |
| **Encoding (Stim → Brain)** | SEMANTIC-ENCODE, DNN-ENCODING ⭐, VIDEO-DNN-ENCODING ⭐ |
| **Decoding (Brain → Stim)** | SEMANTIC-DECODE, VIDEO-SENTENCE ⭐ |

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
| **ParanoiaStory** | SEX ✅, AGE ⚠️, PARANOIA ⭐, PARANOIA-CLASS ⭐ |
| **Public Speaking** | SEX ✅, AGE ⚠️, SPEECH-EFFECTIVENESS ⭐, ENGAGE-18D ⭐* |
| **THINGS-fMRI** | OBJECT-720 ⭐, ANIMACY ⭐, SIZE ⭐, RSA-SIMILARITY ⭐, DNN-ENCODING ⭐ |
| **Emo-FiLM** ⭐ | DISCRETE-EMOTION ⭐, VALENCE-TS ⭐, AROUSAL-TS ⭐, PHYSIO-HR ⭐, PHYSIO-EDA |
| **REELMO** ⭐ | EMOTION-20 ⭐, VALENCE-TS, AROUSAL-TS, PERSONALITY ⭐, EMPATHY |
| **HCP 7T Movie** ⭐ | SEX ✅, COGNITION-FLUID ⭐, PROCSPEED, PERSONALITY ⭐ |
| **NSD** ⭐ | OBJECT-80 ⭐, RSA-COCO ⭐, DNN-ENCODING |
| **BOLD Moments** ⭐ | ACTION-339 ⭐, MEMORABILITY ⭐, VIDEO-DNN-ENCODING ⭐, VIDEO-SENTENCE ⭐ |

*: 외부 annotation 필요 (Figshare, THINGS-behavior)
