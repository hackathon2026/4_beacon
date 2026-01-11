# 7T fMRI 종합 가이드

> **Ultra-High Field MRI의 물리학부터 AI 활용까지**
>
> Last Updated: 2025-01-11

---

## 시리즈 개요

이 문서 시리즈는 7 Tesla (7T) fMRI에 대한 종합적인 가이드를 제공한다. 신경과학 연구자와 AI/ML 실무자 모두를 위해, 기초 물리학부터 실제 전처리, 그리고 Foundation Model 활용까지 다룬다.

### 왜 7T인가?

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           7T fMRI의 핵심 가치                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌─────────────┐      ┌─────────────┐      ┌─────────────┐                │
│   │  Higher SNR │  →   │  Higher     │  →   │  New        │                │
│   │  (~2x 3T)   │      │  Resolution │      │  Discoveries│                │
│   └─────────────┘      └─────────────┘      └─────────────┘                │
│         │                    │                    │                        │
│         ▼                    ▼                    ▼                        │
│   • 미세혈관 기여↑      • 0.5-0.8mm         • Layer-specific              │
│   • 대정맥 bias↓         isotropic            fMRI                        │
│   • Temporal SNR↑      • Submillimeter      • Columnar imaging           │
│                          voxels              • Subcortical nuclei         │
│                                                                            │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 하지만 대가가 따른다

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           7T의 기술적 도전                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐         │
│   │ B₀ Inhomogeneity │  │ Susceptibility   │  │ Partial Brain    │         │
│   │ (자기장 불균일)    │  │ Artifacts        │  │ Coverage         │         │
│   └────────┬─────────┘  └────────┬─────────┘  └────────┬─────────┘         │
│            │                     │                     │                   │
│            ▼                     ▼                     ▼                   │
│      Signal dropout         Geometric            Limited FOV              │
│      in frontal/temporal    distortion           (trade-off with          │
│      regions                (up to 5mm)          resolution)              │
│                                                                            │
│   ─────────────────────────────────────────────────────────────────────    │
│                                                                            │
│                          해결책들                                           │
│            │                     │                     │                   │
│            ▼                     ▼                     ▼                   │
│      B0 fieldmap            TOPUP/FSL              Multiband SMS          │
│      Higher-order shim      Parallel imaging       3D-EPI                 │
│                             (GRAPPA R=4)           pTx coils              │
│                                                                            │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 문서 구성

| # | 파일 | 내용 | 핵심 질문 |
|---|------|------|----------|
| 1 | [01-physics.md](01-physics.md) | **기초 물리학** | 자기장이 강해지면 뭐가 좋아지는가? |
| 2 | [02-discoveries.md](02-discoveries.md) | **과학적 성과** | 7T로 어떤 새로운 발견이 가능해졌나? |
| 3 | [03-challenges.md](03-challenges.md) | **기술적 도전** | 어떤 문제가 있고 어떻게 해결하나? |
| 4 | [04-preprocessing.md](04-preprocessing.md) | **전처리 파이프라인** | 7T 데이터를 어떻게 전처리하나? |
| 5 | [05-ai-ml.md](05-ai-ml.md) | **AI/ML 활용** | Foundation Model에 어떻게 적용하나? |

---

## 지식 구조 맵

```
                        ┌─────────────────────────────────────────────────┐
                        │         WHY 7T? (물리학적 근거)                    │
                        │   "자기장이 강해지면 뭐가 좋아지는가?"                │
                        │                                                 │
                        │   📄 01-physics.md                              │
                        └───────────────────┬─────────────────────────────┘
                                            │
              ┌─────────────────────────────┼─────────────────────────────┐
              ▼                             ▼                             ▼
    ┌─────────────────┐           ┌─────────────────┐           ┌─────────────────┐
    │   SNR 증가       │           │  BOLD Contrast   │           │ Spatial Res.    │
    │   (∝ B₀^1.6)    │           │  특성 변화        │           │ 향상            │
    └────────┬────────┘           └────────┬────────┘           └────────┬────────┘
             │                             │                             │
             │         ┌───────────────────┴───────────────────┐         │
             │         ▼                                       ▼         │
             │  ┌─────────────────┐                   ┌─────────────────┐│
             │  │ 대정맥 기여↓     │                   │ 미세혈관 기여↑   ││
             │  │ (draining vein) │                   │ (capillary)     ││
             │  └─────────────────┘                   └─────────────────┘│
             │                                                           │
             └────────────────────────┬──────────────────────────────────┘
                                      ▼
              ┌───────────────────────────────────────────────────────────┐
              │              NEW DISCOVERIES (새로운 발견들)                │
              │                                                           │
              │  • Layer-specific fMRI (대뇌피질 층 구분)                   │
              │  • Columnar imaging (방위 컬럼 imaging)                    │
              │  • Subcortical nuclei (시상 핵, 뇌간)                      │
              │  • High-res hippocampal subfields                         │
              │                                                           │
              │  📄 02-discoveries.md                                     │
              └───────────────────────────────────────────────────────────┘
                                      │
    ┌─────────────────────────────────┴─────────────────────────────────────┐
    │                         TRADE-OFFS (대가)                              │
    │                                                                       │
    │  📄 03-challenges.md                                                  │
    └───────────────────────────────────────────────────────────────────────┘
              │                       │                       │
              ▼                       ▼                       ▼
    ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
    │ B₀ Inhomogeneity│     │ Susceptibility  │     │ Limited FOV     │
    │ (자기장 불균일)   │     │ Artifacts       │     │ (Partial Brain) │
    │                 │     │ (자화율 아티팩트)  │     │                 │
    └─────────────────┘     └─────────────────┘     └─────────────────┘
              │                       │                       │
              └───────────────────────┼───────────────────────┘
                                      ▼
              ┌───────────────────────────────────────────────────────────┐
              │              PREPROCESSING SOLUTIONS                       │
              │                                                           │
              │  • Distortion correction (B0 fieldmap, TOPUP)             │
              │  • Multiband acceleration (SMS)                           │
              │  • Optimized acquisition (3D-EPI, GRAPPA)                 │
              │  • Surface-based analysis                                  │
              │                                                           │
              │  📄 04-preprocessing.md                                   │
              └───────────────────────────────────────────────────────────┘
                                      │
                                      ▼
              ┌───────────────────────────────────────────────────────────┐
              │                    AI/ML INTEGRATION                       │
              │                                                           │
              │  • 7T as ground truth for 3T models                       │
              │  • Domain adaptation strategies                            │
              │  • Foundation model fine-tuning                            │
              │  • BEACON benchmark integration                            │
              │                                                           │
              │  📄 05-ai-ml.md                                           │
              └───────────────────────────────────────────────────────────┘
```

---

## Quick Reference: 7T vs 3T 비교표

### 물리적 특성

| Parameter | 3T | 7T | 변화 | 영향 |
|-----------|----|----|------|------|
| **Larmor Frequency** | 128 MHz | 298 MHz | +133% | RF 파장 ≈ 뇌 크기 |
| **SNR** | Baseline | ~1.6-2.0x | ↑↑ | 더 높은 해상도 가능 |
| **T1 (Gray Matter)** | ~1.2s | ~1.9s | ↑ 60% | 다른 contrast 최적화 필요 |
| **T2 (Gray Matter)** | ~80ms | ~47ms | ↓ 40% | 더 짧은 TE 필요 |
| **T2*** | ~30ms | ~20ms | ↓ 33% | BOLD decay 빨라짐 |
| **BOLD CNR** | Baseline | ~2x | ↑↑ | 기능적 민감도 향상 |

### 해상도 비교

| Metric | 3T Typical | 7T Typical | 7T High-Res |
|--------|------------|------------|-------------|
| **Voxel Size** | 3×3×3 mm | 1.5×1.5×1.5 mm | 0.7×0.7×0.7 mm |
| **Volume** | 27 mm³ | 3.4 mm³ | 0.34 mm³ |
| **Cortical Layers** | ❌ | ⚠️ Challenging | ✅ Possible |
| **Columns** | ❌ | ⚠️ Challenging | ✅ Possible |

### Artifact 심각도

| Artifact Type | 3T | 7T | 주요 영향 영역 |
|---------------|----|----|---------------|
| **B₀ Distortion** | Moderate | Severe | Frontal, Temporal |
| **Signal Dropout** | Mild | Moderate | Orbitofrontal, Ear canals |
| **B₁⁺ Inhomogeneity** | Mild | Severe | Temporal lobes, Cerebellum |
| **SAR Constraints** | Moderate | Severe | Scan time, Flip angles |

---

## BEACON 프로젝트 내 7T 데이터셋

| Dataset | N | TR | Coverage | Status | 특이사항 |
|---------|---|----|---------| -------|----------|
| **LPP Multi-talker 7T** | 26 | 1.0s | Whole-brain | ✅ Ready | Cocktail party paradigm |
| **Forrest Gump 7T** | 20 | 2.0s | **Partial** | ⏸️ Blocked | Auditory cortex focus |
| **HCP 7T Movie** | 184 | 1.0s | Whole-brain | 📦 Need prep | HCP Pipeline 사용 |
| **NSD** | 8 | 1.6s | Whole-brain | 📦 Need prep | GLMsingle preprocessed |

### Forrest Gump 7T: Partial Brain Coverage 사례

```
┌─────────────────────────────────────────────────────────────────┐
│                    Forrest Gump 7T FOV                          │
│                                                                 │
│    Axial View:           Sagittal View:                         │
│                                                                 │
│    ┌─────────────┐       ┌─────────────┐                        │
│    │  Covered    │       │      ███    │  ← Superior regions    │
│    │  ███████████│       │     █████   │    NOT covered         │
│    │  ███████████│       │    ███████  │                        │
│    │  ███████████│       │   █████████ │  ← Auditory/Temporal   │
│    │             │       │  ███████████│    COVERED              │
│    └─────────────┘       │ ████████████│                        │
│                          │████████████ │  ← Cerebellum          │
│    FOV: ~36 slices       │ ██████████  │    Partially covered   │
│    1.4mm isotropic       └─────────────┘                        │
│                                                                 │
│    Trade-off: High resolution (1.4mm) + Good temporal           │
│               sampling → Sacrificed whole-brain coverage        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 핵심 참고문헌

### 필독 (Must-Read)

| # | Paper | Year | Topic |
|---|-------|------|-------|
| 1 | [Ugurbil - Pushing spatial and temporal resolution](https://doi.org/10.1016/j.neuroimage.2013.05.041) | 2013 | 7T fMRI 종합 리뷰 |
| 2 | [Dumoulin et al. - Ultra-high field MRI](https://doi.org/10.1016/j.neuroimage.2017.07.008) | 2018 | 7T neuroimaging 리뷰 |
| 3 | [Polimeni & Uludag - Neuroimaging with UHF](https://doi.org/10.1016/j.neuroimage.2017.07.065) | 2018 | 기술적 고려사항 |

### 물리학

| Paper | Topic |
|-------|-------|
| [Uludag & Blinder 2018](https://doi.org/10.1016/j.neuroimage.2017.12.023) | BOLD-neural activity 연결 |
| [MRI Questions - Field strength effects](https://mriquestions.com/bo-effect-on-t1--t2.html) | T1/T2 relaxation |

### Layer/Columnar fMRI

| Paper | Topic |
|-------|-------|
| [Yacoub et al. 2008](https://doi.org/10.1073/pnas.0804110105) | Orientation columns |
| [Huber et al. - layerfmri.com](https://layerfmri.com/) | Layer fMRI 리소스 |
| [Dresbach et al. 2024](https://direct.mit.edu/imag/article/doi/10.1162/imag_a_00263/) | VASO/BOLD laminar |

### 피질하 구조

| Paper | Topic |
|-------|-------|
| [de Hollander et al. 2017](https://doi.org/10.1007/s10548-018-0638-7) | Subcortex visualization |
| [Zuo et al. 2015](https://doi.org/10.1016/j.neuroimage.2014.07.015) | Hippocampal subfields |

### 전처리

| Paper | Topic |
|-------|-------|
| [Glasser et al. 2013](https://doi.org/10.1016/j.neuroimage.2013.04.127) | HCP Minimal Preprocessing |
| [Esteban et al. 2019](https://doi.org/10.1038/s41592-018-0235-4) | fMRIPrep |
| [Setsompop et al. 2016](https://doi.org/10.1016/j.neuroimage.2015.10.012) | Multiband/SMS |

### 데이터셋

| Paper | Dataset |
|-------|---------|
| [Hanke et al. 2014](https://doi.org/10.1038/sdata.2014.3) | Forrest Gump 7T |
| [Ma et al. 2025](https://doi.org/10.1038/s41597-025-05158-7) | LPP Multi-talker 7T |
| [Van Essen et al. 2013](https://doi.org/10.1016/j.neuroimage.2013.05.041) | HCP |
| [Allen et al. 2022](https://doi.org/10.1038/s41593-021-00962-x) | NSD |

---

## 용어집 (Glossary)

| 용어 | 정의 |
|------|------|
| **B₀** | 주 정적 자기장 (Main static magnetic field) |
| **B₁⁺** | RF 송신 자기장 (Radiofrequency transmit field) |
| **BOLD** | Blood Oxygenation Level Dependent - fMRI 신호의 기반 |
| **CNR** | Contrast-to-Noise Ratio - 대비 대 잡음비 |
| **EPI** | Echo Planar Imaging - 빠른 fMRI 획득 시퀀스 |
| **FOV** | Field of View - 이미징 영역 |
| **GRAPPA** | Generalized Autocalibrating Partially Parallel Acquisition |
| **Laminar fMRI** | 대뇌피질 층별 활동을 측정하는 고해상도 fMRI |
| **Multiband/SMS** | Simultaneous Multi-Slice - 여러 슬라이스 동시 획득 |
| **pTx** | Parallel Transmit - 다채널 RF 송신 |
| **SAR** | Specific Absorption Rate - RF 에너지 흡수율 (안전 제한) |
| **SDC** | Susceptibility Distortion Correction |
| **SNR** | Signal-to-Noise Ratio - 신호 대 잡음비 |
| **T1** | 종축 이완 시간 (Longitudinal relaxation time) |
| **T2** | 횡축 이완 시간 (Transverse relaxation time) |
| **T2*** | 유효 횡축 이완 시간 (Effective T2, includes B₀ inhomogeneity) |
| **TOPUP** | FSL의 distortion correction 도구 |
| **UHF** | Ultra-High Field (≥7T) |
| **VASO** | Vascular Space Occupancy - CBV 기반 fMRI contrast |

---

## 변경 이력

| Date | Version | Changes |
|------|---------|---------|
| 2025-01-11 | 1.0 | 초기 버전 생성 |

---

**다음 문서**: [01-physics.md](01-physics.md) - 7T MRI의 기초 물리학
