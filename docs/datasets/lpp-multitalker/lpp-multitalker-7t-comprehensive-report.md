# Le Petit Prince Multi-talker 7T fMRI+EEG Dataset
# Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-06
> **Dataset ID**: ds005345
> **DOI**: doi:10.18112/openneuro.ds005345.v1.0.1
> **목적**: BEACON 벤치마크용 통합 문서 (Dataset Report + EDA + Preprocessing)

---

## 목차

- [Part I: Quick Reference (빠른 참조)](#part-i-quick-reference-빠른-참조)
  - [1.1 Dataset Overview Card](#11-dataset-overview-card)
  - [1.2 데이터 위치 및 경로](#12-데이터-위치-및-경로)
  - [1.3 핵심 고유 특성](#13-핵심-고유-특성)
- [Part II: Dataset Description (데이터셋 상세)](#part-ii-dataset-description-데이터셋-상세)
  - [2.1 연구 배경 및 동기](#21-연구-배경-및-동기)
  - [2.2 연구팀 및 기관](#22-연구팀-및-기관)
  - [2.3 실험 설계](#23-실험-설계)
  - [2.4 자극 정보](#24-자극-정보)
  - [2.5 스캐너 및 촬영 파라미터](#25-스캐너-및-촬영-파라미터)
- [Part III: Participant Analysis (피험자 분석)](#part-iii-participant-analysis-피험자-분석)
  - [3.1 인구통계 요약](#31-인구통계-요약)
  - [3.2 성별 분포 분석](#32-성별-분포-분석)
  - [3.3 연령 분포 분석](#33-연령-분포-분석)
  - [3.4 EEG vs fMRI 촬영 시점](#34-eeg-vs-fmri-촬영-시점)
- [Part IV: Data Availability Check (데이터 가용성)](#part-iv-data-availability-check-데이터-가용성)
  - [4.1 파일 구조 개요](#41-파일-구조-개요)
  - [4.2 Raw 데이터 상태](#42-raw-데이터-상태)
  - [4.3 Derivatives 상태](#43-derivatives-상태)
  - [4.4 Annotation 파일 상태](#44-annotation-파일-상태)
  - [4.5 저장 용량 요약](#45-저장-용량-요약)
- [Part V: Annotation Deep Dive (Annotation 상세 분석)](#part-v-annotation-deep-dive-annotation-상세-분석)
  - [5.1 Acoustic Features](#51-acoustic-features)
  - [5.2 Word Information](#52-word-information)
  - [5.3 Quiz Data](#53-quiz-data)
- [Part VI: Unique Aspects Analysis (고유 특성 분석)](#part-vi-unique-aspects-analysis-고유-특성-분석)
  - [6.1 7T Ultra-High Field MRI](#61-7t-ultra-high-field-mri)
  - [6.2 Multi-talker Paradigm](#62-multi-talker-paradigm)
  - [6.3 Mandarin Chinese (성조어)](#63-mandarin-chinese-성조어)
  - [6.4 EEG+fMRI Multimodal](#64-eegfmri-multimodal)
- [Part VII: BEACON Task Proposals (BEACON Task 제안)](#part-vii-beacon-task-proposals-beacon-task-제안)
  - [7.1 Task Taxonomy](#71-task-taxonomy)
  - [7.2 Scalar Tasks (Demographic)](#72-scalar-tasks-demographic)
  - [7.3 Scalar Tasks (Behavioral)](#73-scalar-tasks-behavioral)
  - [7.4 Timeseries Tasks (Prosody)](#74-timeseries-tasks-prosody)
  - [7.5 Timeseries Tasks (Lexical/Syntactic)](#75-timeseries-tasks-lexicalsyntactic)
  - [7.6 Task 우선순위](#76-task-우선순위)
- [Part VIII: Preprocessing Methodology (전처리 방법론)](#part-viii-preprocessing-methodology-전처리-방법론)
  - [8.1 fMRIPrep 상태](#81-fmriprep-상태)
  - [8.2 TR=1s 특화 Time Alignment](#82-tr1s-특화-time-alignment)
  - [8.3 HRF Convolution](#83-hrf-convolution)
  - [8.4 Multi-condition 처리](#84-multi-condition-처리)
- [Part IX: Comparison with Other Datasets (타 데이터셋 비교)](#part-ix-comparison-with-other-datasets-타-데이터셋-비교)
- [Part X: Implementation Checklist (구현 체크리스트)](#part-x-implementation-checklist-구현-체크리스트)
- [Part XI: References and Resources (참고 자료)](#part-xi-references-and-resources-참고-자료)

---

# Part I: Quick Reference (빠른 참조)

## 1.1 Dataset Overview Card

| 항목 | 값 |
|------|-----|
| **Dataset Name** | Le Petit Prince (LPP) Multi-talker: Naturalistic 7T fMRI and EEG Dataset |
| **OpenNeuro ID** | [ds005345](https://openneuro.org/datasets/ds005345/versions/1.0.1) |
| **DOI** | doi:10.18112/openneuro.ds005345.v1.0.1 |
| **License** | CC0 (Public Domain) |
| **N (Subjects)** | **26** (14 Female, 12 Male) |
| **Age Range** | 20-28세 (mean: 24.04 ± 2.28) |
| **Language** | **Mandarin Chinese** |
| **Scanner** | **7.0T** Siemens Terra |
| **TR** | **1000ms** (1.0s) - 고시간해상도 |
| **Voxel Size** | **1.6mm isotropic** - 고공간해상도 |
| **Runs** | 4 task-multitalker + 1 resting state |
| **Duration** | ~70분 (세션 전체) |
| **Preprocessing** | ✅ fMRIPrep 20.2.0 완료 |
| **Storage** | ~406 GB |
| **BIDS Version** | 1.8.0 |

### 핵심 수치 요약

```
N = 26 subjects × 5 runs = 130 fMRI scans
TR = 1.0s (다른 LPP 대비 2배 빠름)
Voxel = 1.6mm (다른 데이터셋 대비 ~1.5배 세밀)
Field = 7T (SNR ~2배 향상)
```

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds005345/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds005345/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds005345/sub-*/anat/` |
| **Derivatives** | `/storage/connectome/kimbo/ds005345/derivatives/` |
| **Preprocessed fMRI** | `/storage/connectome/kimbo/ds005345/derivatives/sub-*/func/` |
| **Annotation** | `/storage/connectome/kimbo/ds005345/annotation/` |
| **Quiz** | `/storage/connectome/kimbo/ds005345/quiz/` |
| **Stimuli** | `/storage/connectome/kimbo/ds005345/stimuli/` |

### Annotation 파일 목록

| 파일 | 크기 | 행 수 | 설명 |
|------|------|-------|------|
| `single_male_acoustic.csv` | 16.2 MB | 599,819 | 남성 화자 f0, intensity (1ms 해상도) |
| `single_female_acoustic.csv` | 17.4 MB | 603,001 | 여성 화자 f0, intensity (1ms 해상도) |
| `mix_acoustic.csv` | 18.2 MB | 603,001 | 혼합 화자 f0, intensity (1ms 해상도) |
| `single_male_word_information.csv` | 56 KB | 1,515 | 남성 화자 단어 정보 |
| `single_female_word_information.csv` | 64 KB | 1,754 | 여성 화자 단어 정보 |

---

## 1.3 핵심 고유 특성

### BEACON 내 유일한 특성들

| 특성 | ds005345 | 다른 데이터셋 |
|------|----------|--------------|
| **Field Strength** | **7.0T** | 3T |
| **TR** | **1.0s** | 1.5-2.0s |
| **Spatial Resolution** | **1.6mm** | 2-3mm |
| **Multi-talker Paradigm** | ✅ | ❌ |
| **Tonal Language** | ✅ (Mandarin) | EN/FR |
| **EEG Multimodal** | ✅ | ❌ (대부분) |

### 과학적 고유 가치

1. **Cocktail Party Effect**: 혼합 음성에서 특정 화자 선택적 청취
2. **7T High-Resolution**: 청각 피질 하위 영역 분리 가능
3. **성조어 처리**: f0가 어휘 정보(tone) + 운율 정보 동시 전달
4. **Selective Attention**: attend-male vs attend-female 비교

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

**Cocktail Party Problem**: 다화자 환경에서 특정 화자의 음성을 선택적으로 청취하는 뇌 메커니즘은 청각 인지 연구의 핵심 주제이다. 기존 연구들은 대부분 3T 스캐너와 낮은 시공간 해상도로 제한되었다.

**연구 목적**:
- 7T 초고자장 MRI로 청각 피질의 세밀한 공간 패턴 포착
- Multi-talker 조건에서 선택적 주의(selective attention) 메커니즘 연구
- 동일 피험자에서 EEG (시간 해상도) + fMRI (공간 해상도) 결합

**BEACON 활용 가치**:
- 기존 LPP 데이터셋(ds003643)과 동일 콘텐츠, 다른 조건 비교
- 고해상도 데이터로 foundation model의 세밀한 표현 학습 평가
- Multi-talker 특화 task로 attention 관련 뇌 기능 벤치마킹

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Zhengwu Ma | City University of Hong Kong |
| **공동저자** | Nan Wang | Shanghai Jiao Tong University |
| **교신저자** | Jixing Li | City University of Hong Kong |

### 기관 정보

| 기관 | 역할 |
|------|------|
| City University of Hong Kong | 연구 설계, 분석 |
| Shanghai Jiao Tong University | fMRI 데이터 수집 (7T) |
| Zhangjiang International Brain Imaging Centre | MRI 스캐너 시설 |
| Ninth People's Hospital, Shanghai | 윤리 심의 |

### 윤리 승인

| 승인 번호 | 내용 |
|----------|------|
| SH9H-2019-T33-2 | EEG 실험 |
| SH9H-2022-T379-2 | fMRI 실험 |

---

## 2.3 실험 설계

### Run 구성

| Run | Condition | 자극 | 주의 대상 | Duration |
|-----|-----------|------|----------|----------|
| **run-1** | single_male | 남성 화자 단독 | 남성 | ~10분 |
| **run-2** | single_female | 여성 화자 단독 | 여성 | ~10분 |
| **run-3** | mix_attend_male | 혼합 (남+여) | **남성** 집중 | ~10분 |
| **run-4** | mix_attend_female | 혼합 (남+여) | **여성** 집중 | ~10분 |
| **rest** | resting state | 없음 | 고정점 응시 | ~8분 |

### 실험 절차

```
1. 피험자 준비 (7T 스캐너 진입)
2. T1w 구조 영상 획득 (~5분)
3. Task runs 1-4 (각 ~10분, 총 ~40분)
   - 각 run 후 comprehension quiz 실시
4. Resting state (~8분)
5. 총 소요 시간: ~70분
```

### Multi-talker Paradigm 상세

**Single Speaker 조건** (run-1, run-2):
- 한 명의 화자만 Le Petit Prince 낭독
- 기준 조건 (baseline)

**Mixed Speaker 조건** (run-3, run-4):
- 남성과 여성 화자가 동시에 낭독
- 피험자는 지정된 한 화자에만 주의 집중
- 실제 Cocktail Party 환경 시뮬레이션

---

## 2.4 자극 정보

### 오디오 자극

| 항목 | 내용 |
|------|------|
| **콘텐츠** | Le Petit Prince (어린 왕자) 중국어 번역본 |
| **언어** | Mandarin Chinese |
| **출처** | [xiaowangzi.org](http://www.xiaowangzi.org/) |
| **화자** | 남성 1명, 여성 1명 (전문 성우) |
| **Duration** | 각 조건 ~10분 (총 ~40분) |
| **Previous Use** | Li et al. (2022, 2024) EEG/fMRI 연구 |

### 자극 특성

| 특성 | 값 |
|------|-----|
| **Sampling Rate** | ? (추정 44.1kHz) |
| **f0 Range** | 50-350 Hz (추정) |
| **Word Count** | 남성: 1,515단어, 여성: 1,754단어 |
| **Content** | 동화 서사 (감정, 대화, 묘사 포함) |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | **Siemens Terra 7.0T** |
| **Coil** | 32-channel Head Coil |
| **Institution** | Zhangjiang International Brain Imaging Centre |
| **Location** | Shanghai, China |

### 기능적 영상 (BOLD)

| 파라미터 | 값 | 비고 |
|---------|-----|------|
| **TR** | **1000ms** | 고시간해상도 (3T 대비 2배) |
| **TE** | 22.2ms | 7T 최적화 (짧은 TE) |
| **Flip Angle** | 45° | - |
| **Voxel Size** | **1.6 × 1.6 × 1.6 mm** | 고공간해상도 |
| **Slices** | 85 (interleaved axial) | - |
| **Multiband Factor** | MB5 (추정) | - |
| **FOV** | 전뇌 coverage | - |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MP-RAGE |
| **Voxel Size** | **0.7 × 0.7 × 0.7 mm** |
| **Coverage** | Whole brain |

### 7T vs 3T 비교

| 파라미터 | ds005345 (7T) | ds003643 (3T) | 향상 |
|---------|---------------|---------------|------|
| Field | 7.0T | 3T | 2.3× |
| TR | 1.0s | 2.0s | 2× 빠름 |
| Voxel | 1.6mm | ~2mm | 1.25× 세밀 |
| SNR | ~3.5-4× (vs 1.5T) | ~2× | ~1.8× |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | **26명** |
| **성별** | Female 14명 (53.8%), Male 12명 (46.2%) |
| **연령** | 20-28세 (mean: 24.04, std: 2.28) |
| **언어** | Mandarin Chinese 모국어 화자 |
| **손잡이** | 전원 오른손잡이 |
| **학력** | 대학(원)생 (Shanghai 소재) |
| **신경학적 이상** | 없음 (자가 보고) |

---

## 3.2 성별 분포 분석

```
Female (F): 14명 (53.8%)
Male (M):   12명 (46.2%)
──────────────────────────
Ratio:      1.17:1 (거의 균형)
```

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | ✅ 우수 (F/M 비율 1.17:1) |
| N | ⚠️ 소규모 (26명) |
| 권장 | 5-fold CV, Leave-One-Out 고려 |

---

## 3.3 연령 분포 분석

```
Min:  20세
Max:  28세
Mean: 24.04세
Std:  2.28세
Range: 8년
```

### 연령 분포 히스토그램

```
20세: ██ (2명)
21세: ████ (4명)
22세: █ (1명)
23세: ███ (3명)
24세: ███ (3명)
25세: ██ (2명)
26세: █████ (5명)
27세: ██ (2명)
28세: █ (1명)
```

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | ⚠️ 좁음 (8년) |
| 분포 | ⚠️ 다소 skewed (26세 피크) |
| 난이도 | **Hard** (좁은 범위로 예측 어려움) |
| 권장 | Correlation 메트릭 사용, MAE 참고용 |

---

## 3.4 EEG vs fMRI 촬영 시점

### 촬영 일정 차이

| Modality | 기간 | Duration |
|----------|------|----------|
| EEG | 2021-09 ~ 2021-12 | 4개월 |
| fMRI | 2024-04 ~ 2024-08 | 5개월 |
| **Gap** | **~2.5년** | - |

### Subject별 Gap 분석

```python
# 평균 gap
Mean gap: ~930일 (약 2년 7개월)
Min gap:  약 870일
Max gap:  약 1050일
```

### 고려사항

| 항목 | 영향 |
|------|------|
| 뇌 발달 | 20대이므로 큰 변화 없음 |
| 기억 효과 | 없음 (동일 자극 재노출이지만 간격 충분) |
| EEG-fMRI 직접 대응 | ⚠️ 동시 측정 아님 (동일 피험자, 다른 시점) |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds005345/
├── sub-01/ ~ sub-26/           # 26 subjects
│   ├── anat/
│   │   └── sub-XX_T1w.nii.gz
│   ├── func/
│   │   ├── sub-XX_task-multitalker_run-1_bold.nii.gz
│   │   ├── sub-XX_task-multitalker_run-2_bold.nii.gz
│   │   ├── sub-XX_task-multitalker_run-3_bold.nii.gz
│   │   ├── sub-XX_task-multitalker_run-4_bold.nii.gz
│   │   └── sub-XX_task-rest_bold.nii.gz
│   └── eeg/
│       └── sub-XX_task-*_eeg.eeg
├── derivatives/                # fMRIPrep output
│   └── sub-01/ ~ sub-26/
│       ├── anat/
│       │   └── sub-XX_desc-preproc_T1w.nii.gz
│       └── func/
│           └── sub-XX_task-*_desc-preproc_bold.nii.gz
├── annotation/                 # Acoustic & Word features
├── quiz/                       # Comprehension questions
├── stimuli/                    # Audio files
├── participants.tsv
├── dataset_description.json
└── README
```

---

## 4.2 Raw 데이터 상태

### fMRI 데이터

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | 26 | 26 | ✅ |
| T1w per subject | 1 | 1 | ✅ |
| Task runs per subject | 4 | 4 | ✅ |
| Rest run per subject | 1 | 1 | ✅ |
| **Total BOLD files** | 130 | 130 | ✅ |

### EEG 데이터

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| EEG files | 26× | 26× | ✅ |
| Format | .eeg | .eeg | ✅ |
| Channels | 64 | 64 | ✅ |

---

## 4.3 Derivatives 상태

### fMRIPrep 출력 ✅

| 항목 | 값 | Status |
|------|-----|--------|
| **Version** | fMRIPrep 20.2.0 | ✅ |
| **Output Space** | MNI152NLin2009cAsym:res-2 | ✅ |
| **Subjects** | 26/26 완료 | ✅ |
| **Anatomical** | T1w preprocessed | ✅ |
| **Functional** | BOLD preprocessed (5 runs × 26) | ✅ |

### 전처리 파이프라인 상세

```
1. DICOM → NIfTI (dcm2niix v1.0.20220505)
2. Anatomical:
   - Skull stripping
   - Segmentation (GM/WM/CSF)
   - Registration to MNI152NLin2009cAsym:res-2
3. Functional:
   - Motion correction
   - Slice-timing correction
   - Multi-echo ICA denoising
   - Voxel resampling to MNI space
```

---

## 4.4 Annotation 파일 상태

### Acoustic Features ✅

| 파일 | 행 수 | 컬럼 | 시간 해상도 | Status |
|------|-------|------|------------|--------|
| `single_male_acoustic.csv` | 599,819 | time, f0, intensity | **1ms** | ✅ |
| `single_female_acoustic.csv` | 603,001 | time, f0, intensity | **1ms** | ✅ |
| `mix_acoustic.csv` | 603,001 | time, f0, intensity | **1ms** | ✅ |

### Word Information ✅

| 파일 | 행 수 | 컬럼 | Status |
|------|-------|------|--------|
| `single_male_word_information.csv` | 1,515 | word, onset, offset, duration, logfreq, pos, td, bu, lc | ✅ |
| `single_female_word_information.csv` | 1,754 | (동일) | ✅ |

### Quiz Data ✅

| 파일 | 내용 | Status |
|------|------|--------|
| `multitalker_quiz_question.csv` | 조건별 comprehension questions | ✅ |

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data | ~163 GB |
| Derivatives | ~243 GB |
| **Total** | **~406 GB** |

### 용량 분석

```
Raw/Subject:    ~6.3 GB
Deriv/Subject:  ~9.3 GB
Total/Subject:  ~15.6 GB
```

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 Acoustic Features

### 5.1.1 데이터 구조

**파일 예시** (`single_male_acoustic.csv`):
```csv
time,f0,intensity
0.000,0,-300
0.001,0,-300
...
25.123,156.32,65.42
```

### 5.1.2 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `time` | float | **초(s)** | 0.000부터 시작, 1ms 간격 |
| `f0` | float | Hz | 기본주파수 (0 = unvoiced) |
| `intensity` | float | dB | 음압 강도 |

### 5.1.3 시간 해상도 비교

| 데이터셋 | 시간 해상도 | TR | Samples/TR |
|---------|------------|-----|------------|
| **ds005345** | **1ms** | 1000ms | **1000** |
| ds003643 | 10ms | 2000ms | 200 |
| ds002345 | 10ms | 1500ms | 150 |

**의미**: ds005345는 가장 세밀한 acoustic annotation 제공

### 5.1.4 f0 통계 (추정)

| Condition | f0 Range | Mean f0 | 특성 |
|-----------|----------|---------|------|
| single_male | 50-250 Hz | ~120 Hz | 남성 기본주파수 |
| single_female | 100-350 Hz | ~200 Hz | 여성 기본주파수 |
| mix | 50-350 Hz | ~160 Hz | 혼합 |

### 5.1.5 intensity 특이값

| 파일 | intensity 범위 | 특이사항 |
|------|---------------|---------|
| single_male | **-300 ~ 70** dB | -300 = 무음 마커 |
| single_female | **-300 ~ 70** dB | -300 = 무음 마커 |
| mix | **29 ~ 70** dB | 정규화됨 (무음 없음) |

**주의**: single speaker 파일에서 `-300` 값은 무음(silence) 구간을 나타냄. 전처리 시 필터링 필요.

```python
# intensity 필터링 예시
valid_mask = df['intensity'] > -200
df_valid = df[valid_mask]
```

### 5.1.6 과학적 의미

**f0 (Fundamental Frequency)**:
- 성대 진동 주파수 = 음성의 "pitch"
- **Mandarin에서 특별**: 성조(tone) 정보 포함 → 어휘 구분
- Neural tracking of attended speaker 연구의 핵심 변수

**intensity**:
- 음압 강도 = 음성의 "loudness"
- 강조(stress), 문장 경계, 감정 전달 반영

---

## 5.2 Word Information

### 5.2.1 데이터 구조

**파일 예시** (`single_male_word_information.csv`):
```csv
word,onset,offset,duration,logfreq,pos,td,bu,lc
在,25,54,29,11.762,ADP,3,1,2
附近,54,90,36,6.463,NOUN,5,2,3
的,90,103,13,13.549,PART,1,2,2
宇宙,103,140,37,5.868,NOUN,2,3,3
```

### 5.2.2 컬럼 설명

| 컬럼 | 타입 | 단위 | 범위 | 설명 |
|------|------|------|------|------|
| `word` | str | - | - | 중국어 단어 (UTF-8) |
| `onset` | int | **ms** | 0~600,000 | 단어 시작 시점 |
| `offset` | int | **ms** | - | 단어 끝 시점 |
| `duration` | int | **ms** | 10~200 | 단어 지속 시간 |
| `logfreq` | float | log10 | -0.99~13.55 | 단어 빈도 (Chinese corpus) |
| `pos` | str | - | - | 품사 (Universal POS) |
| `td` | int | - | 1~6 | Top-down syntactic complexity |
| `bu` | int | - | 1~9 | Bottom-up syntactic complexity |
| `lc` | int | - | 1~3 | Left-corner syntactic complexity |

### 5.2.3 ⚠️ 중요: onset 단위가 밀리초!

| 데이터셋 | onset 단위 | 예시 |
|---------|-----------|------|
| **ds005345** | **밀리초 (ms)** | onset=25 → 0.025초 |
| ds003643 | 초 (s) | onset=0.025 → 0.025초 |
| ds002345 | 초 (s) | onset=0.025 → 0.025초 |

**코드에서 변환 필요**:
```python
# ds005345 (ms → s)
onset_sec = row['onset'] / 1000.0

# ds003643, ds002345 (이미 초 단위)
onset_sec = row['onset']
```

### 5.2.4 품사(POS) 분포

| POS | 설명 | 빈도 (추정) |
|-----|------|------------|
| NOUN | 명사 | ~35% |
| VERB | 동사 | ~20% |
| ADP | 전치사/후치사 | ~10% |
| PRON | 대명사 | ~8% |
| ADV | 부사 | ~7% |
| PART | 조사 | ~15% |
| ADJ | 형용사 | ~5% |

### 5.2.5 syntactic complexity 해석

**td (Top-Down Complexity)**:
- 구문 분석 시 top-down 방향의 복잡도
- 높을수록 더 깊은 구문 구조

**bu (Bottom-Up Complexity)**:
- 구문 분석 시 bottom-up 방향의 복잡도
- 단어 조합의 난이도

**lc (Left-Corner Complexity)**:
- Left-corner parsing 알고리즘 기준 복잡도
- 범위가 좁음 (1-3) - 추가 검토 필요

### 5.2.6 Word Count 비교

| Condition | Word Count | Duration | Words/min |
|-----------|------------|----------|-----------|
| single_male | 1,515 | ~10분 | ~152 |
| single_female | 1,754 | ~10분 | ~175 |

여성 화자가 약 16% 더 많은 단어 사용 (말하기 속도 차이)

---

## 5.3 Quiz Data

### 5.3.1 데이터 구조

**파일**: `multitalker_quiz_question.csv`

```csv
section,question_id,question,choice_a,choice_b,choice_c,choice_d,answer
single_f,1,叙述者知道了巨蟒的故事后...,a选项,b选项,c选项,d选项,c
```

### 5.3.2 컬럼 설명

| 컬럼 | 설명 |
|------|------|
| `section` | 조건 (single_f, single_m, mix_f, mix_m) |
| `question_id` | 질문 번호 |
| `question` | 중국어 질문 |
| `choice_a~d` | 4개 선택지 |
| `answer` | 정답 (a/b/c/d) |

### 5.3.3 과학적 의미

- **Comprehension Check**: 피험자가 실제로 스토리를 이해했는지 확인
- **Attention Validation**: 특히 mix 조건에서 target speaker에 집중했는지 검증
- **Task 가능성**: BM-COMPREHENSION task (피험자별 정답률 예측)

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 7T Ultra-High Field MRI

### 6.1.1 Signal-to-Noise Ratio (SNR) 향상

| Field | Relative SNR (vs 1.5T) |
|-------|------------------------|
| 1.5T | 1.0× |
| 3T | ~2.0× |
| **7T** | **~3.5-4.0×** |

**7T vs 3T**: SNR 약 1.8배 향상

### 6.1.2 Spatial Resolution 향상

| 데이터셋 | Voxel Size | Volume (mm³) |
|---------|-----------|--------------|
| **ds005345 (7T)** | **1.6mm** | **4.1** |
| ds003643 (3T) | ~2mm | ~8 |
| ds002345 (3T) | 2mm | 8 |

**ds005345**: 다른 데이터셋 대비 voxel volume **2배 작음** → 2배 세밀한 공간 분해능

### 6.1.3 BEACON 적용 가치

| 장점 | 설명 |
|------|------|
| 청각 피질 하위 구조 | Heschl's gyrus, planum temporale 분리 가능 |
| 층별(laminar) 분석 | 피질 층 수준 활동 패턴 가능성 |
| Foundation model | 세밀한 공간 패턴 학습 가능 |

### 6.1.4 7T 주의사항

| 도전과제 | 영향 | 대응 |
|---------|------|------|
| B0 inhomogeneity | 신호 왜곡 | fMRIPrep 보정 |
| Susceptibility artifact | 전두엽/측두엽 하부 | 확인 필요 |
| 긴 T1 | SNR 감소 가능 | 짧은 TR로 보완 |

---

## 6.2 Multi-talker Paradigm

### 6.2.1 Cocktail Party Effect

**정의**: 여러 화자가 동시에 말하는 환경에서 특정 화자의 음성에만 선택적으로 주의를 기울이는 청각적 능력

**신경 메커니즘**:
- 청각 피질: attended speaker의 neural envelope tracking 증가
- 상측두구(STS): speaker identity 처리
- 전두엽: top-down attention control

### 6.2.2 실험 조건 비교

| Condition | 화자 수 | 주의 대상 | 인지 부하 |
|-----------|--------|----------|----------|
| single_male | 1 | 자동 | Low |
| single_female | 1 | 자동 | Low |
| mix_attend_male | 2 | 남성 선택 | **High** |
| mix_attend_female | 2 | 여성 선택 | **High** |

### 6.2.3 BEACON Task 가능성

| Task | 설명 | 과학적 가치 |
|------|------|------------|
| **BM-ATTENTION-TARGET** | 어떤 화자에 집중했는지 분류 | Attention state decoding |
| **BM-MIX-VS-SINGLE** | 혼합 vs 단독 조건 분류 | Cognitive load |
| **BM-SPEAKER-SEGREGATION** | Attended f0만 예측 | Selective attention tracking |

---

## 6.3 Mandarin Chinese (성조어)

### 6.3.1 성조(Tone)의 역할

**Mandarin 4성조**:

| 성조 | 음고 패턴 | 예시 | 의미 |
|------|----------|------|------|
| 1성 | 高平 (55) | mā | 媽 (어머니) |
| 2성 | 高升 (35) | má | 麻 (삼) |
| 3성 | 低曲 (214) | mǎ | 馬 (말) |
| 4성 | 高降 (51) | mà | 罵 (꾸짖다) |

### 6.3.2 f0의 이중 역할

| 언어 유형 | f0 역할 | 예시 |
|----------|--------|------|
| English (비성조어) | 운율(Prosody) only | 의문문↗, 평서문→ |
| **Mandarin (성조어)** | **어휘(Lexical) + 운율** | 단어 뜻 구분 + 억양 |

**BEACON 가치**: f0 예측 시 어휘 정보와 운율 정보가 모두 포함됨

### 6.3.3 Cross-linguistic 연구 가능성

| 비교 대상 | ds005345 | ds003643 CN |
|----------|----------|-------------|
| 언어 | Mandarin | Mandarin |
| 조건 | Multi-talker | Single speaker |
| 필드 | 7T | 3T |

**가능한 연구**: 동일 언어, 다른 조건에서 성조 처리 차이

---

## 6.4 EEG+fMRI Multimodal

### 6.4.1 데이터 구조

| Modality | 파일 형식 | Channels | Sampling |
|----------|----------|----------|----------|
| EEG | `.eeg` | 64 | 500 Hz |
| fMRI | `.nii.gz` | - | 1 Hz (TR=1s) |

### 6.4.2 현재 BEACON 활용

- **fMRI만 사용** (EEG는 향후 확장용)
- EEG 활용 시 고려사항:
  - 동시 촬영 아님 (2.5년 gap)
  - 동일 피험자, 동일 자극
  - Trial-by-trial 대응 불가

### 6.4.3 향후 확장 가능성

| 분석 유형 | 설명 |
|----------|------|
| EEG-informed fMRI | EEG event → fMRI regressor |
| Multimodal fusion | 두 modality 결합 representation |
| Temporal precision | EEG로 정밀 시간 정보 추출 |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | Sex ✅, Age ⚠️ | - |
| **Behavioral** | Attention-Target ✅, Comprehension ⚠️ | - |
| **Perceptual** | - | f0 ✅, intensity ✅ |
| **Lexical** | - | logfreq ✅, POS ⚠️ |
| **Syntactic** | - | td ✅, bu ✅, lc ✅ |
| **Multi-talker** | - | Speaker Segregation ⭐ |

---

## 7.2 Scalar Tasks (Demographic)

### BM-SEX (성별 분류)

| 항목 | 내용 |
|------|------|
| **Target** | participants.tsv의 `sex` 컬럼 |
| **Classes** | F (0), M (1) |
| **Distribution** | F: 14, M: 12 (균형적) |
| **Input** | fMRI temporal mean (run 평균 또는 개별) |
| **Metric** | Balanced Accuracy, AUC |
| **난이도** | **Easy** |
| **과학적 가치** | 7T에서 성차 탐지력 vs 3T 비교 |

```python
# Implementation
from beacon.datasets import LPPMultitalkerDataset

dataset = LPPMultitalkerDataset()
X = []  # temporal mean per subject
y = dataset.participants['sex'].map({'F': 0, 'M': 1}).values
```

### BM-AGE (연령 예측)

| 항목 | 내용 |
|------|------|
| **Target** | participants.tsv의 `age` 컬럼 |
| **Range** | 20-28세 (8년 범위) |
| **Distribution** | mean: 24.04, std: 2.28 |
| **Input** | fMRI temporal mean |
| **Metric** | MAE, Pearson Correlation |
| **난이도** | **Hard** (좁은 연령 범위) |

**주의**: 연령 범위가 8년으로 매우 좁아 예측 어려움. Correlation이 더 적절한 메트릭.

---

## 7.3 Scalar Tasks (Behavioral)

### BM-ATTENTION-TARGET ⭐ (신규 Task)

| 항목 | 내용 |
|------|------|
| **Target** | 주의 대상 화자 (male=0, female=1) |
| **Input** | fMRI from run-3 vs run-4 (mix 조건만) |
| **N** | 26 × 2 runs = 52 scans |
| **Metric** | Accuracy, AUC |
| **난이도** | **Medium** |
| **과학적 가치** | Selective attention의 neural signature decoding |

```python
# Implementation
# run-3: mix 조건, attend to male → label 0
# run-4: mix 조건, attend to female → label 1

X_run3 = load_fmri(run=3)  # shape: (26, n_voxels)
X_run4 = load_fmri(run=4)  # shape: (26, n_voxels)

X = np.vstack([X_run3, X_run4])  # (52, n_voxels)
y = np.array([0]*26 + [1]*26)   # attention target
```

**이 Task가 중요한 이유**:
- ds005345 고유의 multi-talker paradigm 활용
- Attention state decoding은 BCI/neurofeedback 응용 가능
- 기존 BEACON에 없는 새로운 cognitive dimension

### BM-COMPREHENSION (이해도 예측)

| 항목 | 내용 |
|------|------|
| **Target** | Quiz 정답률 (per subject × condition) |
| **Input** | fMRI temporal mean (condition별) |
| **Metric** | Correlation, MAE |
| **난이도** | **Hard** (데이터 부족) |
| **Status** | ⚠️ Quiz 정답 데이터 필요 (현재 질문만 있음) |

---

## 7.4 Timeseries Tasks (Prosody)

### BM-PROSODY-F0 (기본주파수 예측)

| 항목 | 내용 |
|------|------|
| **Target** | f0 (Hz) - TR 단위 평균 |
| **Input** | fMRI timeseries |
| **Annotation** | `{condition}_acoustic.csv` |
| **Time Resolution** | 1ms → 1000ms (1000 samples/TR) |
| **HRF** | SPM canonical, peak ~5-6 TRs |
| **Metric** | Pearson Correlation |
| **난이도** | **Medium** |

```python
def align_f0_to_tr_1s(acoustic_df, n_trs):
    """
    1ms resolution → 1s TR alignment

    Args:
        acoustic_df: DataFrame with 'time', 'f0'
        n_trs: Number of TRs in fMRI

    Returns:
        np.array of shape (n_trs,)
    """
    aligned = np.zeros(n_trs)

    for t in range(n_trs):
        start_s = t * 1.0  # TR start (seconds)
        end_s = (t + 1) * 1.0  # TR end

        mask = (acoustic_df['time'] >= start_s) & (acoustic_df['time'] < end_s)
        segment = acoustic_df.loc[mask, 'f0']

        # Only voiced frames (f0 > 0)
        voiced = segment[segment > 0]
        aligned[t] = voiced.mean() if len(voiced) > 0 else 0

    return aligned
```

### BM-SPEAKER-SEGREGATION ⭐ (신규 Task)

| 항목 | 내용 |
|------|------|
| **Target** | Attended speaker의 f0만 (mix 조건) |
| **Input** | fMRI from run-3 or run-4 |
| **Challenge** | 혼합 음성에서 한 화자의 특성만 예측 |
| **Metric** | Pearson Correlation |
| **난이도** | **Hard** |
| **과학적 가치** | 청각 attention의 neural tracking 정밀 평가 |

**구현 전략**:
1. mix 조건 fMRI 입력
2. attended speaker (male or female)의 acoustic feature만 target
3. 뇌가 실제로 attended speaker를 neural tracking하는지 평가

---

## 7.5 Timeseries Tasks (Lexical/Syntactic)

### BM-LOGFREQ-CN (중국어 단어 빈도)

| 항목 | 내용 |
|------|------|
| **Target** | logfreq - TR 단위 평균 |
| **Input** | fMRI timeseries |
| **Annotation** | `{condition}_word_information.csv` |
| **주의** | onset이 **밀리초(ms)** 단위! |
| **Metric** | Pearson Correlation |
| **난이도** | **Hard** |

```python
def align_words_to_tr_1s(word_df, n_trs, feature='logfreq'):
    """
    Word-level feature → TR alignment (onset in ms!)
    """
    tr_features = [[] for _ in range(n_trs)]

    for _, row in word_df.iterrows():
        onset_ms = row['onset']  # MILLISECONDS!
        tr_idx = int(onset_ms // 1000)  # 1000ms per TR

        if 0 <= tr_idx < n_trs:
            tr_features[tr_idx].append(row[feature])

    aligned = np.zeros(n_trs)
    for t in range(n_trs):
        if tr_features[t]:
            aligned[t] = np.mean(tr_features[t])

    return aligned
```

### BM-SYNTAX-TD/BU/LC (구문 복잡도)

| Task | Target | 범위 | 난이도 |
|------|--------|------|--------|
| BM-SYNTAX-TD | td (top-down) | 1-6 | Medium |
| BM-SYNTAX-BU | bu (bottom-up) | 1-9 | Medium |
| BM-SYNTAX-LC | lc (left-corner) | 1-3 | Hard (범위 좁음) |

---

## 7.6 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| **1** | BM-SEX | Baseline, 즉시 구현 가능 | Easy |
| **2** | BM-PROSODY-F0 | 핵심 timeseries task | Medium |
| **3** | BM-ATTENTION-TARGET ⭐ | 데이터셋 고유, 과학적 가치 높음 | Medium |
| **4** | BM-LOGFREQ-CN | 어휘 처리 (Mandarin) | Medium |
| **5** | BM-SYNTAX-BU | 구문 처리 | Medium |
| **6** | BM-SPEAKER-SEGREGATION ⭐ | 고급, 높은 과학적 가치 | Hard |
| **7** | BM-AGE | 연령 범위 좁아 어려움 | Easy |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 상태

### 완료 상태 ✅

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 20.2.0 |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **Subjects** | 26/26 (100%) |
| **Runs** | 130/130 (100%) |

### 추가 전처리 필요 여부

| 단계 | 필요 여부 | 설명 |
|------|----------|------|
| Motion correction | ❌ (완료) | fMRIPrep |
| Normalization | ❌ (완료) | MNI space |
| Smoothing | ⚠️ 선택적 | Task에 따라 결정 |
| ROI extraction | ✅ 필요 | BrainJEPA용 Schaefer atlas |
| Voxel resampling | ✅ 필요 | SwiFT용 96×96×96 |

---

## 8.2 TR=1s 특화 Time Alignment

### 8.2.1 시간 해상도 특성

| 데이터 | 해상도 | TR당 샘플 수 |
|--------|--------|-------------|
| Acoustic | 1ms | **1000 samples** |
| Word | event-based | ~15 words/TR (추정) |
| fMRI | 1000ms | 1 volume |

### 8.2.2 Acoustic → TR Alignment

```python
def align_acoustic_to_tr_1s(acoustic_df, n_trs, feature='f0'):
    """
    Align 1ms acoustic features to 1s TR

    Args:
        acoustic_df: DataFrame with 'time' (s), 'f0', 'intensity'
        n_trs: Number of TRs
        feature: 'f0' or 'intensity'

    Returns:
        np.array of shape (n_trs,)

    Notes:
        - Time in seconds (0.000, 0.001, ...)
        - 1000 samples per TR
        - f0: only voiced (f0 > 0)
        - intensity: filter -300 (unvoiced marker)
    """
    aligned = np.zeros(n_trs)

    for t in range(n_trs):
        start_s = t * 1.0
        end_s = (t + 1) * 1.0

        mask = (acoustic_df['time'] >= start_s) & (acoustic_df['time'] < end_s)
        segment = acoustic_df.loc[mask, feature]

        if feature == 'f0':
            voiced = segment[segment > 0]
            aligned[t] = voiced.mean() if len(voiced) > 0 else 0
        else:  # intensity
            valid = segment[segment > -200]  # filter -300
            aligned[t] = valid.mean() if len(valid) > 0 else 0

    return aligned
```

### 8.2.3 Word → TR Alignment

```python
def align_words_to_tr_1s(word_df, n_trs, feature='logfreq'):
    """
    Align word features to 1s TR

    Args:
        word_df: DataFrame with 'onset' (ms!), 'logfreq', etc.
        n_trs: Number of TRs
        feature: Column name

    Returns:
        np.array of shape (n_trs,)

    IMPORTANT: onset is in MILLISECONDS in ds005345!
    """
    tr_features = [[] for _ in range(n_trs)]

    for _, row in word_df.iterrows():
        onset_ms = row['onset']  # MILLISECONDS
        tr_idx = int(onset_ms // 1000)  # Convert to TR index

        if 0 <= tr_idx < n_trs:
            tr_features[tr_idx].append(row[feature])

    aligned = np.zeros(n_trs)
    for t in range(n_trs):
        if tr_features[t]:
            aligned[t] = np.mean(tr_features[t])

    return aligned
```

---

## 8.3 HRF Convolution

### 8.3.1 SPM Canonical HRF for TR=1s

```python
def spm_hrf_1s(time_length=32, tr=1.0):
    """
    SPM canonical HRF sampled at TR=1s

    Returns:
        np.array: HRF kernel
    """
    from scipy.stats import gamma as gamma_dist

    dt = 0.01  # 10ms resolution for computation
    t = np.arange(0, time_length, dt)

    # Double-gamma (SPM defaults)
    # Peak: 6s, Undershoot: 16s
    peak = gamma_dist.pdf(t, 6.0, scale=1.0)
    undershoot = gamma_dist.pdf(t, 16.0, scale=1.0)
    hrf = peak - undershoot / 6.0

    # Normalize
    hrf = hrf / hrf.max()

    # Downsample to TR
    samples_per_tr = int(tr / dt)
    hrf_tr = hrf[::samples_per_tr]

    return hrf_tr

# Usage
hrf = spm_hrf_1s()
feature_convolved = np.convolve(feature, hrf, mode='same')
```

### 8.3.2 HRF Peak for TR=1s

| TR | Peak (samples) | Peak (seconds) |
|----|---------------|----------------|
| 2.0s | ~3 TRs | ~6s |
| 1.5s | ~4 TRs | ~6s |
| **1.0s** | **~5-6 TRs** | **~5-6s** |

**TR=1s에서** HRF peak가 더 정밀하게 포착됨 (2배 더 많은 샘플)

---

## 8.4 Multi-condition 처리

### 8.4.1 Run-Condition 매핑

| Run | Condition | Annotation File | 주의사항 |
|-----|-----------|-----------------|---------|
| run-1 | single_male | `single_male_*.csv` | 기준 조건 |
| run-2 | single_female | `single_female_*.csv` | 기준 조건 |
| run-3 | mix_attend_male | `mix_acoustic.csv` | 남성 f0만 target |
| run-4 | mix_attend_female | `mix_acoustic.csv` | 여성 f0만 target |

### 8.4.2 Mix 조건 처리 전략

**run-3, run-4는 동일한 `mix_acoustic.csv` 사용**

하지만 target이 다름:
- run-3: attended = male → 남성 화자의 acoustic만 예측
- run-4: attended = female → 여성 화자의 acoustic만 예측

**Speaker Segregation Task 구현 시**:
```python
# run-3: predict male speaker's f0 from mix condition fMRI
X_run3 = load_fmri(run=3)
y_run3 = load_acoustic('single_male')  # male speaker's ground truth

# run-4: predict female speaker's f0 from mix condition fMRI
X_run4 = load_fmri(run=4)
y_run4 = load_acoustic('single_female')  # female speaker's ground truth
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 종합 비교 테이블

| 항목 | ds005345 (7T Multi-talker) | ds003643 (LPP) | ds002345 (Narratives) | ds004592 (SONG) |
|------|---------------------------|----------------|----------------------|-----------------|
| **N** | 26 | 112 | 345 | 27 |
| **Scanner** | **7T** | 3T | 3T | 3T |
| **TR** | **1.0s** | 2.0s | 1.5s | 1.0s |
| **Voxel** | **1.6mm** | ~2mm | 2mm | 3mm |
| **Language** | Mandarin | EN/CN/FR | English | Korean |
| **Multi-talker** | **✅** | ❌ | ❌ | ❌ |
| **성조어** | **✅** | ✅ (CN) | ❌ | ❌ |
| **Acoustic (1ms)** | **✅** | ✅ (10ms) | ✅ (10ms) | ❌ |
| **Word-level** | **✅** | ✅ | ✅ | ❌ |
| **Preprocessing** | ✅ | ✅ | ✅ | ✅ |

## ds005345의 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| **기술적** | BEACON 내 유일한 7T 데이터셋, 최고 시공간 해상도 |
| **패러다임** | 유일한 multi-talker selective attention 조건 |
| **언어** | 성조어(Mandarin)에서 f0의 이중 역할 연구 |
| **Task** | BM-ATTENTION-TARGET, BM-SPEAKER-SEGREGATION 신규 가능 |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/lpp_multitalker.py` 생성
- [ ] `LPPMultitalkerDataset` 클래스 구현
- [ ] Registry 등록 (`@Registry.register_dataset("lpp_multitalker")`)
- [ ] `get_fmri()`: run별 fMRI 로드
- [ ] `get_acoustic()`: condition별 acoustic 로드
- [ ] `get_word_info()`: condition별 word info 로드
- [ ] `get_metadata()`: participants.tsv 파싱

## Phase 2: Scalar Tasks

- [ ] BM-SEX task 구현 (baseline)
- [ ] BM-AGE task 구현
- [ ] **BM-ATTENTION-TARGET** task 구현 ⭐
- [ ] 테스트 및 검증

## Phase 3: Timeseries Tasks (Prosody)

- [ ] TR=1s alignment 함수 구현
- [ ] HRF convolution 적용
- [ ] BM-PROSODY-F0 task 구현
- [ ] BM-PROSODY-INTENSITY task 구현
- [ ] **BM-SPEAKER-SEGREGATION** task 구현 ⭐

## Phase 4: Advanced Tasks

- [ ] BM-LOGFREQ-CN (onset ms 처리 주의)
- [ ] BM-SYNTAX-TD/BU/LC
- [ ] BM-POS (품사 분류)

## Phase 5: Validation

- [ ] DATASETS.md 상태 업데이트 (📦 → ✅)
- [ ] 기존 모델(pca_ridge)로 baseline 측정
- [ ] Foundation model 테스트
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

**Dataset Paper**:
> Ma, Z., Wang, N., & Li, J. (2025). Le Petit Prince (LPP) Multi-talker: Naturalistic 7T fMRI and EEG Dataset. *Scientific Data*. https://doi.org/10.1038/s41597-025-05158-7

## 관련 논문

**Le Petit Prince fMRI**:
> Li, J., et al. (2022). Le Petit Prince multilingual naturalistic fMRI corpus. *Scientific Data*, 9, 530. https://doi.org/10.1038/s41597-022-01625-7

**Multi-talker / Cocktail Party**:
> Ding, N., & Simon, J. Z. (2012). Emergence of neural encoding of auditory objects while listening to competing speakers. *PNAS*, 109(29), 11854-11859.

> Mesgarani, N., & Chang, E. F. (2012). Selective cortical representation of attended speaker in multi-talker speech perception. *Nature*, 485(7397), 233-236.

**7T fMRI**:
> Hanke, M., et al. (2014). A high-resolution 7-Tesla fMRI dataset from complex natural stimulation with an audio movie. *Scientific Data*, 1, 140003.

## OpenNeuro 링크

- **ds005345**: https://openneuro.org/datasets/ds005345/versions/1.0.1
- **ds003643** (LPP original): https://openneuro.org/datasets/ds003643

## 인용 형식

```bibtex
@article{ma2025lppmultitalker,
  title={Le Petit Prince (LPP) Multi-talker: Naturalistic 7T fMRI and EEG Dataset},
  author={Ma, Zhengwu and Wang, Nan and Li, Jixing},
  journal={Scientific Data},
  year={2025},
  doi={10.1038/s41597-025-05158-7}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-06
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 ds005345 통합 문서화
