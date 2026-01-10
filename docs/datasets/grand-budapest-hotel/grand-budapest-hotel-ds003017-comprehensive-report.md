# Grand Budapest Hotel (ds003017) Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-07
> **Dataset ID**: ds003017
> **DOI**: [doi:10.18112/openneuro.ds003017.v1.0.3](https://doi.org/10.18112/openneuro.ds003017)
> **목적**: BEACON 벤치마크용 통합 문서 (Dataset Report + EDA + Preprocessing)

---

## 목차

- [Part I: Quick Reference (빠른 참조)](#part-i-quick-reference-빠른-참조)
- [Part II: Dataset Description (데이터셋 상세)](#part-ii-dataset-description-데이터셋-상세)
- [Part III: Participant Analysis (피험자 분석)](#part-iii-participant-analysis-피험자-분석)
- [Part IV: Data Availability Check (데이터 가용성)](#part-iv-data-availability-check-데이터-가용성)
- [Part V: Annotation Deep Dive (Annotation 상세 분석)](#part-v-annotation-deep-dive-annotation-상세-분석)
- [Part VI: Unique Aspects Analysis (고유 특성 분석)](#part-vi-unique-aspects-analysis-고유-특성-분석)
- [Part VII: BEACON Task Proposals (BEACON Task 제안)](#part-vii-beacon-task-proposals-beacon-task-제안)
- [Part VIII: Preprocessing Methodology (전처리 방법론)](#part-viii-preprocessing-methodology-전처리-방법론)
- [Part IX: Comparison with Other Datasets (타 데이터셋 비교)](#part-ix-comparison-with-other-datasets-타-데이터셋-비교)
- [Part X: Implementation Checklist (구현 체크리스트)](#part-x-implementation-checklist-구현-체크리스트)
- [Part XI: References and Resources (참고 자료)](#part-xi-references-and-resources-참고-자료)

---

# Part I: Quick Reference (빠른 참조)

## 1.1 Dataset Overview Card

| 항목 | 값 |
|------|-----|
| **Dataset Name** | An fMRI dataset in response to "The Grand Budapest Hotel", a socially-rich, naturalistic movie |
| **Colloquial Name** | Grand Budapest Hotel / Budapest fMRI |
| **OpenNeuro ID** | [ds003017](https://openneuro.org/datasets/ds003017) |
| **DOI** | [10.18112/openneuro.ds003017.v1.0.3](https://doi.org/10.18112/openneuro.ds003017) |
| **License** | CC0 (Public Domain) |
| **N (Subjects)** | 25명 |
| **Age Range** | 22-31세 (mean: 27.52 ± 2.34) |
| **Sex** | Female 13명 (52%), Male 12명 (48%) |
| **Language** | English (movie in English) |
| **Scanner** | 3T Siemens Prisma, 32-channel head coil |
| **TR** | 1000ms (1.0s) |
| **TE** | 33ms |
| **Flip Angle** | 59° |
| **Voxel Size** | 2.5mm isotropic |
| **Slices** | 52 axial (full brain coverage) |
| **Multiband Factor** | 4 |
| **Runs** | 5 movie runs |
| **Duration** | ~51 min total (9-13 min per run) |
| **Preprocessing** | 📦 Raw (fMRIPrep needed) |
| **Storage** | ~27 GB |
| **BIDS Version** | 1.3.0 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds003017/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds003017/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds003017/sub-*/anat/` |
| **Fieldmaps** | `/storage/connectome/kimbo/ds003017/sub-*/fmap/` |
| **Derivatives** | ❌ 없음 (fMRIPrep 필요) |
| **Annotation** | ❌ 없음 (외부 생성 필요) |

### 파일 구조

```
/storage/connectome/kimbo/ds003017/
├── sub-sid000005/ ~ sub-sid000560/   # 25 subjects
│   ├── anat/
│   │   └── *_T1w.nii.gz              # 1 per subject
│   ├── fmap/
│   │   ├── *_magnitude1.nii.gz       # Dual-echo fieldmap
│   │   ├── *_magnitude2.nii.gz
│   │   └── *_phasediff.nii.gz
│   └── func/
│       ├── *_run-01_bold.nii.gz      # 5 runs per subject
│       ├── *_run-01_bold.json
│       ├── *_run-01_events.tsv
│       └── ...
├── code/                              # BIDS utility scripts
├── dataset_description.json
├── participants.tsv
├── participants.json
├── task-movie_bold.json               # Task-level parameters
└── README
```

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | 이 데이터셋 | 다른 데이터셋 |
|------|------------|--------------|
| **자극** | Wes Anderson 영화 (사회적 상호작용 풍부) | 오디오 스토리 (LPP, Narratives) |
| **TR** | 1.0s (빠른 샘플링) | 1.5-2.0s |
| **Multiband** | 4× | 2× (일반적) |
| **Face processing** | 영화 내 다수 얼굴/표정 클로즈업 | 청각 자극 중심 |
| **Social cognition** | 복잡한 사회적 상호작용 | 1인칭 내러티브 |
| **Fieldmaps** | ✅ 제공 (SDC 가능) | 일부만 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

이 데이터셋은 **사회적 인지(social cognition)와 얼굴 처리(face processing)**를 연구하기 위해 설계되었습니다. Wes Anderson의 "The Grand Budapest Hotel"은 대규모 출연진과 복잡한 사회적 상호작용을 특징으로 하며, 캐릭터의 얼굴과 표정이 내러티브 이해에 핵심적입니다.

### 영화 선택 이유

1. **풍부한 사회적 내용**: 복잡한 캐릭터 관계, 음모, 유머
2. **얼굴 강조**: 많은 클로즈업 샷, 표정이 스토리 전달에 핵심
3. **시각적 스타일**: Wes Anderson 특유의 대칭적 구도, 색채
4. **복잡한 내러티브**: 프레임 스토리 (story within a story) 구조

**BEACON 활용 가치**:
- **Social Brain 연구**: ToM, 얼굴 인식, 의도 추론 관련 뇌 영역 연구
- **Visual Narrative**: 시각적 영화 자극을 사용한 naturalistic 연구
- **빠른 TR**: 1.0s TR로 시간적 해상도가 높음
- **Sex/Age Prediction**: 균형 잡힌 성별 비율로 demographic task 적합

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Matteo Visconti di Oleggio Castello | Dartmouth College |
| **공동저자** | Vassiki Chauhan | Dartmouth College |
| **공동저자** | Guo Jiahui | Dartmouth College |
| **교신저자** | M. Ida Gobbini | University of Bologna / Dartmouth College |

### 연구 지원

- NSF grant #1835200

### 윤리 승인

- 모든 피험자가 서면 동의서 제출
- Dartmouth College IRB 승인

---

## 2.3 실험 설계

### Behavioral Session (~46분)

fMRI 전에 별도 behavioral session 진행:
- 같은 영화 앞부분(Part 1-3) 시청
- 스캐너 밖에서 진행

### fMRI Session

| Run | Part | 대략적 Duration | TRs |
|-----|------|----------------|-----|
| run-01 | Part 4 | ~9.6 min | ~577 |
| run-02 | Part 5 | ~7.8 min | ~467 |
| run-03 | Part 6 | ~8.4 min | ~502 |
| run-04 | Part 7 | ~9.7 min | ~583 |
| run-05 | Part 8 | ~15.1 min | ~910 |
| **Total** | Parts 4-8 | **~51 min** | ~3,039 |

### 실험 절차

```
1. Behavioral session (~46 min)
   - Movie Parts 1-3 시청 (스캐너 밖)

2. MRI session
   a. High-resolution T1w (5 min 21 s)
   b. Fieldmap acquisition
   c. Movie Part 4 (run-01)
   d. Movie Part 5 (run-02)
   e. Movie Part 6 (run-03)
   f. Movie Part 7 (run-04)
   g. Movie Part 8 (run-05)
```

### Run 간 10초 Overlap

**중요**: Run 2-5의 처음 10초는 이전 run의 마지막 10초와 겹칩니다.
- `events.tsv`에 `overlap_with_previous_run` trial_type으로 표시
- 분석 시 이 부분 제외 또는 별도 처리 필요

---

## 2.4 자극 정보

| 항목 | 내용 |
|------|------|
| **영화** | The Grand Budapest Hotel (2014, Wes Anderson) |
| **언어** | 영어 |
| **장르** | Comedy-drama |
| **시청 부분** | 영화 후반부 (약 51분) |
| **제시 방법** | MR-compatible LCD display + MR-compatible headphones |
| **저작권** | 영화 자체는 공유 불가, 전처리 스크립트만 제공 |

### 영화 특징

- **대규모 출연진**: Ralph Fiennes, Saoirse Ronan, Jude Law, Willem Dafoe 등
- **프레임 내러티브**: 1985년 → 1968년 → 1932년 (시간 층위)
- **시각적 스타일**: 4:3 비율 전환, 파스텔 색상, 대칭 구도
- **사회적 복잡성**: 충성, 배신, 로맨스, 범죄 등 다층적 관계

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Magnetom Prisma 3T |
| **Coil** | 32-channel phased-array head coil |
| **Institution** | Dartmouth Brain Imaging Center (DBIC) |
| **Software** | syngo MR E11 |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Gradient-echo EPI (SMS-EPI) |
| **TR** | 1000ms |
| **TE** | 33ms |
| **Flip Angle** | 59° |
| **Voxel Size** | 2.5 × 2.5 × 2.5 mm |
| **Matrix** | 96 × 96 |
| **FOV** | 240 × 240 mm |
| **Slices** | 52 axial (no gap) |
| **Multiband Factor** | 4 (blipped CAIPIRINHA) |
| **PhaseEncodingDirection** | j- (PA) |
| **Bandwidth** | 2365 Hz/pixel |
| **Total Readout Time** | 52.25ms |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | High-resolution single-shot MPRAGE |
| **Voxel Size** | 0.9375 × 0.9375 × 0.9 mm |
| **Slices** | 192 sagittal |
| **Acquisition Time** | 5 min 21 s |

### Fieldmap

| 파라미터 | 값 |
|---------|-----|
| **Type** | Dual-echo GRE |
| **Files** | magnitude1, magnitude2, phasediff |
| **Purpose** | B0 field inhomogeneity correction (SDC) |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 25명 |
| **성별** | Female 13명 (52%), Male 12명 (48%) |
| **연령** | 22-31세 (mean: 27.52, std: ~2.34) |
| **손잡이** | 기록 없음 |
| **Headcase** | 21명 Yes, 4명 No |

### 개별 피험자 정보

| Subject ID | Age | Sex | Headcase |
|------------|-----|-----|----------|
| sub-sid000005 | 29 | M | Yes |
| sub-sid000007 | 25 | M | Yes |
| sub-sid000009 | 28 | M | Yes |
| sub-sid000010 | 29 | M | Yes |
| sub-sid000013 | 26 | F | Yes |
| sub-sid000020 | 28 | F | Yes |
| sub-sid000021 | 31 | M | Yes |
| sub-sid000024 | 31 | M | Yes |
| sub-sid000025 | 29 | M | No |
| sub-sid000029 | 25 | F | Yes |
| sub-sid000030 | 29 | F | No |
| sub-sid000034 | 25 | F | Yes |
| sub-sid000050 | 27 | F | No |
| sub-sid000052 | 24 | F | Yes |
| sub-sid000055 | 30 | M | No |
| sub-sid000114 | 28 | F | Yes |
| sub-sid000120 | 25 | F | Yes |
| sub-sid000134 | 29 | F | Yes |
| sub-sid000142 | 26 | F | Yes |
| sub-sid000278 | 29 | M | Yes |
| sub-sid000416 | 28 | M | Yes |
| sub-sid000499 | 29 | M | Yes |
| sub-sid000522 | 27 | F | Yes |
| sub-sid000535 | 22 | M | Yes |
| sub-sid000560 | 29 | F | Yes |

---

## 3.2 성별 분포 분석

```
Female (F): 13명 (52%)  █████████████████████████
Male (M):   12명 (48%)  ████████████████████████
──────────────────────────────────────────────────
Ratio:      1.08:1 (매우 균형)
```

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | ✅ 우수 (거의 1:1) |
| N | ⚠️ 보통 (25명) |
| 권장 | ✅ 사용 가능 - Sherlock(16명)보다 좋음 |

**결론**: Sex classification task에 적합. 균형 잡힌 성별 분포로 balanced accuracy 유효.

---

## 3.3 연령 분포 분석

```
Min:  22세  │█
Max:  31세  │████████████████████████████████
Mean: 27.52세
Std:  ~2.34세
Range: 9년

Distribution:
22-24세: 2명 (8%)    ████░░░░░░░░░░░░░░░░░░░░░
25-27세: 9명 (36%)   ██████████████████░░░░░░░
28-30세: 12명 (48%)  ████████████████████████░
31+세:   2명 (8%)    ████░░░░░░░░░░░░░░░░░░░░░
```

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | ⚠️ 좁음 (9년 span) |
| 분포 | ⚠️ 젊은 성인 집중 (22-31세) |
| N | ⚠️ 보통 (25명) |
| 권장 | ⚠️ 제한적 사용 가능 |

**결론**: Age regression task 가능하지만 좁은 연령 범위로 난이도가 높음. MAE 기대치가 낮을 것.

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds003017/
├── sub-sid000005/ ~ sub-sid000560/   # 25 subjects
│   ├── anat/
│   │   └── *_T1w.nii.gz              # 1 per subject
│   ├── fmap/
│   │   ├── *_magnitude1.nii.gz
│   │   ├── *_magnitude2.nii.gz
│   │   └── *_phasediff.nii.gz
│   └── func/
│       └── *_run-{01..05}_bold.nii.gz
├── code/
├── dataset_description.json
├── participants.tsv
└── task-movie_bold.json
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | 25 | 25 | ✅ |
| T1w per subject | 1 | 1 | ✅ |
| BOLD runs per subject | 5 | 5 | ✅ |
| **Total BOLD files** | 125 | 125 | ✅ |
| Fieldmaps per subject | 3 | 3 | ✅ |
| Events files | 125 | 125 | ✅ |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | ❌ 없음 | ❌ |
| **Output Space** | N/A | ❌ |
| **Subjects** | 0/25 완료 | ❌ |

### fMRIPrep 필요

이 데이터셋은 **raw BIDS 형태**로만 제공됩니다. fMRIPrep 전처리가 필요합니다.

원 논문에서는 fMRIPrep 20.1.1로 전처리했으나 derivatives는 공개되지 않았습니다.

---

## 4.4 Quality Metrics (원 논문 기준)

원 논문에서 보고된 품질 지표:

| Metric | Value |
|--------|-------|
| **tSNR (mean)** | 74.42 ± 3.91 |
| **Median FD** | 0.09 mm |
| **Motion outliers** | 2.72% (median) |
| **Subjects < 5% outliers** | 20/25 |

---

## 4.5 Annotation 파일 상태

| 파일 | 상태 | 설명 |
|------|------|------|
| `events.tsv` | ✅ 있음 | 간단한 movie onset/duration만 |
| Scene boundaries | ❌ 없음 | 외부 생성 필요 |
| Face timestamps | ❌ 없음 | 외부 생성 필요 |
| Emotion ratings | ❌ 없음 | 외부 생성 필요 |

### events.tsv 구조

```tsv
onset	duration	trial_type
10.0	577.0	movie
```

Run 2-5에는 `overlap_with_previous_run` trial_type 추가:
```tsv
onset	duration	trial_type
10.0	10.0	overlap_with_previous_run
20.0	467.0	movie
```

**한계**: Movie viewing task라 자극 자체의 annotation이 필요하지만 저작권 문제로 미제공.

---

## 4.6 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data | ~27 GB |
| Derivatives | 0 GB (미생성) |
| **Total** | **~27 GB** |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 현재 상태

이 데이터셋은 **annotation이 매우 제한적**입니다.

### 제공되는 정보

1. **events.tsv**: Movie onset/duration만 (TR 단위 알림)
2. **participants.tsv**: Age, Sex, Headcase 정보

### 제공되지 않는 정보

1. Scene boundaries
2. Face appearance timestamps
3. Emotional content ratings
4. Character identification
5. Dialogue transcripts
6. Eye gaze data

## 5.2 외부 Annotation 가능성

### Option 1: Scene Segmentation (수동)

영화를 직접 보고 scene boundary 수동 annotation 생성 가능.

### Option 2: Face Detection (자동)

영화에서 face detection 알고리즘으로 face onset/offset 자동 추출.

```python
# 예시: OpenCV + face detection
import cv2
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
# 각 프레임에서 얼굴 검출
```

### Option 3: Emotion Ratings (외부 수집)

별도 피험자들에게 영화를 보여주며 continuous arousal/valence rating 수집.

### 저작권 문제

**중요**: 영화 자체는 저작권으로 인해 공유 불가. 연구자가 직접 영화를 구매하여 분석해야 함.

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 Social Cognition 특화

### 설명

"The Grand Budapest Hotel"은 사회적 상호작용이 극도로 풍부한 영화입니다:

- **다수의 캐릭터**: 20+ 주요 인물
- **복잡한 관계**: 충성, 배신, 로맨스, 범죄
- **얼굴 표정**: 감정 표현이 스토리 전달에 핵심
- **유머**: 사회적 아이러니, 타이밍 의존적 코미디

### BEACON 가치

- **Face Processing**: FFA, OFA, STS 등 얼굴 처리 영역 연구
- **Theory of Mind**: TPJ, mPFC 등 사회 인지 영역 연구
- **Character Network**: 인물 간 관계 파악 관련 뇌 표상

---

## 6.2 빠른 TR (1.0s)

### 설명

| 데이터셋 | TR |
|----------|-----|
| **Grand Budapest Hotel** | **1.0s** |
| Mr. Bean | 1.0s |
| SONG | 1.0s |
| Narratives | 1.5s |
| Le Petit Prince | 2.0s |
| Sherlock | 1.5s |

### BEACON 가치

- **높은 시간 해상도**: 빠른 인지 과정 포착 가능
- **HRF 디컨볼루션**: 더 정확한 neural timing 추정
- **State dynamics**: HMM 등 동적 분석에 유리

---

## 6.3 High-quality Fieldmaps

### 설명

모든 피험자에게 dual-echo GRE fieldmap이 제공됩니다:
- `magnitude1.nii.gz`
- `magnitude2.nii.gz`
- `phasediff.nii.gz`

### BEACON 가치

- **정확한 SDC**: Fieldmap 기반 distortion correction 가능
- **향상된 coregistration**: T1w-EPI 정합 개선
- **재현성**: Syn-SDC 대비 더 정확한 방법

---

## 6.4 영화 시각적 스타일

### 설명

Wes Anderson 영화의 독특한 시각적 특성:
- **대칭 구도**: 시선 고정점 예측 가능
- **화면비 전환**: 4:3 ↔ 2.35:1 (시간대별)
- **파스텔 색상**: 독특한 색채 팔레트
- **정적인 카메라**: 컷 대비 카메라 이동 적음

### BEACON 가치

- **Visual attention**: 대칭 구도로 시선 패턴 연구 용이
- **Aesthetic processing**: 시각적 스타일에 대한 뇌 반응

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ✅, BM-AGE ⚠️ | - |
| **Social** | - | BM-FACE-ONSET* |
| **Perceptual** | - | BM-SCENE* |
| **Affective** | - | BM-AROUSAL* |

*: 외부 annotation 필요

---

## 7.2 즉시 가능한 Tasks

### BM-SEX: Sex Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (M/F) |
| **Input** | fMRI temporal mean |
| **Metric** | Balanced Accuracy, AUC |
| **난이도** | Easy |
| **과학적 가치** | 성차 기반 뇌 표상 검증 |
| **Status** | ✅ 즉시 가능 |

```python
# participants.tsv에서 sex 정보 직접 사용
labels = {'M': 0, 'F': 1}
```

### BM-AGE: Age Regression

| 항목 | 내용 |
|------|------|
| **Target** | Continuous age (22-31세) |
| **Input** | fMRI temporal mean |
| **Metric** | MAE, Pearson r |
| **난이도** | Hard (좁은 연령 범위) |
| **과학적 가치** | 좁은 범위 내 뇌 노화 예측 |
| **Status** | ⚠️ 가능하지만 제한적 |

---

## 7.3 Annotation 필요 Tasks

### BM-FACE-ONSET: Face Appearance Detection

| 항목 | 내용 |
|------|------|
| **Target** | Face onset timestamps |
| **Input** | fMRI timeseries |
| **Metric** | Correlation, F1 |
| **난이도** | Medium |
| **과학적 가치** | FFA 등 얼굴 영역 반응 |
| **Annotation 필요** | Face detection from movie |

### BM-SCENE-BOUNDARY: Scene Segmentation

| 항목 | 내용 |
|------|------|
| **Target** | Scene boundaries |
| **Input** | fMRI timeseries |
| **Metric** | F1, IoU |
| **난이도** | Medium |
| **과학적 가치** | Event segmentation 연구 |
| **Annotation 필요** | Manual scene annotation |

---

## 7.4 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-SEX** | 즉시 가능, 균형 잡힌 데이터 | Easy |
| 2 | **BM-AGE** | 즉시 가능, 제한적 유용성 | Medium |
| 3 | BM-FACE-ONSET | 고유 가치, annotation 필요 | Hard |
| 4 | BM-SCENE-BOUNDARY | Sherlock과 비교 가능 | Hard |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 상태

| 항목 | 값 |
|------|-----|
| **Pipeline** | 필요 |
| **Output Space** | MNI152NLin2009cAsym:res-2 (권장) |
| **Status** | 📦 미완료 |

---

## 8.2 권장 fMRIPrep 설정

### 스크립트

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_budapest
#SBATCH --nodes=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=48:00:00
#SBATCH --partition=node2

BIDS_DIR="/storage/connectome/kimbo/ds003017"
OUTPUT_DIR="/storage/connectome/kimbo/ds003017/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_budapest"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"

singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW_DIR}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --fs-no-reconall \
    --nprocs 16 \
    --omp-nthreads 8 \
    --mem-mb 60000 \
    -w /work \
    --skip_bids_validation
```

### SDC 설정

- **Fieldmap 사용**: 이 데이터셋은 fieldmap이 있으므로 자동으로 사용됨
- `--use-syn-sdc` 불필요

### 예상 시간

- 25 subjects × ~2h/subject = ~50h
- Array job 추천: 4 nodes × 6-7 subjects

---

## 8.3 Time Alignment

### TR 특성

| 데이터 | 해상도 |
|--------|--------|
| fMRI | 1000ms (1s) per volume |
| Movie | 24 fps (41.67ms per frame) |

### Run Overlap 처리

Run 2-5의 처음 10 TRs (10초)는 이전 run과 겹침:
- **옵션 1**: 제외 (보수적)
- **옵션 2**: 연속으로 concatenate (주의 필요)

```python
def handle_overlap(run_data, run_idx):
    """Handle 10s overlap between runs."""
    if run_idx > 1:
        # Remove first 10 TRs (overlap)
        return run_data[10:]
    return run_data
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

| 항목 | **Grand Budapest** | **Sherlock** | **Mr. Bean** | **SONG** |
|------|-------------------|--------------|--------------|----------|
| **N** | 25 | 16 | 53 | 27 |
| **Stimulus** | Movie (visual) | Movie (visual) | Movie (visual) | Mixed |
| **TR** | **1.0s** | 1.5s | **1.0s** | **1.0s** |
| **Duration** | ~51 min | ~50 min | 10 min | ~100 min |
| **Sex info** | ✅ (13F/12M) | ❌ | ✅ | ✅ |
| **Age info** | ✅ (22-31) | ❌ | ✅ | ✅ |
| **Preprocessing** | 📦 Needed | ✅ Ready | ✅ Ready | ✅ Ready |
| **Annotation** | Minimal | Rich | Rich | Rich |
| **Unique** | Social/Face | Memory | Scrambled | Engagement |

### 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| **Social Cognition** | 복잡한 사회적 상호작용 영화 |
| **Face Processing** | 다수 인물의 얼굴/표정 클로즈업 |
| **Visual Style** | Wes Anderson 특유의 시각적 스타일 |
| **Fast TR** | 1.0s로 높은 시간 해상도 |
| **Fieldmaps** | SDC를 위한 고품질 fieldmap |

### BEACON 내 포지셔닝

```
           Visual Movie ←──────────────────────→ Audio Story
                │                                    │
        Grand Budapest                         Le Petit Prince
         Sherlock                              Narratives
         Mr. Bean                              UT Austin NL
                │                                    │
        Social/Memory focus                  Language/Semantic focus
```

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Preprocessing

- [ ] fMRIPrep 스크립트 작성 (`scripts/fmriprep/singularity_budapest_node2.sh`)
- [ ] SLURM array job 설정 (25 subjects)
- [ ] fMRIPrep 실행 (예상 ~50h)
- [ ] QC 확인 (tSNR, FD, motion outliers)
- [ ] Run overlap 처리 결정

## Phase 2: Dataset Class 구현

- [ ] `beacon/datasets/budapest.py` 생성
- [ ] `BudapestDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("budapest")`
- [ ] `load_fmri()`: fMRIPrep derivatives 로딩
- [ ] `get_subjects()`: 25 subjects 반환
- [ ] `get_runs()`: 5 runs 반환

## Phase 3: Scalar Tasks

- [ ] BM-SEX task 구현 및 테스트
- [ ] BM-AGE task 구현 및 테스트

## Phase 4: Annotation 생성 (Optional)

- [ ] Face detection annotation 생성
- [ ] Scene boundary annotation 생성
- [ ] Timeseries tasks 구현

## Phase 5: Documentation

- [ ] DATASETS.md 상태 업데이트 (📦 → ✅)
- [ ] TASKS.md에 Budapest 관련 내용 추가
- [ ] Baseline 측정 결과 기록

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Visconti di Oleggio Castello, M., Chauhan, V., Jiahui, G., & Gobbini, M. I. (2020). An fMRI dataset in response to "The Grand Budapest Hotel", a socially-rich, naturalistic movie. *Scientific Data*, 7, 383. [https://doi.org/10.1038/s41597-020-00735-4](https://doi.org/10.1038/s41597-020-00735-4)

## 관련 논문

> Hasson, U., Nir, Y., Levy, I., Fuhrmann, G., & Malach, R. (2004). Intersubject synchronization of cortical activity during natural vision. *Science*, 303(5664), 1634-1640.

> Gobbini, M. I., & Haxby, J. V. (2007). Neural systems for recognition of familiar faces. *Neuropsychologia*, 45(1), 32-41.

## OpenNeuro 링크

- **ds003017**: [https://openneuro.org/datasets/ds003017](https://openneuro.org/datasets/ds003017)

## GitHub 코드

- **QA and analysis scripts**: [https://github.com/mvdoc/budapest-fmri-data](https://github.com/mvdoc/budapest-fmri-data)

## 인용 형식

```bibtex
@article{visconti2020fmri,
  title={An fMRI dataset in response to "The Grand Budapest Hotel", a socially-rich, naturalistic movie},
  author={Visconti di Oleggio Castello, Matteo and Chauhan, Vassiki and Jiahui, Guo and Gobbini, M Ida},
  journal={Scientific Data},
  volume={7},
  number={1},
  pages={383},
  year={2020},
  publisher={Nature Publishing Group},
  doi={10.1038/s41597-020-00735-4}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-07
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 ds003017 통합 문서화
