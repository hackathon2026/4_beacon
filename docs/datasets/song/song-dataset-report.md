# SONG Dataset Report & Task Proposal for BEACON

> 작성일: 2026-01-01
> 작성자: Claude (with Bogyeom)
> 목적: BEACON 벤치마크용 SONG 데이터셋 분석, 전처리 전략, Task 제안

---

## 1. 개괄 설명

| 항목 | 내용 |
|------|------|
| **Dataset Name** | SONG (SitcOm, Nature documentary, Gradual-onset CPT) |
| **OpenNeuro ID** | [ds004592](https://openneuro.org/datasets/ds004592/versions/1.0.1) |
| **DOI** | 10.18112/openneuro.ds004592.v1.0.1 |
| **License** | CC0 (Public Domain) |
| **Data Size** | 41 GB |
| **Publication** | eLife 2023 |
| **Paper DOI** | [10.7554/eLife.85487](https://elifesciences.org/articles/85487) |

### 데이터 위치

| 구분 | 경로 |
|------|------|
| **Raw fMRI** | `/storage/connectome/kimbo/ds004592/` |
| **Behavioral Data** | `/storage/connectome/kimbo/ds004592/neuraldynamics/behavior/` |
| **Processed fMRI** | `/storage/connectome/kimbo/ds004592/neuraldynamics/fmri/` |
| **Analysis Code** | `/storage/connectome/kimbo/ds004592/neuraldynamics/code/` |
| **GitHub** | [hyssong/neuraldynamics](https://github.com/hyssong/neuraldynamics) |

---

## 2. 연구팀 및 기관

| 저자 | 소속 |
|------|------|
| **Hayoung Song** | University of Chicago (제1저자, 교신저자) |
| **Won Mok Shim** | Sungkyunkwan University, IBS CNIR |
| **Monica D. Rosenberg** | University of Chicago |

**자금 출처**:
- Institute for Basic Science Grant IBS R015-D1
- National Research Foundation of Korea (NRF-2019M3E5D2A01060299, NRF-2019R1A2C1085566)
- National Science Foundation BCS-2043740

**연락처**: hyssong@uchicago.edu

---

## 3. 피험자 정보

| 항목 | 값 |
|------|-----|
| **최종 N** | **27명** |
| **연령 범위** | 18-30세 |
| **평균 연령** | 23 ± 3.16세 |
| **성별 분포** | 15 Female, 12 Male |
| **손잡이** | 25 Right, 2 Left |
| **언어** | 한국어 모국어 화자 |
| **모집처** | SKKU 커뮤니티 |

### Subject ID 분포

```
sub-001 ~ sub-027 (연속적)
```

### 성별/연령 분포

```python
# participants.tsv 기준
Sex:  F=15, M=12 (균형적!)
Age:  18-30세 (mean=23, range=12년)
Hand: R=25, L=2
```

---

## 4. 자극 정보

### 4.1 한국 시트콤 (Sitcom)

| 항목 | 내용 |
|------|------|
| **콘텐츠** | 한국 코미디 시트콤 2편 |
| **길이** | Episode 1: ~24분, Episode 2: ~26분 |
| **언어** | 한국어 |
| **특징** | 유머, 사회적 상호작용, 감정 유발 |

### 4.2 다큐멘터리 (Documentary)

| 항목 | 내용 |
|------|------|
| **콘텐츠** | 교육용 자연 다큐멘터리 |
| **길이** | ~21분 |
| **특징** | 정보 전달, 낮은 engagement (평균 3.3/9) |

### 4.3 gradCPT (Gradual-onset Continuous Performance Task)

| 항목 | 내용 |
|------|------|
| **자극** | Face / Scene 이미지 |
| **과제** | 90% 빈번 자극 → 10% 드문 자극에 반응 억제 |
| **측정** | Response Time Variability (주의력 지표) |
| **길이** | Face ~7분, Scene ~6분 |

### 4.4 Resting State

| 항목 | 내용 |
|------|------|
| **Run 수** | 2 (rest1, rest2) |
| **길이** | 각 ~8분 |
| **지시** | 눈 뜨고 고정점 응시 |

---

## 5. fMRI 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Prisma 3T |
| **Coil** | 64-channel Head/Neck |
| **Institution** | SKKU (성균관대) |
| **Software** | syngo MR E11 |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **TR** | **1.0s** |
| **TE** | 30ms |
| **Flip Angle** | 90° |
| **Voxel Size** | **3mm isotropic** |
| **Slices** | 48 |
| **Matrix** | 80 × 80 |
| **Multiband Factor** | 3 |
| **PhaseEncodingDirection** | j- |
| **TotalReadoutTime** | 0.0217 |
| **EffectiveEchoSpacing** | 0.000275 |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE |
| **Resolution** | **1mm isotropic** |
| **TR** | 2.2s |
| **TE** | 2.44ms |
| **TI** | 925ms |
| **Flip Angle** | 8° |

**중요**: T1w 파일이 모든 subject에 존재함! 표준 fMRIPrep 가능!

---

## 6. 실험 설계 및 데이터 구조

### 6.1 Session 구조

```
Session 1 (ses-01):
├── anat/
│   └── T1w.nii.gz                    # 구조 영상
└── func/
    ├── task-sitcomep1_bold.nii.gz    # 시트콤 1편 (~24분)
    └── task-documentary_bold.nii.gz   # 다큐멘터리 (~21분)

Session 2 (ses-02):
└── func/
    ├── task-sitcomep2_bold.nii.gz    # 시트콤 2편 (~26분)
    ├── task-gradCPTface_bold.nii.gz  # Face CPT (~7분)
    ├── task-gradCPTscene_bold.nii.gz # Scene CPT (~6분)
    ├── task-rest1_bold.nii.gz        # Rest 1 (~8분)
    └── task-rest2_bold.nii.gz        # Rest 2 (~8분)

Session 3 (ses-03): [sub-025, sub-026 only]
├── func/  (sub-025)
│   ├── task-documentary_bold.nii.gz  # 재촬영
│   └── task-rest2_bold.nii.gz
└── anat/  (sub-026)
    └── T1w.nii.gz                     # 추가 T1w
```

### 6.2 데이터 통계

| 항목 | 값 |
|------|-----|
| **총 피험자** | 27명 |
| **총 BOLD 파일** | 188개 |
| **총 T1w 파일** | 27개 (+ sub-026 추가 1개) |
| **데이터셋 크기** | 41GB |
| **총 Run 수** | 7 runs/subject (표준) |

### 6.3 Run별 예상 TR 수

| Task | 예상 길이 | 예상 TRs |
|------|----------|----------|
| sitcomep1 | ~24분 | ~1440 |
| sitcomep2 | ~26분 | ~1560 |
| documentary | ~21분 | ~1260 |
| gradCPTface | ~7분 | ~420 |
| gradCPTscene | ~6분 | ~360 |
| rest1 | ~8분 | ~480 |
| rest2 | ~8분 | ~480 |
| **Total per subject** | ~100분 | ~6000 |

---

## 7. 행동 데이터 구조

### 7.1 사용 가능한 행동 측정치

| 파일 | 내용 | 형식 |
|------|------|------|
| `sitcomep1_beh.mat` | Episode 1 engagement ratings | MATLAB |
| `sitcomep2_beh.mat` | Episode 2 engagement ratings | MATLAB |
| `documentary_beh.mat` | Documentary engagement ratings | MATLAB |
| `gradCPTface_beh.mat` | Face CPT response times | MATLAB |
| `gradCPTscene_beh.mat` | Scene CPT response times | MATLAB |
| `traitscores.csv` | Demographics + trait scores | CSV |

### 7.2 행동 데이터 상세

#### Engagement Ratings (sitcom, documentary)

```
├── raw_ratings: 연속 평가 (1-9 척도)
├── hrf_convolved: HRF 컨볼루션 및 z-정규화
└── event_index: 이벤트 1/2 교대 인덱스
```

- **척도**: 1-9 Likert scale
- **수집 방식**: 영상 시청 중 연속 버튼 반응
- **시간 해상도**: TR에 맞춰 다운샘플링

#### Response Time Variability (gradCPT)

```
├── raw_rtv: 반응시간 편차 (평균으로부터)
└── hrf_convolved: HRF 컨볼루션 및 z-정규화
```

- **의미**: 높은 RTV = 낮은 주의력
- **역변환**: 1/RTV를 주의력 지표로 사용

#### Trait Scores (traitscores.csv)

| 변수 | 설명 |
|------|------|
| Overall engagement (sitcom1/2, documentary) | 영상 후 전체 평가 (1-9) |
| Working memory (K) | 색상 작업기억 과제 용량 (set size 6) |
| Pm | 작업기억 정확도 비율 |
| SD | 작업기억 반응 표준편차 |

### 7.3 Engagement 평균 (traitscores.csv 기반)

| 콘텐츠 | 평균 | 범위 |
|--------|------|------|
| Sitcom Ep1 | 6.6 | 4-9 |
| Sitcom Ep2 | 6.9 | 3-9 |
| Documentary | 3.4 | 2-6 |

**관찰**: 시트콤이 다큐멘터리보다 훨씬 높은 engagement

---

## 8. 원 논문 핵심 발견

### 8.1 연구 질문

> "대규모 뇌 활동이 공유된 저차원 잠재 상태 공간을 통해 인지 및 주의 역동을 반영하는가?"

### 8.2 분석 방법론

**Hidden Markov Model (HMM)**:
- 입력: 25-parcel 전뇌 시계열 (17 cortical + 8 subcortical)
- 출력: 4개 이산 잠재 상태
- 검증: Leave-one-subject-out cross-validation

### 8.3 4가지 신경 상태 발견

| State | 주요 네트워크 | 기능적 의미 |
|-------|--------------|-------------|
| **State 1 (DMN)** | Default Mode Network | 내적 사고, narrative 몰입 |
| **State 2 (DAN)** | Dorsal Attention Network | 외부 주의, task 수행 |
| **State 3 (SM)** | Sensorimotor Network | 주의 산만, lapse |
| **State 4 (Base)** | Transition hub | 상태 전환 허브 |

### 8.4 핵심 발견

1. **State들이 기능적 기울기(gradient) 축을 따라 배열**
   - Unimodal ↔ Transmodal 축
   - SM (unimodal) → Base → DAN/DMN (transmodal)

2. **DMN 상태 = 높은 engagement & 좋은 수행**
   - 영화 시청 시 DMN 상태에서 engagement 높음
   - gradCPT에서 DMN 상태에서 정확도 높음

3. **SM 상태 = 주의 산만 (lapses)**
   - 모든 맥락에서 일관되게 주의 저하와 연관
   - Rest, task, movie 모두에서 동일

4. **Base 상태 = 전환 허브**
   - 가장 낮은 전역 동기화
   - 다른 상태로의 유연한 전환 촉진

5. **Cross-context 일반화**
   - SONG 데이터에서 학습한 HMM이 HCP 데이터에 적용 가능
   - 상태의 기능적 의미가 데이터셋 간 보존

---

## 9. BEACON Task Proposals

### 9.1 Task 카테고리 개요

| Task ID | Name | Type | 난이도 | Input | Output |
|---------|------|------|--------|-------|--------|
| BM-SEX | Sex Classification | Scalar | Easy | fMRI | Binary |
| BM-AGE | Age Regression | Scalar | Medium | fMRI | Continuous |
| BM-ENGAGE | Engagement Prediction | Timeseries | Hard | fMRI | Continuous |
| BM-RTV | Attention Prediction | Timeseries | Hard | fMRI | Continuous |
| BM-STATE | Neural State Decoding | Timeseries | Hard | fMRI | Categorical |
| BM-CONTEXT | Context Classification | Scalar | Medium | fMRI | Multiclass |

---

### 9.2 Task 1: Sex Classification (BM-SEX)

```yaml
Output Type: Scalar
Target Complexity: Demographic
```

| 항목 | 설명 |
|------|------|
| **Target** | Sex (M/F) |
| **Input** | Any run or averaged fMRI |
| **Metric** | Accuracy, AUC |
| **N** | 27 (15F, 12M) |

**장점**: 거의 균형 잡힌 클래스 (F:M ≈ 1.25:1)

---

### 9.3 Task 2: Age Regression (BM-AGE)

```yaml
Output Type: Scalar
Target Complexity: Demographic
```

| 항목 | 설명 |
|------|------|
| **Target** | Age (18-30) |
| **Input** | Any run or averaged fMRI |
| **Metric** | MAE, Correlation |
| **N** | 27 |

**특징**: 12년 범위로 Love Playlist(6년)보다 넓음

---

### 9.4 Task 3: Engagement Prediction (BM-ENGAGE) ⭐ Flagship

```yaml
Output Type: Timeseries
Target Complexity: Affective
```

| 항목 | 설명 |
|------|------|
| **Target** | Continuous engagement rating (1-9, HRF convolved) |
| **Input** | Sitcom or documentary fMRI |
| **Metric** | Correlation, CCC, MSE |
| **과학적 의의** | "뇌 활동에서 주관적 몰입도를 예측할 수 있는가?" |

**핵심 가설**: Foundation model이 개인의 순간적 engagement를 해독할 수 있는지 평가

**분석 옵션**:
1. Within-subject: 시간에 따른 engagement 변화 예측
2. Between-subject: 개인차 (trait) 예측
3. Content-specific: 시트콤 vs 다큐멘터리 비교

---

### 9.5 Task 4: Attention Prediction (BM-RTV)

```yaml
Output Type: Timeseries
Target Complexity: Cognitive
```

| 항목 | 설명 |
|------|------|
| **Target** | Response Time Variability (inverse = attention) |
| **Input** | gradCPT fMRI |
| **Metric** | Correlation |
| **과학적 의의** | "뇌 활동에서 순간적 주의 상태를 예측할 수 있는가?" |

**장점**: Objective behavioral measure (자기보고 아님)

---

### 9.6 Task 5: Neural State Decoding (BM-STATE)

```yaml
Output Type: Timeseries
Target Complexity: Neural Dynamics
```

| 항목 | 설명 |
|------|------|
| **Target** | HMM-decoded state (1-4) |
| **Input** | Any fMRI run |
| **Metric** | Accuracy, F1 (per TR) |
| **과학적 의의** | "Foundation model이 숨겨진 신경 상태를 포착하는가?" |

**혁신성**:
- Ground truth가 data-driven (HMM)
- 논문에서 이미 상태 시퀀스 제공 (`hmmoutput.mat`)
- BFM이 internal neural dynamics를 학습했는지 평가

---

### 9.7 Task 6: Context Classification (BM-CONTEXT)

```yaml
Output Type: Scalar
Target Complexity: Cognitive
```

| 항목 | 설명 |
|------|------|
| **Target** | Task context (7 classes) |
| **Classes** | sitcomep1, sitcomep2, documentary, gradCPTface, gradCPTscene, rest1, rest2 |
| **Input** | fMRI segment |
| **Metric** | Accuracy |

**과학적 의의**:
- 서로 다른 인지 맥락이 뇌 상태에 어떤 signature를 남기는가?
- Naturalistic vs Task vs Rest 구분

---

### 9.8 Task 7: Working Memory Capacity Prediction

```yaml
Output Type: Scalar
Target Complexity: Trait
```

| 항목 | 설명 |
|------|------|
| **Target** | Working memory K (1.5-4.4 범위) |
| **Input** | Rest state fMRI |
| **Metric** | Correlation |
| **과학적 의의** | "휴식 상태 뇌 연결성에서 개인의 인지 능력 예측" |

---

### 9.9 Task 우선순위

| 우선순위 | Task | 이유 |
|----------|------|------|
| **1** | BM-ENGAGE | Flagship: naturalistic engagement 예측, 풍부한 행동 데이터 |
| **2** | BM-STATE | 혁신적: HMM 상태 해독, neural dynamics 평가 |
| **3** | BM-SEX | 표준 baseline, 균형 잡힌 클래스 |
| **4** | BM-RTV | Objective attention measure |
| **5** | BM-CONTEXT | Multi-class cognitive context |
| **6** | BM-AGE | 넓은 연령 범위 |

---

## 10. 다른 데이터셋과의 비교

### 10.1 Naturalistic fMRI 데이터셋 비교

| 데이터셋 | N | 자극 | 언어 | TR | 특징 |
|----------|---|------|------|-----|------|
| **SONG (이것)** | 27 | 시트콤+다큐+CPT | KO | **1.0s** | 다중 맥락, engagement |
| Stanford Emotional | 100 | 감정 자서전 | EN | 2.0s | 공감, Intent/Inference |
| Sherlock | 16 | 미스터리 | EN | 1.5s | 스크램블 narrative |
| Love Playlist | 24 | 로맨스 웹드라마 | KO | 1.0s | 사회적 기억 |
| Le Petit Prince | 345 | 오디오북 | Multi | 2.0s | 다국어, prosody |

### 10.2 SONG의 독특한 강점

1. **다중 인지 맥락**: 영화 + task + rest 모두 포함
2. **Task-based ground truth**: gradCPT에서 objective attention 측정
3. **HMM 상태 제공**: 논문에서 이미 neural state 레이블 계산
4. **높은 시간 해상도**: TR 1.0s
5. **한국어 자극**: 비영어권 naturalistic fMRI
6. **균형 잡힌 샘플**: 성별 거의 균형 (15F:12M)

### 10.3 한계점

| 문제 | 영향 | 완화 방안 |
|------|------|----------|
| 작은 샘플 (N=27) | 개인차 분석 underpowered | 다른 데이터셋과 결합 |
| 한국어 전용 | Cross-lingual 비교 제한 | Love Playlist와 함께 한국어 벤치마크 |
| 2개 session | Session 간 변동성 | Session 효과 통제 |

---

## 11. 전처리 전략

### 11.1 fMRIPrep 설정 (권장)

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_song
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --nodelist=node2
#SBATCH --array=1-27%4

singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW_DIR}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 8 \
    --omp-nthreads 4 \
    --mem-mb 30000 \
    -w /work \
    --skip_bids_validation
```

### 11.2 주요 옵션 설명

| 옵션 | 설정 | 이유 |
|------|------|------|
| `--use-syn-sdc` | **사용** | PhaseEncodingDirection (j-) 있음! |
| `--fs-no-reconall` | 사용 | FreeSurfer 생략으로 시간 절약 |
| `--output-spaces` | MNI152NLin2009cAsym:res-2 | 표준 공간 |

### 11.3 SONG만의 고려사항

1. **Multi-session 처리**:
   - ses-01과 ses-02의 T1w 공유 (ses-01에만 T1w 있음)
   - fMRIPrep이 자동으로 처리

2. **긴 Run 시간**:
   - sitcomep1/2: ~24-26분 = ~1500 TRs
   - 메모리 사용량 증가 → 32GB 권장

3. **sub-025/026 특수 처리**:
   - ses-03 존재 (재촬영)
   - 표준 분석에서 제외 또는 별도 처리

### 11.4 효율적 전처리 전략

#### Option A: 표준 전처리 (모든 run)

```bash
# 모든 run 전처리
# 장점: 완전한 데이터
# 단점: 시간 소요 (~4-5시간/subject)
--skip_bids_validation
```

#### Option B: 선택적 전처리 (engagement task만)

```bash
# sitcom과 documentary만 전처리
# 장점: 빠름 (~2-3시간/subject)
# 단점: gradCPT, rest 데이터 미사용
--task-filter sitcom documentary
```

#### 권장: Option A

이유:
- gradCPT 데이터는 objective attention 측정에 필수
- Rest 데이터는 working memory 예측에 사용 가능
- 총 7 runs × 27 subjects = 189 runs (관리 가능)

### 11.5 예상 시간

| 항목 | 값 |
|------|-----|
| **Subject당 예상 시간** | 4-5시간 (7 runs) |
| **동시 실행** | 4개 |
| **총 예상 시간** | ~28-35시간 |
| **Node** | node2 (CPU-only) |

### 11.6 QC 체크리스트

1. [ ] T1w → MNI 정합 품질
2. [ ] EPI → T1w 정합 품질
3. [ ] SYN-SDC 왜곡 보정 효과
4. [ ] Motion outliers (FD > 0.5mm)
5. [ ] Temporal SNR maps
6. [ ] Surface registration (if using --fs-no-reconall skip)

---

## 12. 추가 전처리 제안

### 12.1 행동 데이터 정렬

```python
import scipy.io as sio
import numpy as np

# 1. Engagement ratings 로드
beh = sio.loadmat('sitcomep1_beh.mat')
engagement_hrf = beh['engagement_hrf']  # (subjects, TRs)

# 2. fMRI 시계열과 정렬
# - 첫 29초는 minions 영상 (skip)
# - 본 영상 시작 후 engagement와 매칭
```

### 12.2 HMM 상태 시퀀스 사용

```python
# hmmoutput.mat에서 상태 시퀀스 추출
hmm = sio.loadmat('hmmoutput.mat')
state_sequence = hmm['state_sequence']  # (subjects, runs, TRs)

# BM-STATE task의 ground truth로 사용
```

### 12.3 25-parcel ROI 추출

논문에서 사용한 parcellation 재현:
- 17 cortical networks (Schaefer)
- 8 subcortical regions (FSL)

```python
# ROI time series 추출 (논문 재현용)
from nilearn import datasets
from nilearn.maskers import NiftiLabelsMasker

# 17 Yeo networks + 8 subcortical
schaefer = datasets.fetch_atlas_schaefer_2018(n_rois=100, yeo_networks=17)
# + Harvard-Oxford subcortical
```

---

## 13. SLURM 스크립트 예시

### 전체 전처리용 스크립트

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_song
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=12:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/connectome/kimbo/ds004592/logs/fmriprep_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds004592/logs/fmriprep_%A_%a.err
#SBATCH --array=1-27%4

set -e

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds004592"
OUTPUT_DIR="/storage/connectome/kimbo/ds004592/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_song"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"

# Subject ID (001-027)
SUBJECT_ID=$(printf "%03d" ${SLURM_ARRAY_TASK_ID})

# Create directories
mkdir -p ${WORK_DIR}/sub-${SUBJECT_ID}
mkdir -p ${OUTPUT_DIR}
mkdir -p $(dirname ${OUTPUT_DIR})/logs

echo "=============================================="
echo "fMRIPrep - SONG Dataset"
echo "Subject: sub-${SUBJECT_ID}"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo "=============================================="

singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}/sub-${SUBJECT_ID}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW_DIR}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 8 \
    --omp-nthreads 4 \
    --mem-mb 30000 \
    -w /work \
    --skip_bids_validation

# Cleanup
rm -rf ${WORK_DIR}/sub-${SUBJECT_ID}

echo "=============================================="
echo "Finished sub-${SUBJECT_ID}"
echo "End time: $(date)"
echo "=============================================="
```

---

## 14. 결론 및 권장사항

### SONG Dataset의 BEACON 가치

| 장점 | 설명 |
|------|------|
| **1. 다중 인지 맥락** | Movie + Task + Rest 모두 포함된 유일한 데이터셋 |
| **2. Objective attention** | gradCPT에서 behavioral ground truth |
| **3. HMM 상태 제공** | 논문에서 neural state 레이블 이미 계산 |
| **4. 풍부한 행동 데이터** | Engagement, RT, working memory 모두 제공 |
| **5. T1w 완비** | 표준 fMRIPrep 가능 (T1w 없는 데이터셋과 대조) |
| **6. 높은 시간 해상도** | TR 1.0s |

### 권장 사용 방식

| 목적 | 권장 Task |
|------|-----------|
| **표준 Baseline** | Sex Classification (균형 잡힌 클래스) |
| **Affective 평가** | Engagement Prediction |
| **Cognitive 평가** | Attention Prediction (RTV) |
| **Neural Dynamics** | State Decoding (HMM) |
| **Multi-context** | Context Classification |

### 전처리 권장

- T1w 있음 → 표준 fMRIPrep 사용
- `--use-syn-sdc` 사용 (PhaseEncodingDirection 있음)
- `--fs-no-reconall`로 시간 절약
- 12시간 시간 제한 (7 runs로 긴 편)

### 다음 단계

1. [x] 데이터셋 구조 분석
2. [ ] fMRIPrep SLURM script 작성 및 제출
3. [ ] 전처리 완료 후 QC
4. [ ] `beacon/datasets/song.py` 구현
5. [ ] Engagement Prediction Task 구현
6. [ ] Baseline 모델 평가
7. [ ] BrainJEPA, SwiFT 평가

---

## Sources

- [eLife Paper](https://elifesciences.org/articles/85487)
- [OpenNeuro ds004592](https://openneuro.org/datasets/ds004592/versions/1.0.1)
- [GitHub - neuraldynamics](https://github.com/hyssong/neuraldynamics)

---

#beacon #song #fmriprep #dataset #naturalistic #engagement #attention #hmm #neural-dynamics #2026-01-01
