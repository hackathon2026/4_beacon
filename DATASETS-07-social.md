# Social Domain

> Datasets focusing on social cognition, face perception, and theory of mind.

---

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
| **Status** | ✅ Ready (fMRIPrep 23.2.1, 73/73 subjects, 138G derivatives) |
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
