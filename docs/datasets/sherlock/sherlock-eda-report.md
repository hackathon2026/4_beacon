# Sherlock Dataset - EDA Report

> 작성일: 2026-01-05
> 목적: BEACON 벤치마크용 데이터셋 분석
> 데이터셋: OpenNeuro ds001132

---

## 1. Quick Reference Card

| 항목 | 값 |
|------|-----|
| **OpenNeuro ID** | ds001132 |
| **N** | 16명 |
| **TR** | 1.5s |
| **언어** | British English |
| **자극 유형** | Video (영화) |
| **핵심 Annotation** | Scene (50개), Arousal, Valence |
| **fMRIPrep 상태** | ✅ 완료 (16/16) |

### BEACON Task 적합성

| Task Type | 가능 여부 | 근거 |
|-----------|----------|------|
| Scalar (Demographic) | ❌ 불가 | participants.tsv 없음 (성별/연령 정보 없음) |
| Scalar (Behavioral) | ⚠️ 제한적 | Scene classification (50-class) 가능 |
| Timeseries | ✅ 가능 | Arousal, Valence (Ke et al. 2025) |
| Event | ✅ 가능 | Scene boundary detection |

### 즉시 사용 가능한 Task
1. **BM-AROUSAL**: Arousal timeseries prediction (외부 annotation 필요)
2. **BM-EVENT-BOUNDARY**: Scene boundary detection (README annotation)

### 추가 작업 필요한 Task
1. **BM-VALENCE**: Valence prediction (이유: 낮은 예측 가능성, Ke et al. 2025)
2. **BM-SCENE**: Scene classification (이유: 50-class, N=16으로 과적합 위험)

---

## 2. Dataset Overview

### 기본 정보

| 항목 | 값 |
|------|-----|
| Dataset Name | Sherlock Movie Watching Dataset |
| OpenNeuro ID | ds001132 |
| DOI | 10.18112/openneuro.ds001132.v1.0.0 |
| 논문 | Chen et al. (2017) Nature Neuroscience |
| 라이선스 | CC0 (Public Domain) |
| BIDS Version | 1.0.2 |

### 데이터 위치

| 구분 | 경로 |
|------|------|
| Raw | `/storage/connectome/kimbo/Sherlock/` |
| Derivatives | `/storage/connectome/kimbo/Sherlock/derivatives/` |
| Annotation (Scene) | README 파일 내 포함 |
| Annotation (Emotion) | GitHub: jinke828/AffectPrediction |

### 실험 설계

| 항목 | 값 |
|------|-----|
| 자극 | BBC Sherlock Episode 1 "A Study in Pink" (첫 50분) |
| Run 구성 | Part1 (~25분, 946 TRs) + Part2 (~25분, 1030 TRs) |
| 추가 Task | Free Recall (스캐너 내 자유 회상) |
| 총 스캔 시간 | ~50분 (Movie) + 가변 (Recall) |
| Scene 수 | 50개 (Part1: 27, Part2: 23) |

### fMRI 파라미터

| 파라미터 | 값 |
|----------|-----|
| Scanner | Siemens Skyra 3T |
| TR | **1.5s** |
| TE | 28ms |
| Flip Angle | 64° |
| Output Space | MNI152NLin2009cAsym |
| Resolution | 2mm isotropic |

---

## 3. Data Availability Check

### 파일 존재 확인

| 파일 유형 | 기대 개수 | 실제 개수 | 상태 |
|----------|----------|----------|------|
| Raw BOLD (Part1) | 16 | 16 | ✅ |
| Raw BOLD (Part2) | 16 | 16 | ✅ |
| Raw BOLD (Recall) | 16 | 16 | ✅ |
| T1w NIfTI | 16 | 16 | ✅ |
| Preprocessed BOLD | 48 (16×3) | 48 | ✅ |
| fMRIPrep HTML | 16 | 16 | ✅ |
| participants.tsv | 1 | 0 | ❌ **없음** |
| Scene annotation | 1 | 1 (README) | ✅ |

### fMRI 파일 Shape

| Task | Shape (x, y, z, t) | TRs (원본) | TRs (cropped) |
|------|-------------------|-----------|---------------|
| Part1 | (97, 115, 97, 973) | 973 | **946** |
| Part2 | (97, 115, 97, 1061) | 1061 | **1030** |
| Recall | (97, 115, 97, T) | 가변 | 피험자별 상이 |

### 결측 현황

| 유형 | 영향받는 피험자 | 벤치마크 영향 |
|------|----------------|---------------|
| participants.tsv 없음 | 전체 16명 | **BM-SEX, BM-AGE 불가** |
| 원본 논문 Subject 1 제외 | - | OpenNeuro에는 16명만 공개 |

### 해결 필요 이슈

- [x] fMRIPrep 전처리 완료
- [ ] **Cropping 필수**: 각 피험자별로 시작/끝 TRs를 crop해야 scene timestamp 일치
- [ ] **외부 Annotation 다운로드**: Arousal/Valence 데이터 (GitHub)
- [ ] Demographic 정보 부재로 인한 Task 제한 인지

---

## 4. BEACON Task Mapping

### 2-Axis Taxonomy 기준

**Axis 1: Output Type**
- Scalar: fMRI 전체 → 단일 값
- Timeseries: fMRI → TR별 연속값
- Event: fMRI → sparse discrete 이벤트

**Axis 2: Target Complexity**
- Demographic: stable trait (이 데이터셋에서 불가)
- Perceptual: low-level features
- Affective: emotion/feeling (Arousal, Valence)
- Narrative: story structure (Scene boundary)

### 이 데이터셋의 Task Grid

|  | Scalar | Timeseries | Event |
|--|--------|------------|-------|
| **Demographic** | ❌ 불가 (데이터 없음) | - | - |
| **Perceptual** | - | ⚠️ (Pliers 자동 추출 필요) | - |
| **Affective** | - | ✅ Arousal, ⚠️ Valence | - |
| **Narrative** | ⚠️ Scene (50-class) | - | ✅ Event boundary |

### Task별 상세

#### Task 1: BM-AROUSAL (Timeseries / Affective)

| 항목 | 값 |
|------|-----|
| Target | Arousal rating (연속) |
| Input | fMRI timeseries |
| Annotation 파일 | `sherlock_arousal.mat` (GitHub) |
| 출처 | Ke et al. (2025) PLOS Computational Biology |
| 시간 정렬 필요 | Yes |
| 구현 난이도 | Medium |
| 상태 | ✅ 가능 (외부 annotation 필요) |
| 기존 Baseline | CPM r ≈ 0.27-0.58 |

**과학적 의미**:
- Arousal은 정서적 강도(emotional intensity)
- fMRI dynamic connectivity로 예측 가능 (Ke et al. 2025)
- Arousal ISC (Sherlock): r = 0.502

#### Task 2: BM-VALENCE (Timeseries / Affective)

| 항목 | 값 |
|------|-----|
| Target | Valence rating (연속) |
| Input | fMRI timeseries |
| Annotation 파일 | `sherlock_valence.mat` (GitHub) |
| 출처 | Ke et al. (2025) |
| 시간 정렬 필요 | Yes |
| 구현 난이도 | Hard |
| 상태 | ⚠️ 추가 작업 필요 |
| 불가/추가작업 이유 | 예측 어려움 (Ke et al.에서 generalization 실패) |

**주의**: Valence는 Arousal과 달리 예측이 어려움 (다른 영화로 일반화 실패)

#### Task 3: BM-EVENT-BOUNDARY (Event / Narrative)

| 항목 | 값 |
|------|-----|
| Target | Scene boundary (binary) |
| Input | fMRI timeseries |
| Annotation 파일 | README (50 scenes onset/offset) |
| 출처 | Chen et al. (2017), Baldassano et al. (2017) |
| 시간 정렬 필요 | Yes (cropping 필수) |
| 구현 난이도 | Medium |
| 상태 | ✅ 가능 |
| 기존 Baseline | HMM (BrainIAK) |

**과학적 의미**:
- Event segmentation은 narrative 이해의 핵심
- Angular Gyrus, PCC에서 event boundary 탐지
- Baldassano et al. (2017) Neuron에서 상세 분석

#### Task 4: BM-SCENE (Scalar / Narrative) - 제한적

| 항목 | 값 |
|------|-----|
| Target | Scene ID (50 classes) |
| Input | fMRI segment (scene 단위 평균) |
| Annotation 파일 | README |
| 시간 정렬 필요 | Yes |
| 구현 난이도 | Hard |
| 상태 | ⚠️ 추가 작업 필요 |
| 불가/추가작업 이유 | N=16으로 50-class 분류 어려움 |

### Task 우선순위

| 우선순위 | Task | 이유 |
|----------|------|------|
| 1 | **BM-AROUSAL** | 검증된 baseline (CPM), 높은 ISC, 외부 annotation 공개 |
| 2 | **BM-EVENT-BOUNDARY** | 데이터셋 특화, README에 annotation 포함 |
| 3 | BM-VALENCE | 과학적 가치 있지만 예측 어려움 |
| 4 | BM-SCENE | N수 제한으로 실용성 낮음 |

---

## 5. Annotation Deep Dive

### 사용 가능한 Annotation 목록

| Annotation | 파일 | 형식 | 시간 해상도 | BEACON Task |
|------------|------|------|-------------|-------------|
| Scene | README | Text (표) | TR 단위 | Event boundary |
| Arousal | sherlock_arousal.mat | MAT | 연속 | Timeseries |
| Valence | sherlock_valence.mat | MAT | 연속 | Timeseries |
| Recall | README | Text (표) | TR 단위 | (고급 task) |

### Annotation별 상세

---

#### 5.1 Scene Annotation (README)

##### 기본 정보

| 항목 | 값 |
|------|-----|
| 파일 | `/storage/connectome/kimbo/Sherlock/README` |
| 형식 | Plain text (표) |
| 시간 해상도 | TR 단위 |
| Scene 수 | 50개 (Part1: 27, Part2: 23) |

##### 데이터 구조

**Movie Part1 (27 scenes)**:
| Scene | Onset (TR) | Offset (TR) | Duration (TRs) |
|-------|-----------|------------|----------------|
| 1 | 1 | 26 | 26 |
| 2 | 27 | 35 | 9 |
| ... | ... | ... | ... |
| 27 | 892 | 945 | 54 |

**Movie Part2 (23 scenes)**:
| Scene | Onset (TR) | Offset (TR) | Duration (TRs) |
|-------|-----------|------------|----------------|
| 1 | 1 | 25 | 25 |
| 2 | 27 | 69 | 43 |
| ... | ... | ... | ... |
| 23 | 1001 | 1030 | 30 |

##### 기술 통계

| 통계량 | Part1 | Part2 |
|--------|-------|-------|
| Total TRs | 946 | 1030 |
| Scene 수 | 27 | 23 |
| 평균 scene 길이 | ~35 TRs (~53s) | ~45 TRs (~67s) |
| Total duration | ~24분 | ~26분 |

##### BEACON Task 변환

```
이 Annotation → BEACON Task: BM-EVENT-BOUNDARY
Output Type: Event
Target Complexity: Narrative

변환 방법:
1. Scene onset을 event boundary로 변환
2. Binary vector: boundary=1, within-scene=0
```

##### 과학적 의미

```
정의: 연구자가 수동으로 segmentation한 narrative scene 단위
뇌과학적 의미:
- Event segmentation은 뇌가 연속적 경험을 discrete unit으로 분절
- Angular gyrus, posterior medial cortex에서 event boundary에 반응
- Baldassano et al. (2017): HMM으로 neural event boundary 탐지
```

---

#### 5.2 Arousal Rating (Ke et al. 2025)

##### 기본 정보

| 항목 | 값 |
|------|-----|
| 파일 | `sherlock_arousal.mat` (GitHub) |
| 형식 | MATLAB (.mat) |
| 시간 해상도 | 연속 (영화 재생 시간) |
| 수집 방식 | Slider rating during movie watching |
| 평정자 | 별도 120명 (fMRI 참가자 아님) |

##### 수집 방법

```
- 4개 조건: Sherlock/FNL × Arousal/Valence
- 각 조건당 30명
- 영화 시청 중 연속 slider rating
- 질문: "How aroused are you feeling?" (1-9점)
- fMRI 참가자 16명의 rating이 아님 (group-average 방식)
```

##### 기술 통계 (Ke et al. 2025 논문 기준)

| 통계량 | 값 |
|--------|-----|
| ISC (Arousal) | r = 0.502 |
| 유의한 쌍 비율 | 높음 |
| CPM 예측 | r ≈ 0.27-0.58 |

##### BEACON Task 변환

```
이 Annotation → BEACON Task: BM-AROUSAL
Output Type: Timeseries
Target Complexity: Affective

변환 방법:
1. MAT 파일에서 arousal timeseries 추출
2. TR 단위로 다운샘플링 (영화 시간 → fMRI TR)
3. HRF convolution (optional)
```

##### 과학적 의미

```
정의: Russell의 Circumplex Model에서 vertical axis
- 정서적 강도 (emotional intensity)
- 높은 arousal: 흥분, 긴장, 두려움
- 낮은 arousal: 평온, 졸림, 우울

뇌과학적 의미:
- Arousal은 dynamic functional connectivity로 예측 가능
- Sensory cortex + frontal areas (arousal network)
- Engagement network과 61% 중첩
```

---

#### 5.3 Valence Rating (Ke et al. 2025)

##### 기본 정보

| 항목 | 값 |
|------|-----|
| 파일 | `sherlock_valence.mat` (GitHub) |
| 형식 | MATLAB (.mat) |
| 시간 해상도 | 연속 |
| 수집 방식 | Slider rating |
| 평정자 | 별도 30명 |

##### 기술 통계 (Ke et al. 2025 논문 기준)

| 통계량 | 값 |
|--------|-----|
| ISC (Valence) | r = 0.700 |
| CPM 예측 | **Generalization 실패** |

##### 주의사항

```
Ke et al. (2025) 핵심 발견:
- Arousal은 다른 영화로 일반화 가능
- Valence는 일반화 실패 → 예측 어려움

해석:
- Valence는 개인차가 큼
- fMRI에서 직접 예측하기 어려운 target
- BM-VALENCE는 도전적인 task (hard difficulty)
```

---

#### 5.4 Recall Scene Mapping (README)

##### 기본 정보

| 항목 | 값 |
|------|-----|
| 파일 | `/storage/connectome/kimbo/Sherlock/README` |
| 형식 | Plain text (피험자별 표) |
| 시간 해상도 | TR 단위 |
| 특징 | 피험자마다 다른 scene coverage |

##### 데이터 구조

각 피험자별로:
- 어떤 movie scene을 recall했는지
- recall의 onset/offset (TR)
- 모든 피험자가 모든 scene을 recall하지 않음

예시 (Subject 1):
| Scene | Recall Onset | Recall Offset |
|-------|-------------|--------------|
| 2 | 2 | 7 |
| 3 | 8 | 11 |
| 5 | 12 | 17 |
| ... | ... | ... |

##### BEACON Task 변환

```
고급 Task: Memory Reinstatement Prediction
Output Type: Scalar (correlation) 또는 Timeseries
Target Complexity: Memory/Narrative

이 task는 복잡함:
1. Movie watching 시의 pattern 추출
2. Recall 시의 pattern 추출
3. Scene별 pattern similarity 계산
4. 모델이 reinstatement를 예측하는지 평가

현재 구현 우선순위: 낮음 (Tier 3)
```

---

## 6. fMRI-Annotation Alignment

### 시간 해상도 변환

| 데이터 | 원본 해상도 | 변환 방법 | 결과 해상도 |
|--------|------------|----------|-------------|
| fMRI | TR = 1.5s | 기준 | TR |
| Scene annotation | TR 단위 | 직접 사용 | TR |
| Arousal/Valence | 연속 (ms) | 다운샘플링 | TR |

### Cropping 정보 (핵심!)

**Movie Part1** - 모든 피험자 동일 결과: **946 TRs**

| Subject | Crop from beginning | Crop from end |
|---------|--------------------:|-------------:|
| 1-3, 5-16 | 20 | 3-8 |
| 4 | 6 | 13 |

**Movie Part2** - 모든 피험자 동일 결과: **1030 TRs**

| Subject | Crop from beginning | Crop from end |
|---------|--------------------:|-------------:|
| 1-3, 5-16 | 20 | 4-11 |
| 4 | 6 | 5 |

### 변환 코드

```python
import numpy as np

# Subject별 cropping 정보
CROP_INFO_PART1 = {
    1: (20, 7), 2: (20, 7), 3: (20, 6), 4: (6, 13),
    5: (20, 8), 6: (20, 7), 7: (20, 6), 8: (20, 5),
    9: (20, 4), 10: (20, 6), 11: (20, 3), 12: (20, 5),
    13: (20, 5), 14: (20, 6), 15: (20, 3), 16: (20, 5)
}

CROP_INFO_PART2 = {
    1: (20, 11), 2: (20, 7), 3: (20, 7), 4: (6, 5),
    5: (20, 7), 6: (20, 7), 7: (20, 10), 8: (20, 7),
    9: (20, 8), 10: (20, 8), 11: (20, 6), 12: (20, 7),
    13: (20, 6), 14: (20, 4), 15: (20, 4), 16: (20, 6)
}

def crop_fmri(fmri_data, subject_id, task='part1'):
    """
    fMRI 데이터를 scene timestamp에 맞게 crop

    Args:
        fmri_data: (x, y, z, T) 4D array
        subject_id: int (1-16)
        task: 'part1' or 'part2'

    Returns:
        cropped fMRI: (x, y, z, T_cropped)
    """
    if task == 'part1':
        crop_start, crop_end = CROP_INFO_PART1[subject_id]
        expected_length = 946
    else:
        crop_start, crop_end = CROP_INFO_PART2[subject_id]
        expected_length = 1030

    if crop_end > 0:
        cropped = fmri_data[..., crop_start:-crop_end]
    else:
        cropped = fmri_data[..., crop_start:]

    assert cropped.shape[-1] == expected_length, \
        f"Expected {expected_length} TRs, got {cropped.shape[-1]}"

    return cropped
```

### Scene Boundary 추출 코드

```python
def get_scene_boundaries(task='part1'):
    """
    Scene onset을 binary boundary vector로 변환

    Returns:
        boundaries: (T,) binary array (1=boundary, 0=within-scene)
    """
    # Part1 scene onsets (from README)
    PART1_ONSETS = [1, 27, 36, 56, 88, 110, 132, 145, 158, 174,
                   194, 206, 227, 315, 364, 400, 508, 527, 536,
                   616, 635, 643, 680, 700, 749, 873, 892]

    # Part2 scene onsets
    PART2_ONSETS = [1, 27, 71, 131, 146, 195, 276, 344, 414,
                   491, 525, 636, 672, 730, 748, 758, 791,
                   815, 860, 877, 914, 962, 1001]

    if task == 'part1':
        onsets = PART1_ONSETS
        n_trs = 946
    else:
        onsets = PART2_ONSETS
        n_trs = 1030

    boundaries = np.zeros(n_trs)
    for onset in onsets:
        if onset <= n_trs:
            boundaries[onset - 1] = 1  # 0-indexed

    return boundaries
```

### Arousal Alignment 코드 (예시)

```python
import scipy.io as sio

def load_and_align_arousal(mat_file, task='part1', tr=1.5):
    """
    Arousal MAT 파일을 fMRI TR에 정렬

    Note: 실제 MAT 파일 구조 확인 필요
    """
    data = sio.loadmat(mat_file)
    # MAT 파일 구조에 따라 수정 필요
    arousal_raw = data['arousal']  # 예시

    # 원본 sampling rate 확인 필요
    # 다운샘플링 수행
    if task == 'part1':
        n_trs = 946
    else:
        n_trs = 1030

    # Linear interpolation으로 다운샘플링
    x_orig = np.linspace(0, 1, len(arousal_raw))
    x_new = np.linspace(0, 1, n_trs)
    arousal_aligned = np.interp(x_new, x_orig, arousal_raw)

    return arousal_aligned
```

### 정렬 검증 (Sanity Check)

```python
from scipy.stats import pearsonr

def validate_alignment(fmri_roi_ts, annotation_ts):
    """
    정렬이 올바른지 확인

    예상:
    - Scene boundary에서 neural activity 변화 있어야 함
    - Arousal과 limbic/sensory areas 상관 있어야 함
    """
    r, p = pearsonr(fmri_roi_ts, annotation_ts)
    print(f"Correlation: r={r:.3f}, p={p:.4f}")

    # r < 0.05이면 정렬 오류 의심
    if abs(r) < 0.05:
        print("Warning: Very low correlation - check alignment!")

    return r, p
```

---

## 7. Preprocessing Configuration

### fMRIPrep 설정 (완료됨)

```bash
singularity run fmriprep-23.2.1.sif \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --fs-no-reconall \
    --ignore fieldmaps \
    --nprocs 8 \
    --omp-nthreads 4 \
    --mem-mb 30000 \
    --skip_bids_validation
```

### 데이터셋 특화 설정

| 옵션 | 이 데이터셋 설정 | 이유 |
|------|-----------------|------|
| SDC | `--ignore fieldmaps` | PhaseEncodingDirection 없음 |
| FreeSurfer | `--fs-no-reconall` | 시간 절약 |
| Output space | `MNI152NLin2009cAsym:res-2` | BEACON 표준 |

### BEACON Preprocessing

| Model | Input | Preprocessor |
|-------|-------|--------------|
| Brain-JEPA | (450, T) ROI | ROIExtractor |
| SwiFT, NeuroMamba | (96, 96, 96, T) Voxel | VoxelResampler |
| Ridge baseline | Flattened | ROI mean or Voxel PCA |

### 기술적 한계

| 한계 | 영향 | 대응 |
|------|------|------|
| PhaseEncodingDirection 없음 | SDC 불가 | `--ignore fieldmaps` |
| SliceTiming 없음 | STC 제한적 | fMRIPrep 자동 추정 |
| N수 적음 (16명) | 통계적 power 낮음 | Cross-validation 주의 |
| **Cropping 필요** | Scene 정렬 불일치 | 후처리로 crop |

### 예상 소요 시간 (완료됨)

| 단계 | Subject당 | 전체 |
|------|----------|------|
| fMRIPrep | ~2-3h | ~8-12h (완료) |
| BEACON preprocessing | ~10min | ~3h |
| Cropping | ~1min | ~20min |

---

## 8. Implementation Checklist

### Phase 1: 데이터 준비

- [x] 데이터 다운로드 완료
- [ ] BIDS validation (skip - 이미 검증된 데이터셋)
- [x] fMRIPrep 전처리 완료 (16/16)
- [ ] QC 확인 (fMRIPrep HTML 리포트)
- [ ] **Cropping 적용** (scene alignment용)

### Phase 2: Annotation 준비

- [ ] Arousal MAT 파일 다운로드 (`jinke828/AffectPrediction`)
- [ ] Valence MAT 파일 다운로드
- [ ] MAT 파일 구조 확인 및 로딩 코드 작성
- [ ] Scene boundary 추출 코드 작성 (README → numpy array)
- [ ] Recall scene mapping 추출 (optional)

### Phase 3: Dataset 클래스 구현

```python
# beacon/datasets/sherlock.py (예정)

@Registry.register_dataset("sherlock")
class SherlockDataset(BaseDataset):
    def __init__(self, data_dir, crop=True):
        self.data_dir = data_dir
        self.crop = crop

    def get_subjects(self) -> List[str]:
        return [f"sub-{i:02d}" for i in range(1, 17)]

    def get_fmri(self, subject_id, task='part1'):
        # Load and optionally crop
        pass

    def get_metadata(self) -> pd.DataFrame:
        # participants.tsv 없음 - 빈 DataFrame 반환
        return pd.DataFrame({'subject': self.get_subjects()})

    def get_scene_annotation(self, task='part1'):
        # README에서 추출한 scene onset/offset
        pass

    def get_arousal(self, task='part1'):
        # External annotation (Ke et al.)
        pass
```

- [ ] Dataset 클래스 작성
- [ ] `get_fmri()` 구현 (with cropping)
- [ ] `get_scene_annotation()` 구현
- [ ] `get_arousal()` 구현

### Phase 4: Task 구현

- [ ] **BM-AROUSAL** 구현 (Timeseries × Affective)
- [ ] **BM-EVENT-BOUNDARY** 구현 (Event × Narrative)
- [ ] Baseline (Ridge) 실행 및 결과 확인
- [ ] eval.yaml 생성 확인

### Phase 5: 검증

- [ ] Baseline 결과가 합리적인지 확인
  - Arousal: r > 0.1 예상
  - Event boundary: F1 > 0.3 예상
- [ ] 다른 데이터셋 결과와 비교

---

## 9. 요약

### 강점

1. **Naturalistic fMRI의 Gold Standard**: Memory + Narrative 연구의 핵심 데이터셋
2. **풍부한 외부 Annotation**: Arousal, Valence (Ke et al.), Engagement (Song et al.)
3. **검증된 Baseline**: CPM, HMM 등 기존 방법론 존재
4. **Scene 단위 분석 가능**: 50개 scene with precise timestamps
5. **fMRIPrep 전처리 완료**: 즉시 사용 가능

### 약점

1. **N수 적음**: 16명 (통계적 power 제한)
2. **Demographic 정보 없음**: BM-SEX, BM-AGE 불가
3. **Cropping 필요**: 피험자별 후처리 필수
4. **외부 Annotation 필요**: GitHub에서 별도 다운로드
5. **PhaseEncodingDirection 없음**: SDC 불가

### 핵심 Task

```
1위: BM-AROUSAL    (Timeseries × Affective) - 검증된 baseline, 높은 ISC
2위: BM-EVENT-BOUNDARY (Event × Narrative) - 데이터셋 특화, scene annotation 내장
3위: BM-VALENCE    (Timeseries × Affective) - 도전적 task, 예측 어려움
```

### 다른 데이터셋과 비교

| 항목 | Sherlock | Le Petit Prince | Narratives |
|------|----------|-----------------|------------|
| N | 16 | 112 | 345 |
| 자극 | Video | Audio | Audio |
| TR | 1.5s | 2.0s | 1.5s |
| Demographic | ❌ | ✅ | ✅ |
| Arousal/Valence | ✅ (외부) | ❌ | ❌ |
| Scene annotation | ✅ | ❌ | ✅ |
| Word features | ❌ | ✅ | ✅ |

### Sherlock이 적합한 경우

- Emotion prediction (Arousal, Valence) 연구
- Event/Scene understanding 연구
- Memory reinstatement 연구
- Pilot study (N수 적지만 풍부한 annotation)

---

## 10. 관련 문서

- [[sherlock-dataset-report]] - 기존 데이터셋 리포트
- [[sherlock-chen-2017]] - 원본 논문 노트
- [[eda-report-guideline]] - EDA 가이드라인

---

#beacon #sherlock #eda #naturalistic #emotion #memory #2026-01-05
