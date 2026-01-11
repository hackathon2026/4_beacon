# Part 1: 7T MRI의 기초 물리학

> **Why 7T? 자기장이 강해지면 뭐가 좋아지는가?**
>
> 이 문서는 7T MRI의 물리학적 기반을 설명한다. SNR 향상의 원리, BOLD contrast의 생물물리학, 그리고 relaxation time의 변화를 다룬다.

---

## 목차

1. [핵자기공명(NMR)의 기초](#1-핵자기공명nmr의-기초)
2. [SNR과 자기장 강도](#2-snr과-자기장-강도)
3. [Relaxation Times의 변화](#3-relaxation-times의-변화)
4. [BOLD Contrast의 생물물리학](#4-bold-contrast의-생물물리학)
5. [7T에서의 실제 수치들](#5-7t에서의-실제-수치들)
6. [Summary](#6-summary)

---

## 1. 핵자기공명(NMR)의 기초

### 1.1 Larmor Frequency

MRI의 기본 원리는 핵자기공명(Nuclear Magnetic Resonance)이다. 수소 원자핵(proton)이 자기장 안에서 특정 주파수로 세차운동(precession)을 하는데, 이를 **Larmor frequency**라 한다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Larmor Equation                                  │
│                                                                         │
│                        ω₀ = γ × B₀                                      │
│                                                                         │
│   where:                                                                │
│   • ω₀ = Larmor frequency (Hz)                                         │
│   • γ  = Gyromagnetic ratio (42.58 MHz/T for ¹H)                       │
│   • B₀ = Main magnetic field strength (Tesla)                          │
│                                                                         │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│   Field Strength    Larmor Frequency    RF Wavelength in Tissue        │
│   ─────────────────────────────────────────────────────────────────     │
│   1.5T              64 MHz              ~52 cm                          │
│   3T                128 MHz             ~26 cm                          │
│   7T                298 MHz             ~11 cm   ← 뇌 크기와 비슷!       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

**핵심 포인트**: 7T에서 RF 파장(~11cm)이 인간 뇌의 크기와 비슷해진다. 이것이 B₁⁺ inhomogeneity 문제의 물리적 원인이다.

### 1.2 Spin Polarization과 신호 강도

자기장이 강해지면 더 많은 proton이 자기장 방향으로 정렬된다(higher spin polarization). 이것이 신호 증가의 근본 원인이다.

```
          Low Field (1.5T)              High Field (7T)

          ↑ ↓ ↑ ↓ ↑                    ↑ ↑ ↑ ↑ ↑
          ↓ ↑ ↓ ↑ ↓                    ↑ ↓ ↑ ↑ ↑
          ↑ ↓ ↓ ↑ ↓                    ↑ ↑ ↓ ↑ ↑
          ↓ ↑ ↑ ↓ ↑                    ↑ ↑ ↑ ↓ ↑

          약간의 net                    더 큰 net
          magnetization                 magnetization

          M₀ ∝ B₀                       → 더 큰 신호!
```

Boltzmann distribution에 따라, 평형 상태에서의 net magnetization (M₀)은 자기장 강도에 비례한다:

```
M₀ ∝ N × γ² × ℏ² × B₀ / (4kT)
```

---

## 2. SNR과 자기장 강도

### 2.1 이론적 SNR 증가

신호-대-잡음비(SNR)는 MRI 이미지 품질의 핵심 지표다. SNR과 자기장 강도의 관계는:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         SNR vs Field Strength                           │
│                                                                         │
│   이론적 관계:                                                           │
│                                                                         │
│       SNR ∝ B₀^α    where α ≈ 1.0 to 2.0                               │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   구성 요소별 분석:                                                       │
│                                                                         │
│   • Signal ∝ M₀ × ω₀ ∝ B₀ × B₀ = B₀²                                   │
│     (magnetization × detection frequency)                               │
│                                                                         │
│   • Noise ∝ √(R × bandwidth)                                           │
│     where R = coil resistance ∝ √ω₀ (skin effect)                      │
│                                                                         │
│   • 따라서: SNR ∝ B₀² / B₀^0.5 = B₀^1.5 (이론적 최대)                    │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   실제 측정치 (3T → 7T):                                                 │
│                                                                         │
│   • 전체 뇌 평균: SNR 증가 ~1.6-2.0x                                     │
│   • 피질 표면: ~2.0x                                                     │
│   • 피질하 구조: ~2.5x (T1 weighting 이점)                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 SNR을 활용하는 방법

SNR 증가는 세 가지 방식으로 활용할 수 있다:

```
                        SNR 증가 (~2x at 7T)
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
      ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
      │ 더 높은     │  │ 더 빠른     │  │ 더 낮은     │
      │ 해상도      │  │ 획득 속도   │  │ 잡음        │
      │             │  │             │  │             │
      │ 3mm → 0.8mm │  │ TR 감소     │  │ 동일 해상도 │
      │ 고해상도    │  │ 더 많은     │  │ 더 깨끗한   │
      │ 구조 분석   │  │ time points │  │ 이미지      │
      └─────────────┘  └─────────────┘  └─────────────┘
```

**7T에서 가장 흔한 선택**: 더 높은 해상도
- 3T: 3×3×3 mm = 27 mm³/voxel
- 7T: 1.5×1.5×1.5 mm = 3.4 mm³/voxel
- 7T High-res: 0.7×0.7×0.7 mm = 0.34 mm³/voxel (laminar fMRI)

### 2.3 Temporal SNR (tSNR)

fMRI에서는 단순 SNR보다 **temporal SNR (tSNR)**이 더 중요하다:

```
tSNR = mean(signal) / std(signal over time)
```

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     tSNR: 3T vs 7T                                      │
│                                                                         │
│   7T의 복잡한 상황:                                                      │
│                                                                         │
│   ✓ Thermal noise 감소 → tSNR ↑                                        │
│   ✗ Physiological noise 증가 → tSNR ↓                                  │
│     (cardiac, respiratory artifacts도 강해짐)                           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Brain Region        3T tSNR    7T tSNR    Winner                     │
│   ─────────────────────────────────────────────────────────────────     │
│   Cortex (surface)    ~50        ~45-55     Comparable                 │
│   Subcortical         ~35        ~50        7T significantly better    │
│   Cerebellum          ~30        ~45        7T significantly better    │
│   Brainstem           ~25        ~40        7T significantly better    │
│                                                                         │
│   → 피질하 구조에서 7T의 이점이 더 명확!                                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

**핵심 인사이트**: 고해상도 7T 획득에서 physiological noise가 더 dominant해지지만, 피질하 구조에서는 thermal noise 감소 효과가 더 크다.

---

## 3. Relaxation Times의 변화

### 3.1 T1 Relaxation (Longitudinal)

**T1**은 종축 자화(longitudinal magnetization)가 평형 상태로 회복되는 시간 상수다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     T1 vs Field Strength                                │
│                                                                         │
│   핵심: T1은 자기장 강도가 증가하면 길어진다 (T1 ∝ B₀^0.3-0.4)           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Tissue           1.5T        3T          7T                          │
│   ─────────────────────────────────────────────────────────────────     │
│   Gray Matter      900 ms      1200 ms     1900 ms                     │
│   White Matter     600 ms      850 ms      1100 ms                     │
│   CSF              4000 ms     4000 ms     4000 ms (거의 불변)          │
│   Blood            1400 ms     1650 ms     2100 ms                     │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   결과:                                                                  │
│                                                                         │
│   • GM/WM T1 차이가 커짐 → 더 좋은 T1 contrast!                         │
│   • 하지만 full T1 recovery에 더 긴 TR 필요                              │
│   • Partial saturation effects 고려 필요                                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

**물리적 원인**: T1 relaxation은 주로 분자 운동(tumbling)에 의해 일어난다. 높은 Larmor frequency에서는 대부분의 분자 운동이 "too slow"하여 효율적인 relaxation이 어려워진다.

### 3.2 T2 Relaxation (Transverse)

**T2**는 횡축 자화(transverse magnetization)가 감쇠하는 시간 상수다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     T2 vs Field Strength                                │
│                                                                         │
│   핵심: T2는 약간 감소하거나 유지됨 (조직에 따라 다름)                     │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Tissue           1.5T        3T          7T                          │
│   ─────────────────────────────────────────────────────────────────     │
│   Gray Matter      85 ms       80 ms       47 ms                       │
│   White Matter     75 ms       71 ms       47 ms                       │
│   CSF              2000 ms     2000 ms     2000 ms                     │
│                                                                         │
│   특히 주목: 7T에서 GM과 WM의 T2가 거의 같아짐!                           │
│   → T2-weighted imaging에서 GM/WM contrast 감소                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.3 T2* Relaxation (BOLD의 핵심!)

**T2***는 B₀ inhomogeneity를 포함한 유효 횡축 이완 시간이다. BOLD fMRI의 핵심 파라미터다.

```
                    1/T2* = 1/T2 + 1/T2'

                    where T2' = B₀ inhomogeneity 기여분
```

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     T2* vs Field Strength                               │
│                                                                         │
│   핵심: T2*는 자기장 강도가 증가하면 급격히 감소                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Tissue           1.5T        3T          7T                          │
│   ─────────────────────────────────────────────────────────────────     │
│   Gray Matter      ~50 ms      ~30 ms      ~20 ms                      │
│   White Matter     ~45 ms      ~25 ms      ~18 ms                      │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   실제적 의미:                                                           │
│                                                                         │
│   • 3T: Optimal TE ≈ 30 ms                                             │
│   • 7T: Optimal TE ≈ 20-25 ms (더 짧은 TE 필요!)                        │
│                                                                         │
│   • 신호가 더 빨리 decay → readout time 제약                             │
│   • 하지만 BOLD contrast ∝ ΔT2* 이므로...                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. BOLD Contrast의 생물물리학

### 4.1 BOLD 신호의 기원

BOLD (Blood Oxygenation Level Dependent) 신호는 탈산소화 헤모글로빈(deoxyhemoglobin)의 상자성(paramagnetic) 특성에 기인한다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     BOLD Signal Mechanism                               │
│                                                                         │
│   Neural Activity                                                       │
│        │                                                                │
│        ▼                                                                │
│   Increased Blood Flow (CBF ↑)                                         │
│        │                                                                │
│        ▼                                                                │
│   Oversupply of Oxygenated Blood                                       │
│        │                                                                │
│        ▼                                                                │
│   Decreased Deoxyhemoglobin Concentration                              │
│        │                                                                │
│        ▼                                                                │
│   Reduced Magnetic Susceptibility Difference                           │
│        │                                                                │
│        ▼                                                                │
│   Longer T2* → Increased Signal                                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2 혈관 크기와 BOLD Specificity

**7T의 가장 중요한 이점 중 하나**: 작은 혈관(microvessels)에서의 신호 기여가 증가한다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│              Vessel Size and BOLD Signal at Different Fields           │
│                                                                         │
│                                                                         │
│   3T:                              7T:                                  │
│                                                                         │
│   Large veins ████████████         Large veins ████                     │
│   (draining)  (dominant!)          (draining)  (reduced)               │
│                                                                         │
│   Capillaries ██                   Capillaries █████████                │
│   (near neurons)                   (near neurons) (enhanced!)          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   왜 이런 차이가 생기는가?                                                │
│                                                                         │
│   1. Intravascular Signal:                                             │
│      • T2 of blood ↓ at 7T                                             │
│      • Blood signal decays before echo → suppressed                    │
│      • 대정맥 내부 신호 자연 억제                                         │
│                                                                         │
│   2. Extravascular Signal:                                             │
│      • Small vessels: static dephasing regime                          │
│      • ΔR2* ∝ B₀ (linear)                                              │
│      • Large vessels: diffusion-dominated                              │
│      • ΔR2* ∝ B₀^0.5-1.0 (sublinear)                                   │
│                                                                         │
│   결론: 7T에서 small vessel (microvascular) 기여가 상대적으로 증가       │
│         → 신경 활동 위치에 더 가까운 신호!                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.3 Gradient Echo vs Spin Echo

BOLD specificity를 더 높이려면 시퀀스 선택도 중요하다:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                  GRE vs SE BOLD at 7T                                   │
│                                                                         │
│                     Gradient Echo (GRE)    Spin Echo (SE)              │
│   ─────────────────────────────────────────────────────────────────     │
│   Sensitivity       Higher               Lower                         │
│   Specificity       Lower                Higher                         │
│   Large vessel bias Yes                  Reduced                        │
│   SNR               Higher               Lower                          │
│   Typical TE        20-25 ms             40-60 ms                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   SE가 large vessel bias를 줄이는 이유:                                  │
│                                                                         │
│   • 180° refocusing pulse가 static dephasing을 되돌림                   │
│   • Large vessels: static regime → SE로 refocus됨                      │
│   • Small vessels: diffusion regime → refocus 안 됨                    │
│   • 따라서 SE는 microvascular signal만 남김                              │
│                                                                         │
│   7T에서 GRE도 3T SE보다 더 specific할 수 있다!                          │
│   (intravascular signal 자연 억제 덕분)                                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.4 BOLD CNR (Contrast-to-Noise Ratio)

fMRI 민감도의 핵심 지표인 BOLD CNR:

```
BOLD CNR = ΔS / noise = (BOLD signal change) / (temporal noise)
```

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     BOLD CNR: 3T vs 7T                                  │
│                                                                         │
│   3T → 7T 이론적 예측:                                                   │
│                                                                         │
│   • ΔR2* ∝ B₀ → BOLD signal ∝ B₀                                       │
│   • SNR ∝ B₀^1.5                                                       │
│   • BOLD CNR ∝ B₀^1.0 to B₀^1.5                                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   실제 측정 (visual cortex activation):                                 │
│                                                                         │
│   Field     BOLD %      CNR       Relative                             │
│   ─────────────────────────────────────────────────────────────────     │
│   3T        2-3%        ~15       1.0x (baseline)                      │
│   7T        4-6%        ~25-35    ~2.0x                                │
│                                                                         │
│   → 7T에서 약 2배의 BOLD CNR!                                            │
│                                                                         │
│   이것이 submillimeter fMRI를 가능하게 하는 핵심                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. 7T에서의 실제 수치들

### 5.1 Acquisition Parameters 비교

```
┌─────────────────────────────────────────────────────────────────────────┐
│                Typical Acquisition Parameters                           │
│                                                                         │
│   Parameter              3T (HCP)         7T (HCP)        7T (High-res)│
│   ─────────────────────────────────────────────────────────────────     │
│   Resolution             2.0 mm iso       1.6 mm iso      0.7-0.8 mm   │
│   TR                     0.72 s           1.0 s           2.0-3.0 s    │
│   TE                     33 ms            22 ms           20-25 ms     │
│   Flip Angle             52°              45°             varies       │
│   Multiband Factor       8                5               2-3          │
│   GRAPPA                 -                2               2-3          │
│   Slices                 72               85              ~36 (partial)│
│   Coverage               Whole brain      Whole brain     Partial      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Contrast 특성 요약

```
┌─────────────────────────────────────────────────────────────────────────┐
│                 Summary: 7T vs 3T                                       │
│                                                                         │
│   Advantage at 7T:                                                      │
│   ───────────────                                                       │
│   ✓ SNR: ~1.6-2.0x higher                                              │
│   ✓ BOLD CNR: ~2x higher                                               │
│   ✓ Spatial specificity: better (less draining vein bias)             │
│   ✓ Subcortical imaging: significantly better tSNR                     │
│   ✓ T1 contrast: improved GM/WM differentiation                        │
│   ✓ SWI/QSM: enhanced susceptibility contrast                          │
│                                                                         │
│   Challenges at 7T:                                                     │
│   ─────────────────                                                     │
│   ✗ T2* shortening: faster signal decay                                │
│   ✗ B₀ inhomogeneity: severe distortion                                │
│   ✗ B₁⁺ inhomogeneity: signal/contrast variations                      │
│   ✗ SAR limits: restricted RF power                                    │
│   ✗ Physiological noise: more prominent at high SNR                    │
│                                                                         │
│   Trade-off Examples:                                                   │
│   ───────────────────                                                   │
│   • High-res (0.7mm) + Whole brain → Very long TR or SMS              │
│   • High-res (0.7mm) + Fast TR → Partial brain coverage               │
│   • Whole brain + Fast TR → Lower resolution                          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Summary

### 핵심 물리학 원리

| Principle | 3T | 7T | 영향 |
|-----------|----|----|------|
| **Larmor Freq** | 128 MHz | 298 MHz | RF wavelength ≈ brain size |
| **SNR** | 1.0x | ~1.6-2.0x | Higher resolution possible |
| **T1** | Shorter | Longer | Better T1 contrast, longer TR needed |
| **T2** | ~80 ms | ~47 ms | Similar GM/WM contrast |
| **T2*** | ~30 ms | ~20 ms | Shorter TE needed, faster decay |
| **BOLD %** | 2-3% | 4-6% | ~2x functional sensitivity |
| **Vessel specificity** | Large veins dominant | Microvasculature enhanced | Better spatial accuracy |

### 실용적 시사점

1. **해상도 선택**: SNR 증가를 해상도 향상에 투자 → submillimeter imaging 가능
2. **TE 최적화**: T2* 감소에 맞춰 더 짧은 TE 사용 (~20-25 ms)
3. **TR 고려**: T1 증가로 full recovery에 더 긴 TR 필요, 또는 multiband 활용
4. **BOLD 해석**: 7T에서 BOLD 신호는 neural activity 위치에 더 가깝다

### Take-Home Messages

```
┌─────────────────────────────────────────────────────────────────────────┐
│                                                                         │
│   1. 7T는 단순히 "3T의 2배"가 아니다                                     │
│      → 질적으로 다른 imaging이 가능해진다 (layers, columns)             │
│                                                                         │
│   2. SNR 증가의 핵심은 microvascular specificity 향상                    │
│      → "True neural locus"에 더 가까운 신호                             │
│                                                                         │
│   3. Relaxation time 변화는 acquisition 전략을 바꾼다                    │
│      → 3T 프로토콜을 그대로 사용하면 최적이 아님                         │
│                                                                         │
│   4. 물리학적 이점과 기술적 도전은 함께 온다                              │
│      → Part 3에서 도전 과제와 해결책 다룸                                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 참고문헌

1. Ugurbil, K. (2013). Pushing spatial and temporal resolution for functional and diffusion MRI in the Human Connectome Project. *NeuroImage*, 80, 80-104.

2. Uludag, K., & Blinder, P. (2018). Linking brain vascular physiology to hemodynamic response in ultra-high field MRI. *NeuroImage*, 168, 279-295.

3. Norris, D. G. (2003). High field human imaging. *Journal of Magnetic Resonance Imaging*, 18(5), 519-529.

4. [MRI Questions - Field strength effects on T1 & T2](https://mriquestions.com/bo-effect-on-t1--t2.html)

5. van der Zwaag, W., et al. (2016). fMRI at 1.5, 3 and 7T: Characterising BOLD signal changes. *NeuroImage*, 47(4), 1425-1434.

---

**다음 문서**: [02-discoveries.md](02-discoveries.md) - 7T에서 가능해진 새로운 과학적 발견들
