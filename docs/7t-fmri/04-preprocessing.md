# Part 4: 7T 데이터 전처리 파이프라인

> **Preprocessing: 7T 데이터를 어떻게 전처리하나?**
>
> 이 문서는 7T fMRI 데이터의 전처리 파이프라인을 다룬다. fMRIPrep과 HCP Pipeline 비교, 7T 특화 고려사항, 그리고 partial brain coverage 데이터의 전처리 전략을 포함한다.

---

## 목차

1. [7T vs 3T 전처리 차이점](#1-7t-vs-3t-전처리-차이점)
2. [주요 전처리 파이프라인 비교](#2-주요-전처리-파이프라인-비교)
3. [Distortion Correction 상세](#3-distortion-correction-상세)
4. [Motion Correction at High Resolution](#4-motion-correction-at-high-resolution)
5. [Coregistration 고려사항](#5-coregistration-고려사항)
6. [Partial Brain Coverage 전처리 전략](#6-partial-brain-coverage-전처리-전략)
7. [Surface-Based Analysis at 7T](#7-surface-based-analysis-at-7t)
8. [Quality Control](#8-quality-control)
9. [BEACON 데이터셋별 전처리 권장사항](#9-beacon-데이터셋별-전처리-권장사항)

---

## 1. 7T vs 3T 전처리 차이점

### 1.1 핵심 차이 요약

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    7T vs 3T Preprocessing Differences                   │
│                                                                         │
│   Step               3T                      7T                        │
│   ─────────────────────────────────────────────────────────────────     │
│   Distortion         Mild-Moderate           CRITICAL                   │
│   Correction         (optional for some)     (always required)          │
│                                                                         │
│   Motion             Standard                High-sensitivity           │
│   Correction         (FD > 0.5mm)           (FD > 0.2-0.3mm)           │
│                                                                         │
│   Coregistration     Usually robust          May need masked            │
│                                              cost function              │
│                                                                         │
│   Normalization      Standard nonlinear      Linear preferred           │
│                                              (high-res analysis)        │
│                                                                         │
│   Slice Timing       Often applied           Less critical              │
│                                              (SMS reduces need)          │
│                                                                         │
│   B₁⁺ Correction    Not needed              May be needed              │
│                                              (intensity normalization)   │
│                                                                         │
│   Analysis Space     MNI (volumetric)        Native or Surface          │
│                                              (preserve resolution)       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 1.2 왜 이런 차이가 생기는가?

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Reasons for Different Approaches                     │
│                                                                         │
│   1. Distortion Severity                                               │
│      ─────────────────────                                              │
│      • 3T: 몇 mm distortion → 3mm voxel에서 ~1 voxel                   │
│      • 7T: ~15-20mm distortion → 1mm voxel에서 ~15-20 voxels!          │
│      → 7T에서는 correction 없이 분석 불가                                │
│                                                                         │
│   2. Resolution Trade-off                                              │
│      ────────────────────                                               │
│      • 3T: 3mm → MNI normalization 후에도 정보 보존                     │
│      • 7T: 0.8mm → Nonlinear warp가 detail 파괴할 수 있음              │
│      → 7T에서는 native space 또는 surface 분석 선호                     │
│                                                                         │
│   3. Multiband Acquisition                                             │
│      ────────────────────                                               │
│      • HCP 7T: SMS factor 5, TR 1.0s                                   │
│      • 모든 슬라이스가 거의 동시에 획득                                   │
│      → Slice timing correction 불필요                                   │
│                                                                         │
│   4. Motion Sensitivity                                                │
│      ─────────────────────                                              │
│      • 작은 voxel에서 작은 움직임도 큰 영향                              │
│      → 더 엄격한 motion QC 기준 필요                                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. 주요 전처리 파이프라인 비교

### 2.1 fMRIPrep

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         fMRIPrep                                        │
│                                                                         │
│   특징:                                                                  │
│   ─────                                                                 │
│   • Analysis-agnostic preprocessing                                    │
│   • BIDS-compatible input/output                                       │
│   • Automatic workflow adaptation                                      │
│   • Extensive quality control reports                                  │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T 지원 현황:                                                         │
│                                                                         │
│   ✓ Distortion correction (TOPUP, fieldmap)                           │
│   ✓ Coregistration (BBR)                                              │
│   ✓ Motion correction (MCFLIRT, ANTs)                                 │
│   ✓ Surface reconstruction (FreeSurfer)                               │
│   ⚠ Normalization: Linear only 권장 (--output-spaces option)          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T 권장 명령어:                                                        │
│                                                                         │
│   fmriprep /data /out participant \                                    │
│       --output-spaces T1w MNI152NLin2009cAsym:res-native \             │
│       --use-syn-sdc \                                                  │
│       --fd-spike-threshold 0.3 \                                       │
│       --fs-no-reconall  # 또는 기존 FreeSurfer 결과 사용               │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Limitations for 7T:                                                  │
│                                                                         │
│   • Nonlinear normalization이 detail 손실 가능                         │
│   • 일부 7T artifacts에 덜 robust                                       │
│   • Partial brain: 추가 설정 필요                                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 HCP Pipeline

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         HCP Pipeline                                    │
│                                                                         │
│   특징:                                                                  │
│   ─────                                                                 │
│   • Human Connectome Project 공식 파이프라인                             │
│   • 7T 데이터 처리를 위해 설계/검증                                       │
│   • Surface-based analysis 강조                                        │
│   • CIFTI format (grayordinates)                                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   HCP 7T Acquisition Parameters:                                       │
│                                                                         │
│   • Resolution: 1.6mm isotropic                                        │
│   • TR: 1.0s                                                           │
│   • Multiband factor: 5                                                │
│   • GRAPPA: 2                                                          │
│   • Flip angle: 45° (SAR 제한)                                         │
│   • TE: 22ms                                                           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Pipeline Steps:                                                      │
│                                                                         │
│   1. PreFreeSurfer                                                     │
│      • Gradient distortion correction                                  │
│      • T1w/T2w preprocessing                                           │
│      • Atlas registration (ACPC alignment)                             │
│                                                                         │
│   2. FreeSurfer                                                        │
│      • Surface reconstruction                                          │
│      • 7T에서는 MP2RAGE T1w 권장                                        │
│                                                                         │
│   3. PostFreeSurfer                                                    │
│      • Surface registration to template                                │
│      • Myelin mapping                                                  │
│                                                                         │
│   4. fMRIVolume                                                        │
│      • Distortion correction                                           │
│      • Motion correction                                               │
│      • EPI to T1w registration                                         │
│                                                                         │
│   5. fMRISurface                                                       │
│      • Volume to surface mapping                                       │
│      • Smoothing on surface                                            │
│      • CIFTI creation                                                  │
│                                                                         │
│   6. ICA-FIX                                                           │
│      • Automatic artifact removal                                      │
│      • 7T trained classifier available                                 │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   장점:                                                                  │
│   • 7T 데이터에 최적화                                                   │
│   • Surface-based analysis로 해상도 보존                                │
│   • ICA-FIX으로 physiological noise 제거                               │
│                                                                         │
│   단점:                                                                  │
│   • 복잡한 설치                                                          │
│   • HCP acquisition protocol 가정                                       │
│   • Partial brain coverage 미지원                                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.3 파이프라인 선택 가이드

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Pipeline Selection Guide                             │
│                                                                         │
│   fMRIPrep을 선택할 때:                                                  │
│   ─────────────────────                                                 │
│   • BIDS format 데이터                                                  │
│   • 빠른 setup 필요                                                     │
│   • 다양한 acquisition protocols                                       │
│   • Volumetric analysis 계획                                           │
│   • Partial brain coverage 데이터                                      │
│                                                                         │
│   HCP Pipeline을 선택할 때:                                              │
│   ────────────────────────                                              │
│   • HCP-style acquisition                                              │
│   • Surface-based analysis                                             │
│   • Highest quality preprocessing 필요                                 │
│   • Whole-brain coverage                                               │
│   • ICA-FIX denoising 사용 계획                                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   BEACON 데이터셋 권장:                                                  │
│                                                                         │
│   • LPP Multi-talker 7T: fMRIPrep (이미 전처리됨)                       │
│   • Forrest Gump 7T: fMRIPrep (partial coverage)                       │
│   • HCP 7T Movie: HCP Pipeline (이미 전처리됨)                          │
│   • NSD: GLMsingle (이미 전처리됨, custom)                              │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Distortion Correction 상세

### 3.1 방법 비교

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Distortion Correction Methods                        │
│                                                                         │
│   Method          Acquisition              Correction                   │
│   ─────────────────────────────────────────────────────────────────     │
│   Fieldmap        GRE with 2 TEs          Phase unwrapping             │
│   (B₀ map)        (magnitude + phase)     → pixel shift map            │
│                                                                         │
│   TOPUP           Blip-up + Blip-down     Estimate field from          │
│   (reverse-PE)    EPI pair                opposite distortions         │
│                                                                         │
│   SyN-SDC         T1w + EPI only          Nonlinear registration       │
│   (fieldmap-free) (no extra acquisition)  to estimate distortion       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Comparison:                                                          │
│                                                                         │
│                    Fieldmap    TOPUP       SyN-SDC                      │
│   ─────────────────────────────────────────────────────────────────     │
│   Accuracy         Good        Best        Moderate                    │
│   7T performance   Moderate    Excellent   Moderate                    │
│   Phase unwrap     Required    Not needed  Not needed                  │
│   issues                                                               │
│   Extra scan time  Yes (~2min) Yes (~1min) No                          │
│   Temporal changes No          Can capture No                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T 권장: TOPUP (reverse phase-encoding)                               │
│                                                                         │
│   이유:                                                                  │
│   • 심한 inhomogeneity에서 phase unwrapping 어려움                       │
│   • 더 robust한 correction                                              │
│   • Dynamic correction 가능 (필요시)                                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.2 TOPUP 실제 적용

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    TOPUP Implementation                                 │
│                                                                         │
│   Required Files:                                                      │
│   ───────────────                                                       │
│                                                                         │
│   1. blip_up_blip_down.nii.gz                                          │
│      • AP + PA EPI volumes (또는 LR + RL)                              │
│      • 보통 각 3-5 volumes                                              │
│      • fMRI와 동일한 resolution                                         │
│                                                                         │
│   2. acqparams.txt                                                     │
│      • Phase encoding direction and timing                             │
│                                                                         │
│   예시:                                                                  │
│   0 1 0 0.05    # AP (y positive)                                      │
│   0 1 0 0.05    # AP                                                   │
│   0 1 0 0.05    # AP                                                   │
│   0 -1 0 0.05   # PA (y negative)                                      │
│   0 -1 0 0.05   # PA                                                   │
│   0 -1 0 0.05   # PA                                                   │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   FSL TOPUP Commands:                                                  │
│                                                                         │
│   # 1. Estimate distortion field                                       │
│   topup --imain=blip_up_blip_down.nii.gz \                             │
│         --datain=acqparams.txt \                                       │
│         --config=b02b0.cnf \                                           │
│         --out=topup_results \                                          │
│         --fout=field_hz \                                              │
│         --iout=unwarped                                                │
│                                                                         │
│   # 2. Apply to fMRI data                                              │
│   applytopup --imain=fmri.nii.gz \                                     │
│              --inindex=1 \                                             │
│              --datain=acqparams.txt \                                  │
│              --topup=topup_results \                                   │
│              --method=jac \                                            │
│              --out=fmri_corrected                                      │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T 팁:                                                                │
│   ─────                                                                 │
│   • 기본 b02b0.cnf 대신 7T 최적화 config 고려                           │
│   • --regrid 옵션으로 output resolution 조절                            │
│   • Visual QC 필수 (frontal/temporal regions 확인)                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.3 Distortion Correction 검증

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    Distortion Correction QC                             │
│                                                                         │
│   1. Visual Inspection                                                 │
│      ─────────────────                                                  │
│                                                                         │
│      Before:                   After:                                  │
│      ┌───────────────┐         ┌───────────────┐                       │
│      │    ┌─────┐    │         │    ┌─────┐    │                       │
│      │   /      ↓    │         │   /       \   │                       │
│      │  │  Brain ↓   │    →    │  │  Brain  │  │                       │
│      │  │        ↓   │         │  │         │  │                       │
│      │   \      ↓    │         │   \       /   │                       │
│      │    └─────↓    │         │    └─────┘    │                       │
│      └───────────────┘         └───────────────┘                       │
│        Stretched                  Normal                               │
│                                                                         │
│   2. EPI-T1w Overlay                                                   │
│      ────────────────                                                   │
│      • Corrected EPI를 T1w에 overlay                                   │
│      • Edge alignment 확인 (특히 frontal/temporal)                     │
│      • Residual distortion 확인                                        │
│                                                                         │
│   3. Quantitative Metrics                                              │
│      ─────────────────────                                              │
│      • Dice coefficient (GM overlap)                                   │
│      • Mutual information (EPI-T1w)                                    │
│      • Field inhomogeneity maps                                        │
│                                                                         │
│   4. Regional Check                                                    │
│      ────────────────                                                   │
│      • Orbitofrontal: 가장 심한 distortion                             │
│      • Temporal poles: 두 번째로 심함                                   │
│      • Motor cortex: 상대적으로 덜함                                    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Motion Correction at High Resolution

### 4.1 고해상도 Motion Correction의 도전

```
┌─────────────────────────────────────────────────────────────────────────┐
│                Motion Correction Challenges at 7T                       │
│                                                                         │
│   1. Voxel Size Sensitivity                                            │
│      ─────────────────────                                              │
│      • 0.8mm voxel에서 0.5mm 움직임 = 62.5% of voxel!                  │
│      • Interpolation artifacts 증가                                    │
│      • Sub-voxel accuracy 필수                                         │
│                                                                         │
│   2. Dynamic Field Changes                                             │
│      ────────────────────                                               │
│      • 머리 움직임 → B₀ field 변화                                      │
│      • Static distortion correction 부족                               │
│      • Motion과 distortion이 coupled                                   │
│                                                                         │
│   3. Spin History                                                      │
│      ────────────                                                       │
│      • 움직임 후 이전 RF pulse 영향 변화                                 │
│      • Signal intensity 변동                                           │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Motion Parameters 해석:                                               │
│                                                                         │
│   • 3T: FD (Framewise Displacement) > 0.5mm → 문제                     │
│   • 7T: FD > 0.2-0.3mm → 이미 문제!                                    │
│                                                                         │
│   수치 예시:                                                             │
│   • 0.5mm rotation at 50mm radius = 0.5mm translation                 │
│   • 0.8mm voxel에서 = 62.5% of voxel shift                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.2 Motion Correction 전략

```
┌─────────────────────────────────────────────────────────────────────────┐
│                Motion Correction Strategies                             │
│                                                                         │
│   1. Standard Volume-to-Volume (MCFLIRT)                               │
│      ────────────────────────────────────                               │
│      • 각 volume을 reference에 rigid-body registration                 │
│      • 빠르고 robust                                                    │
│      • 7T에서도 기본 옵션                                               │
│                                                                         │
│   2. Boundary-Based Registration (BBR)                                 │
│      ─────────────────────────────────────                              │
│      • EPI-T1w boundary 정보 활용                                       │
│      • More accurate alignment                                         │
│      • 7T에서 ~15% contrast 개선 보고                                   │
│                                                                         │
│      fMRIPrep에서:                                                      │
│      --use-bbr  # 기본값                                               │
│                                                                         │
│   3. Slice-to-Volume Correction                                        │
│      ──────────────────────────                                         │
│      • 각 slice를 개별 correction                                       │
│      • 2D EPI에서 slice 간 움직임 보상                                  │
│      • SMS/Multiband에서 특히 유용                                      │
│                                                                         │
│   4. Prospective Motion Correction (PROMO)                             │
│      ─────────────────────────────────────                              │
│      • Real-time head tracking                                         │
│      • Camera or navigator-based                                       │
│      • Slice prescription 실시간 업데이트                               │
│      • 가장 효과적이나 특수 hardware 필요                               │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T 권장 workflow:                                                     │
│                                                                         │
│   1. MCFLIRT for initial alignment                                     │
│   2. BBR for EPI-T1w coregistration                                    │
│   3. Strict FD threshold (0.2-0.3mm)                                   │
│   4. Motion censoring (scrubbing) for high-motion frames               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 4.3 Motion Scrubbing

```
┌─────────────────────────────────────────────────────────────────────────┐
│                Motion Scrubbing (Censoring)                             │
│                                                                         │
│   원리:                                                                  │
│   ─────                                                                 │
│   높은 motion이 있는 timepoints를 분석에서 제외                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   FD (Framewise Displacement) 계산:                                    │
│                                                                         │
│   FD = |Δx| + |Δy| + |Δz| + r×(|Δα| + |Δβ| + |Δγ|)                    │
│                                                                         │
│   where r = 50mm (head radius)                                         │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Threshold 권장:                                                       │
│                                                                         │
│   Resolution      FD Threshold     Rationale                           │
│   ─────────────────────────────────────────────────────────────────     │
│   3mm (3T)        0.5 mm          ~17% of voxel                        │
│   2mm             0.3-0.4 mm      ~15-20% of voxel                     │
│   1mm (7T)        0.2-0.3 mm      ~20-30% of voxel                     │
│   0.8mm (7T)      0.15-0.2 mm     ~19-25% of voxel                     │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Scrubbing 전략:                                                       │
│                                                                         │
│   1. Interpolation                                                     │
│      • Scrubbed frame을 주변 값으로 보간                                │
│      • Connectivity 분석에 적합                                         │
│                                                                         │
│   2. Censoring                                                         │
│      • Scrubbed frame 완전 제거                                         │
│      • GLM 분석에 적합 (regressor로 표시)                               │
│                                                                         │
│   3. Spike Regression                                                  │
│      • Scrubbed frame을 nuisance regressor로                           │
│      • 연속성 유지하면서 영향 제거                                       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Coregistration 고려사항

### 5.1 EPI to T1w Registration

```
┌─────────────────────────────────────────────────────────────────────────┐
│                EPI to T1w Coregistration at 7T                         │
│                                                                         │
│   도전:                                                                  │
│   ─────                                                                 │
│   • EPI와 T1w의 다른 contrast                                           │
│   • 7T T1w의 다른 특성 (longer T1)                                      │
│   • Residual distortion after correction                               │
│   • B₁⁺ inhomogeneity에 의한 intensity 변화                            │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   방법 비교:                                                             │
│                                                                         │
│   Method              Principle                7T Performance          │
│   ─────────────────────────────────────────────────────────────────     │
│   Mutual Information  Intensity statistics     Good                    │
│   Correlation Ratio   Linear intensity model   Moderate                │
│   BBR                 WM/GM boundary           Excellent               │
│   FLIRT + BBR         Two-stage                Best                    │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   BBR (Boundary-Based Registration):                                   │
│                                                                         │
│   • WM/GM boundary를 이용한 cost function                              │
│   • 7T의 B₁⁺ intensity 변화에 robust                                   │
│   • FreeSurfer surfaces 필요                                            │
│                                                                         │
│   Cost function:                                                       │
│   C_BBR = Σ (I_EPI(x_wm) - I_EPI(x_gm))²                              │
│                                                                         │
│   fMRIPrep에서 자동 사용됨                                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 5.2 7T T1w 특수성

```
┌─────────────────────────────────────────────────────────────────────────┐
│                7T T1w Considerations                                    │
│                                                                         │
│   T1 Lengthening:                                                      │
│   ───────────────                                                       │
│   • GM T1: 1.2s (3T) → 1.9s (7T)                                       │
│   • WM T1: 0.85s (3T) → 1.1s (7T)                                      │
│   • 표준 MPRAGE 파라미터 조정 필요                                       │
│                                                                         │
│   MP2RAGE 권장:                                                         │
│   ─────────────                                                         │
│   • T1 map + uniform T1w 동시 획득                                     │
│   • B₁⁺ inhomogeneity에 insensitive                                   │
│   • FreeSurfer segmentation 개선                                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   FreeSurfer at 7T:                                                    │
│                                                                         │
│   주의사항:                                                              │
│   • 표준 atlas (fsaverage)는 3T 기반                                   │
│   • T1 contrast 차이로 segmentation 오류 가능                          │
│   • Expert 확인 및 manual editing 권장                                  │
│                                                                         │
│   해결책:                                                                │
│   • MP2RAGE T1w 사용                                                   │
│   • --expert 플래그로 T1 값 조정                                        │
│   • 또는 기존 3T FreeSurfer 결과 재활용                                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Partial Brain Coverage 전처리 전략

### 6.1 문제 정의

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Partial Brain Coverage: 전처리 도전                          │
│                                                                         │
│   문제 상황:                                                             │
│   ──────────                                                            │
│                                                                         │
│   Full brain T1w:           Partial EPI:                               │
│   ┌───────────────┐         ┌───────────────┐                          │
│   │    ┌─────┐    │         │               │                          │
│   │   /       \   │         │    ┌─────┐    │ ← Missing top            │
│   │  │         │  │         │   ░░░░░░░░░   │                          │
│   │  │  Brain  │  │         │  ░██████████░ │ ← Covered                │
│   │  │         │  │         │  ░██████████░ │                          │
│   │   \       /   │         │   ░░░░░░░░░   │                          │
│   │    └─────┘    │         │               │ ← Missing bottom         │
│   └───────────────┘         └───────────────┘                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   전처리 단계별 문제:                                                    │
│                                                                         │
│   1. Coregistration                                                    │
│      • 전체 뇌와 부분 뇌 정합                                           │
│      • Cost function이 missing region에서 실패                         │
│                                                                         │
│   2. Normalization                                                     │
│      • MNI template은 전체 뇌 가정                                      │
│      • Missing region에서 warp estimation 불안정                       │
│                                                                         │
│   3. ROI Analysis                                                      │
│      • 표준 atlas의 일부 ROI가 coverage 밖                              │
│      • 어떤 ROI를 사용 가능한지 확인 필요                                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 6.2 해결 전략

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Partial Coverage: 전처리 전략                                │
│                                                                         │
│   Strategy A: Masked Registration                                      │
│   ─────────────────────────────────                                     │
│                                                                         │
│   1. Create coverage mask from EPI                                     │
│      • Threshold mean EPI > 0                                          │
│      • Dilate to include boundaries                                    │
│                                                                         │
│   2. Apply mask to T1w before registration                             │
│      • Or use masked cost function                                     │
│                                                                         │
│   3. Register EPI to masked T1w                                        │
│                                                                         │
│   FSL 예시:                                                             │
│   flirt -in epi_mean -ref t1w -omat epi2t1w.mat \                      │
│         -refweight coverage_mask -cost mutualinfo                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Strategy B: Native Space Analysis                                    │
│   ──────────────────────────────────                                    │
│                                                                         │
│   • MNI normalization 생략                                              │
│   • T1w native space에서 분석                                          │
│   • ROI를 native space로 변환                                          │
│                                                                         │
│   장점:                                                                  │
│   • 고해상도 보존                                                        │
│   • Normalization artifacts 없음                                        │
│                                                                         │
│   단점:                                                                  │
│   • Group analysis 어려움                                               │
│   • Standard coordinates 사용 불가                                     │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Strategy C: Study-Specific Template                                  │
│   ─────────────────────────────────                                     │
│                                                                         │
│   1. Coverage 영역만 포함하는 group template 생성                       │
│   2. 모든 subject를 이 template에 정합                                  │
│   3. MNI 좌표는 subset만 유효                                          │
│                                                                         │
│   ANTs 예시:                                                            │
│   antsMultivariateTemplateConstruction2.sh \                           │
│       -d 3 -o template_ -n 0 -i 4 \                                    │
│       -x coverage_mask.nii.gz \                                        │
│       subject*_T1w.nii.gz                                              │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Strategy D: Surface-Based Analysis                                   │
│   ───────────────────────────────────                                   │
│                                                                         │
│   • FreeSurfer surfaces 활용                                            │
│   • Covered 영역의 vertices만 분석                                      │
│   • Cortical thickness, myelin maps 등                                 │
│                                                                         │
│   장점:                                                                  │
│   • Volumetric coverage 제약 우회                                       │
│   • 고해상도 유지                                                        │
│   • Group template과 호환                                               │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 6.3 Forrest Gump 7T 전처리 권장안

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Forrest Gump 7T: 권장 전처리 워크플로우                       │
│                                                                         │
│   1. Create Coverage Mask                                              │
│   ───────────────────────                                               │
│                                                                         │
│   # Mean EPI 생성                                                       │
│   fslmaths sub-01_bold.nii.gz -Tmean sub-01_mean.nii.gz               │
│                                                                         │
│   # Coverage mask (threshold + dilate)                                 │
│   fslmaths sub-01_mean.nii.gz -thr 100 -bin \                          │
│            -kernel sphere 3 -dilM coverage_mask.nii.gz                 │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   2. Masked Coregistration                                             │
│   ─────────────────────────                                             │
│                                                                         │
│   # T1w를 EPI coverage에 맞게 mask                                      │
│   fslmaths T1w.nii.gz -mas coverage_mask_in_t1w.nii.gz T1w_masked     │
│                                                                         │
│   # EPI to T1w registration                                            │
│   flirt -in sub-01_mean.nii.gz \                                       │
│         -ref T1w_masked.nii.gz \                                       │
│         -omat epi2t1w.mat \                                            │
│         -cost mutualinfo \                                             │
│         -dof 6                                                         │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   3. Limited Normalization (Optional)                                  │
│   ────────────────────────────────────                                  │
│                                                                         │
│   # Affine only (nonlinear 피함)                                       │
│   flirt -in T1w.nii.gz \                                               │
│         -ref MNI152_T1_2mm.nii.gz \                                    │
│         -omat t1w2mni_affine.mat \                                     │
│         -dof 12                                                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   4. ROI Availability Check                                            │
│   ──────────────────────────                                            │
│                                                                         │
│   # 어떤 ROI가 coverage 내에 있는지 확인                                 │
│   for roi in atlas/*.nii.gz; do                                        │
│       overlap=$(fslstats $roi -k coverage_mask -V | awk '{print $1}')  │
│       total=$(fslstats $roi -V | awk '{print $1}')                     │
│       echo "$roi: $((overlap*100/total))% covered"                     │
│   done                                                                 │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   예상 결과 (Forrest Gump 7T):                                          │
│                                                                         │
│   ✓ Superior Temporal Gyrus: 95% covered                               │
│   ✓ Auditory Cortex (Heschl): 100% covered                            │
│   ✓ Insula: 80% covered                                                │
│   ✓ Inferior Frontal Gyrus: 70% covered                                │
│   ⚠ Dorsal Prefrontal: 30% covered                                     │
│   ✗ Motor Cortex: <10% covered                                         │
│   ✗ Posterior Parietal: <10% covered                                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 7. Surface-Based Analysis at 7T

### 7.1 왜 Surface 분석인가?

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Surface-Based Analysis Advantages                            │
│                                                                         │
│   Volume-based 한계:                                                    │
│   ─────────────────                                                     │
│   • Cortical folding으로 인접 voxels이 먼 cortex에서 옴                 │
│   • Volumetric smoothing이 sulci를 넘어감                               │
│   • 고해상도에서 이 문제가 더 심각                                       │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Volume smoothing:           Surface smoothing:                       │
│                                                                         │
│       ┌─┐                         ┌─┐                                  │
│      /   \                       /   \                                 │
│     │ A B │                     │ A ─ ─ ─ B │                          │
│      \   /                       \   /                                 │
│       └─┘                         └─┘                                  │
│                                                                         │
│   A와 B가 가깝게 보이지만        A와 B가 cortex 따라 멀리 떨어짐         │
│   실제로는 sulcus 사이           → Geodesic distance 사용               │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   7T에서 특히 중요한 이유:                                               │
│                                                                         │
│   • 고해상도로 sulci 더 잘 보임                                          │
│   • Laminar analysis는 surface 따라야 함                                │
│   • Columnar analysis도 surface 기반                                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 7.2 Surface Mapping Workflow

```
┌─────────────────────────────────────────────────────────────────────────┐
│            Volume to Surface Mapping                                    │
│                                                                         │
│   HCP Pipeline approach:                                               │
│   ─────────────────────                                                 │
│                                                                         │
│   1. FreeSurfer surface reconstruction                                 │
│      • White matter surface                                            │
│      • Pial surface                                                    │
│      • Midthickness surface (분석용)                                   │
│                                                                         │
│   2. Volume to surface sampling                                        │
│      • Ribbon-constrained mapping                                      │
│      • 각 vertex에서 cortical column 따라 sampling                     │
│                                                                         │
│   3. Surface smoothing                                                 │
│      • Geodesic distance 기반                                          │
│      • FWHM 2-4mm typical                                              │
│                                                                         │
│   4. CIFTI format                                                      │
│      • Cortex: surface vertices                                        │
│      • Subcortex: volumetric                                           │
│      • Combined "grayordinates"                                        │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   wb_command 예시:                                                      │
│                                                                         │
│   # Volume to surface                                                  │
│   wb_command -volume-to-surface-mapping \                              │
│       fmri.nii.gz \                                                    │
│       midthickness.surf.gii \                                          │
│       fmri.func.gii \                                                  │
│       -ribbon-constrained \                                            │
│       white.surf.gii pial.surf.gii                                     │
│                                                                         │
│   # Surface smoothing                                                  │
│   wb_command -metric-smoothing \                                       │
│       midthickness.surf.gii \                                          │
│       fmri.func.gii \                                                  │
│       4 \                                                              │
│       fmri_smooth.func.gii                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 8. Quality Control

### 8.1 7T QC Checklist

```
┌─────────────────────────────────────────────────────────────────────────┐
│            7T fMRI Quality Control Checklist                            │
│                                                                         │
│   1. Raw Data QC                                                       │
│   ─────────────                                                         │
│   [ ] Visual inspection of all volumes                                 │
│   [ ] Check for severe artifacts (spikes, dropouts)                    │
│   [ ] Verify coverage (all expected slices present)                    │
│   [ ] Check for ghosting (phase-encode direction)                      │
│                                                                         │
│   2. Motion QC                                                         │
│   ──────────                                                            │
│   [ ] Plot motion parameters (6 DOF)                                   │
│   [ ] Calculate FD (framewise displacement)                            │
│   [ ] Flag subjects with mean FD > 0.2mm                               │
│   [ ] Check for sudden motion spikes                                   │
│   [ ] Calculate % frames above threshold                               │
│                                                                         │
│   3. Distortion Correction QC                                          │
│   ─────────────────────────                                             │
│   [ ] Visual comparison before/after                                   │
│   [ ] Check frontal/temporal regions specifically                      │
│   [ ] EPI-T1w edge overlay                                             │
│   [ ] Quantify residual distortion if possible                         │
│                                                                         │
│   4. Registration QC                                                   │
│   ─────────────────                                                     │
│   [ ] EPI to T1w boundary alignment                                    │
│   [ ] T1w to MNI (if normalized)                                       │
│   [ ] Check problem regions (orbitofrontal, temporal)                  │
│                                                                         │
│   5. Signal QC                                                         │
│   ────────────                                                          │
│   [ ] tSNR maps (temporal SNR)                                         │
│   [ ] Mean signal intensity maps                                       │
│   [ ] Identify signal dropout regions                                  │
│   [ ] Check for scanner drift                                          │
│                                                                         │
│   6. Coverage QC (for partial brain)                                   │
│   ─────────────────────────────────                                     │
│   [ ] Generate coverage mask                                           │
│   [ ] Calculate % of each ROI covered                                  │
│   [ ] Document excluded regions                                        │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 8.2 tSNR 기준

```
┌─────────────────────────────────────────────────────────────────────────┐
│            tSNR Guidelines for 7T                                       │
│                                                                         │
│   tSNR = mean(signal) / std(signal over time)                          │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   Region              3T Expected    7T Expected    Flag if <          │
│   ─────────────────────────────────────────────────────────────────     │
│   Cortex (overall)    40-60          50-70          30                 │
│   Visual cortex       50-80          60-100         40                 │
│   Auditory cortex     40-60          50-80          35                 │
│   Prefrontal          30-50          40-60          25                 │
│   Temporal pole       20-40          30-50          20                 │
│   Subcortical         30-50          50-70          35                 │
│   Brainstem           20-35          35-50          25                 │
│                                                                         │
│   ─────────────────────────────────────────────────────────────────     │
│                                                                         │
│   tSNR 계산:                                                            │
│                                                                         │
│   # FSL                                                                │
│   fslmaths func.nii.gz -Tmean mean.nii.gz                              │
│   fslmaths func.nii.gz -Tstd std.nii.gz                                │
│   fslmaths mean.nii.gz -div std.nii.gz tsnr.nii.gz                     │
│                                                                         │
│   # 또는 Python                                                         │
│   tsnr = np.mean(data, axis=-1) / np.std(data, axis=-1)                │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 9. BEACON 데이터셋별 전처리 권장사항

### 9.1 데이터셋별 요약

```
┌─────────────────────────────────────────────────────────────────────────┐
│            BEACON 7T Datasets: Preprocessing Summary                    │
│                                                                         │
│   Dataset              Status        Pipeline        Notes              │
│   ─────────────────────────────────────────────────────────────────     │
│   LPP Multi-talker 7T  ✅ Ready      fMRIPrep 20.2   SDC done          │
│                                                                          │
│   Forrest Gump 7T      ⏸️ Blocked    Custom/fMRIPrep Partial brain     │
│                                                       See 6.3           │
│                                                                          │
│   HCP 7T Movie         📦 Available  HCP Pipeline    Use as-is         │
│                                                                          │
│   NSD                  📦 Available  GLMsingle       Already optimal   │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### 9.2 LPP Multi-talker 7T

```
┌─────────────────────────────────────────────────────────────────────────┐
│            LPP Multi-talker 7T Preprocessing                            │
│                                                                         │
│   이미 전처리됨 (fMRIPrep 20.2.0)                                        │
│                                                                         │
│   확인된 전처리:                                                         │
│   • Susceptibility distortion correction                               │
│   • Motion correction                                                  │
│   • Coregistration to T1w                                              │
│   • Normalization to MNI152NLin2009cAsym                              │
│                                                                         │
│   출력 파일:                                                             │
│   • *_space-MNI152NLin2009cAsym_desc-preproc_bold.nii.gz              │
│   • *_desc-confounds_timeseries.tsv                                    │
│                                                                         │
│   추가 전처리 권장:                                                      │
│   • Confound regression (motion, CSF, WM)                              │
│   • Bandpass filtering (0.01-0.1 Hz for connectivity)                  │
│   • Spatial smoothing (2-4mm FWHM)                                     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 9.3 HCP 7T Movie

```
┌─────────────────────────────────────────────────────────────────────────┐
│            HCP 7T Movie Usage                                           │
│                                                                         │
│   데이터 위치: ConnectomeDB                                              │
│   전처리 상태: HCP Pipeline으로 완료                                     │
│                                                                         │
│   사용 가능한 파일:                                                      │
│                                                                         │
│   Volumetric:                                                          │
│   • tfMRI_MOVIE*_7T_*.nii.gz (MNI space)                              │
│                                                                         │
│   Surface (CIFTI):                                                     │
│   • tfMRI_MOVIE*_7T_Atlas_MSMAll.dtseries.nii                         │
│   • 32k resolution surfaces                                            │
│                                                                         │
│   ICA-FIX cleaned:                                                     │
│   • *_hp2000_clean.nii.gz                                              │
│                                                                         │
│   BEACON에서 활용:                                                       │
│   • CIFTI format 직접 사용 권장                                         │
│   • Surface 분석으로 해상도 보존                                         │
│   • 3T HCP와 비교 분석 가능                                             │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 9.4 NSD

```
┌─────────────────────────────────────────────────────────────────────────┐
│            NSD Preprocessing                                            │
│                                                                         │
│   이미 전처리됨 (GLMsingle)                                              │
│                                                                         │
│   사용 가능한 데이터:                                                    │
│                                                                         │
│   1. Preprocessed fMRI                                                 │
│      • Motion corrected                                                │
│      • Distortion corrected                                            │
│      • Coregistered to anatomy                                         │
│                                                                         │
│   2. Single-trial betas (GLMsingle)                                    │
│      • Per-image response estimates                                    │
│      • Noise ceiling estimates                                         │
│      • Optimal for encoding/decoding                                   │
│                                                                         │
│   3. ROI data                                                          │
│      • V1, V2, V3, V4, LOC, FFA, PPA, etc.                            │
│      • Hand-drawn with retinotopic mapping                             │
│                                                                         │
│   BEACON에서 활용:                                                       │
│   • GLMsingle betas 직접 사용                                           │
│   • ROI-level analysis                                                 │
│   • 추가 전처리 불필요                                                   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 참고문헌

### Pipelines
1. [fMRIPrep Documentation](https://fmriprep.org/)
2. [HCP Pipelines GitHub](https://github.com/Washington-University/HCPpipelines)
3. [GLMsingle](https://github.com/cvnlab/GLMsingle)

### Distortion Correction
4. [FSL TOPUP](https://fsl.fmrib.ox.ac.uk/fsl/fslwiki/topup)
5. [7T distortion correction at 7T](https://pmc.ncbi.nlm.nih.gov/articles/PMC7984446/)

### Motion
6. [BBR at 7T](https://www.sciencedirect.com/science/article/pii/S105381192030029X)
7. [Power et al. 2012 - Motion artifacts](https://doi.org/10.1016/j.neuroimage.2011.10.018)

### Surface Analysis
8. [HCP Surface Pipeline](https://doi.org/10.1016/j.neuroimage.2013.04.127)
9. [Workbench Command](https://www.humanconnectome.org/software/workbench-command)

---

**다음 문서**: [05-ai-ml.md](05-ai-ml.md) - 7T 데이터와 AI/ML 활용
