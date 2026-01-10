# THINGS-fMRI Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds004192
> **DOI**: doi:10.18112/openneuro.ds004192.v1.0.5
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
| **Dataset Name** | THINGS-fMRI |
| **OpenNeuro ID** | [ds004192](https://openneuro.org/datasets/ds004192) |
| **DOI** | [doi:10.18112/openneuro.ds004192.v1.0.5](https://doi.org/10.18112/openneuro.ds004192.v1.0.5) |
| **License** | CC0 |
| **N (Subjects)** | 3 |
| **Age Range** | ~25세 (mean: 25.33) |
| **Language** | N/A (Visual only) |
| **Scanner** | 3T Siemens Magnetom Prisma |
| **Coil** | 32-channel head coil |
| **TR** | 1.5s |
| **Voxel Size** | 2mm isotropic |
| **Slices** | 60 axial (whole-brain) |
| **Sessions** | 12 main + 1-2 localizer + 2 additional (~15/subject) |
| **Runs per Session** | 10 functional runs (~7 min each) |
| **Duration** | ~70 min/session × 12 sessions = ~14h/subject |
| **Stimuli** | 8,740 unique object images (720 concepts) |
| **Preprocessing** | ✅ fMRIPrep 20.2.0 derivatives available |
| **Storage** | ~300 GB (estimated) |
| **BIDS Version** | 1.4.0 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **OpenNeuro** | https://openneuro.org/datasets/ds004192 |
| **Raw (다운로드 필요)** | `/storage/connectome/kimbo/ds004192/` |
| **Derivatives** | OpenNeuro에 포함 (fMRIPrep 20.2.0) |

### 주요 파일

| 파일/폴더 | 설명 |
|----------|------|
| `sub-0{1,2,3}/` | 3명 피험자 데이터 |
| `derivatives/fmriprep/` | 전처리된 fMRI |
| `derivatives/GLMsingle/` | Single-trial response estimates |
| `stimuli/` | THINGS 이미지 정보 |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | THINGS-fMRI | 다른 Vision 데이터셋 |
|------|------------|-------------------|
| **Paradigm** | Object recognition (discrete images) | Movie watching (continuous) |
| **Stimuli Density** | 8,740 unique images | ~수십~수백 장면 |
| **Sessions/Subject** | 12-15 sessions | 1-2 sessions |
| **Object Categories** | 720 concepts | N/A |
| **Behavioral Link** | 4.7M similarity judgments (THINGS-behavior) | Limited |
| **MEG Companion** | THINGS-MEG (4 subjects, 22,448 images) | None |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

THINGS-fMRI는 **THINGS 프로젝트**의 핵심 구성요소로, 인간 시각 객체 표상을 대규모로 연구하기 위해 설계되었습니다.

**THINGS Initiative**: https://things-initiative.org/

핵심 목표:
1. **포괄적 객체 샘플링**: 1,854개 객체 개념 (American English 대표)
2. **밀집 측정**: 수천 개 이미지에 대한 뇌 활동 기록
3. **다중 모달리티**: fMRI + MEG + Behavior 통합

**BEACON 활용 가치**:
- **객체 인식 벤치마크**: 720 카테고리 분류 가능
- **표상 유사성 분석 (RSA)**: Ground-truth similarity 제공
- **시각 인코딩 모델 평가**: DNN 예측 vs 뇌 활동 비교
- **Noise ceiling 추정**: 반복 측정으로 최대 예측 가능성 계산

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Martin N. Hebart | Max Planck Institute for Human Cognitive and Brain Sciences |
| **교신저자** | Martin N. Hebart | MPI-CBS, Germany |
| **공동저자** | Oliver Contier, Lina Teichmann, Adam H. Rockter, Charles Y. Zheng, Alexis Kidber, Anna Corriveau, Talia Konkle, Chris I. Baker | NIH, Harvard, etc. |

### 기관

- Max Planck Institute for Human Cognitive and Brain Sciences (Leipzig, Germany)
- National Institute of Mental Health (NIH, USA)
- Harvard University

### 윤리 승인

| 승인 번호 | 기관 |
|----------|------|
| Ethics approval | Institutional Review Board at NIH |

---

## 2.3 실험 설계

### 세션 구성

| Session Type | N | Description |
|--------------|---|-------------|
| **Main Experiment** | 12 | 객체 이미지 보기 + Oddball task |
| **Localizer** | 1-2 | Category localizer (faces, places, objects, etc.) |
| **Additional** | 2 | Test set repetitions |

### Run 구성 (Main Session)

| Run | Images | Test | Catch | Total | Duration |
|-----|--------|------|-------|-------|----------|
| 1-10 | 72 object | 10 test | 10 catch | 92 trials | ~7 min |

### Trial 구조

```
[Fixation] → [Image: 500ms] → [Fixation: 4000ms] → Next trial
                              ↓
                          SOA = 4.5s
```

### Oddball Detection Task

참가자는 "인공적으로 생성된" 이미지 (catch trials)를 탐지하여 버튼 누름.
- 목적: 주의 유지 및 engagement 확인
- Catch image: GAN 생성 또는 변형 이미지

---

## 2.4 자극 정보

### THINGS Database

| 항목 | 값 |
|------|-----|
| **총 개념 수** | 1,854 object concepts |
| **fMRI 사용 개념** | 720 concepts (subset) |
| **이미지/개념** | 12 exemplars |
| **총 unique 이미지** | 8,740 |
| **이미지 크기** | 400×400 pixels |
| **제시 시간** | 500 ms |

### 이미지 특성

- 자연스러운 사진 이미지 (naturalistic photographs)
- 객체 중심 배치
- 다양한 시점, 조명, 크기
- 수동 큐레이션됨

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Magnetom Prisma 3T |
| **Coil** | 32-channel Head Coil |
| **Institution** | NIH Clinical Center, Bethesda, MD |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Multiband EPI |
| **TR** | 1500 ms |
| **TE** | 30 ms (estimated) |
| **Flip Angle** | 70° |
| **Voxel Size** | 2 × 2 × 2 mm |
| **Slices** | 60 axial |
| **Coverage** | Whole brain |
| **Multiband Factor** | 3 |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE |
| **Voxel Size** | 1 × 1 × 1 mm |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 3명 |
| **성별** | Female 2명 (67%), Male 1명 (33%) |
| **연령** | mean: 25.33세 (at study start) |
| **언어** | English 모국어 화자 |
| **손잡이** | 전원 오른손잡이 |
| **시력** | 정상 또는 교정 시력 |

---

## 3.2 성별 분포 분석

```
Female (F): 2명 (67%)
Male (M):   1명 (33%)
──────────────────────────
Ratio:      2:1
```

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | ⚠️ 불균형 (2:1) |
| N | ❌ 부족 (N=3) |
| **결론** | **BM-SEX 부적합** |

---

## 3.3 연령 분포 분석

```
N:     3명
Mean:  25.33세
Range: Unknown (모두 비슷한 연령대로 추정)
```

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | ❌ 매우 좁음 |
| N | ❌ 부족 |
| **결론** | **BM-AGE 부적합** |

---

## 3.4 데이터 밀도 분석

**특이 사항**: N은 매우 적지만, 피험자당 데이터 양이 압도적

| 항목 | THINGS-fMRI | 일반 fMRI 연구 |
|------|------------|---------------|
| Sessions/subject | 12-15 | 1-2 |
| Hours/subject | ~14h | ~1h |
| Images/subject | 8,740 unique | ~100-1000 |
| Total volumes/subject | ~33,600 | ~500-2000 |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
ds004192/
├── sub-01/ ~ sub-03/
│   ├── ses-01 ~ ses-12/      # Main experiment sessions
│   │   ├── anat/             # T1w (ses-01 only)
│   │   └── func/             # BOLD (10 runs/session)
│   ├── ses-localizer/        # Category localizer
│   └── ses-additional/       # Test repetitions
├── derivatives/
│   ├── fmriprep/             # fMRIPrep 20.2.0 outputs
│   ├── GLMsingle/            # Single-trial betas
│   ├── noise_ceilings/       # Noise ceiling estimates
│   └── rois/                 # Region of interest masks
├── stimuli/
│   └── image_metadata.tsv    # Image-concept mappings
├── participants.tsv
├── dataset_description.json
└── README
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Status |
|------|----------|--------|
| Subjects | 3 | ⏳ 다운로드 필요 |
| Sessions/subject | 12-15 | ⏳ 다운로드 필요 |
| T1w per subject | 1 | ⏳ 다운로드 필요 |
| BOLD runs total | ~360 | ⏳ 다운로드 필요 |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | fMRIPrep 20.2.0 | ✅ OpenNeuro에 포함 |
| **Output Space** | MNI152NLin2009cAsym | ✅ |
| **Single-trial betas** | GLMsingle | ✅ |
| **Noise ceilings** | Available | ✅ |

### 추가 Derivatives

| Derivative | Description |
|------------|-------------|
| `GLMsingle/` | 단일 시행 응답 추정 (beta weights) |
| `noise_ceilings/` | Split-half reliability로 계산된 noise ceiling |
| `rois/` | 시각 피질 ROI 마스크 |

---

## 4.4 저장 용량 요약 (예상)

| 구분 | 용량 |
|------|------|
| Raw data | ~150 GB |
| fMRIPrep derivatives | ~100 GB |
| GLMsingle betas | ~50 GB |
| **Total** | **~300 GB** |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 Image-Concept Mapping

### 데이터 구조

```csv
image_id,concept,concept_id,exemplar_id
THINGS_image_0001,airplane,1,1
THINGS_image_0002,airplane,1,2
...
```

### 컬럼 설명

| 컬럼 | 타입 | 설명 |
|------|------|------|
| `image_id` | string | 고유 이미지 식별자 |
| `concept` | string | 객체 개념명 (영어) |
| `concept_id` | int | 개념 번호 (1-720) |
| `exemplar_id` | int | 해당 개념 내 예시 번호 (1-12) |

### 과학적 의미

720개 객체 카테고리는 American English 명사 빈도 기반으로 선정되어, 일상적 객체 인식을 대표합니다.

---

## 5.2 THINGS Similarity Judgments (외부)

### THINGS-behavior Dataset

| 항목 | 값 |
|------|-----|
| **Judgments** | 4.70 million triplet similarity judgments |
| **Participants** | 12,340 participants (online) |
| **Paradigm** | "Which image is most different?" triplet task |

### Similarity 행렬

48차원 embedding space에서 객체 간 유사도 계산 가능:
- Perceptual similarity
- Semantic similarity
- Categorical hierarchy

---

## 5.3 Event Timing

### events.tsv 구조

```csv
onset,duration,trial_type,image_id,concept,response_time
0.0,0.5,object,img_0001,airplane,NaN
4.5,0.5,object,img_0002,dog,NaN
9.0,0.5,catch,catch_01,NaN,0.523
...
```

### Trial Types

| Type | Description | Count/Run |
|------|-------------|-----------|
| `object` | Target object images | 72 |
| `test` | Repeated test images | 10 |
| `catch` | Oddball detection | 10 |

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 Dense Per-Subject Sampling

### 설명

THINGS-fMRI는 "few subjects, many observations" 디자인을 채택:
- 3명 × 12 sessions × 10 runs × ~180 TRs = **~65,000 TRs/subject**
- 대부분 데이터셋: ~500-2000 TRs/subject

### BEACON 가치

- **Within-subject 분석**: 개인별 정밀한 encoding 모델 구축 가능
- **Noise ceiling 추정**: 신뢰할 수 있는 상한선 제공
- **Test-retest reliability**: Session 간 일관성 검증

---

## 6.2 Comprehensive Object Sampling

### 설명

720개 객체 카테고리는 체계적으로 선정:
- American English 명사 빈도 기반
- 다양한 semantic 도메인 (동물, 도구, 음식, 차량 등)
- 12개 exemplar로 within-category 변이 포착

### BEACON 가치

- **Multi-class classification**: 720-way object classification
- **Semantic organization**: Animacy, size, category 축 분석
- **Representational geometry**: RSA 기반 표상 구조 비교

---

## 6.3 Multi-modal Companion Datasets

### THINGS 생태계

| Dataset | Modality | N | Images |
|---------|----------|---|--------|
| **THINGS-fMRI** | fMRI | 3 | 8,740 |
| **THINGS-MEG** | MEG | 4 | 22,448 |
| **THINGS-behavior** | Behavioral | 12,340 | 1,854 concepts |

### BEACON 가치

- **MEG-fMRI fusion**: 시공간 해상도 결합
- **Behavioral ground-truth**: 인지적 유사도 기준

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | ❌ (N=3, 부적합) | - |
| **Perceptual** | BM-OBJECT-720, BM-ANIMACY, BM-SIZE | - |
| **Semantic** | BM-CATEGORY-SUPER | - |

---

## 7.2 Primary Tasks (권장)

### BM-OBJECT-720: 720-way Object Classification

| 항목 | 내용 |
|------|------|
| **Target** | Object concept (720 classes) |
| **Input** | Single-trial beta or raw BOLD |
| **Metric** | Top-1 Accuracy, Top-5 Accuracy |
| **난이도** | Hard |
| **과학적 가치** | 시각 피질의 객체 표상 분별력 평가 |

```python
# Implementation hint
from sklearn.linear_model import LogisticRegression

# Single-trial betas as X (n_trials, n_voxels)
# Concept labels as y (n_trials,)
clf = LogisticRegression(multi_class='multinomial', max_iter=1000)
clf.fit(X_train, y_train)
accuracy = clf.score(X_test, y_test)
```

### BM-ANIMACY: Animate vs Inanimate Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (animate/inanimate) |
| **Input** | Single-trial beta |
| **Metric** | Balanced Accuracy, AUC-ROC |
| **난이도** | Easy |
| **과학적 가치** | 검증된 animacy organization 재현 |

### BM-SIZE: Real-world Size Regression

| 항목 | 내용 |
|------|------|
| **Target** | Continuous (log real-world size) |
| **Input** | Single-trial beta |
| **Metric** | Pearson r, R² |
| **난이도** | Medium |
| **과학적 가치** | 시각 피질의 size encoding 검증 |

---

## 7.3 Advanced Tasks

### BM-RSA-SIMILARITY: Representational Similarity

| 항목 | 내용 |
|------|------|
| **Target** | Behavioral similarity matrix |
| **Input** | Neural RDM from GLMsingle betas |
| **Metric** | Spearman r (neural-behavioral RDM) |
| **난이도** | Medium |
| **과학적 가치** | 뇌-행동 표상 일치도 |

### BM-DNN-ENCODING: DNN Prediction of Brain Activity

| 항목 | 내용 |
|------|------|
| **Target** | Voxel-wise BOLD response |
| **Input** | DNN features (e.g., ResNet, CLIP) |
| **Metric** | Noise-normalized R² (fraction of explainable variance) |
| **난이도** | Medium-Hard |
| **과학적 가치** | Foundation model의 brain alignment 평가 |

---

## 7.4 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-OBJECT-720** | 핵심 object recognition task | Medium |
| 2 | **BM-ANIMACY** | 검증된 축, Easy baseline | Easy |
| 3 | **BM-RSA-SIMILARITY** | 행동 데이터 연결 | Medium |
| 4 | **BM-DNN-ENCODING** | Foundation model 평가 | Hard |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 상태

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 20.2.0 |
| **Output Space** | MNI152NLin2009cAsym |
| **Status** | ✅ OpenNeuro에 derivatives 포함 |

### 추가 전처리 필요 없음

OpenNeuro derivatives에 이미 포함:
- fMRIPrep preprocessed BOLD
- GLMsingle single-trial betas
- Noise ceiling estimates

---

## 8.2 Single-trial Response Estimation

### GLMsingle Pipeline

```
Raw BOLD → fMRIPrep → GLMsingle → Single-trial betas
                     ↓
        • HRF optimization per voxel
        • Regularized GLM
        • Noise pool regression
        • Trial-wise beta estimates
```

### 출력 형태

```python
# 각 피험자별
betas.shape = (n_trials, n_voxels)
# n_trials = 8740 (unique images)
# n_voxels = whole-brain mask
```

---

## 8.3 다운로드 및 사용

### 데이터 다운로드

```bash
# OpenNeuro CLI 사용
openneuro download --dataset ds004192 \
    /storage/connectome/kimbo/ds004192/

# 또는 datalad
cd /storage/connectome/kimbo/
datalad clone https://github.com/OpenNeuroDatasets/ds004192.git
cd ds004192
datalad get .
```

### Derivatives 사용

```python
import nibabel as nib
import numpy as np

# GLMsingle betas 로드
betas = nib.load('derivatives/GLMsingle/sub-01/betas.nii.gz').get_fdata()
# shape: (x, y, z, n_trials)

# 마스크 적용
mask = nib.load('derivatives/rois/visual_cortex_mask.nii.gz').get_fdata().astype(bool)
X = betas[mask, :].T  # (n_trials, n_voxels)
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Vision Domain 비교

| 항목 | THINGS-fMRI | NSD (7T) | BOLD Moments |
|------|------------|----------|--------------|
| **N** | 3 | 8 | 10 |
| **Scanner** | 3T | **7T** | 3T |
| **TR** | 1.5s | 1.6s | ? |
| **Stimuli** | 8,740 object images | 10,000 scene images | 1,102 videos |
| **Paradigm** | Object recognition | Scene viewing | Short video |
| **Duration/subject** | ~14h | ~40h | ? |
| **Derivatives** | GLMsingle betas | Betas + noise ceilings | Raw |

---

## 9.2 BEACON 내 위치

### Domain 분류

```
Vision (Primary)
└── Object Recognition (Sub-domain)
    └── THINGS-fMRI: Large-scale object category mapping
```

### 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| **객체 커버리지** | 720 categories (BEACON 최대) |
| **Behavioral link** | 4.7M similarity judgments |
| **MEG companion** | Temporal dynamics 가능 |
| **Dense sampling** | 개인 모델 구축 가능 |

### Naturalistic 정도

```
Static images (THINGS) ←────────────────→ Continuous movies (others)
       ↓                                           ↓
   Trial-based                              Timeseries-based
   Object-centric                           Event-centric
```

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 0: 데이터 다운로드

- [ ] `openneuro download ds004192` 실행
- [ ] `/storage/connectome/kimbo/ds004192/` 경로 확인
- [ ] Derivatives 포함 확인 (fMRIPrep, GLMsingle)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/things_fmri.py` 생성
- [ ] `THINGSfMRIDataset` 클래스 구현
- [ ] Registry 등록 (`@Registry.register_dataset("things_fmri")`)
- [ ] `load_betas()` 메서드 (GLMsingle betas 로드)
- [ ] `load_metadata()` 메서드 (image-concept mapping)

## Phase 2: Preprocessing

- [ ] ✅ 불필요 (OpenNeuro derivatives 사용)

## Phase 3: Scalar Tasks

- [ ] BM-OBJECT-720 구현 (720-way classification)
- [ ] BM-ANIMACY 구현 (binary classification)
- [ ] BM-SIZE 구현 (regression)

## Phase 4: RSA Tasks

- [ ] Neural RDM 계산 함수
- [ ] BM-RSA-SIMILARITY 구현
- [ ] Behavioral similarity matrix 로드

## Phase 5: Validation

- [ ] DATASETS.md 업데이트 (ds006192 → ds004192 수정)
- [ ] TASKS.md 업데이트
- [ ] Baseline 성능 측정 (PCA-Ridge)
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Hebart, M. N., Contier, O., Teichmann, L., Rockter, A. H., Zheng, C. Y., Kidder, A., ... & Baker, C. I. (2023). THINGS-data, a multimodal collection of large-scale datasets for investigating object representations in human brain and behavior. *eLife*, 12, e82580. https://doi.org/10.7554/eLife.82580

## 관련 논문

> Hebart, M. N., Dickter, A. H., Kidder, A., Kwok, W. Y., Corriveau, A., Van Wicklin, C., & Baker, C. I. (2019). THINGS: A database of 1,854 object concepts and more than 26,000 naturalistic object images. *PLOS ONE*, 14(10), e0223792.

> Prince, J. S., Charest, I., Kurzawski, J. W., Pyles, J. A., Tarr, M. J., & Kay, K. N. (2022). Improving the accuracy of single-trial fMRI response estimates using GLMsingle. *eLife*, 11, e77599.

## 데이터셋 링크

- **OpenNeuro**: https://openneuro.org/datasets/ds004192
- **THINGS Initiative**: https://things-initiative.org/
- **GitHub (ViCCo-Group)**: https://github.com/ViCCo-Group/THINGS-data

## 인용 형식

```bibtex
@article{hebart2023things,
  title={THINGS-data, a multimodal collection of large-scale datasets for investigating object representations in human brain and behavior},
  author={Hebart, Martin N and Contier, Oliver and Teichmann, Lina and Rockter, Adam H and Zheng, Charles Y and Kidder, Alexis and Corriveau, Anna and Konkle, Talia and Baker, Chris I},
  journal={eLife},
  volume={12},
  pages={e82580},
  year={2023},
  publisher={eLife Sciences Publications, Ltd}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 THINGS-fMRI (ds004192) 통합 문서화
> **다음 단계**:
>   1. 데이터 다운로드 (`openneuro download ds004192`)
>   2. DATASETS.md ID 수정 (ds006192 → ds004192)
>   3. Dataset class 구현
