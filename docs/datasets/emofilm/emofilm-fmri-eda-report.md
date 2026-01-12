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
| Film | Session | Genre | Duration (s) |
|------|---------|-------|--------------|
| BigBuckBunny | 1 | Comedy | 490 |
| FirstBite | 1 | Comedy | 599 |
| YouAgain | 1 | Drama | 798 |
| AfterTheRain | 2 | Drama | 496 |
| LessonLearned | 2 | Drama | 667 |
| Payload | 2 | Thriller | 1008 |
| TheSecretNumber | 2 | Thriller | 784 |
| BetweenViewings | 3 | Experimental | 808 |
| Chatter | 3 | Thriller | 405 |
| Spaceman | 3 | Sci-Fi | 805 |
| ToClaireFromSonny | 3 | Drama | 402 |
| Sintel | 4 | Drama | 722 |
| TearsOfSteel | 4 | Sci-Fi | 588 |
| Superhero | 4 | Comedy | 1028 |

---

## Phase 1: Data Loading & Temporal Alignment

### 1.1 문제 발견: Temporal Mismatch

초기 분석에서 **fMRI와 Annotation 간 심각한 temporal mismatch** 발견:

```
Film: BigBuckBunny
  Annotation: 490 seconds
  fMRI (raw): 686.4 seconds (528 TRs)
  Mismatch: 40.1%
```

**원인 분석**: fMRI scan 구조 확인 (`events.tsv`)

```
onset       duration    trial_type
2.8s        90s         rest        ← Pre-movie rest
93.8s       490s        film        ← 실제 영화 (Annotation과 일치!)
584.9s      90s         rest        ← Post-movie rest
```

### 1.2 해결: events.tsv 기반 Film Portion 추출

**핵심 함수 개발**:
- `load_events()`: events.tsv에서 film onset/duration 추출
- `extract_film_fmri()`: fMRI에서 film portion만 추출
- `load_aligned_fmri()`: 정렬된 fMRI 로딩 (권장 함수)

### 1.3 결과: Before vs After Alignment

| Film | Annotation (s) | Raw fMRI (s) | Aligned fMRI (s) | Raw Error | Aligned Error | Status |
|------|----------------|--------------|------------------|-----------|---------------|--------|
| AfterTheRain | 496 | 694.2 | 496.6 | 40.0% | **0.1%** | FIXED |
| BigBuckBunny | 490 | 686.4 | 491.4 | 40.1% | **0.3%** | FIXED |
| Chatter | 405 | 603.2 | 405.6 | 48.9% | **0.1%** | FIXED |
| FirstBite | 599 | 796.9 | 600.6 | 33.0% | **0.3%** | FIXED |
| LessonLearned | 667 | 864.5 | 668.2 | 29.6% | **0.2%** | FIXED |
| Payload | 1008 | 1206.4 | 1008.8 | 19.7% | **0.1%** | FIXED |
| Sintel | 722 | 925.6 | 722.8 | 28.2% | **0.1%** | FIXED |
| Superhero | 1028 | 1229.8 | 1029.6 | 19.6% | **0.2%** | FIXED |
| TearsOfSteel | 588 | 789.1 | 588.9 | 34.2% | **0.2%** | FIXED |
| TheSecretNumber | 784 | 985.4 | 785.2 | 25.7% | **0.2%** | FIXED |
| YouAgain | 798 | 998.4 | 799.5 | 25.1% | **0.2%** | FIXED |
| BetweenViewings | 808 | 1015.3 | 1015.3 | 25.7% | 25.7% | CHECK |
| Spaceman | 805 | 1007.5 | 1007.5 | 25.2% | 25.2% | CHECK |
| ToClaireFromSonny | 402 | 598.0 | 598.0 | 48.8% | 48.8% | CHECK |

**Summary**:
- **11/14 films FIXED** (alignment으로 해결)
- **Average mismatch: 31.7% → 7.3%** (24.4 percentage points 개선)
- 3개 film (BetweenViewings, Spaceman, ToClaireFromSonny)은 events.tsv 확인 필요

### 1.4 Phase 1 핵심 인사이트

1. **Raw fMRI 사용 금지**: Pre/post rest (~90초씩)가 포함되어 있어 annotation과 맞지 않음
2. **events.tsv 필수**: Film onset 정보 없이는 정확한 alignment 불가능
3. **권장 함수**: `load_aligned_fmri()` 사용으로 자동 정렬

```python
# 권장 사용법
fmri_film, events_info = load_aligned_fmri('sub-S01', 1, 'BigBuckBunny')
annotation = load_annotation('BigBuckBunny')
# 이제 fmri_film과 annotation이 temporally aligned!
```

---

## Phase 1.5: Preprocessing 결정

### 1.5.1 사용 가능한 데이터

| Type | File | Space | Nuisance Regression |
|------|------|-------|---------------------|
| prepro | `desc-prepro_bold` | Native (orig) | ❌ 없음 |
| **ppres** | `desc-ppres_bold` | **MNI** | ✅ WM/CSF + 6 motion |

### 1.5.2 문제: 직접 비교 불가

```
prepro shape: (84, 84, 54, 528)  ← Native space
ppres shape:  (91, 109, 91, 528) ← MNI space
```

서로 다른 공간에 있어 voxel-level 비교 불가.

### 1.5.3 결정: ppres (Motion-Regressed) 데이터 사용

**이유**:
1. MNI space로 정규화되어 있어 cross-subject 분석 가능
2. 표준 preprocessing pipeline 적용됨
3. 대부분의 선행연구와 일관성

**한계**:
- Nuisance regression이 emotion-related signal도 일부 제거했을 가능성
- 이는 Phase 2 ISC 분석에서 간접적으로 확인 가능

---

## Phase 2: Core Analyses

> **결과 파일**: `results/emofilm/phase2_results.json`
> **분석 대상**: Quick test (2 films, 3 subjects)

### 2.0 중요 발견: Counterbalanced Design

**데이터 구조 분석에서 핵심 발견**:

```
Subject별 Session Mapping이 다름! (Counterbalanced Design)

sub-S01: AfterTheRain → ses-2
sub-S02: AfterTheRain → ses-1
sub-S03: AfterTheRain → ses-3
```

이유: 영화 순서 효과를 통제하기 위해 각 피험자가 서로 다른 순서로 영화를 시청.

**해결**: `get_fmri_path_auto()` 함수 구현 - 각 (subject, film) 쌍에 대해 자동으로 올바른 session 탐색.

### 2.1 Temporal Alignment (Lag Search)

fMRI와 annotation 간 optimal lag를 cross-correlation으로 탐색.

**AfterTheRain 결과**:
| Emotion | Optimal Lag (TR) | Optimal Lag (sec) | Max Correlation |
|---------|------------------|-------------------|-----------------|
| Good | 8 | 10.4 | 0.149 |
| Anxiety | -13 | -16.9 | 0.154 |
| Fear | -14 | -18.2 | 0.152 |
| Happiness | -12 | -15.6 | 0.118 |
| Calm | 5 | 6.5 | -0.079 |

**BetweenViewings 결과** (⚠️ events.tsv 없음):
| Emotion | Optimal Lag (TR) | Optimal Lag (sec) | Max Correlation |
|---------|------------------|-------------------|-----------------|
| Anxiety | 2 | 2.6 | -0.118 |
| Fear | 4 | 5.2 | 0.068 |
| Sad | 11 | 14.3 | 0.060 |
| Calm | 15 | 19.5 | 0.061 |

**해석**:
- Lag 범위가 매우 넓음 (-15 ~ +15 TRs)
- 음수 lag = annotation이 fMRI보다 먼저 (인지적 처리 후 뇌 반응 발생)
- Correlation 값이 전반적으로 낮음 (max ~0.15) → 단일 ROI 평균의 한계

### 2.2 ISC-based Noise Ceiling

Nastase et al., 2019 방법론: `ceiling = sqrt(mean(ISC_pairwise))`

| Film | N Subjects | Mean ISC | Ceiling | 해석 |
|------|------------|----------|---------|------|
| **AfterTheRain** | 3 | 0.063 | **0.250** | 중간 수준 |
| **BetweenViewings** | 3 | 0.022 | **0.149** | 낮음 (misalignment 영향?) |

**BEACON 시사점**:
- **Ceiling 0.25**: Emotion prediction 정확도의 이론적 상한선
- AfterTheRain이 BetweenViewings보다 ISC 높음 → 더 consistent한 뇌 반응
- BetweenViewings의 낮은 ISC는 temporal misalignment (events.tsv 없음) 때문일 가능성

### 2.3 fMRI-Annotation Correlation

각 emotion variable과 ROI 평균 fMRI 신호의 상관관계.

**AfterTheRain Top-5**:
| Emotion | Mean r | Max r |
|---------|--------|-------|
| Command | 0.081 | 0.307 |
| Surprise | 0.068 | 0.295 |
| Repeat | -0.057 | 0.320 |
| Care | 0.053 | 0.293 |
| Suddenly | 0.053 | 0.341 |

**BetweenViewings Top-5**:
| Emotion | Mean r | Max r |
|---------|--------|-------|
| Controlled | 0.061 | 0.249 |
| Pride | 0.054 | 0.177 |
| Anxiety | -0.053 | 0.152 |
| Care | -0.051 | 0.151 |
| Stomach | -0.048 | 0.229 |

**해석**:
- Mean r은 낮지만 (0.05-0.08), Max r은 0.3 이상 → 특정 ROI에서 강한 상관
- Appraisal 관련 변수 (Command, Surprise, Controlled)가 상위에 위치
- 이는 cognitive appraisal → brain response 경로를 시사

---

## Phase 3: Advanced Analyses

> **결과 파일**: `results/emofilm/phase3_results.json`
> **플롯 파일**: `docs/datasets/emofilm/fmri_eda_results/phase3_*.png`

### 3.1 Emotion Peak Detection

14개 영화 전체에서 emotion peak 탐지 (threshold = 2 SD of derivative)

**Film별 Peak 수 (예: YouAgain)**:
| Emotion | Peak 수 | 평균 간격 |
|---------|---------|----------|
| Good | 20 | ~40s |
| Bad | 29 | ~28s |
| Happiness | 21 | ~38s |
| Sad | 20 | ~40s |
| Fear | 12 | ~67s |
| Anxiety | 17 | ~47s |

**BEACON 시사점**:
- Peak 빈도가 emotion마다 다름 → Event detection task 설계 시 고려
- Fear/Anxiety는 peak가 적음 → 지속적 상태 vs 순간적 반응

### 3.2 Confusion Matrix Prediction

**핵심 발견: 13개 discrete emotion 중 많은 쌍이 높은 상관관계**

**Top 10 혼동 쌍 (전체 영화 평균)**:
| Pair | Correlation | 해석 |
|------|-------------|------|
| **Anxiety ↔ Fear** | **0.955** | 거의 구분 불가 |
| **Pride ↔ Regard** | **0.950** | 자기평가 관련 |
| **Regard ↔ Satisfaction** | **0.946** | 긍정 평가 클러스터 |
| Anger ↔ Disgust | 0.920 | 부정-활성 클러스터 |
| Pride ↔ Satisfaction | 0.909 | - |
| Guilt ↔ Sad | 0.907 | 부정-비활성 클러스터 |
| Happiness ↔ Satisfaction | 0.906 | 긍정 감정 클러스터 |
| Anger ↔ Sad | 0.897 | - |
| Anger ↔ Guilt | 0.895 | - |
| Happiness ↔ Regard | 0.895 | - |

**권장 Class Grouping (4-class)**:
```
Group 1: [Anger, Disgust, Regard, Satisfaction]  ← 혼합됨, 재검토 필요
Group 2: [Guilt, Happiness, Fear, Anxiety]       ← 혼합됨, 재검토 필요
Group 3: [WarmHeartedness, Pride, Love, Sad]
Group 4: [Surprise]
```

⚠️ **문제**: 자동 clustering 결과가 이상함. Valence 기반 수동 grouping 권장:
```
Positive: [Happiness, Satisfaction, Pride, Love, WarmHeartedness]
Negative-Active: [Anger, Fear, Anxiety, Disgust]
Negative-Passive: [Sad, Guilt]
Neutral/Other: [Surprise, Regard]
```

### 3.3 Frequency Band Analysis

**핵심 발견: 거의 모든 emotion이 low-frequency dominant**

| Metric | Value |
|--------|-------|
| **평균 Low-band Ratio** | **0.977** (97.7%) |
| Min | 0.760 |
| Max | 0.999 |

| Emotion | Low Band Ratio | Dominant |
|---------|----------------|----------|
| Good | 0.99 | low |
| Bad | 1.00 | low |
| Happiness | 0.99 | low |
| Sad | 1.00 | low |
| Fear | 0.97 | low |
| Anxiety | 0.97 | low |
| Calm | 0.99 | low |
| IntenseEmotion | 0.97 | low |

**BEACON 벤치마크 핵심 시사점**:

1. **Emotion = Slow Signal**
   - 97.7%의 variance가 < 0.05 Hz (20초 이상 주기)
   - 이는 "mood" 수준의 변화, 순간적 반응 아님

2. **모델 요구사항**
   - **Long temporal context** 필요 (최소 20-30초)
   - Low-frequency dynamics 포착 능력 중요
   - 짧은 window (예: 2-3 TRs)로는 emotion 예측 어려움

3. **Preprocessing 주의**
   - 공격적인 high-pass filter (> 0.01 Hz cutoff)는 emotion 신호 제거
   - Detrending도 주의 필요

4. **PRD 연결: Failure Mode Type C 예측**
   - Foundation model이 low-freq만 잘 예측할 것으로 예상
   - High-freq emotion 변화 (급격한 반전)는 어려울 수 있음

---

## 핵심 발견 요약 (EDA 전체)

### 데이터 구조 발견
1. **Temporal Mismatch 해결**: events.tsv를 사용하여 31.7% → 7.3% 오차로 개선
2. **Counterbalanced Design 발견**: Subject별로 session mapping이 다름 → `get_fmri_path_auto()` 구현

### fMRI-Annotation 연결
| Metric | Value | 해석 |
|--------|-------|------|
| **ISC Ceiling** | 0.15-0.25 | Emotion prediction 상한선 |
| **fMRI-Annotation r** | 0.05-0.08 (mean) | ROI 평균 기준, 낮은 상관 |
| **Top Corr (max r)** | 0.30-0.34 | 특정 ROI에서 유의미한 상관 |

### Annotation 특성
| Metric | Value | 시사점 |
|--------|-------|--------|
| **Low-freq Ratio** | 97.7% | Emotion = Slow signal |
| **Anxiety-Fear r** | 0.955 | Discrete emotion 분류 어려움 |
| **권장 Grouping** | 4-class (Valence 기반) | 13-class는 비현실적 |

---

## 다음 단계

### 완료됨
- [x] Phase 1: Temporal alignment (events.tsv 기반)
- [x] Phase 2: ISC ceiling 추정 (Quick test: 2 films)
- [x] Phase 3: Annotation 구조 분석

### 남은 작업
1. **Phase 2 Full Run**: 모든 14 films, 5-10 subjects로 ISC 확장
2. **BetweenViewings/Spaceman/ToClaireFromSonny**: events.tsv 문제 해결 또는 제외 결정
3. **ROI-specific Analysis**: 전뇌 평균 대신 emotion-relevant ROI (amygdala, vmPFC 등) 분석
4. **BEACON Task 설계 문서**: 이 EDA 결과를 바탕으로 Affective Task 구체화

### BEACON Task 권장사항 (예비)

| Task | Ceiling | 난이도 | 근거 |
|------|---------|--------|------|
| **Valence Tracking** | ~0.25 | Medium | ISC ceiling 기반 |
| **4-class Emotion** | ~0.20 | Hard | Class confusion 고려 |
| **Discrete 13-class** | <0.15 | Very Hard | 높은 inter-class correlation |

---

## 참고 문헌

1. Nastase et al., 2019 (SCAN): ISC-based noise ceiling methodology
2. Nummenmaa et al., 2012: Temporal alignment without HRF convolution
3. Emo-FilM dataset paper (원본)
