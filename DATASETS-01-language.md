# Language Domain

> Datasets focusing on language processing, semantic encoding, and speech comprehension.

---

### Narratives (ds002345)

| Item | Value |
|------|-------|
| **Description** | Largest naturalistic language fMRI dataset with 27 diverse spoken stories |
| **N** | 345 subjects, 891 scans |
| **Paradigm** | Passive listening to audio stories |
| **Stimuli** | Radio broadcasts, literary readings, live storytelling (~4.6h, ~43k words) |
| **Duration** | 3-56 min per story |
| **TR** | 1.5s |
| **Scanner** | 3T Siemens (Skyra & Prisma) |
| **Domains** | Language > Narrative |
| **Functions** | Semantic processing, Predictive coding, Inter-subject correlation |
| **Status** | ✅ Ready |
| **Path** | `/storage/connectome/kimbo/ds002345/derivatives/` |

**Key Papers**:
- [Nastase et al. (2021) *Sci Data*](https://doi.org/10.1038/s41597-021-01033-3) — Dataset paper
- [Hahamy et al. (2023) *Nat Neurosci*](https://doi.org/10.1038/s41593-023-01331-6) — Event boundaries

**Annotations**: Word/phoneme timestamps (Gentle), comprehension scores, demographics

---

### Le Petit Prince (ds003643)

| Item | Value |
|------|-------|
| **Description** | Multilingual fMRI corpus during audiobook listening (CN/EN/FR) |
| **N** | 112 (CN: 35, EN: 49, FR: 28) |
| **Paradigm** | Passive listening to audiobook |
| **Stimuli** | "The Little Prince" audiobook in 3 languages |
| **Duration** | ~90 min per language |
| **TR** | 2.0s |
| **Scanner** | 3T |
| **Domains** | Language |
| **Functions** | Semantic processing, Syntactic parsing, Cross-linguistic comparison |
| **Status** | ✅ Ready |
| **Path** | `/storage/connectome/kimbo/ds003643/derivatives/` |

**Key Papers**:
- [Li et al. (2022) *Sci Data*](https://doi.org/10.1038/s41597-022-01625-7) — Dataset paper

**Annotations**: Prosody (f0, intensity), word-level surprisal, phoneme/word timestamps, BERT/GloVe embeddings

---

### LPP Multi-talker 7T (ds005345)

| Item | Value |
|------|-------|
| **Description** | High-resolution 7T fMRI + EEG during single vs multi-talker speech |
| **N** | 26 Mandarin speakers |
| **Paradigm** | Selective attention to target speaker in multi-talker environment |
| **Stimuli** | Chinese "Le Petit Prince" with single/multi-talker conditions |
| **Duration** | ~40 min (4 conditions) |
| **TR** | 1.0s |
| **Scanner** | **7T** Siemens Terra (1.6mm voxel) |
| **Domains** | Language > Attention |
| **Functions** | Selective attention, Cocktail party effect, Speech stream segregation |
| **Status** | ✅ Ready |
| **Path** | `/storage/connectome/kimbo/ds005345/derivatives/` |

**Key Papers**:
- [Ma et al. (2025) *Sci Data*](https://doi.org/10.1038/s41597-025-05158-7) — Dataset paper

**Annotations**: Acoustic (f0, intensity, 1ms resolution), word-level (logfreq, POS, syntax), comprehension quiz

**Preprocessing**: fMRIPrep 20.2.0, MNI152NLin2009cAsym:res-2

**Unique**: 7T ultra-high field (1.6mm voxel), multi-talker cocktail party paradigm, Mandarin tonal language, EEG+fMRI multimodal

**BEACON Tasks**: BM-SEX, BM-AGE, BM-PROSODY-F0, BM-ATTENTION-TARGET (신규), BM-SPEAKER-SEGREGATION (신규)

---

### Forrest Gump 7T (ds000113)

| Item | Value |
|------|-------|
| **Description** | High-resolution 7T fMRI during audio-only movie listening (studyforrest.org) |
| **N** | 20 subjects |
| **Paradigm** | Passive listening to German audio description movie (for blind audience) |
| **Stimuli** | "Forrest Gump" German dubbed + audio description (시각 장애인용) |
| **Duration** | ~2h (8 runs × ~15min) |
| **TR** | 2.0s |
| **Voxel** | 1.4mm isotropic |
| **Scanner** | **7T** Siemens |
| **Coverage** | **Partial brain** (auditory cortex 중심) |
| **Domains** | Language > Narrative > Emotion |
| **Functions** | Auditory cognition, Music perception, Social perception, Mental imagery |
| **Status** | ⏸️ Blocked (Partial brain coverage) |
| **Path** | `/storage/connectome/kimbo/ds000113/` (✅ OpenNeuro 다운로드 완료 422G) |

**Key Papers**:
- [Hanke et al. (2014) *Sci Data*](https://doi.org/10.1038/sdata.2014.3) — Dataset paper (pioneering naturalistic 7T)

**Annotations**:
- `german_audio_description.csv`: 오디오 설명 전사 (573 segments, start/end/text)
- `scenes.csv`: 씬 경계 + 장소 정보 (198 scenes, time/location/INT-EXT)
- `segment_timing.csv`: Run별 시간 경계

**Unique**:
- **Audio-only**: 시각 정보 없이 청각만으로 narrative 처리 연구
- **Scene annotation**: 장면 전환, 실내/외 분류 등 풍부한 annotation
- **Behavioral questionnaire**: 음악 훈련, 언어 능력, 영화 친숙도 등 상세 설문
- **studyforrest.org ecosystem**: 동일 자극에 대한 다양한 modality 데이터 (3T visual, eye-tracking 등)

**Preprocessing**: Linear/non-linear alignment 존재 (자체 pipeline).

**⏸️ Blocked 사유**:
- **Partial brain coverage**: 2014년 7T 기술 한계로 36 slices만 촬영 (청각 피질 중심)
- Motor cortex, Visual cortex 등 상부/하부 뇌 영역 누락
- Whole-brain 분석 기반 BEACON task에 부적합
- 같은 7T라도 ds005345 (2024)는 whole brain 커버리지 가능 → 기술 발전 차이

**향후 검토**: 청각 피질 특화 분석이 필요한 경우 재검토 가능

**Comprehensive Report**: `/scratch/connectome/kimbo/beacon-notes/03-Literature/forrest-gump-7t-comprehensive-report.md`

---

### UT Austin Natural Language (ds003020)

| Item | Value |
|------|-------|
| **Description** | Extensive per-subject fMRI for semantic encoding/decoding research (Huth Lab) |
| **N** | 8 subjects (3F, 5M), ages 21-34 ⚠️ UTS09 제외 |
| **Paradigm** | Passive listening to podcast stories (The Moth Radio Hour) |
| **Stimuli** | 84 unique stories (Standard: 27, Extended: +57 for 3 subjects) |
| **Duration** | ~6h (standard) / ~9.5h (extended for UTS01-03) per subject |
| **Sessions** | 5-16 sessions per subject |
| **TR** | 2.0s |
| **TE** | 30.8ms |
| **Voxel Size** | 2.6mm isotropic |
| **Multiband** | Factor 2 |
| **Scanner** | 3T Siemens Skyra, 64-channel head coil |
| **Domains** | Language |
| **Functions** | Semantic encoding, Semantic decoding, Language reconstruction |
| **Status** | ✅ Ready (fMRIPrep 23.2.1) |
| **Path** | `/storage/connectome/kimbo/ds003020/derivatives/fmriprep/` |

**Key Papers**:
- [LeBel et al. (2023) *Sci Data*](https://doi.org/10.1038/s41597-023-02437-z) — Dataset paper
- [Tang et al. (2023) *Nat Neurosci*](https://doi.org/10.1038/s41593-023-01304-9) — GPT-based brain decoder (landmark)

**Annotations**:
- `TextGrids/*.TextGrid`: Word/phoneme alignments (hand-corrected via P2FA + Praat)
- `respdict.json`: TR counts per story (84 stories)
- `stimuli/*.wav`: Audio files (85 files)
- `freesurfer_subjdir/`: Hand-corrected cortical surfaces (8/9 subjects)
- `english1000sm.hf5`: Semantic feature space for encoding models

**Preprocessing** (Huth Lab Custom):
- Motion correction: FSL FLIRT
- Drift removal: Savitzky-Golay filter (120s window)
- Edge trimming: 10 TRs at start/end
- Normalization: Z-score per voxel
- Output: HDF5 files per subject per story

**Unique**:
- **Longest per-subject data**: ~6-9.5h vs ~1h for other datasets
- **Test story repetition**: "wheretheressmoke" repeated 5× per subject (noise ceiling)
- **Semantic reconstruction benchmark**: GPT brain decoder (Tang et al. 2023)
- **Localizers**: Visual category, Motor, Auditory localizers included

**BEACON Tasks (제안)**: BM-SEMANTIC-ENCODE, BM-SEMANTIC-DECODE, BM-WORDRATE, BM-NOISE-CEILING

**Comprehensive Report**: `/scratch/connectome/kimbo/beacon-notes/03-Literature/utaustin-nl-ds003020-comprehensive-report.md`

**⚠️ Notes**:
- N이 매우 작음 (8명) → Sex/Age prediction 부적합
- **UTS09 제외**: JSON sidecar 파일 누락으로 PhaseEncodingDirection 정보 없음 → SDC 불가, preprocessing consistency를 위해 제외
- fMRIPrep 23.2.1로 재전처리 완료 (2026-01-10), 기존 Huth Lab custom preprocessing도 `/storage/connectome/kimbo/ds003020/derivative/`에 보존

---

### Public Speaking (ds005920)

| Item | Value |
|------|-------|
| **Description** | fMRI during viewing of public speeches with varying effectiveness |
| **N** | 31 (22 valid after exclusions) |
| **Paradigm** | Passive viewing of informative speeches |
| **Stimuli** | YiXi talks (TED-like, Chinese), high vs low effectiveness |
| **Duration** | ~24 min × 2 runs |
| **TR** | 1.0s |
| **Scanner** | 3T Prisma |
| **Domains** | Engagement > Language |
| **Functions** | Neural synchrony, Audience engagement |
| **Status** | 🔄 fMRIPrep 진행중 |
| **Path** | `/storage/connectome/kimbo/ds005920/` (✅ 완료 129G, derivatives 포함 가능) |

**Key Papers**:
- [Wang et al. (2025) *Sci Data*](https://doi.org/10.1038/s41597-025-05017-5) — Dataset paper

**Annotations**: 18-dimension engagement ratings (independent raters)

**Unique**: High vs Low speech effectiveness comparison

---

### Natural Dialogue (ds004669)

| Item | Value |
|------|-------|
| **Description** | fMRI during spontaneous conversation with experimenter |
| **N** | ? |
| **Paradigm** | Active conversation (production + comprehension) |
| **Stimuli** | Spontaneous dialogue |
| **Duration** | ? |
| **TR** | ? |
| **Scanner** | 3T |
| **Domains** | Language > Social |
| **Functions** | Speech production, Temporal integration (1-32s timescales) |
| **Status** | 📦 Raw (✅ OpenNeuro 다운로드 완료 438G) |
| **Path** | `/storage/connectome/kimbo/ds004669/` |

**Key Papers**:
- [Yamashita et al. (2025) *Nat Hum Behav*](https://doi.org/10.1038/s41562-025-02231-4) — Timescale organization

**Unique**: Only interactive dialogue dataset, production vs comprehension contrast
