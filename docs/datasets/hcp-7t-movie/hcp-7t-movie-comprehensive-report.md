# HCP 7T Movie Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset Name**: Human Connectome Project 7T Movie-Watching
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
| **Dataset Name** | Human Connectome Project 7T Movie-Watching |
| **Project** | HCP Young Adult (HCP-YA) |
| **Data Source** | ConnectomeDB |
| **N (7T Scanned)** | 184명 |
| **N (Movie-Watching)** | 178명 (일부 누락) |
| **Scanner** | **7T** Siemens Magnetom |
| **Voxel Size** | 1.6mm isotropic |
| **TR** | ~1.0s |
| **Runs** | 4 movie runs + 2 REST runs |
| **Movie Duration** | 각 ~12-14분 (총 ~1시간) |
| **Stimuli** | Creative Commons (CC) + Hollywood (HO) clips |
| **Resting-state** | ✅ 포함 (REST1, REST4) |
| **Behavioral Data** | ✅ 광범위한 HCP 행동 데이터 |
| **Preprocessing** | ✅ HCP Minimal Preprocessing Pipeline |
| **Status** | 📦 별도 접근 필요 (ConnectomeDB 등록) |

---

## 1.2 핵심 특징

### BEACON 내 위치

| 특성 | HCP 7T Movie | 다른 데이터셋 |
|------|-------------|--------------|
| **Scanner** | **7T** (ultra-high field) | 대부분 3T |
| **Voxel Size** | 1.6mm | 2-3mm |
| **N** | 178-184 | 8-86 |
| **Preprocessing** | ✅ 완료 (HCP Pipeline) | 대부분 Raw |
| **Behavioral Data** | ✅ 광범위 (cognition, personality 등) | 제한적 |
| **3T Comparison** | ✅ 동일 피험자 3T 데이터 | 없음 |

---

## 1.3 데이터 접근

| 항목 | 값 |
|------|-----|
| **데이터 소스** | ConnectomeDB (https://db.humanconnectome.org/) |
| **접근 방식** | 계정 등록 + 데이터 사용 동의 필요 |
| **로컬 경로** | (별도 다운로드 필요) |
| **크기** | 수 TB (전체 7T 데이터) |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

Human Connectome Project (HCP)는 **인간 뇌 연결성의 완전한 지도**를 만들기 위한 NIH 주도 대규모 프로젝트입니다.

### HCP 7T 영상의 목적

1. **Ultra-high Resolution**: 7T로 더 세밀한 뇌 구조/기능 측정
2. **Layer-specific Activity**: 피질 층별 활동 연구 가능
3. **Retinotopy**: 시각 피질의 정밀한 지형도
4. **Movie-watching**: 자연스러운 자극에 대한 고해상도 뇌 활동

### 7T의 장점

| 특성 | 3T | 7T |
|------|-----|-----|
| **Field Strength** | 3 Tesla | **7 Tesla** |
| **SNR** | 기준 | ~2배 증가 |
| **Voxel Size** | 2-3mm | **1.6mm** |
| **Spatial Resolution** | 표준 | 초고해상도 |
| **Layer Resolution** | 어려움 | 가능 |
| **Artifacts** | 적음 | 주의 필요 (susceptibility) |

**BEACON 활용 가치**:
- **Ultra-high Resolution**: 세밀한 공간 패턴 분석
- **Large N**: 178명으로 개인차 연구 가능
- **Comprehensive Behavioral**: 인지, 성격 등 광범위한 행동 데이터
- **3T-7T Comparison**: 필드 강도 효과 연구

---

## 2.2 연구팀 및 기관

### HCP Consortium

| 기관 | 역할 |
|------|------|
| **Washington University in St. Louis** | 주도 기관, 데이터 수집 |
| **University of Minnesota** | 7T 스캐닝, CMRR |
| **Harvard/MGH** | 확산 MRI |
| **Oxford University** | 분석 파이프라인 |

### 주요 연구자

| 역할 | 이름 |
|------|------|
| **PI** | David Van Essen (WashU) |
| **7T Lead** | Essa Yacoub (UMN) |
| **Pipeline** | Matthew Glasser (WashU) |

### 펀딩

- **NIH Blueprint**: U54MH091657
- **NIH 16 Institutes**: 다중 기관 지원

---

## 2.3 실험 설계

### 7T Scanning Sessions

HCP 7T 피험자들은 **4개 스캐닝 세션**에 참여했습니다:

```
Session 1: REST1 + MOVIE1 + MOVIE2
Session 4: REST4 + MOVIE3 + MOVIE4
(Session 2-3: Retinotopy)
```

### 세션 구성

| Session | Runs | Content | Duration |
|---------|------|---------|----------|
| **Session 1** | REST1 | Resting-state | ~15min |
| | MOVIE1 | Movie clips | ~12-14min |
| | MOVIE2 | Movie clips | ~12-14min |
| **Session 4** | REST4 | Resting-state | ~15min |
| | MOVIE3 | Movie clips | ~12-14min |
| | MOVIE4 | Movie clips | ~12-14min |

### 영화 자극 유형

| Type | Description | Source |
|------|-------------|--------|
| **CC** | Creative Commons | 독립 영화, 무료 라이선스 |
| **HO** | Hollywood | Hollywood 영화 클립 (Cutting et al. 2012) |
| **Repeat** | Vimeo validation | 공통 검증 클립 |

### 영화 클립 구성

각 MOVIE run은 여러 개의 짧은 클립으로 구성 (각 1-4.3분):

| Run | Total Duration | Clip Count | Clip Types |
|-----|----------------|------------|------------|
| MOVIE1 | ~12min | 5-7 clips | CC + Repeat |
| MOVIE2 | ~14min | 5-7 clips | HO + Repeat |
| MOVIE3 | ~12min | 5-7 clips | CC + Repeat |
| MOVIE4 | ~14min | 5-7 clips | HO + Repeat |

---

## 2.4 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Magnetom 7T |
| **Coil** | 32-channel Nova head coil |
| **Institution** | Center for Magnetic Resonance Research (CMRR), UMN |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Gradient-echo EPI |
| **TR** | 1000 ms |
| **TE** | 22.2 ms |
| **Flip Angle** | 45° |
| **Voxel Size** | 1.6 × 1.6 × 1.6 mm |
| **FOV** | 208 × 208 mm |
| **Slices** | 85 |
| **Coverage** | Whole brain |
| **Multiband Factor** | 5 |
| **Phase Encoding** | AP / PA (2 acquisitions) |

### 구조적 영상 (T1w, T2w)

| 파라미터 | T1w | T2w |
|---------|-----|-----|
| **Voxel Size** | 0.7mm isotropic | 0.7mm isotropic |
| **Sequence** | MPRAGE | SPACE |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

### 7T 스캔 피험자

| 항목 | 값 |
|------|-----|
| **총 스캔** | 184명 |
| **Movie-watching 포함** | 178명 (일부 제외) |
| **연령 범위** | 22-35세 (HCP-YA 기준) |
| **성별** | 약 50:50 (HCP 전체 균형) |
| **손잡이** | 대부분 오른손잡이 |
| **건강** | 신경학적/정신과적 병력 없음 |

### 3T-7T 중복

7T 피험자들은 모두 **3T에서도 스캔**되었습니다:

| 데이터 | 3T | 7T |
|--------|-----|-----|
| T1w/T2w | ✅ | ✅ |
| Resting-state | ✅ 4 runs | ✅ 2 runs |
| Task fMRI | ✅ 7 tasks | ✅ Movie + Retinotopy |
| Diffusion | ✅ | ❌ |

---

## 3.2 HCP Behavioral Data

### 인지 능력 (Cognition)

HCP는 NIH Toolbox + Penn Cognitive Battery를 사용하여 광범위한 인지 능력을 측정했습니다:

| Domain | Measures |
|--------|----------|
| **Fluid Intelligence** | PMAT24, ListSort, CardSort |
| **Processing Speed** | ProcSpeed, Pattern Comparison |
| **Memory** | PicSeq, WM |
| **Language** | PicVocab, ReadEng |
| **Executive Function** | Flanker, DCCS |
| **Spatial** | VSPLOT, LineOri |

### 성격 및 정서

| Domain | Measures |
|--------|----------|
| **NEO-FFI** | Big Five (O, C, E, A, N) |
| **Emotion** | ASR (Adult Self-Report) |
| **Psychiatric Symptoms** | DSM screening |
| **Life Function** | Life Satisfaction, Social Support |

### BEACON 활용

| 변수 | BEACON Task 가능성 |
|------|-------------------|
| **Fluid Intelligence** | BM-COGNITION-FLUID ⭐ |
| **Processing Speed** | BM-PROCSPEED |
| **NEO Personality** | BM-PERSONALITY-* |
| **Emotion** | BM-EMOTION-TRAIT |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 데이터 접근 방법

### ConnectomeDB

| 항목 | 내용 |
|------|------|
| **URL** | https://db.humanconnectome.org/ |
| **등록** | 무료 계정 필요 |
| **동의서** | Restricted Data Use Terms (필요 시) |
| **다운로드** | Aspera Connect 권장 |

### 데이터 패키지

| Package | Content | Size |
|---------|---------|------|
| **7T fMRI (1.6mm)** | 원본 해상도 | 매우 큼 |
| **7T fMRI (2.0mm)** | 3T 비교용 | 큼 |
| **HCP Minimal Preprocessed** | 전처리 완료 | 권장 |
| **Behavioral/Restricted** | 행동 데이터 | 작음 |

---

## 4.2 전처리 상태

### HCP Minimal Preprocessing Pipeline

| 단계 | 내용 | Status |
|------|------|--------|
| **PreFreeSurfer** | T1w/T2w distortion correction | ✅ |
| **FreeSurfer** | Surface reconstruction | ✅ |
| **PostFreeSurfer** | Surface processing | ✅ |
| **fMRIVolume** | Motion, distortion, registration | ✅ |
| **fMRISurface** | CIFTI generation | ✅ |
| **ICA-FIX** | Denoising | ✅ |

### 출력 형식

| Format | Description |
|--------|-------------|
| **NIFTI (volume)** | MNI volume space |
| **GIFTI (surface)** | fsLR surface space |
| **CIFTI (grayordinates)** | Surface + subcortical volume |

---

## 4.3 영화 자극 정보

### 자극 파일

| File Type | Description | Availability |
|-----------|-------------|--------------|
| **MP4 videos** | 영화 클립 | ConnectomeDB (별도) |
| **Timing files** | 클립 시작/종료 | ConnectomeDB |
| **Repeat clip** | Vimeo validation | 모든 run에 공통 |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 HCP Behavioral Measures

### NIH Toolbox Cognition

| Measure | Abbreviation | Description |
|---------|--------------|-------------|
| **Picture Vocabulary** | PicVocab | 어휘력 |
| **Reading Recognition** | ReadEng | 읽기 능력 |
| **List Sorting** | ListSort | 작업 기억 |
| **Picture Sequence Memory** | PicSeq | 에피소드 기억 |
| **Flanker** | Flanker | 억제 제어 |
| **Dimensional Change Card Sort** | CardSort | 인지 유연성 |
| **Pattern Comparison** | ProcSpeed | 처리 속도 |

### Penn Cognitive Battery

| Measure | Abbreviation | Description |
|---------|--------------|-------------|
| **Progressive Matrices** | PMAT24 | 유동 지능 |
| **Penn Word Memory** | IWRD | 언어 기억 |
| **Variable Short Penn Line Orientation** | VSPLOT | 공간 능력 |

### NEO-FFI Personality

| Factor | Description |
|--------|-------------|
| **Openness** | 경험에 대한 개방성 |
| **Conscientiousness** | 성실성 |
| **Extraversion** | 외향성 |
| **Agreeableness** | 친화성 |
| **Neuroticism** | 신경증 |

---

## 5.2 Movie Clip Annotations (외부)

### 연구에서 사용된 Annotation

HCP 영화 데이터를 사용한 연구에서 생성된 annotation:

| Study | Annotation Type |
|-------|----------------|
| **Cutting et al. 2012** | Scene boundaries (Hollywood) |
| **Various ISC studies** | Event boundaries |
| **Encoding studies** | Semantic features |

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 7T Ultra-high Field

### 설명

HCP 7T Movie는 **BEACON 내 가장 높은 자기장 강도 (7T)**를 사용한 영화 시청 데이터셋입니다.

### 7T의 장점

| 특성 | 효과 |
|------|------|
| **SNR 증가** | 약 2배 (vs 3T) |
| **Spatial Resolution** | 1.6mm (vs 2-3mm) |
| **BOLD Sensitivity** | 더 높은 대비 |
| **Layer Specificity** | 피질 층 분석 가능 |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Fine-grained Patterns** | 더 세밀한 공간 패턴 분석 |
| **Subcortical Detail** | 소뇌, 뇌간 등 세부 구조 |
| **3T-7T Comparison** | 필드 강도 효과 연구 |

---

## 6.2 대규모 피험자 (N=178-184)

### 설명

HCP 7T Movie는 **BEACON 내 가장 큰 7T 영화 시청 데이터셋**입니다.

| Dataset | N | Field |
|---------|---|-------|
| **HCP 7T Movie** | **178-184** | **7T** |
| LPP Multi-talker 7T | 26 | 7T |
| Forrest Gump 7T | 20 | 7T |
| NSD | 8 | 7T |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Statistical Power** | 개인차 연구에 충분한 N |
| **Generalization** | 모델 일반화 평가 |
| **Subgroup Analysis** | 하위 집단 분석 가능 |

---

## 6.3 광범위한 HCP 행동 데이터

### 설명

HCP 피험자들은 **수백 개의 행동/인지/성격 측정**을 받았습니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Cognition Prediction** | 인지 능력 예측 task |
| **Personality Prediction** | 성격 특성 예측 task |
| **Brain-Behavior Relationship** | 뇌-행동 관계 연구 |

---

## 6.4 3T-7T Paired Data

### 설명

모든 7T 피험자는 **동일한 3T 프로토콜**도 완료했습니다.

### 연구 가능성

- 3T vs 7T 비교
- Cross-field prediction
- Resolution effects

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ✅, BM-AGE ⚠️ | - |
| **Cognitive** | **BM-COGNITION-FLUID ⭐** | - |
| **Personality** | **BM-PERSONALITY-* ⭐** | - |
| **Behavioral** | BM-PROCSPEED | - |

---

## 7.2 Cognitive Tasks (⭐ 핵심)

### BM-COGNITION-FLUID: Fluid Intelligence Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | PMAT24 (Progressive Matrices) score |
| **Input** | Movie-watching fMRI (temporal mean or FC) |
| **Metric** | Pearson r, R² |
| **난이도** | Hard |
| **N** | ~178 |
| **과학적 가치** | ⭐⭐⭐ (Intelligence 연구) |

### BM-PROCSPEED: Processing Speed Prediction

| 항목 | 내용 |
|------|------|
| **Target** | Processing Speed composite |
| **Input** | Movie-watching fMRI |
| **Metric** | Pearson r |
| **난이도** | Medium-Hard |

---

## 7.3 Personality Tasks

### BM-PERSONALITY-*: Big Five Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | NEO-FFI scores (O, C, E, A, N) |
| **Input** | Movie-watching fMRI |
| **Metric** | Pearson r (per trait) |
| **난이도** | Hard |
| **과학적 가치** | ⭐⭐ (Personality neuroscience) |

---

## 7.4 Demographic Tasks

### BM-SEX: Sex Classification ✅

| 항목 | 내용 |
|------|------|
| **Target** | Binary (M/F) |
| **Input** | Movie-watching fMRI |
| **Metric** | Balanced Accuracy |
| **난이도** | Easy |
| **N** | ~178 (balanced) |

### BM-AGE: Age Regression ⚠️

| 항목 | 내용 |
|------|------|
| **Target** | Age (continuous) |
| **Input** | Movie-watching fMRI |
| **Metric** | MAE, r |
| **난이도** | Hard |
| **Range** | 22-35세 (좁은 범위) |
| **⚠️ 제한** | 연령 범위가 좁아 어려움 |

---

## 7.5 Movie vs Rest Comparison

### BM-MOVIE-REST-FC: Functional Connectivity Comparison

| 항목 | 내용 |
|------|------|
| **Target** | FC during movie vs rest |
| **Input** | Movie + Rest fMRI |
| **Metric** | FC similarity, prediction improvement |
| **난이도** | Medium |
| **과학적 가치** | State-dependent FC 연구 |

---

## 7.6 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-COGNITION-FLUID** | 핵심 연구 질문, 대규모 N | Medium-Hard |
| 2 | **BM-SEX** | Baseline, 높은 성능 기대 | Easy |
| 3 | **BM-PERSONALITY** | 개인차 연구 | Hard |
| 4 | BM-MOVIE-REST-FC | State comparison | Medium |
| 5 | BM-AGE | 좁은 범위로 어려움 | Hard |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 HCP Minimal Preprocessing Pipeline

### 이미 완료된 전처리

HCP 데이터는 **완전히 전처리된 상태**로 제공됩니다:

| Step | Description |
|------|-------------|
| **Gradient unwarping** | 자기장 비균질성 보정 |
| **Motion correction** | 움직임 보정 |
| **Fieldmap correction** | EPI distortion 보정 |
| **Brain extraction** | 두개골 제거 |
| **Registration** | MNI space 정합 |
| **Intensity normalization** | 신호 정규화 |

### ICA-FIX Denoising

| Step | Description |
|------|-------------|
| **ICA** | 독립 성분 분석 |
| **Classification** | 노이즈 성분 분류 |
| **Regression** | 노이즈 성분 제거 |

---

## 8.2 추가 전처리 (필요 시)

### 추가 고려사항

| 처리 | 필요성 |
|------|--------|
| **Spatial Smoothing** | 분석 목적에 따라 |
| **Temporal Filtering** | 이미 적용됨 |
| **Denoising** | ICA-FIX 적용됨 |

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 7T 데이터셋 비교

| 항목 | HCP 7T Movie | NSD | LPP 7T | Forrest 7T |
|------|-------------|-----|--------|------------|
| **N** | **184** | 8 | 26 | 20 |
| **Voxel** | 1.6mm | 1.8mm | 1.6mm | 1.4mm |
| **TR** | 1.0s | 1.6s | 1.0s | 2.0s |
| **Stimuli** | Movies | Images | Audio | Audio |
| **Duration** | ~1h | ~40h | ~40min | ~2h |
| **Preprocessing** | ✅ Complete | ✅ Complete | ✅ | ⏸️ Partial |
| **Behavioral** | ✅ Extensive | Limited | Limited | Limited |

---

## 9.2 BEACON 내 고유 기여

| 측면 | HCP 7T Movie의 고유 가치 |
|------|-------------------------|
| **N at 7T** | 184명 (7T 최대 규모) |
| **Preprocessing** | 완전 전처리 완료 |
| **Behavioral Data** | 수백 개 측정치 |
| **3T Comparison** | 동일 피험자 3T 데이터 |
| **Resting-state** | REST1, REST4 포함 |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 0: 데이터 접근

- [ ] ConnectomeDB 계정 등록
- [ ] Data Use Terms 동의
- [ ] Aspera Connect 설치
- [ ] 7T Movie data 다운로드
- [ ] Behavioral data 다운로드

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/hcp_7t_movie.py` 생성
- [ ] `HCP7TMovieDataset` 클래스 구현
- [ ] Registry 등록
- [ ] 메서드 구현:
  - [ ] `load_fmri()` - Movie fMRI
  - [ ] `load_behavioral()` - HCP behavioral measures
  - [ ] `load_resting_state()` - REST runs
  - [ ] `get_movie_timing()` - Clip timing

## Phase 2: Tasks 구현

- [ ] **BM-COGNITION-FLUID** 구현
- [ ] **BM-SEX** 구현
- [ ] **BM-PERSONALITY** 구현

## Phase 3: Validation

- [ ] DATASETS.md 업데이트
- [ ] Baseline 측정
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## HCP Publications

> Van Essen, D. C., Smith, S. M., Barch, D. M., Behrens, T. E., Yacoub, E., & Ugurbil, K. (2013). The WU-Minn Human Connectome Project: An overview. *NeuroImage*, 80, 62-79.

> Glasser, M. F., Sotiropoulos, S. N., Wilson, J. A., Coalson, T. S., Fischl, B., Andersson, J. L., ... & Van Essen, D. C. (2013). The minimal preprocessing pipelines for the Human Connectome Project. *NeuroImage*, 80, 105-124.

## Movie-watching Research

> Finn, E. S., Corlett, P. R., Chen, G., Bandettini, P. A., & Constable, R. T. (2018). Trait paranoia shapes inter-subject synchrony in brain activity during an ambiguous social narrative. *Nature Communications*, 9(1), 2043.

> Vanderwal, T., Eilbott, J., & Bhutta, A. (2019). Movie-watching outperforms rest for functional connectivity-based prediction of behavior. *NeuroImage*, 203, 116204.

## 데이터 접근

- **ConnectomeDB**: https://db.humanconnectome.org/
- **HCP Protocol**: https://www.humanconnectome.org/hcp-protocols-ya-7t-imaging

## 인용 형식

```bibtex
@article{vanessen2013hcp,
  title={The WU-Minn Human Connectome Project: An overview},
  author={Van Essen, David C and Smith, Stephen M and Barch, Deanna M and Behrens, Timothy EJ and Yacoub, Essa and Ugurbil, Kamil and WU-Minn HCP Consortium and others},
  journal={NeuroImage},
  volume={80},
  pages={62--79},
  year={2013},
  publisher={Elsevier}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 HCP 7T Movie 통합 문서화
> **다음 단계**:
>   1. ConnectomeDB 계정 등록 및 데이터 접근
>   2. 7T Movie data 다운로드
>   3. Dataset class 구현
>   4. BM-COGNITION-FLUID task 구현 (핵심)
