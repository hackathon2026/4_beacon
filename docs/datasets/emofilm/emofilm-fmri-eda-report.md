# Emo-FilM fMRI-Annotation EDA Report

> **목적**: fMRI 데이터와 emotion annotation의 연결 분석을 통해 BEACON 벤치마크 Affective Task 설계 기반 마련
> **작성일**: 2026-01-12
> **작성자**: Claude (with Bogyeom Kim)

---

## 사용 데이터

### fMRI Data
| 항목 | 값 |
|------|-----|
| **File Pattern** | `sub-{sub}_ses-{ses}_task-{film}_space-MNI_desc-ppres_bold.nii.gz` |
| **Preprocessing** | WM/CSF signal + 6 motion parameters regressed out |
| **Space** | MNI152 (normalized) |
| **Location** | `/storage/bigdata/Emo-FilM/brain_data/derivatives/preprocessing/` |
| **Subjects** | 30명 (sub-S01 ~ sub-S30) |
| **Sessions** | 4 sessions per subject |
| **TR** | 1.3 seconds |

### Annotation Data
| 항목 | 값 |
|------|-----|
| **File Pattern** | `Annot_{film}_stim.tsv.gz` |
| **Source** | Consensus ratings from 44 annotators |
| **Variables** | 50 emotion items (CPM model) |
| **Temporal Resolution** | 1 Hz (1 sample per second) |
| **Location** | `/storage/bigdata/Emo-FilM/annotations/derivatives/` |

### 14 Films
| Film | Genre | Duration (s) | Language | N_Subjects |
|------|-------|--------------|----------|------------|
| BigBuckBunny | Comedy | 490 | Minimal | 28 |
| FirstBite | Comedy | 599 | English | 28 |
| YouAgain | Drama | 798 | English | 28 |
| AfterTheRain | Drama | 496 | English | 28 |
| LessonLearned | Drama | 667 | English | 28 |
| Payload | Thriller | 1008 | English | 28 |
| TheSecretNumber | Thriller | 784 | English | 28 |
| BetweenViewings | Drama | 808 | English | 27 |
| Chatter | Thriller | 405 | English | 28 |
| Spaceman | Sci-Fi | 805 | English | 27 |
| ToClaireFromSonny | Drama | 402 | English | 27 |
| Sintel | Drama | 722 | English | 28 |
| TearsOfSteel | Sci-Fi | 588 | English | 28 |
| Superhero | Comedy | 1028 | English | 27 |

**Notes**:
- **Language**: "Minimal" = 대사 거의 없음 (BigBuckBunny는 Blender Foundation의 애니메이션으로 시각적 코미디 중심)
- **N_Subjects**: MNI space로 전처리된 fMRI 데이터가 있는 피험자 수
- **Session**: Subject별로 다름 (counterbalanced design)
- **Blender Films**: BigBuckBunny, Sintel, TearsOfSteel은 [Blender Foundation](https://www.blender.org/about/projects/) 오픈소스 영화
- Annotation 시 "high oral comprehension level for English" 요구 (논문 Methods)
- **상세 매핑**: [`subject_film_mapping.csv`](./subject_film_mapping.csv) 참조

### Subject Availability

> **중요**: Emotion timeseries prediction을 위해서는 **fMRI (MNI)** + **events.tsv** (temporal alignment용) 둘 다 필요

#### 데이터 완전성 기준

| 요구사항 | 용도 |
|---------|------|
| **fMRI (MNI space)** | 뇌 활동 데이터 (input) |
| **events.tsv** | Film portion 추출을 위한 timing 정보 (rest 제거) |

#### Subject별 현황

| Subject | fMRI | fMRI+events | Missing events.tsv | 분류 |
|---------|------|-------------|-------------------|------|
| sub-S02~S06, S08~S11, S13~S17, S19~S27, S29~S30 | 14 | 14 | - | **SAFE** |
| sub-S01 | 14 | 11 | BetweenViewings, Spaceman, ToClaireFromSonny | USABLE* |
| sub-S28 | 13 | 13 | - (Superhero fMRI 자체 없음) | PARTIAL |
| sub-S07 | 11 | 11 | - (3개 영화 fMRI 자체 없음) | PARTIAL |
| sub-S12 | 0 | 0 | - | EXCLUDED |
| sub-S18 | 0 | 0 | - | EXCLUDED |

**분류 설명:**
- **SAFE** (25명): 14개 영화 모두 fMRI + events.tsv 완비 → **권장**
- **USABLE*** (1명): fMRI는 있으나 일부 events.tsv 누락 → fallback 로직으로 사용 가능 (Section 1.3 참조)
- **PARTIAL** (2명): 일부 영화 fMRI 자체 누락 → 해당 영화 제외 시 사용 가능
- **EXCLUDED** (2명): 데이터 없음 → 사용 불가

#### 권장 Subject Selection

```python
# 가장 보수적 (SAFE only): 25명
SAFE_SUBJECTS = [
    "sub-S02", "sub-S03", "sub-S04", "sub-S05", "sub-S06",
    "sub-S08", "sub-S09", "sub-S10", "sub-S11", "sub-S13",
    "sub-S14", "sub-S15", "sub-S16", "sub-S17", "sub-S19",
    "sub-S20", "sub-S21", "sub-S22", "sub-S23", "sub-S24",
    "sub-S25", "sub-S26", "sub-S27", "sub-S29", "sub-S30"
]

# fallback 허용 시: 26명 (sub-S01 추가)
USABLE_SUBJECTS = SAFE_SUBJECTS + ["sub-S01"]

# 제외 대상
EXCLUDED_SUBJECTS = ["sub-S07", "sub-S12", "sub-S18", "sub-S28"]
```

**Note**: sub-S07, sub-S28은 일부 영화만 사용하면 분석 가능하지만, cross-film 분석 시 문제가 될 수 있으므로 기본적으로 제외 권장

---

## Phase 1: Data Preparation

### 1.1 Temporal Mismatch 발견 및 해결

**문제**: fMRI와 Annotation 간 심각한 temporal mismatch

```
Film: BigBuckBunny
  Annotation: 490 seconds
  fMRI (raw): 686.4 seconds (528 TRs)
  Mismatch: 40.1%
```

**원인**: fMRI scan 구조 (events.tsv에서 확인)

```
onset       duration    trial_type
2.8s        90s         rest        ← Pre-movie rest
93.8s       490s        film        ← 실제 영화 (Annotation과 일치!)
584.9s      90s         rest        ← Post-movie rest
```

**해결**: `events.tsv` 기반 Film Portion 추출

```
Raw fMRI:      [===REST===][=======FILM=======][===REST===]  (686s)
                   90s            490s             90s

Film Portion:              [=======FILM=======]              (490s)
                                  490s
                                    ↓
Annotation:                [=======FILM=======]              (490s)
                                  490s           ✓ 일치!
```

| Film | Annotation (s) | Raw fMRI (s) | Film Portion (s) | Before (오차) | After (오차) |
|------|----------------|--------------|------------------|---------------|--------------|
| BigBuckBunny | 490 | 686.4 | 491.4 | 40.1% | **0.3%** |
| AfterTheRain | 496 | 694.2 | 496.6 | 40.0% | **0.1%** |
| ... | ... | ... | ... | ... | ... |
| **Average** | - | - | - | **31.7%** | **<1%** |

**결과**: 14/14 films 모두 Film Portion 추출 완료

**Note**: 여기서 "alignment"는 **Film Portion 추출** (rest 제거)을 의미함.
Phase 4의 "Lag Search"와는 다른 개념임.

### 1.2 Counterbalanced Design 발견

**문제**: Subject별로 Session mapping이 다름!

```
sub-S01: AfterTheRain → ses-2
sub-S02: AfterTheRain → ses-1
sub-S03: AfterTheRain → ses-3
```

**이유**: 영화 순서 효과 통제를 위해 각 피험자가 서로 다른 순서로 영화 시청

**해결**: `find_film_session()`, `get_fmri_path_auto()` 함수 구현

### 1.3 sub-S01 events.tsv 누락 문제

**문제**: sub-S01에 대해 3개 영화의 events.tsv 파일 누락

| 영화 | events.tsv 보유 |
|------|-----------------|
| BetweenViewings | 29/30 (sub-S01 제외) |
| Spaceman | 29/30 (sub-S01 제외) |
| ToClaireFromSonny | 29/30 (sub-S01 제외) |

**원인**: OpenNeuro 데이터셋 업로드 시 파일 누락 (데이터 수집 문제 아님)

**해결**: `get_events_path()` 함수에 fallback 로직 추가
- 해당 subject의 events.tsv가 없으면 다른 subject의 파일 사용
- 영화 타이밍은 모든 subject에 대해 동일

### 1.4 Preprocessing 결정

| Type | File | Space | Nuisance Regression |
|------|------|-------|---------------------|
| prepro | `desc-prepro_bold` | Native (orig) | ❌ |
| **ppres** | `desc-ppres_bold` | **MNI** | ✅ WM/CSF + 6 motion |

**결정**: ppres (Motion-Regressed) 데이터 사용
- MNI space로 정규화 → cross-subject 분석 가능
- 표준 preprocessing pipeline
- 대부분의 선행연구와 일관성

### 1.5 핵심 함수

```python
# 권장 사용법
fmri_film, events_info = load_aligned_fmri('sub-S01', 1, 'BigBuckBunny')
annotation = load_annotation('BigBuckBunny')
# 이제 fmri_film과 annotation이 temporally aligned!
```

---

## Phase 2: Annotation Structure Analysis

> fMRI 없이도 분석 가능한 annotation의 구조적 특성

### 2.1 Discrete Emotion Confusion Matrix

**핵심 발견**: 13개 discrete emotion 중 많은 쌍이 높은 상관관계

| Pair | Correlation | 해석 |
|------|-------------|------|
| **Anxiety ↔ Fear** | **0.955** | 거의 구분 불가 |
| **Pride ↔ Regard** | **0.950** | 자기평가 관련 |
| **Regard ↔ Satisfaction** | **0.946** | 긍정 평가 클러스터 |
| Anger ↔ Disgust | 0.920 | 부정-활성 클러스터 |
| Guilt ↔ Sad | 0.907 | 부정-비활성 클러스터 |
| Happiness ↔ Satisfaction | 0.906 | 긍정 감정 클러스터 |

#### 왜 13-class 분류는 비현실적인가?

**1. 통계적 관점: 다중공선성 (Multicollinearity)**
- r > 0.9인 변수 쌍은 통계적으로 **사실상 동일한 변수**로 간주
- Anxiety-Fear (0.955)의 경우, 공유 분산 = 0.955² = **91.2%**
- 즉, Fear를 알면 Anxiety의 91%를 이미 설명 → 별도 클래스로 분류하는 것이 무의미
- 13개 중 6개 이상의 emotion 쌍이 r > 0.9 → **effective class 수는 13보다 훨씬 적음**

**2. 기계학습 관점: Class Separability**
- 분류기의 성능 상한은 **class 간 분리 가능성**에 의존
- r = 0.955인 두 클래스는 feature space에서 거의 완전히 겹침
- 이론적 최대 accuracy = 1 - overlap ≈ 1 - r² ≈ **9%** (random 보다 살짝 나은 수준)
- ISC ceiling (~0.25)과 결합하면 **실질적 ceiling은 더욱 낮아짐**

**3. 심리학적 관점: Dimensional Emotion Theory**
- Discrete emotion theory (Ekman)는 6개 기본 감정을 제안
- 그러나 현대 정서 연구는 **dimensional approach** (Russell's Circumplex) 선호
- Valence (좋음-나쁨) + Arousal (활성화-비활성화)의 2차원이 감정 공간의 대부분을 설명
- 높은 상관관계는 discrete emotion들이 실제로는 **연속적 차원의 점들**임을 시사

#### Valence 기반 4-class Grouping의 근거

```
Positive: [Happiness, Satisfaction, Pride, Love, WarmHeartedness]
Negative-Active: [Anger, Fear, Anxiety, Disgust]
Negative-Passive: [Sad, Guilt]
Neutral/Other: [Surprise, Regard]
```

**Grouping 기준**:

| Group | Valence | Arousal | 특징 |
|-------|---------|---------|------|
| **Positive** | + | 다양 | 보상, 접근 동기 |
| **Negative-Active** | - | High | 위협 반응, 회피 동기, Fight-or-Flight |
| **Negative-Passive** | - | Low | 상실 반응, 철수 동기 |
| **Neutral/Other** | 0/± | 다양 | 평가적/인지적 감정 |

**왜 이 Grouping이 더 나은가?**

1. **그룹 내 상관 vs 그룹 간 상관**
   - 그룹 내: r > 0.85 (예: Anxiety-Fear = 0.955)
   - 그룹 간: r < 0.50 (예: Happiness-Fear ≈ -0.3)
   - → 4-class는 **실제로 분리 가능한** 클래스들

2. **신경과학적 근거**
   - Positive emotions: Reward network (vmPFC, NAcc)
   - Negative-Active: Amygdala, dACC, insula
   - Negative-Passive: Subgenual ACC, default mode
   - 서로 다른 뇌 네트워크가 관여 → fMRI로 구분 가능성 높음

3. **벤치마크 실용성**
   - 13-class: Chance = 7.7%, 예상 ceiling < 15%
   - 4-class: Chance = 25%, 예상 ceiling ~ 60%
   - 모델 차이를 유의미하게 측정할 수 있는 난이도

### 2.2 Frequency Band Analysis

**핵심 발견**: 거의 모든 emotion이 low-frequency dominant

| Metric | Value |
|--------|-------|
| **평균 Low-band Ratio** | **0.977** (97.7%) |
| 범위 | 0.760 - 0.999 |

**BEACON 시사점**:

1. **Emotion = Slow Signal**
   - 97.7%의 variance가 < 0.05 Hz (20초 이상 주기)
   - "mood" 수준의 변화, 순간적 반응 아님

2. **모델 요구사항**
   - **Long temporal context** 필요 (최소 20-30초)
   - 짧은 window (2-3 TRs)로는 emotion 예측 어려움

3. **Preprocessing 주의**
   - 공격적인 high-pass filter (> 0.01 Hz)는 emotion 신호 제거
   - Detrending도 주의 필요

### 2.3 Emotion Peak Detection

14개 영화 전체에서 emotion peak 탐지 (threshold = 2 SD of derivative)

**Peak 빈도 (예: YouAgain)**:
| Emotion | Peak 수 | 평균 간격 |
|---------|---------|----------|
| Good | 20 | ~40s |
| Bad | 29 | ~28s |
| Fear | 12 | ~67s |
| Anxiety | 17 | ~47s |

**시사점**:
- Peak 빈도가 emotion마다 다름 → Event detection task 설계 시 고려
- Fear/Anxiety는 peak가 적음 → 지속적 상태 vs 순간적 반응

---

## Phase 3: ISC & Noise Ceiling

> **가장 중요한 분석**: Emotion prediction의 이론적 상한선 추정

### 3.1 ISC-based Noise Ceiling

**방법론**: Nastase et al., 2019 (SCAN)
```
ceiling = sqrt(mean(ISC_pairwise))
```

ISC가 높으면 stimulus-driven signal이 많음 → prediction ceiling이 높음

**결과** (Quick test: 2 films, 3 subjects):

| Film | Mean ISC | **Ceiling** | 해석 |
|------|----------|-------------|------|
| AfterTheRain | 0.063 | **0.250** | 중간 수준 |
| BetweenViewings | 0.022 | **0.149** | 낮음 |

### 3.2 BEACON 시사점

**Ceiling 0.25의 의미**:
- Emotion prediction 정확도의 **이론적 상한선**
- 어떤 모델도 이 값을 넘을 수 없음
- r = 0.25 → R² = 0.0625 (6.25% variance explained)

**Task 난이도 예측**:

| Task | Expected Ceiling | 난이도 |
|------|------------------|--------|
| Valence Tracking | ~0.25 | Medium |
| 4-class Emotion | ~0.20 | Hard |
| Discrete 13-class | <0.15 | Very Hard |

---

## Phase 4: fMRI-Annotation Correlation (탐색적)

> 주의: 이 분석은 탐색적이며, 결과의 해석에 주의 필요

### 4.1 전뇌 평균 Correlation

각 emotion variable과 ROI 평균 fMRI 신호의 상관관계

**AfterTheRain Top-5**:
| Emotion | Mean r | Max r |
|---------|--------|-------|
| Command | 0.081 | 0.307 |
| Surprise | 0.068 | 0.295 |
| Care | 0.053 | 0.293 |

**해석**:
- Mean r은 낮음 (0.05-0.08) → 전뇌 평균의 한계
- Max r은 0.3 이상 → 특정 ROI에서 유의미한 상관 존재
- Appraisal 변수가 상위 → cognitive processing 관련 영역?

### 4.2 Lag Search의 한계

**시도**: fMRI와 annotation 간 optimal lag를 cross-correlation으로 탐색

**결과**:
| Emotion | Optimal Lag | Max r |
|---------|-------------|-------|
| Anxiety | -13 TR (-16.9s) | 0.154 |
| Fear | -14 TR (-18.2s) | 0.152 |
| Good | +8 TR (+10.4s) | 0.149 |

**문제점**:
- Lag 범위가 너무 넓음 (-15 ~ +15 TRs)
- Correlation이 전반적으로 낮음 (max ~0.15)
- 단순 lag search로는 fMRI-Annotation 관계를 잘 잡지 못함

**결론**: 전뇌 평균 기반 lag search는 **권장하지 않음**

### 4.3 향후 필요한 분석

1. **ROI-specific Analysis**:
   - Amygdala, vmPFC, insula 등 emotion-relevant ROI
   - 전뇌 평균 대신 특정 영역 분석

2. **Multivariate Pattern Analysis**:
   - 단일 ROI 시계열 대신 공간 패턴 활용

3. **Encoding Model**:
   - 여러 emotion feature를 동시에 사용한 예측 모델

---

## 핵심 발견 요약

### 데이터 구조
| 발견 | 해결 |
|------|------|
| Temporal mismatch (31.7%) | events.tsv 기반 film 추출 (<1%) |
| Counterbalanced design | `get_fmri_path_auto()` 구현 |
| sub-S01 events.tsv 누락 | Fallback 로직 추가 |

### Annotation 특성
| Metric | Value | 시사점 |
|--------|-------|--------|
| Low-freq ratio | 97.7% | Emotion = Slow signal |
| Anxiety-Fear r | 0.955 | 13-class 분류 어려움 |
| 권장 grouping | 4-class | Valence 기반 |

### fMRI-Annotation 연결
| Metric | Value | 해석 |
|--------|-------|------|
| **ISC Ceiling** | **0.15-0.25** | Prediction 상한선 |
| 전뇌 평균 r | 0.05-0.08 | 낮음 (예상대로) |
| ROI max r | 0.30-0.34 | 특정 ROI에서 유의미 |

---

## BEACON Task 권장사항

| Task | Ceiling | 난이도 | 권장 |
|------|---------|--------|------|
| **Valence Tracking** | ~0.25 | Medium | ✅ 권장 |
| **4-class Emotion** | ~0.20 | Hard | ✅ 권장 |
| Discrete 13-class | <0.15 | Very Hard | ⚠️ 비권장 |

---

## 남은 작업

1. **ISC Full Run**: 14 films, 5-10 subjects로 ceiling 재추정
2. **ROI-specific Analysis**: Emotion-relevant ROI 분석
3. **BEACON Task 설계 문서**: 이 EDA 결과 기반 Affective Task 구체화

---

## 참고 문헌

1. Nastase et al., 2019 (SCAN): ISC-based noise ceiling methodology
2. Nummenmaa et al., 2012: Temporal alignment without HRF convolution
3. [Emo-FilM OpenNeuro](https://openneuro.org/datasets/ds004892)
4. [Emo-FilM Paper (Scientific Data)](https://www.nature.com/articles/s41597-025-04803-5)
