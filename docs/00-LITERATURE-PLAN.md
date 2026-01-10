# BEACON Must-Read Papers

> Created: 2025-01-04
> Last Updated: 2026-01-04

---

## Literature Map (한눈에 보기)

```
BEACON Literature Map
│
├── A. Benchmarking Methodology ─────────────────────────────────────────────
│   │
│   ├── [T2] #8 Wang et al. 2019 - GLUE Benchmark
│   │        → 벤치마크 설계 원칙, multi-task 평가
│   │
│   └── (Reference) Deng et al. 2009 - ImageNet
│            → 대규모 벤치마크의 선례
│
├── B. Naturalistic Neuroscience ────────────────────────────────────────────
│   │
│   ├── [T1] #4 Hasson et al. 2004 - Intersubject Synchronization ⭐
│   │        → ISC 원논문, naturalistic paradigm의 시작
│   │
│   └── [T2] #7 Nastase et al. 2019 - ISC Tutorial
│            → ISC 실용 가이드, ceiling 추정법
│
├── C. Datasets (BEACON에서 사용하는 5개) ──────────────────────────────────
│   │
│   ├── [T1] #1 Li et al. 2022 - Le Petit Prince ⭐
│   │        → 주요 데이터셋 (EN/CN/FR, 112명, 오디오북)
│   │
│   ├── [T1] #9 Nastase et al. 2021 - Narratives ⭐
│   │        → 최대 규모 (345명, 27 stories, 4.6시간)
│   │
│   ├── [T2] #18 Chen et al. 2017 - Sherlock
│   │        → 영화 + recall (16명, BBC Sherlock)
│   │
│   ├── [T2] #19 Park et al. 2025 - Mr. Bean
│   │        → Scrambled narrative (53명, event sequencing)
│   │
│   └── [T2] #20 Song et al. 2023 - SONG
│            → Multi-context engagement (27명, sitcom+CPT)
│
├── D. Foundation Models ────────────────────────────────────────────────────
│   │
│   ├── [T1] #2 Kim et al. 2023 - SwiFT ⭐
│   │        → Swin 4D Transformer, voxel input (96³×T)
│   │
│   ├── [T1] #3 Dong et al. 2024 - Brain-JEPA ⭐
│   │        → JEPA 구조, ROI input (450×T)
│   │
│   ├── [T3] #12 Choi et al. 2025 - NeuroMamba
│   │        → Mamba backbone, autoregressive
│   │
│   └── [T3] #13 Behrouz et al. 2024 - Brain-Mamba
│            → SSM 기반 fMRI 모델
│
├── E. Tasks & Evaluation ───────────────────────────────────────────────────
│   │
│   ├── [T1] #21 Park et al. 2025 - SEED ⭐ (NEW!)
│   │        → Semantic evaluation, human-aligned metric
│   │
│   ├── [T2] #11 Nunez-Elizalde et al. 2024 - VEM Tutorial
│   │        → Encoding model, ridge regression, 평가법
│   │
│   ├── [T2] #22 Yang et al. 2021 - Deep Imbalanced Regression
│   │        → LDS, FDS 제안 (기초 논문)
│   │
│   ├── [T2] #23 Keramati et al. 2024 - ConR ⭐⭐ (SOTA!)
│   │        → Contrastive regularizer, 모든 기존 방법과 결합 가능
│   │
│   ├── [T3] #24 SoftED - Salles et al. 2024
│   │        → Temporal tolerance metric, 36%+ 평가 개선
│   │
│   └── [T3] #14 Dupré la Tour et al. 2024 - Scaling Ridge
│            → 대규모 encoding 효율화
│
└── F. Technical Methods ────────────────────────────────────────────────────
    │
    ├── [T1] #5 Esteban et al. 2019 - fMRIPrep ⭐
    │        → 전처리 파이프라인
    │
    ├── [T1] #6 Schaefer et al. 2018 - Parcellation ⭐
    │        → 400 ROI atlas (cortical)
    │
    ├── [T3] #15 Power et al. 2012 - FD/DVARS
    │        → Motion QC 기준
    │
    └── [T3] #16 Tian et al. 2020 - Subcortical Atlas
             → 50 ROI (subcortical)

─────────────────────────────────────────────────────────────────────────────
Legend: [T1] = Tier 1 (필수)  [T2] = Tier 2 (확장)  [T3] = Tier 3 (참고)
        ⭐ = 최우선 읽기
```

---

## Tier 1: Core (반드시 먼저 읽기)

BEACON 프로젝트의 핵심 개념을 이해하기 위해 **필수**로 읽어야 하는 논문들.

| # | Paper | Section | Why Read This? |
|---|-------|---------|----------------|
| 1 | **Li et al. 2022** - Le Petit Prince multilingual fMRI corpus | C | 우리의 **주요 데이터셋**. 데이터 구조, 수집 방법, 품질 지표를 알아야 실험 설계 가능 |
| 2 | **Kim et al. 2023** - SwiFT: Swin 4D fMRI Transformer | D | 우리가 사용하는 **foundation model**. 입력 형식(96³×T), 학습 방법 이해 필수 |
| 3 | **Dong et al. 2024** - Brain-JEPA | D | 우리가 사용하는 **foundation model**. ROI 입력(450×T), JEPA 구조 이해 필수 |
| 4 | **Hasson et al. 2004** - Intersubject synchronization during natural vision | B | **Naturalistic paradigm의 시작점**. ISC 개념의 원논문. 왜 영화/오디오북을 쓰는지 근거 |
| 5 | **Esteban et al. 2019** - fMRIPrep | F | 우리의 **전처리 파이프라인**. 어떤 단계를 거치는지, 출력 형식이 뭔지 알아야 함 |
| 6 | **Schaefer et al. 2018** - Local-Global Parcellation | F | 우리가 쓰는 **ROI atlas (400 parcels)**. Brain-JEPA 입력을 만드는 기준 |
| 9 | **Nastase et al. 2021** - Narratives fMRI dataset | C | **최대 규모 naturalistic 데이터셋** (345명). BEACON 확장의 핵심 |
| 21 | **Park et al. 2025** - SEED: Semantic Evaluation for Visual Brain Decoding | E | **Human-aligned metric**. Sparse/peak evaluation 문제 해결. **우리 랩 논문!** |

---

## Tier 2: Extended (핵심 읽은 후 확장)

Tier 1을 읽은 후, 특정 주제를 깊이 이해하기 위한 논문들.

| # | Paper | Section | Why Read This? |
|---|-------|---------|----------------|
| 7 | **Nastase et al. 2019** - Measuring shared responses using ISC | B | ISC **실용 가이드**. 모델 성능의 상한선(ceiling) 추정, 결과 해석에 필요 |
| 8 | **Wang et al. 2019** - GLUE Benchmark | A | **벤치마크 설계 원칙**. 왜 multi-task인지, 어떻게 평가하는지. BEACON 논문 정당화에 인용 |
| 11 | **Nunez-Elizalde et al. 2024** - Voxelwise Encoding Model Tutorial | E | **Encoding model 방법론**. Timeseries task 설계할 때 ridge regression, 평가 방법 참고 |
| 22 | **Yang et al. 2021** - Delving into Deep Imbalanced Regression | E | **LDS, FDS 제안 (기초)**. Sparse target 문제의 첫 정의 |
| 23 | **Keramati et al. 2024** - ConR: Contrastive Regularizer | E | **현재 SOTA!** 모든 기존 방법과 결합 가능, minority collapse 방지 |
| 18 | **Chen et al. 2017** - Sherlock shared memories | C | **Sherlock 데이터셋**. 영화 시청 + recall, arousal annotation 사용 시 필수 |
| 19 | **Park et al. 2025** - Mr. Bean event sequencing | C | **Mr. Bean 데이터셋**. Scrambled narrative, event boundary task 설계에 필수 |
| 20 | **Song et al. 2023** - SONG engagement study | C | **SONG 데이터셋**. Multi-context (sitcom, CPT), engagement prediction에 필수 |

---

## Tier 3: Reference (필요할 때 참고)

특정 기술적 문제를 해결하거나 논문 작성 시 인용할 논문들.

| # | Paper | Section | When to Read? |
|---|-------|---------|---------------|
| 12 | **Choi et al. 2025** - NeuroMamba | D | Mamba 기반 모델 추가할 때 |
| 13 | **Behrouz et al. 2024** - Brain-Mamba | D | SSM 기반 fMRI 모델 비교할 때 |
| 14 | Dupré la Tour et al. 2024 - Scaling Ridge Regression | E | 대규모 encoding model 효율화 필요할 때 |
| 15 | Power et al. 2012 - Spurious correlations (FD/DVARS) | F | QC 기준 정할 때, motion artifact 논의할 때 |
| 16 | Tian et al. 2020 - Subcortical Atlas | F | 피질하 ROI (50개) 추가할 때 |
| 17 | Hanke et al. 2014 - StudyForrest | C | 7T naturalistic fMRI 참고할 때 (BEACON 미사용) |
| 24 | **Salles et al. 2024** - SoftED | E | Temporal tolerance metric 필요할 때, 36%+ 평가 개선 |

---

## Quick Access by Topic

### "벤치마크를 왜 이렇게 설계했나?" 물으면
→ **GLUE (Tier 2)** + **ImageNet** 인용

### "왜 naturalistic stimuli를 쓰나?" 물으면
→ **Hasson 2004 (Tier 1)** - ecological validity 논의

### "모델 성능 r=0.3이 좋은 건가?" 물으면
→ **ISC Tutorial (Tier 2)** - ceiling 계산법

### "전처리는 어떻게 했나?" 물으면
→ **fMRIPrep (Tier 1)** + **Schaefer (Tier 1)**

### "timeseries loss는 뭘 써야 하나?" 물으면
→ **VEM Tutorial (Tier 2)** - ridge, correlation loss 기초
→ **ConR (Tier 2)** - imbalanced regression SOTA (2024)
→ **SoftED (Tier 3)** - temporal tolerance metric

### "sparse target 예측을 어떻게 평가해?" 물으면
→ **SEED (Tier 1)** - human-aligned multi-component metric
→ **ConR (Tier 2)** - contrastive regularizer for rare values
→ **Yang et al. LDS/FDS (Tier 2)** - 기초 논문
→ See `PEAK-AWARE-EVALUATION.md` for deep dive

---

## Reading Order (권장 순서)

```
Week 1: Foundation (모델 & 주요 데이터)
├── 1. Li et al. 2022 (Le Petit Prince)
├── 2. Kim et al. 2023 (SwiFT)
├── 3. Dong et al. 2024 (Brain-JEPA)
└── 9. Nastase et al. 2021 (Narratives)

Week 2: Context (왜 이렇게 하는가?)
├── 4. Hasson et al. 2004 (왜 naturalistic?)
├── 5. Esteban et al. 2019 (전처리)
├── 6. Schaefer et al. 2018 (parcellation)
└── 8. Wang et al. 2019 (벤치마크 설계)

Week 3: 나머지 데이터셋 논문
├── 18. Chen et al. 2017 (Sherlock)
├── 19. Park et al. 2025 (Mr. Bean)
└── 20. Song et al. 2023 (SONG)

Week 4: Deep Dive
├── 7. Nastase et al. 2019 (ISC 실용)
└── 11. VEM Tutorial (encoding 방법)

As Needed:
└── Tier 3 논문들
```

---

## File Structure

```
literature/
├── 00-PLAN.md              ← 이 파일 (전체 로드맵 + Literature Map)
├── A-Benchmarking.md       ← #8 GLUE 상세
├── B-Naturalistic.md       ← #4 Hasson, #7 ISC Tutorial 상세
├── C-Datasets.md           ← #1 LPP, #9 Narratives, #10 StudyForrest 상세
├── D-FoundationModels.md   ← #2 SwiFT, #3 Brain-JEPA, #12-13 Mamba 상세
├── E-TasksMetrics.md       ← #11 VEM, #14 Ridge 상세
├── F-Technical.md          ← #5 fMRIPrep, #6 Schaefer 상세
└── pdfs/                   ← 13개 PDF (전부 다운로드 완료)
```

---

## Progress Tracker

| Tier | Total | Read | Remaining |
|------|-------|------|-----------|
| Tier 1 | 8 | 0 | 8 |
| Tier 2 | 8 | 0 | 8 |
| Tier 3 | 7 | 0 | (as needed) |

**Total: 16 core papers + 7 reference = 23 papers**
**추가됨: ConR (SOTA), SoftED (temporal tolerance)**

### Special Focus: Peak-Aware Evaluation
→ See `PEAK-AWARE-EVALUATION.md` for deep dive

---

## PDF Status

All PDFs downloaded! (17 files, ~52MB total)

| File | Size | Status |
|------|------|--------|
| SwiFT_2023_NeurIPS.pdf | 1.2M | ✅ |
| BrainJEPA_2024_NeurIPS.pdf | 1.3M | ✅ |
| fMRIPrep_2019_NatMethods.pdf | 1.9M | ✅ |
| GLUE_2019_ICLR.pdf | 296K | ✅ |
| NeuroMamba_2025_Workshop.pdf | 2.4M | ✅ |
| StudyForrest_2014_SciData.pdf | 1.8M | ✅ |
| LePetitPrince_2022_SciData.pdf | 3.9M | ✅ |
| Schaefer_2018_CerebCortex.pdf | 1.9M | ✅ |
| Hasson_2004_Science.pdf | 1.2M | ✅ |
| Narratives_2021_SciData.pdf | 3.2M | ✅ |
| ISC_Tutorial_2019_SCAN.pdf | 11M | ✅ |
| VEM_Tutorial_2024.pdf | 8.4M | ✅ |
| BrainMamba_2024_CHIL.pdf | 1.1M | ✅ |
| Sherlock_2017_NatNeuro.pdf | 2.3M | ✅ |
| MrBean_2025_CommBio.pdf | 1.8M | ✅ |
| SONG_2023_eLife.pdf | 6.2M | ✅ |
| **SEED_2025_arXiv.pdf** | 3.8M | ✅ |
| **DIR_2021_ICML.pdf** | 3.4M | ✅ |
| **ConR_2024_ICLR.pdf** | 3.5M | ✅ (SOTA!) |
| **RankSim_2022_ICML.pdf** | 16M | ✅ |
| **BalancedMSE_2022_CVPR.pdf** | 5.4M | ✅ |
