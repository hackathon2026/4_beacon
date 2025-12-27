# BEACON Datasets

Curated datasets for brain foundation model benchmarking.

> **Last Updated**: 2025-12-26
> **Status Check**: 실제 파일 시스템 확인 기반 정보

---

## 데이터셋 현황 요약

### 전처리된 데이터 (Derivatives 존재)

| Dataset | OpenNeuro ID | Storage Path | Preprocessing | Subjects | Status |
|---------|--------------|--------------|---------------|----------|--------|
| **Le Petit Prince** | ds003643 | `/storage/connectome/kimbo/ds003643` | fMRIPrep (MNIColin27) | 112 (CN:35, EN:49, FR:28) | **사용 중** |
| **Naturalistic DB** | ds002837 | `/storage/connectome/kimbo/ds002837` | AFNI (blur, censor, ICA) | 14 (derivatives) | 미구현 |
| **LPP Multi-talker** | ds005345 | `/storage/connectome/kimbo/ds005345` | fMRIPrep | 19 (derivatives) | 미구현 |
| **Sherlock** | ds001132 | `/storage/bigdata/Sherlock` | Raw BOLD only | 16 | 미구현 |

### Raw 데이터만 있는 데이터셋 (전처리 필요)

| Dataset | OpenNeuro ID | Storage Path | Subjects | 비고 |
|---------|--------------|--------------|----------|------|
| **Narratives** | ds002345 | `/storage/connectome/kimbo/ds002345` | 345 | 전처리 필요 |
| **Grand Budapest Hotel** | ds003017 | `/storage/connectome/kimbo/ds003017` | 25 | 전처리 필요 |
| **Huth Lab Language** | ds003020 | `/storage/connectome/kimbo/ds003020` | 9 | 전처리 필요 |
| **iEEG-fMRI Film** | ds003688 | `/storage/connectome/kimbo/ds003688` | 63 | iEEG+fMRI, 전처리 필요 |
| **FilmFestival** | ds004042 | `/storage/connectome/kimbo/ds004042` | 20 | 전처리 필요 |
| **SONG** | ds004592 | `/storage/connectome/kimbo/ds004592` | 27 | 행동 데이터 있음 (neuraldynamics) |
| **Hippocampal Subspaces** | ds005468 | `/storage/connectome/kimbo/ds005468` | 24 | 행동 데이터 있음 (Hippocampal-subspaces) |
| **Narrative Puzzle** | ds005215 | `/storage/connectome/kimbo/ds005215` | 65 | 행동 데이터 있음 (NarrativePuzzle) |
| **Public Speaking** | ds005920 | `/storage/connectome/kimbo/ds005920` | 31 | 전처리 필요 |
| **Stanford Emotional Narratives** | ds006111 | `/storage/connectome/kimbo/ds006111` | 100 | 전처리 필요 |

---

## Dataset Registry

| Dataset | Links | Modality | Stimuli | N | Preproc | BEACON Status |
|---------|-------|----------|---------|---|---------|---------------|
| **Le Petit Prince** (ds003643) | [Paper](https://doi.org/10.1038/s41597-022-01763-8) [Data](https://openneuro.org/datasets/ds003643) | 3T fMRI | Audio (CN/EN/FR) | 112 | **fMRIPrep** | **사용 중** |
| **Narratives** (ds002345) | [Paper](https://doi.org/10.1038/s41597-021-01033-3) [Data](https://openneuro.org/datasets/ds002345) | 3T fMRI | Audio (27 stories) | 345 | Raw only | 미구현 |
| **Sherlock** (ds001132) | [Paper](https://doi.org/10.1038/nn.4450) [Data](https://openneuro.org/datasets/ds001132) | 3T fMRI | Movie (Sherlock) | 16 | Raw only | 미구현 |
| **Naturalistic DB** (ds002837) | [Paper](https://doi.org/10.1038/s41597-020-00680-2) [Data](https://openneuro.org/datasets/ds002837) | 3T fMRI | Movie (500 Days of Summer) | 14 | **AFNI** | 미구현 |
| **LPP Multi-talker** (ds005345) | [Data](https://openneuro.org/datasets/ds005345) | 7T fMRI + EEG | Audio (French, Multi-talker) | 19 | **fMRIPrep** | 미구현 |
| **Grand Budapest Hotel** (ds003017) | [Paper](https://doi.org/10.1038/s41597-020-00735-4) [Data](https://openneuro.org/datasets/ds003017) | 3T fMRI | Movie | 25 | Raw only | 미구현 |
| **Huth Lab Language** (ds003020) | [Paper](https://doi.org/10.1038/s41597-023-02437-z) [Data](https://openneuro.org/datasets/ds003020) | 3T fMRI | Audio (natural language) | 9 | Raw only | 미구현 |
| **iEEG-fMRI Film** (ds003688) | [Paper](https://doi.org/10.1038/s41597-022-01173-0) [Data](https://openneuro.org/datasets/ds003688) | iEEG + fMRI | Audiovisual film | 63 | Raw only | 미구현 |
| **FilmFestival** (ds004042) | [Paper](https://doi.org/10.1038/s41467-022-32215-3) [Data](https://openneuro.org/datasets/ds004042) | 3T fMRI | Movie (short films) | 20 | Raw only | 미구현 |
| **SONG** (ds004592) | [Data](https://openneuro.org/datasets/ds004592) [GitHub](https://github.com/hyssong/neuraldynamics) | 3T fMRI | Movie/Attention | 27 | Raw only | 미구현 |
| **Hippocampal Subspaces** (ds005468) | [Data](https://openneuro.org/datasets/ds005468) [GitHub](https://github.com/somvid/Hippocampal-subspaces) | 3T fMRI | Movie (memory) | 24 | Raw only | 미구현 |
| **Narrative Puzzle** (ds005215) | [Data](https://openneuro.org/datasets/ds005215) [GitHub](https://github.com/jwparks/NarrativePuzzle) | 3T fMRI | Movie (scrambled) | 65 | Raw only | 미구현 |
| **Public Speaking** (ds005920) | [Data](https://openneuro.org/datasets/ds005920) | 3T fMRI | Audio (public speaking) | 31 | Raw only | 미구현 |
| **Stanford Emotional Narratives** (ds006111) | [Data](https://openneuro.org/datasets/ds006111) | 3T fMRI | Emotional narratives | 100 | Raw only | 미구현 |

---

## Dataset Details

### Le Petit Prince (ds003643) - **현재 사용 중**

**Full Name**: Le Petit Prince: A multilingual fMRI corpus using ecological stimuli

**Citation**:
> Li, J., Bhattasali, S., Zhang, S., Franzluebbers, B., Luh, W., Spreng, R. N., Brennen, J., Yang, Y., Pallier, C., & Hale, J. (2022). Le Petit Prince multilingual naturalistic fMRI corpus. Scientific Data, 9, 530.

**Storage Path**: `/storage/connectome/kimbo/ds003643`

**Preprocessing Status**:
- **fMRIPrep derivatives 존재** (`derivatives/sub-*/func/*_space-MNIColin27_desc-preproc_bold.nii.gz`)
- 112개 피험자 전처리 완료

**Subjects**: 112 (CN: 35, EN: 49, FR: 28)

**Key Annotations** (`annotation/` 폴더):
- Prosody features (f0, intensity) - 10ms resolution
- Word-level information (logfreq, surprisal)
- Language labels (CN/EN/FR)

**BEACON Status**: **사용 중** (LePetitPrinceDataset 구현 완료)

---

### Narratives (ds002345)

**Full Name**: Narratives: fMRI data for evaluating models of naturalistic language comprehension

**Citation**:
> Nastase, S. A., Liu, Y.-F., Hillman, H., et al. (2021). The "Narratives" fMRI dataset for evaluating models of naturalistic language comprehension. Scientific Data, 8, 250.

**Storage Path**: `/storage/connectome/kimbo/ds002345`

**Preprocessing Status**:
- **Derivatives 없음** - Raw 데이터만 존재
- fMRIPrep 전처리 필요

**Subjects**: 345

**Key Features**:
- 27 stories, ~4.6 hours audio
- Time-stamped transcripts (Gentle forced-alignment)
- GPT-2 surprisal, acoustic features

**BEACON Priority**: 높음 (Semantic timeseries task 필수)

---

### Sherlock (ds001132)

**Full Name**: Sherlock: A Naturalistic fMRI Dataset for Narrative Comprehension

**Citation**:
> Chen, J., Leong, Y. C., Honey, C. J., Yong, C. H., Norman, K. A., & Hasson, U. (2017). Shared memories reveal shared structure in neural activity across individuals. Nature Neuroscience, 20(1), 115-125.

**Storage Path**: `/storage/bigdata/Sherlock`

**Preprocessing Status**:
- **Raw BOLD 데이터 존재** (`sub-*/func/*_bold.nii.gz`)
- Derivatives 폴더는 거의 비어있음 (PCC ROI만 존재)
- **Task**: `sherlockPart1`, `sherlockPart2`, `freerecall`

**Subjects**: 16

**Key Annotations**:
- Event boundary annotations (Chen et al., 2017)
- Free recall transcripts
- Scene segmentation

**BEACON Priority**: 높음 (Event Task 필수 데이터셋)

---

### Naturalistic Neuroimaging Database (ds002837)

**Full Name**: Naturalistic Neuroimaging Database

**Citation**:
> Aliko, S., Huang, J., Gheorghiu, F., Meliss, S., & Skipper, J. I. (2020). A naturalistic neuroimaging database for understanding the brain using ecological stimuli. Scientific Data, 7(1), 347.

**Storage Path**: `/storage/connectome/kimbo/ds002837`

**Preprocessing Status**:
- **AFNI derivatives 존재** (`derivatives/sub-*/func/*_bold_blur*.nii.gz`)
- 14 subjects 전처리 완료
- Preprocessing: blur, censor, ICA variants 제공
- Task: `500daysofsummer`

**Subjects**: 14 (in derivatives)

---

### LPP Multi-talker (ds005345)

**Full Name**: Le Petit Prince (LPP) Multi-talker: Naturalistic 7T fMRI and EEG Dataset

**Citation**:
> Ma, Z., Wang, N., & Li, J. (2025). Le Petit Prince (LPP) Multi-talker: Naturalistic 7T fMRI and EEG Dataset. OpenNeuro. doi:10.18112/openneuro.ds005345.v1.0.1

**Storage Path**: `/storage/connectome/kimbo/ds005345`

**Preprocessing Status**:
- **fMRIPrep derivatives 존재** (`derivatives/sub-*/func/*_desc-preproc_bold.nii.gz`)
- **EEG derivatives도 존재**
- 19 subjects 전처리 완료

**Modality**: 7T fMRI + EEG

**Key Features**:
- Multi-talker speech separation paradigm
- High-resolution 7T imaging

---

### Grand Budapest Hotel (ds003017)

**Full Name**: An fMRI dataset in response to "The Grand Budapest Hotel", a socially-rich, naturalistic movie

**Citation**:
> Visconti di Oleggio Castello, M., Chauhan, V., Jiahui, G., & Gobbini, M. I. (2020). Sci Data 7, 383.

**Storage Path**: `/storage/connectome/kimbo/ds003017`

**Preprocessing Status**: Raw only (derivatives 없음)

**Subjects**: 25

---

### Huth Lab Language Dataset (ds003020)

**Full Name**: An fMRI dataset during a passive natural language listening task

**Citation**:
> LeBel, A., Wagner, L., Jain, S. et al. (2023). A natural language fMRI dataset for voxelwise encoding models. Sci Data 10, 555.

**Storage Path**: `/storage/connectome/kimbo/ds003020`

**Preprocessing Status**: Raw only (derivatives 없음)

**Subjects**: 9

**Key Features**:
- 20 hours of stories per subject
- Encoding model benchmark dataset

---

### iEEG-fMRI Film Dataset (ds003688)

**Full Name**: Open multimodal iEEG-fMRI dataset from naturalistic stimulation with a short audiovisual film

**Citation**:
> Berezutskaya, J., et al. (2022). Open multimodal iEEG-fMRI dataset from naturalistic stimulation with a short audiovisual film. Sci Data.

**Storage Path**: `/storage/connectome/kimbo/ds003688`

**Preprocessing Status**: Raw only (derivatives 없음)

**Subjects**: 63

**Modality**: iEEG + fMRI

---

### FilmFestival (ds004042)

**Full Name**: FilmFestival - Naturalistic movie watching and recall dataset

**Citation**:
> Lee, H. & Chen, J. (2022). Predicting memory from the network structure of naturalistic events. Nature Communications, 13, 4235.

**Storage Path**: `/storage/connectome/kimbo/ds004042`

**Preprocessing Status**: Raw only (derivatives 없음)

**Subjects**: 20

**Key Features**:
- Short cinematic films
- Narrated recall data

---

### SONG Dataset (ds004592)

**Storage Path**: `/storage/connectome/kimbo/ds004592`

**Preprocessing Status**: Raw only (derivatives 없음)

**Subjects**: 27

**Authors**: Hayoung Song, Won Mok Shim, Monica D. Rosenberg

---

### Public Speaking Dataset (ds005920)

**Full Name**: A naturalistic fMRI dataset in response to public speaking

**Storage Path**: `/storage/connectome/kimbo/ds005920`

**Preprocessing Status**: Raw only (derivatives 없음)

**Subjects**: 31

**Authors**: Bolong Wang, XuanXuan Zhang, Xiangzhen Kong

---

### Stanford Emotional Narratives (ds006111)

**Full Name**: Stanford Emotional Narratives fMRI Dataset

**Storage Path**: `/storage/connectome/kimbo/ds006111`

**Preprocessing Status**: Raw only (derivatives 없음)

**Subjects**: 100

**Authors**: Marianne C. Reddan, Desmond Ong, Tor D. Wager, Jamil Zaki

**Key Features**:
- Emotional narrative stimuli
- Large sample size

---

## BEACON 우선순위별 구현 계획

### Phase 1: 즉시 사용 가능

1. **Le Petit Prince** (ds003643) - **완료**
   - fMRIPrep derivatives 존재
   - 112 subjects
   - Prosody/Surprisal annotations

### Phase 2: 전처리 필요

2. **Narratives** (ds002345)
   - 345 subjects (가장 큰 샘플)
   - fMRIPrep 전처리 필요

3. **Sherlock** (ds001132)
   - Event boundary detection task
   - fMRIPrep 전처리 필요

### Phase 3: AFNI derivatives 활용

4. **Naturalistic DB** (ds002837)
   - 14 subjects
   - AFNI derivatives 존재

5. **LPP Multi-talker** (ds005345)
   - 7T 고해상도
   - fMRIPrep derivatives 존재

---

## Notes

- **확인 날짜**: 2025-12-26
- **Sherlock**: `/storage/bigdata/Sherlock`에 위치 (kimbo 경로 아님)
- **ds002837**: derivatives에 14 subjects 존재 (원본보다 적을 수 있음)
- **ds005345**: 7T 데이터 → 전처리 파이프라인 특별 확인 필요

---

#beacon #datasets #preprocessing #status
