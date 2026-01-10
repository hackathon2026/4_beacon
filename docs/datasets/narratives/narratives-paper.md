# Narratives: fMRI data for evaluating models of naturalistic language comprehension

> Nastase, S.A., Liu, YF., Hillman, H. et al. (2021)
> Scientific Data, Nature
> https://www.nature.com/articles/s41597-021-01033-3

---

## 기본 정보

| 항목        | 내용                               |
| --------- | -------------------------------- |
| OpenNeuro | ds002345 (134.52GB, 4,194 files) |
| 피험자 수     | 345 subjects                     |
| 스캔 수      | 891 functional scans             |
| 스토리 수     | 27 diverse stories               |
| 총 자극 길이   | ~4.6시간 (~43,000 words)           |
| 스토리 길이 범위 | ~3분 ~ ~56분                       |
| 수집 기간     | 7년 (2011-2018)                   |
| 연구실       | Hasson & Norman Labs, Princeton  |

**Links:**
- [Paper](https://www.nature.com/articles/s41597-021-01033-3)
- [OpenNeuro](https://openneuro.org/datasets/ds002345)
- [GitHub](https://github.com/snastase/narratives)
- [DataLad (전처리 버전)](http://datasets.datalad.org/?dir=/labs/hasson/narratives)

---

## Abstract 요약

전통적인 언어 인지 연구는 고립된 음소, 단어, 문장을 사용해 통제된 실험을 했지만, 일상 언어 이해의 일반화에 한계가 있다. 이 데이터셋은 자연스러운 spoken stories를 들으면서 수집한 fMRI 데이터를 제공한다.

**제공 항목:**
- 표준화된 MRI 데이터
- 전처리된 버전
- Spoken story 자극 (오디오 파일)
- 시간 스탬프가 있는 음소/단어 수준 전사본

**NBB 관점에서 핵심:**

| 항목 | 내용 | NBB 의미 |
|------|------|----------|
| 345 subjects | 꽤 큰 규모 | 일반화 가능성 |
| 27 stories | 다양한 길이/내용 | 다양한 task 정의 가능 |
| 전처리 버전 제공 | 바로 사용 가능 | 시간 절약 |
| 시간 스탬프 transcript | 음소/단어 수준 | **시계열 정렬 가능** (핵심!) |

---

## Introduction 핵심 내용

### 1. 왜 자연주의적 fMRI인가?

- 전통적 실험: 고립된 음소, 단어, 문장 → 통제는 되지만 **일반화 제한**
- 자연 언어: 역동적, 맥락 의존적, 시간에 따라 진화 → **분해하기 어려움**
- Narratives: 둘 사이의 간극을 메움

### 2. 신경과학 + ML 수렴

- 신경과학: 통제된 실험, 해석 가능성 중시
- ML/NLP: 거대 데이터, 예측력 중시, 벡터 표현
- **재수렴 필요** → Narratives가 그 다리 역할

### 3. 벤치마크 데이터셋의 가치

- MNIST, CIFAR처럼 연구 가속화 + 교육 도구
- fMRI 비용 절감 (재사용으로 수십억 달러 절약 추정)
- 공개 데이터 = 더 많은 검증 → 버그 발견/수정

### 4. NBB 관점에서 핵심

| 논문 주장 | NBB 적용 |
|-----------|----------|
| 저수준~고수준 특징 모델 평가 가능 | Level 4 Temporal Alignment |
| 피험자간 공유 정보 분석 | Cross-subject decoding |
| 이벤트 분할/서사 맥락 모델 | Level 6 Event-level tasks |
| 기능적 정렬 알고리즘 | 모델 평가 파이프라인 |

---

## Experimental Procedures 핵심

### 실험 절차 요약

- 참가자: 인구통계 설문 + MRI 스크리닝 후 스캔
- 지시사항: 이야기 듣기, 가만히 있기, 눈 뜨기
- 자극 제시: Psychtoolbox 또는 PsychoPy
- 청각 전달: MRI 호환 이어폰 (Sensimetrics S14)
- 볼륨 체크: 개인별 조정 (스캐너 소음 위로 들리도록)

### Task 설계 시 중요 사항

| 항목                  | 내용                                                 | Task 설계 영향                              |
| ------------------- | -------------------------------------------------- | --------------------------------------- |
| **1 story = 1 run** | 전체 스토리가 단일 스캔에서 제시됨                                | Run 단위로 story classification 가능         |
| **예외: 합쳐진 stories** | Slumlord, Reach for Stars, Schema는 한 run에 여러 story | 이 스토리들은 분리 처리 필요 또는 제외 고려               |
| **이해도 설문**          | 일부 피험자는 comprehension 점수 있음                        | Level 6 Narrative comprehension task 가능 |
| **눈 뜨고 있음**         | 시각 자극은 최소 (fixation만)                              | 청각 중심 task 설계                           |
| **볼륨 개인차**          | 피험자별로 볼륨 조정됨                                       | 음향 특징 정규화 필요할 수 있음                      |

### 합쳐진 스토리 설명

**일반적인 경우:**
```
Run 1: [Story A 전체] ────────────────────> 끝
Run 2: [Story B 전체] ────────────────────> 끝
```
→ 1 run = 1 story. 깔끔함.

**예외 (합쳐진 경우):**
```
Run 1: [Slumlord] ──────> [Reach for Stars] ──────> 끝
       (한 run 안에 2개 story가 연속으로)
```
→ 1 run = 2+ stories. 분리 작업 필요.

**권장**: 처음엔 Slumlord, Reach for Stars, Schema 제외하고 시작

---

## Stimuli 상세

### 제공되는 자극 파일

- WAV 오디오 파일 (예: `pieman_audio.wav`)
- 수동 작성 전사본
- 시간 스탬프 전사본 (Gentle로 생성)

### 자극 다양성

스토리 자극은 다양한 미디어를 포괄:
- 상업적으로 제작된 라디오 및 인터넷 방송
- 작가와 배우가 읽는 문학 작품
- 라이브 청중 앞에서 공연하는 전문 스토리텔러
- 피험자가 스캐너 안에서 이전 사건을 구두로 회상

### 통계

| 항목 | 수치 |
|------|------|
| 총 자극 길이 | ~4.6시간 |
| 총 TR 수 (자극 있는) | 11,149 TRs |
| 총 단어 수 | 42,989 words |
| 전체 피험자 연결 시 | 6.4일 분량, 369,496 TRs, 1,399,655 words |

---

## Gentle Forced Alignment 시스템

### Gentle이란?

- Kaldi 음성 인식 + Fisher English Corpus 기반
- 강건하고 관대한 forced-alignment 알고리즘
- 오디오 파일 + 전사본 → 시간 스탬프 생성

### 생성 과정

```
1. 저자들이 수동으로 전사본 작성
2. Gentle에 오디오 + 전사본 입력
3. 1차 출력 시각적 검사
4. 오류 수정 후 재제출
5. 최종 시간 스탬프 전사본 생성
```

### 출력 형식

**1. CSV 파일 (단어 수준, 헤더 없음):**

| 열 | 내용 |
|----|------|
| 1열 | 전사본의 단어 |
| 2열 | 어휘에서 대응하는 단어 (`<unk>` = 미지) |
| 3열 | 단어 시작 시점 (오디오 파일 시작 기준) |
| 4열 | 단어 종료 시점 |

**2. JSON 파일 (상세):**

| 필드 | 내용 |
|------|------|
| `word` | 전사본의 단어 |
| `alignedWord` | 어휘에서 찾은 단어 (`<unk>` = 미지) |
| `start` | 시작 시점 |
| `end` | 종료 시점 |
| `phones` | 각 음소 + 지속 시간 |
| `case` | 정렬 성공 여부 (`not-found-in-audio` = 실패) |

### 정렬 품질

| 항목 | 수치 | 비율 |
|------|------|------|
| 총 단어 | 42,989 | 100% |
| 정렬 실패 | 789 | 1.8% |
| 어휘에 없음 | 651 | 1.5% |

**한계:**
- 발화 불완전성 (예: "uh")
- 동시 다중 음성
- 음향 효과
- 스캐너 소음

---

## Temporal Alignment: 핵심 문제와 해결책

### 문제: 시간 기준점 불일치

**Gentle과 fMRI의 시간 기준이 다름:**

| 시스템 | 기준점 |
|--------|--------|
| Gentle CSV/JSON | 오디오 파일 시작 = 0초 |
| fMRI BOLD | 스캔 시작 = 0초 |

오디오는 스캔 시작 후 몇 초 뒤에 재생됨 (준비 시간 때문).

**이 정보는 어디에?**
→ BIDS 형식 `events.tsv` 파일에 `stimulus_onset` 기록됨

### 해결책: Unified Timeline 생성

**변환 공식:**
```
word_time_scan = word_time_audio + stimulus_onset
TR_index = floor(word_time_scan / TR)
```

**전처리 파이프라인:**

```
[Step 1] events.tsv에서 stimulus_onset 추출
         → 오디오가 스캔 시작 후 몇 초에 시작했는지

[Step 2] Gentle CSV의 모든 word timing에 offset 더하기
         → word_time_scan = word_time_audio + stimulus_onset

[Step 3] TR 인덱스로 변환
         → TR_index = floor(word_time_scan / TR)
         → TR 내 상대 위치 = (word_time_scan % TR) / TR

[Step 4] 최종 출력: word-to-TR mapping table
```

### 제안하는 Unified Alignment 출력 형식

```csv
word,word_time_audio,word_time_scan,TR_index,TR_offset,surprisal,embedding_idx,quality_flag
once,0.52,12.52,8,0.35,2.1,0,aligned
upon,0.71,12.71,8,0.47,1.8,1,aligned
a,0.85,12.85,8,0.57,0.9,2,aligned
time,0.91,12.91,8,0.61,1.2,3,aligned
there,1.23,13.23,8,0.82,1.5,4,aligned
was,1.45,13.45,8,0.97,0.7,5,aligned
a,1.52,13.52,9,0.01,0.9,6,aligned
dragon,1.71,13.71,9,0.14,5.8,7,aligned
```

| 열 | 설명 | 용도 |
|----|------|------|
| `word_time_audio` | Gentle 원본 (오디오 기준) | 디버깅, 원본 참조 |
| `word_time_scan` | 스캔 기준 시간 | fMRI와 직접 매칭 |
| `TR_index` | 해당 단어가 속한 TR | fMRI 볼륨 인덱싱 |
| `TR_offset` | TR 내 상대 위치 (0~1) | HRF 모델링 시 정밀 정렬 |
| `surprisal` | GPT 기반 계산값 | Level 4 Surprisal Alignment task |
| `embedding_idx` | 단어 임베딩 인덱스 | Semantic Alignment task |
| `quality_flag` | 정렬 품질 | 필터링용 |

### 품질 플래그 정책

| 플래그 | 의미 | CSV 상태 | 권장 처리 |
|--------|------|----------|-----------|
| `aligned` | 정상 | timing 있음 | 그대로 사용 |
| `unk` | 어휘에 없음 | timing 있음, 2열=`<unk>` | 사용하되, surprisal은 fallback |
| `not_found` | 정렬 실패 | timing 없음 | **제외** 또는 선형 보간 |

**보간 예시:**
```
word3: 1.5초
word4: (not found) → 추정: (1.5 + 2.1) / 2 = 1.8초
word5: 2.1초
```

### HRF (Hemodynamic Response Function) 고려

**중요**: 단어를 들은 "즉시" 뇌 반응이 나타나지 않음

```
단어 "dragon" 제시 (t=0)
        │
        ▼ (~1초 후)
    신경 활동 시작
        │
        ▼ (~5-6초 후)
    BOLD 신호 피크 ← 우리가 측정하는 것
        │
        ▼ (~12-15초 후)
    baseline으로 복귀
```

**두 가지 접근법:**

| 접근법 | 방법 | 장점 | 단점 |
|--------|------|------|------|
| **Lag 적용** | `TR_index + 4` 사용 (~6초) | 단순함 | 개인차 무시 |
| **Convolution** | Surprisal 시계열을 HRF와 convolve | 정확함 | 구현 복잡 |

**NBB 권장**: 처음엔 Lag 적용 (baseline), 나중에 Convolution 추가

### 사용 예시 코드

```python
import pandas as pd

# Unified alignment 로드
align = pd.read_csv('derivatives/alignment/pieman_unified.csv')

# TR 8의 모든 단어
words_in_tr8 = align[align['TR_index'] == 8]['word'].tolist()

# Surprisal 시계열 생성 (TR 단위 평균)
surprisal_by_tr = align.groupby('TR_index')['surprisal'].mean()

# HRF lag 적용
HRF_LAG_TR = 4  # ~6초 (TR=1.5초 가정)
fmri_response = fmri_data[TR_index + HRF_LAG_TR]
```

```python
# HRF convolution (더 정확한 방법)
from nilearn.glm.first_level import compute_regressor

surprisal_convolved, _ = compute_regressor(
    surprisal_events,  # (onset, duration, amplitude) 형식
    hrf_model='spm',
    frame_times=frame_times  # 각 TR의 시간
)
```

---

## NBB에서 만들어야 할 것

| 우선순위 | 항목 | 산출물 |
|----------|------|--------|
| **P0** | events.tsv 파싱 | `scripts/parse_events.py` |
| **P0** | Unified alignment 생성 | `scripts/create_unified_alignment.py` |
| **P1** | Surprisal 계산 (GPT-2) | `scripts/compute_surprisal.py` |
| **P1** | 품질 검증 시각화 | `notebooks/alignment_qc.ipynb` |
| **P2** | HRF convolution 유틸 | `nbb/utils/hrf.py` |

---

---

## MRI Data Acquisition

### 공통 사항

- **수집 장소**: Princeton Neuroscience Institute Scully Center for Neuroimaging
- **모든 데이터셋 TR = 1.5초** (통일)
- 획득 파라미터는 BIDS JSON 메타데이터에 포함

### 스캐너별 획득 파라미터

#### Group 1: Skyra (구형 스캐너)

**해당 스토리:** Pie Man, Tunnel Under the World, Lucy, Pretty Mouth and Green My Eyes, Milky Way, Slumlord, Reach for the Stars, It's Not the Fall that Gets You, Merlin, Sherlock, The 21st Year

| 항목 | 값 |
|------|-----|
| 스캐너 | 3T Siemens Magnetom Skyra |
| 코일 | 20-channel phased-array head coil |
| TR/TE | 1500/28 ms |
| Flip angle | 64° |
| **해상도** | **3 × 3 × 4 mm** |
| Matrix | 64 × 64 |
| FoV | 192 × 192 mm |
| Slices | 27 axial (no gap) |
| 가속 | GRAPPA (in-plane factor 2) |
| Dummy scans | 3 (자동 폐기) |

**참고:** 전체 뇌 커버리지가 안 되면 소뇌/뇌간 제외

#### Group 2: Prisma + Multiband (신형, 고해상도)

**해당 스토리:** Schema, Shapes

| 항목 | 값 |
|------|-----|
| 스캐너 | 3T Siemens Magnetom Prisma |
| 코일 | 64-channel head coil |
| TR/TE | 1500/39 ms |
| Flip angle | 50° |
| **해상도** | **2 × 2 × 2 mm** |
| Matrix | 96 × 96 |
| FoV | 192 × 192 mm |
| Slices | 60 axial (full brain, no gap) |
| 가속 | **Multiband factor 4** (SMS) |
| Dummy scans | 3 |

#### Group 3: Prisma + Multiband (중간 해상도)

**해당 스토리:** Pie Man (PNI), Running from the Bronx, I Knew You Were Black, The Man Who Forgot Ray Bradbury

| 항목 | 값 |
|------|-----|
| 스캐너 | 3T Siemens Magnetom Prisma |
| 코일 | 64-channel head coil |
| TR/TE | 1500/31 ms |
| Flip angle | 67° |
| **해상도** | **2.5 × 2.5 × 2.5 mm** |
| Matrix | 96 × 96 |
| FoV | 240 × 240 mm |
| Slices | 48 axial (full brain, no gap) |
| 가속 | **Multiband factor 3** |
| Dummy scans | 3 |

### 스토리별 파라미터 요약표

| Group | Stories | Scanner | Resolution | Slices | 특징 |
|-------|---------|---------|------------|--------|------|
| 1 | Pie Man, Tunnel, Lucy, Pretty Mouth, Milky Way, Slumlord, Reach for Stars, Fall, Merlin, Sherlock, 21st Year | Skyra | 3×3×4mm | 27 | 구형, 저해상도 |
| 2 | Schema, Shapes | Prisma | **2×2×2mm** | 60 | 신형, 고해상도, MB4 |
| 3 | Pie Man (PNI), Bronx, Black, Bradbury | Prisma | 2.5³mm | 48 | 신형, 중해상도, MB3 |

### NBB Task 설계 시 핵심 사항

| 항목 | 내용 | 영향 |
|------|------|------|
| **TR 통일** | 모든 데이터셋 TR = 1.5초 | Temporal alignment 계산 단순화 |
| **해상도 차이** | 3×3×4mm vs 2×2×2mm vs 2.5³mm | 공간 정규화 또는 리샘플링 필요 |
| **뇌 커버리지** | Group 1은 소뇌/뇌간 제외 가능 | ROI 분석 시 주의 |
| **Dummy scans** | 3개 자동 폐기 | 이미 처리됨, 신경 안 써도 됨 |
| **스캐너 차이** | Skyra vs Prisma | 배치 효과(batch effect) 고려 |

### 실용적 권장사항

- **첫 스토리 선택 시**: Group 2/3 (Prisma)가 해상도 높아서 분석에 유리
- **Pie Man (PNI)** 추천: Group 3, 2.5mm 해상도, full brain coverage
- 원래 Pie Man은 Group 1 (3×3×4mm, 27 slices)이므로 **버전 구분 필수**
- **Cross-story 분석 시**: 해상도 다르면 공통 공간으로 리샘플링 필수
- **배치 효과**: 스캐너/코일 다르면 신호 특성 다를 수 있음 → ComBat 등 고려
- **소뇌 ROI**: Group 1 데이터는 커버리지 부족할 수 있음

---

## MRI Data Preprocessing

### 개요

모든 전처리는 **fMRIPrep 20.0.5**를 사용했고, 추가로 AFNI로 smoothing과 confound regression을 수행했다.

```
Raw Data
    │
    ▼
[1] Anatomical Preprocessing (T1w)
    │
    ▼
[2] Functional Preprocessing (BOLD)
    │
    ▼
[3] Confound Estimation
    │
    ▼
[4] Spatial Smoothing (optional)
    │
    ▼
[5] Confound Regression
    │
    ▼
Clean Time Series (여러 공간에서)
```

### [1] Anatomical Preprocessing

| 단계 | 도구 | 설명 |
|------|------|------|
| De-facing | pydeface 2.0.0 | 얼굴 제거 (익명화) |
| Bias correction | N4BiasFieldCorrection (ANTs) | 강도 불균일 보정 |
| Skull-stripping | antsBrainExtraction | 두개골 제거 |
| Tissue segmentation | FSL FAST | CSF, WM, GM 분리 |
| Surface reconstruction | FreeSurfer recon-all | 피질 표면 재구성 |
| Spatial normalization | ANTs antsRegistration | 표준 공간으로 비선형 정합 |

**출력 공간 (Volume):**
- MNI152NLin2009cAsym
- MNI152NLin6Asym

**출력 공간 (Surface):**
- fsaverage
- fsaverage6
- fsaverage5

### [2] Functional Preprocessing

| 단계 | 도구 | 설명 |
|------|------|------|
| Reference volume 생성 | fMRIPrep custom | BOLD 기준 볼륨 |
| Susceptibility distortion correction | Fieldmap-less | T1w 역강도와 co-registration |
| Co-registration | FreeSurfer bbregister | BOLD → T1w 정합 (6 DOF) |
| Head motion correction | FSL mcflirt | 움직임 보정 + 파라미터 추출 |
| Slice-timing correction | AFNI 3dTshift | 슬라이스 타이밍 보정 |
| Resampling | ANTs antsApplyTransforms | 표준 공간으로 리샘플링 (Lanczos) |

**핵심:** 모든 변환(움직임, 왜곡, 정합)을 **단일 보간 단계**로 합성 → 품질 손실 최소화

### [3] Confound Variables (제공됨)

fMRIPrep이 추출한 혼란 변수들:

| 변수 | 설명 |
|------|------|
| **FD** | Framewise Displacement (머리 움직임) |
| **DVARS** | 볼륨 간 신호 변화량 |
| **Global signals** | CSF, WM, whole-brain 평균 신호 |
| **CompCor** | tCompCor (temporal), aCompCor (anatomical) |
| **Motion parameters** | 6개 (3 translation + 3 rotation) |
| **Motion outliers** | FD > 0.5mm 또는 DVARS > 1.5 SD인 프레임 |

**CompCor 설명:**
- 고주파 필터링 (128초 cutoff) 후 PCA
- 분산의 50% 설명하는 k개 성분만 보존
- CSF/WM 신호로 생리적 노이즈 모델링

### [4] Spatial Smoothing

| 항목 | 값 |
|------|-----|
| 도구 | AFNI 3dBlurToFWHM (volume), SurfSmooth (surface) |
| 목표 | **6mm FWHM** |
| 방식 | 반복적으로 smoothness 측정 후 국소 smoothing |
| 마스크 | 뇌 내부만 (비-뇌 값 유입 방지) |

**두 버전 제공:**
- `afni-smooth/` - smoothed
- `afni-nosmooth/` - non-smoothed

**Smoothing 목적:**
- 피험자 간 기능-해부학 대응 변이 완화
- 스캐너/프로토콜 간 데이터 조화
- 대가: 공간 특이성 손실

### [5] Confound Regression (최종 정제)

**회귀 모델에 포함된 변수:**

| 변수 | 개수 | 설명 |
|------|------|------|
| Head motion | 6 | 3 translation + 3 rotation |
| CompCor (CSF) | 5 | 첫 5개 PC |
| CompCor (WM) | 5 | 첫 5개 PC |
| High-pass filter | - | DCT basis (128초 cutoff, ~0.0078 Hz) |
| Detrending | 2 | 1차 + 2차 다항식 |

**도구:** AFNI 3dTproject
**방식:** 모든 변수를 **단일 회귀 모델**에서 동시 제거 (순차 필터링 시 artifact 재도입 방지)

### 최종 출력 구조

```
derivatives/
├── fmriprep/           # fMRIPrep 기본 출력
├── afni-smooth/        # Smoothed + confound regressed
└── afni-nosmooth/      # Non-smoothed + confound regressed
```

각 디렉토리에 Volume (MNI) + Surface (fsaverage) 버전 포함

---

## 시니어 연구자 조언: 전처리 선택 가이드

### 핵심 결정 포인트

| 결정 | 옵션 | 권장 상황 |
|------|------|-----------|
| **Smoothed vs Non-smoothed** | afni-smooth / afni-nosmooth | ISC 분석 → smooth, MVPA/세밀한 패턴 → non-smooth |
| **Volume vs Surface** | MNI / fsaverage | ROI 분석 → volume, 피질 분석 → surface |
| **MNI 버전** | 2009cAsym / NLin6Asym | fMRIPrep 기본 → 2009c, FSL 호환 → NLin6 |
| **Surface 해상도** | fsaverage / 6 / 5 | 정밀 분석 → fsaverage, 계산 효율 → fsaverage5 |

### NBB Task별 권장 전처리

| Task Level | 권장 전처리 | 이유 |
|------------|-------------|------|
| **Level 1-2** (Static, Run-level) | afni-smooth, MNI | 전체 뇌 평균/요약 사용 |
| **Level 3** (ROI) | afni-nosmooth, MNI | ROI 내 패턴 보존 필요 |
| **Level 4** (Temporal Alignment) | afni-smooth, MNI | 시계열 상관 분석, smoothing이 SNR 향상 |
| **Level 5** (Encoding/Decoding) | **둘 다 테스트** | 모델/분석에 따라 다름 |
| **Level 6** (Event-level) | afni-nosmooth | 시간적 정밀도 중요 |

### 주의사항

#### 1. 이미 confound regression 되어 있음
```
❌ 틀린 접근: fMRIPrep 출력에 또 confound regression
✅ 맞는 접근: afni-smooth/ 또는 afni-nosmooth/ 사용
```
→ 이중 회귀하면 신호 왜곡

#### 2. High-pass filter 이미 적용됨
- Cutoff: 128초 (~0.0078 Hz)
- 저주파 drift 이미 제거됨
- 추가 필터링 불필요 (하면 신호 손실)

#### 3. Motion outlier 처리는 선택사항
- FD > 0.5mm, DVARS > 1.5 SD 프레임이 annotate 되어 있음
- 제거할지, interpolation할지, 그냥 쓸지는 연구자 결정
- **권장**: 먼저 그냥 쓰고, QC에서 문제 있으면 제거

#### 4. Smoothing과 해상도의 trade-off
```
원본 해상도    Smoothing 후
3×3×4mm   →   ~6mm FWHM   (Group 1)
2×2×2mm   →   ~6mm FWHM   (Group 2)
2.5³mm    →   ~6mm FWHM   (Group 3)
```
→ Smoothing이 해상도 차이를 **부분적으로 조화**시킴
→ 하지만 non-smoothed 쓰면 해상도 차이 그대로 존재

#### 5. Surface vs Volume 선택
- **Volume (MNI)**: 피질하 구조 포함, 대부분의 분석에 적합
- **Surface (fsaverage)**: 피질만, 해부학적 정확도 높음, hyperalignment에 적합

### NBB 실용적 권장사항

```
첫 번째 파이프라인 (빠른 시작):
├── 데이터: afni-smooth/MNI152NLin2009cAsym
├── 이유: 가장 범용적, SNR 좋음
└── 추가 전처리: 없음 (이미 clean)

두 번째 파이프라인 (정밀 분석):
├── 데이터: afni-nosmooth/MNI152NLin2009cAsym
├── 이유: MVPA, fine-grained 패턴
└── 추가 전처리: 필요시 ROI 내 z-score
```

---

## Technical Validation

### 개요

데이터 품질 평가를 위해 **MRIQC 0.15.1**을 사용하여 다양한 Image Quality Metrics (IQMs)를 추출했다.

**출력 위치:** `derivatives/mriqc/`
- `group_bold.html` - 브라우저에서 시각화
- `group_bold.tsv` - 전체 데이터 테이블

**중요:** 논문에서는 IQM 기준으로 피험자를 제외하지 않았음. 연구자가 필요에 따라 제외 기준 설정 가능.

### 3가지 핵심 품질 지표

#### 1. Framewise Displacement (FD) - 머리 움직임

| 항목 | 값 |
|------|-----|
| 지표 의미 | 연속 볼륨 간 머리 움직임 |
| 전체 중앙값 | **0.132 mm** |
| 표준편차 | 0.058 mm |
| 평가 | 상대적으로 낮은 움직임 (양호) |

**주의사항:**
- 일부 피험자는 움직임이 많음
- 권장 처리:
  - FD > 0.5mm인 time point 제거 (censoring)
  - 또는 전체 FD 높은 스캔 제외

#### 2. Spatial Smoothness (FWHM) - 공간 해상도

AFNI `3dFWHMx`로 측정. 낮을수록 해상도가 높음.

**스캐너별 차이:**

| 스캐너 | 특징 |
|--------|------|
| **Skyra (구형)** | z축(슬라이스 방향)에서 가장 smooth → 저해상도 |
| **Prisma (신형, MB)** | 전체적으로 낮은 smoothness → 고해상도, y축(전후 방향)에서 가장 smooth |

**분포가 bimodal인 이유:**
- Group 1 (Skyra): 높은 smoothness (큰 복셀)
- Group 2/3 (Prisma): 낮은 smoothness (작은 복셀)

#### 3. Temporal SNR (tSNR) - 시간적 신호 품질

```
tSNR = 시간에 따른 평균 신호 / 시간에 따른 표준편차
```

| 항목 | 값 |
|------|-----|
| 전체 중앙값 | **50.772** |
| 표준편차 | 13.854 |

**스캐너별 차이 (bimodal 분포):**

| 스캐너 | 복셀 크기 | tSNR |
|--------|----------|------|
| Skyra (구형) | 큼 (3×3×4mm) | **높음** |
| Prisma (신형) | 작음 (2~2.5mm) | **낮음** |

**왜?** 복셀이 크면 더 많은 신호를 평균 → SNR 높아짐. 하지만 공간 해상도는 낮아짐.

### tSNR의 공간 분포 (피질 표면)

fsaverage6 공간에서 vertex-wise tSNR 계산:
- **시각화 목적**으로 제공
- 피질 전체에서 tSNR 분포 확인 가능
- 주의: surface space에서 계산하면 tSNR 값이 부풀려질 수 있음

### 품질 vs 해상도 Trade-off

```
        Skyra (구형)              Prisma (신형)
        ────────────              ─────────────
복셀    3×3×4mm (큼)              2~2.5mm (작음)
tSNR    높음 (~60+)               낮음 (~45)
해상도  낮음                       높음
MB      없음                       있음 (3-4)
```

**해석:**
- tSNR 높다고 무조건 좋은 게 아님
- Prisma 데이터는 tSNR 낮지만 **공간 해상도가 높아서** 세밀한 패턴 분석에 유리

### NBB Task 설계 시 핵심 사항

| 지표 | 임계값 제안 | 용도 |
|------|-------------|------|
| **FD** | > 0.5mm | 해당 time point censoring 또는 스캔 제외 |
| **tSNR** | < 30 (예시) | 낮은 품질 스캔 제외 고려 |
| **Smoothness** | - | 스캐너 그룹 간 비교 시 참고 |

### 핵심 요약

| 지표 | 전체 중앙값 | 의미 |
|------|-------------|------|
| FD | 0.132 mm | 움직임 적음 (양호) |
| tSNR | 50.8 | 적절한 신호 품질 |
| Smoothness | bimodal | 스캐너에 따라 다름 |

**결론:** 전반적으로 품질 양호. 단, 스캐너 그룹 간 특성 차이가 있으므로 cross-story 분석 시 주의.

---

## NBB 통합 QC 프레임워크 제안

### 왜 필요한가?

NBB는 여러 데이터셋을 통합할 예정:

| 데이터셋 | 출처 | 스캐너 | 전처리 |
|----------|------|--------|--------|
| Narratives | Princeton | Skyra/Prisma | fMRIPrep 20.0.5 |
| Sherlock | ? | ? | ? |
| LeBel | ? | ? | ? |
| 기타 | ? | ? | ? |

각 데이터셋마다 스캐너, 해상도, 전처리, 품질 기준이 다름.

```
문제 상황:
Dataset A: 평균 tSNR = 60, FD = 0.15mm
Dataset B: 평균 tSNR = 35, FD = 0.25mm

모델이 Dataset A에서만 잘 되면?
→ 데이터 품질 때문인지, 모델 때문인지 구분 불가
```

**벤치마크의 신뢰성** = 데이터 품질이 통제되어야 함

### NBB QC 지표 표준화

모든 데이터셋에서 동일한 지표를 추출해서 비교:

| 지표 | 설명 | 도구 |
|------|------|------|
| **FD** | 머리 움직임 | fMRIPrep/MRIQC |
| **tSNR** | 시간적 신호 품질 | MRIQC |
| **FWHM** | 공간 smoothness | AFNI 3dFWHMx |
| **DVARS** | 볼륨 간 신호 변화 | fMRIPrep |
| **Coverage** | 뇌 커버리지 비율 | Custom |
| **TR** | 시간 해상도 | 메타데이터 |
| **Resolution** | 공간 해상도 | 메타데이터 |

### 제안: `nbb/qc/` 모듈

```python
# 사용 예시
from nbb.qc import DatasetQC

qc = DatasetQC(dataset='narratives')
qc.compute_all_metrics()
qc.summary()

# 출력:
# Dataset: Narratives
# ─────────────────────
# Subjects: 345
# Scans: 891
# FD (median): 0.132 mm
# tSNR (median): 50.8
# Resolution: 2.0-4.0 mm (mixed)
# TR: 1.5s
# Quality flags: 12 scans high motion (>0.5mm)
```

```python
# 데이터셋 간 비교
from nbb.qc import compare_datasets

compare_datasets(['narratives', 'sherlock', 'lebel'])

# 출력: 비교 테이블 + 시각화
```

### 논문에서 활용

> "We standardized quality control across all datasets using consistent metrics (FD, tSNR, DVARS). Table X shows the quality summary for each dataset, enabling fair comparison of model performance across data sources with varying acquisition parameters."

**NBB의 차별점:**
- 기존 연구들: 각자 다른 QC 기준
- NBB: **통합된 QC 프레임워크** 제공

---

## Intersubject Correlation (ISC) 분석

### ISC란 무엇인가?

**핵심 질문:** "이 자극이 사람들 뇌에서 **일관된 반응**을 유발하는가?"

```
피험자 A의 청각 피질: ───∿∿∿───∿∿───∿∿∿∿───
피험자 B의 청각 피질: ───∿∿∿───∿∿───∿∿∿∿───
피험자 C의 청각 피질: ───∿∿∿───∿∿───∿∿∿∿───
                      ↑
                   높은 ISC = "다들 비슷하게 반응함"
```

**ISC가 높으면:**
- 자극이 뇌 반응을 **신뢰성 있게** 유발함
- 데이터 품질이 좋음
- 모델이 예측할 수 있는 **공유된 신호**가 있음

**ISC가 낮으면:**
- 자극에 대한 반응이 개인마다 다름
- 또는 데이터 품질 문제 (피험자가 안 듣고 있었거나, 기술적 오류)
- 모델이 예측하기 어려움

### 왜 중요한가?

**1. Noise Ceiling (성능 상한선) 역할:**

```
ISC = 0.55 (Narratives EAC)

→ 아무리 좋은 모델이라도 r ≈ 0.55 이상 예측하기 어려움
→ "모델 성능 r = 0.40" → 실제로는 상한의 73% 달성 (꽤 좋음)
→ "모델 성능 r = 0.10" → 상한의 18% (별로)
```

**2. 데이터 품질 필터:**
- ISC < 0.10인 스캔 = 문제 있음 → 제외 고려
- 피험자가 자극에 제대로 반응하지 않은 경우 탐지

**3. 모델 평가 기준:**
- Cross-subject generalization을 목표로 하는 모델은 ISC를 상한으로 삼음
- ISC가 높은 영역 = 모델이 잘 예측할 수 있는 영역

### ISC 계산 방법: Leave-One-Out

```
1. 피험자 1 제외
2. 나머지 피험자들 평균 시계열 계산
3. 피험자 1의 시계열과 상관 계산
4. 모든 피험자에 대해 반복
```

**참고:** Leave-one-out 방식은 pairwise 방식보다 상관값이 높게 나옴

### 분석 조건

- 자극 제시 중인 볼륨만 사용
- 자극 시작 후 **첫 6 TRs (9초) 제외** → onset transient 영향 줄이기
- Fisher z-변환 후 평균, 시각화 시 역변환
- 도구: BrainIAK

### Early Auditory Cortex (EAC) ROI 정의

| 항목 | 내용 |
|------|------|
| 공간 | fsaverage6 surface |
| 구성 | A1 + MBelt + LBelt + PBelt + RI (5개 영역) |
| 출처 | HCP multimodal parcellation |
| 좌/우 | 따로 계산 |

### 품질 관리 기준 (Exclusion Criteria)

**두 가지 기준:**

| 기준 | 임계값 | 의미 |
|------|--------|------|
| **ISC 절대값** | ISC < 0.10 | 자극에 거의 동기화 안 됨 |
| **Peak lag** | \|lag\| > 3 TRs (4.5초) | 시간적으로 어긋남 |

**Lagged ISC:**
- -30 ~ +30 TRs (-45초 ~ +45초) 범위에서 ISC 계산
- 정상: lag = 0 근처에서 peak
- 비정상: peak가 ±3 TR 이상 떨어져 있음

**제외 결과:**
- 27 scans / 891 total = **3.0% 제외**
- 19명의 피험자에서 발생
- `scan_exclude.json`으로 제공 (연구자가 선택적 적용 가능)

### ISC 결과 요약

#### EAC에서의 ISC

| 영역 | 평균 ISC | SD |
|------|----------|-----|
| Left EAC | **0.549** | 0.173 |
| Right EAC | **0.493** | 0.179 |

**발견:** 좌측 EAC가 우측보다 ISC 높음 → 언어 처리의 좌반구 우세 반영

#### 피질 전체 ISC 분포

**ISC 높은 영역:**
- 측두엽 (temporal): 청각/언어 처리
- 전두엽 (frontal): 언어 관련 영역
- Default Mode Network: angular gyrus, precuneus

**중요 발견:**
- 스토리마다 샘플 크기, 길이, 내용이 달라도 **ISC 패턴은 매우 유사**
- 다양한 자극 내용이 피질 ISC를 유발할 수 있음

### 제공되는 파일

| 파일 | 위치 | 용도 |
|------|------|------|
| `scan_exclude.json` | `code/` | 제외할 스캔 목록 |
| `exclude_scans.py` | `code/` | 제외 유틸리티 |
| `group_roi-EAC_lags.json` | `derivatives/afni-nosmooth/` | 모든 스캔의 lagged ISC |

### NBB Task 설계 시 핵심 사항

| 항목 | 내용 | 영향 |
|------|------|------|
| **ISC = Noise ceiling** | EAC에서 ~0.55 | 모델 성능 상한선으로 활용 |
| **QC 기준** | ISC < 0.10 또는 lag > ±3 TR | 3% 스캔 제외 |
| **좌반구 우세** | Left EAC > Right EAC | 언어 task에서 참고 |
| **스토리 간 일관성** | ISC 패턴 유사 | Cross-story 일반화 가능성 |

---

## NBB에서 ISC 활용 전략

### Cross-Dataset Noise Ceiling으로 활용 가능한가?

**자극이 같은 경우 → 의미 있음**
**자극이 다른 경우 → 직접 비교는 어렵지만, normalized 비교는 가능**

### ISC가 측정하는 것

```
ISC = "같은 자극을 들을 때, 사람들이 얼마나 비슷하게 반응하는가"
```

**핵심:** "같은 자극"이 전제조건

| 상황 | ISC 의미 |
|------|----------|
| 같은 story, 다른 피험자 | 이 자극에 대한 공유 반응 (noise ceiling) |
| 다른 story, 같은 피험자 | 비교 불가 (자극이 다르니까) |
| 다른 dataset, 다른 자극 | 직접 비교 ❌, normalized 비교 ✅ |

### Cross-Dataset 비교 시 해석

**예시:**
- Narratives ISC = 0.55 (EAC)
- Sherlock ISC = 0.60 (EAC)
- LeBel ISC = 0.45 (EAC)

이게 의미하는 건:
- ❌ "Sherlock이 더 좋은 데이터다"
- ✅ "Sherlock 자극이 EAC에서 더 일관된 반응을 유발한다"

**자극 특성에 따라 ISC가 달라짐:**
- 명확한 청각 자극 → 높은 ISC
- 모호하거나 해석 여지 많은 자극 → 낮은 ISC
- 개인차가 큰 내용 (감정적, 주관적) → 낮은 ISC

### 활용 방안 1: Dataset별 Normalized Performance

```
Narratives 모델 평가:
- 모델 r = 0.40
- Narratives ISC = 0.55
- Normalized = 0.40 / 0.55 = 73%

Sherlock 모델 평가:
- 모델 r = 0.45
- Sherlock ISC = 0.60
- Normalized = 0.45 / 0.60 = 75%

→ 두 데이터셋에서 비슷한 상대적 성능
```

**장점:** 자극 난이도를 보정한 비교 가능

### 활용 방안 2: 영역별 ISC 프로파일 비교

```
영역별로 "이 영역이 자연주의 자극에 얼마나 반응하는가" 패턴 추출

Narratives:  EAC=0.55, Angular=0.30, Visual=0.10
Sherlock:    EAC=0.50, Angular=0.35, Visual=0.45  ← 영상 있어서 시각 높음
LeBel:       EAC=0.52, Angular=0.28, Visual=0.08

→ 영역별 "자극 민감도" 프로파일
```

**장점:** 데이터셋 특성 이해, 모델이 어떤 영역에서 잘 될지 예측

### 활용 방안 3: Cross-Subject vs Within-Subject 분산 분해

```
핵심 통찰:
ISC = 피험자 간 공유 분산
1 - ISC = 개인 고유 분산

만약 ISC = 0.55라면:
- 55%는 공유 (cross-subject 모델이 잡을 수 있음)
- 45%는 개인차 (within-subject 모델만 잡을 수 있음)
```

**NBB Task 설계에 활용:**
- Cross-subject task → ISC 높은 영역에 집중
- Subject-specific task → ISC 낮은 영역도 의미 있음

### NBB ISC 분석 전략 제안

#### Phase 1: 데이터셋별 ISC 계산
```python
# 각 데이터셋에서 동일한 방법으로 ISC 계산
for dataset in ['narratives', 'sherlock', 'lebel']:
    isc = compute_leave_one_out_isc(dataset)
    save(f'{dataset}_isc_map.nii')
```

#### Phase 2: ISC 요약 테이블
| Dataset | EAC ISC | Language Network ISC | DMN ISC | Visual ISC |
|---------|---------|---------------------|---------|------------|
| Narratives | 0.55 | 0.42 | 0.35 | 0.12 |
| Sherlock | 0.50 | 0.38 | 0.40 | 0.45 |
| LeBel | 0.52 | 0.40 | 0.32 | 0.10 |

#### Phase 3: Normalized Performance 보고
```
Table: Model Performance (raw and ISC-normalized)

| Model | Dataset | Raw r | ISC | Normalized |
|-------|---------|-------|-----|------------|
| Ridge | Narratives | 0.35 | 0.55 | 64% |
| Ridge | Sherlock | 0.38 | 0.60 | 63% |
| JEPA | Narratives | 0.42 | 0.55 | 76% |
| JEPA | Sherlock | 0.48 | 0.60 | 80% |
```

**이렇게 하면:**
- 자극 난이도 차이 보정
- 공정한 cross-dataset 비교
- "이 모델이 noise ceiling의 몇 %를 달성했는가"로 해석

### 논문에서 활용

> "To enable fair comparison across datasets with different stimuli, we report model performance both as raw correlation and as percentage of the ISC noise ceiling. This normalization accounts for inherent differences in stimulus-evoked reliability across datasets."

---

## NBB에서 만들어야 할 것 (업데이트)

| 우선순위 | 항목 | 산출물 |
|----------|------|--------|
| **P0** | events.tsv 파싱 | `scripts/parse_events.py` |
| **P0** | Unified alignment 생성 | `scripts/create_unified_alignment.py` |
| **P1** | Surprisal 계산 (GPT-2) | `scripts/compute_surprisal.py` |
| **P1** | 품질 검증 시각화 | `notebooks/alignment_qc.ipynb` |
| **P1** | QC 지표 추출 | `nbb/qc/metrics.py` |
| **P1** | 데이터셋별 QC 요약 | `docs/qc/{dataset}_qc.md` |
| **P1** | ISC 계산 모듈 | `nbb/isc/compute.py` |
| **P1** | ISC 기반 noise ceiling | `nbb/isc/noise_ceiling.py` |
| **P2** | HRF convolution 유틸 | `nbb/utils/hrf.py` |
| **P2** | QC 비교 시각화 | `notebooks/qc_comparison.ipynb` |
| **P2** | 품질 기반 필터링 유틸 | `nbb/qc/filters.py` |
| **P2** | Cross-dataset ISC 비교 | `notebooks/isc_comparison.ipynb` |

---

## 체크포인트

### 논문 읽기
- [x] Abstract
- [x] Introduction
- [x] Experimental Procedures
- [x] Stimuli
- [x] MRI Data Acquisition
- [x] MRI Data Preprocessing
- [ ] Narrative Datasets (각 스토리 상세)
- [ ] Data Records
- [x] Technical Validation
- [ ] Usage Notes

### 실용적 확인 사항
- [ ] events.tsv 구조 확인: stimulus_onset 열 위치
- [ ] TR 값 확인: 데이터셋마다 다를 수 있음
- [ ] 합쳐진 스토리 (Slumlord, Reach for Stars, Schema) 처리 방법 결정
- [ ] 이해도 점수 가용성: 어떤 피험자가 comprehension score 있는지
- [ ] GitHub staging/ 탐색: timing 스크립트 확인
- [ ] get_words.py 스크립트 확인: code/ 디렉토리

---

## 핵심 개념 정리

### Temporal Alignment이란?

fMRI는 시간에 따라 뇌 활동이 변화하는 시계열 데이터. Transcript에 시간 스탬프가 있으면 "특정 단어를 들을 때 뇌가 어떻게 반응했는지" 정확히 매칭 가능.

**이게 없으면**: Task 정의 불가능 (뇌 반응이 뭘 들을 때인지 모름)
**이게 있으면 가능한 것**:
- "surprising 단어에 뇌가 더 반응하나?"
- "문장 끝에서 peak가 생기나?"
- "감정 단어 vs 중립 단어 뇌 반응 차이"

### Surprisal이란?

```
Surprisal(단어) = -log P(단어 | 이전 문맥)
```

| 확률 P | Surprisal | 의미 |
|--------|-----------|------|
| 0.9 (높음) | 0.15 (낮음) | 예상대로 |
| 0.1 (낮음) | 3.32 (높음) | 예상 밖! |
| 0.01 | 6.64 | 완전 놀람 |

**뇌 연구에서 중요한 이유 (Predictive Coding 가설):**
- 뇌도 다음 단어를 예측한다
- Surprisal 높은 단어 → 뇌 반응 강함 (예측 오류 신호)
- Surprisal 낮은 단어 → 뇌 반응 약함 (예상대로)

### Temporal Alignment vs Surprisal Alignment 관계

- **Temporal alignment = 도구/전제조건** (재료 준비)
- **Surprisal alignment = 그걸로 만드는 task 중 하나** (요리)

```
[1단계: Temporal Alignment]
    Transcript: "옛날에"(0.0초), "용이"(2.1초)
    fMRI:       vol[0],         vol[3]
                  ↓               ↓
                매칭            매칭

[2단계: Surprisal 계산]
    GPT로 각 단어 surprisal: "옛날에"→2.1, "용이"→5.8

[3단계: Task 정의 - Surprisal Alignment]
    fMRI[0] → predict → 2.1
    fMRI[3] → predict → 5.8
```

---

## Related Work (NBB Task와의 연결)

| Paradigm | Direction | Representative Work | NBB Level |
|----------|-----------|---------------------|-----------|
| **Encoding Model** | 자극 → 뇌 | Huth et al., 2016 (Nature) | Level 5 |
| **Decoding** | 뇌 → 자극 | Tang et al., 2023 (Nature Neuroscience) | Level 5 |
| **Surprisal Alignment** | 뇌 vs GPT | Schrimpf 2021, Goldstein 2022 | Level 4 |

**NBB의 기여점:**
- 개별 연구들은 많지만 **통합 벤치마크**는 없음
- 각자 다른 전처리, 각자 다른 metric → **표준화된 평가** 필요
- NBB = 공정한 모델 비교를 위한 플랫폼
