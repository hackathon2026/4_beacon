# Memory Domain

> Datasets focusing on memory encoding, retrieval, temporal sequencing, and hippocampal function.

---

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
