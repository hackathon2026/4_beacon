# Emo-FiLM 전처리 비교: FSL (저자) vs fMRIPrep

> **작성일**: 2026-01-12
> **목적**: 저자들이 제공한 FSL 기반 전처리와 우리가 돌린 fMRIPrep 전처리의 차이점 분석
> **상태**: fMRIPrep 실행 중 (Job ID: 71763, 71764)

---

## 목차

1. [요약](#1-요약)
2. [전처리 파이프라인 비교](#2-전처리-파이프라인-비교)
3. [주요 차이점 상세](#3-주요-차이점-상세)
4. [출력 파일 비교](#4-출력-파일-비교)
5. [벤치마크 실험 설계](#5-벤치마크-실험-설계)
6. [결과 (fMRIPrep 완료 후 업데이트 예정)](#6-결과)

---

## 1. 요약

### 두 전처리 접근법

| 항목 | FSL (저자 제공) | fMRIPrep (우리 실행) |
|------|----------------|---------------------|
| **도구** | FSL 6.0 (FEAT, FLIRT, BET, FAST) | fMRIPrep 23.2.1 |
| **철학** | "Complete preprocessing" - 모든 단계 적용 | "Minimal preprocessing" - 선택권 제공 |
| **Nuisance Regression** | ✅ 적용됨 (WM + CSF + 6 motion) | ❌ 미적용 (confounds TSV로 제공) |
| **Smoothing** | ✅ FWHM 6mm 적용 | ❌ 미적용 |
| **Output Space** | MNI (+ orig, subject) | MNI152NLin2009cAsym:res-2 |
| **바로 분석 가능** | ✅ 예 | ⚠️ 추가 처리 필요 |

### 핵심 질문

> **"같은 데이터에서 전처리 방법이 다르면 벤치마크 성능이 달라질까?"**

이 비교를 통해:
1. 전처리 선택이 downstream task에 미치는 영향 확인
2. BEACON 벤치마크의 전처리 표준화 근거 마련
3. 다른 데이터셋과의 공정한 비교를 위한 기준 설정

---

## 2. 전처리 파이프라인 비교

### FSL 파이프라인 (저자 제공)

```
Raw BOLD
    │
    ▼
┌─────────────────────────────────────────┐
│  1단계: 기본 전처리 (FSL FEAT)            │
│  ├─ Motion Correction (MCFLIRT)         │
│  ├─ Skull Stripping (BET)               │
│  ├─ Smoothing (FWHM 6mm) ⬅️ 적용!       │
│  ├─ Intensity Normalization             │
│  └─ High-pass Filtering (σ=50s)         │
│                                          │
│  결과: space-orig_desc-prepro_bold       │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│  2단계: MNI 변환 + Regression            │
│  ├─ Tissue Segmentation (FAST)          │
│  ├─ Nuisance Regression ⬅️ 적용!        │
│  │   └─ WM + CSF + 6 motion             │
│  └─ MNI Registration (FLIRT)            │
│                                          │
│  결과: space-MNI_desc-ppres_bold         │
└─────────────────────────────────────────┘
```

### fMRIPrep 파이프라인

```
Raw BOLD
    │
    ▼
┌─────────────────────────────────────────┐
│  전처리 (fMRIPrep 23.2.1)                │
│  ├─ Motion Correction                   │
│  ├─ Susceptibility Distortion Correction│
│  │   └─ SyN-SDC (fieldmap-less)         │
│  ├─ Slice Timing Correction             │
│  ├─ Brain Extraction                    │
│  ├─ T1w-BOLD Coregistration             │
│  └─ MNI Normalization (ANTs)            │
│                                          │
│  Smoothing: ❌ 미적용                     │
│  Regression: ❌ 미적용                    │
└─────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────┐
│  출력물                                  │
│  ├─ *_bold.nii.gz (전처리된 BOLD)        │
│  └─ *_confounds_timeseries.tsv ⬅️ 별도   │
│      └─ WM, CSF, motion, aCompCor, etc.  │
└─────────────────────────────────────────┘
```

---

## 3. 주요 차이점 상세

### 3.1 Smoothing

| | FSL | fMRIPrep |
|---|-----|----------|
| **적용 여부** | ✅ FWHM 6mm | ❌ 미적용 |
| **효과** | 노이즈 감소, 공간 해상도 저하 | 원본 해상도 유지 |
| **영향** | 작은 구조 (예: amygdala) 신호 번짐 가능 | ROI 경계가 명확 |

**Smoothing의 장단점**:
- **장점**: SNR 향상, 개인 간 해부학적 차이 보정
- **단점**: 공간 해상도 저하, 인접 영역 신호 혼합

### 3.2 Nuisance Regression

| | FSL | fMRIPrep |
|---|-----|----------|
| **적용 여부** | ✅ 데이터에 적용 | ❌ TSV로만 제공 |
| **Regressors** | WM + CSF + 6 motion (8개) | 수십 개 옵션 제공 |
| **유연성** | 낮음 (이미 적용) | 높음 (사용자 선택) |

**fMRIPrep confounds 예시** (`*_confounds_timeseries.tsv`):
```
csf                 # CSF 평균 신호
white_matter        # WM 평균 신호
global_signal       # 전체 뇌 평균 (controversial)
trans_x, trans_y, trans_z    # 이동
rot_x, rot_y, rot_z          # 회전
framewise_displacement       # 움직임 요약 지표
dvars                        # 시간적 변동
a_comp_cor_00 ~ 05          # aCompCor 성분들
cosine00 ~ XX               # 느린 drift 제거용
motion_outlier_XX           # spike regressors
```

### 3.3 Distortion Correction

| | FSL | fMRIPrep |
|---|-----|----------|
| **방법** | 명시되지 않음 | SyN-SDC (fieldmap-less) |
| **근거** | PhaseEncodingDirection 사용 | PhaseEncodingDirection + T1w 정보 |

**SyN-SDC**: Fieldmap 없이 T1w와 EPI 간의 비선형 정합으로 왜곡 보정

### 3.4 MNI Template

| | FSL | fMRIPrep |
|---|-----|----------|
| **Template** | MNI152 (FSL 기본) | MNI152NLin2009cAsym |
| **해상도** | 원본 유지 또는 2mm | 2mm (res-2 지정) |
| **정합 방법** | FLIRT (affine) | ANTs (nonlinear) |

**차이의 의미**:
- FSL FLIRT는 선형(affine) 변환 → 빠르지만 개인 간 차이 보정 제한적
- ANTs는 비선형 변환 → 느리지만 더 정확한 정합

### 3.5 High-pass Filtering

| | FSL | fMRIPrep |
|---|-----|----------|
| **적용 여부** | ✅ σ=50s (~0.01 Hz cutoff) | ❌ 미적용 |
| **대안** | - | cosine regressors로 대체 가능 |

---

## 4. 출력 파일 비교

### FSL 출력 (저자 제공)

```
derivatives/preprocessing/sub-S01/ses-1/func/
├── *_space-MNI_desc-ppres_bold.nii.gz      # ⬅️ 권장 (regression 완료)
├── *_space-orig_desc-prepro_bold.nii.gz    # Native space
├── *_space-subject_desc-ppres_bold.nii.gz  # Subject space
├── *_desc-cardiac_physio.phys              # 심박
└── *_desc-resp_physio.phys                 # 호흡
```

### fMRIPrep 출력 (예상)

```
derivatives/fmriprep/sub-S01/ses-1/func/
├── *_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz  # ⬅️ 주요 출력
├── *_space-MNI152NLin2009cAsym_res-2_desc-brain_mask.nii.gz
├── *_desc-confounds_timeseries.tsv         # ⬅️ Confounds (regression용)
├── *_from-orig_to-MNI_mode-image_xfm.h5   # 변환 행렬
└── *.html                                   # QC 리포트
```

### 분석 시 추가 작업

| 작업 | FSL 출력 | fMRIPrep 출력 |
|------|----------|---------------|
| **Smoothing** | 불필요 (이미 적용) | 필요시 직접 적용 |
| **Nuisance Regression** | 불필요 (이미 적용) | TSV에서 선택하여 적용 |
| **High-pass Filter** | 불필요 (이미 적용) | cosine regressors 사용 |

---

## 5. 벤치마크 실험 설계

### 실험 1: 동일 Task에서 전처리 비교

**Task**: BM-VALENCE-TS (Valence timeseries prediction)

| 조건 | 전처리 | 추가 처리 |
|------|--------|----------|
| **FSL-raw** | FSL `space-MNI_desc-ppres` | 없음 |
| **fMRIPrep-minimal** | fMRIPrep `preproc_bold` | 없음 |
| **fMRIPrep-regressed** | fMRIPrep `preproc_bold` | WM+CSF+6motion regression |
| **fMRIPrep-matched** | fMRIPrep `preproc_bold` | WM+CSF+6motion + 6mm smoothing + HPF |

### 실험 2: 전처리별 노이즈 수준 비교

| 지표 | 설명 |
|------|------|
| **tSNR** | Temporal Signal-to-Noise Ratio |
| **Mean FD** | Framewise Displacement 평균 |
| **DVARS** | 시간적 변동성 |

### 실험 3: ROI별 신호 품질 비교

감정 관련 주요 ROI:
- Amygdala
- Insula
- vmPFC
- ACC

### Python 코드 템플릿

```python
import nibabel as nib
import numpy as np
from nilearn import image, masking
from nilearn.glm.first_level import make_first_level_design_matrix

def compare_preprocessing(fsl_path, fmriprep_path, confounds_path):
    """
    FSL과 fMRIPrep 전처리 결과 비교
    """
    # 1. 데이터 로드
    fsl_img = nib.load(fsl_path)
    fmriprep_img = nib.load(fmriprep_path)

    # 2. tSNR 계산
    def compute_tsnr(img):
        data = img.get_fdata()
        mean = np.mean(data, axis=-1)
        std = np.std(data, axis=-1)
        tsnr = np.divide(mean, std, where=std > 0)
        return tsnr

    tsnr_fsl = compute_tsnr(fsl_img)
    tsnr_fmriprep = compute_tsnr(fmriprep_img)

    # 3. Confounds 적용 (fMRIPrep만)
    import pandas as pd
    confounds = pd.read_csv(confounds_path, sep='\t')
    regressors = confounds[['csf', 'white_matter',
                            'trans_x', 'trans_y', 'trans_z',
                            'rot_x', 'rot_y', 'rot_z']].values

    # 4. 결과 반환
    return {
        'tsnr_fsl_mean': np.nanmean(tsnr_fsl),
        'tsnr_fmriprep_mean': np.nanmean(tsnr_fmriprep),
        'tsnr_difference': np.nanmean(tsnr_fsl) - np.nanmean(tsnr_fmriprep)
    }
```

---

## 6. 결과

> **⏳ fMRIPrep 실행 중 - 완료 후 업데이트 예정**

### Job 상태

| Job ID | Node | Subjects | Status |
|--------|------|----------|--------|
| 71763 | node2 | S01-S16 (15명) | 실행 중 |
| 71764 | node4 | S17-S32 (15명) | 실행 중 |

**예상 완료 시간**: ~72시간/피험자 × 4 세션 (병렬 처리)

### 6.1 전처리 품질 비교 (TBD)

| 지표 | FSL | fMRIPrep | 차이 |
|------|-----|----------|------|
| tSNR (mean) | - | - | - |
| Motion outliers | - | - | - |
| 처리 시간 | - | - | - |

### 6.2 Downstream Task 성능 비교 (TBD)

| Task | FSL | fMRIPrep-minimal | fMRIPrep-matched |
|------|-----|------------------|------------------|
| BM-VALENCE-TS | - | - | - |
| BM-AROUSAL-TS | - | - | - |
| BM-SEX | - | - | - |

### 6.3 결론 및 권장사항 (TBD)

---

## 부록: Job 스크립트

### Node2 (15명)
```bash
# scripts/fmriprep/singularity_emofilm_node2_array.sh
sbatch singularity_emofilm_node2_array.sh
# Job ID: 71763
```

### Node4 (15명)
```bash
# scripts/fmriprep/singularity_emofilm_node4_array.sh
sbatch singularity_emofilm_node4_array.sh
# Job ID: 71764
```

### 진행 상황 확인
```bash
squeue -u kimbo --format="%.10i %.12j %.8T %.10M %.9l %.6D %R"
```

### 로그 확인
```bash
tail -f /storage/bigdata/Emo-FilM/brain_data/logs/fmriprep_node2_*.out
tail -f /storage/bigdata/Emo-FilM/brain_data/logs/timing_fmriprep.csv
```

---

> **작성**: Claude (with Bogyeom)
> **다음 업데이트**: fMRIPrep 완료 후 결과 섹션 채우기
