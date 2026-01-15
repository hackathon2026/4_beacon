# BEACON Datasets

Curated fMRI datasets for brain foundation model benchmarking.

> **Last Updated**: 2026-01-15

---

## Master Table

| Dataset | Modality | Rest | Domains | Functions | ID | N | TR | Scanner | Raw | Deriv | Clinical | Status |
|---------|----------|------|---------|-----------|-----|---|-----|---------|-----|-------|----------|--------|
| **Narratives** | Audio+Lang | ❌ | Language > Narrative | Semantic, Predictive coding, ISC | ds002345 | 345 | 1.5s | 3T Siemens | 1.1T | 962G | - | ✅ |
| **Le Petit Prince** | Audio+Lang | ❌ | Language | Semantic, Syntactic, Cross-lingual | ds003643 | 112 | 2.0s | 3T | 460G | 314G | - | ✅ |
| **Sherlock** | AV+Lang | ❌ | Narrative > Memory | Event segmentation, Episodic recall | ds001132 | 16 | 1.5s | 3T | 107G | 91G | - | ✅ |
| **Mr. Bean** | Visual | ❌ | Memory > Narrative | Temporal sequencing, Hippocampus | ds005215 | 53 | 1.0s | 3T | 192G | 145G | - | ✅ |
| **SONG** | AV+Lang | ✅ | Engagement > Emotion | Attention, State dynamics | ds004592 | 27 | 1.0s | 3T | 565G | ~500G | - | ✅ |
| **LPP Multi-talker 7T** | Audio+Lang | ❌ | Language > Attention | Cocktail party, Speech segregation | ds005345 | 26 | 1.0s | **7T** Siemens | 406G | 236G | - | ✅ |
| **UT Austin NL** | Audio+Lang | ❌ | Language | Semantic encoding/decoding | ds003020 | 8 | 2.0s | 3T Siemens | 735G | 123G | - | ✅ |
| Forrest Gump 7T | Audio+Lang | ❌ | Language > Narrative | Auditory cognition, Music | ds000113 | 20 | 2.0s | **7T** | 422G | - | - | ⏸️ |
| Love Playlist | AV+Lang | ❌ | Memory > Social | Memorability, Social novelty | ds005468 | 24 | 1.0s | 3T | 21G | - | - | ⏸️ |
| Stanford Emotional | AV+Lang | ❌ | Emotion > Social | Empathy, Intent/Inference | ds006111 | 100 | 2.0s | 3T | 25G | - | - | ⏸️ T1w 없음 |
| **Public Speaking** | AV+Lang | ❌ | Engagement > Language | Neural synchrony, Engagement | ds005920 | 31 | 1.0s | 3T Prisma | 300G | 241G | - | ✅ |
| Natural Dialogue | Audio+Lang | ❌ | Language > Social | Speech production, Temporal | ds004669 | ? | ? | 3T | 438G | - | - | 📦 |
| **NNDb** | AV+Lang | ✅ | Engagement > Vision | Passive viewing, NIH Toolbox | ds002837 | 86 | ? | 3T | 1.2T | 1.1T | - | ✅ |
| FilmFestival | AV+Lang | ❌ | Memory > Emotion | Recall, Arousal | ds004042 | ? | ? | 3T | 2M | - | - | 📦 |
| **Emo-FiLM** | AV+Lang | ✅ | Emotion | CPM 50-item, Physio | ds004892 | 30 | 1.3s | 3T | 729G | ✅ | - | ✅ |
| **REELMO** | AV+Lang | ❌ | Emotion | 20D Affect, Personality | - | 20 | (TBD) | 3T | 51G | - | - | 📦 |
| **Game of Thrones** | AV+Lang | ❌ | Social > Vision | Face perception, Person ID, Prosopagnosia | ds004848 | 73 | 2.0s | 3T Prisma | 20G | 138G | **DP 28/73 (38%)** | ✅ |
| ParanoiaStory | Audio+Lang | ✅ | Emotion > Social | Paranoia trait, Social interpretation, ISC | ds001338 | 22 | 1.0s | 3T Siemens | 101G | 78G | - | ✅ |
| **Grand Budapest Hotel** | AV+Lang | ❌ | Social > Narrative | Face processing, Event structure | ds003017 | 25 | 1.0s | 3T Prisma | 230G | 203G | - | ✅ |
| **GBU Temporal Learning** | AV+Lang | ❌ | Memory > Narrative | Temporal structure, Learning | ds001545 | 30 | 1.5s | 3T Prisma | 109G | 82G | - | ✅ |
| Pippi on the Run | AV+Lang | ❌ | Narrative > Language | Multimodal, Language mapping | ds003688 | 30 | 0.6s | 3T Philips | 16G | - | **Epilepsy 63/63** | 📦 |
| **HCP 7T Movie** | AV | ✅ | Vision > Cognition | Fluid Intelligence, Personality (HCP) | HCP | 184 | 1.0s | **7T** | (ConnectomeDB) | ✅ HCP Pipeline | - | 📦 |
| **NSD** | Visual | ❌ | Vision | Object/Scene, DNN-Brain | NSD | 8 | 1.6s | **7T** | (AWS) | ✅ GLMsingle | - | 📦 |
| **THINGS-fMRI** | Visual | ❌ | Vision | Object recognition, RSA | ds004192 | 3 | 1.5s | 3T Siemens | 146G | ✅ | - | ✅ |
| BOLD Moments | Visual | ❌ | Vision | Short event, Action | ds005165 | 10 | ? | 3T | 896G | - | - | 📦 |

**Status Legend**: ✅ Ready | 🔄 fMRIPrep 진행중 | ⏸️ Blocked | 📦 Raw/Need preprocessing

> 📋 **Annotation 상세 정보**: [DATASETS-ANNOTATION.md](./DATASETS-ANNOTATION.md) - 각 annotation의 출처(Individual vs External), 측정 방법, Reference 정리
>
> 🎯 **우선순위 평가**: [DATASETS-PRIORITY.md](./DATASETS-PRIORITY.md) - NeurIPS v1.0 추천 데이터셋, 평가 프레임워크, PRD 질문 커버리지

**Storage Notes**:
- **Raw**: 전체 BIDS 데이터셋 크기 (anat + func + auxiliary files)
- **Deriv (fMRI)**: fMRIPrep derivatives 중 func/ 폴더만 (preproc_bold.nii.gz)
- 총 **Ready** 용량: Raw ~5.6TB, Derivatives ~4.1TB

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
| **NNDb** | [Aliko 2020](https://doi.org/10.1038/s41597-020-00680-2) | 10 full-length films, Face annotation (AFNI 1D) | NIH Toolbox scores, demographics (age 18-58, sex 42F:44M) |
| FilmFestival | [Lee 2022](https://doi.org/10.1016/j.dib.2022.108788) | 10 short films (~5분 each) | **Recall transcript** (BEACON 내 유일), Recall/Arousal ratings |
| Grand Budapest Hotel | [Visconti di Oleggio Castello 2020](https://doi.org/10.1038/s41597-020-00735-4) | Movie onset/duration only (minimal) | Demographics (sex, age) |
| GBU Temporal Learning | [Aly 2018](https://doi.org/10.1162/jocn_a_01308) | Condition labels (Intact/Scrambled-Fixed/Scrambled-Random) | Demographics, repetition number |
| ParanoiaStory | [Finn 2018](https://doi.org/10.1038/s41467-018-04387-2) | Ambiguous social narrative (audio + text), 3 parts | GPTS-A paranoia trait score (16-40), demographics (sex, age) |
| Game of Thrones | [Noad 2024](https://doi.org/10.1093/cercor/bhae435) | Game of Thrones clips, Category localiser | PI20, CFMT, GoT Quiz, Group (Control/DP), Familiarity |
| Pippi on the Run | [Berezutskaya 2022](https://doi.org/10.1038/s41597-022-01173-0) | Speech/music alternating blocks | Language dominance, Demographics (age 5-55), Handedness |
| **REELMO** | [Sampaolo 2025](https://doi.org/10.1038/s41597-025-05159-6) | 60 full-length films + "Jojo Rabbit" (fMRI), DNN features | 1,060h 20D affective reports, Personality (Big Five), Empathy |
| **Emo-FiLM** | [Morgenroth 2025](https://doi.org/10.1038/s41597-025-04803-5) | 14 short films, Physio (HR, Resp, EDA) | 50-item CPM emotion annotation (44 raters) |
| **HCP 7T Movie** | [Van Essen 2013](https://doi.org/10.1016/j.neuroimage.2013.05.041) | CC + Hollywood clips (4 runs) | HCP Behavioral (PMAT24, NEO-FFI, NIH Toolbox) |
| **NSD** | [Allen 2022](https://doi.org/10.1038/s41593-021-00962-x) | 73,000 COCO images | Recognition (old/new), RT, Noise ceiling, ROI masks |
| **BOLD Moments** | [Lahner 2024](https://doi.org/10.1038/s41467-024-50310-3) | 1,102 3-second videos, TSM features | Word/sentence descriptions, Memorability, 339 action categories |
| **THINGS-fMRI** | [Hebart 2023](https://doi.org/10.7554/eLife.82580) | 8,740 images, 720 concepts, GLMsingle betas | Behavioral similarity (4.7M judgments) |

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
/storage/connectome/kimbo/ds001338/derivatives/    # ParanoiaStory (fMRIPrep 23.2.1)
/storage/connectome/kimbo/ds003017/derivatives/    # Grand Budapest Hotel (fMRIPrep 23.2.1)
/storage/connectome/kimbo/ds001545/derivatives/    # GBU Temporal Learning (fMRIPrep 23.2.1)
/storage/connectome/kimbo/ds005920/derivatives/    # Public Speaking (fMRIPrep 23.2.1)
/storage/connectome/kimbo/ds002837/derivatives/    # NNDb (fMRIPrep)
/storage/connectome/kimbo/ds004848/derivatives/    # Game of Thrones (fMRIPrep 23.2.1, Clinical: DP)
/storage/bigdata/Emo-FilM/brain_data/derivatives/  # Emo-FiLM (preprocessing + mriqc + physioqc 완료)

# Raw/Blocked
/storage/connectome/kimbo/ds000113/                # Forrest Gump 7T (⏸️ Partial brain coverage)
/storage/connectome/kimbo/ds004669/                # Natural Dialogue (📦 Raw)
/storage/connectome/kimbo/ds005468/                # Love Playlist (⏸️ annotation 미공개)
/storage/connectome/kimbo/ds004042/                # FilmFestival (📦 Raw)
/storage/connectome/kimbo/ds003688/                # Pippi on the Run (📦 Raw, Clinical: Epilepsy, PRESTO sequence)
/storage/connectome/kimbo/ds005165/                # BOLD Moments (📦 Raw, 896G)
/storage/connectome/kimbo/REELMO/                  # REELMO (📦 Raw, 51G)
```

---

## Domain Details

각 도메인별 상세 정보는 별도 파일에서 관리합니다.

| Domain | File | Datasets |
|--------|------|----------|
| **Language** | [DATASETS-01-language.md](DATASETS-01-language.md) | Narratives, Le Petit Prince, LPP Multi-talker 7T, Forrest Gump 7T, UT Austin NL, Public Speaking, Natural Dialogue |
| **Memory** | [DATASETS-02-memory.md](DATASETS-02-memory.md) | Mr. Bean, Love Playlist, FilmFestival |
| **Narrative** | [DATASETS-03-narrative.md](DATASETS-03-narrative.md) | Sherlock, Grand Budapest Hotel, GBU Temporal Learning, Pippi on the Run |
| **Emotion** | [DATASETS-04-emotion.md](DATASETS-04-emotion.md) | Emo-FiLM, REELMO, Stanford Emotional, ParanoiaStory |
| **Engagement** | [DATASETS-05-engagement.md](DATASETS-05-engagement.md) | SONG, NNDb, Public Speaking |
| **Vision** | [DATASETS-06-vision.md](DATASETS-06-vision.md) | HCP 7T Movie, NSD, THINGS-fMRI, BOLD Moments |
| **Social** | [DATASETS-07-social.md](DATASETS-07-social.md) | Game of Thrones |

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
| Public Speaking | `--use-syn-sdc` | PhaseEncodingDirection 있음 (A>>P), 31 subjects |
| ParanoiaStory | `--ignore fieldmaps` | No PhaseEncodingDirection, 22/22 subjects |
| Game of Thrones | Fieldmap-based | Magnitude + phasediff available, 73/73 subjects, **Clinical: DP** |
| Pippi on the Run | `--use-syn-sdc` | **⚠️ PRESTO sequence (TR=0.6s, 3D)**, fMRIPrep 호환성 확인 필요, **Clinical: Epilepsy** |
| Emo-FiLM | N/A | **이미 전처리 완료** (preprocessing + mriqc + physioqc), 30 subjects, annotations 44 raters |

---

## Clinical Sample Legend

BEACON 내 임상 샘플을 포함하는 데이터셋:

| Dataset | Condition | N (Clinical/Total) | Ratio | Notes |
|---------|-----------|-------------------|-------|-------|
| **Game of Thrones** | Developmental Prosopagnosia (DP) | 28/73 | 38% | Face-blind patients, Control group 포함 |
| **Pippi on the Run** | Epilepsy | 63/63 | 100% | 수술 전 언어 맵핑 목적, iEEG+fMRI multimodal |

**Note**: 대부분의 데이터셋은 Healthy Controls만 포함

---

## Changelog

- **2026-01-11**: Emo-FiLM (ds004892) ✅ Ready - `/storage/bigdata/Emo-FilM/`에 다운로드 완료, 전처리 완료 (preprocessing + mriqc + physioqc), 729G
- **2026-01-11**: Game of Thrones (ds004848) ✅ Ready - fMRIPrep 23.2.1 완료 (73/73, 138G), **Clinical Sample 칼럼 추가** (DP, Epilepsy)
- **2026-01-10**: Public Speaking (ds005920) ✅ Ready - fMRIPrep 23.2.1 완료 (31/31), NNDb (ds002837) ✅ Ready 추가 (86명)
- **2026-01-10**: 용량 정보 검증 및 수정 (du -sh 실측치 반영, 총 Ready: Raw 5.6TB, Deriv 4.1TB)
- **2026-01-10**: DATASETS.md 분할 - 7개 도메인별 파일로 분리
- **2026-01-10**: ParanoiaStory (ds001338) ✅ Ready - fMRIPrep 23.2.1 완료 (22/22)
- **2026-01-10**: Grand Budapest Hotel (ds003017) ✅ Ready - fMRIPrep 23.2.1 완료 (25/25, ~1.3h/subject)
- **2026-01-10**: GBU Temporal Learning (ds001545) ✅ Ready - fMRIPrep 23.2.1 완료 (30/30, ~0.6h/subject)
- **2026-01-10**: UT Austin NL (ds003020) fMRIPrep 23.2.1 완료 (8/9, UTS09 제외)
- **2026-01-10**: 5개 데이터셋 종합 보고서 작성 (Emo-FiLM, REELMO, HCP 7T Movie, NSD, BOLD Moments)
- **2026-01-10**: THINGS-fMRI (ds004192) ✅ Ready
- **2026-01-09**: Mr. Bean fMRIPrep 최종 결과 - 53/65 성공 (81.5%)
- **2026-01-07**: Master table에 Domains/Functions 컬럼 복원
- **2026-01-06**: Forrest Gump 7T (ds000113) ⏸️ Blocked - Partial brain coverage
- **2026-01-06**: LPP Multi-talker 7T (ds005345) ✅ Ready
- **2026-01-05**: SONG HRF convolution 검증 완료
- **2026-01-03**: Mr. Bean 12명 손상 확인
- **2026-01-02**: SONG 전처리 완료
