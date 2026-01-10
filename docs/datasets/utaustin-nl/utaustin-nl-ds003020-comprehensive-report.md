# UT Austin Natural Language (ds003020) Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-06
> **Dataset ID**: ds003020
> **DOI**: [doi:10.18112/openneuro.ds003020.v3.1.0](https://doi.org/10.18112/openneuro.ds003020)
> **목적**: BEACON 벤치마크용 통합 문서 (Dataset Report + EDA + Preprocessing)

---

## 목차

- [Part I: Quick Reference (빠른 참조)](#part-i-quick-reference-빠른-참조)
- [Part II: Dataset Description (데이터셋 상세)](#part-ii-dataset-description-데이터셋-상세)
- [Part III: Participant Analysis (피험자 분석)](#part-iii-participant-analysis-피험자-분석)
- [Part IV: Data Availability Check (데이터 가용성)](#part-iv-data-availability-check-데이터-가용성)
- [Part V: Annotation Deep Dive (Annotation 상세 분석)](#part-v-annotation-deep-dive-annotation-상세-분석)
- [Part VI: Unique Aspects Analysis (고유 특성 분석)](#part-vi-unique-aspects-analysis-고유-특성-분석)
- [Part VII: BEACON Task Proposals (BEACON Task 제안)](#part-vii-beacon-task-proposals-beacon-task-제안)
- [Part VIII: Preprocessing Methodology (전처리 방법론)](#part-viii-preprocessing-methodology-전처리-방법론)
- [Part IX: Comparison with Other Datasets (타 데이터셋 비교)](#part-ix-comparison-with-other-datasets-타-데이터셋-비교)
- [Part X: Implementation Checklist (구현 체크리스트)](#part-x-implementation-checklist-구현-체크리스트)
- [Part XI: References and Resources (참고 자료)](#part-xi-references-and-resources-참고-자료)

---

# Part I: Quick Reference (빠른 참조)

## 1.1 Dataset Overview Card

| 항목 | 값 |
|------|-----|
| **Dataset Name** | An fMRI dataset during a passive natural language listening task |
| **Colloquial Name** | UT Austin Natural Language / Huth Lab Deep-fMRI |
| **OpenNeuro ID** | [ds003020](https://openneuro.org/datasets/ds003020) |
| **DOI** | [10.18112/openneuro.ds003020.v3.1.0](https://doi.org/10.18112/openneuro.ds003020) |
| **License** | CC0 (Public Domain) |
| **N (Subjects)** | 9명 (논문 기준 8명; UTS09 추가됨) |
| **Age Range** | 21-34세 (mean: 25.3 ± 4.2) |
| **Sex** | Female 3명 (33%), Male 6명 (67%) |
| **Language** | English (native speakers) |
| **Scanner** | 3T Siemens Skyra, 64-channel head coil |
| **TR** | 2000ms (2.0s) |
| **TE** | 30.8ms |
| **Flip Angle** | 71° |
| **Voxel Size** | 2.6mm isotropic |
| **Multiband Factor** | 2 |
| **Total Stories** | 84 unique stories (Standard: 27, Extended: +57) |
| **Per-Subject Duration** | ~6h (standard) / ~9.5h (extended for UTS01-03) |
| **Sessions per Subject** | 5-16 sessions |
| **Preprocessing** | ✅ Pre-processed (custom pipeline) |
| **Storage** | ~260 GB (Raw + Derivatives) |
| **BIDS Version** | 1.3.0 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds003020/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds003020/sub-*/ses-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds003020/sub-*/ses-*/anat/` |
| **Derivatives** | `/storage/connectome/kimbo/ds003020/derivative/` |
| **Preprocessed Data** | `/storage/connectome/kimbo/ds003020/derivative/preprocessed_data/` |
| **TextGrids** | `/storage/connectome/kimbo/ds003020/derivative/TextGrids/` |
| **Stimuli** | `/storage/connectome/kimbo/ds003020/stimuli/` |
| **FreeSurfer** | `/storage/connectome/kimbo/ds003020/derivative/freesurfer_subjdir/` |

### Annotation 파일 목록

| 파일/폴더 | 크기 | 항목 수 | 설명 |
|----------|------|---------|------|
| `TextGrids/*.TextGrid` | - | 84 files | Word/phoneme 경계 (Praat 형식) |
| `respdict.json` | 3 KB | 84 stories | 각 스토리당 TR 수 |
| `subject_xfms.json` | 2 KB | 9 subjects | 공간 변환 정보 |
| `english1000sm.hf5` | ~700 MB | - | Semantic feature space (encoding용) |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | 이 데이터셋 | 다른 데이터셋 |
|------|------------|--------------|
| **피험자당 데이터량** | ~6-9.5시간 | LPP: 1.5h, Narratives: ~1h |
| **스토리 수** | 84개 unique | LPP: 1개, Narratives: 27개 (공유됨) |
| **세션 수** | 5-16 sessions/subject | 대부분 1-2 sessions |
| **주요 응용** | Semantic decoding, GPT brain decoder | Encoding models |
| **전처리** | Custom (paper-specific) | fMRIPrep 표준 |
| **Cortical Surfaces** | ✅ Hand-corrected FreeSurfer | 대부분 없음 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

이 데이터셋은 **자연어 처리의 뇌 표상**을 연구하기 위해 설계되었습니다. 기존 연구가 isolate된 자극(단어, 문장)을 사용한 것과 달리, 연속적인 자연스러운 이야기(narrative)를 듣는 동안의 뇌 활동을 측정했습니다.

### 핵심 연구 목표
1. **Voxelwise Encoding Models**: 각 voxel이 어떤 언어적 특성에 반응하는지 모델링
2. **Semantic Decoding**: 뇌 활동에서 언어적 의미를 복원 (Tang et al. 2023)
3. **Large-scale Neural Dynamics**: 긴 시간 스케일의 언어 처리 연구

**BEACON 활용 가치**:
- **피험자당 최대 데이터량**: 개인 내 일관성, 세부 뇌 영역 분석 가능
- **Semantic Decoding Benchmark**: GPT-brain decoder 연구의 기준 데이터
- **Cross-story Generalization**: 다양한 스토리에 대한 일반화 능력 평가

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Amanda LeBel | UC Berkeley, Helen Wills Neuroscience Institute |
| **공동저자** | Lauren Wagner | UCLA, Psychiatry |
| **공동저자** | Shailee Jain | UT Austin, Computer Science |
| **공동저자** | Jerry Tang | UT Austin (GPT decoder 연구) |
| **교신저자** | Alexander G. Huth | UT Austin, Computer Science & Neuroscience |

### 연구 지원
- Whitehall Foundation
- Alfred P. Sloan Foundation
- Burroughs-Wellcome Fund
- National Science Foundation
- Texas Advanced Computing Center (TACC)

### 윤리 승인
- UT Austin Institutional Review Board (IRB) 승인
- 모든 피험자가 서면 동의서(written informed consent) 제출

---

## 2.3 실험 설계

### Session 구성

**Standard Dataset (모든 8명)**:
| Session | 내용 | Duration |
|---------|------|----------|
| Session 1 | Anatomical (T1w) + Localizers | ~1h |
| Sessions 2-5 | 4-5 stories + Test story (wheretheressmoke) | ~1.5h each |
| **Total** | 27 unique stories | ~6h |

**Extended Dataset (UTS01, UTS02, UTS03)**:
| Session | 내용 | Duration |
|---------|------|----------|
| Sessions 6-15 | 추가 55개 스토리 (The Moth, NY Times Modern Love) | ~3.5h |
| **Total** | 82 unique stories | ~9.5h |

### Localizer Tasks

| Localizer | Duration | 목적 |
|-----------|----------|------|
| **Visual Category** | 6 runs × 4.5min | Face, Body, Place, Object ROI 정의 |
| **Motor** | 2 runs × 10min | Primary motor/somatosensory, FEF, Speech 영역 |
| **Auditory** | 1 run × 10min | Music, Speech, Nature sounds (AC 정의) |

### Test Story: "wheretheressmoke"

- 매 세션마다 반복 재생 (5회 반복)
- **목적**: Noise ceiling 계산, Signal-to-Noise Ratio 향상
- **TRs**: 311 per repetition

---

## 2.4 자극 정보

| 항목 | 내용 |
|------|------|
| **콘텐츠** | The Moth Radio Hour (실화 스토리텔링 팟캐스트) |
| **언어** | 영어 (다양한 화자, 다양한 억양) |
| **장르** | 개인 경험담, 가족 이야기, 사회적 이슈 |
| **Total Duration** | ~370분 (27 stories), ~570분 (84 stories) |
| **형식** | 1인칭 내러티브 (first-person narrative) |

### 예시 스토리

| Story Name | TRs | 대략적 길이 |
|------------|-----|------------|
| `souls` | 375 | 12.5min |
| `naked` | 442 | 14.7min |
| `exorcism` | 487 | 16.2min |
| `haveyoumethimyet` | 516 | 17.2min |
| `breakingupintheageofgoogle` | 541 | 18.0min |
| `sweetaspie` | 177 | 5.9min (shortest) |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Skyra 3T |
| **Coil** | 64-channel Head Coil |
| **Institution** | The University of Texas at Austin IRC |
| **Software** | syngo MR E11 |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Gradient-echo EPI |
| **TR** | 2000ms |
| **TE** | 30.8ms |
| **Flip Angle** | 71° |
| **Voxel Size** | 2.6 × 2.6 × 2.6 mm |
| **Slice Thickness** | 2.6mm |
| **Matrix** | 84 × 84 |
| **FOV** | 220mm |
| **Slices** | 54 (entire cortex coverage) |
| **Multiband Factor** | 2 |
| **PhaseEncodingDirection** | j- (PA) |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Multi-echo MPRAGE |
| **Voxel Size** | 1 × 1 × 1 mm (isotropic) |
| **Note** | UTS02만 32-channel coil (TIM Trio) |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 9명 (participants.tsv 기준) |
| **성별** | Female 3명 (33.3%), Male 6명 (66.7%) |
| **연령** | 21-34세 (mean: 25.33, std: 4.18) |
| **언어** | 영어 모국어 화자 |
| **청력** | 정상 청력 (normal hearing) |

### 개별 피험자 정보

| Subject ID | Age | Sex | Sessions | Stories |
|------------|-----|-----|----------|---------|
| sub-UTS01 | 24 | F | 16 | 84 (extended) |
| sub-UTS02 | 34 | M | 16 | 84 (extended) |
| sub-UTS03 | 21 | M | 16 | 84 (extended) |
| sub-UTS04 | 31 | M | 6 | 27 (standard) |
| sub-UTS05 | 24 | F | 7 | 27 (standard) |
| sub-UTS06 | 23 | F | 7 | 27 (standard) |
| sub-UTS07 | 25 | M | 7 | 27 (standard) |
| sub-UTS08 | 24 | M | 6 | 27 (standard) |
| sub-UTS09 | 22 | M | 11 | ~50 (partial) |

---

## 3.2 성별 분포 분석

```
Female (F): 3명 (33.3%)  ████████████░░░░░░░░░░░░
Male (M):   6명 (66.7%)  ████████████████████████
──────────────────────────────────────────────────
Ratio:      1:2
```

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | ⚠️ 불균형 (2:1 ratio) |
| N | ❌ 매우 부족 (9명) |
| 권장 | 사용 **비권장** - 통계적 검정력 부족 |

**결론**: Sex classification task에는 부적합. 다른 데이터셋(LPP, SONG) 사용 권장.

---

## 3.3 연령 분포 분석

```
Min:  21세  │█
Max:  34세  │████████████████████████████████
Mean: 25.33세
Std:  4.18세
Range: 13년

Distribution:
21-25세: 6명 (66.7%)  ████████████████████████
26-30세: 1명 (11.1%)  ████████░░░░░░░░░░░░░░░░
31-35세: 2명 (22.2%)  ████████████░░░░░░░░░░░░
```

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | ⚠️ 보통 (13년 span) |
| 분포 | ⚠️ 젊은 성인 집중 |
| N | ❌ 매우 부족 (9명) |
| 권장 | 사용 **비권장** |

**결론**: Age regression task에도 부적합. N이 너무 작아 의미 있는 예측 불가.

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds003020/
├── sub-UTS01/ ~ sub-UTS09/
│   ├── ses-1/ ~ ses-N/
│   │   ├── anat/                    # T1w (ses-1만)
│   │   └── func/                    # BOLD runs
├── derivative/
│   ├── preprocessed_data/           # HDF5 per subject per story
│   │   ├── UTS01/*.hf5             # 84 files
│   │   ├── UTS02/*.hf5             # 84 files
│   │   └── ...
│   ├── TextGrids/                   # Word/Phoneme alignments
│   ├── freesurfer_subjdir/          # Cortical surfaces
│   ├── pycortex-db/                 # Visualization data
│   ├── respdict.json                # TR counts per story
│   ├── subject_xfms.json            # Transform matrices
│   └── english1000sm.hf5            # Semantic feature space
├── stimuli/                         # Audio files (.wav)
├── task-*_bold.json                 # 90 task JSONs
├── participants.tsv
├── dataset_description.json
└── README
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | 9 | 9 | ✅ |
| T1w per subject | 1 | 1 (ses-1 only) | ✅ |
| Sessions (UTS01-03) | 16 | 16 | ✅ |
| Sessions (UTS04-08) | 5-7 | 5-7 | ✅ |
| **Total BOLD files** | ~562 | 562 | ✅ |

### 피험자별 BOLD 파일 수

| Subject | BOLD Files | Sessions |
|---------|------------|----------|
| UTS01 | 102 | 16 |
| UTS02 | ~100 | 16 |
| UTS03 | ~100 | 16 |
| UTS04-08 | ~35-40 each | 5-7 |
| UTS09 | ~60 | 11 |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | Custom (Huth Lab) | ⚠️ Non-standard |
| **Output Format** | HDF5 (.hf5) | ⚠️ Custom format |
| **Subjects** | 9/9 완료 | ✅ |
| **FreeSurfer** | 8/9 (UTS09 missing) | ⚠️ |

### 전처리 파이프라인 (Huth Lab Custom)

| 단계 | 방법 |
|------|------|
| Motion Correction | FSL FLIRT |
| Cross-run Alignment | First session template |
| Low-frequency Drift | 2nd order Savitzky-Golay (120s window) |
| Edge Trimming | 20s (10 TRs) at start/end |
| Normalization | Mean subtraction, unit variance per voxel |
| **Note** | MNI 공간 변환 포함 여부 확인 필요 |

---

## 4.4 Annotation 파일 상태

| 파일 | 행/항목 수 | 컬럼 | 시간 해상도 | Status |
|------|-----------|------|------------|--------|
| `TextGrids/*.TextGrid` | 84 files | phone, word | ms-level | ✅ |
| `respdict.json` | 84 stories | story: TRs | - | ✅ |
| `stimuli/*.wav` | 85 files | audio | - | ✅ |

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data | ~137 GB |
| Derivatives | ~123 GB |
| **Total** | **~260 GB** |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 TextGrid Annotations

### 데이터 구조 (Praat TextGrid 형식)

```
File type = "ooTextFile"
Object class = "TextGrid"

xmin = 0
xmax = 503.548072562    # Total duration in seconds
tiers? <exists>
size = 2                # Two tiers: phone, word

item [1]: "phone" (IntervalTier)
    intervals [N]:
        xmin = start_time (seconds)
        xmax = end_time (seconds)
        text = "phoneme" (e.g., "AO2", "L", "sp")

item [2]: "word" (IntervalTier)
    intervals [N]:
        xmin = start_time
        xmax = end_time
        text = "WORD" (uppercase)
```

### 컬럼 설명 (Phone Tier)

| 필드 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `xmin` | float | 초 (s) | 음소 시작 시간 |
| `xmax` | float | 초 (s) | 음소 종료 시간 |
| `text` | str | - | CMU Phoneme (ARPABET) 또는 "sp" (silence) |

### Phoneme 예시

| Phoneme | IPA 대응 | 예시 단어 |
|---------|----------|-----------|
| `AO2` | /ɔ/ (secondary stress) | "all" |
| `L` | /l/ | "all" |
| `AY1` | /aɪ/ (primary stress) | "right" |
| `sp` | - | silence/pause |

### 컬럼 설명 (Word Tier)

| 필드 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `xmin` | float | 초 (s) | 단어 시작 시간 |
| `xmax` | float | 초 (s) | 단어 종료 시간 |
| `text` | str | - | 단어 (UPPERCASE) 또는 "sp" |

### 기술 통계 (adollshouse.TextGrid 예시)

| Tier | Intervals | Duration |
|------|-----------|----------|
| phone | 5,412 | 503.5s (~8.4min) |
| word | 1,882 | 503.5s |

### 과학적 의미

TextGrid annotations는 다음 연구에 핵심적:
1. **Word-onset Alignment**: fMRI에 단어 시작 시점 정렬
2. **Phoneme Analysis**: 음소 수준 청각 표상 연구
3. **Duration Features**: 단어/음소 길이 → prosody 분석
4. **Rate Features**: 발화 속도(words per second) 계산

### BEACON Task 변환

```python
# TextGrid → TR-aligned word rate
def textgrid_to_word_rate(textgrid_path, n_trs, tr_s=2.0):
    """Convert word intervals to word rate per TR."""
    tg = textgrid.TextGrid.fromFile(textgrid_path)
    word_tier = tg.getFirst('word')

    word_rate = np.zeros(n_trs)
    for interval in word_tier:
        if interval.mark not in ['', 'sp']:
            tr_idx = int(interval.minTime / tr_s)
            if tr_idx < n_trs:
                word_rate[tr_idx] += 1

    return word_rate  # words per TR
```

---

## 5.2 respdict.json (TR Counts)

### 데이터 구조

```json
{
    "alternateithicatom": 363,
    "souls": 375,
    "avatar": 387,
    ...
    "wheretheressmoke": 311
}
```

### 기술 통계

| 통계량 | 값 |
|--------|-----|
| Stories | 84 |
| Mean TRs | 352.1 |
| Std TRs | 87.2 |
| Min TRs | 177 (sweetaspie) |
| Max TRs | 541 (breakingupintheageofgoogle) |
| Total TRs | 29,576 |
| Total Duration | ~16.4 hours (across all stories) |

### 주요 스토리 분포

```
< 200 TRs:  3 stories  (sweetaspie, againstthewind, myfathershands)
200-300:    14 stories
300-400:    39 stories  ← 최다
400-500:    23 stories
> 500 TRs:  5 stories  (breakingupintheageofgoogle, haveyoumethimyet, ...)
```

---

## 5.3 Stimuli Audio Files

| 항목 | 값 |
|------|-----|
| 파일 형식 | WAV (uncompressed) |
| 파일 수 | 85 (84 stories + 1 auditory_localizer) |
| 용도 | Acoustic feature 추출 (f0, intensity, MFCCs) |

### 활용 가능한 추출 특성

```python
import librosa
import parselmouth  # Praat-parselmouth

# 1. Pitch (f0) extraction
snd = parselmouth.Sound(wav_path)
pitch = snd.to_pitch()
f0 = pitch.selected_array['frequency']

# 2. Intensity extraction
intensity = snd.to_intensity()
db = intensity.values[0]

# 3. MFCCs
y, sr = librosa.load(wav_path)
mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
```

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 피험자당 최대 데이터량

### 설명

| 데이터셋 | 피험자당 시간 | 피험자 수 |
|----------|-------------|-----------|
| **UT Austin NL** | **~6-9.5h** | 9 |
| Le Petit Prince | ~1.5h | 112 |
| Narratives | ~1h (varies) | 345 |
| Sherlock | 50min | 16 |
| SONG | ~1.5h | 27 |

### BEACON 가치

1. **개인 내 일관성 연구**: 같은 사람의 다른 스토리 간 비교 가능
2. **Fine-grained ROI Analysis**: N이 적어도 피험자당 데이터가 많아 ROI-level 분석 가능
3. **Leave-Story-Out CV**: 스토리 간 일반화 능력 평가
4. **Noise Ceiling 계산**: Test story 5회 반복으로 신뢰도 추정

---

## 6.2 Semantic Decoding 응용

### 설명

이 데이터셋은 Tang et al. (2023) *Nat Neurosci*에서 **GPT 기반 brain-to-text decoder** 개발에 사용되었습니다.

### 핵심 발견

- 비침습적 fMRI만으로 연속 언어(continuous language) 복원 가능
- 훈련 데이터가 충분할 때(~16h/subject) 의미 수준 재구성 달성
- 피험자의 내적 독백(imagined speech)도 일부 해독 가능

### BEACON 활용

```
Input: fMRI timeseries (84 stories × ~350 TRs × ~30,000 voxels)
Output: Word-level semantic representations (BERT/GloVe embeddings)

Task: BM-SEMANTIC-RECONSTRUCTION
- 목표: fMRI에서 word embedding 예측
- 평가: Cosine similarity, 2AFC identification
- 난이도: Very Hard
- 고유 가치: 유일하게 이 task 검증 가능한 데이터셋
```

---

## 6.3 Hand-corrected Cortical Surfaces

### 설명

- FreeSurfer 자동 분할 후 **수작업 교정**
- Pycortex 기반 시각화 지원
- 고정밀 cortical ROI 분석 가능

### BEACON 가치

- Surface-based 분석 (volumetric 대비 장점)
- 정확한 sulcal/gyral 경계
- 다른 데이터셋과 호환 시 주의 필요

---

## 6.4 다양한 화자와 스토리

### 설명

84개 스토리는 다양한 특성을 가짐:
- **화자**: 남/여, 다양한 연령대, 다양한 억양
- **주제**: 가족, 연애, 사회, 유머, 드라마
- **감정**: 슬픔, 기쁨, 긴장, 코믹 등

### BEACON 가치

- **Speaker Variability**: 화자 불변 의미 표상 연구
- **Genre Transfer**: 장르 간 일반화 테스트
- **Affective Content**: 감정 annotation 추가 시 활용 가능

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | ❌ 부적합 (N=9) | - |
| **Perceptual** | - | BM-WORDRATE, BM-PROSODY-F0* |
| **Lexical** | - | BM-WORDFREQ* |
| **Semantic** | - | **BM-SEMANTIC-ENCODE** ⭐ |
| **Decoding** | - | **BM-SEMANTIC-DECODE** ⭐ |

*: 기존 LPP/Narratives와 겹침
⭐: 이 데이터셋 고유 task

---

## 7.2 제안 Tasks

### BM-SEMANTIC-ENCODE: Semantic Encoding

| 항목 | 내용 |
|------|------|
| **Target** | fMRI timeseries 예측 (from word embeddings) |
| **Input** | BERT/GloVe embeddings per word |
| **Output** | Predicted fMRI timeseries |
| **Metric** | Correlation (voxelwise), Noise-corrected R² |
| **난이도** | Hard |
| **과학적 가치** | Language model ↔ Brain alignment 정량화 |

```python
# Implementation hint
from sklearn.linear_model import Ridge

# encoding model: word_features → fMRI
encoder = Ridge(alpha=10000)
encoder.fit(word_embeddings_train, fmri_train)  # (n_TRs, 768) → (n_TRs, n_voxels)
predicted_fmri = encoder.predict(word_embeddings_test)
r = pearsonr(predicted_fmri, fmri_test)
```

---

### BM-SEMANTIC-DECODE: Semantic Decoding

| 항목 | 내용 |
|------|------|
| **Target** | Word embeddings 예측 (from fMRI) |
| **Input** | fMRI timeseries |
| **Output** | Predicted BERT/GloVe embeddings |
| **Metric** | Cosine similarity, 2AFC accuracy |
| **난이도** | Very Hard |
| **과학적 가치** | Brain-to-language 복원 능력 평가 |

```python
# decoding model: fMRI → word_features
decoder = Ridge(alpha=1000)
decoder.fit(fmri_train, word_embeddings_train)  # (n_TRs, n_voxels) → (n_TRs, 768)
predicted_embeddings = decoder.predict(fmri_test)

# 2AFC evaluation
def two_afc_accuracy(pred_emb, true_emb, foil_emb):
    """Forced choice: pred closer to true or foil?"""
    sim_true = cosine_similarity(pred_emb, true_emb)
    sim_foil = cosine_similarity(pred_emb, foil_emb)
    return (sim_true > sim_foil).mean()
```

---

### BM-WORDRATE: Word Rate Tracking

| 항목 | 내용 |
|------|------|
| **Target** | Words per TR (from TextGrid) |
| **Input** | fMRI timeseries |
| **Metric** | Pearson Correlation |
| **난이도** | Medium |
| **과학적 가치** | 청각 피질 activity ∝ 발화 속도 |

---

### BM-NOISE-CEILING: Test Story Reliability

| 항목 | 내용 |
|------|------|
| **Target** | 5회 반복 측정의 일관성 |
| **Input** | wheretheressmoke × 5 runs |
| **Metric** | Intra-class correlation (ICC), Split-half reliability |
| **난이도** | N/A (메타 분석) |
| **과학적 가치** | Model 성능 상한선 추정 |

---

## 7.3 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-SEMANTIC-ENCODE** | 데이터셋 핵심 가치, Tang 2023 재현 | Medium |
| 2 | **BM-SEMANTIC-DECODE** | 고유 응용, 2AFC 평가 가능 | Hard |
| 3 | BM-WORDRATE | TextGrid 직접 활용 | Easy |
| 4 | BM-NOISE-CEILING | 벤치마크 상한선 설정 | Easy |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 기존 전처리 상태

| 항목 | 값 |
|------|-----|
| **Pipeline** | Huth Lab Custom (FSL-based) |
| **Output Format** | HDF5 (.hf5) per story per subject |
| **Output Space** | Native? / MNI? (확인 필요) |
| **Status** | ✅ 완료 |

### 전처리 단계 상세

1. **Motion Correction**: FSL FLIRT (affine)
2. **Cross-run Alignment**: First session의 first run을 template으로
3. **Manual QC**: 자동 정렬 결과 수동 검증
4. **Concatenated Transforms**: 여러 변환을 하나로 결합 (resampling blur 최소화)
5. **Drift Removal**: 2nd order Savitzky-Golay filter (120s window)
6. **Edge Trimming**: 앞/뒤 10 TRs (20초) 제거
7. **Normalization**: Mean subtraction + unit variance (voxelwise)

---

## 8.2 BEACON 호환을 위한 추가 전처리

### 옵션 1: 기존 HDF5 직접 사용

```python
import h5py

def load_preprocessed(subject, story):
    path = f"/storage/connectome/kimbo/ds003020/derivative/preprocessed_data/{subject}/{story}.hf5"
    with h5py.File(path, 'r') as f:
        data = f['data'][:]  # Shape: (n_voxels, n_TRs) or similar
    return data
```

**장점**: 즉시 사용 가능, 저자 권장 전처리
**단점**: 다른 데이터셋과 공간 불일치 가능

### 옵션 2: fMRIPrep 재전처리

```bash
singularity run fmriprep-23.2.1.sif \
    /storage/connectome/kimbo/ds003020 \
    /storage/connectome/kimbo/ds003020/derivatives/fmriprep \
    participant \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --fs-no-reconall \
    --nprocs 8 --mem-mb 32000
```

**장점**: 표준 파이프라인, 다른 데이터셋과 일관성
**단점**: 시간/저장소 비용, 원 저자 결과와 약간 다를 수 있음

---

## 8.3 Time Alignment

### TR 특성

| 데이터 | 해상도 | TR당 대응 |
|--------|--------|----------|
| TextGrid (word) | ms-level | ~1-3 words/TR |
| TextGrid (phone) | ms-level | ~5-15 phonemes/TR |
| Audio | 44.1kHz | 88,200 samples/TR |
| fMRI | 2000ms | 1 volume/TR |

### Alignment 코드

```python
def align_words_to_tr(textgrid_path, n_trs, tr_s=2.0, feature='onset'):
    """
    TextGrid word tier를 TR-aligned feature로 변환.

    Args:
        textgrid_path: Path to .TextGrid file
        n_trs: Number of TRs in the fMRI run
        tr_s: TR in seconds (default 2.0)
        feature: 'onset' (word count), 'duration', or 'offset'

    Returns:
        np.array of shape (n_trs,)
    """
    import textgrid

    tg = textgrid.TextGrid.fromFile(textgrid_path)
    word_tier = tg.getFirst('word')

    result = np.zeros(n_trs)

    for interval in word_tier:
        if interval.mark not in ['', 'sp']:  # Skip silence
            onset_s = interval.minTime
            offset_s = interval.maxTime
            duration_s = offset_s - onset_s

            tr_idx = int(onset_s / tr_s)
            if tr_idx < n_trs:
                if feature == 'onset':
                    result[tr_idx] += 1
                elif feature == 'duration':
                    result[tr_idx] += duration_s

    return result
```

---

## 8.4 HRF Convolution

### SPM Canonical HRF for TR=2s

```python
from scipy.stats import gamma
import numpy as np

def spm_hrf(tr=2.0, oversampling=16):
    """
    Generate SPM canonical HRF.

    Returns:
        hrf: HRF sampled at TR resolution
    """
    dt = tr / oversampling
    t = np.arange(0, 32, dt)

    # Parameters from SPM
    a1, a2 = 6, 16
    b1, b2 = 1, 1
    c = 1/6

    hrf = gamma.pdf(t, a1, scale=b1) - c * gamma.pdf(t, a2, scale=b2)
    hrf = hrf / np.sum(hrf)

    # Downsample to TR
    hrf_tr = hrf[::oversampling]
    return hrf_tr

def convolve_with_hrf(feature_ts, tr=2.0):
    """Convolve feature timeseries with HRF."""
    hrf = spm_hrf(tr)
    convolved = np.convolve(feature_ts, hrf, mode='full')[:len(feature_ts)]
    return convolved
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

| 항목 | **UT Austin NL** | **Narratives** | **Le Petit Prince** |
|------|-----------------|----------------|---------------------|
| **N** | 9 | 345 | 112 |
| **Per-subj hours** | **~6-9.5h** | ~1h | ~1.5h |
| **Stories** | 84 unique | 27 shared | 1 book |
| **Scanner** | 3T Siemens Skyra | 3T Siemens | 3T |
| **TR** | 2.0s | 1.5s | 2.0s |
| **Language** | English | English | CN/EN/FR |
| **Preprocessing** | Custom (HDF5) | fMRIPrep | Custom |
| **Annotations** | TextGrid, Semantic | TextGrid, Semantic | Prosody, Syntax |
| **주요 응용** | Semantic decoding | Encoding models | Cross-linguistic |

### 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| **데이터량** | 피험자당 최대 (deep phenotyping) |
| **Task 유형** | Semantic reconstruction/decoding |
| **Noise ceiling** | Test story 반복으로 신뢰도 추정 가능 |
| **Surfaces** | Hand-corrected FreeSurfer |

### BEACON 내 포지셔닝

```
                    Low N ←──────────────────────→ High N
                         │                          │
                    UT Austin (9)              Narratives (345)
                         │                          │
                    High per-subj data         Low per-subj data
                         │                          │
                    Individual models          Group models
                         │                          │
                    Decoding focus             Encoding focus
```

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/utaustin.py` 생성
- [ ] `UTAustinDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("utaustin")`
- [ ] `load_fmri()`: HDF5 로딩 또는 fMRIPrep 결정
- [ ] `load_annotation()`: TextGrid 파싱
- [ ] `get_subjects()`: 9 subjects 반환
- [ ] `get_stories()`: 84 stories 반환

## Phase 2: Preprocessing 결정

- [ ] 기존 HDF5 사용 vs fMRIPrep 재전처리 결정
- [ ] 공간 일관성 확인 (MNI 여부)
- [ ] 필요 시 fMRIPrep 실행

## Phase 3: Timeseries Tasks 구현

- [ ] BM-WORDRATE task 구현
  - [ ] TextGrid → word count/TR 변환
  - [ ] HRF convolution
  - [ ] Correlation 평가
- [ ] BM-SEMANTIC-ENCODE task 구현
  - [ ] Word embedding 준비 (english1000sm.hf5 또는 BERT)
  - [ ] Ridge encoding model
  - [ ] Voxelwise correlation
- [ ] BM-SEMANTIC-DECODE task 구현
  - [ ] 역방향 Ridge model
  - [ ] 2AFC accuracy 계산

## Phase 4: Validation

- [ ] Test story (wheretheressmoke) noise ceiling 계산
- [ ] 3명 extended subjects 분석
- [ ] 결과 문서화

## Phase 5: Documentation

- [x] DATASETS.md 상태 업데이트 (📦 → ✅)
- [x] TASKS.md에 새 task 추가
- [ ] schemas.py 업데이트 (Web UI용)

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> LeBel, A., Wagner, L., Jain, S., Adhikari-Desai, A., Gupta, B., Morgenthal, A., Tang, J., Xu, L., & Huth, A. G. (2023). A natural language fMRI dataset for voxelwise encoding models. *Scientific Data*, 10, 555. [https://doi.org/10.1038/s41597-023-02437-z](https://doi.org/10.1038/s41597-023-02437-z)

## 관련 주요 논문

> Tang, J., LeBel, A., Jain, S., & Huth, A. G. (2023). Semantic reconstruction of continuous language from non-invasive brain recordings. *Nature Neuroscience*, 26, 858-866. [https://doi.org/10.1038/s41593-023-01304-9](https://doi.org/10.1038/s41593-023-01304-9)

> LeBel, A., Jain, S., & Huth, A. G. (2021). Voxelwise Encoding Models Show That Cerebellar Language Representations Are Highly Conceptual. *Journal of Neuroscience*, 41(49), 10341-10355.

> Jain, S., Vo, V. A., Wehbe, L., & Huth, A. G. (2020). Interpretable multi-timescale models for predicting fMRI responses to continuous natural speech. *Advances in Neural Information Processing Systems*, 33.

## OpenNeuro 링크

- **ds003020**: [https://openneuro.org/datasets/ds003020](https://openneuro.org/datasets/ds003020)

## GitHub 코드

- **HuthLab/deep-fMRI-dataset**: [https://github.com/HuthLab/deep-fMRI-dataset](https://github.com/HuthLab/deep-fMRI-dataset)

## 인용 형식

```bibtex
@article{lebel2023natural,
  title={A natural language fMRI dataset for voxelwise encoding models},
  author={LeBel, Amanda and Wagner, Lauren and Jain, Shailee and
          Adhikari-Desai, Aneesh and Gupta, Bhavin and Morgenthal, Allyson and
          Tang, Jerry and Xu, Lixiang and Huth, Alexander G},
  journal={Scientific Data},
  volume={10},
  number={1},
  pages={555},
  year={2023},
  publisher={Nature Publishing Group},
  doi={10.1038/s41597-023-02437-z}
}

@article{tang2023semantic,
  title={Semantic reconstruction of continuous language from non-invasive brain recordings},
  author={Tang, Jerry and LeBel, Amanda and Jain, Shailee and Huth, Alexander G},
  journal={Nature Neuroscience},
  volume={26},
  number={5},
  pages={858--866},
  year={2023},
  publisher={Nature Publishing Group},
  doi={10.1038/s41593-023-01304-9}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-06
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 ds003020 통합 문서화
