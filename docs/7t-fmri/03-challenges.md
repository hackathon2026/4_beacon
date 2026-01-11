# Part 3: 7T의 기술적 도전과 해결책

> **Trade-offs: 더 강한 자기장의 대가는?**
>
> 이 문서는 7T fMRI의 기술적 도전들과 그 해결책을 다룬다. B₀/B₁ inhomogeneity, susceptibility artifacts, SAR 제한, 그리고 partial brain coverage 문제를 포괄적으로 설명한다.

---

## 목차

1. [B₀ Inhomogeneity (정적 자기장 불균일)](#1-b₀-inhomogeneity-정적-자기장-불균일)
2. [B₁⁺ Inhomogeneity (RF 송신 필드 불균일)](#2-b₁-inhomogeneity-rf-송신-필드-불균일)
3. [Susceptibility Artifacts](#3-susceptibility-artifacts)
4. [SAR (Specific Absorption Rate) 제한](#4-sar-specific-absorption-rate-제한)
5. [Partial Brain Coverage 문제](#5-partial-brain-coverage-문제)
6. [Motion Sensitivity](#6-motion-sensitivity)
7. [Summary: 문제와 해결책 매핑](#7-summary-문제와-해결책-매핑)

---

## 1. B₀ Inhomogeneity (정적 자기장 불균일)

### 1.1 원인

**B₀ inhomogeneity**는 주 자기장의 공간적 불균일성을 의미한다. 7T에서 이 문제가 심해지는 이유:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    B₀ Inhomogeneity의 원인                              │
│                                                                         │
│   1. 조직-공기 경계면 (Tissue-Air Interface)                            │
│      ─────────────────────────────────────                              │
│                                                                         │
│      자화율(Susceptibility) 차이:                                        │
│      • 공기: χ ≈ 0 ppm                                                  │
│      • 조직: χ ≈ -9 ppm                                                 │
│      • 차이(Δχ)가 local B₀ 변화 유발                                    │
│                                                                         │
│      ΔB₀ ∝ Δχ × B₀                                                     │
│                                                                         │
│      → 7T에서는 3T 대비 ~2.3배 더 큰 ΔB₀!                               │
│                                                                         │
│   2. 주요 영향 영역:                                                     │
│                                                                         │
│      ┌────────────────────────────────────────────┐                    │
│      │                BRAIN                       │                    │
│      │                                            │                    │
│      │     Prefrontal ─────────────── Frontal    │                    │
│      │     (sinuses)                  sinus      │                    │
│      │         ▼                        ▼        │                    │
│      │     ███████                  ████████     │ ← Signal loss      │
│      │                                            │                    │
│      │  Orbitofrontal ─────────────── Temporal   │                    │
│      │  (ethmoid sinus)              (ear canal) │                    │
│      │         ▼                        ▼        │                    │
│      │     ████████                 ████████     │ ← Distortion       │
│      │                                            │                    │
│      └────────────────────────────────────────────┘                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 결과: Geometric Distortion

EPI (Echo Planar Imaging) 시퀀스에서 B₀ inhomogeneity의 가장 눈에 띄는 결과는 **geometric distortion**이다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Geometric Distortion in EPI                          │
│                                                                         │
│   물리적 원리:                                                           │
│   ────────────                                                          │
│   EPI에서 phase-encoding 방향의 bandwidth가 매우 낮음                    │
│   → ΔB₀가 pixel shift로 변환                                            │
│                                                                         │
│   Pixel shift = ΔB₀ × TE × bandwidth_per_pixel                         │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   실제 수치 (7T EPI):                                                   │
│                                                                         │
│   • ΔB₀ = 200 Hz (typical in frontal regions)                          │
│   • Phase-encode bandwidth = 20 Hz/pixel                               │
│   • Distortion = 200/20 = 10 pixels = 15-20 mm!                        │
│                                                                         │
│   3T에서는:                                                             │
│   • ΔB₀ ≈ 85 Hz                                                        │
│   • Distortion ≈ 4-5 pixels                                            │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   시각적 예시:                                                           │
│                                                                         │
│   Anatomical (T1w):         EPI (Distorted):                           │
│   ┌───────────────┐         ┌───────────────┐                          │
│   │    ┌─────┐    │         │    ┌─────┐    │                          │
│   │   /       \   │         │   /        \  │                          │
│   │  │  Brain  │  │         │  │  Brain   │ │ ← stretched             │
│   │  │         │  │         │  │          │ │                          │
│   │   \       /   │         │  │\        / │ │                          │
│   │    └─────┘    │         │   └────────┘  │ ← compressed            │
│   │   Frontal     │         │   Frontal    ↓│                          │
│   └───────────────┘         └───────────────┘                          │
│                                   Shift direction                       │
│                                   (phase-encode)                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.3 해결책

#### 1.3.1 B₀ Fieldmap Acquisition

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    B₀ Fieldmap Correction                               │
│                                                                         │
│   원리:                                                                  │
│   ─────                                                                 │
│   두 개의 다른 TE에서 gradient echo 획득                                 │
│   → phase 차이로부터 ΔB₀ 계산                                            │
│                                                                         │
│   ΔB₀(x,y,z) = Δφ(x,y,z) / (2π × ΔTE)                                  │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Acquisition:                                                          │
│                                                                         │
│   • Dual-echo GRE: TE1 = 4.92 ms, TE2 = 7.38 ms                       │
│   • 또는: Separate magnitude + phasediff images                        │
│   • 해상도: EPI와 유사하게 (coregistration 용이)                         │
│                                                                         │
│   Correction:                                                           │
│                                                                         │
│   • Pixel-wise unwarping based on ΔB₀ map                              │
│   • FSL FUGUE, SPM FieldMap toolbox                                    │
│                                                                         │
│   Limitations:                                                          │
│                                                                         │
│   • Static correction only (시간에 따른 변화 무시)                       │
│   • Requires additional scan time                                       │
│   • Phase unwrapping 어려움 (심한 inhomogeneity에서)                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

#### 1.3.2 TOPUP (Reverse Phase-Encoding)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    TOPUP Correction                                     │
│                                                                         │
│   원리:                                                                  │
│   ─────                                                                 │
│   반대 phase-encoding 방향의 이미지 쌍 획득                              │
│   → 동일한 distortion이 반대 방향으로 나타남                             │
│   → 두 이미지를 이용해 undistorted 이미지 복원                           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Blip-up / Blip-down 예시:                                             │
│                                                                         │
│   AP (Anterior→Posterior):      PA (Posterior→Anterior):               │
│   ┌───────────────┐              ┌───────────────┐                     │
│   │    ┌─────┐    │              │    ┌─────┐    │                     │
│   │   ↓      ↓    │              │   ↑      ↑    │                     │
│   │  Stretched    │              │  Compressed   │                     │
│   │   frontal     │              │   frontal     │                     │
│   │               │              │               │                     │
│   │  Compressed   │              │  Stretched    │                     │
│   │   occipital   │              │   occipital   │                     │
│   └───────────────┘              └───────────────┘                     │
│                                                                         │
│   TOPUP output (corrected):                                            │
│   ┌───────────────┐                                                    │
│   │    ┌─────┐    │                                                    │
│   │   /       \   │                                                    │
│   │  │ Normal  │  │  ← Undistorted                                     │
│   │  │ anatomy │  │                                                    │
│   │   \       /   │                                                    │
│   │    └─────┘    │                                                    │
│   └───────────────┘                                                    │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Advantages over Fieldmap:                                            │
│                                                                         │
│   ✓ No phase unwrapping issues                                         │
│   ✓ More robust in severe inhomogeneity regions                        │
│   ✓ Can capture dynamic changes (if acquired interleaved)             │
│                                                                         │
│   Requirements:                                                         │
│                                                                         │
│   • blip-up/blip-down EPI pair (few volumes each)                     │
│   • Same resolution/geometry as main fMRI                              │
│   • FSL TOPUP tool                                                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

#### 1.3.3 Parallel Imaging

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Parallel Imaging for Distortion Reduction           │
│                                                                         │
│   원리:                                                                  │
│   ─────                                                                 │
│   여러 코일의 sensitivity 정보를 이용해 k-space undersampling           │
│   → Phase-encoding 방향의 effective bandwidth 증가                      │
│   → Distortion 감소                                                     │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   GRAPPA (GeneRalized Autocalibrating Partial Parallel Acquisition):   │
│                                                                         │
│   Full k-space:        Undersampled (R=2):    Reconstructed:           │
│   ────────────         ────────────────       ────────────              │
│   ▓▓▓▓▓▓▓▓▓▓           ▓ ▓ ▓ ▓ ▓             ▓▓▓▓▓▓▓▓▓▓              │
│   ▓▓▓▓▓▓▓▓▓▓     →     ▓ ▓ ▓ ▓ ▓      →      ▓▓▓▓▓▓▓▓▓▓              │
│   ▓▓▓▓▓▓▓▓▓▓           ▓ ▓ ▓ ▓ ▓             ▓▓▓▓▓▓▓▓▓▓              │
│   ▓▓▓▓▓▓▓▓▓▓           ▓ ▓ ▓ ▓ ▓             ▓▓▓▓▓▓▓▓▓▓              │
│                        Skip every                                      │
│                        other line                                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Distortion reduction:                                                │
│                                                                         │
│   • R=2: Distortion reduced by ~50%                                    │
│   • R=3: Distortion reduced by ~67%                                    │
│   • R=4: Distortion reduced by ~75%                                    │
│                                                                         │
│   Trade-off:                                                           │
│                                                                         │
│   • SNR loss: SNR ∝ 1/√R (approximately)                               │
│   • R=2: ~30% SNR loss                                                 │
│   • R=4: ~50% SNR loss                                                 │
│                                                                         │
│   7T advantage: Higher baseline SNR allows higher R factors!           │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

#### 1.3.4 Higher-Order Shimming

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Advanced Shimming                                    │
│                                                                         │
│   Standard shimming (1st order):                                       │
│   • Linear gradients (X, Y, Z)                                         │
│   • Corrects linear field variations                                   │
│                                                                         │
│   Higher-order shimming (2nd, 3rd order):                              │
│   • Quadratic, cubic field corrections                                 │
│   • Better compensation near air-tissue interfaces                     │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Dynamic Shimming:                                                    │
│                                                                         │
│   • Update shim settings per slice                                     │
│   • Optimal local shimming                                             │
│   • Especially useful for 7T                                           │
│                                                                         │
│   Limitation:                                                          │
│   • Cannot fully correct near extreme interfaces                       │
│   • Orbitofrontal, temporal poles remain challenging                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. B₁⁺ Inhomogeneity (RF 송신 필드 불균일)

### 2.1 원인

**B₁⁺ inhomogeneity**는 RF 송신 자기장의 공간적 불균일성이다. 7T에서 특히 심각한 이유:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    B₁⁺ Inhomogeneity의 원인                             │
│                                                                         │
│   핵심 물리:                                                             │
│   ──────────                                                            │
│   RF wavelength at 7T ≈ 11 cm (in tissue)                              │
│   Human brain size ≈ 15-20 cm                                          │
│                                                                         │
│   → 뇌가 RF 파장보다 큼!                                                 │
│   → Standing waves, interference patterns 발생                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   3T vs 7T 비교:                                                        │
│                                                                         │
│   3T (λ ≈ 26 cm):              7T (λ ≈ 11 cm):                         │
│                                                                         │
│   ┌───────────────┐            ┌───────────────┐                       │
│   │               │            │   ░░░███░░░   │                       │
│   │    Uniform    │            │  ░░░█████░░░  │                       │
│   │      B₁⁺      │            │ ░░░███████░░░ │ ← Center bright       │
│   │               │            │  ░░░█████░░░  │   Edges dark          │
│   │               │            │   ░░░███░░░   │                       │
│   └───────────────┘            └───────────────┘                       │
│                                                                         │
│   Constructive interference at center                                  │
│   Destructive interference at periphery                                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 결과

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    B₁⁺ Inhomogeneity의 결과                             │
│                                                                         │
│   1. Flip Angle Variation                                              │
│      ─────────────────────                                              │
│      • Nominal 90° → actual 60°-120° across brain                      │
│      • Ernst angle optimization fails locally                          │
│      • Signal intensity varies spatially                               │
│                                                                         │
│   2. Contrast Variation                                                │
│      ────────────────────                                               │
│      • T1-weighted images: variable GM/WM contrast                     │
│      • BOLD contrast affected                                          │
│      • Quantitative imaging compromised                                │
│                                                                         │
│   3. Regional Signal Loss                                              │
│      ─────────────────────                                              │
│      • Temporal lobes often affected                                   │
│      • Cerebellum signal variations                                    │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   실제 B₁⁺ map 예시:                                                     │
│                                                                         │
│   Expected (uniform):        Actual (7T):                              │
│   ┌───────────────┐          ┌───────────────┐                         │
│   │ 100 100 100   │          │  60  80  60   │                         │
│   │ 100 100 100   │    →     │  80 120  80   │  (% of nominal)        │
│   │ 100 100 100   │          │  60  80  60   │                         │
│   └───────────────┘          └───────────────┘                         │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.3 해결책

#### 2.3.1 Parallel Transmit (pTx)

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Parallel Transmit (pTx)                              │
│                                                                         │
│   원리:                                                                  │
│   ─────                                                                 │
│   여러 개의 독립적인 RF 송신 채널 사용                                    │
│   각 채널의 amplitude와 phase를 조절하여 균일한 B₁⁺ 달성                 │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Single-channel:              Multi-channel pTx:                      │
│                                                                         │
│   ┌───────────────┐            ┌───────────────┐                       │
│   │    ┌───┐      │            │ ┌─┐ ┌─┐ ┌─┐  │                       │
│   │    │ TX│      │      →     │ │1│ │2│ │3│  │  8 channels           │
│   │    └───┘      │            │ └─┘ └─┘ └─┘  │  (or more)            │
│   │               │            │ ┌─┐ ┌─┐ ┌─┐  │                       │
│   │  Interference │            │ │4│ │5│ │6│  │                       │
│   │  pattern      │            │ └─┘ └─┘ └─┘  │                       │
│   └───────────────┘            └───────────────┘                       │
│                                                                         │
│   HCP 7T: "Plug-and-play" pTx                                          │
│   • Pre-calibrated pTx settings                                        │
│   • ~20% more uniform B₁⁺                                              │
│   • Improved whole-brain BOLD sensitivity                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

#### 2.3.2 Dielectric Pads

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Dielectric Pads                                      │
│                                                                         │
│   원리:                                                                  │
│   ─────                                                                 │
│   High permittivity material을 머리 주변에 배치                          │
│   Local RF field distribution 변경                                      │
│   Passive B₁⁺ shimming                                                 │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   적용:                                                                  │
│                                                                         │
│   • CaTiO3 gel pads (ε_r ≈ 100-300)                                   │
│   • 귀 근처, 측두엽 위에 배치                                            │
│   • 간단하고 저렴한 해결책                                               │
│                                                                         │
│   효과:                                                                  │
│   • Temporal lobe signal 20-30% 개선                                   │
│   • Cerebellum signal 개선                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

#### 2.3.3 Adiabatic Pulses

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Adiabatic Pulses                                     │
│                                                                         │
│   원리:                                                                  │
│   ─────                                                                 │
│   B₁⁺ amplitude에 insensitive한 RF pulse 설계                           │
│   Frequency/phase sweep으로 uniform flip angle 달성                     │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   예시: Adiabatic Full Passage (AFP)                                   │
│                                                                         │
│   일반 pulse:                  Adiabatic pulse:                        │
│   • 특정 B₁⁺에서만 90°         • 넓은 B₁⁺ 범위에서 180°                │
│   • B₁⁺ 변화 → flip angle 변화 • B₁⁺ 변화에 둔감                       │
│                                                                         │
│   적용:                                                                  │
│   • Inversion pulses (VASO, ASL)                                       │
│   • Saturation pulses                                                  │
│   • 일부 excitation applications                                       │
│                                                                         │
│   Trade-off:                                                           │
│   • 더 긴 pulse duration                                               │
│   • 더 높은 SAR                                                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Susceptibility Artifacts

### 3.1 Signal Dropout

B₀ inhomogeneity가 너무 심한 영역에서는 distortion을 넘어 **signal dropout**이 발생한다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Signal Dropout Mechanism                             │
│                                                                         │
│   원리:                                                                  │
│   ─────                                                                 │
│   Voxel 내 field gradient가 너무 크면:                                   │
│   • Intravoxel dephasing 발생                                          │
│   • Signal이 완전히 사라짐                                               │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   영향받는 영역:                                                         │
│                                                                         │
│   1. Orbitofrontal Cortex                                              │
│      • Ethmoid sinus 바로 위                                            │
│      • Reward, decision-making 연구에 critical                         │
│                                                                         │
│   2. Inferior Temporal Lobe                                            │
│      • Ear canals, petrous bone 근처                                   │
│      • Face processing, object recognition에 중요                      │
│                                                                         │
│   3. Brainstem (일부)                                                   │
│      • Sphenoid sinus 근처                                             │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   3T vs 7T:                                                            │
│                                                                         │
│   3T:                          7T:                                     │
│   ┌───────────────┐            ┌───────────────┐                       │
│   │               │            │               │                       │
│   │   ██          │            │   ████        │                       │
│   │   ██          │            │   ████        │ ← Larger dropout      │
│   │   (small)     │            │   (extended)  │    regions            │
│   │               │            │               │                       │
│   └───────────────┘            └───────────────┘                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.2 해결책

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Signal Dropout 완화 전략                             │
│                                                                         │
│   1. Optimized TE                                                      │
│      ─────────────                                                      │
│      • 짧은 TE: 덜 dephasing                                            │
│      • 7T: TE ≈ 20-22 ms (vs 3T: 30 ms)                                │
│      • Trade-off: BOLD contrast도 감소                                  │
│                                                                         │
│   2. z-shimming                                                        │
│      ──────────                                                         │
│      • 추가 gradient moment 적용                                        │
│      • Through-plane dephasing 보상                                    │
│      • Multiple echoes with different z-shims                          │
│                                                                         │
│   3. Thin Slices                                                       │
│      ───────────                                                        │
│      • Through-plane gradient가 큰 영역에서                             │
│      • 더 얇은 slice → less intravoxel dephasing                       │
│      • 7T 고해상도의 자연스러운 이점                                     │
│                                                                         │
│   4. Optimized Slice Orientation                                       │
│      ──────────────────────────                                         │
│      • Tilted slice prescription                                       │
│      • Reduce through-plane gradients locally                          │
│                                                                         │
│   5. Multi-echo Acquisition                                            │
│      ──────────────────────                                             │
│      • Multiple TEs 획득                                                │
│      • Optimal TE combination per voxel                                │
│      • ME-EPI increasingly popular at 7T                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. SAR (Specific Absorption Rate) 제한

### 4.1 SAR이란?

**SAR**은 RF 에너지가 인체 조직에 흡수되어 열로 변환되는 비율이다.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    SAR: Specific Absorption Rate                        │
│                                                                         │
│   정의:                                                                  │
│   ─────                                                                 │
│   SAR = RF power absorbed per unit mass (W/kg)                         │
│                                                                         │
│   SAR ∝ σ × E² ∝ B₀² × (flip angle)² / TR                             │
│                                                                         │
│   여기서 σ = tissue conductivity, E = electric field                   │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Field strength dependence:                                           │
│                                                                         │
│   • SAR ∝ B₀² (approximately)                                          │
│   • 7T SAR ≈ 5.4× that of 3T (for same sequence!)                      │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Safety limits (FDA/IEC):                                             │
│                                                                         │
│   • Whole-body: 4 W/kg (averaged over 6 minutes)                       │
│   • Head: 3.2 W/kg (averaged over 10g tissue)                          │
│   • Local maximum: 10 W/kg (first-level controlled mode)              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2 7T에서의 SAR 영향

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    SAR Constraints at 7T                                │
│                                                                         │
│   실제적 제약:                                                           │
│   ──────────                                                            │
│                                                                         │
│   1. Flip Angle Reduction                                              │
│      • 3T: typical 90° excitation                                      │
│      • 7T: often 45-60° to stay under SAR limits                       │
│      • Signal intensity reduced (sin relationship)                     │
│                                                                         │
│   2. Longer TR                                                         │
│      • SAR ∝ 1/TR                                                      │
│      • 빠른 imaging에 제약                                              │
│      • Multiband의 MB factor 제한                                       │
│                                                                         │
│   3. Sequence Restrictions                                             │
│      • Spin Echo (180° pulse): 특히 SAR intensive                      │
│      • TSE/FSE sequences: 많은 refocusing pulses                       │
│      • Some sequences impractical at 7T                                │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   HCP 7T의 trade-off 예시:                                              │
│                                                                         │
│   3T HCP:                      7T HCP:                                 │
│   • MB factor 8                • MB factor 5                           │
│   • TR 0.72s                   • TR 1.0s                               │
│   • Flip angle 52°             • Flip angle 45°                        │
│                                                                         │
│   → SAR 제한이 acquisition design에 직접 영향                            │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.3 SAR 관리 전략

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    SAR Management Strategies                            │
│                                                                         │
│   1. VERSE (Variable-Rate Selective Excitation)                        │
│      • RF pulse waveform optimization                                  │
│      • Lower peak power, same flip angle                               │
│      • 20-40% SAR reduction possible                                   │
│                                                                         │
│   2. Parallel Transmit (pTx)                                           │
│      • Distribute RF power across channels                             │
│      • Local SAR hotspots reduced                                      │
│      • More headroom for sequences                                     │
│                                                                         │
│   3. Power-Independent of Number of Slices (PINS)                      │
│      • For Multiband/SMS                                               │
│      • SAR independent of MB factor                                    │
│      • Enables higher acceleration                                     │
│                                                                         │
│   4. Sequence Design                                                   │
│      • Prefer GRE over SE when possible                                │
│      • Use lower flip angles                                           │
│      • Optimize TR/duty cycle                                          │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Partial Brain Coverage 문제

### 5.1 왜 Partial Coverage가 발생하는가?

7T의 고해상도 imaging에서 **whole-brain coverage**를 유지하기 어려운 이유:

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Partial Brain Coverage: 원인                         │
│                                                                         │
│   Trade-off Triangle:                                                  │
│                                                                         │
│                     Resolution                                          │
│                        ▲                                               │
│                       /\                                               │
│                      /  \                                              │
│                     /    \                                             │
│                    /      \                                            │
│                   /   ★    \    ★ = "Pick two"                        │
│                  /          \                                          │
│                 /            \                                         │
│                /______________\                                        │
│            Coverage ──────── Speed (TR)                                │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   구체적 계산 예시:                                                      │
│                                                                         │
│   고해상도 (0.8mm iso) whole-brain:                                     │
│   • Slices needed: ~180 slices                                         │
│   • Single slice time: ~50ms                                           │
│   • Total: 180 × 50ms = 9 seconds/volume!                              │
│   • → fMRI로 사용 불가 (너무 느림)                                       │
│                                                                         │
│   해결책 옵션:                                                           │
│                                                                         │
│   A. Partial coverage (Forrest Gump 7T 선택)                           │
│      • ~36 slices만 획득                                                │
│      • TR = 2s 유지                                                    │
│      • 관심 영역만 cover                                                │
│                                                                         │
│   B. Lower resolution (HCP 7T 선택)                                    │
│      • 1.6mm (vs 0.8mm)                                                │
│      • Whole brain 가능                                                │
│      • But lose fine details                                           │
│                                                                         │
│   C. Heavy acceleration (current state-of-art)                         │
│      • SMS factor 5-8                                                  │
│      • GRAPPA R=2-3                                                    │
│      • SNR와 SAR trade-off                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.2 Forrest Gump 7T 사례 분석

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Forrest Gump 7T: Partial Coverage                    │
│                                                                         │
│   Acquisition parameters:                                              │
│   ────────────────────────                                              │
│   • Resolution: 1.4 mm isotropic                                       │
│   • Slices: ~36                                                        │
│   • TR: 2.0 s                                                          │
│   • Coverage: Auditory/temporal focus                                  │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Coverage Map:                                                        │
│                                                                         │
│   Sagittal view:                  Covered regions:                     │
│   ┌───────────────┐               ┌────────────────────────┐           │
│   │   █████████   │               │ ✓ Superior temporal    │           │
│   │  ███████████  │               │ ✓ Auditory cortex      │           │
│   │ █████████████ │  ← covered    │ ✓ Insula               │           │
│   │ █████████████ │               │ ✓ Parts of frontal     │           │
│   │  ░░░░░░░░░░░  │  ← NOT        │ ✓ Parts of parietal    │           │
│   │   ░░░░░░░░░   │    covered    │                        │           │
│   │    ░░░░░░░    │               │ ✗ Dorsal prefrontal    │           │
│   └───────────────┘               │ ✗ Motor cortex         │           │
│                                   │ ✗ Posterior parietal   │           │
│                                   │ ✗ Occipital (partial)  │           │
│                                   │ ✗ Cerebellum (partial) │           │
│                                   └────────────────────────┘           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   연구 목적과의 정합성:                                                  │
│                                                                         │
│   • Audio movie → auditory cortex가 핵심                               │
│   • 언어 처리 → temporal lobe covered                                  │
│   • BUT: Top-down attention networks 분석 제한                         │
│   • BUT: Default mode network 일부만 가능                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.3 Partial Coverage 해결 전략

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Partial Coverage 해결 전략                           │
│                                                                         │
│   A. Acquisition-Level Solutions                                       │
│   ──────────────────────────────                                        │
│                                                                         │
│   1. Multiband/SMS (Simultaneous Multi-Slice)                          │
│      • 여러 slice를 동시에 획득                                          │
│      • Factor 5-8 acceleration                                         │
│      • SNR loss: ~√MB                                                  │
│      • 7T: MB=5가 practical maximum (SAR)                              │
│                                                                         │
│   2. 3D-EPI (vs 2D-EPI)                                                │
│      • Slab excitation → whole brain coverage                          │
│      • Better SNR efficiency                                           │
│      • But: different PSF, motion sensitivity                          │
│                                                                         │
│   3. Partial Fourier + GRAPPA                                          │
│      • k-space undersampling                                           │
│      • 시간 단축                                                        │
│      • SNR와 artifact trade-off                                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   B. Analysis-Level Solutions (기존 데이터용)                            │
│   ──────────────────────────────────────────                            │
│                                                                         │
│   1. ROI-Based Analysis Only                                           │
│      • Covered region만 분석                                            │
│      • Whole-brain 결론 자제                                            │
│                                                                         │
│   2. Study-Specific Template                                           │
│      • Covered region만 포함하는 template                               │
│      • 표준 MNI space의 subset                                         │
│                                                                         │
│   3. Masked Registration                                               │
│      • Coverage mask 적용한 registration                               │
│      • Missing region은 NaN                                            │
│                                                                         │
│   4. Multi-Session Coverage Union                                      │
│      • 다른 session에서 다른 slab                                       │
│      • 합쳐서 전체 coverage                                             │
│      • (studyforrest에서 시도됨)                                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   C. 3T Extension (studyforrest 사례)                                  │
│   ────────────────────────────────                                      │
│                                                                         │
│   Forrest Gump 프로젝트의 해결책:                                        │
│   • 동일 피험자, 동일 자극으로 3T whole-brain 추가 획득                  │
│   • 7T: 고해상도 auditory cortex                                       │
│   • 3T: whole-brain coverage                                           │
│   • 상호 보완적 분석 가능                                                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Motion Sensitivity

### 6.1 고해상도에서 Motion이 더 문제인 이유

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Motion at High Resolution                            │
│                                                                         │
│   문제:                                                                  │
│   ─────                                                                 │
│   • 0.8mm voxel에서 1mm 움직임 = 1.25 voxels shift                     │
│   • 3mm voxel에서 1mm 움직임 = 0.33 voxels shift                       │
│   • → 같은 움직임이 더 큰 artifact                                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   추가 문제:                                                             │
│                                                                         │
│   1. B₀ field changes with motion                                      │
│      • 머리 위치 바뀌면 shimming 틀어짐                                  │
│      • Dynamic distortion changes                                      │
│                                                                         │
│   2. Spin history effects                                              │
│      • 움직이면 이전 RF pulse 영향 변화                                  │
│      • Signal intensity fluctuations                                   │
│                                                                         │
│   3. Longer readout at high-res                                        │
│      • 더 긴 acquisition window                                        │
│      • Motion during readout → blurring                                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 6.2 해결책

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Motion Correction at 7T                              │
│                                                                         │
│   1. Prospective Motion Correction                                     │
│      ────────────────────────────                                       │
│      • Real-time tracking (camera, navigators)                         │
│      • Update slice prescription on-the-fly                            │
│      • Best for severe movers                                          │
│                                                                         │
│   2. Improved Retrospective Correction                                 │
│      ─────────────────────────────────                                  │
│      • Volume-to-volume registration (standard)                        │
│      • Slice-to-volume correction (better for 7T)                      │
│      • BBR-based realignment (boundary-based)                          │
│                                                                         │
│   3. Dynamic Distortion Correction                                     │
│      ────────────────────────────────                                   │
│      • Field changes with motion 고려                                   │
│      • Per-volume fieldmap estimation                                  │
│      • 또는 reverse-PE 매 N volumes                                     │
│                                                                         │
│   4. FD (Framewise Displacement) Threshold                             │
│      ─────────────────────────────────                                  │
│      • 3T: FD > 0.5mm → scrub                                          │
│      • 7T high-res: FD > 0.2-0.3mm 권장                                │
│      • 더 엄격한 QC 필요                                                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 7. Summary: 문제와 해결책 매핑

### 종합 정리표

| Challenge | Cause | Severity at 7T | Primary Solution | Secondary Solutions |
|-----------|-------|----------------|------------------|---------------------|
| **B₀ Inhomogeneity** | Susceptibility differences | Severe (∝ B₀) | TOPUP/Fieldmap | Parallel imaging, shimming |
| **Geometric Distortion** | B₀ inhomogeneity in EPI | Severe (up to 20mm) | TOPUP | GRAPPA R=3-4 |
| **Signal Dropout** | Extreme B₀ gradients | Moderate-Severe | Short TE, z-shimming | Multi-echo, thin slices |
| **B₁⁺ Inhomogeneity** | RF wavelength ~ brain | Severe | pTx, Dielectric pads | Adiabatic pulses |
| **SAR Limits** | RF power ∝ B₀² | Severe | Lower flip angles | pTx, VERSE |
| **Partial Coverage** | Resolution-speed trade-off | Common at high-res | SMS/Multiband | 3D-EPI, 3T complement |
| **Motion Sensitivity** | Small voxels | High | Prospective correction | BBR realignment, strict QC |

### 7T 특화 전처리 체크리스트

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    7T Preprocessing Checklist                           │
│                                                                         │
│   Acquisition Planning:                                                │
│   [ ] Fieldmap 또는 reverse-PE 획득 계획                                │
│   [ ] SAR limits 고려한 sequence 선택                                   │
│   [ ] Resolution vs coverage trade-off 결정                            │
│   [ ] Shimming protocol 최적화                                          │
│                                                                         │
│   Preprocessing:                                                        │
│   [ ] Motion correction (strict FD threshold)                          │
│   [ ] Distortion correction (TOPUP or fieldmap)                        │
│   [ ] B₁⁺ inhomogeneity 고려 (bias correction)                         │
│   [ ] Coregistration QC (특히 frontal/temporal)                        │
│                                                                         │
│   Quality Control:                                                      │
│   [ ] Coverage mask 생성                                                │
│   [ ] Signal dropout regions 확인                                       │
│   [ ] tSNR maps 검사                                                    │
│   [ ] Registration accuracy 시각적 확인                                 │
│                                                                         │
│   Analysis Considerations:                                             │
│   [ ] Partial coverage 시 ROI 분석 권장                                 │
│   [ ] Dropout regions을 mask에서 제외                                   │
│   [ ] Motion censoring 적용                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 참고문헌

### B₀/Distortion
1. [Quantitative Evaluations of Geometrical Distortion Corrections at 7T](https://pmc.ncbi.nlm.nih.gov/articles/PMC7984446/)
2. [Mitigating susceptibility-induced distortions in 3DEPI at 7T](https://www.sciencedirect.com/science/article/pii/S1053811923004457)

### B₁⁺ Inhomogeneity
3. [HCP 7T plug-and-play pTx](https://pubmed.ncbi.nlm.nih.gov/30923027/)

### Motion
4. [Improved motion correction of submillimetre 7T fMRI with BBR](https://www.sciencedirect.com/science/article/pii/S105381192030029X)

### Clinical Distortion Correction
5. [Clinical relevance of distortion correction at 7T](https://pmc.ncbi.nlm.nih.gov/articles/PMC5831987/)

### General 7T Challenges
6. [High-resolution fMRI at 7T: challenges and developments](https://pmc.ncbi.nlm.nih.gov/articles/PMC8018601/)
7. [MRI at 7T and beyond: challenges and opportunities](https://pmc.ncbi.nlm.nih.gov/articles/PMC8387544/)

---

**다음 문서**: [04-preprocessing.md](04-preprocessing.md) - 7T 데이터 전처리 파이프라인
