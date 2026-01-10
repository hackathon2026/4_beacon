# SONG Dataset EDA Report

> 작성일: 2026-01-02
> 목적: BEACON 벤치마크용 SONG 데이터셋 Annotation 상세 분석 및 가능한 모든 Task 정리

---

## 1. Dataset Overview

| 항목 | 값 |
|------|-----|
| **Dataset Name** | SONG (SitcOm, Nature documentary, Gradual-onset CPT) |
| **OpenNeuro ID** | [ds004592](https://openneuro.org/datasets/ds004592) |
| **N** | 27명 |
| **TR** | **1.0s** (고해상도!) |
| **자극** | 시트콤 2편 + 다큐멘터리 + gradCPT + Rest (7 runs) |
| **언어** | 한국어 |
| **Scanner** | Siemens Prisma 3T |
| **전처리 상태** | ✅ Ready (fMRIPrep 완료, 27/27 subjects) |

### 한 줄 요약
> **다중 인지 맥락(시트콤, 다큐멘터리, 주의력 과제, 휴식)에서 수집한 fMRI + 연속 engagement/attention 평가 + HMM 신경 상태 레이블**

### 왜 SONG이 특별한가?

1. **다중 맥락**: Movie + Task + Rest를 한 데이터셋에서 모두 수집 (유일!)
2. **Objective Attention**: gradCPT에서 자기보고가 아닌 행동 측정치 (RTV)
3. **HMM 상태 제공**: 논문에서 이미 4가지 신경 상태 레이블 계산 완료
4. **고해상도**: TR 1.0s로 temporal dynamics 포착 용이
5. **균형 잡힌 샘플**: 성별 거의 균형 (F:15, M:12)

---

## 2. 데이터 위치

```bash
# Raw fMRI + Derivatives
/storage/connectome/kimbo/ds004592/
├── sub-001...sub-027/           # Raw BIDS
├── derivatives/                 # fMRIPrep output
│   └── sub-*/func/*_space-MNI152NLin2009cAsym_*.nii.gz
└── neuraldynamics/              # 논문 저자 제공
    ├── behavior/                # Engagement, RTV, Trait scores
    └── fmri/                    # HMM output, ROI timeseries
```

---

## 3. Participants 분석

### 기본 통계

| 항목 | 값 |
|------|-----|
| **총 N** | 27 |
| **성별** | F: 15 (55.6%), M: 12 (44.4%) |
| **연령 범위** | 18-30세 |
| **평균 연령** | 23.0세 |
| **손잡이** | R: 25, L: 2 |

### 성별-연령 분포

```
Sex:  F ████████████████ 15 (55.6%)
      M ████████████ 12 (44.4%)

Age:  18-22세: 12명 (44%)
      23-27세: 11명 (41%)
      28-30세:  4명 (15%)
```

**BEACON 시사점**: 성별 거의 균형으로 BM-SEX task에 적합

---

## 4. 실험 구조

### Run 구성 (7 runs/subject)

| Session | Run | Task | Duration | TRs | 특징 |
|---------|-----|------|----------|-----|------|
| ses-01 | 1 | sitcomep1 | ~24분 | 1476 | 시트콤 1편 |
| ses-01 | 2 | documentary | ~21분 | 1271 | 자연 다큐멘터리 |
| ses-02 | 3 | sitcomep2 | ~26분 | 1456 | 시트콤 2편 |
| ses-02 | 4 | gradCPTface | ~8분 | 501 | Face 주의력 과제 |
| ses-02 | 5 | gradCPTscene | ~7분 | 433 | Scene 주의력 과제 |
| ses-02 | 6 | rest1 | ~10분 | 600 | 휴식 상태 1 |
| ses-02 | 7 | rest2 | ~10분 | 600 | 휴식 상태 2 |

**총 fMRI 시간**: ~106분/subject (~6,337 TRs)

### 자극 상세

| 자극 | 콘텐츠 | 언어 | 특징 |
|------|--------|------|------|
| **Sitcom** | 한국 코미디 시트콤 2편 | 한국어 | 유머, 사회적 상호작용 |
| **Documentary** | 자연 다큐멘터리 | - | 정보 전달, 낮은 engagement |
| **gradCPT** | Face/Scene 이미지 | - | 90% 빈번 → 10% 드문 자극 반응 억제 |
| **Rest** | 고정점 응시 | - | 눈 뜨고 휴식 |

---

## 5. Annotation 상세 분석

### 5.1 Engagement Rating (sitcom, documentary)

**파일 위치**: `/storage/connectome/kimbo/ds004592/neuraldynamics/behavior/`

| 파일 | 내용 | Shape |
|------|------|-------|
| sitcomep1_beh.mat | 시트콤 1편 engagement | (1476, 27) |
| sitcomep2_beh.mat | 시트콤 2편 engagement | (1456, 27) |
| documentary_beh.mat | 다큐멘터리 engagement | (1271, 27) |

#### 데이터 구조

```python
# sitcomep1_beh.mat 예시
{
    'engagement': (1476, 27),      # Raw rating (1-9 scale)
    'engagement_conv': (1486, 27), # HRF convolved + z-normalized
    'event': (1476, 1)             # Event 1/2 교대 인덱스
}
```

#### Engagement란?

> **정의**: 피험자가 영상 시청 중 연속적으로 평가한 **주관적 몰입도** (1-9 Likert scale)

**측정 방식**:
- 영상 시청 중 버튼으로 연속 평가
- 1 = 전혀 몰입 안됨 → 9 = 완전히 몰입
- TR (1초) 해상도로 다운샘플링

**HRF Convolution 의미**:
- fMRI 신호는 신경 활동보다 ~5초 지연됨 (혈역학적 반응)
- `engagement_conv`: HRF로 컨볼루션하여 fMRI와 시간 정렬
- 추가로 z-정규화 (mean=0, std=1)

#### 통계

| Run | Mean | Min | Max | 해석 |
|-----|------|-----|-----|------|
| Sitcom Ep1 | 6.01 | 1 | 9 | 높은 몰입 |
| Sitcom Ep2 | (NaN 포함) | - | - | (일부 결측) |
| Documentary | 4.51 | 1 | 9 | 낮은 몰입 |

**관찰**: 시트콤(~6.0) > 다큐멘터리(~4.5) - 콘텐츠에 따른 engagement 차이 명확

#### 과학적 중요성

1. **Affective Computing**: 뇌에서 주관적 경험 해독 가능성
2. **Content Evaluation**: 콘텐츠 품질의 신경 지표
3. **Individual Differences**: 같은 영상, 다른 engagement = 개인 특성

---

### 5.2 Response Time Variability (gradCPT)

**파일 위치**: `/storage/connectome/kimbo/ds004592/neuraldynamics/behavior/`

| 파일 | 내용 | Shape |
|------|------|-------|
| gradCPTface_beh.mat | Face CPT 반응시간 | (501, 27) |
| gradCPTscene_beh.mat | Scene CPT 반응시간 | (433, 27) |

#### gradCPT란?

> **Gradual-onset Continuous Performance Task**: 이미지가 서서히 나타났다 사라지며, 90% 빈번 자극에 반응하고 10% 드문 자극에 반응 억제

**왜 "gradual-onset"인가?**
- 이미지가 800ms에 걸쳐 서서히 선명해짐
- 갑작스러운 onset보다 주의 유지 요구 ↑
- 순간적 주의 변동 포착에 최적

#### Response Time Variability (RTV)

> **정의**: 반응시간의 변동성 = **주의 불안정성의 지표**

```
RTV = std(RT) / mean(RT)  # 변동계수
```

**해석**:
- **높은 RTV** = 반응시간 일관성 ↓ = **주의력 저하** (mind wandering)
- **낮은 RTV** = 반응시간 일관성 ↑ = **주의력 유지**

**주의력 지표로 변환**: `Attention = 1 / RTV`

#### 통계 (Face CPT)

| 항목 | 값 |
|------|-----|
| Mean RTV | 0.0889 |
| Std RTV | 0.0932 |
| Valid TRs | 12,960 |

#### 과학적 중요성

1. **Objective Measure**: 자기보고 아닌 행동 측정 (bias 없음)
2. **Sustained Attention**: 장시간 주의 유지 능력 평가
3. **Clinical Relevance**: ADHD, 수면장애 등 주의력 관련 연구

---

### 5.3 HMM Neural States

**파일 위치**: `/storage/connectome/kimbo/ds004592/neuraldynamics/fmri/hmmoutput.mat`

#### HMM (Hidden Markov Model)이란?

> **정의**: 뇌 활동의 숨겨진 **이산 상태**(discrete states)를 데이터 기반으로 추론하는 모델

**논문 방법**:
1. 25-parcel 전뇌 시계열 입력 (17 cortical + 8 subcortical)
2. 4개 상태 HMM 학습
3. Leave-one-subject-out cross-validation

#### 4가지 신경 상태

| State | 주요 네트워크 | 기능적 의미 | 색상 |
|-------|--------------|-------------|------|
| **State 1** | Default Mode Network (DMN) | 내적 사고, narrative 몰입 | 🔴 |
| **State 2** | Dorsal Attention Network (DAN) | 외부 주의, task 수행 | 🔵 |
| **State 3** | Sensorimotor Network (SM) | 주의 산만, lapse | 🟢 |
| **State 4** | Base/Transition Hub | 상태 전환 허브 | 🟡 |

#### Run별 상태 분포

| Run | State 1 (DMN) | State 2 (DAN) | State 3 (SM) | State 4 (Base) |
|-----|---------------|---------------|--------------|----------------|
| sitcomep1 | 23.1% | 23.0% | 16.5% | **37.4%** |
| sitcomep2 | 23.5% | 22.1% | 15.6% | **38.8%** |
| documentary | 22.0% | **25.1%** | **23.4%** | 29.5% |
| gradCPTface | 23.7% | **26.3%** | 19.6% | 30.4% |
| gradCPTscene | 21.3% | **25.3%** | 19.9% | 33.5% |
| rest1 | 24.1% | 23.2% | 21.1% | 31.5% |
| rest2 | 22.7% | 22.1% | **23.5%** | 31.6% |

**패턴 관찰**:
- **시트콤**: Base 상태 많음 (38%) - 유연한 상태 전환
- **다큐멘터리**: DAN + SM 증가 - 외부 주의 + 주의 산만
- **gradCPT**: DAN 증가 - task 수행 모드
- **Rest**: SM 증가 - mind wandering

#### 핵심 발견 (논문)

1. **DMN 상태 = 높은 engagement**: 시트콤 시청 시 DMN에서 몰입도 ↑
2. **SM 상태 = 주의 산만**: 모든 맥락에서 일관되게 lapse와 연관
3. **Cross-context 일반화**: SONG에서 학습한 HMM이 HCP에도 적용 가능

#### 과학적 중요성

1. **Neural Dynamics 평가**: BFM이 숨겨진 신경 상태를 포착하는지 평가
2. **Data-driven Ground Truth**: HMM이 계산한 상태 = objective label
3. **State-level Prediction**: TR 단위가 아닌 상태 단위 분석 가능

---

### 5.4 Trait Scores

**파일 위치**: `/storage/connectome/kimbo/ds004592/neuraldynamics/behavior/traitscores.csv`

| 변수 | 설명 | 범위 |
|------|------|------|
| Overall engagement: sitcom ep1 | 시트콤 1편 전체 평가 | 4-9 (mean=6.78) |
| Overall engagement: sitcom ep2 | 시트콤 2편 전체 평가 | (similar) |
| Overall engagement: Documentary | 다큐멘터리 전체 평가 | 2-6 (mean=3.4) |
| Working memory (K) | 색상 작업기억 용량 | 1.53-4.41 (mean=3.06) |
| Working memory (Pm) | 작업기억 정확도 | - |
| Working memory (SD) | 반응 표준편차 | - |

#### Working Memory K란?

> **정의**: 색상 작업기억 과제에서 측정한 **인지 용량** (set size 6 기준)

**공식**: `K = Pm × setsize`

- Pm = 정확도 비율
- setsize = 6 (기억해야 할 색상 수)
- K ≈ 3: 평균적으로 3개 색상 기억 가능

#### 과학적 중요성

1. **Trait-level Prediction**: 뇌 연결성에서 인지 능력 예측
2. **Individual Differences**: 사람마다 다른 인지 용량 포착
3. **Resting State → Trait**: 휴식 상태 fMRI에서 trait 예측 가능성

---

## 6. BEACON Task 전체 목록

### 6.1 Task 요약 테이블

| Task ID | Name | Type | Target | Difficulty |
|---------|------|------|--------|------------|
| **Demographic** |
| BM-SEX | Sex Classification | Scalar | Binary (F/M) | Easy |
| BM-AGE | Age Regression | Scalar | Continuous (18-30) | Medium |
| **Affective** |
| BM-ENGAGE-TS | Engagement Prediction | Timeseries | Continuous (1-9) | Hard |
| BM-ENGAGE-TRAIT | Trait Engagement | Scalar | Continuous (1-9) | Medium |
| **Cognitive** |
| BM-RTV | Attention Prediction | Timeseries | Continuous (1/RTV) | Hard |
| BM-WM | Working Memory | Scalar | Continuous (K) | Medium |
| **Neural Dynamics** |
| BM-STATE-TS | State Decoding | Timeseries | 4-class | Hard |
| BM-STATE-PROB | State Probability | Timeseries | 4-dim prob | Hard |
| **Context** |
| BM-CONTEXT-7 | 7-way Context | Scalar | 7 classes | Medium |
| BM-CONTEXT-3 | 3-way Context | Scalar | Movie/Task/Rest | Easy |
| **Cross-run** |
| BM-RUN-ID | Run Identification | Scalar | 7 classes | Medium |
| BM-SITCOM-EP | Episode Classification | Scalar | Ep1 vs Ep2 | Easy |

---

### 6.2 Demographic Tasks

#### BM-SEX: Sex Classification

| 항목 | 값 |
|------|-----|
| **Target** | Binary (F: 15, M: 12) |
| **Input** | Any run 또는 averaged fMRI |
| **Metric** | Accuracy, AUC, F1 |
| **Difficulty** | Easy |

**왜 중요한가?**
- 성별에 따른 뇌 구조/기능 차이 검증
- 균형 잡힌 클래스 (55:45)로 baseline 평가에 적합
- Cross-run generalization 테스트 가능

#### BM-AGE: Age Regression

| 항목 | 값 |
|------|-----|
| **Target** | Continuous (18-30세, 12년 범위) |
| **Input** | Any run 또는 averaged fMRI |
| **Metric** | MAE, Correlation |
| **Difficulty** | Medium |

**왜 중요한가?**
- 뇌 연령 예측 = brain age gap 연구의 기초
- 12년 범위는 적당한 변동성 제공
- N=27로 underpowered하지만 pilot 가능

---

### 6.3 Affective Tasks

#### BM-ENGAGE-TS: Continuous Engagement Prediction ⭐ Flagship

| 항목 | 값 |
|------|-----|
| **Target** | Continuous engagement (1-9, HRF convolved) |
| **Input** | Sitcom 또는 Documentary fMRI |
| **Metric** | Correlation, CCC, MSE |
| **Difficulty** | Hard |
| **Output Length** | Sitcom: ~1476 TRs, Documentary: ~1271 TRs |

**왜 Flagship인가?**
1. **Affective Computing의 핵심 질문**: "뇌에서 주관적 경험을 해독할 수 있는가?"
2. **Foundation Model 평가**: 모델이 moment-by-moment engagement를 포착하는지
3. **풍부한 데이터**: 27명 × 3 runs = ~120,000 TRs의 engagement 데이터

**분석 옵션**:
- Within-subject: 시간에 따른 변화 예측
- Between-subject: 같은 시점, 다른 사람의 engagement
- Content-specific: 시트콤 vs 다큐멘터리

#### BM-ENGAGE-TRAIT: Trait Engagement Prediction

| 항목 | 값 |
|------|-----|
| **Target** | Overall engagement (traitscores.csv) |
| **Input** | Run-averaged fMRI |
| **Metric** | Correlation |
| **Difficulty** | Medium |

**왜 중요한가?**
- Timeseries가 아닌 trait-level 예측
- N=27 × 3 콘텐츠 = 81 samples
- 휴식 상태 → trait engagement 예측 가능

---

### 6.4 Cognitive Tasks

#### BM-RTV: Attention Prediction (Response Time Variability)

| 항목 | 값 |
|------|-----|
| **Target** | 1/RTV (높을수록 높은 주의력) |
| **Input** | gradCPT fMRI |
| **Metric** | Correlation |
| **Difficulty** | Hard |
| **Output Length** | Face: 501 TRs, Scene: 433 TRs |

**왜 중요한가?**
1. **Objective Measure**: 자기보고 아닌 행동 측정 (bias 없음!)
2. **Clinical Relevance**: ADHD, 수면장애 등 주의력 연구
3. **Real-time BCI**: 주의 저하 감지 → 경고 시스템

**주의**: NaN 값이 일부 존재 (반응하지 않은 trial)

#### BM-WM: Working Memory Capacity

| 항목 | 값 |
|------|-----|
| **Target** | Working memory K (1.53-4.41) |
| **Input** | Rest state fMRI (rest1 또는 rest2) |
| **Metric** | Correlation |
| **Difficulty** | Medium |

**왜 중요한가?**
1. **휴식 → 인지**: resting-state FC에서 인지 능력 예측
2. **Brain-behavior**: 뇌 연결성 패턴 → 개인 능력
3. **Clinical Application**: 인지 저하 조기 발견

---

### 6.5 Neural Dynamics Tasks

#### BM-STATE-TS: HMM State Decoding ⭐ 혁신적

| 항목 | 값 |
|------|-----|
| **Target** | HMM state (1-4) per TR |
| **Input** | Any fMRI run |
| **Metric** | Accuracy, F1 (macro) |
| **Difficulty** | Hard |
| **Output Length** | Run별 상이 (433-1486 TRs) |

**왜 혁신적인가?**
1. **Data-driven Ground Truth**: HMM이 계산한 상태 = objective label
2. **Neural Dynamics 평가**: BFM이 숨겨진 뇌 상태를 포착하는지
3. **Cross-context**: 같은 상태가 다른 맥락에서 어떻게 나타나는지

**4-class 상세**:
- State 1 (DMN): 23% - 내적 사고
- State 2 (DAN): 24% - 외부 주의
- State 3 (SM): 19% - 주의 산만
- State 4 (Base): 34% - 전환 허브

#### BM-STATE-PROB: State Probability Prediction

| 항목 | 값 |
|------|-----|
| **Target** | 4-dim probability vector per TR |
| **Input** | Any fMRI run |
| **Metric** | KL divergence, Correlation |
| **Difficulty** | Hard |

**BM-STATE-TS와 차이**:
- Hard label (1-4) 대신 soft probability (0-1 × 4)
- 상태 전환의 불확실성 포착
- 더 세밀한 평가 가능

---

### 6.6 Context Classification Tasks

#### BM-CONTEXT-7: 7-way Context Classification

| 항목 | 값 |
|------|-----|
| **Target** | 7 classes: sitcomep1, sitcomep2, documentary, gradCPTface, gradCPTscene, rest1, rest2 |
| **Input** | fMRI segment |
| **Metric** | Accuracy |
| **Difficulty** | Medium |

**왜 중요한가?**
1. **Context Signature**: 다른 인지 맥락이 뇌에 남기는 지문
2. **Multi-class**: 7개 클래스 구분 능력 평가
3. **Confusion Pattern**: 어떤 맥락들이 비슷한지 분석

#### BM-CONTEXT-3: 3-way Context Classification

| 항목 | 값 |
|------|-----|
| **Target** | 3 classes: Movie (sitcom+docu), Task (gradCPT), Rest |
| **Input** | fMRI segment |
| **Metric** | Accuracy |
| **Difficulty** | Easy |

**BM-CONTEXT-7의 간소화 버전**:
- Naturalistic vs Task-based vs Resting 구분
- 기본적인 맥락 구분 능력 평가

---

### 6.7 Cross-run Tasks

#### BM-RUN-ID: Run Identification

| 항목 | 값 |
|------|-----|
| **Target** | 7 runs |
| **Input** | fMRI segment |
| **Metric** | Accuracy |
| **Difficulty** | Medium |

**BM-CONTEXT-7과 유사하나**:
- Subject 내 run 구분 (within-subject)
- Session 효과 (ses-01 vs ses-02) 포함

#### BM-SITCOM-EP: Episode Classification

| 항목 | 값 |
|------|-----|
| **Target** | Sitcom Ep1 vs Ep2 |
| **Input** | Sitcom fMRI |
| **Metric** | Accuracy |
| **Difficulty** | Easy |

**왜 중요한가?**
- 같은 장르, 다른 에피소드 구분
- 콘텐츠 특이적 brain pattern

---

## 7. Task 우선순위 및 범주화

### 우선순위 테이블

| 순위 | Task | 이유 | Type | Difficulty |
|------|------|------|------|------------|
| **1** | BM-ENGAGE-TS | Flagship: naturalistic engagement, 풍부한 데이터 | Timeseries | Hard |
| **2** | BM-STATE-TS | 혁신적: HMM 상태 해독, neural dynamics | Timeseries | Hard |
| **3** | BM-SEX | 표준 baseline, 균형 잡힌 클래스 | Scalar | Easy |
| **4** | BM-RTV | Objective attention, clinical relevance | Timeseries | Hard |
| **5** | BM-CONTEXT-7 | Multi-context 구분, 맥락 signature | Scalar | Medium |
| **6** | BM-WM | Rest → trait, brain-behavior | Scalar | Medium |
| **7** | BM-AGE | Brain age gap 기초 | Scalar | Medium |
| **8** | BM-ENGAGE-TRAIT | Trait-level engagement | Scalar | Medium |

### 범주별 분류

```
┌─────────────────────────────────────────────────────────────────┐
│ 🎯 Flagship (즉시 구현)                                          │
├─────────────────────────────────────────────────────────────────┤
│ BM-ENGAGE-TS: 연속 engagement 예측                               │
│ BM-STATE-TS: HMM 상태 해독                                       │
├─────────────────────────────────────────────────────────────────┤
│ 🔬 Standard Baselines (빠른 검증)                                │
├─────────────────────────────────────────────────────────────────┤
│ BM-SEX: 성별 분류                                                │
│ BM-CONTEXT-7: 맥락 분류                                          │
├─────────────────────────────────────────────────────────────────┤
│ 📊 Extended Tasks (추후 확장)                                    │
├─────────────────────────────────────────────────────────────────┤
│ BM-RTV, BM-WM, BM-AGE, BM-ENGAGE-TRAIT                          │
└─────────────────────────────────────────────────────────────────┘
```

### 난이도별 전처리 복잡도

| Task | Preprocessing | Alignment | Notes |
|------|---------------|-----------|-------|
| BM-SEX | fMRI → mean | None | 가장 단순 |
| BM-CONTEXT-7 | fMRI → segment | None | 단순 |
| BM-AGE | fMRI → mean | None | 단순 |
| BM-ENGAGE-TRAIT | fMRI → mean | None | 단순 |
| BM-WM | Rest fMRI → FC | None | FC 계산 필요 |
| BM-ENGAGE-TS | fMRI timeseries | HRF convolved | engagement_conv 사용 |
| BM-RTV | fMRI timeseries | HRF convolved | NaN 처리 필요 |
| BM-STATE-TS | fMRI timeseries | TR-aligned | HMM output 사용 |

---

## 8. 다른 데이터셋과의 비교

| Dataset | N | 맥락 | Engagement | Attention | HMM States | TR |
|---------|---|------|------------|-----------|------------|-----|
| **SONG** | 27 | Movie+Task+Rest | ✅ (연속) | ✅ (RTV) | ✅ (4-class) | **1.0s** |
| Le Petit Prince | 112 | Audio | ❌ | ❌ | ❌ | 2.0s |
| Sherlock | 16 | Movie | ❌ (arousal만) | ❌ | ❌ | 1.5s |
| Mr. Bean | 65 | Movie | ❌ | ❌ | ❌ | 1.0s |
| Narratives | 345 | Audio | ❌ | ❌ | ❌ | 1.5s |

**SONG의 고유한 강점**:
1. **유일하게 3가지 맥락 포함**: Movie + Task + Rest
2. **Objective attention measure**: gradCPT → RTV
3. **HMM 상태 제공**: 논문에서 이미 계산된 레이블
4. **가장 빠른 TR**: 1.0s로 temporal dynamics 포착

---

## 9. 코드 통합 제안

### beacon/datasets/song.py 구조

```python
@Registry.register_dataset("song")
class SONGDataset(BaseDataset):
    """Multi-context naturalistic fMRI dataset with engagement & HMM states."""

    def __init__(self, data_dir, runs=None):
        """
        Args:
            runs: List of runs to load
                  Options: sitcomep1, sitcomep2, documentary,
                          gradCPTface, gradCPTscene, rest1, rest2
        """
        pass

    def get_fmri(self, subject_id, run):
        """Load preprocessed fMRI for a run."""
        pass

    def get_engagement(self, run, hrf_convolved=True):
        """Load engagement ratings for sitcom/documentary."""
        pass

    def get_rtv(self, run='face'):
        """Load response time variability for gradCPT."""
        pass

    def get_hmm_states(self, run):
        """Load HMM state labels."""
        pass

    def get_trait_scores(self):
        """Load trait-level scores (working memory, overall engagement)."""
        pass
```

---

## 10. Summary

### SONG Dataset 핵심 카드

```
┌─────────────────────────────────────────────────────────────────┐
│ SONG: 다중맥락 (시트콤/다큐/CPT/Rest) fMRI                        │
│                                                                  │
│ N=27 | TR=1.0s | 7 runs/subject | 한국어                         │
│                                                                  │
│ Flagship Tasks:                                                  │
│   - BM-ENGAGE-TS: 연속 engagement 예측 (1-9 scale)              │
│   - BM-STATE-TS: HMM 신경 상태 해독 (4 classes)                  │
│                                                                  │
│ Unique Features:                                                 │
│   - Objective attention (RTV)                                    │
│   - HMM states (DMN, DAN, SM, Base)                             │
│   - Multi-context in one dataset                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## References

- **Paper**: Song, H., Shim, W.M., & Rosenberg, M.D. (2023). Large-scale neural dynamics in a shared low-dimensional state space reflect cognitive and attentional dynamics. *eLife*, 12, e85487.
- **OpenNeuro**: https://openneuro.org/datasets/ds004592
- **GitHub**: https://github.com/hyssong/neuraldynamics

---

#beacon #song #fmriprep #dataset #naturalistic #engagement #attention #hmm #neural-dynamics #2026-01-02
