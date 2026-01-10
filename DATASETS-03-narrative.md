# Narrative Domain

> Datasets focusing on narrative understanding, event segmentation, and story comprehension.

---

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
