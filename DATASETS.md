# BEACON Datasets

Curated fMRI datasets for brain foundation model benchmarking.

> **Last Updated**: 2026-01-03

---

## 📊 Dashboard

| Status | Count | Subjects | Description |
|--------|-------|----------|-------------|
| ✅ Ready | 5 | 553 | Preprocessed, ready for benchmarking |
| ⏸️ Blocked | 2 | 124 | Issues to resolve |
| 📦 Raw | 6 | 172 | Need preprocessing |
| **Total** | **13** | **849** | |

---

## ✅ Ready to Use

| Dataset | ID | N | Stimuli | Duration | Key Tasks |
|---------|-----|-----|---------|----------|-----------|
| **Le Petit Prince** | ds003643 | 112 | Audio (CN/EN/FR) | 90 min | Surprisal, Prosody |
| **Narratives** | ds002345 | 345 | Audio (27 stories) | 4.6 hrs | Semantic, ISC |
| **Sherlock** | ds001132 | 16 | Movie (mystery) | 50 min | Arousal, Event |
| **Mr. Bean** | ds005215 | 53 | Movie (comedy) | 10 min | Content, Ordering |
| **SONG** | ds004592 | 27 | Movie + CPT | 100 min | Engagement, Attention |

### fMRI Acquisition Parameters

| Dataset | TR | Voxel Size | Matrix Size | MNI Space |
|---------|-----|------------|-------------|-----------|
| **Le Petit Prince** | 2.0s | 2×2×2 mm | 73×90×74 | MNIColin27 |
| **Narratives** | 1.5s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |
| **Sherlock** | 1.5s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |
| **Mr. Bean** | 1.0s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |
| **SONG** | 1.0s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |

### Storage Paths

```
/storage/connectome/kimbo/ds003643/derivatives/    # Le Petit Prince
/storage/connectome/kimbo/ds002345/derivatives/    # Narratives
/storage/connectome/kimbo/Sherlock/derivatives/    # Sherlock
/storage/connectome/kimbo/Mr_Bean/derivatives/     # Mr. Bean
/storage/connectome/kimbo/ds004592/derivatives/    # SONG
```

---

## ⏸️ Blocked

| Dataset | ID | N | Issue | Status |
|---------|-----|-----|-------|--------|
| **Stanford Emotional** | ds006111 | 100 | T1w 미다운로드 (git-annex) | 저자 문의 중 (2026-01-01) |
| **Love Playlist** | ds005468 | 24 | Annotation 미공개 | 저자 요청 필요 |

### Resolution Notes

**ds006111 (Stanford Emotional)**:
- OpenNeuro 댓글로 저자에게 T1w 파일 요청함
- 대안: `--skull-strip-template` 옵션으로 template-based 전처리 시도했으나 실패
- T1w 확보 시 100명 대규모 empathy task 가능

**ds005468 (Love Playlist)**:
- Raw fMRI는 다운로드 가능
- Event boundaries, memorability scores 등 annotation 미공개
- 연락처: Dasom Kwon (ektha1810@gmail.com)

---

## 📦 Raw Only

| Dataset | ID | N | Stimuli | Priority |
|---------|-----|-----|---------|----------|
| **Grand Budapest Hotel** | ds003017 | 25 | Movie | Medium |
| **Huth Lab Language** | ds003020 | 9 | Audio (20h/subj) | High |
| **iEEG-fMRI Film** | ds003688 | 63 | Audiovisual | Low |
| **FilmFestival** | ds004042 | 20 | Short films | Medium |
| **Public Speaking** | ds005920 | 31 | Audio | Low |
| **Naturalistic DB** | ds002837 | 14 | Movie (500 Days) | Low |

---

## 📖 Dataset Details

<details>
<summary><b>Le Petit Prince (ds003643)</b> — Multilingual audio story listening</summary>

### Overview
| Item | Value |
|------|-------|
| **Description** | Multilingual fMRI corpus during audiobook listening |
| **Stimuli** | "The Little Prince" audiobook in Chinese, English, French |
| **N** | 112 (CN: 35, EN: 49, FR: 28) |
| **Duration** | ~90 minutes per language |
| **TR** | 2.0s |
| **Scanner** | 3T |

### Citation
> Li, J., et al. (2022). Le Petit Prince multilingual naturalistic fMRI corpus. *Scientific Data*, 9, 530. [DOI](https://doi.org/10.1038/s41597-022-01763-8)

### Annotations
- Prosody features (f0, intensity) — 10ms resolution
- Word-level info (logfreq, surprisal)
- Phoneme/word timestamps (Gentle forced alignment)

### Possible BEACON Tasks
| Task | Type | Description |
|------|------|-------------|
| **BM-SURPRISAL** | Timeseries | Predict word surprisal from brain activity |
| **BM-PROSODY** | Timeseries | Predict prosodic features (pitch, intensity) |
| **BM-SEX** | Scalar | Sex classification |
| **BM-LANGUAGE** | Scalar | Language identification (CN/EN/FR) |

### Status
✅ **Ready** — fMRIPrep derivatives exist, `LePetitPrinceDataset` implemented

</details>

<details>
<summary><b>Narratives (ds002345)</b> — Largest naturalistic language fMRI</summary>

### Overview
| Item | Value |
|------|-------|
| **Description** | 27 diverse spoken stories for language comprehension research |
| **Stimuli** | Radio broadcasts, literary readings, live storytelling |
| **N** | 345 subjects, 891 scans |
| **Duration** | ~4.6 hours total (~43,000 words) |
| **TR** | 1.5s |
| **Scanner** | 3T Siemens (Skyra & Prisma) |

### Citation
> Nastase, S.A., et al. (2021). The "Narratives" fMRI dataset for evaluating models of naturalistic language comprehension. *Scientific Data*, 8, 250. [DOI](https://doi.org/10.1038/s41597-021-01033-3)

### Annotations
- Time-stamped transcripts (Gentle forced alignment)
- Word/phoneme boundaries
- Comprehension scores (subset)

### Possible BEACON Tasks
| Task | Type | Description |
|------|------|-------------|
| **BM-SEMANTIC** | Timeseries | Predict GPT-2 embeddings from brain |
| **BM-ISC** | Scalar | Predict inter-subject correlation |
| **BM-STORY** | Scalar | Story classification (27 classes) |
| **BM-COMPREHENSION** | Scalar | Comprehension score prediction |

### Status
✅ **Ready** — fMRIPrep w/o recon-all 완료 (2025-12-30)

</details>

<details>
<summary><b>Sherlock (ds001132)</b> — Movie watching & recall with emotion annotations</summary>

### Overview
| Item | Value |
|------|-------|
| **Description** | BBC Sherlock watching + free verbal recall |
| **Stimuli** | "A Study in Pink" (Season 1, Episode 1) |
| **N** | 16 |
| **Duration** | 50 min (Part 1: 25min, Part 2: 25min) |
| **TR** | 1.5s |
| **Scenes** | 50 manually segmented |

### Citation
> Chen, J., et al. (2017). Shared memories reveal shared structure in neural activity across individuals. *Nature Neuroscience*, 20(1), 115-125. [DOI](https://doi.org/10.1038/nn.4450)

### Annotations (from derivative studies)
- **Arousal ratings** — Ke et al. (2025), 120 raters, continuous
- **Engagement ratings** — Song et al. (2021), 17 raters
- **Event boundaries** — Baldassano et al. (2017), ~20 events
- **Scene-level emotion** — Chen et al. (2017), 4 raters

### Possible BEACON Tasks

| Task ID | Type | Target | Difficulty | Status |
|---------|------|--------|------------|--------|
| `BM-AROUSAL` ⭐ | Timeseries | Arousal (1-9) | Medium | ✅ Ready |
| `BM-EVENT-BOUNDARY` ⭐ | Event | Scene boundary | Easy | ✅ Ready |
| `BM-VALENCE` | Timeseries | Valence | Hard | ⚠️ Low predictability |
| `BM-SCENE` | Scalar | 50-class | Very Hard | ⚠️ N too small |
| `BM-RECALL` | Scalar | Recall quality | Hard | 📋 Planned |

**Primary Benchmarks**: `BM-AROUSAL`, `BM-EVENT-BOUNDARY`

### ⚠️ Sherlock-Specific Requirements

#### 1. NO DEMOGRAPHIC INFO
```
❌ participants.tsv 파일 없음
❌ BM-SEX, BM-AGE Task 불가능
```
- OpenNeuro 원본 데이터에 demographic 정보 미포함
- 피험자 성별/연령 정보 없음

#### 2. CROPPING REQUIRED
```
Part1: 973 TRs → 946 TRs (앞/뒤 crop)
Part2: 1061 TRs → 1030 TRs (앞/뒤 crop)
```
- 피험자별 recording 시작점 상이
- Scene timestamp와 정렬하려면 cropping 필수
- `SherlockDataset(apply_cropping=True)` 기본값

#### 3. EXTERNAL ANNOTATION
```
Arousal/Valence 데이터는 OpenNeuro에 없음!
GitHub: github.com/jinke828/AffectPrediction
```
- Ke et al. (2025) 연구에서 수집
- 120명 crowd-sourced raters
- 다운로드 후 `{data_dir}/annotation/emotion/`에 배치

### fMRI Structure

| Part | Task | TRs (cropped) | Scenes | Duration |
|------|------|---------------|--------|----------|
| Part1 | movie run-1 | 946 | 1-27 | ~24 min |
| Part2 | movie run-2 | 1030 | 28-50 | ~26 min |
| Recall | recall | Variable | - | Per-subject |

### Usage Example

```python
from beacon.datasets import SherlockDataset

# Load Part1 with cropping (default)
dataset = SherlockDataset(
    data_dir='/storage/connectome/kimbo/Sherlock',
    part='part1',
    apply_cropping=True  # Align with scene timestamps
)

# Get subject data (no age/sex available!)
fmri, metadata = dataset[0]
print(metadata['age'])  # None
print(metadata['sex'])  # None
print(fmri.shape)       # (946, 97, 115, 97)

# Load emotion annotation
arousal = dataset.load_annotation('arousal', part='part1')
```

### Status
✅ **Ready** — fMRIPrep w/o recon-all 완료 (2025-12-29), `SherlockDataset` 구현 완료

</details>

<details>
<summary><b>Mr. Bean (ds005215)</b> — Scrambled narrative memory study</summary>

### Overview
| Item | Value |
|------|-------|
| **Description** | Temporally scrambled movie for event sequencing study |
| **Stimuli** | Mr. Bean museum visit (non-verbal comedy) |
| **N** | 53 (65 total - 12 corrupted on OpenNeuro) |
| **Duration** | 10 min (610 TRs) |
| **TR** | 1.0s |
| **Events** | 46 sub-events, 17 scrambled segments |

### Citation
> Park, J., Song, H., & Shim, W.M. (2025). Hippocampal Systems for Event Encoding and Sequencing. *Communications Biology*. [DOI](https://doi.org/10.1038/s42003-025-08377-1)

### Annotations
- Event structure (46 sub-events with descriptions)
- BERT NSP values (narrative coherence)
- Content/Ordering behavioral scores

### Possible BEACON Tasks
| Task | Type | Description |
|------|------|-------------|
| **BM-CONTENT** | Scalar | Predict content memory score |
| **BM-ORDERING** | Scalar | Predict temporal ordering score |
| **BM-EVENT** | Event | Event boundary detection |
| **BM-COHERENCE** | Timeseries | Predict BERT NSP narrative coherence |

### Status
✅ **Ready** — fMRIPrep 완료 (53/65 subjects)

### Known Issues
**12 subjects with corrupted source data on OpenNeuro** (2026-01-03):
- Affected: `sub-BBN4K`, `sub-BG4CW`, `sub-EDOP8`, `sub-NZJZN`, `sub-PQ8JD`, `sub-RTFX9`, `sub-S3I4J`, `sub-TIJD1`, `sub-TPNCU`, `sub-TV7EF`, `sub-WF939`, `sub-WLC4O`
- Error: "Compressed file ended before the end-of-stream marker was reached"
- Cause: BOLD NIfTI files truncated at source (36-65 MB instead of ~250 MB)
- Action: OpenNeuro 저자에게 재업로드 요청 댓글 작성 (2026-01-03)

</details>

<details>
<summary><b>SONG (ds004592)</b> — Multi-context engagement & attention study</summary>

### Overview
| Item | Value |
|------|-------|
| **Description** | Sitcom, documentary, gradCPT, and rest states |
| **Stimuli** | Korean sitcom (2 eps), nature documentary, gradCPT (face/scene) |
| **N** | 27 (15F, 12M) |
| **Duration** | ~100 min total (7 runs/subject) |
| **TR** | 1.0s |
| **Age** | 18-30 (mean 23) |

### Citation
> Song, H., Shim, W.M., & Rosenberg, M.D. (2023). Large-scale neural dynamics in a shared low-dimensional state space reflect cognitive and attentional dynamics. *eLife*, 12, e85487. [DOI](https://doi.org/10.7554/eLife.85487)

### Runs (7 total)

| Run | Task | Duration | Content |
|-----|------|----------|---------|
| sitcomep1 | Movie | ~8 min | Korean sitcom episode 1 |
| sitcomep2 | Movie | ~8 min | Korean sitcom episode 2 |
| documentary | Movie | ~7 min | Nature documentary |
| gradCPTface | CPT | ~3 min | Gradual CPT with faces |
| gradCPTscene | CPT | ~3 min | Gradual CPT with scenes |
| rest1 | Rest | ~3 min | Resting state |
| rest2 | Rest | ~3 min | Resting state |

### Annotation Files

```
neuraldynamics/behavior/
├── sitcomep1_beh.mat      # engagement (raw + HRF convolved)
├── sitcomep2_beh.mat      # engagement (raw + HRF convolved)
├── documentary_beh.mat    # engagement (raw + HRF convolved)
├── gradCPTface_beh.mat    # RTV (raw + HRF convolved)
├── gradCPTscene_beh.mat   # RTV (raw + HRF convolved)
└── traitscores.csv        # WM K, overall engagement, demographics

neuraldynamics/fmri/
├── hmmoutput.mat          # HMM decoded states per TR
├── hmmmodel.mat           # HMM model parameters (K=4)
└── state1-4_raw.nii.gz    # State activation maps
```

### gradCPT (Gradual-onset Continuous Performance Task)

gradCPT는 **지속적 주의력(sustained attention)** 측정을 위한 인지 과제입니다.

| 항목 | 설명 |
|------|------|
| **과제** | 얼굴/장면 이미지가 점진적으로 전환되며, 특정 자극(여성 얼굴)에만 반응 억제 |
| **특징** | 급격한 자극 전환 없이 서서히 변화 → 내인성 주의력에 더 의존 |
| **측정값** | Response Time Variability (RTV) - 반응 시간의 변동성 |
| **해석** | RTV ↑ = 주의력 불안정, RTV ↓ = 안정적 주의 유지 |

**참고문헌**: [Esterman et al., 2013](https://pubmed.ncbi.nlm.nih.gov/23299180/), [Rosenberg et al., 2016](https://www.nature.com/articles/nn.4179)

### HRF Convolution 방법론 및 검증

SONG 데이터셋의 `*_conv` 변수는 **표준 SPM double-gamma HRF**로 convolution된 값입니다.

#### Convolution 과정
```
1. Raw behavioral signal (engagement 1-9, RTV)
2. Convolve with SPM canonical HRF (peak ~5s, undershoot ~16s)
3. Z-score normalization (per subject: mean=0, std=1)
4. Output length = Raw + ~10 TRs (HRF tail)
```

#### BEACON 재현성 검증

| Run | 재현 상관계수 (r) | 피험자 수 |
|-----|------------------|----------|
| sitcomep1 | 0.9650 ± 0.0222 | 27 |
| sitcomep2 | 0.9828 ± 0.0126 | 18 |
| documentary | 0.9792 ± 0.0114 | 27 |
| gradCPTface | 0.9593 ± 0.0090 | 26 |
| gradCPTscene | 0.9429 ± 0.0113 | 27 |
| **전체 평균** | **0.9647 ± 0.0201** | **125** |

**검증 방법**: BEACON의 `TimeseriesTask` SPM HRF 구현으로 raw → conv 재계산 후 비교

#### 결론 및 권장사항

✅ **SONG 제공 `*_conv` 데이터 사용 권장**

- 표준 SPM HRF와 r > 0.94 일치 (신뢰할 수 있음)
- 원 논문에서 검증된 방법 사용
- Per-subject z-scoring으로 스케일 정규화 완료

⚠️ **비교 실험 시 BEACON 자체 convolution 가능**
```python
# BEACON TimeseriesTask로 자체 HRF convolution 가능
task = TimeseriesTask(
    dataset=song_dataset,
    target='engagement',
    hrf_method='convolve',  # 'shift' 대신 convolution
    hrf_model='spm',        # SPM double-gamma
)
```

### BEACON Tasks (11 total)

#### Demographic Tasks (Scalar)

| Task ID | Name | Target | Difficulty | Metrics |
|---------|------|--------|------------|---------|
| `BM-SEX` | Sex Classification | Sex (F:15, M:12) | Easy | Accuracy, AUC, F1 |
| `BM-AGE` | Age Regression | Age (18-30) | Medium | MAE, Correlation |

**Input**: fMRI temporal mean | **Source**: `participants.tsv`

#### Affective Tasks

| Task ID | Name | Target | Type | Difficulty |
|---------|------|--------|------|------------|
| `BM-ENGAGE-TS` ⭐ | Engagement Prediction | Continuous (1-9) per TR | Timeseries | Hard |
| `BM-ENGAGE-TRAIT` | Trait Engagement | Overall (1-9) | Scalar | Medium |

**Source**: `*_beh.mat` (HRF convolved), `traitscores.csv`

#### Cognitive Tasks

| Task ID | Name | Target | Type | Difficulty |
|---------|------|--------|------|------------|
| `BM-RTV` | Attention (RTV) | 1/RTV per TR | Timeseries | Hard |
| `BM-WM` | Working Memory | WM K (1.5-4.4) | Scalar | Medium |

**Source**: `gradCPT*_beh.mat`, `traitscores.csv`

#### Neural Dynamics Tasks

| Task ID | Name | Target | Type | Difficulty |
|---------|------|--------|------|------------|
| `BM-STATE-TS` ⭐ | HMM State Decoding | State (1-4) per TR | Timeseries Classification | Hard |
| `BM-STATE-PROB` | State Probability | 4-dim prob vector | Timeseries Regression | Hard |

**HMM States**: State1=DMN(내적사고), State2=DAN(외부주의), State3=SM(주의산만), State4=Base(전환허브)

**Source**: `hmmoutput.mat`

#### Context Classification Tasks

| Task ID | Name | Target | Type | Difficulty |
|---------|------|--------|------|------------|
| `BM-CONTEXT-7` | 7-way Context | 7 classes | Scalar | Medium |
| `BM-CONTEXT-3` | 3-way Context | Movie/Task/Rest | Scalar | Easy |
| `BM-SITCOM-EP` | Episode Classification | Ep1 vs Ep2 | Scalar | Easy |

**Input**: Run별 fMRI mean | **Source**: Run label

### Preprocessing Requirements

| Task Type | fMRI Input | Foundation Model |
|-----------|------------|------------------|
| **Scalar** | Temporal mean | 그대로 사용 |
| **Timeseries** | Full sequence | `CrossAttentionDecoder` wrapper 필요 |

| Model | Preprocessor | Input Shape |
|-------|--------------|-------------|
| `pca_ridge` | Flatten | (N, voxels) |
| `brain_jepa` | `ROIExtractor` | (batch, 450, T) |
| `swift` | `VoxelResampler` | (batch, 96, 96, 96, T) |
| `neuromamba` | `VoxelResampler` | (batch, 96, 96, 96, T) |

### Status
✅ **Ready** — fMRIPrep w/o recon-all 완료 (2026-01-02, 27/27 success)

</details>

<details>
<summary><b>Stanford Emotional (ds006111)</b> — Empathic accuracy with Intent/Inference</summary>

### Overview
| Item | Value |
|------|-------|
| **Description** | Observers rate targets' emotions during autobiographical videos |
| **Stimuli** | 24 emotional narrative videos (AV/A/V conditions) |
| **N** | 100 |
| **Duration** | ~35 min (2 runs × 17 min) |
| **TR** | 2.0s |

### Citation
> Reddan, M.C., et al. (2025). Shared and distinct neural coding of empathic accuracy. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-025-59931-8)

### Annotations (via SEND/OSF)
- **Intent ratings** — Target's self-reported emotion
- **Inference ratings** — Observer's inferred emotion
- **Empathic accuracy** — Intent-Inference alignment

### Possible BEACON Tasks
| Task | Type | Description |
|------|------|-------------|
| **BM-INTENT** | Timeseries | Predict target's actual emotion |
| **BM-INFERENCE** | Timeseries | Predict observer's inferred emotion |
| **BM-EMPATHY** | Scalar | Classify high/low empathic accuracy |
| **BM-VALENCE** | Scalar | Positive/negative classification |
| **BM-MODALITY** | Scalar | AV/A/V modality classification |

### Status
⏸️ **Blocked** — T1w 파일 git-annex로 미다운로드, OpenNeuro 저자 문의 중

</details>

<details>
<summary><b>Love Playlist (ds005468)</b> — Korean web drama social memory study</summary>

### Overview
| Item | Value |
|------|-------|
| **Description** | Korean romance web drama watching + verbal recall |
| **Stimuli** | "Love Playlist" web drama (3 episodes) |
| **N** | 24 (6F, 18M) |
| **Duration** | ~43 min movie + variable recall |
| **TR** | 1.0s |
| **Language** | Korean |

### Citation
> Kwon, D., et al. (2025). Dissociable hippocampal subspaces for encoding and retrieval. *Nature Communications*. [DOI](https://doi.org/10.1038/s41467-025-55833-x)

### Annotations (not yet available)
- Event boundaries
- Co-occurrence novelty (character combinations)
- Valence novelty (relationship sentiment)
- Memorability scores

### Possible BEACON Tasks
| Task | Type | Description |
|------|------|-------------|
| **BM-MEMORY** | Scalar | Event memorability prediction |
| **BM-NOVELTY** | Timeseries | Social novelty prediction |
| **BM-EVENT** | Event | Event boundary detection |
| **BM-RECALL** | Timeseries | Recall-movie pattern similarity |

### Status
⏸️ **Blocked** — Annotation 미공개, 저자 연락 필요 (ektha1810@gmail.com)

</details>

<details>
<summary><b>Naturalistic DB (ds002837)</b> — AFNI-preprocessed movie data</summary>

### Overview
| Item | Value |
|------|-------|
| **Description** | Movie watching with AFNI preprocessing |
| **Stimuli** | "500 Days of Summer" |
| **N** | 14 (in derivatives) |
| **Preprocessing** | AFNI (blur, censor, ICA) |

### Citation
> Aliko, S., et al. (2020). A naturalistic neuroimaging database. *Scientific Data*, 7(1), 347.

### Status
📦 **Raw** — AFNI derivatives exist but not fMRIPrep; 미구현

</details>

---

## Preprocessing Notes

### fMRIPrep Standard Settings

```bash
singularity run fmriprep-23.2.1.sif \
    /data /out participant \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \           # If PhaseEncodingDirection available
    --fs-no-reconall \        # Skip FreeSurfer for speed
    --nprocs 8 \
    --mem-mb 30000
```

### Dataset-specific Notes

| Dataset | SDC | Notes |
|---------|-----|-------|
| Le Petit Prince | N/A | Already preprocessed |
| Narratives | N/A | Already preprocessed |
| Sherlock | `--ignore fieldmaps` | No PhaseEncodingDirection |
| Mr. Bean | `--use-syn-sdc` | PhaseEncodingDirection available |
| SONG | `--use-syn-sdc` | PhaseEncodingDirection available |

---

## Quick Reference

### By Task Type

| Task Type | Datasets |
|-----------|----------|
| **Scalar (Demographic)** | Le Petit Prince, Narratives, SONG, Mr. Bean (⚠️ Sherlock 제외 - 정보 없음) |
| **Scalar (Classification)** | Sherlock (Scene), SONG (Context), Stanford (Valence) |
| **Timeseries (Affective)** | **Sherlock (Arousal)** ⭐, SONG (Engagement), Stanford (Intent) |
| **Timeseries (Semantic)** | Le Petit Prince (Surprisal), Narratives (Embedding) |
| **Timeseries (Memory)** | Mr. Bean (Content), Love Playlist (Memorability) |
| **Event (Narrative)** | **Sherlock (Boundary)** ⭐, Mr. Bean, Love Playlist |

### Dataset-Specific Caveats

| Dataset | Caveat | Impact |
|---------|--------|--------|
| **Sherlock** | No participants.tsv | ❌ Sex/Age tasks unavailable |
| **Sherlock** | Cropping required | Scene timestamp alignment |
| **Sherlock** | External annotation | Arousal/Valence from GitHub |
| **Mr. Bean** | 12 subjects corrupted | 53/65 usable |
| **Stanford** | T1w unavailable | Blocked |

### By Language

| Language | Datasets |
|----------|----------|
| **English** | Narratives, Sherlock, Stanford Emotional |
| **Multilingual** | Le Petit Prince (CN/EN/FR) |
| **Korean** | SONG, Love Playlist |
| **Non-verbal** | Mr. Bean |

---

## Changelog

- **2026-01-05**: SONG HRF convolution 검증 완료 (r=0.9647), gradCPT 설명 추가
- **2026-01-05**: Sherlock `SherlockDataset` 클래스 구현, 특이사항 문서화 (Demographic 없음, Cropping 필수, 외부 Annotation)
- **2026-01-03**: Mr. Bean 12명 원본 데이터 손상 확인, OpenNeuro 저자 문의 (53/65 사용 가능)
- **2026-01-02**: SONG 전처리 완료 (27/27 subjects), QC 파이프라인 구축
- **2026-01-01**: ds006111 저자 문의, SONG 전처리 시작
- **2025-12-30**: Narratives, Mr. Bean 전처리 완료
- **2025-12-29**: Sherlock 전처리 완료
