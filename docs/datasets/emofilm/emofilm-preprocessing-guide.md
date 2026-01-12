# Emo-FiLM fMRI 전처리 가이드

> **작성일**: 2026-01-12
> **대상**: fMRI 전처리가 처음인 분들을 위한 친절한 설명서
> **핵심 요약**: Emo-FiLM 데이터는 **이미 전처리가 완료**되어 있어서, 바로 분석에 사용할 수 있습니다!

---

## 목차

1. [전처리가 뭔가요?](#1-전처리가-뭔가요)
2. [Emo-FiLM은 어떻게 전처리되었나요?](#2-emo-film은-어떻게-전처리되었나요)
3. [파일 구조 이해하기](#3-파일-구조-이해하기)
4. [어떤 파일을 사용해야 하나요?](#4-어떤-파일을-사용해야-하나요)
5. [용어 사전](#5-용어-사전)

---

## 1. 전처리가 뭔가요?

### 비유로 이해하기

fMRI 전처리는 **사진 보정**과 비슷합니다!

스마트폰으로 찍은 사진을 SNS에 올리기 전에:
- 기울어진 사진을 바로잡고 (Motion correction)
- 밝기와 색감을 조절하고 (Intensity normalization)
- 노이즈를 제거하고 (Filtering)
- 필요한 부분만 자르죠 (Skull stripping)

fMRI 데이터도 마찬가지입니다. MRI 스캐너에서 나온 "날것" 그대로의 데이터는 여러 문제가 있어서, 분석하기 전에 "보정" 과정이 필요합니다.

### 왜 전처리가 필요한가요?

| 문제 | 설명 | 해결 방법 |
|------|------|----------|
| **머리 움직임** | 스캔 중에 조금씩 머리가 움직여요 | Motion correction |
| **두개골/뇌 외 조직** | 뇌 외에 두개골, 피부 등이 찍혀요 | Skull stripping |
| **신호 불균일** | MRI 신호 세기가 위치마다 달라요 | Intensity normalization |
| **노이즈** | 호흡, 심박 등으로 인한 잡음이 있어요 | Filtering, Nuisance regression |
| **개인차** | 사람마다 뇌 모양이 달라요 | Spatial normalization (MNI 변환) |

---

## 2. Emo-FiLM은 어떻게 전처리되었나요?

### 좋은 소식!

Emo-FiLM 데이터셋은 **원 연구팀이 이미 전처리를 완료**해서 제공합니다.
즉, 여러분은 복잡한 전처리 과정을 직접 하지 않아도 됩니다!

### 사용된 도구: FSL

전처리에는 **FSL (FMRIB Software Library)**이라는 도구가 사용되었습니다.
FSL은 fMRI 분석에서 가장 많이 쓰이는 소프트웨어 중 하나입니다.

### 전처리 단계 (쉽게 설명)

전처리는 크게 **2단계**로 진행되었습니다:

#### 1단계: 기본 전처리 (Native Space)

```
원시 데이터 (스캐너에서 나온 그대로)
    ↓
[Motion Correction] 머리 움직임 보정
    ↓
[Skull Stripping] 두개골 제거, 뇌만 남김
    ↓
[Smoothing] 이미지를 부드럽게 (노이즈 감소)
    ↓
[Intensity Normalization] 밝기 균일화
    ↓
[High-pass Filtering] 느린 신호 변동 제거
    ↓
결과: space-orig_desc-prepro_bold.nii.gz
```

**각 단계 설명:**

| 단계 | 쉬운 설명 | 기술적 세부사항 |
|------|----------|----------------|
| **Motion Correction** | 스캔 중 머리가 조금씩 움직인 것을 보정해요. 모든 시점의 뇌 이미지를 첫 번째 이미지에 맞춰 정렬합니다. | MCFLIRT 사용 |
| **Skull Stripping** | 두개골, 눈, 피부 등 뇌가 아닌 부분을 제거해요. 뇌만 남깁니다. | BET 사용 |
| **Smoothing** | 이미지를 살짝 흐리게 만들어요. 이렇게 하면 노이즈가 줄어들고, 개인 간 뇌 구조 차이도 줄어듭니다. | FWHM 6mm Gaussian |
| **Intensity Normalization** | 전체 스캔의 평균 밝기를 일정하게 맞춰요. | Grand-mean normalization |
| **High-pass Filtering** | 아주 느리게 변하는 신호 (스캐너 drift 등)를 제거해요. | sigma = 50초 |

#### 2단계: 표준 공간 변환 (MNI Space)

```
1단계 결과 (개인 뇌 공간)
    ↓
[Tissue Segmentation] 뇌를 회백질/백질/뇌척수액으로 분류
    ↓
[Nuisance Regression] 잡음 신호 제거
    ↓
[MNI Registration] 표준 뇌 틀에 맞춤
    ↓
결과: space-MNI_desc-ppres_bold.nii.gz
```

**각 단계 설명:**

| 단계 | 쉬운 설명 | 기술적 세부사항 |
|------|----------|----------------|
| **Tissue Segmentation** | 뇌를 세 종류로 구분해요: 회백질(신경세포), 백질(신경섬유), 뇌척수액(CSF) | FSL FAST 사용 |
| **Nuisance Regression** | 뇌 활동이 아닌 잡음을 제거해요. 백질/뇌척수액 신호 + 머리 움직임 6가지 = 총 8개 잡음 요인을 제거합니다. | WM + CSF + 6 motion parameters |
| **MNI Registration** | 모든 사람의 뇌를 "표준 뇌 틀(MNI)"에 맞춰요. 이렇게 하면 "A의 이 위치"와 "B의 이 위치"가 같은 뇌 영역이 됩니다. | FLIRT 사용, MNI152 template |

### Nuisance Regression 상세 설명

Nuisance Regression은 "뇌 활동이 아닌 잡음 신호를 빼주는 것"입니다.
Emo-FiLM에서는 **총 8개의 잡음 요인**을 제거했어요.

#### 왜 WM(백질)과 CSF(뇌척수액)를 빼나요?

```
뇌의 구성:
┌─────────────────────────────────────────────────────┐
│  회백질 (Gray Matter)                                │
│  → 신경세포(뉴런)가 있는 곳                           │
│  → 여기서 나오는 신호 = 진짜 뇌 활동! ✅              │
├─────────────────────────────────────────────────────┤
│  백질 (White Matter)                                 │
│  → 신경섬유(축삭)만 있고, 신경세포 없음               │
│  → 여기서 나오는 신호 = 잡음 (심박, 호흡 등) ❌       │
├─────────────────────────────────────────────────────┤
│  뇌척수액 (CSF)                                      │
│  → 뇌를 둘러싼 액체, 신경세포 없음                   │
│  → 여기서 나오는 신호 = 잡음 ❌                      │
└─────────────────────────────────────────────────────┘
```

**핵심 아이디어**: 백질과 뇌척수액에는 신경세포가 없으니까, 거기서 나오는 신호는
"뇌 활동"이 아니라 심박, 호흡, 스캐너 잡음 같은 것들이에요.
이 신호 패턴을 전체 뇌에서 빼주면, 진짜 뇌 활동 신호가 더 깨끗해집니다!

#### 6개의 Motion Parameters는 뭔가요?

머리가 3D 공간에서 움직이는 방식은 **6가지**가 있어요:

| # | Parameter | 설명 | 비유 |
|---|-----------|------|------|
| 1 | **trans_x** | 좌우 이동 | 고개를 옆으로 기울임 |
| 2 | **trans_y** | 앞뒤 이동 | 고개를 앞으로/뒤로 |
| 3 | **trans_z** | 위아래 이동 | 턱을 들거나 당김 |
| 4 | **rot_x** | X축 회전 (끄덕끄덕) | 고개 끄덕이기 |
| 5 | **rot_y** | Y축 회전 (도리도리) | 고개 젓기 |
| 6 | **rot_z** | Z축 회전 (갸웃갸웃) | 고개 갸웃거리기 |

```
       trans_z (↑↓)
           │
           │    rot_y (도리도리)
           │   ↺
           ▼
    ←──────●──────→ trans_x (좌우)
          /│\
         / │ \  rot_x (끄덕끄덕)
        /  │  \  ↻
       ↙   │   ↘
  trans_y (앞뒤)

     rot_z (갸웃갸웃) ⟳
```

**왜 빼나요?**: 머리가 움직이면 뇌 신호처럼 보이는 가짜 신호(artifact)가 생겨요.
이 6가지 움직임과 상관된 신호 변동을 제거하면 더 깨끗한 데이터가 됩니다!

#### Regression 공식 (수학적으로)

간단히 말하면, 원래 신호에서 잡음을 "빼는" 거예요:

```
깨끗한_신호 = 원래_신호 - (WM 영향) - (CSF 영향) - (움직임 영향)
```

좀 더 정확히는 선형 회귀(Linear Regression)를 사용합니다:

```
Y_clean = Y_original - β₁×WM - β₂×CSF - β₃×trans_x - β₄×trans_y - ... - β₈×rot_z
```

여기서 β (베타)는 각 잡음이 원래 신호에 얼마나 영향을 주는지를 나타내요.

### fMRIPrep과의 차이점

fMRI 전처리 도구로 **fMRIPrep**도 많이 쓰이는데, Emo-FiLM의 전처리와 중요한 차이가 있어요.

#### fMRIPrep: Regression 안 함!

```
fMRIPrep의 철학: "Minimal Preprocessing"
→ 기본적인 전처리만 하고, 나머지는 사용자에게 맡김

fMRIPrep 출력:
├── *_bold.nii.gz              # 전처리된 fMRI (regression 미적용!)
└── *_confounds_timeseries.tsv # 잡음 요인들을 "계산만" 해서 제공
                                # (WM, CSF, motion 등이 다 들어있음)
```

fMRIPrep은 어떤 잡음을 뺄지 **사용자가 선택**하도록 남겨둡니다.
어떤 연구에서는 WM만 빼고, 어떤 연구에서는 24개 motion parameter를 빼는 등
분석 목적에 따라 다르게 할 수 있어요.

#### Emo-FiLM (FSL): Regression 적용됨!

```
Emo-FiLM 저자들의 선택:
→ WM + CSF + 6 motion parameters를 미리 빼서 제공

Emo-FiLM 출력:
└── *_space-MNI_desc-ppres_bold.nii.gz  # Regression 완료! 바로 사용 가능
```

#### 비교 요약

| | fMRIPrep | Emo-FiLM (FSL) |
|---|----------|----------------|
| **Regression** | ❌ 안 함 (선택권 제공) | ✅ 적용됨 (8개 요인) |
| **유연성** | 높음 (사용자가 선택) | 낮음 (이미 적용됨) |
| **바로 사용** | 추가 처리 필요 | **바로 분석 가능!** |
| **잡음 요인 파일** | TSV로 제공 | 이미 적용되어 없음 |

#### 실무적 의미

**Emo-FiLM 사용 시 장점**:
- 전처리 고민 없이 바로 분석 시작 가능
- 저자들이 검증한 표준적인 전처리

**주의점**:
- 다른 잡음 제거 방법을 시도하고 싶다면, `space-orig` 파일에서 직접 해야 함
- 이미 smoothing(6mm)이 적용되어 있음

### 시각적 요약

```
┌─────────────────────────────────────────────────────────────┐
│                    Emo-FiLM 전처리 파이프라인                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   [원시 데이터]                                              │
│        │                                                    │
│        ▼                                                    │
│   ┌─────────────────────────────────────┐                  │
│   │         1단계: 기본 전처리            │                  │
│   │  ┌───────────────────────────────┐  │                  │
│   │  │  Motion Correction (움직임 보정) │  │                  │
│   │  │  Skull Stripping (두개골 제거)   │  │                  │
│   │  │  Smoothing (6mm, 부드럽게)      │  │                  │
│   │  │  Intensity Norm (밝기 균일화)   │  │                  │
│   │  │  High-pass Filter (느린 변동 제거)│  │                  │
│   │  └───────────────────────────────┘  │                  │
│   │              결과: space-orig        │                  │
│   └─────────────────────────────────────┘                  │
│        │                                                    │
│        ▼                                                    │
│   ┌─────────────────────────────────────┐                  │
│   │       2단계: 표준 공간 변환           │                  │
│   │  ┌───────────────────────────────┐  │                  │
│   │  │  Tissue Segmentation (조직 분류) │  │                  │
│   │  │  Nuisance Regression (잡음 제거) │  │                  │
│   │  │  MNI Registration (표준 틀 맞춤) │  │                  │
│   │  └───────────────────────────────┘  │                  │
│   │              결과: space-MNI         │                  │
│   └─────────────────────────────────────┘                  │
│        │                                                    │
│        ▼                                                    │
│   [분석 준비 완료!]                                          │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. 파일 구조 이해하기

### 데이터 위치

```
/storage/bigdata/Emo-FilM/brain_data/derivatives/preprocessing/
├── sub-S01/          # 1번 피험자
│   ├── ses-1/        # 1번 세션
│   │   ├── anat/     # 구조 영상 (T1)
│   │   └── func/     # 기능 영상 (fMRI) ← 여기가 중요!
│   ├── ses-2/
│   ├── ses-3/
│   └── ses-4/
├── sub-S02/          # 2번 피험자
│   └── ...
└── ... (sub-S30까지)
```

### func 폴더 안에 있는 파일들

```
func/
├── sub-S01_ses-1_task-BigBuckBunny_space-MNI_desc-ppres_bold.nii.gz      ← 권장!
├── sub-S01_ses-1_task-BigBuckBunny_space-orig_desc-prepro_bold.nii.gz
├── sub-S01_ses-1_task-BigBuckBunny_space-subject_desc-ppres_bold.nii.gz
├── sub-S01_ses-1_task-BigBuckBunny_desc-cardiac_physio.phys              ← 심박 데이터
├── sub-S01_ses-1_task-BigBuckBunny_desc-resp_physio.phys                 ← 호흡 데이터
└── ... (다른 영화들도 같은 구조)
```

### 파일 이름 해석하기

파일 이름이 복잡해 보이지만, 규칙이 있어요!

```
sub-S01_ses-1_task-BigBuckBunny_space-MNI_desc-ppres_bold.nii.gz
───┬─── ──┬── ───────┬──────── ────┬──── ────┬──── ────┬────
   │      │          │             │         │         │
   │      │          │             │         │         └─ 파일 형식 (압축된 NIfTI)
   │      │          │             │         │
   │      │          │             │         └─ 설명: ppres = preprocessed
   │      │          │             │
   │      │          │             └─ 공간: MNI (표준 뇌 틀)
   │      │          │
   │      │          └─ 과제: BigBuckBunny 영화 시청
   │      │
   │      └─ 세션: 1번째 스캔 날
   │
   └─ 피험자: S01
```

### 세 가지 "space" 버전

| 파일명 | 공간 | 설명 | 용도 |
|--------|------|------|------|
| `space-MNI` | 표준 공간 | 모든 피험자가 같은 좌표계에 있음 | **그룹 분석, 머신러닝** (권장) |
| `space-orig` | 원본 공간 | 각 피험자의 원래 뇌 공간 | 개인별 분석 |
| `space-subject` | 피험자 공간 | 피험자 T1에 정합된 공간 | ROI 분석 |

---

## 4. 어떤 파일을 사용해야 하나요?

### BEACON 벤치마크용: `space-MNI` 사용

**권장 파일**: `*_space-MNI_desc-ppres_bold.nii.gz`

**이유**:
1. 모든 피험자가 같은 좌표계에 있어서 비교가 가능해요
2. Nuisance regression이 완료되어 깨끗한 신호예요
3. 머신러닝 모델에 바로 넣을 수 있어요

### 예시 코드 (Python)

```python
import nibabel as nib
import numpy as np

# 파일 경로
fmri_path = "/storage/bigdata/Emo-FilM/brain_data/derivatives/preprocessing/sub-S01/ses-1/func/sub-S01_ses-1_task-BigBuckBunny_space-MNI_desc-ppres_bold.nii.gz"

# 데이터 로드
img = nib.load(fmri_path)
data = img.get_fdata()

print(f"데이터 shape: {data.shape}")
# 예상 출력: (x, y, z, time) 형태
# 예: (91, 109, 91, 500) = 91x109x91 복셀, 500개 시점
```

### 생리학적 데이터도 있어요!

Emo-FiLM의 특별한 점은 **심박, 호흡 데이터**도 함께 제공된다는 거예요.

| 파일 | 내용 | 용도 |
|------|------|------|
| `*_desc-cardiac_physio.phys` | 심박 데이터 | 심박 예측 task |
| `*_desc-resp_physio.phys` | 호흡 데이터 | 호흡 예측 task |

---

## 5. 용어 사전

fMRI 전처리에서 자주 나오는 용어들을 정리했어요.

### 기본 용어

| 용어 | 영어 | 쉬운 설명 |
|------|------|----------|
| **복셀 (Voxel)** | Voxel | 3D 픽셀. 뇌를 작은 정육면체로 나눈 것. |
| **TR** | Repetition Time | 뇌 전체를 한 번 스캔하는 데 걸리는 시간. Emo-FiLM은 **1.3초**. |
| **볼륨 (Volume)** | Volume | 한 시점의 뇌 전체 3D 이미지. |
| **시계열 (Timeseries)** | Timeseries | 한 복셀의 시간에 따른 신호 변화. |

### 전처리 용어

| 용어 | 영어 | 쉬운 설명 |
|------|------|----------|
| **Motion Correction** | 움직임 보정 | 스캔 중 머리 움직임을 보정 |
| **Skull Stripping** | 두개골 제거 | 뇌 외 조직(두개골, 피부) 제거 |
| **Smoothing** | 평활화 | 이미지를 부드럽게, 노이즈 감소 |
| **FWHM** | Full Width at Half Maximum | Smoothing 정도. 숫자가 클수록 더 흐려짐. |
| **Normalization** | 정규화 | 신호 크기를 일정하게 맞춤 |
| **High-pass Filter** | 고역통과 필터 | 느리게 변하는 신호(drift)를 제거 |
| **Registration** | 정합 | 서로 다른 이미지를 같은 좌표계로 맞춤 |

### 공간 관련 용어

| 용어 | 영어 | 쉬운 설명 |
|------|------|----------|
| **Native Space** | 원본 공간 | 각 피험자의 원래 뇌 좌표계 |
| **MNI Space** | MNI 공간 | 표준 뇌 틀. 모든 사람을 같은 좌표계로 맞춤. |
| **MNI152** | Montreal Neurological Institute | 152명의 뇌를 평균낸 표준 뇌 템플릿 |

### 잡음 관련 용어

| 용어 | 영어 | 쉬운 설명 |
|------|------|----------|
| **Nuisance Regression** | 잡음 회귀 | 뇌 활동이 아닌 신호(심박, 호흡 등)를 제거 |
| **WM (White Matter)** | 백질 | 신경섬유. 여기서 나오는 신호는 대부분 잡음. |
| **CSF** | 뇌척수액 | 뇌를 둘러싼 액체. 여기서 나오는 신호도 잡음. |
| **Motion Parameters** | 움직임 파라미터 | 머리가 얼마나 움직였는지 (x, y, z 이동 + 회전) |

---

## 요약

| 항목 | Emo-FiLM 값 |
|------|-------------|
| **전처리 상태** | ✅ 완료 (직접 할 필요 없음!) |
| **사용된 도구** | FSL (FEAT, FLIRT, BET, FAST) |
| **TR** | 1.3초 |
| **Smoothing** | FWHM 6mm |
| **권장 파일** | `*_space-MNI_desc-ppres_bold.nii.gz` |
| **피험자 수** | 30명 (sub-S01 ~ sub-S30) |
| **세션 수** | 4개 (ses-1 ~ ses-4) |
| **영화 수** | 14개 |
| **추가 데이터** | 심박, 호흡 데이터 포함 |

---

## 더 알고 싶다면?

- **FSL 공식 문서**: https://fsl.fmrib.ox.ac.uk/fsl/fslwiki
- **Emo-FiLM 논문**: [Morgenroth et al. (2025) Scientific Data](https://doi.org/10.1038/s41597-025-04803-5)
- **BEACON 종합 리포트**: `emofilm-ds004892-comprehensive-report.md`

---

> **작성**: Claude (with Bogyeom)
> **목적**: fMRI 전처리 초보자를 위한 Emo-FiLM 데이터 가이드
