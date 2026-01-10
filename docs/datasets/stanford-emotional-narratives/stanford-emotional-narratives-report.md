# Stanford Emotional Narratives fMRI Dataset (ds006111) Analysis Report

> 작성일: 2025-12-30
> 작성자: Claude (with Bogyeom)
> 목적: BEACON 벤치마크용 Stanford Emotional Narratives 데이터셋 분석, 전처리 전략, Task 제안

---

## 1. 개괄 설명

| 항목 | 내용 |
|------|------|
| **Dataset Name** | Stanford Emotional Narratives fMRI Dataset |
| **OpenNeuro ID** | [ds006111](https://openneuro.org/datasets/ds006111/versions/1.0.0) |
| **DOI** | 10.18112/openneuro.ds006111.v1.0.0 |
| **License** | CC0 (Public Domain) |
| **Publication** | Nature Communications 2025 |
| **Paper DOI** | [10.1038/s41467-025-59931-8](https://doi.org/10.1038/s41467-025-59931-8) |

### 데이터 위치

| 구분 | 경로 |
|------|------|
| **Raw fMRI** | `/storage/connectome/kimbo/ds006111/` |
| **OSF Materials** | https://osf.io/cs3km/ |
| **SEND Repo** | [StanfordSocialNeuroscienceLab/SEND](https://github.com/StanfordSocialNeuroscienceLab/SEND) |

---

## 2. 연구팀 및 기관

| 저자 | 소속 |
|------|------|
| **Marianne C. Reddan** | Albert Einstein College of Medicine / Stanford University |
| **Desmond C. Ong** | University of Texas at Austin |
| **Tor D. Wager** | Dartmouth College |
| **Sonny Mattek** | Stanford University |
| **Isabella Kahhale** | University of Pittsburgh |
| **Jamil Zaki** | Stanford University (교신저자) |

**주요 소속**: Stanford Social Neuroscience Lab

---

## 3. 연구 개요

### 3.1 연구 질문

1. **핵심 질문**: 인간의 뇌가 동적인 사회적 신호를 타인의 감정 상태에 대한 추론으로 어떻게 변환하는가?
2. **Intent vs Inference**: 타인이 "실제로 느끼는 감정"(Intent)과 관찰자가 "추론하는 감정"(Inference)은 뇌에서 어떻게 표상되는가?
3. **공감 정확도**: 언제, 어떻게 Intent와 Inference의 신경 표상이 일치하는가?

### 3.2 핵심 개념

| 용어 | 정의 |
|------|------|
| **Target** | 감정적 사건을 설명하는 영상 속 주인공; 자신의 감정을 자가 평가 |
| **Observer** | fMRI 피험자; Target의 감정을 추론하며 평가 |
| **Intent** | Target의 자가 보고 감정 (실제 감정) |
| **Inference** | Observer가 추론한 Target의 감정 |
| **Empathic Accuracy** | Intent와 Inference의 시간적 일치도 |

---

## 4. 실험 패러다임

### 4.1 Task 설명 (empacc)

```
┌─────────────────────────────────────────────────────────────┐
│                   Empathic Accuracy Task                     │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Target: 감정적 사건을 설명하는 영상 녹화                      │
│          → 자신의 영상을 보며 감정 강도 자가 평가              │
│                                                              │
│  Observer (N=100): fMRI 촬영 중 Target 영상 시청             │
│          → 실시간으로 Target의 감정 강도 평가                  │
│                                                              │
│  평가 척도: Bipolar VAS (0-100)                              │
│           0 = 매우 부정적, 100 = 매우 긍정적                  │
│                                                              │
│  샘플링: 0.5초마다 → TR(2초)로 다운샘플링                     │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 자극 구조

| 항목 | 값 |
|------|-----|
| **총 영상 수** | 24개 |
| **고유 Target 수** | 19명 (일부 중복 출연) |
| **영상 길이** | 1-3분 각 |
| **감정 유형** | 12개 긍정 + 12개 부정 |
| **감각 조건** | Audiovisual(8) + Audio-only(8) + Visual-only(8) |
| **Run 구성** | 2 runs × 12 videos each |
| **ITI** | 4-12초 (fixation cross) |

### 4.3 Sensory Modality Conditions

```
Condition         Videos   Description
─────────────────────────────────────────
Audiovisual (AV)    8      소리 + 영상 모두 제공
Audio-only (A)      8      소리만 제공 (화면 블랭크)
Visual-only (V)     8      영상만 제공 (음소거)
─────────────────────────────────────────
Total              24      (실제 AV는 코딩 오류로 23개)
```

---

## 5. 피험자 정보

| 항목 | 값 |
|------|-----|
| **최종 N** | **100명** |
| **성별** | 59 여성, 37 남성, 4 무응답 |
| **평균 연령** | 25.23세 |
| **손잡이** | 모두 오른손잡이 |
| **모집 지역** | Stanford University 커뮤니티 |
| **제외** | 없음 (1명 기술 오류로 중복 시행 제거) |

### Subject ID 형식

5자리 숫자 형식: `sub-005`, `sub-007`, `sub-008`, ... `sub-144`

**참고**: Subject ID가 연속적이지 않음 (일부 번호 누락)

---

## 6. fMRI 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | GE Discovery MR750 3T |
| **Coil** | 32-channel Nova Medical |
| **Institution** | Stanford University (CNI) |
| **Software** | DV26.0_R02_1810.b |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **TR** | **2.0s** |
| **TE** | 25ms |
| **Flip Angle** | 77° |
| **Voxel Size** | **2.9mm isotropic** |
| **Matrix** | 80 × 80 × 46 |
| **TRs per Run** | 530 |
| **Run Duration** | ~17.7분 |
| **In-plane Acceleration** | 3× |

### 해부학적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | 3D T1-weighted BRAVO |
| **Voxel Size** | 0.9mm isotropic |
| **TR** | 7.26ms |
| **TE** | 2.792ms |
| **Flip Angle** | 12° |
| **TI** | 450ms |

---

## 7. 데이터 구조 분석

### 7.1 BIDS 구조

```
ds006111/
├── dataset_description.json
├── CHANGES
├── sub-XXX/
│   └── ses-1/
│       ├── anat/
│       │   └── sub-XXX_ses-1_run-01_T1w.json   # ⚠️ JSON only!
│       └── func/
│           ├── sub-XXX_ses-1_task-empacc_run-01_bold.nii.gz  ✅
│           ├── sub-XXX_ses-1_task-empacc_run-01_bold.json    ✅
│           ├── sub-XXX_ses-1_task-empacc_run-02_bold.nii.gz  ✅
│           └── sub-XXX_ses-1_task-empacc_run-02_bold.json    ✅
```

### 7.2 데이터 통계

| 항목 | 값 |
|------|-----|
| **총 피험자** | 100명 |
| **총 BOLD 파일** | 200개 (100 × 2 runs) |
| **데이터셋 크기** | ~25GB |
| **Run당 Shape** | (80, 80, 46, 530) |
| **총 TRs** | 106,000 (530 × 2 × 100) |

### 7.3 ⚠️ 중대 이슈: T1w NIfTI 파일 부재

```
문제 상황:
├── T1w JSON 파일: ✅ 존재 (메타데이터)
├── T1w NIfTI 파일: ❌ 없음!
└── fMRIPrep 실행: ❌ 불가능 (표준 파이프라인)

원인 추정:
- T1w 스캔은 수집됨 (JSON 메타데이터 존재)
- OpenNeuro 업로드 시 NIfTI 파일 누락 또는 의도적 제외

해결 방안:
1. 저자에게 T1w 파일 요청 (OSF 통해)
2. Template-based 전처리 사용
3. EPI-to-MNI direct normalization
```

---

## 8. 행동 데이터 구조

### 8.1 사용 가능한 행동 측정치

| 측정치 | 출처 | 시간 해상도 |
|--------|------|-------------|
| **Target Self-Ratings** | SEND/OSF | 0.5초 → 2초 (TR) |
| **Observer Inference Ratings** | fMRI 행동 | 0.5초 → 2초 (TR) |
| **Empathic Accuracy** | 계산 | 비디오당 또는 시점당 |
| **Video Condition** | 실험 설계 | 시행당 (AV/A/V) |
| **Video Valence** | 실험 설계 | 시행당 (긍정/부정) |

### 8.2 평가 척도

```
Bipolar Visual Analog Scale (VAS)
├── Range: 0-100
├── 0: 매우 부정적
├── 50: 중립
├── 100: 매우 긍정적
└── 샘플링: 500ms → 2000ms (TR로 다운샘플링)
```

### 8.3 행동 데이터 획득 방법

행동 데이터는 OpenNeuro ds006111에 **포함되어 있지 않음**. 별도 요청 필요:

1. **SEND GitHub**: https://github.com/StanfordSocialNeuroscienceLab/SEND
   - Google Form 작성 후 접근 가능
   - 포함: 추출 특성(AU, acoustic, linguistic), Target 자가평가, Observer 평가

2. **OSF Project**: https://osf.io/cs3km/
   - Nature Communications 논문 보충 자료
   - fMRI 정렬된 행동 데이터 포함 가능

---

## 9. 전처리 전략

### 9.1 문제: T1w 파일 없음

표준 fMRIPrep은 T1w가 필수이지만, 이 데이터셋에는 없음. 대안 전략 필요.

### 9.2 Option A: fMRIPrep Bold-Only Mode (권장)

fMRIPrep 23.0+에서 `--anat-derivatives` 또는 template-based 처리 지원:

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_send
#SBATCH --nodelist=node2
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=4:00:00
#SBATCH --array=1-100%8

SUBJECT=$(sed -n "${SLURM_ARRAY_TASK_ID}p" /storage/connectome/kimbo/ds006111/subjects.txt)

singularity run --cleanenv \
    -B /storage/connectome/kimbo/ds006111:/data:ro \
    -B /storage/connectome/kimbo/ds006111/derivatives:/out \
    -B /storage/connectome/kimbo/work/fmriprep_send:/work \
    -B /storage/connectome/kimbo/freesurfer_license.txt:/opt/freesurfer/license.txt \
    /storage/connectome/singularity_images/fmriprep-24.0.1.sif \
    /data /out participant \
    --participant-label ${SUBJECT} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --skip-bids-validation \
    --ignore slicetiming \
    --use-aroma \
    --bold2t1w-dof 12 \
    --skull-strip-template MNI152NLin2009cAsym \
    --nprocs 8 \
    --mem-mb 28000 \
    --work-dir /work/${SUBJECT}
```

**핵심 옵션**:
- `--skull-strip-template MNI152NLin2009cAsym`: T1w 없이 EPI에서 직접 skull stripping
- `--bold2t1w-dof 12`: Template 기반 정합

### 9.3 Option B: ANTs EPI-to-MNI Direct Registration

```python
# 커스텀 파이프라인 (nilearn + ANTs)
from nilearn.image import resample_to_img
from ants import registration

# 1. EPI mean 계산
# 2. EPI mean → MNI152 직접 정합 (ANTs SyN)
# 3. Motion correction
# 4. Confound regression
# 5. Smoothing
```

### 9.4 Option C: 저자에게 T1w 요청

OSF 프로젝트 또는 저자 이메일로 T1w 파일 요청. 가장 정확한 전처리를 위해 권장.

### 9.5 권장 전처리 파이프라인

```
1. Motion Correction (mcflirt/SPM realign)
2. EPI → MNI152 Direct Registration (ANTs or SPM)
3. Confound Regression:
   - 6 motion parameters + derivatives
   - aCompCor (CSF/WM mask에서 5 components)
   - FD scrubbing (threshold: 0.5mm)
4. Bandpass Filter: 0.01-0.1 Hz
5. Spatial Smoothing: FWHM 5mm
6. Output Space: MNI152NLin2009cAsym, 2mm resolution
```

---

## 10. 논문 핵심 분석

### 10.1 분석 방법론

두 개의 multivariate 모델을 LASSO-PCR로 학습:

```
┌────────────────────────────────────────────────────────────────┐
│            Two Multivariate Brain Models                        │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. Intent Model                                                │
│     ├── 입력: Observer 뇌 활동                                  │
│     ├── 출력: Target의 자가 보고 감정 (실제 감정)               │
│     └── 의미: "관찰자 뇌에서 타인의 실제 감정 해독"              │
│                                                                 │
│  2. Inference Model                                             │
│     ├── 입력: Observer 뇌 활동                                  │
│     ├── 출력: Observer의 추론 감정                              │
│     └── 의미: "관찰자 뇌에서 주관적 추론 해독"                   │
│                                                                 │
│  핵심 발견: 두 모델 예측이 일치할 때 = 높은 공감 정확도!          │
│            Intent-Inference alignment r = 0.64 (고정확)          │
│            Intent-Inference alignment r = 0.28 (저정확)          │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### 10.2 핵심 뇌 영역

#### Intent Model 특성 영역

| 영역 | 기능 |
|------|------|
| Right visual/anterior insular cortex | 감정 처리, 공감 |
| Right angular gyrus | 사회적 인지, 마음 이론 |
| Left posterior cingulate cortex | 자기참조, 기억 |
| Bilateral precuneus | 사회적 인지, 자기인식 |
| Bilateral superior frontal gyri | 실행 기능 |

#### Inference Model 특성 영역

| 영역 | 기능 |
|------|------|
| Bilateral cerebellum (crus) | 감정 조절, 사회 인지 |
| Precuneus | 자기인식, 사회적 추론 |
| Right primary somatosensory cortex | 신체 감각, 공감 |
| Right inferior frontal gyrus | 거울 뉴런, 모방 |
| Bilateral temporal pole | 사회적 지식, 감정 기억 |
| Bilateral anterior insular cortex | 내수용 감각, 공감 |

### 10.3 핵심 발견

1. **Intent와 Inference의 신경 표상은 부분적으로 구분됨**
2. **두 표상이 일치할 때 공감 정확도가 높음**
3. **심지어 부정확한 추론을 할 때도 Target의 실제 감정이 Observer 뇌에 인코딩됨**
4. **두 모델의 결합이 새로운 데이터에서 공감 정확도를 예측**

---

## 11. BEACON Task 제안

### 11.1 Task 카테고리 개요

| Task ID | Name | Type | 난이도 | Input | Output |
|---------|------|------|--------|-------|--------|
| BM-EA-INTENT | Intent Prediction | Timeseries | Hard | fMRI | Target ratings |
| BM-EA-INFER | Inference Prediction | Timeseries | Medium | fMRI | Observer ratings |
| BM-EA-ALIGN | Accuracy Classification | Scalar | Medium | fMRI | High/Low accuracy |
| BM-VALENCE | Valence Classification | Scalar | Easy | fMRI | Positive/Negative |
| BM-MODALITY | Modality Classification | Scalar | Medium | fMRI | AV/A/V |

---

### 11.2 Task 1: Intent Prediction (BM-EA-INTENT) ⭐ Flagship

**목표**: Observer 뇌 활동에서 Target이 실제로 느낀 감정을 예측

```yaml
# configs/benchmarks/BM-EA-INTENT.yaml
name: "Intent Prediction"
dataset: stanford_emotional
task_type: timeseries
input:
  modality: fmri
  preprocessing: roi  # Schaefer400 + Tian50
  temporal: per_TR
output:
  type: continuous
  dim: 1  # valence rating
  range: [0, 100]
metrics:
  primary: ccc  # Concordance Correlation Coefficient
  secondary: [mse, pearson_r]
split:
  strategy: subject_level
  test_size: 0.2
  cv_folds: 5
```

**과학적 의의**:
- "타인의 실제 감정을 뇌에서 해독할 수 있는가?"
- 진정한 공감 vs. 투사(projection)의 신경 기반 탐구

**예상 성능**:
| Model | CCC |
|-------|-----|
| Baseline (Ridge) | ~0.2-0.3 |
| Foundation (BrainJEPA/SwiFT) | ~0.4-0.5 |
| Human Benchmark | ~0.5 |

---

### 11.3 Task 2: Inference Prediction (BM-EA-INFER)

**목표**: Observer 뇌 활동에서 Observer 자신의 추론을 예측

```yaml
name: "Inference Prediction"
dataset: stanford_emotional
task_type: timeseries
input:
  modality: fmri
  preprocessing: roi
  temporal: per_TR
output:
  type: continuous
  dim: 1
metrics:
  primary: ccc
```

**과학적 의의**:
- Observer의 주관적 경험 해독
- Intent보다 쉬워야 함 (자신의 표상이므로)

**예상 성능**:
| Model | CCC |
|-------|-----|
| Baseline | ~0.3-0.4 |
| Foundation | ~0.5-0.6 |

---

### 11.4 Task 3: Empathic Accuracy Classification (BM-EA-ALIGN)

**목표**: 주어진 영상에서 Observer가 높은/낮은 공감 정확도를 보였는지 분류

```yaml
name: "Empathic Accuracy Classification"
dataset: stanford_emotional
task_type: classification
input:
  modality: fmri
  preprocessing: roi
  aggregation: per_video  # 영상 평균
output:
  type: binary
  classes: [low_accuracy, high_accuracy]
metrics:
  primary: accuracy
  secondary: [auc, f1]
```

**샘플 수**: 100 subjects × 24 videos = 2,400 samples

**과학적 의의**:
- 공감 성공/실패의 신경 시그니처 식별
- 임상적 응용 가능성 (자폐, 사이코패스 등)

---

### 11.5 Task 4: Valence Classification (BM-VALENCE)

**목표**: 영상 내용이 긍정적인지 부정적인지 분류

```yaml
name: "Valence Classification"
dataset: stanford_emotional
task_type: classification
input:
  modality: fmri
  aggregation: per_video
output:
  type: binary
  classes: [negative, positive]
metrics:
  primary: accuracy
```

**균형**: 12 긍정 + 12 부정 = 완벽한 균형

**과학적 의의**:
- 기본적인 affective computing 벤치마크
- 다른 affective 데이터셋과 비교 가능

---

### 11.6 Task 5: Sensory Modality Classification (BM-MODALITY)

**목표**: Observer가 audiovisual, audio-only, visual-only 중 어떤 조건을 봤는지 분류

```yaml
name: "Modality Classification"
dataset: stanford_emotional
task_type: classification
input:
  modality: fmri
  aggregation: per_video
output:
  type: multiclass
  num_classes: 3
  classes: [audiovisual, audio_only, visual_only]
metrics:
  primary: accuracy
```

**과학적 의의**:
- 다중 감각 통합의 신경 기전
- Modality-specific 처리 패턴 식별

---

### 11.7 Task 우선순위 (BEACON 적합성)

| 우선순위 | Task | 이유 |
|----------|------|------|
| **1** | BM-VALENCE | 쉬운 baseline, 다른 데이터셋과 비교 가능 |
| **2** | BM-EA-ALIGN | 독특한 벤치마크, 임상 응용 가능 |
| **3** | BM-EA-INTENT | Flagship task, 논문 핵심 재현 |
| **4** | BM-MODALITY | 다중 감각 연구 확장 |
| **5** | BM-EA-INFER | Intent와 비교 분석용 |

---

## 12. BEACON 2-Axis 확장 제안

### 12.1 새로운 Task 차원: Social Cognition

```
기존 Taxonomy:
  Target: Demographic → Perceptual → Semantic → Affective → Narrative

확장 제안:
  Target: Demographic → Perceptual → Semantic → Affective → Social → Narrative
                                                              ↑
                                                  (Empathic Accuracy,
                                                   Intent/Inference)
```

### 12.2 Social Cognition 카테고리 정의

| Sub-category | 정의 | 예시 Task |
|--------------|------|-----------|
| **Empathy** | 타인의 감정 상태 추론 정확도 | EA-INTENT, EA-INFER |
| **Theory of Mind** | 타인의 믿음/의도 추론 | (미래 확장) |
| **Emotional Contagion** | 감정 전이 정도 | (미래 확장) |

---

## 13. 다른 데이터셋과의 비교

### 13.1 Naturalistic fMRI 데이터셋 비교

| 데이터셋 | N | Stimuli | 언어 | 특징 |
|----------|---|---------|------|------|
| **Stanford Emotional (이것)** | 100 | 감정 자서전 | EN | 공감 정확도, Intent/Inference |
| Mr. Bean | 65 | 코미디 영화 | 비언어 | Scrambled narrative |
| Sherlock | 16 | 드라마 | EN | Recall, 표준 narrative |
| Love Playlist | 24 | 웹드라마 | KO | Social memory |
| Le Petit Prince | 345 | 오디오북 | EN/CN/FR | 다국어, 음성 prosody |

### 13.2 공감/감정 fMRI 데이터셋 비교

| 데이터셋 | N | Task | 자극 유형 | 행동 데이터 |
|----------|---|------|-----------|-------------|
| **Stanford Emotional** | 100 | 연속 평가 | 자서전 영상 | Intent + Inference ratings |
| EmpaToM | ~40 | 영상 + 질문 | 감정 영상 | 공감/ToM 질문 응답 |
| IAPS/IADS | Varies | 수동 시청 | 정적 이미지/소리 | 각성/쾌 평가 |

### 13.3 Stanford Emotional의 독특한 강점

1. **큰 샘플**: N=100으로 naturalistic fMRI 중 최대 규모
2. **연속 행동 데이터**: TR 단위 감정 평가
3. **이중 표상**: Intent (실제) + Inference (추론) 분리 가능
4. **다중 감각 조건**: AV/A/V 조건으로 modality 효과 분석
5. **공감 정확도**: Ground truth가 있는 empathy 데이터

---

## 14. 한계점 및 주의사항

### 14.1 데이터 한계

| 문제 | 영향 | 해결책 |
|------|------|--------|
| **T1w 없음** | 표준 fMRIPrep 불가 | Template-based 전처리 |
| **행동 데이터 별도** | BIDS에 미포함 | SEND/OSF에서 별도 획득 |
| **영어 자극** | 언어 특수성 | 다국어 확장 어려움 |

### 14.2 분석 한계

| 문제 | 영향 | 해결책 |
|------|------|--------|
| **영상 길이 가변** | 1-3분으로 다양 | TR 수 정규화 또는 padding |
| **피험자 내 상관** | 24 videos/subject | Leave-subject-out CV |
| **클래스 균형** | AV/A/V = 8/8/8 | 균형 유지됨 |

### 14.3 재현성

```
⚠️ 주의사항

1. 행동 데이터 정렬:
   - 0.5초 샘플링 → 2초 TR 다운샘플링 방법 확인 필요
   - 영상 시작/끝 시점 매칭

2. 전처리 일관성:
   - T1w 없이 전처리 → 저자 결과와 차이 가능
   - Template 선택이 결과에 영향

3. 모델 재현:
   - LASSO-PCR 파라미터 확인
   - Leave-one-subject-out CV 방식
```

---

## 15. 실행 계획

### Phase 1: 데이터 준비 (Week 1)

- [ ] 저자에게 T1w 파일 요청 (OSF 통해)
- [ ] SEND 접근 신청 (Google Form)
- [ ] 행동 데이터 획득 및 fMRI 정렬
- [ ] Subject 목록 및 QC 체크리스트 작성

### Phase 2: 전처리 (Week 1-2)

- [ ] fMRIPrep template-based 스크립트 작성
- [ ] `/storage/connectome/kimbo/ds006111/derivatives/` 생성
- [ ] node2에서 전처리 실행
- [ ] QC: motion, registration, temporal SNR

### Phase 3: BEACON Dataset 구현 (Week 2-3)

```python
# beacon/datasets/stanford_emotional.py
@Registry.register_dataset("stanford_emotional")
class StanfordEmotionalDataset(BaseDataset):
    """Stanford Emotional Narratives fMRI Dataset."""

    def __init__(
        self,
        data_dir: str,
        behavioral_dir: str,
        language: str = "EN",
        sensory_condition: Optional[str] = None,  # 'AV', 'A', 'V', or None (all)
    ):
        self.behavioral = self._load_behavioral(behavioral_dir)
        # ...

    def _load_behavioral(self, behavioral_dir):
        """Load intent and inference ratings aligned to TRs."""
        # ...
```

### Phase 4: Task 구현 (Week 3)

- [ ] `IntentPredictionTask` 구현
- [ ] `InferencePredictionTask` 구현
- [ ] `EmpathicAccuracyTask` 구현
- [ ] `ValenceClassificationTask` 구현
- [ ] `ModalityClassificationTask` 구현

### Phase 5: Baseline 평가 (Week 3-4)

- [ ] Ridge regression 실행
- [ ] PCA + Ridge 실행
- [ ] SVM (classification tasks) 실행
- [ ] 결과 문서화

### Phase 6: Foundation Model 평가 (Week 4-5)

- [ ] BrainJEPA (ROI input) 평가
- [ ] SwiFT (Voxel input) 평가
- [ ] NeuroMamba (Voxel input) 평가
- [ ] 비교 분석 및 보고서 작성

---

## 16. 결론 및 권장사항

### Stanford Emotional Dataset의 BEACON 가치

| 장점 | 설명 |
|------|------|
| **1. 최대 샘플** | N=100으로 naturalistic fMRI 중 최대 |
| **2. 독특한 Task** | 공감 정확도 = Intent-Inference alignment |
| **3. 연속 행동 데이터** | TR 단위 감정 평가로 timeseries task 가능 |
| **4. 다중 조건** | AV/A/V로 modality 효과 분석 |
| **5. 과학적 가치** | 사회 인지, 공감의 신경 기전 규명 |

### 주요 Challenge

| Challenge | 해결 방안 |
|-----------|-----------|
| T1w 파일 없음 | Template-based 전처리 |
| 행동 데이터 별도 | SEND/OSF에서 획득 |
| 영상 길이 가변 | 정규화 또는 per-video 집계 |

### 권장 사용 방식

| 목적 | 권장 Task |
|------|-----------|
| **Affective 기초** | BM-VALENCE (긍정/부정 분류) |
| **Social Cognition** | BM-EA-ALIGN (공감 정확도 분류) |
| **Flagship Challenge** | BM-EA-INTENT (Intent timeseries 예측) |
| **Multimodal** | BM-MODALITY (AV/A/V 분류) |

### 다음 단계

1. **저자 연락** → T1w 파일 및 정렬된 행동 데이터 요청
2. **전처리 파이프라인** → Template-based fMRIPrep 설정
3. **Dataset 클래스** → beacon/datasets/stanford_emotional.py 구현
4. **Task 구현** → 5개 Task 클래스 작성
5. **Baseline 평가** → Ridge, PCA-Ridge, SVM

---

## Sources

- [Nature Communications Paper](https://www.nature.com/articles/s41467-025-59931-8)
- [PMC Full Text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12238612/)
- [OpenNeuro ds006111](https://openneuro.org/datasets/ds006111/versions/1.0.0)
- [SEND GitHub Repository](https://github.com/StanfordSocialNeuroscienceLab/SEND)
- [OSF Project](https://osf.io/cs3km/)
- [arXiv: SEND Dataset Paper](https://arxiv.org/abs/1912.05008)

---

#beacon #stanford #emotional #empathy #send #fmriprep #dataset #naturalistic #social-cognition #2025-12-30
