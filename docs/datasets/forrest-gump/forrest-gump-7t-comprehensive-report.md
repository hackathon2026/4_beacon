# Forrest Gump 7T fMRI Dataset (studyforrest.org)
# Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-06
> **Dataset ID**: ds000113
> **DOI**: doi:10.18112/openneuro.ds000113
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
  - [3.4 Questionnaire 데이터](#34-questionnaire-데이터)
- [Part IV: Data Availability Check (데이터 가용성)](#part-iv-data-availability-check-데이터-가용성)
  - [4.1 파일 구조 개요](#41-파일-구조-개요)
  - [4.2 Raw 데이터 상태](#42-raw-데이터-상태)
  - [4.3 Derivatives 상태](#43-derivatives-상태)
  - [4.4 Annotation 파일 상태](#44-annotation-파일-상태)
  - [4.5 저장 용량 요약](#45-저장-용량-요약)
- [Part V: Annotation Deep Dive (Annotation 상세 분석)](#part-v-annotation-deep-dive-annotation-상세-분석)
  - [5.1 German Audio Description](#51-german-audio-description)
  - [5.2 Scene Boundaries](#52-scene-boundaries)
  - [5.3 Movie Segment Timing](#53-movie-segment-timing)
- [Part VI: Unique Aspects Analysis (고유 특성 분석)](#part-vi-unique-aspects-analysis-고유-특성-분석)
  - [6.1 7T Ultra-High Field MRI](#61-7t-ultra-high-field-mri)
  - [6.2 Audio-Only Movie Paradigm](#62-audio-only-movie-paradigm)
  - [6.3 studyforrest.org Ecosystem](#63-studyforrestorg-ecosystem)
  - [6.4 Rich Behavioral Questionnaires](#64-rich-behavioral-questionnaires)
- [Part VII: BEACON Task Proposals (BEACON Task 제안)](#part-vii-beacon-task-proposals-beacon-task-제안)
  - [7.1 Task Taxonomy](#71-task-taxonomy)
  - [7.2 Scalar Tasks (Demographic)](#72-scalar-tasks-demographic)
  - [7.3 Scalar Tasks (Behavioral)](#73-scalar-tasks-behavioral)
  - [7.4 Timeseries Tasks (Scene/Narrative)](#74-timeseries-tasks-scenenarrative)
  - [7.5 Task 우선순위](#75-task-우선순위)
- [Part VIII: Preprocessing Methodology (전처리 방법론)](#part-viii-preprocessing-methodology-전처리-방법론)
  - [8.1 현재 Derivatives 상태](#81-현재-derivatives-상태)
  - [8.2 fMRIPrep 전처리 계획](#82-fmriprep-전처리-계획)
  - [8.3 TR=2s Time Alignment](#83-tr2s-time-alignment)
  - [8.4 HRF Convolution](#84-hrf-convolution)
- [Part IX: Comparison with Other Datasets (타 데이터셋 비교)](#part-ix-comparison-with-other-datasets-타-데이터셋-비교)
- [Part X: Implementation Checklist (구현 체크리스트)](#part-x-implementation-checklist-구현-체크리스트)
- [Part XI: References and Resources (참고 자료)](#part-xi-references-and-resources-참고-자료)

---

# Part I: Quick Reference (빠른 참조)

## 1.1 Dataset Overview Card

| 항목 | 값 |
|------|-----|
| **Dataset Name** | Forrest Gump (studyforrest.org) |
| **OpenNeuro ID** | [ds000113](https://openneuro.org/datasets/ds000113) |
| **DOI** | doi:10.18112/openneuro.ds000113 |
| **License** | PDDL (Public Domain) |
| **N (Subjects)** | **20** (Full), 6 (현재 다운로드) |
| **Age Range** | 15-40세 (주로 20-35세) |
| **Language** | **German** (Audio Description) |
| **Scanner** | **7.0T** Siemens Investigational Device |
| **TR** | **2000ms** (2.0s) |
| **Voxel Size** | **1.4mm isotropic** - 고공간해상도 |
| **Runs** | 8 runs × ~15분 |
| **Duration** | ~120분 (영화 전체) |
| **Preprocessing** | 📦 Raw (Linear/Non-linear alignment만 존재) |
| **Storage** | ~234 GB |
| **BIDS Version** | 1.1.0 |

### 핵심 수치 요약

```
N = 20 subjects × 8 runs = 160 fMRI scans (Full dataset)
TR = 2.0s
Voxel = 1.4mm isotropic (7T 고해상도)
Field = 7T (SNR ~2배 향상)
Duration = ~2시간 연속 자극 (영화 전체)
Coverage = Partial brain (auditory cortex 중심)
```

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds000113/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds000113/sub-*/ses-forrestgump/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds000113/sub-*/ses-movie/anat/` |
| **Derivatives** | `/storage/connectome/kimbo/ds000113/derivatives/` |
| **Annotations** | `/storage/connectome/kimbo/ds000113/stimuli/annotations/` |

### Session 구조

| Session | 내용 | Scanner |
|---------|------|---------|
| `ses-forrestgump` | 7T 오디오 영화 청취 | 7T Siemens |
| `ses-movie` | 3T 영화 시청 + Eye-tracking | 3T Philips |
| `ses-localizer` | Visual localizer | 3T Philips |
| `ses-auditoryperception` | 음악 자극 | 3T Philips |

### Annotation 파일 목록

| 파일 | 위치 | 행 수 | 설명 |
|------|------|-------|------|
| `german_audio_description.csv` | `stimuli/annotations/` | 573 | 오디오 설명 전사 |
| `scenes.csv` | `stimuli/annotations/` | 198 | 씬 경계 + 장소 정보 |
| `segment_timing.csv` | `sourcedata/code/stimulus/movie/` | 9 | Run별 시간 경계 |
| `cuts_segment*.csv` | `sourcedata/code/stimulus/movie/` | 8개 | Run별 컷 정보 |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | Forrest Gump (ds000113) | 다른 Narrative 데이터셋 |
|------|-------------------------|------------------------|
| **Scanner** | 7T (고해상도, 고SNR) | 대부분 3T |
| **Paradigm** | Audio-only movie (시각 장애인용) | 대부분 Audio+Visual |
| **Duration** | ~2시간 (영화 전체) | 보통 30분-1시간 |
| **Language** | German | English, Chinese |
| **Scene Annotation** | 198 scenes + INT/EXT | 단순 시간 annotation |
| **Ecosystem** | studyforrest.org (다양한 관련 데이터) | 단일 데이터셋 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

### studyforrest.org 프로젝트

studyforrest.org는 오픈 사이언스 모델의 선구적 프로젝트로, **동일한 자극에 대한 다양한 신경영상 데이터**를 공유하는 것이 목표입니다.

**핵심 아이디어**:
- 영화 "Forrest Gump"를 공통 자극으로 사용
- 7T fMRI, 3T fMRI, EEG, Eye-tracking 등 다양한 modality 수집
- 오디오 설명 버전 사용 → **시각 없이 청각만으로 narrative 처리 연구 가능**

**BEACON 활용 가치**:
- **장시간 자연 자극**: 2시간 연속 narrative → 풍부한 temporal dynamics
- **German language**: 영어/중국어 외 언어 다양성 추가
- **Scene-level annotation**: 장면 전환 예측, 장소 분류 등 새로운 task 가능
- **7T 고해상도**: 세밀한 청각 피질 분석

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **Lead Author** | Michael Hanke | Otto-von-Guericke University, Magdeburg |
| **Co-Authors** | Florian J. Baumgartner, Pierre Ibe, et al. | Magdeburg |

### 연구 기관

- **Otto-von-Guericke University Magdeburg** (Germany)
- Center for Behavioral Brain Sciences

### 원 논문

> Hanke M, Baumgartner FJ, Ibe P, et al. (2014). A high-resolution 7-Tesla fMRI dataset from complex natural stimulation with an audio movie. *Scientific Data*, 1, 140003.

---

## 2.3 실험 설계

### Session 개요 (ses-forrestgump)

| Run | Segment | Duration | 내용 |
|-----|---------|----------|------|
| run-01 | Segment 0 | ~15min | 영화 시작 - Paramount 로고 |
| run-02 | Segment 1 | ~15min | Forrest 어린 시절 |
| run-03 | Segment 2 | ~15min | Jenny와의 첫 만남 |
| run-04 | Segment 3 | ~15min | 대학, 미식축구 |
| run-05 | Segment 4 | ~15min | 베트남 전쟁 |
| run-06 | Segment 5 | ~15min | 새우잡이 |
| run-07 | Segment 6 | ~15min | Jenny와 재회 |
| run-08 | Segment 7 | ~15min | 영화 끝 |

### Segment Timing (초)

| Segment | Start Time | End Time |
|---------|------------|----------|
| 0 | 0 | 886 |
| 1 | 886 | 1752 |
| 2 | 1752 | 2612 |
| 3 | 2612 | 3572 |
| 4 | 3572 | 4480 |
| 5 | 4480 | 5342 |
| 6 | 5342 | 6410 |
| 7 | 6410 | ~7200 |

### 실험 절차

```
1. T1w/T2w 구조영상 촬영 (별도 세션)
2. 7T 스캐너에서 오디오 영화 청취
3. 8개 run으로 분할 (각 ~15분)
4. Run 사이 짧은 휴식
5. 전체 ~2시간 + 구조영상 세션
```

---

## 2.4 자극 정보

| 항목 | 내용 |
|------|------|
| **콘텐츠** | Forrest Gump (1994) German Audio Description |
| **형식** | Audio-only (시각 장애인용 오디오 설명 포함) |
| **언어** | German (독일어 더빙 + 오디오 설명) |
| **Duration** | ~120분 (영화 전체) |
| **제작** | Bayerischer Rundfunk (바이에른 방송) |

### Audio Description 특징

**오디오 설명(Audiodeskription)**이란 시각 장애인을 위해 화면의 시각적 정보를 음성으로 설명하는 것입니다.

```
예시 (german_audio_description.csv):
"15.9,19.5,Vor bewölktem Himmel schwebt eine grau-weiße Feder durch die Luft."
(흐린 하늘 앞에서 회색-흰색 깃털이 공중에 떠 있다.)
```

**과학적 가치**:
- 시각 정보 없이 청각만으로 narrative 처리
- Mental imagery와 scene construction 연구
- Cross-modal representation 연구

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Investigational Device 7T |
| **Coil** | 32-channel Head Coil |
| **Institution** | Magdeburg, Germany |

### 기능적 영상 (BOLD) - ses-forrestgump

| 파라미터 | 값 |
|---------|-----|
| **TR** | 2000ms (2.0s) |
| **TE** | 22ms |
| **Flip Angle** | 80° |
| **Voxel Size** | 1.4 × 1.4 × 1.4 mm (isotropic) |
| **Matrix** | 160 × 160 |
| **Slices** | 36 |
| **Coverage** | **Partial brain** (auditory cortex 중심) |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | T1w 3D TFE |
| **Voxel Size** | 0.7mm isotropic |
| **Scanner** | 3T Philips (ses-movie) |

### Coverage 주의사항

```
⚠️ 7T ses-forrestgump 데이터는 PARTIAL BRAIN COVERAGE입니다!
- 청각 피질 (auditory cortex) 중심
- 전두엽, 후두엽 일부 포함
- 상부 뇌 (운동 피질, 체감각 피질) 제외
```

이는 **청각 처리 연구에 최적화**된 설계입니다.

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **Full N** | 20명 (7T ses-forrestgump) |
| **Downloaded** | 6명 (sub-01 ~ sub-06) |
| **성별** | 약 1:1 (participants.tsv 기준) |
| **연령** | 15-40세 범위 (주로 20-35세) |
| **언어** | German 모국어 화자 |
| **손잡이** | 전원 오른손잡이 |

---

## 3.2 성별 분포 분석

participants.tsv 기준 (전체 36명, 복수 세션 참여 포함):

```
Female (f): 18명 (50%)
Male (m):   18명 (50%)
──────────────────────────
Ratio:      1:1 (완벽 균형)
```

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | ✅ 완벽 균형 (1:1) |
| N | ⚠️ 현재 6명만 다운로드 (전체 20명 중) |
| 권장 | 전체 다운로드 후 구현 |

---

## 3.3 연령 분포 분석

**특이사항**: 연령이 **범위(range)로 기록**됨

```
Age Distribution (participants.tsv, N=36):
15-20: 2명 (5.5%)
20-25: 19명 (53%)  ← 최다
25-30: 7명 (19%)
30-35: 7명 (19%)
35-40: 1명 (3%)
```

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | ⚠️ 정확한 나이 아닌 범위로 기록 |
| 난이도 | Medium (범위 중간값 사용 시) |
| 제한 | Continuous regression 어려움, Classification으로 변환 필요 |

### 연령 범위 → 중간값 변환

```python
age_mapping = {
    "15-20": 17.5,
    "20-25": 22.5,
    "25-30": 27.5,
    "30-35": 32.5,
    "35-40": 37.5
}
```

---

## 3.4 Questionnaire 데이터

ds000113의 **독특한 강점**: 매우 상세한 행동/음악 questionnaire 데이터

### 주요 Questionnaire 컬럼

| 카테고리 | 컬럼 예시 | 설명 |
|----------|----------|------|
| **청각** | `hearing_problems_current`, `absolute_pitch` | 청력 문제, 절대음감 |
| **언어** | `german_speak`, `english_comprehend` | 언어 능력 (0-3 scale) |
| **음악 훈련** | `music_training_harmonics`, `music_training_composition` | 음악 교육 이력 |
| **음악 청취** | `listen_preference1_genre`, `background_preference1_duration` | 음악 취향 |
| **영화 경험** | `forrest_seen`, `forrest_seen_count`, `forrest_ad_rating` | Forrest Gump 시청 이력 |
| **오디오 품질** | `audioq1` ~ `audioq8` | 오디오 품질 평가 |

### BEACON Task 활용 가능성

```
1. BM-MUSICIAN: 음악가 vs 비음악가 분류
2. BM-MUSICGENRE: 선호 장르 예측 (classification)
3. BM-FORREST-FAMILIARITY: 영화 친숙도 예측
4. BM-ABSOLUTE-PITCH: 절대음감 보유 여부 분류
```

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds000113/
├── sub-01/ ~ sub-06/           # 현재 다운로드된 subjects
│   ├── ses-forrestgump/        # 7T auditory movie
│   │   ├── func/               # BOLD files (8 runs × 2 acq)
│   │   └── ...
│   ├── ses-movie/              # 3T visual movie
│   ├── ses-localizer/          # Visual localizers
│   └── ses-auditoryperception/ # Music stimuli
├── derivatives/
│   ├── linear_anatomical_alignment/
│   ├── non-linear_anatomical_alignment/
│   ├── motion/
│   ├── physio_logs/
│   └── templates/
├── stimuli/
│   └── annotations/            # Audio description, scenes
├── sourcedata/
│   └── code/stimulus/movie/    # Segment timing, cuts
├── participants.tsv            # 36 subjects 정보
├── dataset_description.json
└── README
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected (Full) | Actual (Downloaded) | Status |
|------|-----------------|---------------------|--------|
| Subjects | 20 | 6 | ⚠️ 부분 다운로드 |
| Sessions per subject | 4 | 4 | ✅ |
| Runs per subject (ses-forrestgump) | 8 | 8 | ✅ |
| BOLD files per run | 2 (raw + dico) | 2 | ✅ |
| **Total BOLD files** | 320 | 96 | ⚠️ |

### Acquisition Types

| Acquisition | 설명 |
|-------------|------|
| `acq-raw` | 원본 데이터 (geometric distortion 있음) |
| `acq-dico` | Distortion-corrected 데이터 |

**권장**: `acq-dico` 사용 (scanner-side distortion correction 적용됨)

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **fMRIPrep** | ❌ 없음 | 📦 필요 |
| **Linear alignment** | ✅ 존재 | 사용 가능 |
| **Non-linear alignment** | ✅ 존재 | 사용 가능 |
| **Motion parameters** | ✅ 존재 | 사용 가능 |
| **Physio logs** | ✅ 존재 | 사용 가능 |

### 기존 Alignment 정보

```
derivatives/
├── linear_anatomical_alignment/      # Affine transform to group template
├── non-linear_anatomical_alignment/  # Affine + warpfield to group template
├── motion/                           # Motion correction reference volumes
├── physio_logs/                      # Physiological recordings
└── templates/                        # Group BOLD template
```

**주의**: 기존 alignment는 **studyforrest 자체 pipeline**으로 처리됨.
BEACON 일관성을 위해 **fMRIPrep 재처리 권장**.

---

## 4.4 Annotation 파일 상태

| 파일 | 행 수 | 컬럼 | 시간 단위 | Status |
|------|-------|------|----------|--------|
| `german_audio_description.csv` | 573 | start,end,text | 초 (s) | ✅ |
| `scenes.csv` | 198 | time,location,day/night,int/ext | 초 (s) | ✅ |
| `segment_timing.csv` | 9 | segment,start_frame,start_time | 초 (s) | ✅ |

### 시간 단위 확인

```
german_audio_description.csv: 초 단위 (예: 15.9, 19.5)
scenes.csv: 초 단위 (예: 17.0, 272.0)
→ TR=2s로 나누면 volume index 계산 가능
```

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data (6 subjects) | ~200 GB |
| Derivatives | ~30 GB |
| **Total (현재)** | **~234 GB** |
| Full dataset (예상) | ~800 GB |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 German Audio Description

### 데이터 구조

```csv
1.3,10.5,"Eine Computeranimation: Auf einen schroffen Berg..."
15.9,19.5,"Vor bewölktem Himmel schwebt eine grau-weiße Feder..."
22.6,25.8,"In einer Stadt segelt sie über die Baumkronen eines Parks."
```

### 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `start` | float | 초 (s) | 설명 시작 시간 |
| `end` | float | 초 (s) | 설명 종료 시간 |
| `text` | string | - | 독일어 오디오 설명 텍스트 |

### 기술 통계

| 통계량 | 값 |
|--------|-----|
| Count | 572 segments |
| Total duration | ~7200s (~2시간) |
| Avg segment length | ~5-10초 |
| Text language | German |

### 과학적 의미

**Audio Description = Narrative annotation**

- 화면에서 일어나는 일을 언어로 설명
- **Mental imagery** 연구에 이상적
- Scene content의 semantic annotation 역할
- **Language production model** 학습 데이터로 활용 가능

### BEACON Task 변환

```python
# Audio description onset → TR alignment
def align_audio_desc_to_tr(desc_df, n_trs, tr_s=2.0):
    """Audio description timing → TR index"""
    # Binary: 설명이 있는 구간 = 1
    presence = np.zeros(n_trs)
    for _, row in desc_df.iterrows():
        start_tr = int(row['start'] // tr_s)
        end_tr = int(row['end'] // tr_s)
        presence[start_tr:end_tr+1] = 1
    return presence
```

---

## 5.2 Scene Boundaries

### 데이터 구조

```csv
17.0,"SAVANNAH","DAY","EXT"
272.0,"DOCTORS OFFICE","DAY","INT"
311.0,"GREENBOW ALABAMA","DAY","EXT"
```

### 컬럼 설명

| 컬럼 | 타입 | 설명 |
|------|------|------|
| `time` | float | 씬 시작 시간 (초) |
| `location` | string | 장소 이름 |
| `time_of_day` | string | DAY / NIGHT |
| `setting` | string | INT (실내) / EXT (실외) |

### 기술 통계

| 통계량 | 값 |
|--------|-----|
| Total scenes | 198 |
| Unique locations | ~50+ |
| INT scenes | ~100 |
| EXT scenes | ~98 |

### 과학적 의미

**Scene boundary = Event segmentation**

- 영화 편집(film editing)의 신경 기반 연구
- **Event boundary detection** 연구에 이상적
- Location encoding 연구 (Parahippocampal Place Area)

### BEACON Task 제안

1. **BM-SCENE-BOUNDARY**: 씬 전환 시점 예측
2. **BM-SCENE-LOCATION**: 장소 분류 (multi-class)
3. **BM-SCENE-SETTING**: INT vs EXT 분류 (binary)

---

## 5.3 Movie Segment Timing

### 데이터 구조

```csv
"segment","start_frame","start_time"
0,0,0
1,22150,886
2,43802,1752.08
...
7,160261,6410.44
```

### Run-Segment 매핑

| Run | Segment | Start (s) | End (s) | Duration |
|-----|---------|-----------|---------|----------|
| run-01 | 0 | 0 | 886 | ~14.8min |
| run-02 | 1 | 886 | 1752 | ~14.4min |
| run-03 | 2 | 1752 | 2612 | ~14.3min |
| run-04 | 3 | 2612 | 3572 | ~16.0min |
| run-05 | 4 | 3572 | 4480 | ~15.1min |
| run-06 | 5 | 4480 | 5342 | ~14.4min |
| run-07 | 6 | 5342 | 6410 | ~17.8min |
| run-08 | 7 | 6410 | ~7200 | ~13.2min |

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 7T Ultra-High Field MRI

### 7T의 장점

| 측면 | 3T 대비 향상 |
|------|-------------|
| **SNR** | ~2배 향상 |
| **공간 해상도** | 1.4mm (vs 보통 2-3mm) |
| **BOLD sensitivity** | 향상 |
| **Small structure** | 청각 피질 하위 영역 구분 가능 |

### BEACON 가치

- **세밀한 ROI 분석**: Heschl's gyrus, Planum temporale 구분
- **Tonotopic mapping** 연구 가능
- **고해상도 decoding** 가능

### 주의사항

```
⚠️ Partial brain coverage로 인해:
- Whole-brain 분석 제한
- Motor, Visual cortex 데이터 없음
- Auditory-focused 분석에 최적화
```

---

## 6.2 Audio-Only Movie Paradigm

### Paradigm 특성

**시각 장애인용 오디오 영화**를 자극으로 사용:
- 원본 영화 사운드트랙 + 오디오 설명
- **시각 정보 없이** narrative 처리 연구
- **Mental imagery** 활성화

### 과학적 가치

| 연구 주제 | 설명 |
|----------|------|
| **Auditory scene analysis** | 복잡한 청각 환경 처리 |
| **Speech comprehension** | 자연어 이해 |
| **Mental imagery** | 청각 → 시각적 심상 생성 |
| **Narrative comprehension** | 이야기 이해 및 기억 |
| **Emotion processing** | 음악, 대화를 통한 감정 처리 |

### vs 다른 Narrative 데이터셋

| 데이터셋 | 자극 유형 |
|----------|----------|
| **ds000113** | Audio-only (시각 없음) |
| LePetitPrince | Audio-only (audiobook) |
| ds003643 | Audio-only (audiobook) |
| Narratives | Audio-only (stories) |

**차이점**: Forrest Gump은 **영화 사운드트랙** (음악, 효과음, 대화, 오디오 설명 복합)

---

## 6.3 studyforrest.org Ecosystem

### 관련 데이터

studyforrest.org는 단일 데이터셋이 아닌 **데이터 생태계**:

| 데이터 | 설명 |
|--------|------|
| 7T fMRI audio | 본 데이터셋 (ses-forrestgump) |
| 3T fMRI visual | 영화 시청 + eye-tracking |
| Retinotopic mapping | 시각 피질 매핑 |
| Visual localizers | FFA, PPA, EBA 로컬라이저 |
| Music perception | 음악 자극 |
| Orientation decoding | 4가지 해상도 비교 |

### 활용 가능성

- **Multi-modal fusion**: 같은 자극에 대한 다양한 modality 데이터
- **Cross-validation**: 7T vs 3T 비교
- **Transfer learning**: 한 session에서 학습 → 다른 session 적용

---

## 6.4 Rich Behavioral Questionnaires

### Questionnaire 범주

| 범주 | 질문 수 | 예시 |
|------|---------|------|
| **음악 훈련** | 10+ | 화성, 작곡, 분석, 역사, 즉흥연주 |
| **음악 청취 습관** | 15+ | 장르, 시간, 콘서트 참석 |
| **악기 경험** | 10+ | 악기 종류, 연주 기간, 시작/종료 연령 |
| **언어 능력** | 10+ | 독일어, 영어, 프랑스어 (말하기/듣기/읽기/쓰기) |
| **영화 경험** | 10+ | Forrest Gump 시청 횟수, 언어, 평가 |

### Unique BEACON Tasks

```python
# 1. Music expertise prediction
y_musician = participants['musician']  # y/n

# 2. Absolute pitch prediction
y_pitch = participants['absolute_pitch']  # 1-3 scale

# 3. Movie familiarity prediction
y_familiarity = participants['forrest_seen_count']  # integer

# 4. Music training intensity
y_training = (
    participants['music_training_harmonics'] +
    participants['music_training_composition'] +
    participants['music_training_analytics']
)
```

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX, BM-AGE | - |
| **Behavioral** | BM-MUSICIAN, BM-PITCH | - |
| **Narrative** | - | BM-SCENE-BOUNDARY |
| **Scene** | BM-SCENE-SETTING | BM-SCENE-LOCATION |
| **Linguistic** | - | BM-AUDIO-DESC |

---

## 7.2 Scalar Tasks (Demographic)

### BM-SEX

| 항목 | 내용 |
|------|------|
| **Target** | 성별 (Male vs Female) |
| **Input** | Run-averaged fMRI |
| **Metric** | Balanced Accuracy |
| **난이도** | Easy |
| **Status** | ⚠️ 전체 데이터 다운로드 후 구현 |

### BM-AGE-GROUP

| 항목 | 내용 |
|------|------|
| **Target** | 연령대 분류 (20-25 vs 25-30 vs 30-35) |
| **Input** | Run-averaged fMRI |
| **Metric** | Balanced Accuracy |
| **난이도** | Medium |
| **Note** | 정확한 나이 없어 범위 분류로 변환 |

```python
# Age group classification
def get_age_group(age_range):
    """Convert age range to group label"""
    if age_range in ['15-20', '20-25']:
        return 'young'  # < 25
    elif age_range in ['25-30']:
        return 'middle'  # 25-30
    else:
        return 'mature'  # > 30
```

---

## 7.3 Scalar Tasks (Behavioral)

### BM-MUSICIAN

| 항목 | 내용 |
|------|------|
| **Target** | 음악가 여부 (y vs n) |
| **Input** | Run-averaged fMRI |
| **Metric** | Balanced Accuracy |
| **난이도** | Medium |
| **과학적 가치** | 음악 훈련이 청각 처리에 미치는 영향 |

### BM-ABSOLUTE-PITCH

| 항목 | 내용 |
|------|------|
| **Target** | 절대음감 수준 (1-3 scale → binary) |
| **Input** | Run-averaged fMRI |
| **Metric** | Balanced Accuracy |
| **난이도** | Hard |
| **과학적 가치** | 절대음감의 신경 기반 |

### BM-MOVIE-FAMILIARITY

| 항목 | 내용 |
|------|------|
| **Target** | 영화 시청 횟수 (continuous) |
| **Input** | Run-averaged fMRI |
| **Metric** | Correlation (r) |
| **난이도** | Hard |
| **과학적 가치** | 사전 지식이 neural response에 미치는 영향 |

---

## 7.4 Timeseries Tasks (Scene/Narrative)

### BM-SCENE-BOUNDARY

| 항목 | 내용 |
|------|------|
| **Target** | 씬 전환 시점 (binary per TR) |
| **Input** | Full timeseries |
| **Metric** | F1 Score |
| **난이도** | Medium |
| **과학적 가치** | Event segmentation의 neural signature |

```python
def create_scene_boundary_target(scenes_df, n_trs, tr_s=2.0):
    """Scene transitions → binary timeseries"""
    boundaries = np.zeros(n_trs)
    for _, row in scenes_df.iterrows():
        tr_idx = int(row['time'] // tr_s)
        if 0 <= tr_idx < n_trs:
            boundaries[tr_idx] = 1
    return boundaries
```

### BM-SCENE-SETTING

| 항목 | 내용 |
|------|------|
| **Target** | 현재 씬이 INT vs EXT |
| **Input** | TR-wise fMRI |
| **Metric** | Balanced Accuracy |
| **난이도** | Medium |
| **과학적 가치** | 공간 정보의 청각적 추론 |

### BM-AUDIO-DESC-PRESENCE

| 항목 | 내용 |
|------|------|
| **Target** | 오디오 설명 유무 (binary per TR) |
| **Input** | Full timeseries |
| **Metric** | Balanced Accuracy |
| **난이도** | Easy |
| **과학적 가치** | Descriptive speech 처리 |

---

## 7.5 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | BM-SEX | 기본 demographic task | Easy |
| 2 | BM-SCENE-BOUNDARY | Narrative 연구 핵심 | Medium |
| 3 | BM-MUSICIAN | Behavioral questionnaire 활용 | Medium |
| 4 | BM-SCENE-SETTING | Scene annotation 활용 | Medium |
| 5 | BM-AUDIO-DESC-PRESENCE | Audio description 활용 | Easy |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 현재 Derivatives 상태

### 기존 Pipeline (studyforrest)

| Pipeline | 내용 | 적합성 |
|----------|------|--------|
| Motion correction | Scanner-side DICO | ✅ 사용 가능 |
| Linear alignment | Affine to group template | ⚠️ 자체 template |
| Non-linear alignment | Warpfield to group template | ⚠️ 자체 template |

### 문제점

```
⚠️ 기존 derivatives는 studyforrest 자체 template 사용
BEACON 표준: MNI152NLin2009cAsym space
→ fMRIPrep 재처리 권장
```

---

## 8.2 fMRIPrep 전처리 계획

### 권장 설정

```bash
fmriprep /storage/connectome/kimbo/ds000113 \
    /storage/connectome/kimbo/ds000113/derivatives/fmriprep \
    participant \
    --participant-label 01 02 03 04 05 06 \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --task forrestgump \
    --fs-license-file $FS_LICENSE \
    --nthreads 8 \
    --mem-mb 32000
```

### 주의사항

1. **Partial coverage**: 7T 데이터는 부분 뇌 커버리지
2. **T1w 위치**: ses-movie에 있음 (별도 세션)
3. **acq-dico 사용**: Raw보다 distortion-corrected 데이터 권장

### 예상 결과

```
derivatives/fmriprep/
├── sub-01/
│   └── ses-forrestgump/
│       └── func/
│           ├── sub-01_ses-forrestgump_task-forrestgump_run-01_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz
│           └── ...
└── ...
```

---

## 8.3 TR=2s Time Alignment

### Annotation → TR 변환

```python
def align_annotation_to_tr(df, time_col, n_trs, tr_s=2.0):
    """
    Convert time-based annotation to TR-based binary array.

    Args:
        df: DataFrame with time column
        time_col: Name of time column (in seconds)
        n_trs: Number of TRs
        tr_s: TR in seconds (default: 2.0)

    Returns:
        Binary array of shape (n_trs,)
    """
    aligned = np.zeros(n_trs)
    for _, row in df.iterrows():
        tr_idx = int(row[time_col] // tr_s)
        if 0 <= tr_idx < n_trs:
            aligned[tr_idx] = 1
    return aligned

# Scene boundaries
scene_boundaries = align_annotation_to_tr(
    scenes_df, 'time', n_trs=450, tr_s=2.0
)

# Audio description presence (needs start/end)
def align_audio_desc_to_tr(desc_df, n_trs, tr_s=2.0):
    """Audio description spans → binary presence"""
    presence = np.zeros(n_trs)
    for _, row in desc_df.iterrows():
        start_tr = int(float(row['start']) // tr_s)
        end_tr = int(float(row['end']) // tr_s) + 1
        presence[max(0, start_tr):min(n_trs, end_tr)] = 1
    return presence
```

---

## 8.4 HRF Convolution

### SPM Canonical HRF for TR=2s

```python
import numpy as np
from scipy.special import gamma as gamma_func

def spm_hrf(tr=2.0, oversampling=16, p=[6, 16, 1, 1, 6, 0, 32]):
    """
    Generate SPM canonical HRF for TR=2s.

    Parameters:
        tr: Repetition time in seconds
        oversampling: Temporal oversampling factor
        p: HRF parameters [peak1, undershoot, disp1, disp2, ratio, onset, length]
    """
    dt = tr / oversampling
    t = np.arange(0, p[6], dt)

    # Two gamma functions
    h = (
        (t ** (p[0] - 1)) * np.exp(-t / p[2]) / (gamma_func(p[0]) * (p[2] ** p[0])) -
        (t ** (p[1] - 1)) * np.exp(-t / p[3]) / (gamma_func(p[1]) * (p[3] ** p[1]) * p[4])
    )

    # Downsample to TR
    h = h[::oversampling]
    h = h / np.sum(h)

    return h

# Apply HRF convolution
def convolve_with_hrf(stimulus, tr=2.0):
    """Convolve stimulus timeseries with HRF"""
    hrf = spm_hrf(tr=tr)
    convolved = np.convolve(stimulus, hrf)[:len(stimulus)]
    return convolved

# Example: Scene boundary prediction target
scene_binary = create_scene_boundary_target(scenes_df, n_trs=450, tr_s=2.0)
scene_convolved = convolve_with_hrf(scene_binary, tr=2.0)
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

| 항목 | Forrest Gump (ds000113) | LPP Multi-talker (ds005345) | Narratives (ds002345) |
|------|-------------------------|-----------------------------|-----------------------|
| **N** | 20 | 26 | 345 |
| **Scanner** | **7T** | **7T** | 3T |
| **TR** | 2.0s | 1.0s | 1.5s |
| **Voxel** | 1.4mm | 1.6mm | 2-3mm |
| **Coverage** | **Partial** | Whole brain | Whole brain |
| **Language** | German | Chinese | English |
| **Duration** | ~2 hours | ~70 min | Variable |
| **Paradigm** | Audio movie | Multi-talker | Stories |
| **Scene annotation** | ✅ (198 scenes) | ❌ | ❌ |
| **Questionnaire** | ✅ (풍부) | ❌ | 제한적 |

### Forrest Gump 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| **언어** | German (BEACON 유일) |
| **자극 형태** | 영화 사운드트랙 (음악+효과음+대화) |
| **Scene annotation** | 장면 분류, 경계 정보 |
| **Behavioral data** | 음악 훈련, 언어 능력 등 풍부한 questionnaire |
| **Ecosystem** | 동일 자극 다중 modality 데이터 |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 0: 데이터 준비

- [ ] 나머지 14명 (sub-07 ~ sub-20) 다운로드
- [ ] 데이터 무결성 확인

## Phase 1: Preprocessing

- [ ] fMRIPrep 스크립트 작성 (partial coverage 고려)
- [ ] ses-forrestgump 전처리 실행
- [ ] Output space: MNI152NLin2009cAsym:res-2
- [ ] QC 확인 (partial coverage로 인한 이슈 점검)

## Phase 2: Dataset Class 구현

- [ ] `beacon/datasets/forrestgump.py` 생성
- [ ] `ForrestGumpDataset` 클래스 구현
- [ ] Registry 등록
- [ ] Annotation 로딩 메서드 구현
- [ ] Questionnaire 로딩 메서드 구현

## Phase 3: Scalar Tasks

- [ ] BM-SEX task 구현 (전체 다운로드 후)
- [ ] BM-AGE-GROUP task 구현 (범위 → 분류)
- [ ] BM-MUSICIAN task 구현

## Phase 4: Timeseries Tasks

- [ ] Time alignment 함수 구현 (TR=2s)
- [ ] HRF convolution 적용
- [ ] BM-SCENE-BOUNDARY task 구현
- [ ] BM-SCENE-SETTING task 구현

## Phase 5: Validation

- [ ] DATASETS.md 상태 업데이트
- [ ] Baseline 측정
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Hanke M, Baumgartner FJ, Ibe P, Kaule FR, Pollmann S, Speck O, Zinke W, Stadler J (2014). A high-resolution 7-Tesla fMRI dataset from complex natural stimulation with an audio movie. *Scientific Data*, 1, 140003. https://doi.org/10.1038/sdata.2014.3

## 관련 논문

> Hanke M, et al. (2016). A studyforrest extension, simultaneous fMRI and eye gaze recordings during prolonged natural stimulation. *Scientific Data*, 3, 160092.

> Sengupta A, et al. (2016). A studyforrest extension, retinotopic mapping and localization of higher visual areas. *Scientific Data*, 3, 160093.

## OpenNeuro 링크

- **ds000113**: https://openneuro.org/datasets/ds000113

## studyforrest.org

- **Project Homepage**: http://studyforrest.org
- **Documentation**: http://studyforrest.org/data.html

## 인용 형식

```bibtex
@article{hanke2014high,
  title={A high-resolution 7-Tesla fMRI dataset from complex natural stimulation with an audio movie},
  author={Hanke, Michael and Baumgartner, Florian J and Ibe, Pierre and Kaule, Falko R and Pollmann, Stefan and Speck, Oliver and Zinke, Wolf and Stadler, J{\"o}rg},
  journal={Scientific data},
  volume={1},
  number={1},
  pages={1--18},
  year={2014},
  publisher={Nature Publishing Group},
  doi={10.1038/sdata.2014.3}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-06
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 ds000113 (Forrest Gump 7T) 통합 문서화
