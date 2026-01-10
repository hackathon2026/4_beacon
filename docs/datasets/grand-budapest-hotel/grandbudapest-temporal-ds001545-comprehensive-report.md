# Grand Budapest Hotel Temporal Learning (ds001545) Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-07
> **Dataset ID**: ds001545
> **DOI**: [10.18112/openneuro.ds001545.v1.1.1](https://doi.org/10.18112/openneuro.ds001545.v1.1.1)
> **목적**: BEACON 벤치마크용 통합 문서 (Dataset Report + EDA + Preprocessing)

---

## 목차

- [Part I: Quick Reference (빠른 참조)](#part-i-quick-reference-빠른-참조)
- [Part II: Dataset Description (데이터셋 상세)](#part-ii-dataset-description-데이터셋-상세)
- [Part III: Participant Analysis (피험자 분석)](#part-iii-participant-analysis-피험자-분석)
- [Part IV: Data Availability Check (데이터 가용성)](#part-iv-data-availability-check-데이터-가용성)
- [Part V: Experimental Design Deep Dive (실험 설계 상세)](#part-v-experimental-design-deep-dive-실험-설계-상세)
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
| **Dataset Name** | Learning Naturalistic Temporal Structure in the Posterior Medial Network |
| **Colloquial Name** | Grand Budapest Hotel / Temporal Learning |
| **OpenNeuro ID** | [ds001545](https://openneuro.org/datasets/ds001545) |
| **DOI** | [10.18112/openneuro.ds001545.v1.1.1](https://doi.org/10.18112/openneuro.ds001545.v1.1.1) |
| **License** | Not specified (assume CC0) |
| **N (Subjects)** | 30명 |
| **Age Range** | 18-33세 (mean: 23.03 ± 4.15) |
| **Sex** | Female 18명 (60%), Male 12명 (40%) |
| **Language** | English |
| **Scanner** | 3T Siemens Prisma, 64-channel head coil |
| **TR** | 1500ms (1.5s) |
| **Voxel Size** | Not specified in metadata |
| **T1w Resolution** | 1mm isotropic |
| **Runs per Subject** | 3 runs |
| **Run Duration** | ~10min (394 volumes) |
| **Total Duration** | ~30min per subject |
| **Preprocessing** | 📦 Raw (fMRIPrep 필요) |
| **Storage** | ~20 GB |
| **BIDS Version** | 1.1.1 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds001545/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds001545/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds001545/sub-*/anat/` |
| **Fieldmaps** | `/storage/connectome/kimbo/ds001545/sub-*/fmap/` |
| **Stimuli** | `/storage/connectome/kimbo/ds001545/stimuli/` |
| **Events** | `/storage/connectome/kimbo/ds001545/sub-*/func/*_events.tsv` |

### Stimuli 파일 목록

| 파일 | 크기 | 설명 |
|------|------|------|
| `cond1_run-01.mp4` | 612 MB | Counterbalancing 1, Run 1 |
| `cond1_run-02.mp4` | 611 MB | Counterbalancing 1, Run 2 |
| `cond1_run-03.mp4` | 611 MB | Counterbalancing 1, Run 3 |
| `cond2_run-01.mp4` | 680 MB | Counterbalancing 2, Run 1 |
| `cond2_run-02.mp4` | 606 MB | Counterbalancing 2, Run 2 |
| `cond2_run-03.mp4` | 606 MB | Counterbalancing 2, Run 3 |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | 이 데이터셋 | 다른 데이터셋 |
|------|------------|--------------|
| **자극 유형** | **영화 (visual + audio)** | 오디오 narrative만 |
| **연구 주제** | Temporal structure learning | Language processing |
| **Scrambling 조건** | Intact vs Scrambled | 대부분 없음 |
| **반복 노출** | 6회 반복 per clip | 대부분 1회 |
| **네트워크 초점** | Posterior Medial Network | Language network |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

이 연구는 **Posterior Medial Network (PMN)**가 시간적 구조(temporal structure)를 어떻게 학습하는지 조사했습니다. 기존 연구들은 PMN이 intact한 영화에서는 활성화되지만 scrambled 영화에서는 그렇지 않다는 것을 보여줬습니다. 이 연구는 이러한 반응이 **pre-existing schema** 때문인지, 아니면 **arbitrary temporal patterns**도 학습할 수 있는지 검증했습니다.

### 핵심 연구 질문

1. PMN은 사전 지식(schema) 없이도 시간 구조를 학습할 수 있는가?
2. Scrambled 영상도 일관되게 반복되면 "intact"처럼 처리되는가?
3. 학습은 어떤 시간 척도에서 일어나는가?

**BEACON 활용 가치**:
- **영화 자극**: 기존 오디오 narrative 데이터셋과 차별화
- **Temporal learning**: 반복 노출에 따른 학습 추적 가능
- **Condition classification**: Intact vs Scrambled 분류 task

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Mariam Aly | Columbia University (현재) |
| **공동저자** | Janice Chen | Johns Hopkins University |
| **공동저자** | Nicholas B. Turk-Browne | Yale University |
| **교신저자** | Uri Hasson | Princeton University |

### 연구 지원

- National Institutes of Health (R01MH112357-01, R01-EY021755)

### 윤리 승인

| 항목 | 내용 |
|------|------|
| IRB | Princeton University Institutional Review Board |
| 동의서 | Written informed consent obtained |

---

## 2.3 실험 설계

### Run 구성

각 피험자는 3개의 run을 수행하며, 각 run에서 3개의 다른 영화 클립을 6회씩 시청합니다.

| Run | 구성 | Duration |
|-----|------|----------|
| run-01 | 6 clips × 90s + transitions | ~10min |
| run-02 | 6 clips × 90s + transitions | ~10min |
| run-03 | 6 clips × 90s + transitions | ~10min |

### Clip 조건

| 조건 | 설명 | 반복 |
|------|------|------|
| **Intact** | 원본 영화 순서 유지 | 6회 동일 |
| **Scrambled-Fixed** | 무작위 순서, 매번 동일 | 6회 동일 순서 |
| **Scrambled-Random** | 무작위 순서, 매번 다름 | 6회 다른 순서 |

### 실험 절차

```
1. Scanner 안정화 (3 volumes 제거)
2. Countdown (6초)
3. Clip 1 (90초, 60 volumes)
4. Transition (10.5초, 7 volumes)
5. Clip 2 (90초)
... (반복)
6. Clip 6 (90초)
7. Run 종료
```

### Volume 매핑 (3 volumes 제거 후)

| Clip | Volumes | Duration |
|------|---------|----------|
| Clip 1 | 5-64 | 90s |
| Clip 2 | 71-130 | 90s |
| Clip 3 | 137-196 | 90s |
| Clip 4 | 203-262 | 90s |
| Clip 5 | 269-328 | 90s |
| Clip 6 | 335-394 | 90s |

---

## 2.4 자극 정보

| 항목 | 내용 |
|------|------|
| **영화** | The Grand Budapest Hotel (2014) |
| **감독** | Wes Anderson |
| **클립 길이** | 90초 (3개 서로 다른 장면) |
| **Segment 길이** | 2.4-5.5초 (scrambling 단위) |
| **언어** | 영어 |

### Counterbalancing

| Condition | Subjects 1-15 | Subjects 16-30 |
|-----------|---------------|----------------|
| Intact | Clip A | Clip A (동일) |
| Scrambled-Fixed | Clip C | Clip B |
| Scrambled-Random | Clip B | Clip C |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Prisma 3T |
| **Coil** | 64-channel Head Coil |
| **Institution** | Princeton Neuroscience Institute |
| **Software** | syngo MR D13D |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Gradient-echo EPI (추정) |
| **TR** | 1500ms |
| **Volumes per run** | ~397 (3 discarded → 394) |
| **PhaseEncodingDirection** | Available (fieldmaps 포함) |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE |
| **Voxel Size** | 1 × 1 × 1 mm (isotropic) |
| **TR** | 2530ms |
| **TE** | 2.67ms |
| **TI** | 1200ms |
| **Flip Angle** | 7° |
| **GRAPPA** | Factor 2 |

### Fieldmaps

| 파라미터 | 값 |
|---------|-----|
| **Type** | GRE phasediff + magnitude |
| **Purpose** | Susceptibility distortion correction |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 30명 |
| **성별** | Female 18명 (60%), Male 12명 (40%) |
| **연령** | 18-33세 (mean: 23.03, std: 4.15) |
| **손잡이** | 정보 없음 |

---

## 3.2 성별 분포 분석

```
Female (F): 18명 (60.0%)  ████████████████████████████████
Male (M):   12명 (40.0%)  ██████████████████████
──────────────────────────────────────────────────────────
Ratio:      3:2
```

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | ✅ 양호 (3:2 ratio) |
| N | ✅ 충분 (30명) |
| 권장 | **사용 가능** - balanced accuracy 권장 |

---

## 3.3 연령 분포 분석

```
Min:  18세
Max:  33세
Mean: 23.03세
Std:  4.15세
Range: 15년

Distribution:
18-20세: 8명  (26.7%)  ████████████████
21-25세: 15명 (50.0%)  ██████████████████████████████
26-30세: 4명  (13.3%)  ████████
31-35세: 3명  (10.0%)  ██████
```

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | ⚠️ 보통 (15년, 젊은 성인 집중) |
| 분포 | ⚠️ 21-25세에 집중 (50%) |
| N | ✅ 충분 (30명) |
| 권장 | **제한적 사용** - binary classification 권장 (young vs old adults) |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds001545/
├── sub-01/ ~ sub-30/
│   ├── anat/
│   │   ├── sub-XX_T1w.nii.gz
│   │   └── sub-XX_T1w.json
│   ├── func/
│   │   ├── sub-XX_task-movie_run-0[1-3]_bold.nii.gz
│   │   └── sub-XX_task-movie_run-0[1-3]_events.tsv
│   └── fmap/
│       ├── sub-XX_magnitude1.nii.gz
│       ├── sub-XX_magnitude2.nii.gz
│       ├── sub-XX_phasediff.nii.gz
│       └── *.json
├── stimuli/
│   └── cond[1-2]_run-0[1-3].mp4
├── participants.tsv
├── dataset_description.json
├── README
└── CHANGES
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | 30 | 30 | ✅ |
| T1w per subject | 1 | 1 | ✅ |
| BOLD runs per subject | 3 | 3 | ✅ |
| **Total BOLD files** | 90 | 90 | ✅ |
| Fieldmaps per subject | 3 | 3 | ✅ |
| Events files | 90 | 90 | ✅ |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | 없음 (Raw only) | ❌ |
| **fMRIPrep 필요** | Yes | 📦 |

---

## 4.4 Events 파일 구조

### 예시 (sub-01_task-movie_run-01_events.tsv)

| onset | duration | trial_type |
|-------|----------|------------|
| 6 | 90 | Intact A |
| 105 | 90 | Scramble Fix C |
| 204 | 90 | Scramble Rnd B V1 |
| 303 | 90 | Scramble Fix C |
| 402 | 90 | Intact A |
| 501 | 90 | Scramble Rnd B V2 |

### 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `onset` | int | 초 (s) | 클립 시작 시점 (3 volumes 제거 후 기준) |
| `duration` | int | 초 (s) | 클립 길이 (항상 90초) |
| `trial_type` | str | - | 조건 + 클립 ID + 반복 버전 |

### trial_type 파싱

| trial_type | 조건 | 클립 | 반복 |
|------------|------|------|------|
| `Intact A` | Intact | A | - |
| `Scramble Fix C` | Scrambled-Fixed | C | - |
| `Scramble Rnd B V1` | Scrambled-Random | B | Version 1 |
| `Scramble Rnd B V2` | Scrambled-Random | B | Version 2 |

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data | ~20 GB |
| Stimuli (mp4) | ~3.7 GB |
| Derivatives (예상) | ~40 GB (fMRIPrep 후) |
| **Total (예상)** | **~60 GB** |

---

# Part V: Experimental Design Deep Dive (실험 설계 상세)

## 5.1 Temporal Structure Learning 패러다임

### 핵심 아이디어

Posterior Medial Network (PMN)는 시간적으로 일관된 정보를 통합합니다. 이 연구는 PMN이:
- **Intact 영상**: 즉시 시간 구조에 동기화
- **Scrambled-Fixed**: 반복을 통해 점진적으로 시간 구조 학습
- **Scrambled-Random**: 일관된 구조 없어 학습 불가

### 분석 방법론

| 분석 | 목적 | 결과 |
|------|------|------|
| **Intra-Subject Correlation (ISC)** | 같은 피험자 내 반복 간 일관성 | Scrambled-Fixed에서 증가 |
| **Inter-Subject Correlation** | 피험자 간 neural response 유사성 | Intact > Scrambled |
| **Functional Coupling** | PMN 내 영역 간 연결성 | 학습에 따라 증가 |

---

## 5.2 Posterior Medial Network 정의

### 핵심 ROIs

| 영역 | 약어 | 역할 |
|------|------|------|
| **Precuneus** | PrC | 시공간 통합, 기억 검색 |
| **Posterior Cingulate Cortex** | PCC | 자기 참조, default mode |
| **Angular Gyrus** | AG | 의미 통합, episodic memory |
| **Hippocampus** | HPC | 기억 형성, 시간 순서 부호화 |

### BEACON 활용

- ROI-based 분석 가능 (Schaefer400 atlas 활용)
- Network-level feature 추출
- Condition classification에서 PMN 활성화 패턴 중요

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 영화 자극 (Visual + Audio)

### 설명

기존 BEACON 데이터셋은 대부분 **오디오 narrative** (Le Petit Prince, Narratives, UT Austin)를 사용합니다. 이 데이터셋은 **영화**를 사용하여 시각 + 청각 통합 처리를 연구할 수 있습니다.

| 데이터셋 | 자극 유형 | Modality |
|----------|----------|----------|
| **ds001545** | **영화 (Grand Budapest Hotel)** | **Visual + Audio** |
| Le Petit Prince | 오디오북 | Audio only |
| Narratives | 팟캐스트 | Audio only |
| UT Austin | 라디오 스토리 | Audio only |
| Sherlock | TV 에피소드 | Visual + Audio |

### BEACON 가치

- **Cross-modal integration**: 시각-청각 통합 처리 연구
- **Visual feature prediction**: 영상 특성 (motion, faces, scenes) 예측
- **Multi-sensory encoding**: 영화 경험의 다감각적 표상

---

## 6.2 Scrambling 패러다임

### 설명

**Scrambled vs Intact** 비교는 시간 구조의 중요성을 보여줍니다:
- Intact: 정상적인 시간 흐름
- Scrambled: 같은 content, 다른 순서

### BEACON Task 가능성

```python
# Condition Classification Task
conditions = {
    0: "Intact",
    1: "Scrambled-Fixed",
    2: "Scrambled-Random"
}

# Input: fMRI timeseries for one 90s clip
# Output: Condition label (0, 1, or 2)
```

---

## 6.3 반복 노출 설계

### 설명

각 클립이 **6회 반복**되므로:
- **Learning trajectory 추적**: 1회차 vs 6회차 비교
- **Noise ceiling 계산**: 반복 간 일관성으로 신뢰도 추정
- **Pattern similarity 분석**: 학습에 따른 neural pattern 변화

### BEACON 활용

```python
# Repetition Analysis
def analyze_learning(fmri_data, repetition_idx):
    """
    Track neural pattern changes across repetitions.

    Args:
        fmri_data: (90_seconds × voxels) per repetition
        repetition_idx: 1-6

    Returns:
        Pattern similarity to previous repetitions
    """
    pass
```

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ✅, BM-AGE ⚠️ | - |
| **Condition** | **BM-TEMPORAL-CONDITION** ⭐ | - |
| **Learning** | **BM-REPETITION-PREDICTION** ⭐ | - |
| **Visual** | - | BM-MOTION*, BM-SCENE* |

⭐: 이 데이터셋 고유 task
*: 영화에서 추출 필요

---

## 7.2 제안 Tasks

### BM-SEX: Sex Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Female=0, Male=1) |
| **Input** | Temporal mean of 3 runs |
| **Metric** | Balanced Accuracy |
| **난이도** | Medium |
| **권장** | ✅ 사용 가능 (N=30, 60/40 split) |

---

### BM-TEMPORAL-CONDITION: Condition Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | 3-class (Intact, Scrambled-Fixed, Scrambled-Random) |
| **Input** | fMRI timeseries for one 90s clip (60 volumes) |
| **Metric** | Balanced Accuracy, F1-macro |
| **난이도** | Medium-Hard |
| **과학적 가치** | PMN이 시간 구조를 어떻게 표상하는지 |

```python
# Implementation hint
from sklearn.preprocessing import LabelEncoder

# Parse trial_type from events.tsv
def get_condition_label(trial_type):
    if trial_type.startswith("Intact"):
        return 0
    elif trial_type.startswith("Scramble Fix"):
        return 1
    elif trial_type.startswith("Scramble Rnd"):
        return 2

# Data shape: (n_samples, 60_volumes, n_voxels)
# Labels: 0, 1, or 2
```

---

### BM-REPETITION-PREDICTION: Learning State Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Regression: Repetition number (1-6) |
| **Input** | fMRI timeseries for Scrambled-Fixed condition |
| **Metric** | Correlation, MSE |
| **난이도** | Hard |
| **과학적 가치** | Neural 학습 상태 추론 |

```python
# For Scrambled-Fixed clips only
# Input: fMRI from a specific repetition
# Output: Predict which repetition (1-6)

# Hypothesis: Later repetitions show more "intact-like" patterns
```

---

### BM-CLIP-IDENTITY: Clip Identification

| 항목 | 내용 |
|------|------|
| **Target** | 3-class (Clip A, B, or C) |
| **Input** | fMRI timeseries |
| **Metric** | Accuracy |
| **난이도** | Medium |
| **과학적 가치** | Content-specific neural representations |

---

## 7.3 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-SEX** | 기본 task, N 충분 | Easy |
| 2 | **BM-TEMPORAL-CONDITION** | 데이터셋 핵심 가치, 고유 task | Medium |
| 3 | **BM-CLIP-IDENTITY** | Content representation 연구 | Medium |
| 4 | BM-REPETITION-PREDICTION | 학습 연구, 난이도 높음 | Hard |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 필요 사항

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 권장 |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **SDC** | `--use-syn-sdc` (phasediff fieldmaps 사용 가능) |
| **FreeSurfer** | `--fs-no-reconall` (빠른 처리) |

---

## 8.2 fMRIPrep 스크립트

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_grandbudapest
#SBATCH --nodes=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=115G
#SBATCH --time=48:00:00
#SBATCH --partition=node2

SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
BIDS_DIR="/storage/connectome/kimbo/ds001545"
OUTPUT_DIR="/storage/connectome/kimbo/ds001545/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing/ds001545"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
TEMPLATEFLOW="/scratch/connectome/kimbo/templateflow"

singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 32 \
    --omp-nthreads 8 \
    --mem-mb 115000 \
    -w /work \
    --skip_bids_validation
```

---

## 8.3 Volume Trimming

README에 따라 **처음 3 volumes**를 제거해야 합니다:

```python
def trim_volumes(bold_data, n_discard=3):
    """
    Remove first n volumes for T1 equilibration.

    Args:
        bold_data: (T, X, Y, Z) or (T, voxels)
        n_discard: Number of volumes to discard (default: 3)

    Returns:
        Trimmed data
    """
    return bold_data[n_discard:]
```

---

## 8.4 Event Timing Alignment

```python
def get_clip_volumes(run_data, clip_idx, tr_s=1.5):
    """
    Extract volumes for a specific clip.

    Args:
        run_data: Full run data (after discarding 3 volumes)
        clip_idx: 1-6
        tr_s: TR in seconds

    Returns:
        Clip data (60 volumes)

    Volume mapping (after 3-volume discard):
        Clip 1: 5-64
        Clip 2: 71-130
        Clip 3: 137-196
        Clip 4: 203-262
        Clip 5: 269-328
        Clip 6: 335-394
    """
    clip_starts = {
        1: 5, 2: 71, 3: 137, 4: 203, 5: 269, 6: 335
    }
    start = clip_starts[clip_idx]
    return run_data[start:start+60]  # 60 volumes = 90 seconds
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

| 항목 | **Grand Budapest (ds001545)** | **Sherlock** | **Narratives** |
|------|------------------------------|--------------|----------------|
| **N** | 30 | 16 | 345 |
| **자극** | 영화 (90s clips) | TV (50min) | 오디오 |
| **TR** | 1.5s | 1.5s | 1.5s |
| **조건** | Intact/Scrambled | Single viewing | Story-specific |
| **반복** | 6회 | 1회 | 1회 |
| **네트워크** | Posterior Medial | Default Mode | Language |
| **fMRIPrep** | 필요 | 필요 | 제공됨 |

### 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| **Scrambling** | BEACON 유일의 temporal scrambling 패러다임 |
| **반복 학습** | 6회 반복으로 학습 추적 가능 |
| **영화 자극** | Sherlock 외 유일한 영화 데이터셋 |
| **조건 비교** | 같은 content의 다른 시간 구조 비교 |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: 데이터 다운로드

- [x] OpenNeuro에서 다운로드
- [x] 파일 구조 확인
- [x] participants.tsv 확인

## Phase 2: fMRIPrep 전처리

- [ ] fMRIPrep 스크립트 작성
- [ ] SDC 옵션 결정 (fieldmaps 사용)
- [ ] 30명 전체 전처리 실행
- [ ] QC 확인

## Phase 3: Dataset Class 구현

- [ ] `beacon/datasets/grandbudapest.py` 생성
- [ ] `GrandBudapestDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("grandbudapest")`
- [ ] `load_fmri()`: 전처리된 데이터 로딩
- [ ] `load_events()`: Events 파일 파싱
- [ ] `get_clip_data()`: 클립별 데이터 추출

## Phase 4: Scalar Tasks

- [ ] BM-SEX task 구현
- [ ] BM-TEMPORAL-CONDITION task 구현
- [ ] Baseline 측정 (pca_ridge)

## Phase 5: Documentation

- [ ] DATASETS.md 상태 업데이트 (📦 → ✅)
- [ ] TASKS.md에 새 task 추가
- [ ] schemas.py 업데이트 (Web UI용)

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Aly, M., Chen, J., Turk-Browne, N. B., & Hasson, U. (2018). Learning Naturalistic Temporal Structure in the Posterior Medial Network. *Journal of Cognitive Neuroscience*, 30(9), 1345-1365. https://doi.org/10.1162/jocn_a_01308

## PubMed

- **PubMed ID**: [30004848](https://pubmed.ncbi.nlm.nih.gov/30004848/)

## OpenNeuro 링크

- **ds001545**: https://openneuro.org/datasets/ds001545

## 인용 형식

```bibtex
@article{aly2018learning,
  title={Learning Naturalistic Temporal Structure in the Posterior Medial Network},
  author={Aly, Mariam and Chen, Janice and Turk-Browne, Nicholas B and Hasson, Uri},
  journal={Journal of Cognitive Neuroscience},
  volume={30},
  number={9},
  pages={1345--1365},
  year={2018},
  publisher={MIT Press},
  doi={10.1162/jocn_a_01308}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-07
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 ds001545 통합 문서화
