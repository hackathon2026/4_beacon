# Vision Domain

> Datasets focusing on visual processing, object recognition, and scene understanding.

---

### HCP 7T Movie

| Item | Value |
|------|-------|
| **Description** | Human Connectome Project 7T ultra-high field fMRI during movie watching |
| **N** | 184 (7T scanned), 178 (movie-watching data) |
| **Age** | 22-35세 (HCP Young Adult) |
| **Sex** | ~50:50 (HCP 전체 균형) |
| **Paradigm** | Passive movie clip watching + Resting-state |
| **Stimuli** | Creative Commons (CC) + Hollywood (HO) movie clips |
| **Duration** | ~1시간 (4 movie runs × ~12-14min) + 2 REST runs |
| **TR** | 1000ms |
| **TE** | 22.2ms |
| **Flip Angle** | 45° |
| **Voxel Size** | **1.6mm isotropic** (ultra-high resolution) |
| **Multiband** | Factor 5 |
| **Scanner** | **7T** Siemens Magnetom, 32-channel Nova |
| **Institution** | CMRR, University of Minnesota |
| **Domains** | Vision > Cognition |
| **Functions** | Visual hierarchy, Fluid intelligence prediction, Personality prediction |
| **Preprocessing** | ✅ HCP Minimal Preprocessing Pipeline + ICA-FIX |
| **Resting-state** | ✅ REST1, REST4 포함 |
| **Status** | 📦 별도 접근 필요 (ConnectomeDB) |

**Key Papers**:
- [Van Essen et al. (2013) *NeuroImage*](https://doi.org/10.1016/j.neuroimage.2013.05.041) — HCP overview
- [Glasser et al. (2013) *NeuroImage*](https://doi.org/10.1016/j.neuroimage.2013.04.127) — Minimal preprocessing
- [Finn et al. (2018) *Nat Commun*](https://doi.org/10.1038/s41467-018-04387-2) — Movie-watching ISC
- [Finn et al. (2021) *PNAS*](https://doi.org/10.1073/pnas.2024250118) — Movie-watching predicts cognition (r=0.41, **Tier 0**)
- [Esteban et al. (2025) *Sci Data*](https://doi.org/10.1038/s41597-025-05049-x) — Open HCP preprocessing

**Data Access**:
- **ConnectomeDB**: https://db.humanconnectome.org/
- 계정 등록 + Data Use Terms 동의 필요
- Aspera Connect 권장 (대용량 다운로드)

**Session Structure**:
```
Session 1: REST1 (~15min) + MOVIE1 (~12min) + MOVIE2 (~14min)
Session 4: REST4 (~15min) + MOVIE3 (~12min) + MOVIE4 (~14min)
```

**Behavioral Data** (HCP 측정):
- **Fluid Intelligence**: PMAT24 (Progressive Matrices)
- **Processing Speed**: Pattern Comparison, ProcSpeed
- **Memory**: PicSeq, ListSort
- **Personality**: NEO-FFI Big Five (O, C, E, A, N)
- **Emotion**: ASR (Adult Self-Report)
- **Language**: PicVocab, ReadEng

**Unique Features**:
- **7T Ultra-high Field**: 1.6mm voxel (BEACON 내 가장 높은 해상도)
- **대규모 N**: 184명 (7T 데이터 중 최대 규모)
- **광범위한 HCP Behavioral**: 수백 개 인지/성격/정서 측정치
- **3T-7T Paired Data**: 모든 7T 피험자가 3T에서도 스캔됨
- **완전 전처리**: HCP Pipeline + ICA-FIX 적용 완료
- **Resting-state 포함**: Movie vs Rest 비교 가능

**BEACON Tasks (제안)**:
- **BM-COGNITION-FLUID ⭐** (PMAT24 fluid intelligence prediction)
- **BM-SEX ✅** (N=178, balanced)
- **BM-PERSONALITY ⭐** (NEO-FFI Big Five prediction)
- BM-PROCSPEED (Processing speed prediction)
- BM-AGE ⚠️ (22-35세 좁은 범위로 어려움)
- BM-MOVIE-REST-FC (Functional connectivity: movie vs rest)

**⚠️ Notes**:
- ConnectomeDB 등록 필요 (무료)
- Restricted data (연령 등) 접근 시 추가 동의 필요
- 데이터 용량 큼 (수 TB)
- 연령 범위가 좁아 BM-AGE는 어려움

**Comprehensive Report**: `docs/datasets/hcp-7t-movie/hcp-7t-movie-comprehensive-report.md`

---

### NSD (Natural Scenes Dataset)

| Item | Value |
|------|-------|
| **Description** | 대규모 7T fMRI for 73,000 COCO images - AI-brain alignment benchmark |
| **N** | 8 subjects (dense sampling: ~30-40h/subject) |
| **Age** | 19-32세 |
| **Sex** | 5F, 3M |
| **Paradigm** | Continuous recognition task (old/new judgment) |
| **Stimuli** | 73,000 unique COCO images (9,000-10,000/subject) |
| **Sessions** | 30-40 sessions/subject (1년에 걸쳐) |
| **Trials** | 22,500-30,000 trials/subject |
| **Duration** | ~30-40h/subject |
| **TR** | 1600ms |
| **TE** | 22.0ms |
| **Flip Angle** | 68° |
| **Voxel Size** | **1.8mm isotropic** |
| **Multiband** | Factor 2 |
| **Scanner** | **7T** Siemens Magnetom, 32-channel |
| **Institution** | CMRR, University of Minnesota |
| **Domains** | Vision |
| **Functions** | Object recognition, Scene reconstruction, DNN-brain alignment |
| **Preprocessing** | ✅ GLMsingle single-trial betas 제공 |
| **Status** | 📦 별도 접근 필요 (AWS Open Data) |

**Key Papers**:
- [Allen et al. (2022) *Nat Neurosci*](https://doi.org/10.1038/s41593-021-00962-x) — Dataset paper
- [Prince et al. (2022) *eLife*](https://doi.org/10.7554/eLife.77599) — GLMsingle
- [Takagi & Nishimoto (2023) *CVPR*](https://doi.org/10.1109/CVPR52729.2023.01389) — Image reconstruction

**Data Access**:
- **Website**: https://naturalscenesdataset.org/
- **AWS S3**: s3://natural-scenes-dataset (공개)
- **Registry**: https://registry.opendata.aws/nsd/

**Annotations**:
- **COCO Annotations**: 80 object categories, instance segmentation, 5 captions/image
- **Trial Info**: Image ID, onset, duration, response (old/new), RT
- **Shared 1000**: 모든 8명이 공유하는 1,000개 이미지 (inter-subject comparison)
- **ROI Masks**: V1-V4, FFA, PPA, OPA, LOC, EBA (retinotopy + localizers)
- **Noise Ceiling**: Split-half reliability (반복 측정)

**Available Data**:
- `nsddata_betas/`: Single-trial betas (native, fsaverage, MNI)
- `nsddata_timeseries/`: Raw timeseries
- `nsddata_stimuli/`: 73,000 images
- `nsddata_behavior/`: Behavioral responses
- Eye tracking, Pulse/respiration, Diffusion MRI

**Unique Features**:
- **~30-40h/subject**: BEACON 내 가장 긴 per-subject 스캔 시간
- **73,000 images**: BEACON 내 최다 이미지
- **COCO database**: 표준 컴퓨터 비전 벤치마크와 직접 연결
- **GLMsingle betas**: 최적화된 single-trial estimates
- **Noise ceiling**: 예측 가능한 최대 성능 추정 가능
- **Image reconstruction benchmark**: Diffusion model 기반 재구성의 de facto 표준

**BEACON Tasks (제안)**:
- **BM-DNN-ENCODING ⭐** (DNN features → Brain prediction, noise-normalized R²)
- **BM-OBJECT-80 ⭐** (80-way COCO object classification)
- **BM-RSA-COCO ⭐** (Neural-semantic RDM correlation)
- BM-SCENE-TYPE (Indoor/Outdoor classification)
- BM-OBJECT-PRESENCE (Multi-label object detection)

**⚠️ Notes**:
- N=8로 BM-SEX, BM-AGE **부적합** (Within-subject 분석 최적화)
- 데이터 용량 큼 (수 TB)
- GLMsingle betas 사용 권장 (raw timeseries 대비 성능 향상)

**Comprehensive Report**: `docs/datasets/nsd/nsd-comprehensive-report.md`

---

### THINGS-fMRI (ds004192)

| Item | Value |
|------|-------|
| **Description** | Large-scale fMRI during object image viewing (720 categories, 8,740 images) |
| **N** | 3 (dense sampling: ~14h/subject, 12 sessions each) |
| **Age** | ~25세 (mean: 25.33) |
| **Paradigm** | Object image viewing + oddball detection |
| **Stimuli** | 8,740 unique object images from 720 concepts (THINGS database) |
| **Duration** | ~70 min/session × 12 sessions = ~14h/subject |
| **TR** | 1.5s |
| **Voxel Size** | 2mm isotropic |
| **Slices** | 60 axial (whole-brain) |
| **Scanner** | 3T Siemens Prisma, 32-channel head coil |
| **Domains** | Vision |
| **Functions** | Object recognition, Representational similarity, Encoding models |
| **Status** | ✅ Ready (fMRIPrep 20.2.0 + GLMsingle derivatives on OpenNeuro) |
| **Path** | `/storage/connectome/kimbo/ds004192/` |

**Key Papers**:
- [Hebart et al. (2023) *eLife*](https://doi.org/10.7554/eLife.82580) — Dataset paper
- [Hebart et al. (2019) *PLOS ONE*](https://doi.org/10.1371/journal.pone.0223792) — THINGS database

**Annotations**:
- Image-concept mapping (720 concepts, 12 exemplars each)
- Behavioral similarity (4.7M triplet judgments, external THINGS-behavior)
- Single-trial betas (GLMsingle derivatives)

**Preprocessing**:
- ✅ fMRIPrep 20.2.0 derivatives included on OpenNeuro
- ✅ GLMsingle single-trial betas available
- ✅ Noise ceiling estimates available

**Unique Features**:
- **Dense per-subject sampling**: ~65,000 TRs/subject vs ~500-2000 in typical studies
- **Comprehensive object coverage**: 720 categories (BEACON 최대)
- **Multi-modal companion**: THINGS-MEG (4 subjects, 22,448 images)
- **Behavioral ground-truth**: 4.7M similarity judgments (THINGS-behavior)

**BEACON Tasks**:
- BM-OBJECT-720 ⭐ (720-way object classification)
- BM-ANIMACY ✅ (animate vs inanimate)
- BM-SIZE ✅ (real-world size regression)
- BM-RSA-SIMILARITY ⭐ (neural-behavioral RDM correlation)

**⚠️ Notes**:
- N=3이므로 BM-SEX, BM-AGE 부적합
- 이미 전처리 완료 → fMRIPrep 재실행 불필요
- THINGS-behavior 데이터 별도 다운로드 필요 (https://things-initiative.org/)

**Comprehensive Report**: `docs/datasets/things-fmri/things-fmri-ds004192-comprehensive-report.md`

---

### BOLD Moments (ds005165)

| Item | Value |
|------|-------|
| **Description** | 3초 짧은 동영상에 대한 시각 이벤트 처리 fMRI - 행동 인식 벤치마크 |
| **OpenNeuro ID** | [ds005165](https://openneuro.org/datasets/ds005165) |
| **N** | 10 subjects |
| **Age** | (확인 필요) |
| **Paradigm** | Passive viewing of short videos |
| **Stimuli** | 1,102 unique 3-second videos |
| **Video Sources** | Moments in Time, Multi-Moments in Time, Memento10k |
| **Duration** | ~55min total video content |
| **TR** | (확인 필요) |
| **Scanner** | 3T |
| **Domains** | Vision |
| **Functions** | Short event processing, Action recognition (339 categories), Memorability |
| **Status** | 📦 Raw (✅ 완료 896G, fMRIPrep 필요) |
| **Path** | `/storage/connectome/kimbo/ds005165/` |

**Key Papers**:
- [Lahner et al. (2024) *Nat Commun*](https://doi.org/10.1038/s41467-024-50310-3) — Dataset paper

**Annotations**:
- **Word-level descriptions**: Action verbs, nouns (행동 분류, 객체 인식)
- **Sentence-level descriptions**: Natural language sentences (이벤트 이해)
- **Memorability scores**: Memento10k 기반 기억 가능성 점수 (0-1)
- **Action categories**: 339 Moments in Time action categories

**DNN Features**:
- **TSM ResNet50**: Temporal Shift Module + ResNet50
- Training: Moments in Time dataset
- Video-level feature embeddings 제공

**Unique Features**:
- **3초 동영상**: BEACON 내 유일한 짧은 비디오 자극 (images vs long movies)
- **339 action categories**: BEACON 내 최다 행동 카테고리
- **Memorability scores**: BEACON 내 유일한 기억 가능성 점수
- **Word + Sentence descriptions**: 다중 레벨 의미 기술
- **TSM ResNet50 features**: 비디오 DNN 모델 연결

**Research Findings** (원 논문):
- 피질 영역과 비디오 DNN 층 사이의 계층적 일치 확인
- 기억 가능성 점수가 두정엽 피질까지 확장

**BEACON Tasks (제안)**:
- **BM-ACTION-339 ⭐** (339-way action classification from brain activity)
- **BM-MEMORABILITY ⭐** (Memorability score prediction)
- **BM-VIDEO-DNN-ENCODING ⭐** (TSM features → Brain prediction)
- **BM-VIDEO-SENTENCE ⭐** (Sentence-level semantic prediction)
- BM-VIDEO-WORD (Word-level semantic prediction)

**⚠️ Notes**:
- N=10으로 BM-SEX, BM-AGE **부적합** (Action/Event 분석 최적화)
- fMRIPrep 필요 (10 subjects)
- 촬영 파라미터 확인 필요 (TR, voxel size)
- GitHub starter code 제공: https://github.com/blahner/BOLDMomentsDataset

**Comprehensive Report**: `docs/datasets/bold-moments/bold-moments-ds005165-comprehensive-report.md`
