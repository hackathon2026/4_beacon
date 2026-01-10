# BEACON Datasets

Curated fMRI datasets for brain foundation model benchmarking.

> **Last Updated**: 2026-01-10

---

## Master Table

| Dataset | Modality | Rest | Domains | Functions | ID | N | TR | Scanner | Raw | Deriv | Status |
|---------|----------|------|---------|-----------|-----|---|-----|---------|-----|-------|--------|
| **Narratives** | Audio+Lang | ❌ | Language > Narrative | Semantic, Predictive coding, ISC | ds002345 | 345 | 1.5s | 3T Siemens | 1.1T | 877G | ✅ |
| **Le Petit Prince** | Audio+Lang | ❌ | Language | Semantic, Syntactic, Cross-lingual | ds003643 | 112 | 2.0s | 3T | 226G | 72G | ✅ |
| **Sherlock** | AV+Lang | ❌ | Narrative > Memory | Event segmentation, Episodic recall | ds001132 | 16 | 1.5s | 3T | 107G | 91G | ✅ |
| **Mr. Bean** | Visual | ❌ | Memory > Narrative | Temporal sequencing, Hippocampus | ds005215 | 53 | 1.0s | 3T | 192G | 131G | ✅ |
| **SONG** | AV+Lang | ✅ | Engagement > Emotion | Attention, State dynamics | ds004592 | 27 | 1.0s | 3T | 565G | ~500G | ✅ |
| **LPP Multi-talker 7T** | Audio+Lang | ❌ | Language > Attention | Cocktail party, Speech segregation | ds005345 | 26 | 1.0s | **7T** Siemens | 406G | 236G | ✅ |
| **UT Austin NL** | Audio+Lang | ❌ | Language | Semantic encoding/decoding | ds003020 | 8 | 2.0s | 3T Siemens | 389G | ~150G | ✅ |
| Forrest Gump 7T | Audio+Lang | ❌ | Language > Narrative | Auditory cognition, Music | ds000113 | 20 | 2.0s | **7T** | 422G | - | ⏸️ |
| Love Playlist | AV+Lang | ❌ | Memory > Social | Memorability, Social novelty | ds005468 | 24 | 1.0s | 3T | 21G | - | ⏸️ |
| Stanford Emotional | AV+Lang | ❌ | Emotion > Social | Empathy, Intent/Inference | ds006111 | 100 | 2.0s | 3T | 25G | - | ⏸️ |
| **Public Speaking** | AV+Lang | ❌ | Engagement > Language | Neural synchrony, Engagement | ds005920 | 31 | 1.0s | 3T Prisma | 129G | ~40G | 🔄 |
| Natural Dialogue | Audio+Lang | ❌ | Language > Social | Speech production, Temporal | ds004669 | ? | ? | 3T | 438G | - | 📦 |
| NNDb | AV+Lang | ✅ | Engagement > Vision | Passive viewing, NIH Toolbox | ds002837 | 86 | ? | 3T | 1.2T | ~1T | 📦 |
| FilmFestival | AV+Lang | ❌ | Memory > Emotion | Recall, Arousal | ds004042 | ? | ? | 3T | 2M | - | 📦 |
| **Emo-FiLM** | AV+Lang | ✅ | Emotion | CPM 50-item, Physio | ds004892 | 30 | ~2s | 3T | ~50G | - | 📦 |
| **REELMO** | AV+Lang | ❌ | Emotion | 20D Affect, Personality | - | 20 | (TBD) | 3T | 51G | - | 📦 |
| Game of Thrones | AV+Lang | ❌ | Social > Vision | Face perception, Person ID | ds004848 | ? | ? | 3T | 20G | - | 📦 |
| ParanoiaStory | Audio+Lang | ✅ | Emotion > Social | Paranoia trait, Social interpretation, ISC | ds001338 | 22 | 1.0s | 3T Siemens | 24G | ~15G | ✅ |
| **Grand Budapest Hotel** | AV+Lang | ❌ | Social > Narrative | Face processing, Event structure | ds003017 | 25 | 1.0s | 3T Prisma | 27G | ~50G | ✅ |
| **GBU Temporal Learning** | AV+Lang | ❌ | Memory > Narrative | Temporal structure, Learning | ds001545 | 30 | 1.5s | 3T Prisma | 20G | ~15G | ✅ |
| Pippi on the Run | AV+Lang | ❌ | Narrative | Multimodal, Language mapping | ds003688 | 30 | ? | 3T | 16G | - | 📦 |
| **HCP 7T Movie** | AV | ✅ | Vision > Cognition | Fluid Intelligence, Personality (HCP) | HCP | 184 | 1.0s | **7T** | (ConnectomeDB) | ✅ HCP Pipeline | 📦 |
| **NSD** | Visual | ❌ | Vision | Object/Scene, DNN-Brain | NSD | 8 | 1.6s | **7T** | (AWS) | ✅ GLMsingle | 📦 |
| **THINGS-fMRI** | Visual | ❌ | Vision | Object recognition, RSA | ds004192 | 3 | 1.5s | 3T Siemens | 146G | ✅ | ✅ |
| BOLD Moments | Visual | ❌ | Vision | Short event, Action | ds005165 | 10 | ? | 3T | 896G | - | 📦 |

**Status Legend**: ✅ Ready | 🔄 fMRIPrep 진행중 | ⏸️ Blocked | 📦 Raw/Need preprocessing

**Storage Notes**:
- **Raw**: 전체 BIDS 데이터셋 크기 (anat + func + auxiliary files)
- **Deriv (fMRI)**: fMRIPrep derivatives 중 func/ 폴더만 (preproc_bold.nii.gz)
- 총 **Ready** 용량: Raw ~2.9TB, Derivatives ~2.0TB

---

## Domain Legend

| Domain | Description | Key Brain Regions |
|--------|-------------|-------------------|
| **Language** | 언어 처리, 의미, 구문, 음운 | STG, IFG, Angular gyrus |
| **Memory** | 인코딩, 회상, 순서 기억 | Hippocampus, MTL |
| **Narrative** | 이벤트 구조, 시간 통합, 상황 모델 | PMC, Angular gyrus, Precuneus |
| **Emotion** | 정서 처리, 각성, 감정 조절 | Amygdala, Insula, vmPFC |
| **Social** | ToM, 얼굴/인물 인식, 의도 추론 | TPJ, mPFC, STS |
| **Engagement** | 주의, 몰입, 상태 변화 | FPN, DMN, Salience network |
| **Vision** | 시각 처리, 객체/장면 인식 | Visual cortex, LOC, PPA |

---

## Modality Legend

| Abbreviation | Description |
|--------------|-------------|
| **Audio+Lang** | 청각 자극 + 언어 콘텐츠 (음성 스토리, 오디오북 등) |
| **AV+Lang** | 시청각 자극 + 언어 콘텐츠 (영화, TV 시리즈, 비디오 등) |
| **Visual** | 시각 전용 (무성 영상, 이미지) |
| **Rest** | Resting-state fMRI 포함 여부 |

---

## Annotation Summary

각 데이터셋의 **공개된 annotation** 요약. Key Paper는 데이터셋 공개 논문과 핵심 발견 논문을 구분.

| Dataset | Key Papers | Stimuli Annotations | Individual Annotations |
|---------|------------|---------------------|------------------------|
| **Narratives** | [Nastase 2021](https://doi.org/10.1038/s41597-021-01033-3) (data), [Hahamy 2023](https://doi.org/10.1038/s41593-023-01331-6) (event) | Word/phoneme timestamps (Gentle), story transcripts | Comprehension scores, demographics |
| **Le Petit Prince** | [Li 2022](https://doi.org/10.1038/s41597-022-01625-7) | Prosody (f0, intensity), surprisal, word timestamps, BERT/GloVe embeddings | Demographics (sex, age, language) |
| **Sherlock** | [Chen 2017](https://doi.org/10.1038/nn.4450), [Baldassano 2017](https://doi.org/10.1016/j.neuron.2017.06.041) | Event boundaries, scene labels | Arousal/valence (external: [Ke 2025](https://doi.org/10.1371/journal.pcbi.1012994)), free recall transcripts |
| **Mr. Bean** | [Park 2025](https://doi.org/10.1038/s42003-025-08377-1) | Event structure (46 sub-events), BERT NSP | Content/ordering scores (recall-based) |
| **SONG** | [Song 2023](https://doi.org/10.7554/eLife.85487) | Engagement ratings (HRF convolved), HMM states | RTV (reaction time variability), trait questionnaires |
| **LPP Multi-talker 7T** | [Ma 2025](https://doi.org/10.1038/s41597-025-05158-7) | Acoustic (f0, intensity, 1ms), word-level (POS, syntax) | Comprehension quiz, attention condition |
| **UT Austin NL** | [LeBel 2023](https://doi.org/10.1038/s41597-023-02437-z) (data), [Tang 2023](https://doi.org/10.1038/s41593-023-01304-9) (decode) | Word/phoneme alignments (TextGrid), semantic features (1000dim) | Multiple repetitions per story (noise ceiling) |
| Forrest Gump 7T | [Hanke 2014](https://doi.org/10.1038/sdata.2014.3) | Audio description transcripts, scene boundaries (198 scenes) | Behavioral questionnaire (music, language, familiarity) |
| Love Playlist | [Kwon 2025](https://doi.org/10.1038/s41467-025-55833-x) | ❌ 미공개 (저자 연락 필요) | Event boundaries, memorability scores (미공개) |
| Stanford Emotional | [Reddan 2025](https://doi.org/10.1038/s41467-025-59931-8) | 24 emotional videos (AV/A/V conditions) | Intent/inference ratings, empathic accuracy |
| **Public Speaking** | [Wang 2025](https://doi.org/10.1038/s41597-025-05017-5) | YiXi talks (High/Low effectiveness) | Demographics (sex, age), 18-dimension engagement ratings (Figshare) |
| Natural Dialogue | [Yamashita 2025](https://doi.org/10.1038/s41562-025-02231-4) | Conversation transcripts | Turn-taking timing |
| **NNDb** | [Aliko 2020](https://doi.org/10.1038/s41597-020-00680-2) | 10 full-length films (피험자당 1개), Face annotation (얼굴 출현 시점, AFNI 1D) | NIH Toolbox scores (Fluid Cognition Composite T-score 1-99, Negative Affect T-score 40-100, Picture Vocabulary, List Sorting, Pattern Comparison, Picture Sequence Memory, Flanker), demographics (age 18-58세, sex 42F:44M), Resting-state fMRI 포함 |
| FilmFestival | [Lee 2022](https://doi.org/10.1016/j.dib.2022.108788) (data), [Lee & Chen 2022a](https://doi.org/10.1038/s41467-022-31951-8) (network), [Lee & Chen 2022b](https://doi.org/10.7554/eLife.73693) (boundaries), [Park 2025](https://doi.org/10.1038/s41562-025-02315-1) (arousal) | 10 short films (~5분 each), Movie onset timestamps (annotation/*.xlsx) | **Recall transcript** (자유 회상 전사, events.tsv, BEACON 내 유일), Recall ratings, Arousal ratings (GitHub: arousal_integration) |
| Grand Budapest Hotel | [Visconti di Oleggio Castello 2020](https://doi.org/10.1038/s41597-020-00735-4) | Movie onset/duration only (minimal) | Demographics (sex, age) |
| GBU Temporal Learning | [Aly 2018](https://doi.org/10.1162/jocn_a_01308) | Condition labels (Intact/Scrambled-Fixed/Scrambled-Random) | Demographics, repetition number |
| ParanoiaStory | [Finn 2018](https://doi.org/10.1038/s41467-018-04387-2) | Ambiguous social narrative (audio + text), 3 parts | GPTS-A paranoia trait score (16-40), demographics (sex, age) |
| Game of Thrones | [Noad 2024](https://doi.org/10.1093/cercor/bhae435) | Game of Thrones TV series clips (50-117초, ~13분), Category localiser (face/scene/scrambled, ROI 정의용) | **PI20** (Prosopagnosia Index, DP group 28명), **CFMT** (Cambridge Face Memory Test, 53명), **Game of Thrones Quiz** (73명, Face/Scene/Narrative questions, familiarity 측정), Group (Control 45 vs DP 28, BEACON 내 유일한 patient population), Familiarity (Familiar 36 vs Unfamiliar 37, BEACON 내 드뭄) |
| Pippi on the Run | [Berezutskaya 2022](https://doi.org/10.1038/s41597-022-01173-0) | "Pippi on the Run" film (6.5분, Swedish), Speech/music alternating blocks (30초씩, speech 7 blocks, music 6 blocks) | **Language dominance** (L 44명, possibly L 7명, R 5명, bilateral/inconclusive 소수, Wada/fMRI/fTCD/ECS 등 다양한 방법, BEACON 내 드뭄), Demographics (age 5-55세 mean 23.7±14.2, BEACON 내 가장 넓은 범위, 어린이 포함, sex F 37 M 26), Handedness (R 49명, L 9명), iEEG hemisphere (L 41명, R 7명, LR 3명), High-density grid (6명), Modality (iEEG 51명, fMRI 30명, Both 18명, BEACON 내 유일한 multimodal) |
| **REELMO** | [Sampaolo 2025](https://doi.org/10.1038/s41597-025-05159-6) | 60 full-length films + "Jojo Rabbit" (fMRI), DNN visual/acoustic/semantic features | 1,060h 20D affective reports (behavioral), Personality (Big Five), Empathy scores |
| **Emo-FiLM** | [Morgenroth 2025](https://doi.org/10.1038/s41597-025-04803-5) | 14 short films (total ~2.5h), Physio (HR, Resp, EDA) | 50-item CPM emotion annotation (44 raters consensus, mean agreement 0.38), Resting-state |
| **HCP 7T Movie** | [Van Essen 2013](https://doi.org/10.1016/j.neuroimage.2013.05.041) | CC + Hollywood clips (4 runs), REST1/REST4 | HCP Behavioral (PMAT24, NEO-FFI, NIH Toolbox), Demographics (age 22-35, ~50:50 sex) |
| **NSD** | [Allen 2022](https://doi.org/10.1038/s41593-021-00962-x) | 73,000 COCO images (9-10k/subject), Shared 1000 | Continuous recognition (old/new), RT, Noise ceiling (repeat trials), ROI masks (V1-V4, FFA, PPA, LOC) |
| **BOLD Moments** | [Lahner 2024](https://doi.org/10.1038/s41467-024-50310-3) | 1,102 3-second videos (Moments in Time, Memento10k), TSM ResNet50 features | Word/sentence descriptions, Memorability scores, 339 action categories |
| **THINGS-fMRI** | [Hebart 2023](https://doi.org/10.7554/eLife.82580) | Image-concept mapping (720 concepts, 8,740 images), GLMsingle betas | Noise ceiling, behavioral similarity (THINGS-behavior, 4.7M judgments) |

**Note**: "Individual Annotations"는 참가자별로 수집된 개인 응답/특성 (demographics, behavioral, recall 등)

---

## Storage Paths

```
# Ready (✅)
/storage/connectome/kimbo/ds002345/derivatives/    # Narratives
/storage/connectome/kimbo/ds003643/derivatives/    # Le Petit Prince
/storage/connectome/kimbo/Sherlock/derivatives/    # Sherlock
/storage/connectome/kimbo/Mr_Bean/derivatives/     # Mr. Bean (= ds005215)
/storage/connectome/kimbo/ds004592/derivatives/    # SONG
/storage/connectome/kimbo/ds005345/derivatives/    # LPP Multi-talker 7T (fMRIPrep 20.2.0)
/storage/connectome/kimbo/ds003020/derivative/     # UT Austin NL (Huth Lab custom preprocessing)
/storage/connectome/kimbo/ds004192/derivatives/    # THINGS-fMRI (fMRIPrep 20.2.0 + GLMsingle)

# Raw/Blocked
/storage/connectome/kimbo/ds000113/                # Forrest Gump 7T (✅ 완료, ⏸️ 7T Partial brain coverage)
/storage/connectome/kimbo/ds001545/                # GBU Temporal Learning (✅ 완료)
/storage/connectome/kimbo/ds003017/                # Grand Budapest Hotel (✅ 완료)
/storage/connectome/kimbo/ds005920/                # Public Speaking (✅ 완료 129G, derivatives 포함 가능, 🔄 fMRIPrep 진행중)
/storage/connectome/kimbo/ds004669/                # Natural Dialogue (✅ 완료 438G)
/storage/connectome/kimbo/ds005468/                # Love Playlist (✅ 완료 21G, ⏸️ annotation 미공개)
/storage/connectome/kimbo/ds002837/                # NNDb (✅ 완료 1.2T, derivatives 포함)
/storage/connectome/kimbo/ds004042/                # FilmFestival (❌ 미완료 2.0M, OpenNeuro 확인 필요)
/storage/connectome/kimbo/ds001338/                # ParanoiaStory (✅ 완료 24G, derivatives 포함 가능)
/storage/connectome/kimbo/ds004848/                # Game of Thrones (✅ 완료 20G)
/storage/connectome/kimbo/ds003688/                # Pippi on the Run (✅ 완료 16G)
/storage/connectome/kimbo/ds005165/                # BOLD Moments (✅ 완료 896G, OpenNeuro 크기 확인 필요)
/storage/connectome/kimbo/REELMO/                  # REELMO (✅ 완료 51G)
/storage/connectome/kimbo/arousal_integration/     # Emotion ratings (Sherlock, FNL, etc.)
/storage/connectome/kimbo/beh_ratings/             # Behavioral ratings
```

---

# Dataset Details

## Language Domain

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

---

## Memory Domain

### Mr. Bean (ds005215)

| Item | Value |
|------|-------|
| **Description** | Temporally scrambled movie for event sequencing study |
| **N** | 53 (65 total - 12 corrupted) |
| **Paradigm** | Movie watching + verbal recall |
| **Stimuli** | Mr. Bean museum episode (non-verbal comedy), scrambled order |
| **Duration** | 10 min (610 TRs) |
| **TR** | 1.0s |
| **Scanner** | 3T |
| **Domains** | Memory > Narrative |
| **Functions** | Episodic encoding, Temporal sequencing, Hippocampal systems |
| **Status** | ✅ Ready |
| **Path** | `/storage/connectome/kimbo/Mr_Bean/derivatives/` |

**Key Papers**:
- [Park et al. (2025) *Commun Biol*](https://doi.org/10.1038/s42003-025-08377-1) — Hippocampal event encoding

**Annotations**: Event structure (46 sub-events), BERT NSP values, content/ordering scores

**Known Issues**: 12 subjects excluded (raw data quality issues - `select_volumes`/`hmc_boldref_wf` fMRIPrep errors):
`BBN4K, BG4CW, EDOP8, NZJZN, PQ8JD, RTFX9, S3I4J, TIJD1, TPNCU, TV7EF, WF939, WLC4O`

---

### Love Playlist (ds005468)

| Item | Value |
|------|-------|
| **Description** | Korean web drama for social memory and hippocampal study |
| **N** | 24 |
| **Paradigm** | Movie watching + verbal recall |
| **Stimuli** | Korean romance web drama (3 episodes) |
| **Duration** | ~43 min movie + recall |
| **TR** | 1.0s |
| **Scanner** | 3T |
| **Domains** | Memory > Social |
| **Functions** | Memorability, Social novelty, Hippocampal subspaces |
| **Status** | ⏸️ Blocked (annotation 미공개) |
| **Path** | `/storage/connectome/kimbo/ds005468/` |

**Key Papers**:
- [Kwon et al. (2025) *Nat Commun*](https://doi.org/10.1038/s41467-025-55833-x) — Hippocampal subspaces

**Annotations**: Event boundaries, memorability scores (미공개, 저자 연락 필요)

---

### FilmFestival (ds004042)

| Item | Value |
|------|-------|
| **Description** | Short films (10개, ~5분 each) + Free spoken recall for memory and network structure study |
| **N** | 20명 (15 valid after exclusions: sub-3, 4, 5, 6, 15 excluded due to excessive motion) |
| **Age** | 20-33세 (mean: 26.2 ± 3.9) |
| **Sex** | Female 11명 (55%), Male 9명 (45%) |
| **Paradigm** | Movie watching (2 runs, ~50분) + **Free spoken recall** (1-2 runs, ~10-30분) |
| **Stimuli** | 10 short cinematic films (~5분 each, ~50분 total) |
| **Duration** | ~50분 (movies) + ~10-30분 (recall, variable) |
| **TR** | Unknown (추정: 2.0-2.5s, 확인 필요) |
| **Scanner** | 3T Siemens Skyra |
| **Domains** | Memory > Emotion |
| **Functions** | Memory encoding/retrieval, Event network structure, Mental context boundaries, Arousal-memory link |
| **Status** | 📦 Raw (fMRIPrep 필요) |
| **Path** | `/storage/connectome/kimbo/ds004042/` (❌ 미완료 2.0M, OpenNeuro 확인 필요) |

**Key Papers**:
- [Lee et al. (2022) *Data in Brief*](https://doi.org/10.1016/j.dib.2022.108788) — Dataset paper
- [Lee & Chen (2022a) *Nat Commun*](https://doi.org/10.1038/s41467-022-31951-8) — Memory from network structure (핵심 발견)
- [Lee & Chen (2022b) *eLife*](https://doi.org/10.7554/eLife.73693) — Mental context boundaries (핵심 발견)
- [Park et al. (2025) *Nat Hum Behav*](https://doi.org/10.1038/s41562-025-02315-1) — Arousal enhances memory

**Annotations**:
- `sub-*_task-recall_run-*_events.tsv`: **Recall transcript** (자유 회상 전사, BEACON 내 유일) — onset, duration, recall_transcript
- `annotation/*.xlsx`: Movie onset timestamps (human annotation, event boundaries)
- External (GitHub: arousal_integration): Recall ratings, Arousal ratings (Park 2025)

**Unique Features**:
- **Movie + Recall Paradigm**: BEACON 내 유일하게 영화 시청과 자유 회상이 함께 포함
- **Recall Transcript**: 회상 전사 포함 (BEACON 내 유일) — NLP 분석 가능
- **Short Films**: 10개 짧은 영화 (~5분 each, BEACON 내 유일)
- **Event Network Structure**: 이벤트 네트워크 구조 연구 (Lee & Chen 2022a) — network centrality로 기억 예측
- **Mental Context Boundaries**: 회상 중 정신적 맥락 경계 연구 (Lee & Chen 2022b) — generalized cortical pattern
- **Arousal-Memory Link**: 정서적 각성과 기억의 관계 (Park 2025)

**BEACON Tasks (제안)**:
- **BM-RECALL-SUCCESS ⭐** (Recall success classification, Lee & Chen 2022a 핵심)
- **BM-RECALL-BOUNDARIES ⭐** (Mental context boundaries detection, Lee & Chen 2022b 핵심)
- **BM-NETWORK-CENTRALITY ⭐** (Network centrality prediction, event network structure)
- BM-AROUSAL-RECALL (Arousal-recall link, Park 2025, annotation 필요)
- BM-EVENT-RECALL (Event recall classification)
- BM-SEX ⚠️ (N=15, 제한적)

**⚠️ Notes**:
- Valid N=15 (5명 excluded: sub-3, 4, 5, 6, 15 - excessive motion)
- 촬영 파라미터 확인 필요 (TR, voxel size, multiband 등)
- 5명(sub-8, 10, 15, 16, 18)은 recall run이 2개 (휴식 필요 또는 스캐너 제한 시간 초과)
- Movie video files는 저작권 문제로 공개되지 않음 (annotation 파일만 제공)
- Movie onset timestamps는 human annotator의 주관적 인식에 의존 (일부 전환이 명확하지 않음)

**Comprehensive Report**: `/scratch/connectome/kimbo/beacon-benchmark/docs/datasets/filmfestival/filmfestival-ds004042-comprehensive-report.md`

---

## Narrative Domain

### Sherlock (ds001132)

| Item | Value |
|------|-------|
| **Description** | BBC Sherlock watching + free verbal recall |
| **N** | 16 |
| **Paradigm** | Movie watching + free recall |
| **Stimuli** | BBC Sherlock "A Study in Pink" (S1E1) |
| **Duration** | 50 min (Part1: 25min, Part2: 25min) |
| **TR** | 1.5s |
| **Scanner** | 3T |
| **Domains** | Narrative > Memory > Emotion |
| **Functions** | Event segmentation, Episodic recall, Arousal processing |
| **Status** | ✅ Ready |
| **Path** | `/storage/connectome/kimbo/Sherlock/derivatives/` |

**Key Papers**:
- [Chen et al. (2017) *Nat Neurosci*](https://doi.org/10.1038/nn.4450) — Shared memory structure
- [Baldassano et al. (2017) *Neuron*](https://doi.org/10.1016/j.neuron.2017.06.041) — Event segmentation
- [Ke et al. (2025) *PLOS Comp Biol*](https://doi.org/10.1371/journal.pcbi.1012994) — Arousal prediction

**Annotations**: Arousal/valence ratings (external: GitHub jinke828), event boundaries, scene labels

**Caveats**: No demographic info (no sex/age tasks), cropping required for alignment

---

### Grand Budapest Hotel (ds003017)

| Item | Value |
|------|-------|
| **Description** | fMRI during socially-rich movie watching (Wes Anderson film) |
| **N** | 25 (13F, 12M) |
| **Paradigm** | Passive movie watching |
| **Stimuli** | "The Grand Budapest Hotel" (2014, second half ~51 min) |
| **Duration** | ~51 min (5 runs, 9-13 min each) |
| **TR** | 1.0s |
| **TE** | 33ms |
| **Voxel Size** | 2.5mm isotropic |
| **Slices** | 52 axial (full brain) |
| **Multiband** | Factor 4 |
| **Scanner** | 3T Siemens Prisma, 32-channel head coil |
| **Domains** | Social > Narrative |
| **Functions** | Face processing, Social cognition, Event structure |
| **Status** | ✅ Ready (fMRIPrep 23.2.1) |
| **Path** | `/storage/connectome/kimbo/ds003017/derivatives/` |

**Key Papers**:
- [Visconti di Oleggio Castello et al. (2020) *Sci Data*](https://doi.org/10.1038/s41597-020-00735-4) — Dataset paper

**Annotations**:
- `events.tsv`: 간단한 movie onset/duration만 제공
- ❌ Scene boundaries, face timestamps, emotion ratings 미제공 (외부 생성 필요)
- 저작권 문제로 영화 자체 공유 불가

**Preprocessing**:
- ✅ fMRIPrep 23.2.1 완료 (2026-01-07, 25/25 subjects, ~1.3h/subject)
- Quality (원 논문): tSNR 74.42±3.91, median FD 0.09mm, motion outliers 2.72%

**Unique**:
- **Fast TR (1.0s)**: 높은 시간 해상도
- **Social cognition**: 복잡한 사회적 상호작용, 다수 캐릭터
- **Face processing**: 많은 얼굴 클로즈업 (FFA, STS 연구 적합)
- **Fieldmaps**: Dual-echo GRE fieldmap 제공 (정확한 SDC 가능)
- **균형 잡힌 성별**: F:M = 13:12 (BM-SEX 적합)

**BEACON Tasks (제안)**: BM-SEX ✅, BM-AGE ⚠️ (좁은 범위), BM-FACE-ONSET* (annotation 필요)

**⚠️ Notes**:
- 연령 범위가 좁음 (22-31세, 9년 span) → Age regression 어려움
- Annotation 제한적 → Timeseries task는 외부 annotation 생성 필요
- Run 간 10초 overlap 있음 → 분석 시 처리 필요

**Comprehensive Report**: `/scratch/connectome/kimbo/beacon-notes/03-Literature/grand-budapest-hotel-ds003017-comprehensive-report.md`

---

### GBU Temporal Learning (ds001545)

| Item | Value |
|------|-------|
| **Description** | Temporal structure learning during movie watching (intact vs scrambled) |
| **N** | 30 (18F, 12M) |
| **Age** | 18-33세 (mean: 23.0 ± 4.2) |
| **Paradigm** | Movie watching with 3 conditions × 6 repetitions |
| **Stimuli** | "The Grand Budapest Hotel" clips (90s × 3 clips) |
| **Conditions** | Intact, Scrambled-Fixed, Scrambled-Random |
| **Duration** | ~30 min (3 runs) |
| **TR** | 1.5s |
| **Scanner** | 3T Siemens Prisma, 64-channel head coil |
| **Domains** | Memory > Narrative |
| **Functions** | Temporal structure learning, Posterior Medial Network, Event segmentation |
| **Status** | ✅ Ready (fMRIPrep 23.2.1) |
| **Path** | `/storage/connectome/kimbo/ds001545/derivatives/` |

**Key Papers**:
- [Aly et al. (2018) *J Cogn Neurosci*](https://doi.org/10.1162/jocn_a_01308) — Temporal structure learning

**Preprocessing**: ✅ fMRIPrep 23.2.1 완료 (2026-01-08, 30/30 subjects, ~0.6h/subject)

**Unique Features**:
- **Scrambling paradigm**: Same content, different temporal order
- **Learning tracking**: 6 repetitions per clip → learning trajectory
- **PMN focus**: Precuneus, PCC, Angular Gyrus, Hippocampus

**BEACON Tasks**:
- BM-SEX: ✅ (N=30, balanced 60/40)
- BM-TEMPORAL-CONDITION: ⭐ Novel task (3-class: Intact vs Scrambled-Fixed vs Scrambled-Random)

---

### Pippi on the Run (ds003688)

| Item | Value |
|------|-------|
| **Description** | Multimodal fMRI + iEEG during audiovisual movie (clinical language mapping) |
| **N** | 63 (fMRI: 30, iEEG: 51, Both: 18) |
| **Age** | 5-55세 (mean: 23.7 ± 14.2, BEACON 내 가장 넓은 범위!) |
| **Sex** | Female 37명 (58.7%), Male 26명 (41.3%) |
| **Paradigm** | Movie watching + Resting-state (clinical language mapping) |
| **Stimuli** | "Pippi på de sju haven" / "Pippi on the Run" (6.5분, Swedish, speech/music alternating blocks, 30초씩) |
| **Duration** | ~6.5분 (film) + rest (선택적) |
| **TR** | 0.608s (매우 빠름! PRESTO sequence, BEACON 내 가장 빠름) |
| **TE** | 31.221ms |
| **Flip Angle** | 10° |
| **Voxel Size** | 3mm isotropic (추정) |
| **Sequence** | 3T PRESTO (3D) |
| **Scanner** | 3T Philips Ingenia CX, MULTI COIL |
| **Domains** | Narrative > Language |
| **Functions** | Multimodal integration, Language mapping, Clinical language mapping, Speech vs Music contrast |
| **Status** | 📦 Raw (fMRIPrep 필요, PRESTO sequence 특수 처리 필요, 🔄 다운로드 중 16G, 8개 파일 남음) |
| **Path** | `/storage/connectome/kimbo/ds003688/` |

**Key Papers**:
- [Berezutskaya et al. (2022) *Sci Data*](https://doi.org/10.1038/s41597-022-01173-0) — Multimodal iEEG-fMRI dataset

**Annotations**:
- `participants.tsv`: Demographics (sex, age 5-55세), **Language dominance** (L/R/possibly L/bilateral/inconclusive, 59명 측정, Wada/fMRI/fTCD/ECS 등 다양한 방법), **Handedness** (R/L, 58명 측정), **iEEG hemisphere** (L/R/LR, 51명), **High-density grid** (yes/no, 6명 HD grid)
- `sub-*_ses-mri3t_task-film_run-1_events.tsv`: Speech/music blocks (30초씩 alternating, speech 7 blocks, music 6 blocks, 총 ~6.5분)
- `stimuli/annotations/*`: Movie annotations (확인 필요)

**Unique Features**:
- **Multimodal Data**: BEACON 내 유일한 fMRI + iEEG 동시 기록 (18명, BEACON 내 유일)
- **Clinical Population**: Epilepsy patients (언어 맵핑 목적, BEACON 내 드뭄)
- **Ultra-fast TR**: 0.608s PRESTO sequence (BEACON 내 가장 빠름, temporal resolution 극대화)
- **Age Diversity**: 5-55세 (50년 span, BEACON 내 가장 넓은 범위, 어린이 포함)
- **Language Dominance**: 언어 우성 반구 측정 (L 44명, possibly L 7명, R 5명, bilateral/inconclusive 소수, BEACON 내 드뭄)
- **Speech vs Music Blocks**: 30초씩 alternating (language mapping 핵심 contrast, Speech 7 blocks, Music 6 blocks)
- **iEEG Hemisphere**: L 41명, R 7명, LR 3명 (반구별 언어 처리 연구)
- **High-density Grid**: 6명 HD grid 포함 (더 높은 공간적 해상도)

**BEACON Tasks (제안)**:
- **BM-SPEECH-MUSIC ⭐** (Speech vs Music block classification, Language mapping 핵심, BEACON 내 unique)
- **BM-AGE ⭐** (Age regression, 5-55세, BEACON 내 가장 넓은 연령 범위, 어린이 포함)
- **BM-LANGUAGE-DOMINANCE ⭐** (Language dominance classification, L vs R vs bilateral, BEACON 내 드뭄)
- **BM-SPEECH-MUSIC-TIMESERIES ⭐** (Speech vs Music timeseries prediction, Ultra-fast TR 0.608s 활용, temporal dynamics)
- BM-SEX (Sex classification, N=30, Female 58.7% vs Male 41.3%)

**⚠️ Notes**:
- PRESTO sequence는 fMRIPrep에서 완전히 지원되지 않을 수 있음 (특수 처리 필요)
- 데이터 다운로드 완료 확인 필요 (8개 파일 남음)
- iEEG 데이터는 MNE-Python 또는 FieldTrip 사용 필요
- Clinical language mapping 목적이므로 수술 계획 관련 정보 포함
- Language dominance: L 44명 (대부분), possibly L 7명, R 5명 (소수), bilateral/inconclusive 소수
- Speech/music blocks: 30초씩 alternating (speech 7 blocks, music 6 blocks, 총 ~6.5분)
- Events.tsv 파일 확인 완료 (speech/music block timing 정확히 제공됨)

**Comprehensive Report**: `/scratch/connectome/kimbo/beacon-benchmark/docs/datasets/pippi-on-the-run/pippi-on-the-run-ds003688-comprehensive-report.md`

---

## Emotion Domain

### Emo-FiLM (ds004892)

| Item | Value |
|------|-------|
| **Description** | Multimodal emotion research dataset with 50-item CPM annotation + physiological data |
| **N** | 30 fMRI subjects + 44 annotation raters |
| **Age** | (확인 필요) |
| **Paradigm** | Movie watching with real-time emotion ratings |
| **Stimuli** | 14 short films (총 ~2.5시간) |
| **Duration** | ~2.5시간 (14 films) |
| **TR** | ~2s (확인 필요) |
| **Scanner** | 3T |
| **Domains** | Emotion |
| **Functions** | Component Process Model (50 emotion items), Valence/Arousal, Physiological integration |
| **Physiological** | ✅ Heart Rate, Respiration, EDA (피부전도) |
| **Resting-state** | ✅ 포함 |
| **Status** | 📦 Raw (fMRIPrep 필요) |
| **Path** | `/storage/connectome/kimbo/ds004892/` (다운로드 필요) |

**Key Papers**:
- [Morgenroth et al. (2025) *Sci Data*](https://doi.org/10.1038/s41597-025-04803-5) — Dataset paper

**Annotations** (ds004872):
- **50개 정서 항목** (Component Process Model 기반):
  - Discrete Emotions: joy, sadness, fear, anger, surprise, disgust, contempt
  - Appraisal: novelty, pleasantness, goal relevance, coping potential
  - Motivation: approach, avoidance
  - Motor Expression: facial, vocal, postural
  - Physiological Response: heart pounding, sweating, breathing
  - Feeling: valence, arousal
- **Inter-rater Agreement**: Mean 0.38 (44 raters consensus)
- **Physio data**: HR, Respiration, EDA (동시 측정)

**Unique Features**:
- **CPM 기반 50개 정서 항목**: BEACON 내 가장 상세한 정서 annotation
- **Physiological Data 포함**: fMRI + HR + Resp + EDA (BEACON 내 유일)
- **44 raters consensus**: 높은 신뢰도의 ground truth
- **14개 다양한 단편 영화**: 다양한 정서 범위 커버
- **Resting-state 포함**: Task-Rest 비교 가능

**BEACON Tasks (제안)**:
- **BM-VALENCE-TS ⭐** (Valence timeseries prediction)
- **BM-AROUSAL-TS ⭐** (Arousal timeseries prediction)
- **BM-DISCRETE-EMOTION ⭐** (6-way discrete emotion classification)
- **BM-PHYSIO-HR ⭐** (Heart rate prediction from fMRI)
- BM-PHYSIO-EDA (Skin conductance prediction)
- BM-APPRAISAL-NOVELTY (Novelty appraisal regression)

**⚠️ Notes**:
- N=30으로 BM-SEX, BM-AGE는 경계선 (participants.tsv 확인 필요)
- fMRI (ds004892)와 Annotation (ds004872) 별도 다운로드 필요
- Physio data 전처리 필요 (BIDS physio format)

**Comprehensive Report**: `docs/datasets/emofilm/emofilm-ds004892-comprehensive-report.md`

---

### REELMO

| Item | Value |
|------|-------|
| **Description** | 1,060시간 정서 annotation을 가진 대규모 영화 시청 데이터셋 |
| **N (Behavioral)** | 161명 (60개 영화, 1,060h annotation) |
| **N (fMRI)** | 20명 ("Jojo Rabbit" 시청) |
| **fMRI Sessions** | 2 sessions × ~1h = ~2h/subject |
| **Total fMRI Time** | 40h (20 subjects × 2h) |
| **Paradigm** | Movie watching with real-time 20D emotion ratings |
| **Stimuli** | 60 full-length movies (behavioral) + "Jojo Rabbit" (fMRI) |
| **Duration** | ~108min ("Jojo Rabbit", 2 sessions) |
| **TR** | (확인 필요) |
| **Scanner** | 3T (추정) |
| **Domains** | Emotion |
| **Functions** | 20D affective processing, Personality-emotion link, DNN encoding |
| **Status** | 📦 Raw (✅ 완료 51G) |
| **Path** | `/storage/connectome/kimbo/REELMO/` |

**Key Papers**:
- [Sampaolo et al. (2025) *Sci Data*](https://doi.org/10.1038/s41597-025-05159-6) — 1,060h affective reports

**Annotations**:
- **20개 정서 상태**: Moment-by-moment continuous annotation
  - Positive: Joy, Amusement, Hope, Pride, Love
  - Negative: Sadness, Fear, Anger, Disgust, Shame
  - Complex: Surprise, Nostalgia, Suspense, Empathy
  - Dimensional: Valence, Arousal, Dominance
- **Personality traits**: Big Five (O, C, E, A, N)
- **Empathy scores**: Cognitive/Affective empathy
- **DNN Features**: Visual + Acoustic + Semantic features

**Unique Features**:
- **1,060시간 annotation**: BEACON 내 최대 규모 정서 annotation
- **60개 full-length 영화**: BEACON 내 최다 영화
- **161명 behavioral subjects**: 대규모 개인차 연구 가능
- **Personality-Emotion Link**: 성격-공감-정서 삼각 관계 연구
- **DNN Features 제공**: Visual + Acoustic + Semantic embeddings

**fMRI Validation Results** (원 논문):
- ISC: 청각/시각 영역 강한 동기화, Transmodal 영역 확장
- Affective Encoding: vmPFC (R²=0.093), Amygdala (R²=0.050), sgACC (R²=0.071)

**BEACON Tasks (제안)**:
- **BM-EMOTION-20 ⭐** (20D emotion timeseries prediction)
- **BM-VALENCE-TS ⭐** (Valence timeseries prediction)
- **BM-AROUSAL-TS ⭐** (Arousal timeseries prediction)
- BM-PERSONALITY (Big Five trait prediction from fMRI)
- BM-EMPATHY (Empathy score prediction)
- BM-DNN-EMOTION-ENCODING (DNN features → Emotion prediction)

**⚠️ Notes**:
- fMRI N=20으로 BM-SEX, BM-AGE 부적합
- fMRI는 "Jojo Rabbit"만 (behavioral은 60개 영화)
- DNN features 활용 시 encoding model task 가능

**Comprehensive Report**: `docs/datasets/reelmo/reelmo-comprehensive-report.md`

---

### Stanford Emotional (ds006111)

| Item | Value |
|------|-------|
| **Description** | Empathic accuracy with intent/inference ratings |
| **N** | 100 |
| **Paradigm** | Watching emotional narrative videos, rating target emotions |
| **Stimuli** | 24 autobiographical emotional videos (AV/A/V conditions) |
| **Duration** | ~35 min |
| **TR** | 2.0s |
| **Scanner** | 3T |
| **Domains** | Emotion > Social |
| **Functions** | Empathy, Intent/Inference, Emotional understanding |
| **Status** | ⏸️ Blocked (T1w 미다운로드) |

**Key Papers**:
- [Reddan et al. (2025) *Nat Commun*](https://doi.org/10.1038/s41467-025-59931-8)

---

### ParanoiaStory (ds001338)

| Item | Value |
|------|-------|
| **Description** | Ambiguous social narrative designed to elicit individual variation in paranoia |
| **N** | 22 (11F, 11M) — perfect sex balance |
| **Age** | 19-35세 (mean: 27.0 ± 4.4) |
| **Paradigm** | Passive listening to ambiguous audio story |
| **Stimuli** | "The Amazon Clinic" — original fiction with social trust/suspicion themes (21:50 min) |
| **Duration** | ~22 min (3 runs: 8:46 + 7:32 + 5:32) |
| **TR** | 1.0s |
| **TE** | 30ms |
| **Voxel Size** | 2.0mm isotropic |
| **Multiband** | Factor 4 |
| **Scanner** | 3T Siemens TimTrio |
| **Domains** | Emotion > Social > Narrative |
| **Functions** | Social interpretation, Paranoia trait prediction, Theory of Mind, ISC |
| **Status** | ✅ Ready (fMRIPrep 23.2.1 완료, 22/22, ~38분/subject) |
| **Path** | `/storage/connectome/kimbo/ds001338/` (derivatives: `/storage/connectome/kimbo/ds001338/derivatives/`) |

**Key Papers**:
- [Finn et al. (2018) *Nat Commun*](https://doi.org/10.1038/s41467-018-04387-2) — Trait paranoia shapes ISC

**Annotations**:
- `participants.tsv`: GPTS-A paranoia score (16-40), sex, age
- `stimuli/`: Audio files (3 parts) + full text transcript
- Story designed with intentional social ambiguity (trust vs. suspicion)

**Unique**:
- **GPTS-A Score**: 유일하게 paranoia trait 측정 포함 (BEACON 내 unique)
- **Perfect Sex Balance**: 11F:11M = 1:1 비율
- **Designed Ambiguity**: 동일 자극에 대한 다른 해석 연구
- **Fast TR (1.0s)**: Multiband 4로 높은 시간 해상도

**BEACON Tasks**: BM-PARANOIA ⭐ (신규), BM-SEX ✅, BM-AGE ⚠️

**Comprehensive Report**: `/scratch/connectome/kimbo/beacon-benchmark/docs/datasets/paranoia-story/paranoia-story-ds001338-comprehensive-report.md`

---

## Engagement Domain

### SONG (ds004592)

| Item | Value |
|------|-------|
| **Description** | Multi-context study: sitcom, documentary, gradCPT, rest |
| **N** | 27 (15F, 12M) |
| **Paradigm** | Movie watching + continuous performance task + rest |
| **Stimuli** | Korean sitcom (2 eps), nature documentary, gradCPT (face/scene) |
| **Duration** | ~100 min (7 runs) |
| **TR** | 1.0s |
| **Scanner** | 3T |
| **Domains** | Engagement > Emotion |
| **Functions** | Sustained attention, State dynamics, Engagement |
| **Status** | ✅ Ready |
| **Path** | `/storage/connectome/kimbo/ds004592/derivatives/` |

**Key Papers**:
- [Song et al. (2023) *eLife*](https://doi.org/10.7554/eLife.85487) — Neural dynamics in shared state space

**Annotations**: Engagement ratings (HRF convolved), RTV, HMM states, trait scores

---

### NNDb (ds002837)

| Item | Value |
|------|-------|
| **Description** | Naturalistic Neuroimaging Database - 10 full-length movies with NIH Toolbox individual differences |
| **N** | 86 (42F, 44M) |
| **Age** | 18-58세 (mean: 26.7 ± 10.1, 40년 span) |
| **Paradigm** | Passive movie watching + resting-state |
| **Stimuli** | 10 full-length feature films (91-148 min each, diverse genres) |
| **Duration** | ~91-148 min per movie (3-4 runs) |
| **TR** | Unknown (추정: 2.0-2.5s, 확인 필요) |
| **Scanner** | 3T Siemens |
| **Domains** | Engagement > Vision |
| **Functions** | Passive viewing, Individual differences (NIH Toolbox), Resting-state comparison |
| **Status** | 📦 Raw (fMRIPrep 필요) |
| **Path** | `/storage/connectome/kimbo/ds002837/` (✅ OpenNeuro 다운로드 완료 1.2T, derivatives 포함) |

**Key Papers**:
- [Aliko et al. (2020) *Sci Data*](https://doi.org/10.1038/s41597-020-00680-2) — Dataset paper

**Annotations**:
- `nih_toolbox_demographics.csv`: Demographics + NIH Toolbox 요약 (Fluid Cognition, Negative Affect)
- `nih_toolbox_scores.csv`: NIH Toolbox 세부 점수 (인지 능력, 정서 상태)
- `nih_toolbox_data.csv`: NIH Toolbox 원시 데이터 (47,949 rows)
- `stimuli/*_face-annotation.1D`: 얼굴 출현 시점 annotation (AFNI 1D format)
- `participants.tsv`: BIDS 표준 참가자 정보 (age, sex, task=movie name)

**Movies (10개, 각 피험자는 1개만 시청)**:
- **500 Days of Summer** (20명): 로맨틱 코미디, 95분
- **Citizenfour** (18명): 다큐멘터리, 114분
- **The Usual Suspects** (6명): 크라임 스릴러, 106분
- **Pulp Fiction** (6명): 범죄/드라마, 154분
- **The Shawshank Redemption** (6명): 드라마, 142분
- **The Prestige** (6명): 미스터리/스릴러, 130분
- **Back to the Future** (6명): SF/코미디, 116분
- **Split** (6명): 스릴러/호러, 117분
- **Little Miss Sunshine** (6명): 코미디/드라마, 101분
- **12 Years a Slave** (6명): 드라마/역사, 134분

**Unique Features**:
- **10개 영화**: BEACON 내 유일하게 서로 다른 영화를 포함 (피험자당 1개만 시청)
- **NIH Toolbox**: BEACON 내 유일하게 NIH Toolbox 포함 (인지/정서 종합 측정)
  - Fluid Cognition Composite (T-score 1-99)
  - Negative Affect Summary (T-score 40-100)
  - Picture Vocabulary, List Sorting, Pattern Comparison, Picture Sequence Memory, Flanker 등
- **Resting-state 포함**: BEACON 내 드뭄 (영화 전후 resting-state fMRI)
- **넓은 연령 범위**: 18-58세 (40년 span, BEACON 내 최대 범위 중 하나)
- **Face annotation**: 얼굴 출현 시점 annotation 제공 (10개 영화 모두)
- **거의 완벽한 성별 균형**: 42F:44M (48.8% vs 51.2%)

**BEACON Tasks (제안)**:
- BM-SEX ✅ (거의 완벽한 균형, N=86)
- BM-AGE ✅ (넓은 범위 40년, N=86)
- **BM-COGNITION ⭐** (Fluid Cognition T-score regression, BEACON 내 unique)
- **BM-EMOTION ⭐** (Negative Affect T-score regression, BEACON 내 unique)
- BM-VOCABULARY (Picture Vocabulary T-score regression)
- BM-FACE-DETECTION (Face presence prediction per TR, face annotation 활용)
- BM-MOVIE-CLASS (10-way movie classification, ⚠️ class imbalance 주의)

**⚠️ Notes**:
- Missing data: Fluid Cognition에 4명 missing (sub-2, sub-23, sub-32, sub-44) → BM-COGNITION task 시 N=82로 감소
- 일부 영화(6명 그룹)에서 성별 불균형 존재 (특히 The Prestige: 0F:6M)
- 촬영 파라미터 확인 필요 (TR, voxel size, multiband 등)
- Face annotation은 AFNI 1D 형식이므로 Python으로 변환 필요

**Comprehensive Report**: `/scratch/connectome/kimbo/beacon-benchmark/docs/datasets/nndb/nndb-ds002837-comprehensive-report.md`

---

### Public Speaking (ds005920)

| Item | Value |
|------|-------|
| **Description** | fMRI during viewing of public speeches with varying effectiveness |
| **N** | 31 (14F, 17M; 22 valid after exclusions) |
| **Age** | 19-31세 (mean: 22.29 ± 2.84) |
| **Paradigm** | Passive viewing of informative speeches |
| **Stimuli** | YiXi talks (Chinese TED-like), High vs Low effectiveness |
| **Duration** | ~24 min × 2 runs (~48 min total) |
| **TR** | 1.0s |
| **TE** | 34ms |
| **Voxel Size** | 2.5mm isotropic |
| **Slices** | 52 (full brain) |
| **Multiband** | Factor 4 |
| **Scanner** | 3T Siemens Prisma |
| **Domains** | Engagement > Language |
| **Functions** | Neural synchrony, Audience engagement, Speech effectiveness |
| **Status** | 🔄 fMRIPrep 진행중 |
| **Path** | `/storage/connectome/kimbo/ds005920/` |

**Key Papers**:
- [Wang et al. (2025) *Sci Data*](https://doi.org/10.1038/s41597-025-05017-5) — Dataset paper

**Annotations**:
- `participants.tsv`: Demographics (sex, age), condition assignment (HSS/LSS per run)
- External (Figshare): 18-dimension engagement ratings from independent raters

**Unique Features**:
- **Controlled comparison**: Same topic, different delivery effectiveness
- **Multi-dimensional engagement**: 18 dimensions (vs 1-2 in other datasets)
- **Chinese naturalistic**: Only Chinese video stimulus in BEACON
- **Fast TR**: 1.0s with multiband 4

**BEACON Tasks**:
- BM-SEX ✅ (balanced 45:55)
- BM-AGE ⚠️ (narrow range, hard)
- BM-SPEECH-EFFECTIVENESS ⭐ (High vs Low classification)
- BM-ENGAGE-18D ⭐ (18-dimension engagement prediction)

**⚠️ Notes**:
- 2 subjects (sub-014, sub-028) have only 1 run
- 9 subjects excluded in original paper (QC needed)
- External annotation requires Figshare download

**Comprehensive Report**: `docs/datasets/public-speaking-ds005920-comprehensive-report.md`

---

## Vision Domain

### HCP 7T Movie

| Item | Value |
|------|-------|
| **Description** | Human Connectome Project 7T ultra-high field fMRI during movie watching |
| **N** | 184 (7T scanned), 178 (movie-watching data) |
| **Age** | 22-35세 (HCP Young Adult) |
| **Sex** | ~50:50 (HCP 전체 균형) |
| **Paradigm** | Passive movie clip watching + Resting-state |
| **Stimuli** | Creative Commons (CC) + Hollywood (HO) movie clips |
| **Duration** | ~1시간 (4 movie runs × ~12-14min) + 2 REST runs |
| **TR** | 1000ms |
| **TE** | 22.2ms |
| **Flip Angle** | 45° |
| **Voxel Size** | **1.6mm isotropic** (ultra-high resolution) |
| **Multiband** | Factor 5 |
| **Scanner** | **7T** Siemens Magnetom, 32-channel Nova |
| **Institution** | CMRR, University of Minnesota |
| **Domains** | Vision > Cognition |
| **Functions** | Visual hierarchy, Fluid intelligence prediction, Personality prediction |
| **Preprocessing** | ✅ HCP Minimal Preprocessing Pipeline + ICA-FIX |
| **Resting-state** | ✅ REST1, REST4 포함 |
| **Status** | 📦 별도 접근 필요 (ConnectomeDB) |

**Key Papers**:
- [Van Essen et al. (2013) *NeuroImage*](https://doi.org/10.1016/j.neuroimage.2013.05.041) — HCP overview
- [Glasser et al. (2013) *NeuroImage*](https://doi.org/10.1016/j.neuroimage.2013.04.127) — Minimal preprocessing
- [Finn et al. (2018) *Nat Commun*](https://doi.org/10.1038/s41467-018-04387-2) — Movie-watching ISC

**Data Access**:
- **ConnectomeDB**: https://db.humanconnectome.org/
- 계정 등록 + Data Use Terms 동의 필요
- Aspera Connect 권장 (대용량 다운로드)

**Session Structure**:
```
Session 1: REST1 (~15min) + MOVIE1 (~12min) + MOVIE2 (~14min)
Session 4: REST4 (~15min) + MOVIE3 (~12min) + MOVIE4 (~14min)
```

**Behavioral Data** (HCP 측정):
- **Fluid Intelligence**: PMAT24 (Progressive Matrices)
- **Processing Speed**: Pattern Comparison, ProcSpeed
- **Memory**: PicSeq, ListSort
- **Personality**: NEO-FFI Big Five (O, C, E, A, N)
- **Emotion**: ASR (Adult Self-Report)
- **Language**: PicVocab, ReadEng

**Unique Features**:
- **7T Ultra-high Field**: 1.6mm voxel (BEACON 내 가장 높은 해상도)
- **대규모 N**: 184명 (7T 데이터 중 최대 규모)
- **광범위한 HCP Behavioral**: 수백 개 인지/성격/정서 측정치
- **3T-7T Paired Data**: 모든 7T 피험자가 3T에서도 스캔됨
- **완전 전처리**: HCP Pipeline + ICA-FIX 적용 완료
- **Resting-state 포함**: Movie vs Rest 비교 가능

**BEACON Tasks (제안)**:
- **BM-COGNITION-FLUID ⭐** (PMAT24 fluid intelligence prediction)
- **BM-SEX ✅** (N=178, balanced)
- **BM-PERSONALITY ⭐** (NEO-FFI Big Five prediction)
- BM-PROCSPEED (Processing speed prediction)
- BM-AGE ⚠️ (22-35세 좁은 범위로 어려움)
- BM-MOVIE-REST-FC (Functional connectivity: movie vs rest)

**⚠️ Notes**:
- ConnectomeDB 등록 필요 (무료)
- Restricted data (연령 등) 접근 시 추가 동의 필요
- 데이터 용량 큼 (수 TB)
- 연령 범위가 좁아 BM-AGE는 어려움

**Comprehensive Report**: `docs/datasets/hcp-7t-movie/hcp-7t-movie-comprehensive-report.md`

---

### NSD (Natural Scenes Dataset)

| Item | Value |
|------|-------|
| **Description** | 대규모 7T fMRI for 73,000 COCO images - AI-brain alignment benchmark |
| **N** | 8 subjects (dense sampling: ~30-40h/subject) |
| **Age** | 19-32세 |
| **Sex** | 5F, 3M |
| **Paradigm** | Continuous recognition task (old/new judgment) |
| **Stimuli** | 73,000 unique COCO images (9,000-10,000/subject) |
| **Sessions** | 30-40 sessions/subject (1년에 걸쳐) |
| **Trials** | 22,500-30,000 trials/subject |
| **Duration** | ~30-40h/subject |
| **TR** | 1600ms |
| **TE** | 22.0ms |
| **Flip Angle** | 68° |
| **Voxel Size** | **1.8mm isotropic** |
| **Multiband** | Factor 2 |
| **Scanner** | **7T** Siemens Magnetom, 32-channel |
| **Institution** | CMRR, University of Minnesota |
| **Domains** | Vision |
| **Functions** | Object recognition, Scene reconstruction, DNN-brain alignment |
| **Preprocessing** | ✅ GLMsingle single-trial betas 제공 |
| **Status** | 📦 별도 접근 필요 (AWS Open Data) |

**Key Papers**:
- [Allen et al. (2022) *Nat Neurosci*](https://doi.org/10.1038/s41593-021-00962-x) — Dataset paper
- [Prince et al. (2022) *eLife*](https://doi.org/10.7554/eLife.77599) — GLMsingle
- [Takagi & Nishimoto (2023) *CVPR*](https://doi.org/10.1109/CVPR52729.2023.01389) — Image reconstruction

**Data Access**:
- **Website**: https://naturalscenesdataset.org/
- **AWS S3**: s3://natural-scenes-dataset (공개)
- **Registry**: https://registry.opendata.aws/nsd/

**Annotations**:
- **COCO Annotations**: 80 object categories, instance segmentation, 5 captions/image
- **Trial Info**: Image ID, onset, duration, response (old/new), RT
- **Shared 1000**: 모든 8명이 공유하는 1,000개 이미지 (inter-subject comparison)
- **ROI Masks**: V1-V4, FFA, PPA, OPA, LOC, EBA (retinotopy + localizers)
- **Noise Ceiling**: Split-half reliability (반복 측정)

**Available Data**:
- `nsddata_betas/`: Single-trial betas (native, fsaverage, MNI)
- `nsddata_timeseries/`: Raw timeseries
- `nsddata_stimuli/`: 73,000 images
- `nsddata_behavior/`: Behavioral responses
- Eye tracking, Pulse/respiration, Diffusion MRI

**Unique Features**:
- **~30-40h/subject**: BEACON 내 가장 긴 per-subject 스캔 시간
- **73,000 images**: BEACON 내 최다 이미지
- **COCO database**: 표준 컴퓨터 비전 벤치마크와 직접 연결
- **GLMsingle betas**: 최적화된 single-trial estimates
- **Noise ceiling**: 예측 가능한 최대 성능 추정 가능
- **Image reconstruction benchmark**: Diffusion model 기반 재구성의 de facto 표준

**BEACON Tasks (제안)**:
- **BM-DNN-ENCODING ⭐** (DNN features → Brain prediction, noise-normalized R²)
- **BM-OBJECT-80 ⭐** (80-way COCO object classification)
- **BM-RSA-COCO ⭐** (Neural-semantic RDM correlation)
- BM-SCENE-TYPE (Indoor/Outdoor classification)
- BM-OBJECT-PRESENCE (Multi-label object detection)

**⚠️ Notes**:
- N=8로 BM-SEX, BM-AGE **부적합** (Within-subject 분석 최적화)
- 데이터 용량 큼 (수 TB)
- GLMsingle betas 사용 권장 (raw timeseries 대비 성능 향상)

**Comprehensive Report**: `docs/datasets/nsd/nsd-comprehensive-report.md`

---

### THINGS-fMRI (ds004192)

| Item | Value |
|------|-------|
| **Description** | Large-scale fMRI during object image viewing (720 categories, 8,740 images) |
| **N** | 3 (dense sampling: ~14h/subject, 12 sessions each) |
| **Age** | ~25세 (mean: 25.33) |
| **Paradigm** | Object image viewing + oddball detection |
| **Stimuli** | 8,740 unique object images from 720 concepts (THINGS database) |
| **Duration** | ~70 min/session × 12 sessions = ~14h/subject |
| **TR** | 1.5s |
| **Voxel Size** | 2mm isotropic |
| **Slices** | 60 axial (whole-brain) |
| **Scanner** | 3T Siemens Prisma, 32-channel head coil |
| **Domains** | Vision |
| **Functions** | Object recognition, Representational similarity, Encoding models |
| **Status** | ✅ Ready (fMRIPrep 20.2.0 + GLMsingle derivatives on OpenNeuro) |
| **Path** | `/storage/connectome/kimbo/ds004192/` |

**Key Papers**:
- [Hebart et al. (2023) *eLife*](https://doi.org/10.7554/eLife.82580) — Dataset paper
- [Hebart et al. (2019) *PLOS ONE*](https://doi.org/10.1371/journal.pone.0223792) — THINGS database

**Annotations**:
- Image-concept mapping (720 concepts, 12 exemplars each)
- Behavioral similarity (4.7M triplet judgments, external THINGS-behavior)
- Single-trial betas (GLMsingle derivatives)

**Preprocessing**:
- ✅ fMRIPrep 20.2.0 derivatives included on OpenNeuro
- ✅ GLMsingle single-trial betas available
- ✅ Noise ceiling estimates available

**Unique Features**:
- **Dense per-subject sampling**: ~65,000 TRs/subject vs ~500-2000 in typical studies
- **Comprehensive object coverage**: 720 categories (BEACON 최대)
- **Multi-modal companion**: THINGS-MEG (4 subjects, 22,448 images)
- **Behavioral ground-truth**: 4.7M similarity judgments (THINGS-behavior)

**BEACON Tasks**:
- BM-OBJECT-720 ⭐ (720-way object classification)
- BM-ANIMACY ✅ (animate vs inanimate)
- BM-SIZE ✅ (real-world size regression)
- BM-RSA-SIMILARITY ⭐ (neural-behavioral RDM correlation)

**⚠️ Notes**:
- N=3이므로 BM-SEX, BM-AGE 부적합
- 이미 전처리 완료 → fMRIPrep 재실행 불필요
- THINGS-behavior 데이터 별도 다운로드 필요 (https://things-initiative.org/)

**Comprehensive Report**: `docs/datasets/things-fmri/things-fmri-ds004192-comprehensive-report.md`

---

### BOLD Moments (ds005165)

| Item | Value |
|------|-------|
| **Description** | 3초 짧은 동영상에 대한 시각 이벤트 처리 fMRI - 행동 인식 벤치마크 |
| **OpenNeuro ID** | [ds005165](https://openneuro.org/datasets/ds005165) |
| **N** | 10 subjects |
| **Age** | (확인 필요) |
| **Paradigm** | Passive viewing of short videos |
| **Stimuli** | 1,102 unique 3-second videos |
| **Video Sources** | Moments in Time, Multi-Moments in Time, Memento10k |
| **Duration** | ~55min total video content |
| **TR** | (확인 필요) |
| **Scanner** | 3T |
| **Domains** | Vision |
| **Functions** | Short event processing, Action recognition (339 categories), Memorability |
| **Status** | 📦 Raw (✅ 완료 896G, fMRIPrep 필요) |
| **Path** | `/storage/connectome/kimbo/ds005165/` |

**Key Papers**:
- [Lahner et al. (2024) *Nat Commun*](https://doi.org/10.1038/s41467-024-50310-3) — Dataset paper

**Annotations**:
- **Word-level descriptions**: Action verbs, nouns (행동 분류, 객체 인식)
- **Sentence-level descriptions**: Natural language sentences (이벤트 이해)
- **Memorability scores**: Memento10k 기반 기억 가능성 점수 (0-1)
- **Action categories**: 339 Moments in Time action categories

**DNN Features**:
- **TSM ResNet50**: Temporal Shift Module + ResNet50
- Training: Moments in Time dataset
- Video-level feature embeddings 제공

**Unique Features**:
- **3초 동영상**: BEACON 내 유일한 짧은 비디오 자극 (images vs long movies)
- **339 action categories**: BEACON 내 최다 행동 카테고리
- **Memorability scores**: BEACON 내 유일한 기억 가능성 점수
- **Word + Sentence descriptions**: 다중 레벨 의미 기술
- **TSM ResNet50 features**: 비디오 DNN 모델 연결

**Research Findings** (원 논문):
- 피질 영역과 비디오 DNN 층 사이의 계층적 일치 확인
- 기억 가능성 점수가 두정엽 피질까지 확장

**BEACON Tasks (제안)**:
- **BM-ACTION-339 ⭐** (339-way action classification from brain activity)
- **BM-MEMORABILITY ⭐** (Memorability score prediction)
- **BM-VIDEO-DNN-ENCODING ⭐** (TSM features → Brain prediction)
- **BM-VIDEO-SENTENCE ⭐** (Sentence-level semantic prediction)
- BM-VIDEO-WORD (Word-level semantic prediction)

**⚠️ Notes**:
- N=10으로 BM-SEX, BM-AGE **부적합** (Action/Event 분석 최적화)
- fMRIPrep 필요 (10 subjects)
- 촬영 파라미터 확인 필요 (TR, voxel size)
- GitHub starter code 제공: https://github.com/blahner/BOLDMomentsDataset

**Comprehensive Report**: `docs/datasets/bold-moments/bold-moments-ds005165-comprehensive-report.md`

---

## Social Domain

### Game of Thrones (ds004848)

| Item | Value |
|------|-------|
| **Description** | Naturalistic viewing in developmental prosopagnosia with familiarity condition |
| **N** | 73 (Control: 45, DP: 28) |
| **Group** | Control 45명 (61.6%), DP (Developmental Prosopagnosia) 28명 (38.4%) |
| **Familiarity** | Familiar 36명 (49.3%), Unfamiliar 37명 (50.7%) |
| **Age** | Unknown (확인 필요) |
| **Sex** | Unknown (확인 필요) |
| **Paradigm** | TV show watching + Category localiser |
| **Stimuli** | Game of Thrones TV series clips (50-117초 clips, ~12분 58초 total) |
| **Duration** | ~12분 58초 (GoT movie) + ~3분 (localiser) |
| **TR** | 2.0s |
| **TE** | 30ms |
| **Voxel Size** | 3mm isotropic |
| **Multiband** | Factor 2 |
| **Scanner** | 3T Siemens Prisma, 64-channel Head/Neck |
| **Domains** | Social > Vision |
| **Functions** | Face perception, Person recognition, Familiarity effect, Prosopagnosia |
| **Status** | 📦 Raw (fMRIPrep 필요, 거의 완료 20G, 1개 파일 남음) |
| **Path** | `/storage/connectome/kimbo/ds004848/` |

**Key Papers**:
- [Noad et al. (2024) *Cereb Cortex*](https://doi.org/10.1093/cercor/bhae435) — Familiarity enhances functional connectivity (핵심 발견)

**Annotations**:
- `behavioural_measures.tsv`: **PI20** (Prosopagnosia Index, 28명 DP group만), **CFMT** (Cambridge Face Memory Test, 53명), **Game of Thrones Quiz** (73명, Overall/Face/Scene/Narrative 점수)
- `participants.tsv`: Group (Control/DP), Familiarity (Familiar/Unfamiliar)
- `sub-*_task-localiser_events.tsv`: Localiser trial onsets (face/scene/scrambled, ROI 정의용)

**Unique Features**:
- **Patient Population**: BEACON 내 유일한 안면인식장애 그룹 (Developmental Prosopagnosia, 28명)
- **Group Comparison**: Control vs DP 비교 연구 가능 (45 vs 28)
- **Familiarity Condition**: Familiar vs Unfamiliar (36 vs 37, 거의 완벽한 균형, BEACON 내 드뭄)
- **Quiz-based Familiarity**: 객관적 familiarity 측정 (self-report 아님)
  - Face Questions: 캐릭터 얼굴 인식
  - Scene Questions: 장면/장소 인식
  - Narrative Questions: 서사적 지식
- **Localiser Included**: Face/Scene localiser 포함 (ROI 정의 가능, BEACON 내 드뭄)
- **Behavioral Measures**: PI20, CFMT, GoT Quiz (종합 행동 측정)
- **Fieldmaps**: Magnitude + Phase difference 제공 (정확한 SDC 가능)

**BEACON Tasks (제안)**:
- **BM-GROUP ⭐** (Control vs DP classification, BEACON 내 unique)
- **BM-FAMILIARITY ⭐** (Familiar vs Unfamiliar classification, BEACON 내 드뭄)
- **BM-GROUP×FAMILIARITY ⭐** (4-way interaction, 고유 가치)
- BM-QUIZ-FACE (Face quiz score regression, N=73)
- BM-QUIZ-SCENE (Scene quiz score regression, N=73)
- BM-QUIZ-NARRATIVE (Narrative quiz score regression, N=73)
- BM-CFMT (CFMT score regression, N=53)
- BM-PI20 (PI20 score regression, N=28, DP group only)
- BM-FACE-SELECTIVE (Face-selective ROI activation, localiser 활용)

**⚠️ Notes**:
- Age, Sex 정보 없음 (participants.tsv에 없음, 확인 필요)
- sub-DP15는 localiser와 fieldmaps 없음 (시간 제약) → Localiser ROI, SDC 제한적
- PI20: DP group만 측정 (28명, Control group는 missing)
- CFMT: 53명만 측정 (28 DP + 25 Control, 20명 missing)
- GoT Quiz: 모두 측정 (73명, 완전한 데이터)
- Movie clip onset timestamps 확인 필요 (annotation 파일)
- Game of Thrones 영상 파일은 저작권 문제로 공개되지 않음 (annotation만 제공)

**Comprehensive Report**: `/scratch/connectome/kimbo/beacon-benchmark/docs/datasets/game-of-thrones/game-of-thrones-ds004848-comprehensive-report.md`

---

## Preprocessing Notes

### fMRIPrep Standard Settings

```bash
singularity run fmriprep-23.2.1.sif \
    /data /out participant \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --fs-no-reconall \
    --nprocs 8 --mem-mb 30000
```

### Dataset-specific Notes

| Dataset | SDC | Notes |
|---------|-----|-------|
| Le Petit Prince | N/A | Already preprocessed |
| Narratives | N/A | Already preprocessed |
| Sherlock | `--ignore fieldmaps` | No PhaseEncodingDirection |
| Mr. Bean | `--use-syn-sdc` | PhaseEncodingDirection available |
| SONG | `--use-syn-sdc` | PhaseEncodingDirection available |
| LPP Multi-talker 7T | N/A | Already preprocessed (fMRIPrep 20.2.0, 7T 최적화) |
| UT Austin NL | `--use-syn-sdc` | UTS09 제외 (JSON 누락), 8/9 subjects |
| Grand Budapest Hotel | Dual-echo GRE | Fieldmaps 사용, 25/25 subjects |
| GBU Temporal Learning | `--use-syn-sdc` | Fieldmaps available, discard first 3 volumes |
| Public Speaking | `--use-syn-sdc` | PhaseEncodingDirection 있음 (A>>P), 31 subjects, 2명 run-2 누락 |

---

## Changelog

- **2026-01-10**: 5개 데이터셋 종합 보고서 작성 및 DATASETS.md 대규모 업데이트:
  - **Emo-FiLM (ds004892)**: 30 fMRI + 44 raters, 50-item CPM emotion annotation, Physio (HR, Resp, EDA), 14 short films
  - **REELMO**: 161 behavioral + 20 fMRI, 1,060h 20D emotion annotation, "Jojo Rabbit", Personality (Big Five), DNN features
  - **HCP 7T Movie**: 184 subjects, 7T 1.6mm ultra-high resolution, HCP Behavioral (PMAT24, NEO-FFI), HCP Pipeline 전처리 완료
  - **NSD**: 8 subjects × ~30-40h, 73,000 COCO images, GLMsingle betas, Image reconstruction benchmark
  - **BOLD Moments (ds005165)**: 10 subjects, 1,102 3-second videos, 339 action categories, Memorability scores, TSM features
- **2026-01-10**: THINGS-fMRI (ds004192) ✅ Ready - 종합 보고서 작성 완료, ID 수정 (ds006192→ds004192), 3명 피험자, 720 object categories, 8,740 images, fMRIPrep 20.2.0 + GLMsingle derivatives (OpenNeuro 포함), BM-OBJECT-720/BM-ANIMACY/BM-SIZE/BM-RSA-SIMILARITY task 제안
- **2026-01-10**: ParanoiaStory (ds001338) ✅ Ready - fMRIPrep 23.2.1 완료 (22/22, ~38분/subject), 종합 보고서 작성 완료, 11F:11M 완벽 균형, GPTS-A paranoia score, BM-PARANOIA task 제안
- **2026-01-10**: Public Speaking (ds005920) 🔄 fMRIPrep 시작 - 31명, 1.0s TR, High/Low speech effectiveness, 종합 보고서 작성 완료
- **2026-01-10**: Grand Budapest Hotel (ds003017) ✅ Ready - fMRIPrep 23.2.1 완료 (25/25, ~1.3h/subject)
- **2026-01-10**: GBU Temporal Learning (ds001545) ✅ Ready - fMRIPrep 23.2.1 완료 (30/30, ~0.6h/subject)
- **2026-01-10**: UT Austin NL (ds003020) fMRIPrep 23.2.1 완료 (8/9, UTS09 제외 - JSON sidecar 누락)
- **2026-01-07**: GBU Temporal Learning (ds001545) 추가 - 30명, 1.5s TR, Intact/Scrambled 조건, BM-TEMPORAL-CONDITION task
- **2026-01-07**: Grand Budapest Hotel (ds003017) 상세 정보 업데이트 - 종합 보고서 작성 완료 (25명, 1.0s TR, 사회적 영화)
- **2026-01-09**: Mr. Bean fMRIPrep 최종 결과 - 53/65 성공 (81.5%), 12명 실패 피험자 목록 추가
- **2026-01-07**: Master table에 Domains/Functions 컬럼 복원 (Dataset 다음 순서로 배치)
- **2026-01-06**: Forrest Gump 7T (ds000113) **⏸️ Blocked** - Partial brain coverage (2014년 7T 한계, 36 slices only)
- **2026-01-06**: UT Austin NL (ds003020) Ready 상태 업데이트 - 종합 보고서 작성 완료 (9명, 84 stories, ~6-9.5h/subject)
- **2026-01-06**: Forrest Gump 7T (ds000113) 상세 정보 업데이트 - 종합 보고서 작성 완료
- **2026-01-06**: LPP Multi-talker 7T (ds005345) Ready 상태 업데이트 - fMRIPrep 20.2.0 전처리 완료
- **2026-01-06**: 새 구조로 재작성 (다대다 Domain-Function 매핑), Language 도메인 상세 추가
- **2026-01-05**: SONG HRF convolution 검증 완료
- **2026-01-03**: Mr. Bean 12명 손상 확인
- **2026-01-02**: SONG 전처리 완료
