# Narratives EDA Report

> 작성일: 2026-01-05
> 목적: BEACON 벤치마크용 데이터셋 분석
> 핵심 질문: "Narratives 데이터셋에서 어떤 BEACON Task를 정의할 수 있는가?"

---

## 1. Quick Reference Card

| 항목 | 값 |
|------|-----|
| OpenNeuro ID | [ds002345](https://openneuro.org/datasets/ds002345) |
| N | 345 subjects (809 scans) |
| TR | 1.5s |
| 언어 | English (EN) |
| 자극 유형 | Audio (29 spoken stories) |
| 핵심 Annotation | Comprehension scores, Prosody (일부) |
| fMRIPrep 상태 | ✅ 완료 (345/345, 100%) |

### BEACON Task 적합성

| Task Type | 가능 여부 | 근거 |
|-----------|----------|------|
| Scalar (Demographic) | ✅ | sex (F:465, M:304 scans), age (18-53, 유효 760 scans) |
| Scalar (Behavioral) | ✅ | comprehension score (340 scans, 0-1 범위) |
| Scalar (Narrative) | ✅ | story classification (19 unique stories) |
| Timeseries (Prosody) | ✅ | 29개 story 전체 추출 완료 (beacon.annotation.ProsodyExtractor) |
| Timeseries (Semantic) | ⚠️ | Audio 있음, transcript/embedding 추출 필요 |

### 즉시 사용 가능한 Task

1. **BM-SEX**: 성별 분류 (769 scans, Balanced Accuracy)
2. **BM-STORY**: 스토리 분류 (19-class, Accuracy)
3. **BM-COMPREHENSION**: 이해도 예측 (340 scans, Correlation)
4. **BM-AGE**: 연령 예측 (760 scans, MAE)
5. **BM-PROSODY-F0**: Pitch tracking (29 stories, Correlation)
6. **BM-PROSODY-INTENSITY**: Intensity tracking (29 stories, Correlation)

### 추가 작업 필요한 Task

1. **BM-SEMANTIC**: Word embedding prediction (이유: transcript + GPT embedding 추출 필요)

---

## 2. Dataset Overview

### 기본 정보

| 항목 | 값 |
|------|-----|
| Dataset Name | Narratives |
| OpenNeuro ID | ds002345 |
| 논문 | Nastase et al. (2021) Scientific Data, 8, 250 |
| DOI | [10.1038/s41597-021-01033-3](https://doi.org/10.1038/s41597-021-01033-3) |
| 라이선스 | CC0 (Public Domain) |
| 수집 기간 | 2011-2018 (7년) |

### 데이터 위치

| 구분 | 경로 |
|------|------|
| Raw | `/storage/connectome/kimbo/ds002345/` |
| Derivatives | `/storage/connectome/kimbo/ds002345/derivatives/` |
| Stimuli | `/storage/connectome/kimbo/ds002345/stimuli/` |
| Annotation | `/storage/connectome/kimbo/ds002345/annotation/` |

### 실험 설계

| 항목 | 값 |
|------|-----|
| 자극 | 29개 spoken stories (audio) |
| 총 오디오 길이 | 316.3분 (5.3시간) |
| Run 구성 | Subject별 1-7 stories (가변적) |
| 스캐너 | Siemens 3T |
| TR | 1.5s |
| Voxel size | 2mm isotropic (MNI space) |

### Story별 정보

| Story | Duration (min) | N subjects | Comprehension N | 특징 |
|-------|----------------|------------|-----------------|------|
| pieman | 7.5 | 82 | 0 | 가장 많은 subjects |
| 21styear | 56.2 | 25 | 25 | 최장편 |
| tunnel | 25.6 | 23 | 0 | 장편 |
| sherlock | 18.0 | 36 | 18 | |
| merlin | 15.3 | 36 | 18 | |
| forgot | 13.9 | 47 | 46 | |
| black | 13.3 | 47 | 46 | |
| prettymouth | 11.9 | 40 | 40 | 높은 이해도 |
| notthefallintact | 9.7 | 56 | 0 | scrambled 조건 있음 |
| bronx | 9.3 | 47 | 46 | |
| lucy | 9.0 | 16 | 0 | |
| shapes (phys/soc) | 7.6 | 59 | 0 | 2개 조건 |
| milkyway | 7.3 | 53 | 36 | 3개 조건 |
| piemanpni | 6.9 | 47 | 47 | |
| slumlordreach | 30.0 | 18 | 18 | |
| 기타 short clips | 2.7-3.1 | - | - | TV clips |

---

## 3. Data Availability Check

### 파일 존재 확인

| 파일 유형 | 기대 개수 | 실제 개수 | 상태 |
|----------|----------|----------|------|
| Subject 폴더 (raw) | 345 | 345 | ✅ |
| Subject 폴더 (deriv) | 345 | 345 | ✅ |
| fMRIPrep HTML reports | 345 | 333 | ⚠️ |
| MNI space BOLD files | 769 | 809 | ✅ (일부 multi-run) |
| Audio stimuli | 29 | 29 | ✅ |
| Prosody annotation | 29 | 3 | ⚠️ 진행중 |

### participants.tsv 구조

```
participant_id  age     sex   task                  condition  comprehension
sub-001         22,23   F,F   pieman,tunnel         n/a,n/a    n/a,n/a
sub-016         n/a,20  F,F   pieman,slumlordreach  n/a,n/a    n/a,0.569
sub-023         27,28   F,F   pieman,prettymouth    n/a,affair n/a,0.889
```

**특이사항**:
- 한 subject가 여러 task에 참여 가능 (콤마로 구분)
- 각 task별로 age, sex, comprehension 값이 개별 기록
- Parsing 시 콤마 분리 후 확장(expand) 필요

### Scan-level 분포

| Subject당 task 수 | Subject 수 |
|------------------|------------|
| 1 task | 107 |
| 2 tasks | 134 |
| 3 tasks | 40 |
| 4 tasks | 51 |
| 5 tasks | 9 |
| 6 tasks | 3 |
| 7 tasks | 1 |

### 결측 현황

| 유형 | 영향받는 scans | 벤치마크 영향 |
|------|----------------|---------------|
| Age n/a | ~9 scans (1.2%) | Age task에서 제외 |
| Comprehension n/a | 429 scans (55.8%) | 340 scans만 사용 가능 |
| Prosody 미추출 | 26/29 stories | Prosody task 일부 제한 |

### 해결 필요 이슈

- [x] fMRIPrep 완료 (345/345)
- [x] 일부 prosody 추출 완료 (21styear, bigbang, black)
- [ ] 나머지 prosody 추출: parselmouth로 26개 story 추출 필요
- [ ] Transcript 확보: Gentle forced alignment 또는 원본 논문 자료
- [ ] GPT embedding 생성: Transcript → GPT-2 embedding

---

## 4. BEACON Task Mapping

### 2-Axis Taxonomy 기준

**Axis 1: Output Type**
- Scalar: fMRI 전체 → 단일 값 (Sex, Age, Story ID, Comprehension)
- Timeseries: fMRI → TR별 연속값 (Prosody, Embedding)
- Event: fMRI → sparse discrete 이벤트 (Word onset)

**Axis 2: Target Complexity**
- Demographic: stable trait (Age, Sex)
- Perceptual: low-level features (Prosody: f0, intensity)
- Semantic: word/content meaning (Embedding, Surprisal)
- Affective: emotion/feeling (N/A for this dataset)
- Narrative: story structure (Story ID, Comprehension)

### 이 데이터셋의 Task Grid

|  | Scalar | Timeseries | Event |
|--|--------|------------|-------|
| **Demographic** | Sex ✅, Age ✅ | - | - |
| **Perceptual** | - | Prosody ⚠️ | - |
| **Semantic** | - | Embedding ⚠️ | Word onset ⚠️ |
| **Affective** | - | - | - |
| **Narrative** | Story ✅, Comprehension ✅ | - | Event boundary ⚠️ |

### Task별 상세

#### Task 1: BM-SEX (Scalar / Demographic)

| 항목 | 값 |
|------|-----|
| Target | participants.tsv의 sex 컬럼 |
| Input | fMRI temporal mean |
| N | 769 scans (F: 465, M: 304) |
| Metric | Balanced Accuracy |
| 구현 난이도 | Easy |
| 상태 | ✅ 즉시 구현 가능 |

#### Task 2: BM-AGE (Scalar / Demographic)

| 항목 | 값 |
|------|-----|
| Target | participants.tsv의 age 컬럼 |
| Input | fMRI temporal mean |
| N | 760 scans (n/a 제외) |
| Range | 18-53 years (mean 22.2 ± 5.1) |
| Metric | MAE, Correlation |
| 구현 난이도 | Easy |
| 상태 | ✅ 즉시 구현 가능 |

#### Task 3: BM-STORY (Scalar / Narrative)

| 항목 | 값 |
|------|-----|
| Target | task 컬럼 (19 unique stories) |
| Input | fMRI temporal mean |
| N | 769 scans |
| Classes | 19 (pieman, tunnel, 21styear, ...) |
| Metric | Accuracy, F1-macro |
| 구현 난이도 | Easy |
| 상태 | ✅ 즉시 구현 가능 |
| 특이사항 | 19-class classification, 데이터셋 특화 Task |

#### Task 4: BM-COMPREHENSION (Scalar / Narrative)

| 항목 | 값 |
|------|-----|
| Target | comprehension 컬럼 (0-1 범위) |
| Input | fMRI temporal mean |
| N | 340 scans (유효 값만) |
| Range | 0.067 - 1.0 (mean 0.695 ± 0.242) |
| Metric | Correlation, MSE |
| 구현 난이도 | Easy |
| 상태 | ✅ 즉시 구현 가능 |
| 특이사항 | 행동 데이터 기반 예측, 일부 story에만 있음 |

**Story별 comprehension 분포:**

| Story | N | Mean |
|-------|---|------|
| prettymouth | 40 | 0.937 |
| milkyway | 36 | 0.932 |
| 21styear | 25 | 0.917 |
| black | 46 | 0.753 |
| piemanpni | 47 | 0.638 |
| bronx | 46 | 0.575 |
| forgot | 46 | 0.575 |
| slumlordreach | 18 | 0.496 |
| merlin | 18 | 0.439 |
| sherlock | 18 | 0.440 |

#### Task 5: BM-PROSODY (Timeseries / Perceptual)

| 항목 | 값 |
|------|-----|
| Target | f0 (Hz), intensity (dB) from audio |
| Input | fMRI timeseries |
| Annotation 파일 | `{story}_prosody.csv` |
| 시간 정렬 필요 | Yes (10ms → 1.5s TR) |
| 구현 난이도 | Medium |
| 상태 | ⚠️ 추가 작업 필요 (26/29 stories 추출 필요) |

**현재 추출 완료된 story:**

| Story | Duration | f0 mean (Hz) | Voiced % |
|-------|----------|--------------|----------|
| 21styear | 56.2 min | 187.0 | 49.2% |
| black | 13.3 min | 193.6 | 44.1% |
| bigbang | 2.8 min | 148.3 | 54.4% |

#### Task 6: BM-SEMANTIC (Timeseries / Semantic)

| 항목 | 값 |
|------|-----|
| Target | Word-level GPT-2 embeddings |
| Input | fMRI timeseries |
| Annotation 파일 | 없음 (추출 필요) |
| 시간 정렬 필요 | Yes (word → TR) |
| 구현 난이도 | Hard |
| 상태 | ⚠️ 추가 작업 필요 |
| 추가 작업 | Transcript + Gentle alignment + GPT embedding |

### Task 우선순위

| 우선순위 | Task | 이유 |
|----------|------|------|
| 1 | BM-SEX | 즉시 구현 가능, 다른 데이터셋과 비교 가능 |
| 2 | BM-STORY | 데이터셋 특화, 19-class로 풍부한 다양성 |
| 3 | BM-COMPREHENSION | 행동 데이터 기반, 교육적/응용적 가치 |
| 4 | BM-AGE | 즉시 구현 가능, 넓은 연령 범위 |
| 5 | BM-PROSODY | 일부 추출 완료, Le Petit Prince와 비교 가능 |
| 6 | BM-SEMANTIC | 대규모 언어 처리 연구에 핵심, 추출 작업 큼 |

---

## 5. Annotation Deep Dive

### 사용 가능한 Annotation 목록

| Annotation | 파일 | 형식 | 시간 해상도 | BEACON Task |
|------------|------|------|-------------|-------------|
| Sex | participants.tsv | TSV | Subject-level | BM-SEX |
| Age | participants.tsv | TSV | Subject-level | BM-AGE |
| Task (Story) | participants.tsv | TSV | Scan-level | BM-STORY |
| Comprehension | participants.tsv | TSV | Scan-level | BM-COMPREHENSION |
| Audio stimuli | stimuli/*.wav | WAV | 원본 | BM-PROSODY (추출 후) |
| Prosody | annotation/*_prosody.csv | CSV | 10ms | BM-PROSODY |

### Annotation별 상세

#### participants.tsv

##### 기본 정보

| 항목 | 값 |
|------|-----|
| 파일 | `/storage/connectome/kimbo/ds002345/participants.tsv` |
| 형식 | TSV (multi-value per subject) |
| Rows | 345 (1 per subject) |
| 컬럼 | participant_id, age, sex, task, condition, comprehension |

##### 데이터 구조 및 파싱

```python
import pandas as pd

def expand_participants(tsv_path):
    """
    participants.tsv를 scan-level로 확장

    원본: 1 row = 1 subject (comma-separated values)
    결과: 1 row = 1 scan
    """
    df = pd.read_csv(tsv_path, sep='\t')

    rows = []
    for _, row in df.iterrows():
        tasks = str(row['task']).split(',')
        ages = str(row['age']).split(',')
        sexes = str(row['sex']).split(',')
        comprehensions = str(row['comprehension']).split(',')

        for i, task in enumerate(tasks):
            new_row = {
                'participant_id': row['participant_id'],
                'task': task.strip(),
                'age': ages[i].strip() if i < len(ages) else 'n/a',
                'sex': sexes[i].strip() if i < len(sexes) else 'n/a',
                'comprehension': comprehensions[i].strip() if i < len(comprehensions) else 'n/a',
            }
            rows.append(new_row)

    return pd.DataFrame(rows)
```

##### 기술 통계 (Scan-level)

| 통계량 | 값 |
|--------|-----|
| Total subjects | 345 |
| Total scans | 769 |
| Unique stories | 19 |
| Sex distribution | F: 465, M: 304 scans |
| Age range | 18-53 years |
| Age mean ± std | 22.2 ± 5.1 years |
| Comprehension available | 340 scans (44.2%) |
| Comprehension mean ± std | 0.695 ± 0.242 |

#### Audio Stimuli

##### 기본 정보

| 항목 | 값 |
|------|-----|
| 위치 | `/storage/connectome/kimbo/ds002345/stimuli/` |
| 형식 | WAV (44.1kHz stereo) |
| 개수 | 29 files |
| 총 길이 | 316.3분 (5.3시간) |

##### Story별 Audio 정보

| 범주 | Stories | 특징 |
|------|---------|------|
| Long (>20min) | 21styear, slumlordreach, tunnel | 장편 스토리 |
| Medium (10-20min) | sherlock, merlin, forgot, black, prettymouth | 중편 스토리 |
| Standard (7-10min) | notthefall*, bronx, lucy, shapes*, pieman*, milkyway* | 일반 |
| Short clips (<5min) | upintheair, vinny, santa, shame, seinfeld, bigbang, himym, friends | TV clips |

#### Prosody Annotation

##### 기본 정보

| 항목 | 값 |
|------|-----|
| 위치 | `/storage/connectome/kimbo/ds002345/annotation/` |
| 형식 | CSV |
| 시간 해상도 | 10ms |
| 추출 도구 | praat-parselmouth |

##### 데이터 구조

| Column | 설명 | 단위 | 범위 |
|--------|------|------|------|
| time | 오디오 내 시간 | 초 (s) | 0 ~ story duration |
| f0 | 기본주파수 (pitch) | Hz | 0 (unvoiced) ~ 300+ |
| intensity | 음성 강도 | dB | 0 ~ 80+ |

##### 과학적 의미

**f0 (Fundamental Frequency, 기본주파수)**

```
정의:
  성대(vocal cords)가 1초에 몇 번 진동하는지 = 목소리의 "높낮이" (pitch)

언어학적 의미:
  - 억양(intonation): 문장 끝 올림 → 질문 "정말?" ↗
  - 강세(stress): 중요 단어에서 pitch 상승
  - 감정(emotion): 흥분 → pitch 상승, 슬픔 → pitch 하강

뇌과학적 의미:
  - 청각 피질(auditory cortex)이 pitch 변화를 추적
  - 우반구가 prosody 처리에 특히 중요
  - fMRI로 pitch tracking 영역 식별 가능
```

**intensity (음성 강도)**

```
정의:
  음성 신호의 진폭(amplitude) = 목소리의 "크기" (loudness)

언어학적 의미:
  - 강조(emphasis): 중요 단어 → intensity 증가
  - 휴지(pause): 쉼표/마침표 → intensity = 0

뇌과학적 의미:
  - 청각 피질의 gain control 메커니즘 반영
  - 주의(attention)와 관련: 중요한 소리에 더 반응
```

---

## 6. fMRI-Annotation Alignment

### 시간 해상도 변환

| 데이터 | 원본 해상도 | 변환 방법 | 결과 해상도 |
|--------|------------|----------|-------------|
| fMRI | TR = 1.5s | 기준 | TR |
| Audio prosody | 10ms | 다운샘플링 (mean in TR window) | TR |
| Word onset | per word | TR 매핑 | TR |

### fMRI 정보

```python
# 예시: sub-001, task-pieman
# Shape: (97, 115, 97, 300) - 300 TRs × 1.5s = 450s = 7.5min
# Voxel size: 2mm isotropic
# Space: MNI152NLin2009cAsym

# 예시: sub-001, task-tunnel
# Shape: (97, 115, 97, 1040) - 1040 TRs × 1.5s = 1560s = 26min
```

### events.tsv 구조

```
onset   duration   trial_type   stim_file
0.0     13.0       music        pieman_audio.wav
15.0    422.0      story        pieman_audio.wav
```

**trial_type:**
- `music`: 도입부 음악 (제외 권장)
- `story`: 실제 story 구간

### 변환 코드

```python
import numpy as np

def align_prosody_to_tr(prosody_df, tr=1.5, n_trs=None):
    """
    Prosody를 fMRI TR에 정렬

    Args:
        prosody_df: prosody CSV (time, f0, intensity columns)
        tr: fMRI TR in seconds
        n_trs: 목표 TR 개수 (None이면 자동 계산)

    Returns:
        DataFrame with TR-aligned prosody
    """
    prosody_sr = 100  # 10ms = 100 Hz
    samples_per_tr = int(prosody_sr * tr)  # 150 samples/TR

    if n_trs is None:
        n_trs = len(prosody_df) // samples_per_tr

    aligned_data = []
    for i in range(n_trs):
        start = i * samples_per_tr
        end = (i + 1) * samples_per_tr
        segment = prosody_df.iloc[start:end]

        # f0: mean of voiced frames only (f0 > 0)
        voiced = segment[segment['f0'] > 0]['f0']
        f0_mean = voiced.mean() if len(voiced) > 0 else 0

        # intensity: mean
        intensity_mean = segment['intensity'].mean()

        aligned_data.append({
            'tr': i,
            'f0': f0_mean,
            'intensity': intensity_mean
        })

    return pd.DataFrame(aligned_data)
```

### HRF Consideration

| 전략 | 설명 | 적용 |
|------|------|------|
| None | HRF 미적용 | 빠른 baseline |
| Shift | 4-6s 앞당김 (3-4 TRs) | 단순, 빠름 |
| Convolution | SPM canonical HRF | 권장 |

```python
from scipy.signal import convolve
import numpy as np

def hrf_convolve(signal, tr=1.5):
    """SPM canonical HRF 적용"""
    # HRF parameters (SPM defaults)
    t = np.arange(0, 32, tr)
    h = t**5 * np.exp(-t) / 120 - t**15 * np.exp(-t) / 3600000
    h = h / np.sum(h)  # normalize

    return convolve(signal, h, mode='full')[:len(signal)]
```

### 정렬 검증 (Sanity Check)

```python
from scipy.stats import pearsonr
from nilearn.maskers import NiftiLabelsMasker

# 청각 피질과 audio envelope 간 상관 확인
masker = NiftiLabelsMasker(labels_img='Schaefer400_7Networks_order.nii.gz')
roi_ts = masker.fit_transform(fmri_img)

# Primary auditory cortex (Schaefer labels: ~180-190)
auditory_ts = roi_ts[:, 180:190].mean(axis=1)

# Audio envelope와 상관
r, p = pearsonr(auditory_ts, aligned_intensity)
print(f"Auditory cortex correlation: r={r:.3f}, p={p:.4f}")
# 예상: r > 0.1 (정렬이 올바르면)
```

---

## 7. Preprocessing Configuration

### fMRIPrep 설정 (완료됨)

```bash
fmriprep /data /out participant \
    --participant-label ${SUBJECT} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --fs-no-reconall \
    --nprocs 8 \
    --mem-mb 30000
```

### 데이터셋 특화 설정

| 옵션 | 이 데이터셋 설정 | 이유 |
|------|-----------------|------|
| Output space | MNI152NLin2009cAsym:res-2 | BEACON 표준 |
| Resolution | 2mm isotropic | 표준 |
| FreeSurfer | --fs-no-reconall | 시간 절약 |
| TR | 1.5s | 데이터셋 고유 |

### 전처리 완료 상태

| 항목 | 상태 |
|------|------|
| fMRIPrep | ✅ 345/345 완료 |
| Output | ✅ MNI152NLin2009cAsym res-2 |
| HTML reports | ✅ 333개 생성 |
| BOLD files | ✅ 809개 |

### BEACON Preprocessing

| Model | Input | Preprocessor |
|-------|-------|--------------|
| Brain-JEPA | (450, T) ROI | ROIExtractor |
| SwiFT, NeuroMamba | (96, 96, 96, T) Voxel | VoxelResampler |
| Ridge baseline | Flattened | ROI mean or Voxel PCA |

### 예상 소요 시간

| 단계 | Subject당 | 전체 (345 subjects) |
|------|----------|---------------------|
| fMRIPrep | - | ✅ 완료 |
| ROI extraction | ~2min | ~12h |
| Voxel resampling | ~5min | ~30h |

---

## 8. Implementation Checklist

### Phase 1: 데이터 준비

- [x] 데이터 다운로드 완료 (OpenNeuro)
- [x] BIDS validation 통과
- [x] fMRIPrep 전처리 완료 (345/345)
- [ ] QC 확인 (motion, tSNR 점검)

### Phase 2: Dataset 클래스 구현

```python
# beacon/datasets/narratives.py

@Registry.register_dataset("narratives")
class NarrativesDataset(BaseDataset):
    def __init__(self, data_dir, story=None):
        """
        Args:
            data_dir: Path to ds002345
            story: Optional filter for specific story (e.g., 'pieman')
        """
        pass

    def get_subjects(self) -> List[str]:
        # Return list of subjects (optionally filtered by story)
        pass

    def get_fmri(self, subject_id, task=None, run=None):
        # Load fMRIPrep output
        # Note: one subject may have multiple tasks, some tasks have multiple runs
        pass

    def get_metadata(self) -> pd.DataFrame:
        # Parse participants.tsv with multi-value expansion
        # Returns scan-level DataFrame
        pass

    def get_prosody(self, story):
        # Load prosody annotation
        pass

    def get_audio(self, story):
        # Load audio stimulus
        pass
```

- [ ] Dataset 클래스 작성
- [ ] `get_subjects()` 구현 (story별 필터링)
- [ ] `get_fmri()` 구현 (multi-task, multi-run 지원)
- [ ] `get_metadata()` 구현 (comma-separated 값 파싱)
- [ ] `get_prosody()` 구현
- [ ] `get_audio()` 구현

### Phase 3: Task 구현

- [ ] BM-SEX 구현 (Scalar / Demographic)
- [ ] BM-STORY 구현 (Scalar / Narrative, 19-class)
- [ ] BM-COMPREHENSION 구현 (Scalar / Narrative)
- [ ] BM-AGE 구현 (Scalar / Demographic)
- [ ] Baseline (Ridge) 실행 및 결과 확인

### Phase 4: Annotation 추출 (추후)

- [ ] 나머지 prosody 추출 (26 stories)
  ```bash
  pip install praat-parselmouth
  python -c "
  import parselmouth
  for story in stories:
      sound = parselmouth.Sound(f'{story}_audio.wav')
      pitch = sound.to_pitch()
      intensity = sound.to_intensity()
      # Save to CSV
  "
  ```
- [ ] Transcript 확보 (GitHub repo 확인)
- [ ] GPT embedding 생성

### Phase 5: 검증

- [ ] Baseline 결과가 합리적인지 확인
- [ ] eval.yaml 생성 확인
- [ ] 다른 데이터셋 (Le Petit Prince, SONG) 결과와 비교

---

## 참고 자료

### 논문

- Nastase, S.A., et al. (2021). The "Narratives" fMRI dataset for evaluating models of naturalistic language comprehension. *Scientific Data*, 8, 250. [DOI](https://doi.org/10.1038/s41597-021-01033-3)

### 링크

- OpenNeuro: https://openneuro.org/datasets/ds002345
- GitHub: https://github.com/snastase/narratives
- Dataset page: https://snastase.github.io/datasets/ds002345

### Citation

```bibtex
@article{nastase2021narratives,
  title={The "Narratives" fMRI dataset for evaluating models of naturalistic language comprehension},
  author={Nastase, Samuel A and Liu, Yun-Fei and Hillman, Hanna and others},
  journal={Scientific Data},
  volume={8},
  pages={250},
  year={2021},
  publisher={Nature Publishing Group},
  doi={10.1038/s41597-021-01033-3}
}
```

---

## 주요 특징 및 장점

1. **대규모**: 345 subjects, 809 scans - BEACON 데이터셋 중 최대
2. **다양성**: 19개 stories - Story classification task에 적합
3. **행동 데이터**: Comprehension scores (340 scans)
4. **Audio 품질**: 5.3시간 고품질 spoken stories
5. **전처리 완료**: fMRIPrep 100% 완료
6. **Open license**: CC0 (Public Domain)

## 제한 사항

1. **Annotation 부분적**: Prosody 3/29, transcript/embedding 없음
2. **Multi-value parsing**: participants.tsv의 comma-separated 값 처리 필요
3. **가변적 참여**: Subject별 참여 story 수 다름 (1-7개)
4. **Comprehension 불균등**: 일부 story에만 있음

## 다른 데이터셋과의 비교

| Dataset | N | 언어 | Stories | TR | Prosody | Word info | Embedding |
|---------|---|------|---------|-----|---------|-----------|-----------|
| **Narratives** | 345 | EN | 19 | 1.5s | ⚠️ 일부 | ❌ | ❌ |
| Le Petit Prince | 112 | CN/EN/FR | 9 sections | 2.0s | ✅ | ✅ | ✅ BERT/GloVe |
| SONG | 27 | KR | 2 sitcom + 1 docu | 1.0s | ❌ | ❌ | ❌ |

**Narratives의 고유한 강점**:
- 가장 많은 subjects와 scans
- Story classification (19-class) 가능
- Comprehension 점수로 행동 예측 가능

---

#beacon #eda #narratives #ds002345 #2026-01-05
