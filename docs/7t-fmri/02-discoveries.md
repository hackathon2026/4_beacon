# Part 2: 7T에서 가능해진 새로운 과학적 발견

> **What's New? 7T로 어떤 새로운 발견이 가능해졌나?**
>
> 이 문서는 7T fMRI로 가능해진 혁신적인 신경과학 연구들을 다룬다. Layer-specific fMRI, columnar imaging, 그리고 피질하 구조의 고해상도 imaging까지.

---

## 목차

1. [Layer-Specific fMRI (대뇌피질 층 Imaging)](#1-layer-specific-fmri-대뇌피질-층-imaging)
2. [Columnar Imaging (기능적 컬럼 Imaging)](#2-columnar-imaging-기능적-컬럼-imaging)
3. [피질하 구조의 고해상도 Imaging](#3-피질하-구조의-고해상도-imaging)
4. [고해상도 Connectivity 연구](#4-고해상도-connectivity-연구)
5. [BEACON 관련 데이터셋의 과학적 가치](#5-beacon-관련-데이터셋의-과학적-가치)
6. [Summary](#6-summary)

---

## 1. Layer-Specific fMRI (대뇌피질 층 Imaging)

### 1.1 왜 Layer가 중요한가?

대뇌피질은 6개의 층(layers)으로 구성되어 있으며, 각 층은 서로 다른 연결성과 기능을 가진다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Cortical Layers and Their Functions                  │
│                                                                         │
│                            Pial Surface                                 │
│   ════════════════════════════════════════════════════════════════      │
│                                                                         │
│   Layer I    ░░░░░░░░░░░░░░░░░░░░  Molecular layer                     │
│              (sparse neurons, dendrites)                                │
│                                                                         │
│   Layer II   ████████████████████  External granular                   │
│   Layer III  ████████████████████  External pyramidal                  │
│              │                                                          │
│              └──→ CORTICO-CORTICAL OUTPUT (Feedforward)                │
│                   다른 피질 영역으로 projection                          │
│                                                                         │
│   Layer IV   ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓  Internal granular                  │
│              │                                                          │
│              └──→ THALAMIC INPUT                                       │
│                   감각 정보의 primary input layer                        │
│                                                                         │
│   Layer V    ████████████████████  Internal pyramidal                  │
│   Layer VI   ████████████████████  Multiform                           │
│              │                                                          │
│              └──→ SUBCORTICAL OUTPUT + FEEDBACK                        │
│                   Striatum, brainstem으로 projection                    │
│                   + Feedback connections receive here                   │
│                                                                         │
│   ════════════════════════════════════════════════════════════════      │
│                            White Matter                                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 Feedforward vs Feedback: Predictive Coding의 구현

**Predictive Coding** 이론에서 cortical layers의 역할:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                  Predictive Coding in Cortical Layers                   │
│                                                                         │
│                                                                         │
│   Higher Cortical Area (e.g., V2)                                      │
│   ┌────────────────────────────────────────┐                           │
│   │  Deep layers (V, VI)                   │                           │
│   │  → Generate PREDICTIONS                │                           │
│   │  → Send via FEEDBACK connections       │──────┐                    │
│   └────────────────────────────────────────┘      │                    │
│                                                    │ Predictions        │
│                                                    │ (top-down)         │
│                                                    ▼                    │
│   Lower Cortical Area (e.g., V1)                                       │
│   ┌────────────────────────────────────────┐      ▲                    │
│   │  Superficial layers (II, III)          │      │                    │
│   │  → Compute PREDICTION ERRORS           │──────┘                    │
│   │  → Send via FEEDFORWARD connections    │   Prediction Errors       │
│   │                                        │   (bottom-up)             │
│   │  Layer IV                              │                           │
│   │  → Receives sensory INPUT              │                           │
│   │  → (thalamic projections)              │                           │
│   └────────────────────────────────────────┘                           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   왜 이게 중요한가?                                                      │
│                                                                         │
│   • 정신질환(조현병 등)이 predictive coding 이상과 관련                   │
│   • Layer-specific activity를 측정해야 이론 검증 가능                    │
│   • 7T 이전에는 non-invasive하게 불가능했음!                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.3 7T에서 Layer fMRI 구현

**기술적 요구사항**:

```
┌─────────────────────────────────────────────────────────────────────────┐
│              Technical Requirements for Laminar fMRI                    │
│                                                                         │
│   1. Spatial Resolution                                                 │
│      ─────────────────                                                  │
│      • Cortical thickness: ~2.5mm (ranges 1.5-4.5mm)                   │
│      • 최소 3개 층 구분 필요 (superficial, middle, deep)                 │
│      • 요구 해상도: ≤0.8mm isotropic                                    │
│      • 7T에서 0.5-0.8mm 달성 가능                                       │
│                                                                         │
│   2. BOLD Specificity                                                   │
│      ─────────────────                                                  │
│      • 문제: 대정맥이 pial surface 근처에 위치                           │
│      • Superficial layers에 bias → 해석 어려움                          │
│                                                                         │
│      해결책:                                                             │
│      ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                 │
│      │    VASO     │  │  SE-BOLD    │  │  Advanced   │                 │
│      │  (CBV-based)│  │ (Spin Echo) │  │  Analysis   │                 │
│      │             │  │             │  │             │                 │
│      │ Less venous │  │ Refocuses   │  │ Deconvolve  │                 │
│      │ bias        │  │ large veins │  │ venous bias │                 │
│      └─────────────┘  └─────────────┘  └─────────────┘                 │
│                                                                         │
│   3. Acquisition Sequences                                              │
│      ─────────────────                                                  │
│      • 3D-EPI: Higher SNR efficiency                                   │
│      • 3D-GRASE: Better point-spread function                          │
│      • VASO: CBV-weighted, less draining vein bias                     │
│      • SS-SI-VASO: Slice-selective inversion for VASO                  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.4 VASO vs BOLD: Layer-fMRI의 핵심 비교

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      VASO vs BOLD for Layer fMRI                        │
│                                                                         │
│                          BOLD              VASO                         │
│   ─────────────────────────────────────────────────────────────────     │
│   Contrast basis          T2* (deoxyHb)    CBV (blood volume)          │
│   Sensitivity             Higher           Lower                        │
│   Specificity             Lower            Higher                       │
│   Draining vein bias      Significant      Minimal                      │
│   SNR                     Higher           Lower (~50% of BOLD)        │
│   Temporal resolution     Better           Worse (2 volumes needed)    │
│   Quantitative?           No               More quantitative           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Layer Profile 비교 (Visual Cortex Activation):                        │
│                                                                         │
│   Depth:     Pial ──────────────────────────────────> WM               │
│              │                                                          │
│   BOLD:      ████████████████████████░░░░░░░░░░░░░░░░                  │
│              (Surface bias - large pial veins)                          │
│                                                                         │
│   VASO:      ░░░░████████████████████████░░░░░░░░░░░                   │
│              (Peak in middle layers - neural activity)                  │
│                                                                         │
│   VASO–BOLD mismatch는 venous contribution을 나타냄                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.5 주요 Layer-fMRI 발견들

#### Somatosensory Cortex (S1)

```
연구: Sensory Input vs Predictive Feedback in S1
저자: [Yu et al., Science Advances 2019]

┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   Task: Predictable vs Unpredictable touch sequences                   │
│                                                                         │
│   Findings:                                                             │
│                                                                         │
│   Superficial + Deep layers:                                           │
│   • Stronger activation for UNPREDICTABLE touch                        │
│   • → Prediction error signals (cortico-cortical feedback)             │
│                                                                         │
│   Middle layer (Layer IV):                                             │
│   • Similar activation regardless of predictability                    │
│   • → Pure sensory input from thalamus                                 │
│                                                                         │
│   Implication:                                                          │
│   Predictive coding model validated in human somatosensory cortex!     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

#### Visual Cortex (V1/V2)

```
연구: Predictions and Errors in V1
저자: [Huang et al., Current Biology 2024]

┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   Task: Expected vs Unexpected visual events                           │
│                                                                         │
│   Findings:                                                             │
│                                                                         │
│   Expected events:                                                      │
│   • Represented equivalently across all layers                         │
│                                                                         │
│   Unexpected events:                                                    │
│   • Poorly represented in deep and middle layers                       │
│   • Only decoded above chance in SUPERFICIAL layers                    │
│   • → Prediction error signals ascend through superficial layers       │
│                                                                         │
│   False percepts (hallucination-like):                                 │
│   • Orientation-specific templates in deep/superficial V2              │
│   • But falsely perceived orientation in MIDDLE layers V2              │
│   • → Feedforward signal contributing to false percepts                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.6 임상적 응용

```
┌─────────────────────────────────────────────────────────────────────────┐
│               Clinical Applications of Laminar fMRI                     │
│                                                                         │
│   Schizophrenia:                                                        │
│   ─────────────                                                         │
│   • Predictive coding abnormality 가설                                  │
│   • Layer II/III의 prediction error 신호 이상?                          │
│   • Layer V/VI의 prediction 생성 이상?                                  │
│   • 7T laminar fMRI로 직접 검증 가능                                    │
│                                                                         │
│   Autism Spectrum Disorder:                                             │
│   ─────────────────────────                                             │
│   • Altered excitation/inhibition balance                              │
│   • Layer-specific E/I differences                                     │
│   • Different layers have different E/I ratios                         │
│                                                                         │
│   Epilepsy:                                                             │
│   ─────────                                                             │
│   • Layer-specific seizure propagation                                 │
│   • Surgical planning with layer information                           │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Columnar Imaging (기능적 컬럼 Imaging)

### 2.1 Cortical Columns이란?

대뇌피질은 수직으로 조직화된 기능적 단위인 **columns**으로 구성되어 있다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     Cortical Column Organization                        │
│                                                                         │
│                     Top View (Surface)                                  │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────┐          │
│   │  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○ │          │
│   │  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ● │          │
│   │  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○ │          │
│   │  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ●  ○  ● │          │
│   └─────────────────────────────────────────────────────────┘          │
│                                                                         │
│   ○ = Left eye dominance column                                        │
│   ● = Right eye dominance column                                       │
│                                                                         │
│   Column width: ~1mm (ocular dominance)                                │
│                 ~0.5mm (orientation columns)                           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│                     Side View (Cross-section)                           │
│                                                                         │
│   Surface ═══════════════════════════════════════════════              │
│            │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │                  │
│            │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │  ← Vertical       │
│            │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │    columns        │
│            │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │    span all       │
│            │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │ │    layers         │
│   WM     ═══════════════════════════════════════════════               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 Orientation Columns in V1

Hubel & Wiesel이 발견한 **orientation columns**은 신경과학의 classic한 발견이다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Orientation Columns in V1                            │
│                                                                         │
│   각 column은 특정 방위(orientation)에 선택적으로 반응:                    │
│                                                                         │
│   Column A    Column B    Column C    Column D    Column E             │
│   ─────────────────────────────────────────────────────────────────     │
│      │          /          ─          \          │                     │
│   (vertical) (45°)    (horizontal) (135°)   (vertical)                 │
│                                                                         │
│   Column width: ~500μm (0.5mm)                                         │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T에서 측정 가능한 이유:                                                │
│                                                                         │
│   • 0.5mm columns → 0.7-0.8mm resolution 필요                          │
│   • Nyquist sampling: column 크기의 절반 이하 voxel                     │
│   • 7T의 높은 SNR + 0.5-0.8mm resolution = 가능!                        │
│                                                                         │
│   3T에서는 왜 안 되는가?                                                 │
│   • 해상도 올리면 SNR이 너무 낮아짐                                       │
│   • 3mm voxel 안에 여러 column이 섞임 (averaging out)                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.3 Landmark Study: Yacoub et al. 2008

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   "High-field fMRI unveils orientation columns in humans"              │
│   Yacoub et al., PNAS 2008                                             │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Method:                                                               │
│   • 7T scanner                                                         │
│   • 0.5 × 0.5 × 3.0 mm resolution (in-plane high-res)                 │
│   • Visual stimulation: oriented gratings                              │
│   • GE-BOLD with short TE                                              │
│                                                                         │
│   Results:                                                              │
│   • ~1mm periodic patterns in BOLD response                            │
│   • Pattern shifts with stimulus orientation                           │
│   • First non-invasive human evidence of orientation columns!          │
│                                                                         │
│   Significance:                                                         │
│   • Previously only accessible via invasive methods                    │
│   • Optical imaging (animals)                                          │
│   • Electrode recordings                                               │
│   • Now possible in living humans with 7T fMRI                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.4 Ocular Dominance Columns

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Ocular Dominance Columns                             │
│                                                                         │
│   왼쪽/오른쪽 눈에 선택적으로 반응하는 column 구조                         │
│                                                                         │
│   Column width: ~1mm (orientation columns보다 큼)                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Monocular stimulation paradigm:                                       │
│                                                                         │
│   Left eye only:     [████    ████    ████    ████    ]               │
│   Right eye only:    [    ████    ████    ████    ████]               │
│                                                                         │
│   Differential map reveals alternating stripes                         │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Clinical relevance:                                                   │
│                                                                         │
│   • Amblyopia (lazy eye): altered ocular dominance                     │
│   • Strabismus: disrupted binocular integration                        │
│   • 7T can non-invasively assess column plasticity                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. 피질하 구조의 고해상도 Imaging

### 3.1 왜 피질하 구조가 어려운가?

```
┌─────────────────────────────────────────────────────────────────────────┐
│           Challenges in Subcortical fMRI                                │
│                                                                         │
│   1. Small Structure Size                                               │
│      ─────────────────────                                              │
│      • Thalamic nuclei: 5-15mm                                         │
│      • Brainstem nuclei: 1-5mm                                         │
│      • Hippocampal subfields: 2-5mm                                    │
│      → High resolution essential                                       │
│                                                                         │
│   2. Low SNR (at 3T)                                                   │
│      ─────────────────                                                  │
│      • Deep in the brain → further from coil                           │
│      • Signal falloff with distance                                    │
│      → 7T SNR gain helps significantly here!                           │
│                                                                         │
│   3. Physiological Noise                                               │
│      ───────────────────                                                │
│      • Close to major blood vessels                                    │
│      • Cardiac pulsation artifacts                                     │
│      • CSF flow artifacts                                              │
│                                                                         │
│   4. Susceptibility Artifacts                                          │
│      ───────────────────────                                            │
│      • Near air-filled sinuses (brainstem)                             │
│      • Near petrous bone (temporal regions)                            │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T Advantage for Subcortical:                                        │
│   • tSNR in subcortical regions ~50% higher than 3T                   │
│   • Enables 1-1.5mm isotropic resolution                               │
│   • Individual nuclei can be distinguished                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Thalamic Nuclei

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Thalamus at 7T                                       │
│                                                                         │
│   Thalamus: "Gateway to the cortex"                                    │
│   모든 감각 정보(후각 제외)가 thalamus를 거쳐 cortex로 전달              │
│                                                                         │
│                    ┌──────────────────────┐                            │
│                    │      Thalamus        │                            │
│                    │                      │                            │
│                    │  ┌────┐    ┌────┐   │                            │
│                    │  │ MD │    │ VA │   │  ← Prefrontal circuits     │
│                    │  └────┘    └────┘   │                            │
│                    │  ┌────┐    ┌────┐   │                            │
│                    │  │ VL │    │ VP │   │  ← Motor, Sensory          │
│                    │  └────┘    └────┘   │                            │
│                    │  ┌─────┐  ┌──────┐  │                            │
│                    │  │ LGN │  │ MGN  │  │  ← Visual, Auditory        │
│                    │  └─────┘  └──────┘  │                            │
│                    │     ┌────────┐      │                            │
│                    │     │Pulvinar│      │  ← Higher-order visual     │
│                    │     └────────┘      │                            │
│                    └──────────────────────┘                            │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T에서 가능한 연구:                                                    │
│                                                                         │
│   • Individual nuclei의 functional connectivity                        │
│   • LGN layers (magno/parvo) 구분 시도                                  │
│   • Pulvinar의 attention 관련 활동                                      │
│   • Thalamo-cortical loop 분석                                         │
│                                                                         │
│   Resolution requirement: ~1mm isotropic                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.3 Brainstem Nuclei

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Brainstem Imaging at 7T                              │
│                                                                         │
│   Neuromodulatory Systems:                                             │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────────┐  │
│   │                                                                 │  │
│   │   Locus Coeruleus (LC)                                         │  │
│   │   ─────────────────────                                         │  │
│   │   • Size: ~1.5mm × 15mm (bilateral)                            │  │
│   │   • Neurotransmitter: Norepinephrine                           │  │
│   │   • Function: Arousal, attention, stress                       │  │
│   │   • Clinical: Alzheimer's (early degeneration)                 │  │
│   │                                                                 │  │
│   │   Ventral Tegmental Area (VTA)                                 │  │
│   │   ─────────────────────────────                                 │  │
│   │   • Size: ~5mm                                                 │  │
│   │   • Neurotransmitter: Dopamine                                 │  │
│   │   • Function: Reward, motivation                               │  │
│   │   • Clinical: Addiction, Parkinson's                           │  │
│   │                                                                 │  │
│   │   Substantia Nigra (SN)                                        │  │
│   │   ────────────────────────                                      │  │
│   │   • Size: ~5mm × 10mm                                          │  │
│   │   • Neurotransmitter: Dopamine                                 │  │
│   │   • Function: Motor control                                    │  │
│   │   • Clinical: Parkinson's disease                              │  │
│   │                                                                 │  │
│   │   Raphe Nuclei                                                 │  │
│   │   ────────────                                                  │  │
│   │   • Midline structures                                         │  │
│   │   • Neurotransmitter: Serotonin                                │  │
│   │   • Function: Mood, sleep                                      │  │
│   │   • Clinical: Depression                                       │  │
│   │                                                                 │  │
│   └─────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│   7T Advantage:                                                         │
│   • 1mm resolution enables individual nuclei visualization             │
│   • Iron content provides natural contrast (SN, LC)                    │
│   • Functional imaging of neuromodulatory activity                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.4 Hippocampal Subfields

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Hippocampal Subfields at 7T                          │
│                                                                         │
│   Hippocampus: Memory encoding and retrieval의 핵심 구조                │
│                                                                         │
│                    Cross-section View:                                  │
│                                                                         │
│                         ┌───────────────┐                              │
│                        /    Subiculum    \                             │
│                       /                   \                            │
│                      │       ┌─────┐       │                           │
│                      │      /  CA1  \      │  ← Retrieval             │
│                      │     │         │     │                           │
│                      │     │  ┌───┐  │     │                           │
│                      │     │  │CA3│  │     │  ← Pattern completion    │
│                      │     │  └───┘  │     │                           │
│                      │     │   DG    │     │  ← Pattern separation    │
│                      │      \       /      │     (Encoding)           │
│                      │       └─────┘       │                           │
│                       \                   /                            │
│                        \_________________/                             │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Subfield Functions:                                                   │
│                                                                         │
│   • DG (Dentate Gyrus):                                                │
│     - Pattern separation (유사한 기억을 구분)                            │
│     - Adult neurogenesis site                                          │
│                                                                         │
│   • CA3:                                                               │
│     - Pattern completion (부분 단서로 전체 기억 복원)                     │
│     - Autoassociative network                                          │
│                                                                         │
│   • CA1:                                                               │
│     - Memory retrieval                                                 │
│     - Temporal context processing                                      │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T Study Example:                                                     │
│   [Zuo et al., NeuroImage 2015]                                        │
│                                                                         │
│   • 1.0mm isotropic resolution                                         │
│   • Associative learning task                                          │
│   • Results:                                                           │
│     - CA2/CA3 active during LEARNING                                   │
│     - CA1 active during RETRIEVAL                                      │
│     - First demonstration of subfield-specific functions in humans     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.5 Clinical Applications of Subcortical 7T Imaging

```
┌─────────────────────────────────────────────────────────────────────────┐
│              Clinical Applications                                      │
│                                                                         │
│   Parkinson's Disease:                                                 │
│   ────────────────────                                                  │
│   • SN degeneration visualization                                      │
│   • STN localization for DBS surgery                                   │
│   • Early detection before motor symptoms                              │
│                                                                         │
│   Alzheimer's Disease:                                                 │
│   ────────────────────                                                  │
│   • Hippocampal subfield atrophy patterns                              │
│   • LC degeneration (early marker)                                     │
│   • Entorhinal cortex changes                                          │
│                                                                         │
│   Depression:                                                          │
│   ───────────                                                           │
│   • Habenula imaging                                                   │
│   • Raphe nuclei activity                                              │
│   • VTA-reward circuit dysfunction                                     │
│                                                                         │
│   Epilepsy:                                                            │
│   ─────────                                                             │
│   • Precise hippocampal lesion localization                            │
│   • Surgical planning with subfield information                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. 고해상도 Connectivity 연구

### 4.1 Fine-Grained Functional Connectivity

```
┌─────────────────────────────────────────────────────────────────────────┐
│              High-Resolution Connectivity at 7T                         │
│                                                                         │
│   3T (3mm voxels):              7T (1.5mm voxels):                     │
│                                                                         │
│   ┌───────────────┐             ┌───────────────────────┐              │
│   │ █ █ █ │ █ █ █ │             │ ░░██░░ │ ░░██░░ │ ██░░░░│            │
│   │ █ █ █ │ █ █ █ │             │ ██░░██ │ ██░░██ │ ░░██░░│            │
│   │ █ █ █ │ █ █ █ │             │ ░░██░░ │ ░░██░░ │ ██░░░░│            │
│   └───────────────┘             │ ██░░██ │ ██░░██ │ ░░██░░│            │
│                                 │ ░░██░░ │ ░░██░░ │ ██░░░░│            │
│   2 large parcels               └───────────────────────┘              │
│   averaging internal            Fine structure visible                 │
│   heterogeneity                 within parcels                         │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Benefits:                                                             │
│   • Within-region heterogeneity can be studied                         │
│   • Finer parcellation possible                                        │
│   • Gradient-based connectivity analysis                               │
│   • Individual differences more detectable                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Tonotopic and Retinotopic Mapping

```
┌─────────────────────────────────────────────────────────────────────────┐
│              High-Resolution Topographic Mapping                        │
│                                                                         │
│   Retinotopy (V1-V4):                                                  │
│   ───────────────────                                                   │
│   • 7T reveals finer eccentricity maps                                 │
│   • Individual variability in visual field maps                        │
│   • Layer-specific retinotopy possible                                 │
│                                                                         │
│   Tonotopy (Auditory Cortex):                                          │
│   ──────────────────────────                                            │
│   • Frequency gradients in Heschl's gyrus                              │
│   • Multiple tonotopic maps                                            │
│   • Belt/parabelt region organization                                  │
│                                                                         │
│   Somatotopy (S1/M1):                                                  │
│   ──────────────────                                                    │
│   • Individual finger representations                                  │
│   • Digit-by-digit mapping                                             │
│   • Pre/post surgical mapping                                          │
│                                                                         │
│   7T enables:                                                           │
│   • Individual-level precision maps                                    │
│   • Multiple maps within single regions                                │
│   • Clinical applications (tumor surgery)                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. BEACON 관련 데이터셋의 과학적 가치

### 5.1 LPP Multi-talker 7T

```
┌─────────────────────────────────────────────────────────────────────────┐
│              LPP Multi-talker 7T (ds005345)                             │
│                                                                         │
│   Paradigm: Cocktail Party Problem                                     │
│   ─────────────────────────────────                                     │
│                                                                         │
│   "어수선한 파티에서 특정 사람의 말에 집중하는 능력"                        │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────┐          │
│   │                                                         │          │
│   │    Speaker A ───────┐                                   │          │
│   │    (attended)       │                                   │          │
│   │                     ▼                                   │          │
│   │    Speaker B ───→ [Listener] → Comprehension           │          │
│   │    (ignored)        ▲                                   │          │
│   │                     │                                   │          │
│   │    Background ──────┘                                   │          │
│   │    noise                                                │          │
│   │                                                         │          │
│   └─────────────────────────────────────────────────────────┘          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T에서 이 데이터가 특별한 이유:                                         │
│                                                                         │
│   1. Auditory Cortex Detail                                            │
│      • Belt/parabelt region separation                                 │
│      • Tonotopic organization                                          │
│      • Attention-modulated responses                                   │
│                                                                         │
│   2. Top-Down Attention Networks                                       │
│      • Prefrontal control signals                                      │
│      • Parietal attention maps                                         │
│      • Layer-specific attention modulation                             │
│                                                                         │
│   3. Speech Segregation Mechanisms                                     │
│      • How do we separate competing voices?                            │
│      • Neural basis of selective attention                             │
│                                                                         │
│   Annotations Available:                                               │
│   • Acoustic features (f0, intensity) at 1ms resolution               │
│   • Word-level linguistic features (POS, syntax)                       │
│   • Comprehension quiz scores                                          │
│   • Attention condition labels                                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Forrest Gump 7T

```
┌─────────────────────────────────────────────────────────────────────────┐
│              Forrest Gump 7T (ds000113)                                 │
│                                                                         │
│   Current Status: ⏸️ BLOCKED (Partial Brain Coverage)                   │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Coverage 특성:                                                        │
│                                                                         │
│   ┌───────────────────────────────────────┐                            │
│   │                                       │                            │
│   │   ██████████████████████████████████  │ ← Superior (NOT covered)  │
│   │   ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │                            │
│   │   ████████████████████████████████░░  │ ← Auditory cortex         │
│   │   ██████████████████████████████████  │    (COVERED)              │
│   │   ░░████████████████████████████░░░░  │ ← Temporal regions        │
│   │   ░░░░░░░░██████████████████░░░░░░░░  │    (COVERED)              │
│   │   ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░  │ ← Cerebellum (partial)    │
│   │                                       │                            │
│   └───────────────────────────────────────┘                            │
│                                                                         │
│   Resolution: 1.4mm isotropic (high!)                                  │
│   Sacrifice: Whole-brain coverage                                      │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   과학적 가치 (if preprocessing 해결):                                   │
│                                                                         │
│   1. Auditory Processing at High Resolution                            │
│      • German audio movie (2 hours)                                    │
│      • Natural speech processing                                       │
│      • Music perception                                                │
│                                                                         │
│   2. Narrative Comprehension                                           │
│      • Long-form story understanding                                   │
│      • Event segmentation                                              │
│      • Character tracking                                              │
│                                                                         │
│   3. Individual Differences                                            │
│      • 20 subjects, extensive phenotyping                              │
│      • Behavioral questionnaires                                       │
│                                                                         │
│   Challenge to Address:                                                │
│   → Part 4에서 Partial Brain 전처리 전략 다룸                            │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.3 HCP 7T Movie

```
┌─────────────────────────────────────────────────────────────────────────┐
│              HCP 7T Movie                                               │
│                                                                         │
│   규모: 184 subjects                                                    │
│   해상도: 1.6mm isotropic                                               │
│   Coverage: Whole-brain (SMS factor 5)                                 │
│   TR: 1.0s                                                             │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Stimuli:                                                             │
│                                                                         │
│   • Creative Commons clips (독립 영화)                                  │
│   • Hollywood clips                                                    │
│   • 4 runs, ~15 min each                                               │
│                                                                         │
│   Unique Value:                                                        │
│                                                                         │
│   1. Scale + Resolution                                                │
│      • Largest 7T movie-watching dataset                               │
│      • Statistical power for individual differences                    │
│                                                                         │
│   2. HCP Behavioral Data                                               │
│      • PMAT24 (fluid intelligence)                                     │
│      • NEO-FFI (personality)                                           │
│      • NIH Toolbox                                                     │
│                                                                         │
│   3. Same Subjects at 3T                                               │
│      • Direct 3T-7T comparison possible                                │
│      • Domain adaptation studies                                        │
│      • Field strength generalization                                   │
│                                                                         │
│   Preprocessing: HCP Pipeline (already done)                           │
│   → BEACON에서 활용 가능                                                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.4 Natural Scenes Dataset (NSD)

```
┌─────────────────────────────────────────────────────────────────────────┐
│              Natural Scenes Dataset (NSD)                               │
│                                                                         │
│   "가장 야심찬 7T visual neuroscience 데이터셋"                          │
│                                                                         │
│   규모: 8 subjects × 40 sessions × ~750 trials = ~30,000 trials/subj   │
│   해상도: 1.8mm isotropic (some 1.0mm)                                  │
│   총 이미지: 73,000 unique COCO images                                  │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Design Philosophy:                                                    │
│                                                                         │
│   • 소수 피험자, 대량 반복                                               │
│   • 각 이미지 3회 반복 (noise ceiling 계산 가능)                         │
│   • COCO dataset → semantic labels 풍부                                │
│                                                                         │
│   Unique Features:                                                     │
│                                                                         │
│   1. Noise Ceiling Estimates                                           │
│      • 반복 측정으로 신호의 상한선 계산                                   │
│      • "이 voxel에서 최대 몇 % 설명 가능?"                               │
│                                                                         │
│   2. GLMsingle Preprocessing                                           │
│      • State-of-the-art single-trial estimation                        │
│      • Already available!                                              │
│                                                                         │
│   3. ROI Masks                                                         │
│      • V1, V2, V3, V4, LOC, FFA, PPA, etc.                            │
│      • Hand-drawn with retinotopic mapping                             │
│                                                                         │
│   Scientific Value:                                                     │
│                                                                         │
│   • DNN-Brain comparison                                               │
│   • Encoding/Decoding benchmarks                                       │
│   • Visual reconstruction                                              │
│   • CLIP-like representation analysis                                  │
│                                                                         │
│   Perfect for Foundation Model evaluation!                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Summary

### 7T로 가능해진 새로운 연구 영역

| Discovery | Resolution Needed | Key Insight |
|-----------|-------------------|-------------|
| **Laminar fMRI** | ≤0.8mm | Feedforward vs Feedback 분리 |
| **Orientation Columns** | ~0.5mm | Non-invasive columnar imaging |
| **Ocular Dominance** | ~1.0mm | Binocular plasticity |
| **Thalamic Nuclei** | ~1.0mm | Thalamo-cortical circuits |
| **Brainstem Nuclei** | ~1.0mm | Neuromodulatory systems |
| **Hippocampal Subfields** | ~1.0mm | Memory encoding/retrieval |

### 이론적 중요성

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   7T fMRI는 단순한 "더 높은 해상도"가 아니다.                             │
│                                                                         │
│   새로운 과학적 질문에 답할 수 있게 해준다:                               │
│                                                                         │
│   ✓ Predictive coding이 실제로 layer-specific한가?                      │
│   ✓ 인간에게도 orientation columns이 존재하는가?                        │
│   ✓ Hippocampal subfields가 기억의 어떤 단계에 관여하는가?              │
│   ✓ 뇌간 핵들의 기능적 역할은 무엇인가?                                  │
│                                                                         │
│   이전에는 동물 연구나 침습적 방법으로만 가능했던 질문들!                  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### BEACON 프로젝트 관련성

| Dataset | 7T Unique Value | Challenge |
|---------|-----------------|-----------|
| **LPP Multi-talker 7T** | Auditory attention, speech segregation | Ready to use! |
| **Forrest Gump 7T** | High-res auditory processing | Partial brain coverage |
| **HCP 7T Movie** | Large-scale, multimodal | Need preprocessing |
| **NSD** | Vision benchmark, noise ceiling | Need integration |

---

## 참고문헌

### Laminar fMRI
1. Yu, X., et al. (2019). Layer-specific activation of sensory input and predictive feedback in the human primary somatosensory cortex. *Science Advances*, 5(5), eaav9053.
2. Huang, Y., et al. (2024). Predictions and errors are distinctly represented across V1 layers. *Current Biology*.
3. Huber, L., et al. (layerfmri.com) - Layer fMRI resources and papers

### Columnar Imaging
4. Yacoub, E., et al. (2008). High-field fMRI unveils orientation columns in humans. *PNAS*, 105(30), 10607-10612.

### Subcortical Imaging
5. de Hollander, G., et al. (2017). Visualizing the human subcortex using ultra-high field magnetic resonance imaging. *Brain Topography*, 30(4), 503-516.
6. Zuo, X., et al. (2015). High-resolution 7T fMRI of human hippocampal subfields during associative learning. *NeuroImage*, 104, 115-127.

### BEACON Datasets
7. Ma, Z., et al. (2025). A 7T fMRI dataset for cocktail party speech segregation. *Scientific Data*.
8. Hanke, M., et al. (2014). A high-resolution 7-Tesla fMRI dataset from complex natural stimulation with an audio movie. *Scientific Data*, 1, 140003.
9. Allen, E.J., et al. (2022). A massive 7T fMRI dataset to bridge cognitive neuroscience and artificial intelligence. *Nature Neuroscience*, 25(1), 116-126.

---

**다음 문서**: [03-challenges.md](03-challenges.md) - 7T의 기술적 도전과 해결책
