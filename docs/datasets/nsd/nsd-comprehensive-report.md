# Natural Scenes Dataset (NSD) Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset Name**: Natural Scenes Dataset (NSD)
> **DOI**: https://doi.org/10.1038/s41593-021-00962-x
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
| **Dataset Name** | Natural Scenes Dataset (NSD) |
| **Website** | https://naturalscenesdataset.org/ |
| **DOI** | https://doi.org/10.1038/s41593-021-00962-x |
| **Publication** | Nature Neuroscience, 2022 |
| **N (Subjects)** | 8 |
| **Scanner** | **7T** Siemens Magnetom |
| **Voxel Size** | 1.8mm isotropic |
| **TR** | 1.6s |
| **Sessions/Subject** | 30-40 sessions (1년에 걸쳐) |
| **Trials/Subject** | 22,500-30,000 trials |
| **Unique Images/Subject** | 9,000-10,000 |
| **Total Images** | 73,000 unique COCO images |
| **Image Source** | Microsoft COCO dataset |
| **Task** | Continuous recognition (old/new) |
| **Duration/Subject** | ~30-40 hours |
| **Preprocessing** | ✅ Complete (GLMsingle betas) |
| **Status** | 📦 별도 접근 필요 (AWS Open Data) |

---

## 1.2 핵심 특징

### BEACON 내 위치

| 특성 | NSD | 다른 Vision 데이터셋 |
|------|-----|---------------------|
| **Scanner** | **7T** | 대부분 3T |
| **Voxel Size** | 1.8mm | 2-3mm |
| **Images/Subject** | 9,000-10,000 | 수백~수천 |
| **Sessions/Subject** | 30-40 | 1-15 |
| **Hours/Subject** | ~30-40h | ~1-14h |
| **Image Source** | COCO (natural scenes) | Various |
| **Behavioral Link** | ✅ Similarity judgments | 제한적 |

---

## 1.3 데이터 접근

| 항목 | 값 |
|------|-----|
| **Website** | https://naturalscenesdataset.org/ |
| **AWS** | s3://natural-scenes-dataset |
| **로컬 경로** | (별도 다운로드 필요) |
| **크기** | 수 TB |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

Natural Scenes Dataset (NSD)는 **인간 시각 처리와 인공지능을 연결**하기 위해 설계된 대규모 7T fMRI 데이터셋입니다.

### 핵심 목표

1. **Large-scale Visual Encoding**: 수만 개 이미지에 대한 뇌 반응 측정
2. **AI-Brain Bridge**: DNN 모델과 뇌 활동의 직접 비교
3. **Dense Per-subject Sampling**: 개인별 정밀한 모델 구축
4. **Natural Scene Understanding**: COCO 이미지로 자연 장면 처리 연구

### 핵심 연구 질문

- 시각 피질이 자연 장면을 어떻게 표상하는가?
- DNN이 뇌 활동을 얼마나 잘 예측하는가?
- 개인 간 시각 표상의 차이는 무엇인가?
- 이미지에서 뇌 활동으로, 뇌 활동에서 이미지로 변환 가능한가?

**BEACON 활용 가치**:
- **Visual Encoding Benchmark**: DNN → Brain 예측 평가
- **Image Reconstruction Benchmark**: Brain → Image 재구성 평가
- **Dense Sampling**: 개인별 모델 훈련 가능
- **Noise Ceiling**: 반복 측정으로 최대 예측 가능성 추정

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Emily J. Allen | University of Minnesota |
| **공동저자** | Ghislain St-Yves | University of Minnesota |
| **공동저자** | Yihan Wu | University of Minnesota |
| **교신저자** | Kendrick N. Kay | University of Minnesota |

### 연구 기관

- **Center for Magnetic Resonance Research (CMRR)**: University of Minnesota
- **NIH National Institute of Mental Health**: Collaboration

### 펀딩

- **NIH R01 MH111416** (Kay)
- **NIH P30 EY011374** (Center Grant)

---

## 2.3 실험 설계

### 세션 구성

```
피험자당 30-40 세션 (1년에 걸쳐):
├─ 1세션 = 12 runs × ~8분
├─ 1 run = ~75 trials
├─ 1 trial = 이미지 3초 + 응답
└─ 총: 22,500-30,000 trials/subject
```

### Trial 구조

```
[Fixation: 1-4s] → [Image: 3s] → [Response] → Next trial
                      ↓
                  Old/New judgment
                  (Continuous recognition task)
```

### Continuous Recognition Task

| 항목 | 값 |
|------|-----|
| **Task** | "이 이미지를 이전에 본 적 있나요?" |
| **Response** | Yes (old) / No (new) |
| **Purpose** | 주의 유지, 기억 연구 가능 |

### 이미지 반복 구조

| Trial Type | Description | Purpose |
|------------|-------------|---------|
| **Novel** | 처음 보는 이미지 | 새로운 반응 |
| **Repeat** | 이전에 본 이미지 | 신뢰도 측정 |
| **Shared 1000** | 모든 피험자 공유 이미지 | 피험자 간 비교 |

---

## 2.4 자극 정보: COCO 이미지

### Microsoft COCO Dataset

| 항목 | 값 |
|------|-----|
| **Total Images** | 73,000 unique images (NSD subset) |
| **Source** | Microsoft COCO (Common Objects in Context) |
| **Content** | Natural scenes with multiple objects |
| **Annotations** | Object detection, segmentation, captions |

### 이미지 특성

| 특성 | 값 |
|------|-----|
| **Size** | 425 × 425 pixels (center crop) |
| **Presentation** | 8.4° visual angle |
| **Duration** | 3 seconds |
| **Categories** | 80 COCO object categories |

### Shared 1000 Images

| 항목 | 값 |
|------|-----|
| **Count** | 1,000 images |
| **Purpose** | 모든 8명 피험자가 공유 |
| **Use** | Inter-subject comparison, noise ceiling |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Magnetom 7T |
| **Coil** | 32-channel head coil |
| **Institution** | CMRR, University of Minnesota |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Gradient-echo EPI |
| **TR** | 1600 ms |
| **TE** | 22.0 ms |
| **Flip Angle** | 68° |
| **Voxel Size** | 1.8 × 1.8 × 1.8 mm |
| **Matrix** | 140 × 140 |
| **Slices** | 84 |
| **Coverage** | Whole brain |
| **Multiband Factor** | 2 |

### 구조적 영상

| 항목 | 값 |
|------|-----|
| **T1w** | 0.8mm isotropic (MPRAGE) |
| **T2w** | 0.8mm isotropic |
| **Proton Density** | 0.8mm isotropic |

### 추가 데이터

| 데이터 | Description |
|--------|-------------|
| **Retinotopy** | 7T retinotopy mapping |
| **Category Localizers** | Face, place, object, body |
| **Eye Tracking** | Gaze position during viewing |
| **Pulse/Respiration** | Physiological recordings |
| **Diffusion MRI** | Connectivity data |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **N** | 8명 |
| **성별** | 5 Female, 3 Male |
| **연령** | 19-32세 |
| **시력** | 정상 또는 교정 시력 |
| **MRI 경험** | 있음 (fMRI 연구 참여 경험) |
| **손잡이** | 오른손잡이 |

### 피험자별 세션 수

| Subject | Sessions | Unique Images | Total Trials |
|---------|----------|---------------|--------------|
| subj01 | 40 | 10,000 | 30,000 |
| subj02 | 40 | 10,000 | 30,000 |
| subj03 | 32 | 9,000 | 24,000 |
| subj04 | 30 | 9,000 | 22,500 |
| subj05 | 40 | 10,000 | 30,000 |
| subj06 | 32 | 9,000 | 24,000 |
| subj07 | 40 | 10,000 | 30,000 |
| subj08 | 30 | 9,000 | 22,500 |

---

## 3.2 BM-SEX / BM-AGE 적합성

### BM-SEX

| 항목 | 평가 |
|------|------|
| **N** | ❌ 부족 (N=8) |
| **균형** | ⚠️ 불균형 (5F:3M) |
| **결론** | **부적합** |

### BM-AGE

| 항목 | 평가 |
|------|------|
| **N** | ❌ 부족 (N=8) |
| **Range** | ⚠️ 좁음 (19-32세) |
| **결론** | **부적합** |

**참고**: NSD는 **Within-subject** 분석에 최적화되어 있으며, **Between-subject** task (BM-SEX, BM-AGE)에는 부적합합니다.

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 데이터 접근 방법

### 공식 웹사이트

| 항목 | 값 |
|------|-----|
| **URL** | https://naturalscenesdataset.org/ |
| **Documentation** | 상세한 데이터 문서 |
| **Download** | AWS S3 public bucket |

### AWS Open Data

| 항목 | 값 |
|------|-----|
| **S3 Bucket** | s3://natural-scenes-dataset |
| **Access** | 공개 (무료) |
| **Size** | 수 TB |

### Registry of Open Data on AWS

- **URL**: https://registry.opendata.aws/nsd/

---

## 4.2 데이터 구조

```
nsd/
├── nsddata/                      # 주요 데이터
│   ├── experiments/              # 실험 정보
│   ├── freesurfer/              # FreeSurfer 출력
│   ├── ppdata/                  # 전처리된 데이터
│   └── stimuli/                 # 자극 정보
├── nsddata_betas/               # Single-trial betas
│   ├── subj01/ ~ subj08/
│   │   └── *.nii.gz             # Beta volumes
├── nsddata_timeseries/          # Raw timeseries
│   └── subj01/ ~ subj08/
├── nsddata_stimuli/             # 이미지 파일
│   └── images/                  # 73,000 images
├── nsddata_behavior/            # 행동 데이터
└── nsddata_other/               # 추가 데이터
```

---

## 4.3 전처리 상태

### GLMsingle Betas

| 항목 | 값 |
|------|-----|
| **Method** | GLMsingle (Prince et al., 2022) |
| **Output** | Single-trial beta estimates |
| **Format** | NIFTI (volume) |
| **Spaces** | Native, fsaverage, MNI |

### 전처리 단계

| Step | Description |
|------|-------------|
| **Motion Correction** | FSL MCFLIRT |
| **Distortion Correction** | Fieldmap-based |
| **Registration** | FreeSurfer-based |
| **GLM** | GLMsingle (optimized HRF per voxel) |
| **Denoising** | Regularization, noise pool regression |

---

## 4.4 Noise Ceiling Estimation

### 반복 이미지

| 항목 | 값 |
|------|-----|
| **Repeat Trials** | 각 이미지 3회 반복 (대부분) |
| **Purpose** | Noise ceiling 계산 |
| **Metric** | Split-half reliability |

### Noise Ceiling 해석

```
Noise ceiling = 최대 예측 가능한 variance
모델 성능 = R² / Noise ceiling × 100%
```

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 COCO Annotations

### Object Detection

| 항목 | 값 |
|------|-----|
| **Categories** | 80 object categories |
| **Format** | Bounding boxes |
| **Examples** | person, car, dog, chair, ... |

### Semantic Segmentation

| 항목 | 값 |
|------|-----|
| **Type** | Instance segmentation |
| **Format** | Pixel-wise masks |
| **Categories** | 80 object categories |

### Image Captions

| 항목 | 값 |
|------|-----|
| **Captions/Image** | 5 captions |
| **Source** | Human annotators |
| **Use** | Semantic feature extraction |

---

## 5.2 NSD-specific Annotations

### Trial Information

| 항목 | 값 |
|------|-----|
| **Image ID** | COCO image ID |
| **Trial Timing** | Onset, duration |
| **Response** | Old/New judgment |
| **Accuracy** | Correct/Incorrect |
| **RT** | Reaction time |

### Shared 1000 Status

| 항목 | 값 |
|------|-----|
| **is_shared** | 공유 이미지 여부 |
| **共유 across** | 8명 전체 |

---

## 5.3 External Annotations

### ROI Masks

| ROI | Description |
|-----|-------------|
| **V1-V4** | Retinotopy-defined visual areas |
| **FFA** | Face-selective fusiform area |
| **PPA** | Scene-selective parahippocampal area |
| **OPA** | Occipital place area |
| **LOC** | Lateral occipital complex |
| **EBA** | Extrastriate body area |

### DNN Feature Predictions

연구에서 사용된 DNN 모델 예측:

| Model | Layers | Purpose |
|-------|--------|---------|
| **AlexNet** | conv1-fc8 | Classic baseline |
| **VGG19** | conv1-fc8 | Deep features |
| **ResNet50** | res1-res5 | Modern baseline |
| **CLIP** | vision encoder | Multimodal |

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 Massive Per-subject Data (~30-40h)

### 설명

NSD는 **BEACON 내 가장 긴 per-subject 스캔 시간**을 가진 데이터셋입니다.

| Dataset | Hours/Subject |
|---------|---------------|
| **NSD** | **~30-40h** |
| THINGS-fMRI | ~14h |
| UT Austin NL | ~6-9h |
| 일반 fMRI | ~1-2h |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Individual Models** | 개인별 정밀한 모델 훈련 가능 |
| **Within-subject Reliability** | 높은 신뢰도 |
| **Noise Ceiling** | 정확한 상한선 추정 |

---

## 6.2 COCO Image Database

### 설명

NSD는 **Microsoft COCO 데이터베이스**의 자연 장면 이미지를 사용합니다.

### COCO의 장점

| 특성 | 값 |
|------|-----|
| **Diversity** | 91개 카테고리, 다양한 장면 |
| **Complexity** | 이미지당 평균 7.7개 객체 |
| **Annotations** | Detection, segmentation, captions |
| **AI Benchmark** | 컴퓨터 비전 표준 벤치마크 |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **AI-Brain Alignment** | DNN 모델과 직접 비교 |
| **Object Recognition** | 다중 객체 인식 연구 |
| **Scene Understanding** | 장면 이해 연구 |

---

## 6.3 Ultra-high Resolution 7T

### 설명

NSD는 **7T 스캐너**에서 **1.8mm 해상도**로 촬영되었습니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Fine-grained Patterns** | 세밀한 시각 피질 패턴 |
| **Layer Analysis** | 피질 층 분석 가능성 |
| **Subcortical Detail** | 시상, 상구 등 세부 |

---

## 6.4 Benchmark for Scene Reconstruction

### 설명

NSD는 **fMRI 기반 이미지 재구성의 de facto 벤치마크**가 되었습니다.

### 최근 연구

| Study | Method | Result |
|-------|--------|--------|
| **Takagi & Nishimoto (2022)** | Stable Diffusion | High-quality reconstruction |
| **Ozcelik & VanRullen (2023)** | Latent Diffusion | State-of-the-art |
| **Various (2023-2025)** | Generative models | Continuous improvement |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Reconstruction Benchmark** | Image reconstruction 평가 |
| **Generative Models** | Diffusion models 훈련 |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | ❌ (N=8, 부적합) | - |
| **Object** | **BM-OBJECT-80 ⭐** | - |
| **Scene** | **BM-SCENE-TYPE ⭐** | - |
| **Semantic** | **BM-CATEGORY-SUPER ⭐** | - |
| **Encoding** | **BM-DNN-ENCODING ⭐** | - |
| **RSA** | **BM-RSA-COCO ⭐** | - |

---

## 7.2 Object Recognition Tasks

### BM-OBJECT-80: COCO 80-way Object Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | 80 COCO object categories |
| **Input** | Single-trial beta (per image) |
| **Metric** | Top-1 Accuracy, Top-5 Accuracy |
| **난이도** | Hard |
| **과학적 가치** | ⭐⭐⭐ (Object recognition benchmark) |

### BM-OBJECT-PRESENCE: Object Presence Detection

| 항목 | 내용 |
|------|------|
| **Target** | Binary (object present/absent) per category |
| **Input** | Single-trial beta |
| **Metric** | AUC-ROC, F1 |
| **난이도** | Medium |

---

## 7.3 Scene Understanding Tasks

### BM-SCENE-TYPE: Indoor/Outdoor Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (indoor/outdoor) |
| **Input** | Single-trial beta |
| **Metric** | Balanced Accuracy |
| **난이도** | Easy-Medium |

### BM-SCENE-CATEGORY: Scene Category Classification

| 항목 | 내용 |
|------|------|
| **Target** | Scene categories (kitchen, street, beach, ...) |
| **Input** | Single-trial beta |
| **Metric** | Accuracy, Macro F1 |
| **난이도** | Medium-Hard |

---

## 7.4 Encoding Model Tasks

### BM-DNN-ENCODING: DNN Feature → Brain Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Voxel-wise brain activity |
| **Input** | DNN features (ResNet, CLIP, etc.) |
| **Metric** | Noise-normalized R² |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐⭐ (AI-Brain alignment) |

```python
# Implementation
from beacon.tasks import EncodingModelTask

# DNN features as input
dnn_features = extract_resnet_features(images)  # (n_images, n_features)

# Brain betas as target
brain_betas = load_nsd_betas(subject='subj01')  # (n_images, n_voxels)

# Ridge regression
task = EncodingModelTask(
    X=dnn_features,
    y=brain_betas,
    noise_ceiling=load_noise_ceiling('subj01')
)

# Noise-normalized R²
r2_normalized = task.evaluate() / noise_ceiling
```

---

## 7.5 RSA Tasks

### BM-RSA-COCO: Representational Similarity with COCO ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Neural RDM ~ Semantic RDM correlation |
| **Input** | Single-trial betas |
| **Metric** | Spearman r |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐ (Representational geometry) |

---

## 7.6 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-DNN-ENCODING** | 핵심 benchmark, SOTA 비교 | Medium |
| 2 | **BM-OBJECT-80** | COCO 직접 활용 | Hard |
| 3 | **BM-RSA-COCO** | Representational 분석 | Medium |
| 4 | BM-SCENE-TYPE | 상대적으로 Easy | Easy-Medium |
| 5 | BM-OBJECT-PRESENCE | Multi-label 버전 | Medium |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 GLMsingle

### 이미 완료된 전처리

NSD 데이터는 **GLMsingle**으로 완전히 전처리되어 있습니다.

### GLMsingle 특징

| Feature | Description |
|---------|-------------|
| **HRF Optimization** | 복셀별 최적 HRF |
| **Regularization** | Ridge + Fractional ridge |
| **Noise Pool** | 노이즈 복셀 regression |
| **Single-trial Estimates** | 시행별 beta 추정 |

### 출력 형식

| Output | Description |
|--------|-------------|
| **Betas (native)** | 원본 해상도 (1.8mm) |
| **Betas (fsaverage)** | FreeSurfer 표면 공간 |
| **Betas (MNI)** | MNI152 볼륨 공간 |
| **Noise Ceiling** | 복셀별 신뢰도 |

---

## 8.2 추가 전처리 (필요 시)

### 표면 기반 분석

```python
# fsaverage 공간에서 분석
betas_fsaverage = load_betas(subject='subj01', space='fsaverage')
# shape: (n_trials, n_vertices)
```

### 볼륨 기반 분석

```python
# MNI 공간에서 분석
betas_mni = load_betas(subject='subj01', space='MNI')
# shape: (n_trials, x, y, z)
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Vision 데이터셋 비교

| 항목 | NSD | THINGS-fMRI | BOLD Moments |
|------|-----|-------------|--------------|
| **N** | 8 | 3 | 10 |
| **Scanner** | **7T** | 3T | 3T |
| **Voxel** | 1.8mm | 2mm | (확인) |
| **Stimuli** | 73,000 images | 8,740 images | 1,102 videos |
| **Type** | Natural scenes | Objects | Short videos |
| **Hours/Subject** | **~30-40h** | ~14h | (확인) |
| **Preprocessing** | GLMsingle | GLMsingle | Raw |
| **AI Benchmark** | ⭐⭐⭐ (SOTA) | ⭐⭐ | ⭐ |

---

## 9.2 BEACON 내 고유 기여

| 측면 | NSD의 고유 가치 |
|------|----------------|
| **Per-subject Data** | ~30-40h (BEACON 최대) |
| **Image Count** | 73,000 unique (BEACON 최다) |
| **AI Benchmark** | Scene reconstruction SOTA |
| **COCO Link** | 표준 CV 벤치마크 연결 |
| **Preprocessing** | GLMsingle betas 완비 |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 0: 데이터 접근

- [ ] NSD 웹사이트 방문 (https://naturalscenesdataset.org/)
- [ ] AWS S3에서 데이터 다운로드
- [ ] 필요한 subset 선택 (betas, stimuli, etc.)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/nsd.py` 생성
- [ ] `NSDDataset` 클래스 구현
- [ ] Registry 등록
- [ ] 메서드 구현:
  - [ ] `load_betas()` - GLMsingle betas
  - [ ] `load_stimuli()` - COCO images
  - [ ] `load_coco_annotations()` - Object/scene labels
  - [ ] `get_noise_ceiling()` - Noise ceiling values
  - [ ] `get_shared_1000()` - Shared images

## Phase 2: Tasks 구현

- [ ] **BM-DNN-ENCODING** 구현
- [ ] **BM-OBJECT-80** 구현
- [ ] **BM-RSA-COCO** 구현

## Phase 3: Validation

- [ ] DATASETS.md 업데이트
- [ ] Baseline 측정 (ResNet, CLIP)
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Allen, E. J., St-Yves, G., Wu, Y., Breedlove, J. L., Prince, J. S., Dowdle, L. T., ... & Kay, K. N. (2022). A massive 7T fMRI dataset to bridge cognitive neuroscience and artificial intelligence. *Nature Neuroscience*, 25(1), 116-126. https://doi.org/10.1038/s41593-021-00962-x

## 관련 논문

> Prince, J. S., Charest, I., Kurzawski, J. W., Pyles, J. A., Tarr, M. J., & Kay, K. N. (2022). Improving the accuracy of single-trial fMRI response estimates using GLMsingle. *eLife*, 11, e77599.

> Takagi, Y., & Nishimoto, S. (2023). High-resolution image reconstruction with latent diffusion models from human brain activity. *CVPR*.

## 데이터 접근

- **NSD Website**: https://naturalscenesdataset.org/
- **AWS Open Data**: https://registry.opendata.aws/nsd/
- **S3 Bucket**: s3://natural-scenes-dataset

## 인용 형식

```bibtex
@article{allen2022massive,
  title={A massive 7T fMRI dataset to bridge cognitive neuroscience and artificial intelligence},
  author={Allen, Emily J and St-Yves, Ghislain and Wu, Yihan and Breedlove, Jesse L and Prince, Jacob S and Dowdle, Logan T and Nau, Matthias and Caron, Brad and Pestilli, Franco and Charest, Ian and others},
  journal={Nature Neuroscience},
  volume={25},
  number={1},
  pages={116--126},
  year={2022},
  publisher={Nature Publishing Group}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 NSD 통합 문서화
> **다음 단계**:
>   1. NSD 웹사이트에서 데이터 다운로드
>   2. Dataset class 구현
>   3. BM-DNN-ENCODING task 구현 (핵심 benchmark)
>   4. ResNet/CLIP baseline 측정
