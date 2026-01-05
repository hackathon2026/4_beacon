# TASKS.md

BEACON Benchmark Task의 과학적 의미와 평가 방법입니다.

> **Last Updated**: 2026-01-05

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
| **Context** | 인지 맥락 | Movie vs Task vs Rest |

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
| **Easy** | BM-SEX, BM-CONTEXT-3, BM-SITCOM-EP |
| **Medium** | BM-AGE, BM-CONTEXT-7, BM-WM |
| **Hard** | BM-PROSODY, BM-ENGAGE-TS, BM-RTV, BM-STATE-TS |
| **Very Hard** | BM-SEMANTIC-BERT, BM-SYNTAX |

### By Output Type

| Type | Tasks |
|------|-------|
| **Scalar Classification** | SEX, CONTEXT-7, CONTEXT-3, SITCOM-EP |
| **Scalar Regression** | AGE, WM, ENGAGE-TRAIT |
| **Timeseries Regression** | PROSODY, LOGFREQ, SYNTAX, ENGAGE-TS, RTV |
| **Timeseries Classification** | STATE-TS |
| **Multivariate Timeseries** | SEMANTIC-BERT, SEMANTIC-GLOVE, STATE-PROB |
