# NeurIPS Benchmark Track: Brain Data 논문 전수 조사 및 전략적 분석

**작성일**: 2026-01-05
**목적**: NeurIPS D&B Track 제출 전략 수립

---

## Executive Summary

NeurIPS Datasets & Benchmarks Track은 2021년 신설되어 매년 성장 중입니다. Brain/Neuroscience 관련 벤치마크는 **희소하지만 고영향력**입니다. 이는 BEACON 프로젝트에 큰 기회를 의미합니다.

---

## 1. NeurIPS Benchmark Track 개요

| 연도 | 제출 | 채택 | 채택률 | Brain 관련 |
|------|------|------|--------|-----------|
| 2021 | ~500 | 163 | ~33% | 5-6편 |
| 2022 | ~800 | 200+ | ~25% | 3-4편 |
| 2023 | ~1200 | 300+ | ~25% | 4-5편 |
| 2024 | 1820 | ~460 | 25.3% | 5-6편 |
| 2025 | 1995 | TBD | ~25% | TBD |

**핵심 인사이트**: Track 규모는 급성장하지만, **brain data 벤치마크는 전체의 1-2%에 불과**합니다. 이는 기회이자 진입 장벽입니다.

---

## 2. Brain Data 관련 NeurIPS Benchmark 논문 전수 조사

### 2.1 Neural Latents Benchmark (NLB) - NeurIPS 2021

**저자**: Felix Pei, Joel Ye, Chethan Pandarinath 외 16명
**링크**: https://neurallatents.github.io/

**데이터셋**:
- MC-Maze: Motor cortex, delayed reaching (1,000+ trials)
- MC-RTT: Random target task, continuous reaching
- Area2: Somatosensory cortex, bump task
- DMFC-RSG: Cognitive timing, ready-set-go task

**왜 Publishable했나**:
1. **Gap 해결**: LVM 연구가 ad-hoc 비교로 진행되던 문제를 표준화
2. **다양성**: 4개 brain region, 4개 task type, 다양한 recording 조건
3. **Infrastructure**: EvalAI 리더보드, 공개 데이터, 명확한 평가 메트릭(co-smoothing)
4. **커뮤니티**: 대형 연구실 연합 (Columbia, Stanford, MIT, Emory)

**후대 영향**:
- **CEBRA** (Nature 2023): NLB에서 영감받은 contrastive embedding
- **AutoLFADS**: 자동화된 latent dynamics 추론
- BCI 연구의 표준 벤치마크로 자리잡음
- 300+ citations (Google Scholar 기준)

---

### 2.2 EEGEyeNet - NeurIPS 2021

**저자**: Ard Kastrati, Martyna Plomecka (ETH Zurich)
**링크**: https://openreview.net/forum?id=a3c65c2974270fd093ee8a9bf8ae7d0b

**데이터셋**:
- 356 subjects, 128-channel EEG
- 47+ hours of recordings
- Simultaneous eye-tracking ground truth

**벤치마크 태스크**:
1. Left-Right classification (easy)
2. Angle-Amplitude prediction (medium)
3. Absolute Position regression (hard)

**왜 Publishable했나**:
1. **Novel Modality Fusion**: EEG + Eye-tracking 동시 수집은 최초
2. **Scale**: 356 subjects는 EEG 연구에서 대규모
3. **Hierarchical Difficulty**: 난이도별 task 설계
4. **Clinical Relevance**: ALS/장애인 보조기술 연구 기반

**후대 영향**:
- **EEGViT**: Current SOTA on EEGEyeNet (RMSE 51.8)
- **EEG-DCViT**: Depthwise separable CNN + ViT (RMSE 48.9)
- **EEGMobile**: Mobile-optimized inference
- 150+ citations, 20+ follow-up models

---

### 2.3 VesselGraph (Whole Brain Vessel Graphs) - NeurIPS 2021

**저자**: Johannes Paetzold, Bjoern Menze (TUM)
**링크**: https://github.com/jocpae/VesselGraph

**데이터셋**:
- Whole mouse brain vasculature
- Millions of nodes/edges per graph
- Light-sheet microscopy + tissue clearing

**왜 Publishable했나**:
1. **Novel Data Type**: 3D vascular graph는 최초
2. **Scale Challenge**: Million-node graphs for GNN research
3. **Dual Community**: Neuroscience + Graph ML 모두에 기여
4. **Clinical Motivation**: Alzheimer's, stroke biomarkers

**후대 영향**:
- 3D vessel graph generation (diffusion models)
- Neurovascular coupling 연구
- GNN scalability research catalyst

---

### 2.4 Data-Driven Network Neuroscience - NeurIPS 2023

**저자**: Jiaxing Xu, Eryn Kwon (University of Auckland)
**링크**: https://github.com/brainnetuoa/data_driven_network_neuroscience

**데이터셋**:
- 6 sources, 2,702 subjects
- 4 conditions: Autism, Alzheimer's, Parkinson's, Healthy
- Preprocessed brain networks (functional connectivity)

**왜 Publishable했나**:
1. **Preprocessing Barrier 제거**: Raw MRI → Graph 변환 자동화
2. **Multi-Source Integration**: ABIDE, ADNI 등 통합
3. **12 ML baselines**: 즉시 사용 가능한 benchmark
4. **Clinical Diversity**: 4개 뇌 질환 커버

**후대 영향**:
- Brain network classification 연구 가속화
- GNN for neuroimaging의 표준 데이터셋

---

### 2.5 기타 주요 Brain 관련 논문

| 논문 | 연도 | 모달리티 | 핵심 기여 |
|------|------|----------|----------|
| Tufts fNIRS | 2021 | fNIRS | Mental workload BCI |
| CCNLab | 2021 | Computational | Cognitive neuroscience framework |
| EEG2Video | 2024 | EEG | Video reconstruction benchmark |
| NeuroBOLT | 2024 | EEG→fMRI | Cross-modality synthesis |

---

## 3. Publishable 공통 요인 분석

### 3.1 데이터 측면

| 요소 | 중요도 | 설명 |
|------|--------|------|
| **Scale** | ★★★★★ | 최소 수백 subjects or 수천 trials |
| **Diversity** | ★★★★★ | 여러 sites, conditions, demographics |
| **Novelty** | ★★★★☆ | 기존에 없던 modality 조합 or 규모 |
| **Quality** | ★★★★☆ | Preprocessing 표준화, QC 문서화 |

### 3.2 벤치마크 측면

| 요소 | 중요도 | 설명 |
|------|--------|------|
| **Task Hierarchy** | ★★★★★ | Easy → Hard 난이도 구성 |
| **Clear Metrics** | ★★★★★ | Accuracy, RMSE, Correlation 등 명확한 기준 |
| **Baselines** | ★★★★☆ | 5-10개 이상의 baseline 모델 결과 |
| **Leaderboard** | ★★★★☆ | EvalAI, Kaggle 등 공개 평가 시스템 |

### 3.3 커뮤니티 측면

| 요소 | 중요도 | 설명 |
|------|--------|------|
| **Dual Appeal** | ★★★★★ | ML + Neuroscience 양쪽 커뮤니티 |
| **Reproducibility** | ★★★★★ | Code, data, preprocessing 모두 공개 |
| **Maintenance** | ★★★★☆ | 지속적 업데이트 계획 명시 |
| **Author Network** | ★★★☆☆ | 다기관 협력, 저명 연구자 참여 |

---

## 4. 후대 영향력 패턴

### 4.1 Citation 영향력 순위

```
1. Neural Latents Benchmark (NLB)    → 300+ citations
2. EEGEyeNet                          → 150+ citations
3. Natural Scenes Dataset (NSD)*      → 500+ citations
4. VesselGraph                        → 80+ citations
5. Data-Driven Network Neuroscience   → 50+ citations

* NSD는 Nature Neuroscience 발표 (2022), NeurIPS D&B 아님
```

### 4.2 영향력 유형

**Type A: Method Catalyst** (NLB, NSD)
- 새로운 방법론 개발을 촉진
- CEBRA, Brain-Diffuser 등 후속 연구 폭발

**Type B: Competition Driver** (EEGEyeNet)
- SOTA 경쟁 유발
- 빠른 모델 iteration (EEGViT → EEG-DCViT → EEGMobile)

**Type C: Infrastructure** (Data-Driven Network)
- Preprocessing 장벽 제거
- 진입 장벽 낮춤으로 연구자 확대

---

## 5. 현재 Gap 분석: BEACON의 기회

### 5.1 현재 Brain Benchmark Landscape

#### Modality × Domain 완전 매트릭스

```
┌──────────────────────────────────────────────────────────────────────────────┐
│                        Brain Benchmark Landscape (Complete)                   │
├──────────────┬────────────┬────────────┬────────────┬────────────┬───────────┤
│   Domain     │   fMRI     │    EEG     │    MEG     │   fNIRS    │ Invasive  │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Visual       │ NSD ★      │ EEG2Video  │ THINGS-MEG │     -      │ NLB(일부) │
│ Decoding     │ Algonauts  │            │ NOD-MEG    │            │           │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Motor/BCI    │     -      │ BCI Comp   │     -      │     -      │ NLB ★     │
│              │            │ BEETL ★    │            │            │           │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Emotion      │ Emo-FilM   │ DEAP ★     │     -      │     -      │     -     │
│              │            │ SEED ★     │            │            │           │
│              │            │ MAHNOB     │            │            │           │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Speech/      │     -      │ (limited)  │ MEG-MASC ★ │     -      │ Speech    │
│ Auditory     │            │            │ LibriBrain │            │ BCI       │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Language/    │ 없음!      │ 없음!      │ (일부)     │     -      │     -     │
│ Narrative    │ ← GAP      │            │            │            │           │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Attention/   │     -      │ (limited)  │     -      │ Tufts ★    │     -     │
│ Workload     │            │            │            │            │           │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Resting-     │ HCP ★      │ (limited)  │ HCP-MEG    │     -      │     -     │
│ State        │ UK Biobank │            │            │            │           │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Clinical/    │ ABIDE      │     -      │     -      │     -      │     -     │
│ Disease      │ ADNI       │            │            │            │           │
│              │ DDNN ★     │            │            │            │           │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Cross-       │ 없음!      │ EEGEyeNet  │     -      │     -      │     -     │
│ Subject      │ ← GAP      │ (gaze만)   │            │            │           │
├──────────────┼────────────┼────────────┼────────────┼────────────┼───────────┤
│ Foundation   │ 없음!      │ AdaBrain   │     -      │     -      │     -     │
│ Model        │ ← GAP      │ (연구)     │            │            │           │
└──────────────┴────────────┴────────────┴────────────┴────────────┴───────────┘

★ = NeurIPS/주요 venue에서 공식 벤치마크로 발표됨
```

#### Modality별 주요 벤치마크 상세

| Modality | 벤치마크 | Venue | Subjects | Tasks |
|----------|----------|-------|----------|-------|
| **fMRI** | NSD/Algonauts | Nature Neuro + Challenge | 8 | Visual encoding |
| | HCP | NIH Project | 1,100+ | 7 task domains |
| | ABIDE/ADNI | OpenNeuro | 1,000+ | Clinical |
| | DDNN | NeurIPS 2023 | 2,702 | Disease classification |
| **EEG** | DEAP | Affective Computing | 32 | Emotion (valence/arousal) |
| | SEED/SEED-IV | SJTU | 15 | Emotion (3-4 classes) |
| | BCI Competition IV | IEEE | 9 | Motor imagery |
| | BEETL | NeurIPS 2021 | 100+ | Transfer learning |
| | EEGEyeNet | NeurIPS 2021 | 356 | Gaze prediction |
| **MEG** | MEG-MASC | Sci Data 2023 | 27 | Speech/narrative |
| | THINGS-MEG | OpenNeuro | 4 | Visual object |
| | LibriBrain | MICCAI 2025 | Large | Speech decoding |
| **fNIRS** | Tufts fNIRS | NeurIPS 2021 | 68 | Mental workload |
| **Invasive** | NLB | NeurIPS 2021 | 4 datasets | Motor latents |

#### 경쟁 강도 분석

| 영역 | 경쟁 수준 | 주요 플레이어 | BEACON 진입 가능성 |
|------|----------|--------------|-------------------|
| Visual (fMRI) | 🔴 매우 치열 | MIT, Google, Meta | 낮음 (NSD 포화) |
| Emotion (EEG) | 🔴 포화 | 중국 대학들 | 낮음 |
| Motor (EEG) | 🟡 중간 | BCI Society | 중간 |
| Speech (MEG) | 🟡 중간 | Meta, INRIA | 중간 |
| **Language/Narrative (fMRI)** | 🟢 **비어있음** | - | **높음 ← BEACON** |
| **Cross-Dataset (fMRI)** | 🟢 **비어있음** | - | **높음 ← BEACON** |
| **Foundation Model (fMRI)** | 🟢 **비어있음** | - | **높음 ← BEACON** |

#### BEACON의 고유 포지션

```
기존 벤치마크들의 한계:
├── NSD/Algonauts: Visual only, single dataset
├── DEAP/SEED: EEG only, emotion only
├── HCP: 데이터만 있고 공식 벤치마크 없음
└── BCI Competition: Motor imagery only

BEACON이 채우는 Gap:
├── Modality: fMRI (naturalistic)
├── Domain: Language/Narrative + Multi-task (Sex, Age, Timeseries)
├── Evaluation: Cross-dataset generalization
└── Models: Foundation model 체계적 비교

→ "Naturalistic fMRI에서 Foundation Model의 Cross-Dataset
    Generalization을 평가하는 최초의 Multi-Task 벤치마크"
```

#### 참고 Sources (Landscape)

- [Algonauts Project 2023](http://algonauts.csail.mit.edu/challenge.html)
- [BEETL Competition](https://beetl.ai)
- [BCI Competition IV](https://www.bbci.de/competition/iv/)
- [MEG-MASC Dataset](https://www.nature.com/articles/s41597-023-02752-5)
- [DEAP Dataset](http://eecs.qmul.ac.uk/mmv/datasets/deap/)
- [Brain Encoding/Decoding Survey](https://arxiv.org/html/2307.10246)
- [OpenNeuro](https://openneuro.org/)

### 5.2 Critical Gap (BEACON 기회)

1. **fMRI Foundation Model Benchmark**: 없음!
   - BrainLM, NeuroSTORM 등 foundation model 등장
   - 표준화된 평가 프레임워크 부재
   - **BEACON이 최초가 될 수 있음**

2. **Language/Narrative fMRI**: 없음!
   - NSD는 vision-only
   - Le Petit Prince 같은 narrative는 미개척
   - **Naturalistic paradigm의 대표 벤치마크 가능**

3. **Cross-Subject Generalization for fMRI**: 체계적 벤치마크 없음
   - MoRE-Brain 등 연구는 있으나 공식 벤치마크 부재
   - **BEACON의 multi-dataset 강점 활용**

4. **Multi-Task Unified Benchmark**: 없음
   - Sex, Age, Timeseries를 통합 평가하는 프레임워크 없음
   - **BEACON의 BM-SEX, BM-AGE, BM-TIMESERIES 구조 적합**

---

## 6. BEACON 전략적 포지셔닝 제안

### 6.1 Core Positioning

```
"BEACON: The First Comprehensive Benchmark for
Brain Foundation Models on Naturalistic fMRI"
```

### 6.2 차별화 요소

| 요소 | BEACON | 기존 벤치마크 |
|------|--------|--------------|
| **Paradigm** | Naturalistic (movie, story) | Task-based |
| **Foundation Model Support** | BrainJEPA, SwiFT, NeuroMamba | 대부분 linear |
| **Multi-Task** | Sex, Age, Timeseries | Single-task |
| **Hidden Test** | 가능 (자체 수집 데이터) | 대부분 없음 |
| **Cross-Dataset** | 5+ datasets | 보통 1-2 |

### 6.3 제안 논문 구조

```
1. Introduction
   - Brain Foundation Models의 급부상
   - 표준화된 평가의 부재 → BEACON 필요성

2. BEACON Framework
   - Task Taxonomy: Scalar (Sex, Age) / Timeseries
   - Data: 5 datasets, 555 subjects, 연구실 자체 데이터
   - Models: Baselines + Foundation Models

3. Benchmark Design
   - Train/Val/Test splits (hidden test!)
   - Metrics: Accuracy, Correlation, MSE
   - Difficulty levels per task

4. Experiments
   - 12+ models evaluated
   - Cross-dataset generalization
   - Foundation model vs baseline comparison

5. Analysis
   - What makes fMRI hard for foundation models?
   - Where do current models fail?
   - Recommendations for future models

6. Community Resources
   - Web platform (Gradio)
   - Leaderboard
   - Easy submission API
```

### 6.4 실행 우선순위

```
Phase 1: 즉시 강화 필요
├── Hidden test set 확보 (자체 수집 데이터)
├── Web platform 고도화 (leaderboard 기능)
└── 5+ foundation models 추가 평가

Phase 2: 논문 제출 전
├── Cross-dataset evaluation 완성
├── Detailed difficulty analysis
└── Comprehensive baseline sweep

Phase 3: 제출 후
├── EvalAI/CodaLab 연동
├── Community challenge 개최
└── 지속적 데이터셋 추가
```

---

## 7. NeurIPS 2025 D&B Track 전략

### 7.1 Review Criteria 대응

| Criteria | BEACON 현황 | 보완 필요 |
|----------|-------------|----------|
| **Accessibility** | GitHub 공개 | Hugging Face 호스팅 추가 |
| **Documentation** | CLAUDE.md 있음 | Croissant 메타데이터 추가 |
| **Reproducibility** | 코드 완비 | Docker container 추가 |
| **Baselines** | 5 models | 10+ models로 확장 |
| **Ethical** | IRB 승인 | 데이터 사용 가이드라인 문서화 |

### 7.2 경쟁 우위 강조점

1. **First-Mover**: fMRI foundation model 벤치마크 최초
2. **Lab Data**: Hidden test set (reviewers도 접근 불가)
3. **Naturalistic**: Movie/Story paradigm으로 ecological validity
4. **Multi-Task**: 통합 평가 프레임워크
5. **Korean Lab**: 다양성 (Western bias 탈피)

---

## 8. 참고 Sources

- [NeurIPS 2025 D&B Call for Papers](https://neurips.cc/Conferences/2025/CallForDatasetsBenchmarks)
- [NeurIPS D&B Review Guidelines](https://neurips.cc/Conferences/2023/DatasetsAndBenchmarks/ReviewGuidelines)
- [Neural Latents Benchmark](https://neurallatents.github.io/)
- [EEGEyeNet Paper](https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/file/a3c65c2974270fd093ee8a9bf8ae7d0b-Paper-round1.pdf)
- [Natural Scenes Dataset](https://naturalscenesdataset.org/)
- [Data-Driven Network Neuroscience](https://github.com/brainnetuoa/data_driven_network_neuroscience)
- [VesselGraph](https://github.com/jocpae/VesselGraph)
- [AdaBrain-Bench](https://www.researchgate.net/publication/393685583)
- [BrainLM](https://openreview.net/forum?id=RwI7ZEfR27)
- [FOMO 2025 Challenge](https://fomo25.github.io/)

---

## 9. 핵심 결론

### BEACON이 NeurIPS에 Publishable한 이유

1. **Gap Fill**: fMRI Foundation Model 벤치마크가 **전무**. BEACON이 최초가 될 수 있음
2. **Naturalistic Paradigm**: 기존 벤치마크는 task-based. Movie/Story paradigm 벤치마크 없음
3. **Hidden Test**: 연구실 자체 수집 데이터로 진정한 generalization 평가 가능
4. **Multi-Task Framework**: Sex + Age + Timeseries 통합 평가는 독보적

### 논문 제목 제안

```
BEACON: A Benchmark for Evaluating Brain Foundation Models
on Naturalistic fMRI Across Cognitive and Temporal Tasks
```

Brain foundation model의 시대가 왔고, 표준화된 평가가 없다는 것이 BEACON의 최대 selling point입니다.
