# Engagement Domain

> Datasets focusing on attention, sustained engagement, and state dynamics.

---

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
- [Song, Finn & Rosenberg (2021) *PNAS*](https://doi.org/10.1073/pnas.2021905118) — Neural signatures of attentional engagement
- [Ke et al. (2025) *PLOS Comp Biol*](https://doi.org/10.1371/journal.pcbi.1012994) — Arousal prediction from dynamic FC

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
| **Status** | ✅ Ready (fMRIPrep 완료, 86/86) |
| **Path** | `/storage/connectome/kimbo/ds002837/derivatives/` |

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
| **Status** | ✅ Ready (fMRIPrep 23.2.1 완료, 31/31) |
| **Path** | `/storage/connectome/kimbo/ds005920/derivatives/` |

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
