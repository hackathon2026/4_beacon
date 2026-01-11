# Part 5: 7T 데이터와 AI/ML 활용

> **AI/ML Integration: Foundation Model에 어떻게 적용하나?**
>
> 이 문서는 7T fMRI 데이터를 AI/ML 파이프라인에서 어떻게 활용할 수 있는지 다룬다. Foundation Models과의 통합, Domain Adaptation 전략, 그리고 BEACON 벤치마크에서의 구체적 적용 방안을 포함한다.

---

## 목차

1. [7T 데이터의 ML 관점에서의 특성](#1-7t-데이터의-ml-관점에서의-특성)
2. [Foundation Models 현황](#2-foundation-models-현황)
3. [Domain Adaptation: 3T → 7T](#3-domain-adaptation-3t--7t)
4. [7T as Ground Truth](#4-7t-as-ground-truth)
5. [BEACON에서의 7T 활용 전략](#5-beacon에서의-7t-활용-전략)
6. [실험 설계 권장사항](#6-실험-설계-권장사항)
7. [Future Directions](#7-future-directions)

---

## 1. 7T 데이터의 ML 관점에서의 특성

### 1.1 장점과 도전

```
┌─────────────────────────────────────────────────────────────────────────┐
│            7T fMRI: ML Perspective                                      │
│                                                                         │
│   Advantages for ML:                                                   │
│   ─────────────────                                                     │
│                                                                         │
│   1. Higher Spatial Information                                        │
│      • More voxels per brain region                                    │
│      • Finer-grained features                                          │
│      • Better localization of activity                                 │
│                                                                         │
│   2. Better Signal Quality                                             │
│      • Higher tSNR → cleaner labels                                    │
│      • Better BOLD specificity → less vascular confounds               │
│      • Improved subcortical signals                                    │
│                                                                         │
│   3. Novel Features                                                    │
│      • Layer-specific information                                      │
│      • Columnar organization                                           │
│      • Finer temporal dynamics                                         │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Challenges for ML:                                                   │
│   ──────────────────                                                    │
│                                                                         │
│   1. Small Sample Sizes                                                │
│      • 7T scans are expensive                                          │
│      • Typical N: 10-30 subjects                                       │
│      • Risk of overfitting                                             │
│                                                                         │
│   2. Domain Shift from 3T                                              │
│      • Most pretrained models use 3T                                   │
│      • Different signal characteristics                                │
│      • Different artifact patterns                                     │
│                                                                         │
│   3. Preprocessing Heterogeneity                                       │
│      • Various pipelines used                                          │
│      • Different distortion correction quality                         │
│      • Partial brain coverage in some datasets                         │
│                                                                         │
│   4. Computational Demands                                             │
│      • Higher resolution → larger tensors                              │
│      • More memory required                                            │
│      • Longer training times                                           │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Feature Space 비교

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Feature Space: 3T vs 7T                                      │
│                                                                         │
│   Voxel-level features:                                                │
│   ─────────────────────                                                 │
│                                                                         │
│   3T (3mm iso):                 7T (1.5mm iso):                        │
│   • ~50,000 voxels (brain)      • ~400,000 voxels (brain)              │
│   • 27 mm³/voxel                • 3.4 mm³/voxel                        │
│   • Each voxel averages         • Each voxel captures                  │
│     multiple columns              individual columns?                   │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   ROI-level features:                                                  │
│   ───────────────────                                                   │
│                                                                         │
│   Schaefer 400 parcellation:                                           │
│                                                                         │
│   3T:                           7T:                                    │
│   • ~125 voxels/parcel          • ~1000 voxels/parcel                  │
│   • Parcel mean reliable        • Can extract subparcel info           │
│   • Standard approach           • Or use finer parcellation            │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Network-level features:                                              │
│   ───────────────────────                                               │
│                                                                         │
│   • Similar network structure at both resolutions                      │
│   • 7T: Finer within-network organization visible                      │
│   • 7T: Better subcortical-cortical connectivity                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   ML Implications:                                                     │
│                                                                         │
│   • ROI features: Good transfer from 3T → 7T                           │
│   • Voxel features: Domain shift likely                                │
│   • Network features: Moderate transfer expected                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Foundation Models 현황

### 2.1 현재 Brain Foundation Models

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Brain Foundation Models (BEACON에서 사용 중)                  │
│                                                                         │
│   Model        Pretraining Data    Input Type     7T Support           │
│   ─────────────────────────────────────────────────────────────────     │
│   SwiFT        UK Biobank (3T)     96³ voxel      ⚠ Needs adaptation   │
│   BrainJEPA    Multiple 3T         450 ROIs       ✓ ROI-based (robust) │
│   NeuroMamba   HCP + more (3T)     96³ voxel      ⚠ Needs adaptation   │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Pretraining Data 특성:                                                │
│                                                                         │
│   UK Biobank:                                                          │
│   • ~50,000 subjects                                                   │
│   • 3T, 2.4mm isotropic                                                │
│   • Resting-state + task                                               │
│   • Age 40-70                                                          │
│                                                                         │
│   HCP (3T):                                                            │
│   • ~1,200 subjects                                                    │
│   • 3T, 2mm isotropic                                                  │
│   • Extensive task battery                                             │
│   • Age 22-35 (young adults)                                           │
│                                                                         │
│   → 모든 major foundation models가 3T 데이터로 pretrained!             │
│   → 7T 적용 시 domain adaptation 필요                                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Input Type과 7T 호환성

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Input Types and 7T Compatibility                             │
│                                                                         │
│   1. ROI-Based (BrainJEPA)                                             │
│   ─────────────────────────                                             │
│                                                                         │
│   Input: 450 time series (Schaefer400 + Tian50)                        │
│                                                                         │
│   7T Compatibility: ✓ Good                                             │
│   • ROI extraction from any resolution                                 │
│   • Atlas-based, so resolution-agnostic                                │
│   • Same ROIs at 3T and 7T                                             │
│                                                                         │
│   Considerations:                                                      │
│   • 7T has more voxels per ROI → better estimates                     │
│   • Subcortical ROIs benefit most from 7T                              │
│   • Partial coverage → some ROIs may be missing                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   2. Voxel-Based (SwiFT, NeuroMamba)                                   │
│   ────────────────────────────────────                                  │
│                                                                         │
│   Input: 96 × 96 × 96 × T voxel tensor                                 │
│                                                                         │
│   7T Compatibility: ⚠ Requires Adaptation                              │
│                                                                         │
│   Challenge:                                                           │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                                                                 │  │
│   │   3T (2mm) Native:        7T (1.5mm) Native:                   │  │
│   │   91 × 109 × 91           121 × 145 × 121                       │  │
│   │                                                                 │  │
│   │              ↓ Resample to 96³                                  │  │
│   │                                                                 │  │
│   │   3T Resampled:           7T Resampled:                        │  │
│   │   96 × 96 × 96            96 × 96 × 96                         │  │
│   │   (slight upsampling)     (slight downsampling)                 │  │
│   │                                                                 │  │
│   │   Different underlying spatial frequency content!               │  │
│   │                                                                 │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│   Domain shift sources:                                                │
│   • Different SNR characteristics                                      │
│   • Different BOLD contrast profile                                    │
│   • Different artifact patterns                                        │
│   • Resampling from different native resolutions                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Domain Adaptation: 3T → 7T

### 3.1 Domain Shift 분석

```
┌─────────────────────────────────────────────────────────────────────────┐
│            3T → 7T Domain Shift                                         │
│                                                                         │
│   Signal-Level Differences:                                            │
│   ─────────────────────────                                             │
│                                                                         │
│   Property          3T              7T              Impact on ML       │
│   ─────────────────────────────────────────────────────────────────     │
│   tSNR (cortex)     ~50             ~60             Feature scale      │
│   BOLD %            2-3%            4-6%            Activation range   │
│   T2* (ms)          ~30             ~20             Temporal dynamics  │
│   Susceptibility    Moderate        Severe          Artifact patterns  │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Preprocessing Differences:                                           │
│   ──────────────────────────                                            │
│                                                                         │
│   • Distortion correction quality                                      │
│   • Motion correction precision                                        │
│   • Coregistration accuracy                                            │
│   • Different pipelines used                                           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Biological Signal (should be similar):                               │
│   ──────────────────────────────────────                                │
│                                                                         │
│   • Functional networks                                                │
│   • Task activations                                                   │
│   • Individual differences                                             │
│                                                                         │
│   → Goal: Adapt to technical differences while preserving biology     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Adaptation 전략

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Domain Adaptation Strategies                                 │
│                                                                         │
│   Strategy 1: Feature Normalization                                    │
│   ────────────────────────────────                                      │
│                                                                         │
│   • z-score within subject/session                                     │
│   • Percent signal change normalization                                │
│   • Global signal regression                                           │
│                                                                         │
│   장점: 간단, 추가 데이터 불필요                                         │
│   단점: 모든 domain shift 해결 안됨                                      │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Strategy 2: Fine-Tuning                                              │
│   ───────────────────────                                               │
│                                                                         │
│   Pretrained 3T model → Fine-tune on 7T data                          │
│                                                                         │
│   Options:                                                             │
│   a) Full fine-tuning: 모든 weights update                             │
│      • Risk: 7T 데이터 적으면 overfitting                              │
│                                                                         │
│   b) Linear probing: Encoder frozen, head만 train                     │
│      • Safe: Pretrained representations 유지                           │
│      • May not adapt enough                                            │
│                                                                         │
│   c) Gradual unfreezing: 점진적으로 layers unfreeze                    │
│      • Balanced approach                                               │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Strategy 3: Domain-Adversarial Training                              │
│   ───────────────────────────────────────                               │
│                                                                         │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │                                                                │   │
│   │   Input (3T or 7T)                                            │   │
│   │        │                                                       │   │
│   │        ▼                                                       │   │
│   │   ┌─────────────┐                                             │   │
│   │   │  Encoder    │  ← Learn domain-invariant features          │   │
│   │   └──────┬──────┘                                             │   │
│   │          │                                                     │   │
│   │    ┌─────┴─────┐                                              │   │
│   │    ▼           ▼                                              │   │
│   │ ┌──────┐  ┌───────────┐                                       │   │
│   │ │ Task │  │  Domain   │ ← Adversarial: fool this classifier  │   │
│   │ │ Head │  │Classifier │                                       │   │
│   │ └──────┘  └───────────┘                                       │   │
│   │    ↓           ↓                                              │   │
│   │  Task       Domain                                            │   │
│   │  Loss       Loss (reversed gradient)                          │   │
│   │                                                                │   │
│   └────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Strategy 4: Harmonization (ComBat, CovBat)                           │
│   ──────────────────────────────────────────                            │
│                                                                         │
│   • Statistical harmonization of batch effects                         │
│   • Originally for multi-site studies                                  │
│   • Can treat 3T vs 7T as different "sites"                           │
│                                                                         │
│   Requirements:                                                        │
│   • Paired data (same subjects at 3T and 7T) ideal                    │
│   • Or overlapping distributions                                       │
│                                                                         │
│   HCP 7T + 3T: Perfect for this approach!                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.3 권장 접근법

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Recommended Approach for BEACON                              │
│                                                                         │
│   For ROI-Based Models (BrainJEPA):                                    │
│   ─────────────────────────────────                                     │
│                                                                         │
│   1. Direct application (baseline)                                     │
│      • ROIs are resolution-agnostic                                    │
│      • Expect reasonable transfer                                      │
│                                                                         │
│   2. Z-score normalization per subject                                 │
│      • Simple, effective                                               │
│                                                                         │
│   3. Linear probe fine-tuning                                          │
│      • If direct application underperforms                             │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   For Voxel-Based Models (SwiFT, NeuroMamba):                          │
│   ───────────────────────────────────────────                           │
│                                                                         │
│   1. Match preprocessing to pretraining                                │
│      • Use same normalization (e.g., swift_znorm)                      │
│      • Resample to 96³                                                 │
│                                                                         │
│   2. Fine-tuning (recommended)                                         │
│      • Start with linear probing                                       │
│      • Gradually unfreeze if needed                                    │
│                                                                         │
│   3. If HCP 7T available:                                              │
│      • Use for domain adaptation training                              │
│      • 184 subjects is substantial                                     │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Experimental Protocol:                                               │
│                                                                         │
│   Step 1: Baseline (3T pretrained, direct on 7T)                      │
│   Step 2: Normalization (z-score per subject)                          │
│   Step 3: Linear probe (freeze encoder, train head)                    │
│   Step 4: Fine-tune (if Step 3 insufficient)                          │
│   Step 5: Report improvement at each step                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. 7T as Ground Truth

### 4.1 Super-Resolution Training

```
┌─────────────────────────────────────────────────────────────────────────┐
│            7T for Super-Resolution                                      │
│                                                                         │
│   Concept:                                                             │
│   ────────                                                              │
│   7T 고해상도를 "ground truth"로 사용하여                                │
│   3T 저해상도에서 고해상도를 예측하는 모델 학습                            │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Training Setup:                                                      │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                                                                 │  │
│   │   7T High-Res (1.5mm)                                          │  │
│   │         │                                                       │  │
│   │         ▼ Downsample                                           │  │
│   │   Simulated 3T (3mm)   ─────→  Super-Res  ─────→ Predicted     │  │
│   │         │                       Model          High-Res        │  │
│   │         │                                           │          │  │
│   │         └───────────────────────────────────────────┘          │  │
│   │                              Loss                               │  │
│   │                                                                 │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│   Applications:                                                        │
│                                                                         │
│   • Enhance 3T clinical scans                                          │
│   • Improve layer-specific analysis from 3T                            │
│   • Better subcortical delineation                                     │
│                                                                         │
│   Challenges:                                                          │
│                                                                         │
│   • 7T-specific artifacts shouldn't be learned                         │
│   • Need matched 3T-7T data (or careful simulation)                   │
│   • HCP has same subjects at 3T and 7T → ideal!                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Validation of 3T Models

```
┌─────────────────────────────────────────────────────────────────────────┐
│            7T for Model Validation                                      │
│                                                                         │
│   Concept:                                                             │
│   ────────                                                              │
│   7T의 더 정확한 localization을 이용해                                   │
│   3T에서 학습된 모델의 spatial accuracy 검증                             │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Example: Encoding Model Validation                                   │
│                                                                         │
│   3T Model:                    7T Validation:                          │
│   ─────────                    ───────────────                          │
│   • Predict brain activity     • Is the predicted location            │
│     from stimuli                 correct?                              │
│   • 3mm resolution             • 7T shows true activation              │
│   • Activation in "visual        at finer scale                        │
│     cortex"                    • V1 vs V2 vs V3?                       │
│                                • Which layer?                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   NSD Perfect for This:                                                │
│                                                                         │
│   • Same stimuli, multiple presentations                               │
│   • Noise ceiling estimates                                            │
│   • 7T resolution + retinotopic ROIs                                   │
│   • Can validate which visual regions encoding model captures          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. BEACON에서의 7T 활용 전략

### 5.1 데이터셋별 ML 활용 방안

```
┌─────────────────────────────────────────────────────────────────────────┐
│            BEACON 7T Datasets: ML Strategy                              │
│                                                                         │
│   LPP Multi-talker 7T (N=26):                                          │
│   ───────────────────────────                                           │
│                                                                         │
│   Tasks:                                                               │
│   • Attention decoding (attended vs ignored speaker)                   │
│   • Speech comprehension prediction                                    │
│   • Auditory feature encoding                                          │
│                                                                         │
│   ML Approach:                                                         │
│   • ROI-based: auditory cortex, attention networks                     │
│   • Cross-validation within dataset                                    │
│   • Compare: pretrained vs fine-tuned                                  │
│                                                                         │
│   Unique Value:                                                        │
│   • High-res auditory cortex                                           │
│   • Cocktail party is challenging task                                 │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Forrest Gump 7T (N=20):                                              │
│   ────────────────────────                                              │
│                                                                         │
│   Tasks (if preprocessing resolved):                                  │
│   • Auditory encoding (prosody, phonemes)                              │
│   • Narrative understanding                                            │
│   • Individual differences in story processing                         │
│                                                                         │
│   ML Approach:                                                         │
│   • ROI-based only (due to partial coverage)                           │
│   • Focus on auditory/temporal ROIs                                    │
│   • Combine with 3T whole-brain if available                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   HCP 7T Movie (N=184):                                                │
│   ─────────────────────                                                 │
│                                                                         │
│   Tasks:                                                               │
│   • Trait prediction (personality, cognition)                          │
│   • Movie feature encoding                                             │
│   • 3T-7T comparison                                                   │
│                                                                         │
│   ML Approach:                                                         │
│   • Both ROI and voxel-based                                           │
│   • Domain adaptation experiments                                      │
│   • Large enough for fine-tuning                                       │
│                                                                         │
│   Unique Value:                                                        │
│   • Same subjects at 3T → perfect for adaptation                      │
│   • HCP phenotyping → rich labels                                      │
│   • Largest 7T movie dataset                                           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   NSD (N=8):                                                           │
│   ──────────                                                            │
│                                                                         │
│   Tasks:                                                               │
│   • Visual encoding/decoding                                           │
│   • Image reconstruction                                               │
│   • DNN-Brain comparison                                               │
│                                                                         │
│   ML Approach:                                                         │
│   • Per-subject models (many trials per subject)                       │
│   • Use GLMsingle betas directly                                       │
│   • Benchmark against published results                                │
│                                                                         │
│   Unique Value:                                                        │
│   • Noise ceiling → know upper bound                                   │
│   • COCO images → rich semantic labels                                 │
│   • Gold standard for vision encoding                                  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.2 7T Benchmark Tasks 제안

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Proposed 7T Benchmark Tasks                                  │
│                                                                         │
│   Task Category 1: Resolution-Dependent                                │
│   ──────────────────────────────────────                                │
│                                                                         │
│   These tasks specifically benefit from 7T resolution:                 │
│                                                                         │
│   1. Hippocampal Subfield Activity                                     │
│      • Dataset: HCP 7T                                                 │
│      • Task: CA1 vs CA3 vs DG classification                          │
│      • Why 7T: Subfield separation impossible at 3T                   │
│                                                                         │
│   2. Thalamic Nucleus Connectivity                                     │
│      • Dataset: HCP 7T                                                 │
│      • Task: Predict cortical target from thalamic pattern            │
│      • Why 7T: Individual nuclei visible                               │
│                                                                         │
│   3. Layer-Selective Responses                                         │
│      • Dataset: NSD (with layer analysis)                              │
│      • Task: Superficial vs deep layer classification                 │
│      • Why 7T: Layer separation requires <0.8mm                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Task Category 2: 7T Quality Advantage                                │
│   ─────────────────────────────────────                                 │
│                                                                         │
│   These tasks benefit from better SNR/specificity:                     │
│                                                                         │
│   4. Fine-Grained Visual Encoding                                      │
│      • Dataset: NSD                                                    │
│      • Task: Predict brain response from image features                │
│      • Metric: Noise ceiling normalized R²                             │
│                                                                         │
│   5. Attention State Decoding                                          │
│      • Dataset: LPP Multi-talker 7T                                    │
│      • Task: Which speaker is attended?                                │
│      • Why 7T: Cleaner attention-modulated signals                    │
│                                                                         │
│   6. Subcortical Trait Prediction                                      │
│      • Dataset: HCP 7T                                                 │
│      • Task: Predict cognition from subcortical activity               │
│      • Why 7T: Better subcortical tSNR                                │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Task Category 3: Cross-Field Generalization                          │
│   ───────────────────────────────────────────                           │
│                                                                         │
│   Test if 3T models generalize to 7T:                                  │
│                                                                         │
│   7. 3T→7T Transfer (HCP)                                              │
│      • Train on HCP 3T movie                                           │
│      • Test on HCP 7T movie (same subjects!)                          │
│      • Metric: Performance drop from in-domain                        │
│                                                                         │
│   8. Domain Adaptation Benchmark                                       │
│      • Compare adaptation strategies                                   │
│      • Report: baseline, normalized, fine-tuned                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.3 평가 프로토콜

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Evaluation Protocol for 7T                                   │
│                                                                         │
│   1. Within-Dataset Evaluation                                         │
│   ────────────────────────────                                          │
│                                                                         │
│   • Leave-one-subject-out cross-validation                             │
│   • Or k-fold if N is small                                            │
│   • Report mean ± std across folds                                     │
│                                                                         │
│   Challenge: Small N at 7T                                             │
│   • N=26 (LPP Multi-talker)                                            │
│   • N=20 (Forrest Gump)                                                │
│   • N=8 (NSD, but many trials)                                         │
│                                                                         │
│   Solution for small N:                                                │
│   • Use permutation tests for significance                             │
│   • Report confidence intervals                                        │
│   • Compare to chance level                                            │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   2. Cross-Dataset Evaluation                                          │
│   ───────────────────────────                                           │
│                                                                         │
│   Train on one 7T dataset, test on another:                           │
│   • HCP 7T → LPP 7T (same field strength)                             │
│   • Tests: generalization of 7T representations                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   3. Cross-Field Evaluation                                            │
│   ─────────────────────────                                             │
│                                                                         │
│   Train on 3T, test on 7T:                                             │
│   • Reports domain shift                                               │
│   • HCP ideal (same subjects)                                          │
│                                                                         │
│   Metrics to report:                                                   │
│   • Absolute performance on 7T                                         │
│   • Drop from 3T→3T baseline                                           │
│   • Recovery after adaptation                                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   4. Noise Ceiling Comparison (NSD)                                    │
│   ─────────────────────────────────                                     │
│                                                                         │
│   NSD provides noise ceiling estimates:                                │
│                                                                         │
│   NC = correlation between repeated measurements                       │
│                                                                         │
│   Report:                                                              │
│   • Raw R² or correlation                                              │
│   • NC-normalized: R² / NC²                                            │
│   • Shows how much of explainable variance is captured                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 6. 실험 설계 권장사항

### 6.1 모델별 7T 실험

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Recommended Experiments per Model                            │
│                                                                         │
│   BrainJEPA:                                                           │
│   ──────────                                                            │
│                                                                         │
│   Experiment 1: Direct Transfer                                        │
│   • Apply pretrained model to 7T ROI data                              │
│   • Dataset: HCP 7T, LPP 7T                                            │
│   • Task: Sex classification, trait prediction                         │
│   • Expected: Reasonable transfer (ROI-based)                          │
│                                                                         │
│   Experiment 2: 7T Subcortical Advantage                               │
│   • Compare cortical-only vs with subcortical ROIs                     │
│   • Hypothesis: 7T subcortical adds more value                         │
│   • Dataset: HCP 7T (has good subcortical coverage)                    │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   SwiFT:                                                               │
│   ──────                                                                │
│                                                                         │
│   Experiment 1: Baseline + Normalization                               │
│   • Direct application to 7T (96³ resampled)                          │
│   • Compare: raw vs z-normed vs swift_znorm                           │
│   • Dataset: HCP 7T                                                    │
│                                                                         │
│   Experiment 2: Fine-Tuning                                            │
│   • Linear probe first                                                 │
│   • Then gradual unfreezing                                            │
│   • Track: how much adaptation needed?                                 │
│                                                                         │
│   Experiment 3: Resolution Analysis                                    │
│   • Resample 7T to different resolutions                               │
│   • Test: 3mm (like 3T), 2mm, 1.5mm (native 7T)                       │
│   • Question: does 7T detail help even at lower res?                  │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   NeuroMamba:                                                          │
│   ───────────                                                           │
│                                                                         │
│   Similar to SwiFT, plus:                                              │
│                                                                         │
│   Experiment: Temporal Resolution                                      │
│   • 7T often has faster TR (1.0s vs 2.0s)                             │
│   • Test if Mamba benefits from higher temporal res                   │
│   • Compare: 7T@1s vs 7T downsampled to 2s                            │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 6.2 계산 자원 고려

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Computational Considerations                                 │
│                                                                         │
│   Memory Requirements:                                                 │
│   ────────────────────                                                  │
│                                                                         │
│   3T (2mm, 91×109×91):                                                 │
│   • ~900K voxels                                                       │
│   • 96³ resampled: 884K voxels                                        │
│                                                                         │
│   7T (1.5mm, 121×145×121):                                             │
│   • ~2.1M voxels (native)                                              │
│   • 96³ resampled: 884K voxels (same as 3T!)                          │
│                                                                         │
│   → If using 96³ input, memory is same for 3T and 7T                  │
│   → But native 7T analysis: 2-3x more memory                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Native Resolution Analysis:                                          │
│                                                                         │
│   If you want to preserve 7T resolution:                               │
│   • 128³ or 144³ input tensor                                          │
│   • ~2-3x more memory                                                  │
│   • May need to adapt model architecture                               │
│   • Or use patch-based approach                                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   BEACON Server (Transconnectome Lab):                                 │
│   ─────────────────────────────────────                                 │
│                                                                         │
│   RTX A5000 24GB × 8                                                   │
│                                                                         │
│   For 96³:                                                             │
│   • Batch size 2-4 typically fits                                      │
│   • Same for 3T and 7T                                                 │
│                                                                         │
│   For native 7T (128³+):                                               │
│   • May need batch size 1                                              │
│   • Or gradient accumulation                                           │
│   • Or model parallelism                                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 7. Future Directions

### 7.1 7T-Native Models

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Future: 7T-Native Foundation Models                          │
│                                                                         │
│   Current State:                                                       │
│   ──────────────                                                        │
│   All major models pretrained on 3T                                    │
│   7T used only for fine-tuning/evaluation                              │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Future Possibility:                                                  │
│   ───────────────────                                                   │
│                                                                         │
│   7T-native pretraining when:                                          │
│   • More 7T data becomes available                                     │
│   • 7T scanners become more common                                     │
│   • Specific applications need 7T quality                              │
│                                                                         │
│   Potential datasets for 7T pretraining:                               │
│   • HCP 7T: 184 subjects                                               │
│   • UK Biobank 7T (future)                                             │
│   • Multi-site 7T consortia                                            │
│                                                                         │
│   Architecture considerations:                                         │
│   • Higher resolution input                                            │
│   • Layer-aware modules                                                │
│   • Columnar pattern learning                                          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 7.2 Multi-Resolution Learning

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Multi-Resolution Approaches                                  │
│                                                                         │
│   Idea: Learn from both 3T and 7T simultaneously                       │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                                                                 │  │
│   │   3T Data (Large N)        7T Data (Small N, High Res)         │  │
│   │        │                         │                              │  │
│   │        ▼                         ▼                              │  │
│   │   ┌─────────────┐          ┌─────────────┐                     │  │
│   │   │ 3T Encoder  │          │ 7T Encoder  │                     │  │
│   │   └──────┬──────┘          └──────┬──────┘                     │  │
│   │          │                        │                             │  │
│   │          └────────┬───────────────┘                             │  │
│   │                   │                                             │  │
│   │                   ▼                                             │  │
│   │          ┌───────────────┐                                     │  │
│   │          │ Shared Latent │  ← Aligned representations          │  │
│   │          │    Space      │                                     │  │
│   │          └───────────────┘                                     │  │
│   │                   │                                             │  │
│   │                   ▼                                             │  │
│   │          ┌───────────────┐                                     │  │
│   │          │  Task Heads   │                                     │  │
│   │          └───────────────┘                                     │  │
│   │                                                                 │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│   Benefits:                                                            │
│   • Learn from large 3T datasets                                       │
│   • Transfer 7T-specific features                                      │
│   • Shared representations help both                                   │
│                                                                         │
│   Challenges:                                                          │
│   • Aligning very different resolutions                                │
│   • Balancing loss from different sources                              │
│   • Requires careful architecture design                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 7.3 BEACON Roadmap for 7T

```
┌─────────────────────────────────────────────────────────────────────────┐
│            BEACON 7T Roadmap                                            │
│                                                                         │
│   Phase 1: Baseline Establishment                                      │
│   ───────────────────────────────                                       │
│   [ ] Preprocess all 7T datasets consistently                          │
│   [ ] Establish baseline results with current models                   │
│   [ ] Document domain shift (3T → 7T)                                  │
│                                                                         │
│   Phase 2: Adaptation Experiments                                      │
│   ──────────────────────────────                                        │
│   [ ] Test normalization strategies                                    │
│   [ ] Implement fine-tuning protocols                                  │
│   [ ] Compare ROI vs voxel adaptation                                  │
│                                                                         │
│   Phase 3: 7T-Specific Benchmarks                                      │
│   ─────────────────────────────────                                     │
│   [ ] Design resolution-dependent tasks                                │
│   [ ] Subcortical analysis tasks                                       │
│   [ ] Layer/column analysis tasks                                      │
│                                                                         │
│   Phase 4: Integration                                                 │
│   ────────────────────                                                  │
│   [ ] Add 7T benchmark suite to BEACON                                 │
│   [ ] Leaderboard with 7T results                                      │
│   [ ] Cross-field generalization metrics                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Summary

### Key Takeaways

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   1. 7T offers unique ML opportunities                                 │
│      • Higher resolution features                                      │
│      • Better subcortical signals                                      │
│      • Novel layer/column information                                  │
│                                                                         │
│   2. Domain adaptation is essential                                    │
│      • 3T pretrained models don't transfer directly                   │
│      • ROI-based more robust than voxel-based                          │
│      • Fine-tuning helps but watch for overfitting                    │
│                                                                         │
│   3. Small N is the main challenge                                     │
│      • Most 7T datasets: N < 30                                        │
│      • Use cross-validation carefully                                  │
│      • Consider HCP 7T for larger-scale experiments                    │
│                                                                         │
│   4. BEACON 7T strategy                                                │
│      • Start with ROI-based models (more robust)                       │
│      • Use HCP 7T for adaptation training                              │
│      • Design 7T-specific benchmarks                                   │
│      • Leverage NSD for vision encoding evaluation                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 참고문헌

### Foundation Models
1. [SwiFT](https://github.com/Transconnectome/SwiFT)
2. [Brain-JEPA](https://github.com/yanweiy/Brain-JEPA)
3. [NeuroMamba](https://github.com/)

### Domain Adaptation
4. Ganin, Y., et al. (2016). Domain-adversarial training of neural networks. *JMLR*.
5. Johnson, W.E., et al. (2007). Adjusting batch effects in microarray expression data using empirical Bayes methods. *Biostatistics* (ComBat).

### 7T Datasets
6. [HCP 7T Protocol](https://www.humanconnectome.org/)
7. [Natural Scenes Dataset](https://naturalscenesdataset.org/)
8. [studyforrest](https://www.studyforrest.org/)

---

**이전 문서**: [04-preprocessing.md](04-preprocessing.md)

**시리즈 전체**: [00-index.md](00-index.md)
