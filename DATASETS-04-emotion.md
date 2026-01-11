# Emotion Domain

> Datasets focusing on emotional processing, affective states, and physiological responses.

---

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
| **Status** | ✅ Ready (preprocessing + mriqc + physioqc 완료) |
| **Path (brain_data)** | `/storage/bigdata/Emo-FilM/brain_data/` |
| **Path (annotations)** | `/storage/bigdata/Emo-FilM/annotations/` |
| **Size** | 729G (전체) |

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
- **데이터 구조**: `/storage/bigdata/Emo-FilM/` 아래에 `brain_data/`와 `annotations/` 분리
- **Derivatives**: `brain_data/derivatives/` 아래에 `preprocessing/`, `mriqc/`, `physioqc/` 완료
- Physio data 전처리는 `physioqc/` 완료, fMRI 전처리는 `preprocessing/` 완료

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
| **Status** | ⏸️ Blocked (T1w 없음 - fMRIPrep 전처리 불가) |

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
