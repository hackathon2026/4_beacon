# Emo-FilM Emotion Annotation EDA - 상세 보고서

> **작성일**: 2026-01-12  
> **목적**: 50개 emotion 변수의 분포, scale, timeseries prediction 전처리 요구사항 분석

---

## 1. 데이터 파일 위치 및 구조

### 1.1 Timeseries 데이터 파일 위치

| 구분 | 경로 | 설명 |
|------|------|------|
| **Annotation 파일** | `/storage/bigdata/Emo-FilM/annotations/derivatives/` | Consensus ratings (z-scored) |
| **개별 영화 파일** | `Annot_*_stim.tsv.gz` | 14개 영화별 annotation |
| **통합 파일** | `C_Annot_FILMS_stim.tsv.gz` | 모든 영화 통합 (9,600초 = 160분) |
| **메타데이터** | `Annot_*_stim.json` | 변수 이름 및 샘플링 정보 |

### 1.2 파일 구조

```
/storage/bigdata/Emo-FilM/annotations/derivatives/
├── Annot_AfterTheRain_stim.tsv.gz      # 496초 (8.3분)
├── Annot_AfterTheRain_stim.json        # 변수 이름: Standards, PleasantSelf, ...
├── Annot_BetweenViewings_stim.tsv.gz   # 808초 (13.5분)
├── Annot_BigBuckBunny_stim.tsv.gz       # 490초 (8.2분)
├── ... (총 14개 영화)
└── C_Annot_FILMS_stim.tsv.gz           # 통합 파일 (9,600초 = 160분)
```

### 1.3 데이터 형식

- **Format**: Gzipped TSV (tab-separated, no header)
- **Sampling Rate**: 1.0 Hz (1 sample per second)
- **Shape**: (n_seconds, 50) - 각 행은 1초, 각 열은 emotion 변수
- **Values**: Z-scored (mean ≈ 0, std ≈ 0.6-0.9)
- **Missing Values**: 없음

---

## 2. 50개 Emotion 변수 목록

### 2.1 변수 이름 (Component Process Model 기반)

| # | 변수명 | 도메인 | 설명 |
|---|--------|--------|------|
| 1 | Standards | Appraisal | 규범/기준 |
| 2 | PleasantSelf | Appraisal | 자기 쾌감 |
| 3 | SocialNorms | Appraisal | 사회적 규범 |
| 4 | PleasantOther | Appraisal | 타인 쾌감 |
| 5 | GoalsOther | Appraisal | 타인 목표 |
| 6 | Controlled | Appraisal | 통제 가능성 |
| 7 | Predictable | Appraisal | 예측 가능성 |
| 8 | Suddenly | Appraisal | 갑작스러움 |
| 9 | Agent | Appraisal | 행위자 |
| 10 | Urgency | Appraisal | 긴급성 |
| 11 | Lips | Motor Expression | 입술 표현 |
| 12 | Tears | Motor Expression | 눈물 |
| 13 | Eyebrows | Motor Expression | 눈썹 |
| 14 | Smile | Motor Expression | 미소 |
| 15 | Frown | Motor Expression | 찡그림 |
| 16 | Stop | Motivation | 멈춤 |
| 17 | Undo | Motivation | 되돌리기 |
| 18 | Repeat | Motivation | 반복 |
| 19 | Oppose | Motivation | 반대 |
| 20 | Attention | Motivation | 주의 |
| 21 | Tackle | Motivation | 대처 |
| 22 | Command | Motivation | 명령 |
| 23 | Support | Motivation | 지지 |
| 24 | Move | Motivation | 이동 |
| 25 | Care | Motivation | 돌봄 |
| 26 | Bad | Feeling | 나쁨 |
| 27 | Good | Feeling | 좋음 |
| 28 | Calm | Feeling | 차분함 |
| 29 | Strong | Feeling | 강함 |
| 30 | IntenseEmotion | Feeling | 강렬한 정서 |
| 31 | Alert | Physiological | 경계 |
| 32 | AtEase | Physiological | 편안함 |
| 33 | Muscle | Physiological | 근육 긴장 |
| 34 | Heartrate | Physiological | 심박수 (주관적) |
| 35 | Throat | Physiological | 목 |
| 36 | Stomach | Physiological | 위 |
| 37 | Warm | Physiological | 따뜻함 |
| 38 | Anger | Discrete Emotion | 분노 |
| 39 | Guilt | Discrete Emotion | 죄책감 |
| 40 | WarmHeartedness | Discrete Emotion | 따뜻한 마음 |
| 41 | Disgust | Discrete Emotion | 혐오 |
| 42 | Happiness | Discrete Emotion | 행복 |
| 43 | Fear | Discrete Emotion | 공포 |
| 44 | Regard | Discrete Emotion | 존경 |
| 45 | Anxiety | Discrete Emotion | 불안 |
| 46 | Satisfaction | Discrete Emotion | 만족 |
| 47 | Pride | Discrete Emotion | 자부심 |
| 48 | Surprise | Discrete Emotion | 놀람 |
| 49 | Love | Discrete Emotion | 사랑 |
| 50 | Sad | Discrete Emotion | 슬픔 |

### 2.2 도메인별 분류

| 도메인 | 변수 수 | 변수 예시 |
|--------|--------|----------|
| **Appraisal** | 10 | Standards, PleasantSelf, Controlled, Predictable |
| **Motor Expression** | 5 | Lips, Tears, Smile, Frown, Eyebrows |
| **Motivation** | 10 | Stop, Undo, Attention, Tackle, Care |
| **Feeling** | 5 | Bad, Good, Calm, Strong, IntenseEmotion |
| **Physiological** | 7 | Alert, AtEase, Muscle, Heartrate, Throat, Stomach, Warm |
| **Discrete Emotion** | 13 | Anger, Happiness, Fear, Sad, Surprise, Love, Pride |

---

## 3. Distribution 분석

### 3.1 전체 통계 요약

| 통계량 | 값 |
|--------|-----|
| **총 샘플 수** | 9,600초 (160분) |
| **변수 수** | 50개 |
| **Mean 범위** | [-0.000, 0.000] (거의 0) |
| **Std 범위** | [0.643, 0.861] |
| **Min 범위** | [-3.97, -0.53] |
| **Max 범위** | [1.44, 7.32] |

### 3.2 Scale 분석

#### Z-scored 변수 (7개)

다음 7개 변수는 **z-scored**로 보입니다 (mean ≈ 0, std ≈ 0.8-1.2):

1. **emotion_02** (PleasantSelf): mean=0.000, std=0.818
2. **emotion_04** (PleasantOther): mean=0.000, std=0.861
3. **emotion_17** (Undo): mean=0.000, std=0.809
4. **emotion_26** (Bad): mean=0.000, std=0.807
5. **emotion_27** (Good): mean=0.000, std=0.813
6. **emotion_29** (Strong): mean=0.000, std=0.813
7. **emotion_50** (Sad): mean=0.000, std=0.821

#### 기타 변수 (43개)

나머지 43개 변수는:
- **Mean**: 거의 0 (z-scored와 유사)
- **Std**: 0.64-0.86 (표준화되었지만 완전한 z-score는 아님)
- **Range**: 대부분 [-3, 3] 범위, 일부는 [-1, 7]까지 확장

**결론**: 모든 변수가 **z-scored 또는 표준화된 형태**입니다. 원본 rating scale (0-100)이 z-score로 변환된 것으로 보입니다.

### 3.3 정규성 검정

- **D'Agostino-Pearson 정규성 검정**: 모든 50개 변수에서 **p < 0.05** (정규분포 아님)
- **이유**: 
  - 정서 데이터는 시간에 따라 변동이 크고
  - 특정 정서가 급격히 증가/감소하는 패턴 (skewness, kurtosis 존재)
  - 영화 장면에 따라 정서 분포가 달라짐

### 3.4 주요 통계량 (상위 10개 변수)

| 변수 | Mean | Std | Min | Max | Skewness | Kurtosis |
|------|------|-----|-----|-----|----------|----------|
| PleasantSelf | 0.000 | 0.818 | -3.13 | 2.66 | -0.52 | 1.13 |
| PleasantOther | 0.000 | 0.861 | -1.62 | 2.43 | 0.27 | -0.55 |
| Good | 0.000 | 0.813 | -2.78 | 2.49 | -0.03 | -0.20 |
| Strong | 0.000 | 0.813 | -2.36 | 2.07 | -0.04 | -0.20 |
| Sad | 0.000 | 0.821 | -1.17 | 2.61 | 0.58 | -0.30 |
| Standards | 0.000 | 0.740 | -2.16 | 2.05 | -0.42 | 0.41 |
| Controlled | 0.000 | 0.654 | -1.74 | 2.38 | 0.59 | 0.30 |
| Predictable | 0.000 | 0.683 | -1.83 | 2.47 | 0.39 | 0.49 |

---

## 4. Correlation 분석

### 4.1 상관관계 패턴

- **전체 상관계수 범위**: [-0.85, 0.95]
- **높은 양의 상관관계** (>0.7):
  - `Good` ↔ `Happiness`, `Satisfaction`, `WarmHeartedness`
  - `Bad` ↔ `Sad`, `Anxiety`, `Fear`
  - `Calm` ↔ `AtEase`
  - `Strong` ↔ `IntenseEmotion`
  
- **높은 음의 상관관계** (<-0.7):
  - `Good` ↔ `Bad`
  - `Calm` ↔ `Alert`, `Anxiety`
  - `Happiness` ↔ `Sad`, `Fear`

### 4.2 도메인 내 상관관계

| 도메인 | 평균 상관계수 | 특징 |
|--------|--------------|------|
| **Discrete Emotions** | 0.3-0.6 | 중간 수준 상관관계 (정서 간 유사성) |
| **Appraisal** | 0.2-0.5 | 낮은-중간 상관관계 (독립적 평가 차원) |
| **Feeling** | 0.4-0.7 | 높은 상관관계 (긍정/부정 차원) |
| **Physiological** | 0.2-0.4 | 낮은 상관관계 (독립적 생리 반응) |

---

## 5. Timeseries Prediction을 위한 전처리 요구사항

### 5.1 Temporal Alignment

| 항목 | 값 | 설명 |
|------|-----|------|
| **Annotation Sampling Rate** | 1.0 Hz | 1초당 1개 샘플 |
| **fMRI TR** | 1.3초 | fMRI volume 간격 |
| **Samples per TR** | 1.3 | TR당 annotation 샘플 수 |
| **Alignment Method** | Resample + Aggregate | Annotation을 TR에 맞춰 리샘플링 |

### 5.2 HRF (Hemodynamic Response Function) 고려

| 항목 | 값 | 설명 |
|------|-----|------|
| **HRF Delay** | 5.0초 | BOLD 반응 지연 시간 |
| **HRF Delay (TRs)** | ~4 TRs | 5.0초 / 1.3초 ≈ 4 TRs |
| **권장 방법** | Shift 또는 Convolve | fMRI를 4 TR 앞당기거나 HRF convolution |

### 5.3 전처리 파이프라인

```python
# 1. Load annotation (1Hz)
annotation = load_annotation_file("C_Annot_FILMS_stim.tsv.gz")  # (9600, 50)

# 2. For each fMRI run:
#    - Get n_trs and tr (e.g., n_trs=500, tr=1.3s)
#    - Calculate annotation samples per TR: samples_per_tr = tr * 1.0 = 1.3
#    - Aggregate annotation within each TR (mean)
#    - Align to fMRI: annotation_aligned = aggregate_to_tr(annotation, n_trs, tr)

# 3. HRF correction:
#    Option A: Simple shift (fast)
#      fmri_aligned = fmri[4:]  # Skip first 4 TRs
#      annotation_aligned = annotation_aligned[:-4]  # Remove last 4 samples
#
#    Option B: HRF convolution (accurate)
#      hrf = create_hrf_kernel(tr=1.3, model='spm')
#      annotation_hrf = convolve(annotation_aligned, hrf)

# 4. Final shape:
#    X: (n_trs - 4, n_voxels)  # fMRI features
#    y: (n_trs - 4, 50) or (n_trs - 4,)  # Emotion targets (multi-output or single)
```

### 5.4 Aggregation 방법

| 방법 | 설명 | 권장 사용 |
|------|------|----------|
| **Mean** | TR 내 annotation 평균 | ✅ **권장** (연속 신호) |
| **Max** | TR 내 최대값 | Peak detection 필요 시 |
| **Median** | TR 내 중앙값 | Outlier가 많을 때 |
| **Last** | TR 내 마지막 샘플 | 단순하지만 정보 손실 |

**권장**: `mean` aggregation 사용 (연속적인 정서 변화를 잘 반영)

### 5.5 Missing Values 처리

- **현재 상태**: Missing values 없음 ✅
- **향후 고려**: 개별 영화 파일에서 일부 구간 누락 가능성 → Forward-fill 또는 interpolation

---

## 6. 영화별 패턴 분석

### 6.1 영화별 길이 및 샘플 수

| 영화 | 길이 (초) | 길이 (분) | 샘플 수 |
|------|----------|----------|---------|
| AfterTheRain | 496 | 8.3 | 496 |
| BetweenViewings | 808 | 13.5 | 808 |
| BigBuckBunny | 490 | 8.2 | 490 |
| Chatter | 405 | 6.8 | 405 |
| FirstBite | 599 | 10.0 | 599 |
| LessonLearned | 667 | 11.1 | 667 |
| Payload | 1008 | 16.8 | 1008 |
| Sintel | 722 | 12.0 | 722 |
| Spaceman | 805 | 13.4 | 805 |
| Superhero | 1028 | 17.1 | 1028 |
| TearsOfSteel | 588 | 9.8 | 588 |
| TheSecretNumber | 784 | 13.1 | 784 |
| ToClaireFromSonny | 402 | 6.7 | 402 |
| YouAgain | 798 | 13.3 | 798 |
| **총합** | **9,600** | **160** | **9,600** |

### 6.2 영화별 주요 정서 패턴

(시각화 파일: `emotion_timeseries_by_film.png` 참조)

- **AfterTheRain**: Sad, Tears 증가 → 감동적 장면
- **BigBuckBunny**: Happiness, Smile 증가 → 즐거운 애니메이션
- **Payload**: Fear, Alert, Anxiety 증가 → 긴장감 있는 액션
- **Sintel**: 복합 정서 (Sad, Love, WarmHeartedness)

---

## 7. 핵심 발견사항

### 7.1 Scale

✅ **모든 변수가 z-scored 또는 표준화됨**
- Mean ≈ 0, Std ≈ 0.6-0.9
- 원본 rating scale (0-100)이 z-score로 변환된 것으로 추정
- **전처리 불필요**: 바로 사용 가능

### 7.2 Distribution

⚠️ **정규분포 아님**
- 모든 변수에서 정규성 검정 실패 (p < 0.05)
- 시간에 따른 변동이 크고, 영화 장면에 따라 분포가 달라짐
- **모델링 시 고려**: 정규분포 가정하지 않기

### 7.3 Correlation

✅ **도메인별 상관관계 패턴 존재**
- Feeling 도메인 (Good/Bad, Calm/Alert): 높은 상관관계
- Discrete Emotions: 중간 수준 상관관계
- Appraisal, Physiological: 낮은 상관관계 (독립적)

### 7.4 Temporal Alignment

✅ **명확한 전처리 프로토콜**
- Annotation (1Hz) → fMRI TR (1.3s): Resample + Aggregate
- HRF delay: 5.0초 = 4 TRs
- **권장 방법**: Mean aggregation + HRF shift/convolve

---

## 8. Timeseries Prediction Task 구현 가이드

### 8.1 Single Target Task (예: Valence)

```python
# Target: Good - Bad (Valence)
valence = annotation['Good'] - annotation['Bad']

# 또는 직접 Bad (negative) 사용
target = -annotation['Bad']  # 높을수록 긍정
```

### 8.2 Multi-Target Task (예: 50개 변수 모두)

```python
# Target: 모든 50개 변수
targets = annotation.values  # (n_trs, 50)

# Multi-output regression 모델 사용
model.fit(X, targets)  # X: (n_trs, n_voxels), targets: (n_trs, 50)
```

### 8.3 Discrete Emotion Classification

```python
# 6-way classification: Happiness, Sad, Fear, Anger, Surprise, Disgust
emotions = ['Happiness', 'Sad', 'Fear', 'Anger', 'Surprise', 'Disgust']
target = np.argmax(annotation[emotions].values, axis=1)  # (n_trs,)
```

---

## 9. 파일 위치 요약

### 9.1 EDA 결과 파일

모든 EDA 결과는 다음 위치에 저장됨:

```
docs/datasets/emofilm/eda_results/
├── EDA_SUMMARY.md                          # 요약 보고서
├── emotion_distribution_stats.csv          # 각 변수 통계
├── emotion_distribution_stats.png          # 분포 히스토그램
├── emotion_correlation_matrix.csv         # 상관계수 행렬
├── emotion_correlation_matrix.png         # 상관계수 히트맵
├── emotion_timeseries_by_film.png         # 영화별 시계열
├── emotion_scale_analysis.json            # Scale 정보
└── preprocessing_requirements.json        # 전처리 요구사항
```

### 9.2 원본 데이터 파일

```
/storage/bigdata/Emo-FilM/annotations/derivatives/
├── Annot_*_stim.tsv.gz                    # 개별 영화 annotation
├── Annot_*_stim.json                      # 변수 이름 메타데이터
└── C_Annot_FILMS_stim.tsv.gz             # 통합 파일 (권장)
```

---

## 10. 다음 단계

1. ✅ **EDA 완료**: 50개 변수 분포, scale, correlation 분석 완료
2. ⏭️ **Dataset 클래스 구현**: `beacon/datasets/emofilm.py` 생성
3. ⏭️ **Timeseries Task 구현**: `BM-VALENCE-TS`, `BM-AROUSAL-TS` 등
4. ⏭️ **Baseline 측정**: Ridge, PCA+Ridge로 baseline 성능 확인

---

**참고**: 이 보고서는 `scripts/eda_emofilm_emotions.py`를 실행하여 생성된 결과를 기반으로 작성되었습니다.
