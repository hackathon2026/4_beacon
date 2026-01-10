# Game of Thrones Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds004848
> **DOI**: doi:10.18112/openneuro.ds004848.v1.0.1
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
| **Dataset Name** | Game of Thrones - A naturalistic viewing dataset |
| **OpenNeuro ID** | [ds004848](https://openneuro.org/datasets/ds004848) |
| **DOI** | [doi:10.18112/openneuro.ds004848.v1.0.1](https://doi.org/10.18112/openneuro.ds004848.v1.0.1) |
| **License** | CC0 |
| **N (Subjects)** | 73 (Control: 45, DP: 28) |
| **Age Range** | Unknown (확인 필요) |
| **Sex Distribution** | Unknown (확인 필요) |
| **Language** | English (Game of Thrones TV series) |
| **Scanner** | 3T Siemens Prisma |
| **Coil** | 64-channel Head/Neck (HeadNeck_64) |
| **TR** | 2.0s |
| **TE** | 30ms |
| **Flip Angle** | 80° |
| **Voxel Size** | 3mm isotropic (SliceThickness: 3mm) |
| **Multiband** | Factor 2 |
| **Runs per Subject** | 2 (GoT movie + localiser) |
| **Movie Duration** | ~12분 58초 (50-117초 clips, 여러 개) |
| **Localiser Duration** | ~3분 (face/scene/scrambled blocks) |
| **Preprocessing** | 📦 Raw (fMRIPrep 필요) |
| **Storage** | ~20 GB (거의 완료, 1개 파일 남음) |
| **BIDS Version** | 1.8.0 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds004848/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds004848/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds004848/sub-*/anat/` |
| **Fieldmaps** | `/storage/connectome/kimbo/ds004848/sub-*/fmap/` |
| **Derivatives** | `/storage/connectome/kimbo/ds004848/derivatives/` (확인 필요) |
| **Behavioral** | `/storage/connectome/kimbo/ds004848/behavioural_measures.tsv` |

### Annotation 파일 목록

| 파일 | 크기 | 행 수 | 설명 |
|------|------|-------|------|
| `behavioural_measures.tsv` | ~수 KB | 73 | PI20, CFMT, GoT Quiz scores |
| `participants.tsv` | ~2 KB | 73 | Group (Control/DP), Familiarity (Familiar/Unfamiliar) |
| `slice_timings.tsv` | ~수 KB | - | Slice timings (milliseconds) |
| `sub-*_task-localiser_events.tsv` | 각 ~수 KB | ~20 | Localiser trial onsets (face/scene/scrambled) |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | Game of Thrones | 다른 데이터셋 |
|------|----------------|--------------|
| **Patient Population** | ⭐ Developmental Prosopagnosia (DP) | 대부분 정상 인구 |
| **Group Comparison** | Control vs DP | Patient group 없는 경우 많음 |
| **Familiarity Condition** | ⭐ Familiar vs Unfamiliar | 대부분 familiarity 조건 없음 |
| **Face Perception Focus** | ⭐ 얼굴 인식 연구 중심 | 일반적 naturalistic viewing |
| **Localiser Included** | ✅ Face/Scene localiser | 대부분 localiser 없음 |
| **Behavioral Measures** | PI20, CFMT, GoT Quiz | 제한적 또는 없음 |
| **Quiz-based Familiarity** | ⭐ 3가지 질문 타입 (Face/Scene/Narrative) | 대부분 self-report |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

Game of Thrones 데이터셋은 **발달성 안면인식장애(Developmental Prosopagnosia, DP)**와 정상 인구(Control)를 비교하여, 자연스러운 영상 시청 중 얼굴 인식과 친숙도(familiarity)가 뇌 기능 연결성에 미치는 영향을 연구하기 위해 구축되었습니다.

### 핵심 연구 질문

1. **Face Perception in Naturalistic Viewing**: 자연스러운 영상 시청 중 얼굴 처리 과정은?
2. **Familiarity Effect**: 친숙한 캐릭터/장면에 대한 뇌 반응 차이는?
3. **DP vs Control**: 안면인식장애 그룹과 정상 그룹의 뇌 활동 차이는?
4. **Functional Connectivity**: 친숙도가 시각과 비시각 영역 간 연결성에 미치는 영향은?

### 핵심 발견 (Noad et al. 2024)

- **Familiarity enhances connectivity**: 친숙도가 시각 영역과 비시각 영역 간 기능 연결성 향상
- **Face-selective regions**: FFA, OFA 등 얼굴 선택적 영역의 친숙도 효과
- **DP differences**: 안면인식장애 그룹에서 친숙도 효과 감소

**BEACON 활용 가치**:
- **Patient Population**: 안면인식장애 그룹 포함 (BEACON 내 유일)
- **Familiarity Condition**: 친숙도 조건 (BEACON 내 드뭄)
- **Face Perception**: 얼굴 인식 관련 뇌 영역 연구
- **Localiser**: Face/Scene ROI 정의 가능 (분석에 유용)
- **Behavioral Validation**: PI20, CFMT, GoT Quiz로 행동 측정 검증

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Kira Noad | University of York |
| **공동저자** | David M. Watson | University of York |
| **교신저자** | Timothy J. Andrews | University of York, York Neuroimaging Centre |

### 연구 기관

- **University of York**: 영국 요크 대학교
- **York Neuroimaging Centre (YNIC)**: 요크 뇌영상센터

### 윤리 승인

| 승인 기관 | 내용 |
|----------|------|
| York Neuroimaging Centre Ethics Committee | University of York 윤리위원회 승인 |
| 모든 참가자 | 서면 동의 |

---

## 2.3 실험 설계

### 전체 구조

```
Session (1 session):
├─ T1w 구조 영상 촬영
├─ Fieldmaps (magnitude, phase difference)
├─ Task 1: Game of Thrones movie watching (~13분)
└─ Task 2: Category localiser (~3분, face/scene/scrambled)
```

### Task 1: Game of Thrones Movie Watching

| 특징 | 내용 |
|------|------|
| **Stimuli** | Game of Thrones TV series clips |
| **Format** | Audiovisual clips (시청각) |
| **Number of Clips** | 여러 개 (정확한 수 확인 필요) |
| **Clip Duration** | 50-117초 (clips vary) |
| **Total Duration** | 12분 58초 |
| **Condition** | Passive viewing (수동 시청) |

### Task 2: Category Localiser

| 특징 | 내용 |
|------|------|
| **Purpose** | Face-selective and Scene-selective ROI 정의 |
| **Conditions** | 3 conditions: Face, Scene, Scrambled |
| **Trial Duration** | 3초 per trial |
| **Block Design** | Alternating blocks (face/scene/scrambled) |
| **Total Duration** | ~3분 (추정, 20 trials × 3s + ISI) |

### Localiser Block Structure

```
Trial structure (from events.tsv):
- Face block: 3초 (face images)
- Scene block: 3초 (scene images)
- Scrambled block: 3초 (phase-scrambled face images)
- ISI: 6초 (inter-stimulus interval)
```

---

## 2.4 자극 정보: Game of Thrones TV Series

### TV Series 정보

| 항목 | 내용 |
|------|------|
| **Title** | Game of Thrones (HBO TV series) |
| **Genre** | Fantasy drama |
| **Language** | English |
| **Duration** | 50-117초 clips × 여러 개 = ~12분 58초 |
| **Content** | 다양한 캐릭터, 장면, 서사적 내용 |

### Familiarity 조건

| 조건 | 설명 | N |
|------|------|---|
| **Familiar** | Game of Thrones를 이전에 시청한 경험이 있음 | 36 |
| **Unfamiliar** | Game of Thrones를 이전에 시청한 경험이 없음 | 37 |

### Quiz-based Familiarity Assessment

**Game of Thrones Quiz**:
- **Overall Quiz Score**: 전체 퀴즈 점수 (%)
- **Face Questions**: 캐릭터 얼굴 사진을 보고 이름/정보 제공 (예: "Jon Snow")
- **Scene Questions**: 장면 사진을 보고 장소 이름/정보 제공 (예: "King's Landing")
- **Narrative Questions**: 4지선다 서사 질문 (예: "Which character was Lord of Winterfell...")

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Prisma 3T |
| **Coil** | 64-channel Head/Neck (HeadNeck_64) |
| **Institution** | York Neuroimaging Centre, University of York |
| **Software** | syngo MR E11 |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Multiband EPI |
| **TR** | 2000ms (2.0s) |
| **TE** | 30ms |
| **Flip Angle** | 80° |
| **Voxel Size** | 3 × 3 × 3 mm |
| **Slice Thickness** | 3mm |
| **Spacing Between Slices** | 3mm |
| **Base Resolution** | 80 × 80 |
| **Slices** | 60 (추정, multiband factor 2) |
| **Multiband Factor** | 2 |
| **Phase Encoding Direction** | j- (anterior-posterior) |
| **Partial Fourier** | 1 (100%) |
| **Bandwidth** | 2500 Hz/pixel |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE (추정) |
| **Voxel Size** | 1mm isotropic (표준) |

### Fieldmaps

| 타입 | 설명 |
|------|------|
| **Magnitude** | Fieldmap magnitude images |
| **Phase Difference** | Phase difference images |
| **Purpose** | Susceptibility distortion correction (SDC) |

**⚠️ 주의**: sub-DP15는 fieldmap과 localiser가 없음 (시간 제약)

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 73명 |
| **Group** | Control 45명 (61.6%), DP 28명 (38.4%) |
| **Familiarity** | Familiar 36명 (49.3%), Unfamiliar 37명 (50.7%) |
| **Age** | Unknown (확인 필요) |
| **Sex** | Unknown (확인 필요) |
| **Handedness** | Unknown (확인 필요) |
| **Language** | 영어 모국어 화자 (추정) |

---

## 3.2 Group 분포 분석 (Control vs DP)

```
Control:  45명 (61.6%)  ████████████████████████████████░░░░░░░░
DP:       28명 (38.4%)  ██████████████████░░░░░░░░░░░░░░░░░░░░░░
────────────────────────────────────────────────────────────
Ratio:    1.61:1 (Control:DP)
```

### Group 설명

| Group | 설명 | N | % |
|-------|------|---|--|
| **Control** | 정상 인구 (neurologically healthy controls) | 45 | 61.6% |
| **DP** | 발달성 안면인식장애 (Developmental Prosopagnosia) | 28 | 38.4% |

### Developmental Prosopagnosia (DP)

**정의**:
- 선천적 또는 발달 과정에서 발생한 안면인식 능력 저하
- 뇌 손상 없이 발생 (acquired prosopagnosia와 구분)
- 일반적으로 다른 인지 능력은 정상

**진단 기준**:
- **PI20**: Prosopagnosia Index 20 (≥70점, 높을수록 prosopagnosia 증상)
- **CFMT**: Cambridge Face Memory Test (≤65%, 낮을수록 얼굴 기억 능력 저하)

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Patient Population** | BEACON 내 유일한 안면인식장애 그룹 |
| **Clinical Translation** | 안면인식장애 연구의 translational value |
| **Group Comparison** | Control vs DP 비교 연구 |

---

## 3.3 Familiarity 분포 분석

```
Familiar:   36명 (49.3%)  ████████████████████████████░░░░░░░░
Unfamiliar: 37명 (50.7%)  ██████████████████████████████░░░░░░░░
────────────────────────────────────────────────────────────
Ratio:      0.97:1 (Familiar:Unfamiliar) - 거의 완벽한 균형
```

### Familiarity × Group 분포

| Group | Familiar | Unfamiliar | Total |
|-------|----------|------------|-------|
| **Control** | 23명 (51.1%) | 22명 (48.9%) | 45명 |
| **DP** | 13명 (46.4%) | 15명 (53.6%) | 28명 |
| **Total** | 36명 (49.3%) | 37명 (50.7%) | 73명 |

**특징**:
- **거의 완벽한 균형**: Familiar vs Unfamiliar (49.3% vs 50.7%)
- **Group 간 균형**: Control와 DP 모두 비슷한 familiarity 분포

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Familiarity Condition** | BEACON 내 드문 familiarity 조건 |
| **Balanced Design** | Familiar vs Unfamiliar 거의 완벽한 균형 |
| **Quiz-based Assessment** | 객관적 familiarity 측정 (self-report 아님) |

---

## 3.4 Behavioral Measures 분석

### PI20 (Prosopagnosia Index)

| 통계량 | 값 |
|--------|-----|
| **N** | 28명 (DP group only) |
| **Mean** | 79.96 |
| **Std** | 8.00 |
| **Min** | 54.00 |
| **Max** | 92.00 |
| **Range** | 38점 |

**설명**:
- **20-item questionnaire**: 안면인식장애 증상 자가 보고
- **점수 범위**: 0-100 (높을수록 prosopagnosia 증상)
- **Cut-off**: ≥70점 (prosopagnosia 가능성)
- **측정**: DP group만 (28명)

**Missing Data**: 45명 (Control group는 PI20 측정 안 함)

---

### CFMT (Cambridge Face Memory Test)

| 통계량 | 값 |
|--------|-----|
| **N** | 53명 (28 DP + 25 Control) |
| **Mean** | 63.07% |
| **Std** | 15.96% |
| **Min** | 27.80% |
| **Max** | 97.20% |
| **Range** | 69.4% |

**설명**:
- **Objective test**: 얼굴 기억 능력 객관적 측정
- **점수**: 백분율 정확도 (%)
- **측정**: 
  - DP group: 28명 모두
  - Control group: 25명 (약 56%)

**Missing Data**: 20명 (Control group 중 20명은 CFMT 측정 안 함)

**Group별 CFMT** (추정):
- **DP group**: 평균 낮음 (prosopagnosia 증상)
- **Control group**: 평균 높음 (정상 얼굴 인식 능력)

---

### Game of Thrones Quiz

| 통계량 | Overall | Face | Scene | Narrative |
|--------|---------|------|-------|-----------|
| **N** | 73 | 73 | 73 | 73 |
| **Mean** | (확인 필요) | (확인 필요) | 30.59% | 53.23% |
| **Std** | (확인 필요) | (확인 필요) | 40.35% | 39.16% |
| **Min** | 0% | 0% | 0% | 0% |
| **Max** | 100% | 100% | 100% | 100% |

**Question Types**:

1. **Face Questions**:
   - 캐릭터 얼굴 사진 → 이름/정보 제공
   - 예: "Jon Snow", "Daenerys Targaryen"

2. **Scene Questions**:
   - 장면 사진 → 장소 이름/정보 제공
   - 예: "King's Landing", "Winterfell"

3. **Narrative Questions**:
   - 4지선다 서사 질문
   - 예: "Which character was Lord of Winterfell and was beheaded at the end of Season 1?"

**Familiarity Assessment**:
- **Familiar**: 높은 quiz 점수 (특히 Face, Scene)
- **Unfamiliar**: 낮은 quiz 점수 (특히 Face, Scene)

**특징**:
- **Scene Questions**: 평균 점수 낮음 (30.59%), 높은 변동성
- **Narrative Questions**: 평균 점수 중간 (53.23%), 높은 변동성

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds004848/
├── sub-control01/ ~ sub-control45/ (45 Control subjects)
├── sub-DP01/ ~ sub-DP28/ (28 DP subjects, 총 73명)
│   ├── anat/
│   │   ├── sub-*_T1w.nii.gz
│   │   └── sub-*_T1w.json
│   ├── fmap/
│   │   ├── sub-*_magnitude1.nii.gz
│   │   ├── sub-*_magnitude2.nii.gz
│   │   ├── sub-*_phasediff.nii.gz
│   │   └── sub-*_phasediff.json
│   └── func/
│       ├── sub-*_task-GoT_bold.nii.gz
│       ├── sub-*_task-GoT_bold.json
│       ├── sub-*_task-localiser_bold.nii.gz
│       ├── sub-*_task-localiser_bold.json
│       └── sub-*_task-localiser_events.tsv
├── behavioural_measures.tsv
├── participants.tsv
├── participants.json
├── dataset_description.json
├── slice_timings.tsv
├── fsl_slice_timings.txt
├── README
└── CHANGES
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects (Total) | 73 | 73 | ✅ |
| Control subjects | 45 | 45 | ✅ |
| DP subjects | 28 | 28 | ✅ |
| T1w per subject | 1 | 1 | ✅ |
| GoT run per subject | 1 | 1 | ✅ |
| Localiser run per subject | 1 | 1 | ⚠️ (sub-DP15 제외) |
| Fieldmaps per subject | 1 set | 1 set | ⚠️ (sub-DP15 제외) |
| **Total T1w files** | 73 | 73 | ✅ |
| **Total GoT BOLD files** | 73 | 73 | ✅ |
| **Total Localiser BOLD files** | 73 | 72 | ⚠️ (sub-DP15 제외) |
| **Total Fieldmap sets** | 73 | 72 | ⚠️ (sub-DP15 제외) |

### Missing Data

| Subject | Missing | 이유 |
|---------|---------|------|
| sub-DP15 | Localiser, Fieldmaps | 시간 제약 (time constraints) |

**⚠️ 주의**: sub-DP15는 localiser와 fieldmaps가 없으므로:
- Localiser-based ROI 정의 불가
- SDC (susceptibility distortion correction) 시 제한적

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | (확인 필요) | ⚠️ |
| **fMRIPrep** | ❌ 없음 | 📦 필요 |
| **Output Space** | N/A | - |
| **Subjects** | 0/73 | ❌ |

⚠️ **fMRIPrep 전처리 필요**

---

## 4.4 Annotation 파일 상태

### Behavioral Measures

| 파일 | 행 수 | 컬럼 | Status |
|------|-------|------|--------|
| `behavioural_measures.tsv` | 73 | 9 | ✅ 완료 |

**컬럼**:
- `Subject`: Subject ID
- `Group`: Control / DP
- `Familiarity`: Familiar / Unfamiliar
- `PI20`: Prosopagnosia Index (28명만, 45명 missing)
- `CFMT (%)`: Cambridge Face Memory Test (53명만, 20명 missing)
- `Quiz - Overall (%)`: 전체 퀴즈 점수 (73명)
- `Quiz - Face (%)`: 얼굴 질문 점수 (73명)
- `Quiz - Scene (%)`: 장면 질문 점수 (73명)
- `Quiz - Narrative (%)`: 서사 질문 점수 (73명)

### Localiser Events

| 파일 | 형식 | 설명 |
|------|------|------|
| `sub-*_task-localiser_events.tsv` | TSV | Localiser trial onsets (face/scene/scrambled) |

**데이터 구조**:
```csv
onset	duration	trial_type
0	3	face
9	3	scene
18	3	scram
27	3	face
...
```

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data (전체) | ~20 GB |
| Derivatives (예상, fMRIPrep 후) | ~15-20 GB |
| **Total (예상)** | **~35-40 GB** |

**참고**: DATASETS.md에 따르면 Raw 20GB, 1개 파일 남음 (거의 완료)

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 PI20 (Prosopagnosia Index)

### 데이터 구조

```csv
Subject	Group	PI20
sub-DP01	DP	80.5
sub-DP02	DP	85.0
...
```

### 컬럼 설명

| 컬럼 | 타입 | 범위 | 설명 |
|------|------|------|------|
| `PI20` | float | 0-100 | Prosopagnosia Index 점수 |

### 기술 통계

| 통계량 | PI20 |
|--------|------|
| Count | 28 (DP group only) |
| Mean | 79.96 |
| Std | 8.00 |
| Min | 54.00 |
| Max | 92.00 |
| Missing | 45 (Control group) |

### 과학적 의미

**Prosopagnosia Index (PI20)**:
- **20-item questionnaire**: 안면인식장애 증상 자가 보고
- **측정**: 얼굴 인식의 어려움, 일상생활 영향
- **Cut-off**: ≥70점 (prosopagnosia 가능성)
- **Validation**: CFMT와 높은 상관

**DP Group 특성**:
- Mean 79.96: 높은 점수 (prosopagnosia 증상 확인)
- Range 54-92: 개인차 존재

### BEACON Task 변환

```python
# BM-PI20: Prosopagnosia Index regression (DP group only)
from beacon.tasks import PI20RegressionTask

task = PI20RegressionTask(
    dataset=GameOfThronesDataset(),
    group_filter='DP'  # DP group만 사용 (N=28)
)
```

---

## 5.2 CFMT (Cambridge Face Memory Test)

### 데이터 구조

```csv
Subject	Group	CFMT (%)
sub-control01	Control	73.6
sub-DP01	DP	27.8
...
```

### 컬럼 설명

| 컬럼 | 타입 | 범위 | 설명 |
|------|------|------|------|
| `CFMT (%)` | float | 0-100 | Cambridge Face Memory Test 정확도 (%) |

### 기술 통계

| 통계량 | CFMT (%) |
|--------|----------|
| Count | 53 (28 DP + 25 Control) |
| Mean | 63.07% |
| Std | 15.96% |
| Min | 27.80% |
| Max | 97.20% |
| Missing | 20 (Control group 일부) |

### 과학적 의미

**Cambridge Face Memory Test (CFMT)**:
- **Objective test**: 얼굴 기억 능력 객관적 측정
- **Procedure**: 학습 얼굴 → 테스트 얼굴 매칭
- **Validation**: Prosopagnosia 진단에 사용 (Duchaine & Nakayama 2006)

**Group별 예상 분포**:
- **DP group**: 낮은 점수 (평균 ~30-50%, prosopagnosia 증상)
- **Control group**: 높은 점수 (평균 ~70-90%, 정상)

### BEACON Task 변환

```python
# BM-CFMT: CFMT score regression
from beacon.tasks import CFMTRegressionTask

task = CFMTRegressionTask(
    dataset=GameOfThronesDataset(),
    group_filter=None  # All subjects (N=53, 20명 missing)
)
```

---

## 5.3 Game of Thrones Quiz

### 데이터 구조

```csv
Subject	Group	Quiz - Overall (%)	Quiz - Face (%)	Quiz - Scene (%)	Quiz - Narrative (%)
sub-control01	Control	93.33	100.0	100.0	100.0
sub-control02	Control	70.0	81.82	0.0	85.71
...
```

### 컬럼 설명

| 컬럼 | 타입 | 범위 | 설명 |
|------|------|------|------|
| `Quiz - Overall (%)` | float | 0-100 | 전체 퀴즈 점수 (%) |
| `Quiz - Face (%)` | float | 0-100 | 얼굴 질문 점수 (%) |
| `Quiz - Scene (%)` | float | 0-100 | 장면 질문 점수 (%) |
| `Quiz - Narrative (%)` | float | 0-100 | 서사 질문 점수 (%) |

### 기술 통계

| 통계량 | Overall | Face | Scene | Narrative |
|--------|---------|------|-------|-----------|
| Count | 73 | 73 | 73 | 73 |
| Mean | (확인 필요) | (확인 필요) | 30.59% | 53.23% |
| Std | (확인 필요) | (확인 필요) | 40.35% | 40.36% |
| Min | 0% | 0% | 0% | 0% |
| Max | 100% | 100% | 100% | 100% |
| Missing | 0 | 0 | 0 | 0 |

### Question Type별 특징

#### Face Questions

| 통계량 | 값 |
|--------|-----|
| Mean | (확인 필요) |
| Std | (확인 필요) |
| **특징** | Familiar group: 높음, Unfamiliar group: 낮음 |

**과학적 의미**:
- **Face recognition**: 얼굴 인식 능력 + 친숙도
- **Familiarity effect**: 친숙한 캐릭터 얼굴 인식 능력

#### Scene Questions

| 통계량 | 값 |
|--------|-----|
| Mean | 30.59% |
| Std | 40.35% |
| **특징** | 가장 낮은 평균 점수, 높은 변동성 |

**과학적 의미**:
- **Scene recognition**: 장면/장소 인식
- **High variance**: 개인차 크음 (0-100%)
- Familiar group에서도 낮을 수 있음 (장소 기억 어려움)

#### Narrative Questions

| 통계량 | 값 |
|--------|-----|
| Mean | 53.23% |
| Std | 39.16% |
| **특징** | 중간 평균, 높은 변동성 |

**과학적 의미**:
- **Story knowledge**: 서사적 지식 (얼굴/장면과 독립적)
- **Familiarity indicator**: 친숙도 측정 (얼굴/장면보다 덜 직접적)

### Familiarity Classification

**Familiar vs Unfamiliar 구분**:
- **Familiar**: 높은 quiz 점수 (특히 Face, Scene)
- **Unfamiliar**: 낮은 quiz 점수 (특히 Face, Scene)

**⚠️ 주의**: participants.tsv의 Familiarity는 quiz 점수 기반으로 할당된 것으로 추정 (확인 필요)

---

## 5.4 Localiser Events

### 데이터 구조

```csv
onset	duration	trial_type
0	3	face
9	3	scene
18	3	scram
27	3	face
...
```

### 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `onset` | float | seconds | Trial 시작 시간 (task 시작 기준) |
| `duration` | float | seconds | Trial 지속 시간 (3초) |
| `trial_type` | string | - | Condition (face/scene/scrambled) |

### Trial Types

| Type | 설명 | 목적 |
|------|------|------|
| `face` | 얼굴 이미지 | Face-selective ROI 정의 (FFA, OFA) |
| `scene` | 장면 이미지 | Scene-selective ROI 정의 (PPA, RSC) |
| `scram` | Phase-scrambled 얼굴 | Control condition (baseline) |

### Localiser Design

**Block Design**:
- Trial duration: 3초
- ISI: 6초 (inter-stimulus interval)
- Total trials: ~20 trials (확인 필요)
- Total duration: ~3분

### BEACON 활용

**ROI Definition**:
```python
# Localiser 데이터로 ROI 정의
from beacon.preprocessing import LocaliserROI

roi_extractor = LocaliserROI(
    localiser_file='sub-*_task-localiser_bold.nii.gz',
    events_file='sub-*_task-localiser_events.tsv'
)

# Face-selective ROI (FFA, OFA)
face_roi = roi_extractor.get_face_roi()

# Scene-selective ROI (PPA, RSC)
scene_roi = roi_extractor.get_scene_roi()
```

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 유일한 Patient Population (Developmental Prosopagnosia)

### 설명

Game of Thrones는 **BEACON 내 유일하게 발달성 안면인식장애(DP) 그룹**을 포함하는 데이터셋입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Clinical Population** | 안면인식장애 그룹 포함 (BEACON 내 유일) |
| **Group Comparison** | Control vs DP 비교 연구 가능 |
| **Clinical Translation** | 안면인식장애 연구의 translational value |
| **Face Perception** | 얼굴 인식 장애의 신경 기전 연구 |

### 다른 데이터셋과 비교

| 데이터셋 | Patient Population | 설명 |
|----------|-------------------|------|
| **Game of Thrones** | ✅ **Developmental Prosopagnosia** | ⭐ 유일 |
| 대부분 | ❌ 없음 | 정상 인구만 |
| FilmFestival | ❌ 없음 | 정상 인구만 |
| Sherlock | ❌ 없음 | 정상 인구만 |

---

## 6.2 Familiarity Condition (Familiar vs Unfamiliar)

### 설명

Game of Thrones는 **친숙도 조건(Familiar vs Unfamiliar)**을 포함하는 드문 데이터셋입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Familiarity Effect** | 친숙도가 뇌 활동에 미치는 영향 연구 |
| **Quiz-based Assessment** | 객관적 familiarity 측정 (self-report 아님) |
| **Balanced Design** | Familiar vs Unfamiliar 거의 완벽한 균형 (36:37) |
| **Multi-dimensional Quiz** | Face/Scene/Narrative 질문으로 세부 분석 |

### 다른 데이터셋과 비교

| 데이터셋 | Familiarity Condition | 측정 방법 |
|----------|----------------------|----------|
| **Game of Thrones** | ✅ **Familiar vs Unfamiliar** | ⭐ **Quiz-based** |
| Grand Budapest Hotel | ❌ 없음 | - |
| Sherlock | ❌ 없음 | - |
| Narratives | ⚠️ 제한적 | Self-report (comprehension scores) |

---

## 6.3 Localiser Included

### 설명

Game of Thrones는 **Face/Scene localiser**를 포함하는 드문 데이터셋입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **ROI Definition** | Face-selective (FFA, OFA), Scene-selective (PPA, RSC) ROI 정의 |
| **Individual ROIs** | 피험자별 ROI 정의 가능 (개인차 고려) |
| **Validation** | Naturalistic task의 ROI activation 검증 |

### 다른 데이터셋과 비교

| 데이터셋 | Localiser | Type |
|----------|-----------|------|
| **Game of Thrones** | ✅ **Face/Scene** | ⭐ 포함 |
| UT Austin NL | ✅ Visual/Motor/Auditory | 포함 |
| THINGS-fMRI | ✅ Category | 포함 |
| 대부분 | ❌ 없음 | 없음 |

---

## 6.4 Behavioral Measures (PI20, CFMT, GoT Quiz)

### 설명

Game of Thrones는 **3가지 행동 측정 도구**를 포함합니다:
1. **PI20**: Prosopagnosia Index (DP group)
2. **CFMT**: Cambridge Face Memory Test (53명)
3. **GoT Quiz**: Game of Thrones familiarity (모두 73명)

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Validation** | 행동 측정으로 뇌 활동 검증 |
| **Individual Differences** | 개인차 변수 활용 |
| **Clinical Relevance** | 안면인식장애 진단 도구 포함 |

---

## 6.5 Quiz-based Familiarity (3 Question Types)

### 설명

Game of Thrones Quiz는 **3가지 질문 타입**으로 세분화되어 있습니다:
1. **Face Questions**: 캐릭터 얼굴 인식
2. **Scene Questions**: 장면/장소 인식
3. **Narrative Questions**: 서사적 지식

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Multi-dimensional** | 얼굴/장면/서사 지식 구분 |
| **Objective Assessment** | 객관적 측정 (self-report 아님) |
| **Face-specific Familiarity** | 얼굴 인식과 직접 연관된 familiarity |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-GROUP ⭐, BM-FAMILIARITY ⭐ | - |
| **Behavioral** | BM-PI20, BM-CFMT, BM-QUIZ | - |
| **Perceptual** | BM-FACE-SELECTIVE | - |

---

## 7.2 Group Comparison Tasks (⭐ 핵심)

### BM-GROUP: Control vs DP Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Control vs DP) |
| **Input** | fMRI temporal mean (GoT movie watching) |
| **Metric** | Balanced Accuracy, AUC-ROC, Sensitivity, Specificity |
| **난이도** | Medium |
| **N** | 73 (45 Control, 28 DP) |
| **과학적 가치** | ⭐⭐⭐ (BEACON 내 unique) |

**과학적 의의**:
- 안면인식장애 그룹과 정상 그룹의 뇌 활동 차이
- Clinical diagnosis support
- Face perception 관련 뇌 영역 탐지

**⚠️ 주의사항**:
- Class imbalance (45 vs 28, 1.61:1)
- Stratified sampling 또는 weighted loss 필요

```python
# Implementation
from beacon.tasks import GroupClassificationTask

task = GroupClassificationTask(
    dataset=GameOfThronesDataset(),
    target_col='group',  # Control vs DP
    balance_classes=True  # Stratified sampling
)
```

---

### BM-FAMILIARITY: Familiar vs Unfamiliar Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Familiar vs Unfamiliar) |
| **Input** | fMRI temporal mean (GoT movie watching) |
| **Metric** | Balanced Accuracy, AUC-ROC |
| **난이도** | Medium |
| **N** | 73 (36 Familiar, 37 Unfamiliar) |
| **과학적 가치** | ⭐⭐⭐ (BEACON 내 드뭄) |

**과학적 의의**:
- 친숙도가 뇌 활동에 미치는 영향
- Noad et al. (2024) 논문의 핵심 발견 재현
- Familiarity enhances functional connectivity

**장점**:
- 거의 완벽한 class balance (36:37)
- N=73으로 충분한 통계적 파워

```python
# Implementation
from beacon.tasks import FamiliarityClassificationTask

task = FamiliarityClassificationTask(
    dataset=GameOfThronesDataset(),
    target_col='familiarity',  # Familiar vs Unfamiliar
)
```

---

## 7.3 Behavioral Regression Tasks

### BM-PI20: Prosopagnosia Index Regression

| 항목 | 내용 |
|------|------|
| **Target** | PI20 score (continuous, 54-92) |
| **Input** | fMRI temporal mean |
| **Metric** | Pearson r, MSE, MAE |
| **난이도** | Medium |
| **N** | 28 (DP group only) |
| **과학적 가치** | Prosopagnosia 증상 정도 예측 |

**⚠️ 제한사항**:
- DP group만 사용 (N=28, 소규모)
- Control group는 PI20 측정 안 함

---

### BM-CFMT: Cambridge Face Memory Test Regression

| 항목 | 내용 |
|------|------|
| **Target** | CFMT score (continuous, 27.8-97.2%) |
| **Input** | fMRI temporal mean |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium |
| **N** | 53 (28 DP + 25 Control, 20명 missing) |
| **과학적 가치** | 얼굴 기억 능력 예측 |

**장점**:
- DP + Control 포함 (N=53)
- Objective measure (PI20보다 객관적)

---

### BM-QUIZ-FACE: Face Quiz Score Regression

| 항목 | 내용 |
|------|------|
| **Target** | Face quiz score (continuous, 0-100%) |
| **Input** | fMRI temporal mean |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium |
| **N** | 73 (모두 포함) |
| **과학적 가치** | 얼굴 인식 familiarity 예측 |

**특징**:
- N=73으로 충분
- Face-specific familiarity 측정

---

### BM-QUIZ-SCENE: Scene Quiz Score Regression

| 항목 | 내용 |
|------|------|
| **Target** | Scene quiz score (continuous, 0-100%) |
| **Input** | fMRI temporal mean |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium |
| **N** | 73 |
| **과학적 가치** | 장면/장소 familiarity 예측 |

---

### BM-QUIZ-NARRATIVE: Narrative Quiz Score Regression

| 항목 | 내용 |
|------|------|
| **Target** | Narrative quiz score (continuous, 0-100%) |
| **Input** | fMRI temporal mean |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium |
| **N** | 73 |
| **과학적 가치** | 서사적 지식 예측 (얼굴/장면과 독립적) |

---

## 7.4 Interaction Tasks

### BM-GROUP×FAMILIARITY: Group × Familiarity Interaction

| 항목 | 내용 |
|------|------|
| **Target** | 4-way classification (Control-Familiar, Control-Unfamiliar, DP-Familiar, DP-Unfamiliar) |
| **Input** | fMRI temporal mean |
| **Metric** | Accuracy, F1 (macro) |
| **난이도** | Hard |
| **N** | 73 (23, 22, 13, 15) |

**과학적 의의**:
- Group과 Familiarity의 상호작용 효과
- DP group에서 familiarity 효과 감소 검증

**⚠️ 주의사항**:
- Class imbalance (23, 22, 13, 15)
- Stratified sampling 필수

---

## 7.5 Localiser-based Tasks

### BM-FACE-SELECTIVE: Face-selective ROI Activation

| 항목 | 내용 |
|------|------|
| **Target** | Face-selective ROI activation (FFA, OFA) |
| **Input** | GoT movie watching fMRI (ROI 추출) |
| **Metric** | ROI activation difference (face vs non-face) |
| **난이도** | Medium |
| **과학적 가치** | 얼굴 선택적 영역의 자연스러운 자극 반응 |

**Implementation**:
```python
# Localiser로 ROI 정의
face_roi = extract_face_roi(localiser_data, events='face')

# GoT movie에서 ROI activation 측정
activation = compute_roi_activation(got_movie_data, face_roi)

# Face vs Non-face contrast
contrast = activation[face_times] - activation[non_face_times]
```

---

## 7.6 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-GROUP** | 데이터셋의 핵심 contribution, Patient population | Medium |
| 2 | **BM-FAMILIARITY** | Noad et al. 2024 핵심 발견, 균형 잡힌 design | Medium |
| 3 | **BM-QUIZ-FACE** | Face-specific familiarity, N=73 | Medium |
| 4 | BM-GROUP×FAMILIARITY | Interaction effect, 고유 가치 | Hard |
| 5 | BM-CFMT | Objective measure, N=53 | Medium |
| 6 | BM-FACE-SELECTIVE | Localiser 활용, ROI-based | Medium |
| 7 | BM-QUIZ-SCENE | Scene familiarity | Medium |
| 8 | BM-QUIZ-NARRATIVE | Narrative knowledge | Medium |
| 9 | BM-PI20 | DP group only (N=28, 제한적) | Medium |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 설정

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 (권장) |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **SDC** | ✅ Fieldmaps 사용 (magnitude + phasediff) |
| **FreeSurfer** | `--fs-no-reconall` (표준) |
| **Status** | 📦 필요 (73 subjects) |

### fMRIPrep 스크립트 (예시)

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_got
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --time=48:00:00  # 73 subjects × ~0.7h = ~51h
#SBATCH --mem=115G
#SBATCH --partition=node2

SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
BIDS_DIR="/storage/connectome/kimbo/ds004848"
OUTPUT_DIR="/storage/connectome/kimbo/ds004848/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_got"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"

mkdir -p ${OUTPUT_DIR} ${WORK_DIR}

singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --fs-no-reconall \
    --nprocs 32 \
    --omp-nthreads 8 \
    --mem-mb 115000 \
    -w /work \
    --skip_bids_validation
```

**⚠️ 주의**: 
- sub-DP15는 fieldmaps 없음 → SDC 제한적 (fieldmap 기반 SDC 불가)
- PhaseEncodingDirection이 j- (AP)로 확인됨 → SDC 가능

### 예상 시간

| 항목 | 값 |
|------|-----|
| Subjects | 73 |
| 예상 시간/subject | ~0.7h (2 runs: GoT + localiser) |
| **Total** | **~51h (~2.1일)** |
| 권장 노드 | node2 (CPU, 32 cores, 115GB RAM) |

---

## 8.2 Localiser ROI Extraction

### Face-selective ROI 정의

```python
# Localiser 데이터로 ROI 정의
import numpy as np
import nibabel as nib
import pandas as pd

def extract_face_roi(localiser_file, events_file, threshold=0.001):
    """
    Face-selective ROI 정의 (FFA, OFA)
    
    Args:
        localiser_file: Localiser BOLD 파일
        events_file: Localiser events.tsv
        threshold: p-value threshold
    
    Returns:
        face_roi_mask: Binary mask (face-selective voxels)
    """
    # Localiser 데이터 로드
    localiser_data = nib.load(localiser_file).get_fdata()
    events = pd.read_csv(events_file, sep='\t')
    
    # Face vs Scrambled contrast
    face_times = events[events['trial_type'] == 'face']['onset'].values
    scram_times = events[events['trial_type'] == 'scram']['onset'].values
    
    # GLM으로 face-selective voxels 탐지
    # (구현 생략, nilearn 또는 SPM 사용)
    
    return face_roi_mask
```

---

## 8.3 Time Alignment

### GoT Movie Clips

| 데이터 | 해상도 | 정렬 방법 |
|--------|--------|----------|
| Movie clips | Continuous (시간) | Clip onset timestamps (확인 필요) |
| fMRI | TR=2.0s | Volume index |

**⚠️ 주의**: 
- Movie clip onset timestamps는 annotation 파일에 있을 수 있음 (확인 필요)
- 현재 제공된 annotation 파일에는 GoT clip timestamps가 명확하지 않음

### Localiser Events 정렬

```python
def align_localiser_events_to_fmri(events_file, n_trs, tr_s=2.0):
    """
    Localiser events를 fMRI TR에 맞춰 정렬
    
    Args:
        events_file: events.tsv 파일 경로
        n_trs: Localiser fMRI volume 수
        tr_s: TR (초, 2.0s)
    
    Returns:
        condition_timeseries: (n_trs, 3) binary array (face, scene, scram)
    """
    events = pd.read_csv(events_file, sep='\t')
    
    condition_timeseries = np.zeros((n_trs, 3))  # (face, scene, scram)
    
    for _, row in events.iterrows():
        onset_tr = int(row['onset'] / tr_s)
        duration_tr = int(row['duration'] / tr_s)
        end_tr = min(onset_tr + duration_tr, n_trs)
        
        if row['trial_type'] == 'face':
            condition_timeseries[onset_tr:end_tr, 0] = 1
        elif row['trial_type'] == 'scene':
            condition_timeseries[onset_tr:end_tr, 1] = 1
        elif row['trial_type'] == 'scram':
            condition_timeseries[onset_tr:end_tr, 2] = 1
    
    return condition_timeseries
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Social Domain 비교

| 항목 | Game of Thrones | Grand Budapest Hotel | Sherlock |
|------|----------------|---------------------|----------|
| **N** | 73 | 25 | 16 |
| **Patient Population** | ✅ **DP (28명)** | ❌ 없음 | ❌ 없음 |
| **Familiarity** | ✅ **Familiar vs Unfamiliar** | ❌ 없음 | ❌ 없음 |
| **Face Focus** | ⭐ 얼굴 인식 중심 | ⭐ 얼굴 처리 | 일반적 |
| **Localiser** | ✅ Face/Scene | ❌ 없음 | ❌ 없음 |
| **Behavioral** | PI20, CFMT, Quiz | Minimal | Arousal (external) |

---

## 9.2 Patient Population 데이터셋 비교

| 항목 | Game of Thrones | 다른 BEACON 데이터셋 |
|------|----------------|---------------------|
| **Patient Type** | **Developmental Prosopagnosia** | ❌ 없음 |
| **Patient N** | **28명** | 0 |
| **Control N** | 45명 | 모두 Control |
| **Group Comparison** | ✅ Control vs DP | ❌ 없음 |

---

## 9.3 BEACON 내 고유 기여

| 측면 | Game of Thrones의 고유 가치 |
|------|---------------------------|
| **Patient Population** | BEACON 내 유일한 안면인식장애 그룹 |
| **Familiarity Condition** | Familiar vs Unfamiliar (BEACON 내 드뭄) |
| **Quiz-based Familiarity** | 3가지 질문 타입 (Face/Scene/Narrative) |
| **Localiser Included** | Face/Scene localiser (ROI 정의 가능) |
| **Behavioral Measures** | PI20, CFMT, GoT Quiz (종합 행동 측정) |
| **Face Perception Focus** | 얼굴 인식 연구 중심 설계 |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/game_of_thrones.py` 생성
- [ ] `GameOfThronesDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("game_of_thrones")`
- [ ] 기본 메서드 구현:
  - [ ] `load_participants()` - participants.tsv 로드
  - [ ] `load_behavioral_measures()` - behavioural_measures.tsv 로드
  - [ ] `load_got_fmri()` - GoT movie watching fMRI 로드
  - [ ] `load_localiser_fmri()` - Localiser fMRI 로드
  - [ ] `load_localiser_events()` - Localiser events.tsv 로드
  - [ ] `get_group()` - Group (Control/DP) 반환
  - [ ] `get_familiarity()` - Familiarity (Familiar/Unfamiliar) 반환
  - [ ] `get_face_roi()` - Face-selective ROI 추출 (localiser 기반)

## Phase 2: Preprocessing

- [ ] 촬영 파라미터 확인 (TR=2.0s 확인됨, voxel size=3mm 확인됨)
- [ ] fMRIPrep 스크립트 작성 (`scripts/fmriprep/singularity_got_node2.sh`)
- [ ] Fieldmaps 확인 (sub-DP15 제외, 72명)
- [ ] fMRIPrep 실행 (73 subjects, ~51h)
- [ ] Motion metrics 확인 (FD, framewise displacement)
- [ ] QC 확인 (HTML reports)
- [ ] Derivatives 경로 문서화

## Phase 3: Localiser ROI Extraction

- [ ] Localiser GLM 구현 (face vs scrambled contrast)
- [ ] Face-selective ROI 정의 함수 (FFA, OFA)
- [ ] Scene-selective ROI 정의 함수 (PPA, RSC)
- [ ] Individual ROI extraction (피험자별)

## Phase 4: Group Comparison Tasks

- [ ] **BM-GROUP task 구현** (핵심! Control vs DP)
- [ ] **BM-FAMILIARITY task 구현** (핵심! Familiar vs Unfamiliar)
- [ ] BM-GROUP×FAMILIARITY task 구현 (interaction)

## Phase 5: Behavioral Regression Tasks

- [ ] BM-CFMT task 구현 (N=53)
- [ ] BM-QUIZ-FACE task 구현 (N=73)
- [ ] BM-QUIZ-SCENE task 구현 (N=73)
- [ ] BM-QUIZ-NARRATIVE task 구현 (N=73)
- [ ] BM-PI20 task 구현 (N=28, DP group only)

## Phase 6: ROI-based Tasks

- [ ] Face-selective ROI activation 계산
- [ ] BM-FACE-SELECTIVE task 구현

## Phase 7: Validation

- [ ] DATASETS.md 상태 업데이트 (📦 → ✅ 또는 🔄)
- [ ] TASKS.md 업데이트 (BM-GROUP, BM-FAMILIARITY 추가)
- [ ] Baseline 측정 (PCA-Ridge)
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

### Dataset/핵심 발견 논문

> Noad, K., Watson, D. M., & Andrews, T. J. (2024). Familiarity enhances functional connectivity between visual and non-visual regions of the brain during natural viewing. *Cerebral Cortex*. (확인 필요: 정확한 연도/페이지)

### Prosopagnosia 관련 논문

> Shah, P., Gaule, A., Sowden, S., Bird, G., & Cook, R. (2015). The 20-item Prosopagnosia Index (PI20): A self-report instrument for identifying developmental prosopagnosia. *Royal Society Open Science*, 2(150305), 1-6. https://doi.org/10.1098/rsos.150305

> Duchaine, B., & Nakayama, K. (2006). The Cambridge Face Memory Test: Results for neurologically intact individuals and an investigation of its validity using inverted face stimuli and prosopagnosic participants. *Neuropsychologia*, 44(4), 576-585. https://doi.org/10.1016/j.neuropsychologia.2005.07.001

## OpenNeuro 링크

- **ds004848**: https://openneuro.org/datasets/ds004848

## 인용 형식

```bibtex
@article{noad2024familiarity,
  title={Familiarity enhances functional connectivity between visual and non-visual regions of the brain during natural viewing},
  author={Noad, Kira and Watson, David M and Andrews, Timothy J},
  journal={Cerebral Cortex},
  year={2024},
  publisher={Oxford University Press}
  % (확인 필요: 정확한 citation 정보)
}

@misc{noad2024gameofthrones,
  title={Game of Thrones - A naturalistic viewing dataset},
  author={Noad, Kira and Watson, David M and Andrews, Timothy J},
  year={2024},
  howpublished={OpenNeuro},
  doi={10.18112/openneuro.ds004848.v1.0.1}
}
```

## 관련 방법론

- **PI20**: https://www.faceblind.org/research/tests
- **CFMT**: Cambridge Face Memory Test (Duchaine & Nakayama 2006)
- **Localiser ROI Extraction**: nilearn, SPM, FSL

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 Game of Thrones (ds004848) 통합 문서화
> **다음 단계**:
>   1. Age, Sex 정보 확인 (participants.tsv 또는 별도 파일)
>   2. Game of Thrones movie clip onset timestamps 확인 (annotation 파일)
>   3. fMRIPrep 스크립트 작성 및 실행 (73 subjects, sub-DP15 fieldmaps 주의)
>   4. Dataset class 구현
>   5. BM-GROUP, BM-FAMILIARITY task 구현 (핵심 contribution)
>   6. Localiser ROI extraction 구현

