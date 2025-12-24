# BEACON: Benchmark for Ecological Assessment of Cognitive/Neural function

> Brain Foundation Model 평가를 위한 표준 벤치마크
> 시작일: 2024-12-10 | **Phase 1 (Backbone)** | 목표: ICML 2026 (1/28)
> 패키지: `beacon` | PRD: [[04-Ideas/prd]]

---

## Summary (TL;DR / Key Idea)

A standardized benchmark for evaluating Brain Foundation Models on ecologically valid neural data, assessing model-task suitability across hierarchical neural function (perception → affect → narrative). BEACON covers three evaluation tracks:
1. **Naturalistic** (fMRI: movie, narrative)
2. **Model-based** (computational: RL, decision-making)
3. **Electrophysiology** (ECoG/EEG: temporal dynamics)

### Key Technology / Field

**Brain Foundation Models, Ecological Validity, fMRI, ECoG/EEG, Model-based Neuroscience, Naturalistic Paradigm, Neural Function, Temporal Dynamics, Multi-task Benchmark**

---

## 45일 로드맵 (12/15 ~ 1/28)

```
Phase 1 (12/15~31): Backbone 구축 - Dataset, Interface, Model Wrapping
Phase 2 (1/1~20):   1회독 실험 - Table 1, Figure 완성
Phase 3 (1/21~31):  논문화 - arXiv submission
```

**현재 위치**: Phase 1, Week 1 (12/15~21)

---

## Quick Links

| 폴더 | 용도 | 예시 |
|------|------|------|
| [[01-Daily/]] | 매일 작업 로그 | `2025-12-15.md` (이번 주 체크리스트) |
| [[02-Experiments/]] | 실험 결과 노트 | `exp-001-baseline.md` |
| [[03-Literature/]] | 논문 읽기 노트 | `narratives-paper.md` |
| [[04-Ideas/]] | 설계 문서 | `task-taxonomy.md` |
| [[05-Published/]] | GitHub 배포용 정리본 | |

---

## Project Status

| 항목 | 상태 | 비고 |
|------|------|------|
| 데이터셋 | **In Progress** | Narratives + 2nd dataset 선정 중 |
| Task 설계 | **In Progress** | Scalar + Timeseries 병렬 구현 |
| 모델 분석 | **In Progress** | Baselines → Foundation models |
| 파이프라인 | **Starting** | NBB Core 구조 설계 중 |

---

## Week 1 목표 (12/15~21)

> 상세: [[01-Daily/2025-12-15|이번 주 체크리스트]]

- [ ] **2개 이상 Dataset loader** 동작
- [ ] **Scalar + Timeseries task** 구현
- [ ] **2개 이상 Model wrapper** 완성
- [ ] End-to-end pipeline smoke test

---

## Task Suite (난이도순)

> 상세: [[04-Ideas/task-taxonomy]]

```
Level 1: Static     - Age, Sex, CBCL (파이프라인 검증)
Level 2: Run-level  - Story/Subject classification
Level 3: ROI-level  - Activation, Connectivity
Level 4: Temporal   - Surprisal, Semantic alignment (핵심!)
Level 5: Encoding   - Stimulus ↔ Voxel
Level 6: Event      - Peak detection, Segmentation
```

---

## 병렬화 전략 (4 Tracks)

```
Track A (Data)     : Narratives → 2nd dataset → 3rd
Track B (Task)     : Scalar → Timeseries → Event
Track C (Model)    : Baselines → SwiFT → Brain-JEPA → NeuroMamba
Track D (Writing)  : Intro → Related Work → Methods
```

> 각 Track은 독립적. 하나가 막혀도 다른 Track 진행 가능.

---

## Weekly Checkpoints

| 날짜 | 체크포인트 | Go/No-Go |
|------|-----------|----------|
| 12/21 | Dataset loader 동작 | No dataset = pivot |
| 12/28 | SwiFT wrapper 완성 | 안 되면 baselines only |
| 1/10 | Table 1 초안 | 없으면 scope 축소 |
| 1/20 | Figure 완성 | 없으면 submission 연기 |

---

## 핵심 컴포넌트

### Datasets (Multi-dataset 필수!)
- **Narratives** (Primary): Natural speech, 345 subjects, 27 stories
- **Sherlock** (Candidate): Movie watching, event segmentation
- **LeBel et al.** (Candidate): Voxelwise language encoding
- **HBN** (Stretch): Movie fMRI, emotion labels

### Models (Multi-model 필수!)
- **Tier 1**: Brain-JEPA, SwiFT, NeuroMamba
- **Tier 2**: Perceiver-IO (Universal decoder)
- **Tier 3**: Ridge, PCA+SVR, LSTM (Baselines)

### Tasks (Multi-task 필수!)
- **Scalar**: Story ID, Subject ID, Age, Sex
- **Timeseries**: Surprisal alignment, Semantic alignment
- **Event** (Stretch): Peak detection, Segmentation

---

## 워크플로우

### 문서 관리
```
Obsidian (여기)     ← 모든 작업 노트
    ↓ 정리되면
05-Published/       ← 배포용 정리본
    ↓ 복사
GitHub docs/        ← 공개
```

### 코드 관리
```
로컬 Mac            ← 코드 작성
    ↓ push
GitHub              ← 공개 코드
    ↓ pull
랩서버              ← 실험 실행
```

---

## Key Documents

- [[04-Ideas/task-taxonomy|Task Taxonomy]] - 난이도순 Task 구조
- [[04-Ideas/representation-landscape|Representation Landscape]] - 입력 표현 설계 (예정)
- [[03-Literature/narratives-paper|Narratives 논문 노트]] - (예정)

---

## References

- [GitHub Repo](https://github.com/Transconnectome/naturalistic-brain-benchmark)
- [OpenNeuro - Narratives](https://openneuro.org/datasets/ds002345)
- [Brain-JEPA](https://github.com/Eric-LRL/Brain-JEPA)
- [SwiFT](https://github.com/Transconnectome/SwiFT)

---

## Recent Notes

```dataview
TABLE file.mtime as "Modified"
FROM "Projects/naturalistic-brain-benchmark"
SORT file.mtime DESC
LIMIT 10
```

---

#beacon #index
