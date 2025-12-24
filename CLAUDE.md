# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**BEACON** (Benchmark for Ecological Assessment of Cognitive/Neural function) - A standardized benchmark for evaluating Brain Foundation Models on ecologically valid neural data.

**Package**: `beacon` (pip install beacon-benchmark)
**Current Phase**: 1 (Backbone) - Dataset loaders, Task implementations, Model wrappers
**Start Date**: 2024-12-10
**Target**: ICML 2026 (Deadline: 2026-01-28), arXiv by 2025-01-31
**PRD**: `04-Ideas/prd.md`

### Core Research Question
How well do brain foundation models capture temporal dynamics in naturalistic stimuli (speech, movies)?

### Key Differentiator
- **2-axis Task Taxonomy** (Output Type × Target Complexity)
- **Multi-dataset benchmark** (5 datasets covering different cognitive levels)
- **Sparsity-aware metrics** for zero-inflated neural data

---

## 45-Day Roadmap (12/15 ~ 1/31)

```
Phase 1 (12/15~31): Backbone 구축
├── Dataset loaders (2개+)
├── Task implementations (Scalar + Timeseries)
├── Model wrappers (Baselines + 1 Foundation)
└── End-to-end pipeline

Phase 2 (1/1~20): 1회독 실험
├── All dataset × All task × All model
├── Table 1 완성
└── Gap analysis

Phase 3 (1/21~28): 논문화 → arXiv submission
```

---

## Project Structure (Obsidian Vault)

| Folder | Purpose | Example |
|--------|---------|---------|
| `00-Index.md` | Project status & quick links | Current priorities, 45-day roadmap |
| `01-Daily/` | Work logs | `2025-12-15.md` (weekly checklist) |
| `02-Experiments/` | Experiment results & notes | (future) |
| `03-Literature/` | Paper reading notes | `narratives-paper.md` |
| `04-Ideas/` | Design documents | `task-taxonomy.md`, `icml-plan.md`, `dataset-mapping.md` |
| `05-Published/` | GitHub-ready documentation | (future) |

---

## Key Documents

### Must Read First
1. **`04-Ideas/prd.md`** - Product Requirements Document (vision, users, features, scenarios)
2. **`00-Index.md`** - Project status, 45-day roadmap, 4-track parallelization strategy
3. **`04-Ideas/icml-plan.md`** - ICML 2026 full plan, scope, weekly checkpoints
4. **`04-Ideas/task-taxonomy.md`** - 2-axis task system (Output Type × Target Complexity)
5. **`04-Ideas/dataset-mapping.md`** - 30+ datasets surveyed, ICML 5-dataset selection
6. **`04-Ideas/platform-mvp-5day-plan.md`** - 5-day MVP implementation plan

### Task Taxonomy (2-Axis System)

**Axis 1: Output Type** (difficulty)
```
Scalar → Timeseries → Event
(easy)    (medium)     (hard)
```

**Axis 2: Target Complexity** (cognitive level)
```
Demographic → Perceptual → Semantic → Affective → Narrative
(trait)        (low)        (mid)      (high)      (highest)
```

**Core Tasks**:
| Task | Output | Target | Dataset |
|------|--------|--------|---------|
| Age/Sex | Scalar | Demographic | All |
| Story ID | Scalar | Semantic | Narratives |
| Surprisal | Timeseries | Semantic | Narratives |
| Emotion tracking | Timeseries | Affective | Emo-FiLM, Sherlock |
| Event boundary | Event | Narrative | Sherlock |

---

## Datasets (ICML 5-Dataset Plan)

> 상세: `04-Ideas/dataset-mapping.md`

| # | Dataset | Modality | Core Task | Target Complexity | Status |
|---|---------|----------|-----------|-------------------|--------|
| 1 | **Narratives** | Audio | Surprisal, Semantic alignment | Semantic | Ready |
| 2 | **Sherlock** | Movie | Emotion rating, Event boundary | Affective + Narrative | 조사 중 |
| 3 | **Emo-FiLM** | Movie | Emotion tracking (self) | Affective | 조사 중 |
| 4 | **심원목 교수님** | Movie | Recall, Narrative | Narrative | 협업 필요 |
| 5 | **TBD** | - | Social emotion? | - | 면담 후 결정 |

### Primary: Narratives (OpenNeuro ds002345)
- 345 subjects, 27 stories, ~4.6 hours audio
- **Key feature**: Time-stamped transcripts (Gentle forced-alignment)
- TR: 1.5s
- Preprocessed: fMRIPrep 20.0.5 + AFNI confound regression

**Data variants:**
- `afni-smooth/` - 6mm smoothed (use for temporal alignment, ISC)
- `afni-nosmooth/` - Non-smoothed (use for MVPA, fine patterns)

### Clinical Utility (Separate Section)
- Feng et al. (2025) - Depression naturalistic fMRI

---

## Models to Benchmark

| Tier | Models | Role |
|------|--------|------|
| Tier 1 | Brain-JEPA, SwiFT, NeuroMamba | Foundation models (평가 대상) |
| Tier 2 | Perceiver-IO | Universal decoder |
| Tier 3 | Ridge, PCA+SVR, LSTM | Baselines |

### Hypothesis: Model × Task Fit

| Task Type | Favored Model | Reason |
|-----------|--------------|--------|
| Scalar | Ridge, PCA+SVR | Global pooling |
| Timeseries | LSTM, Transformer | Sequential modeling |
| Event (sparse) | Brain-JEPA?, SwiFT? | Attention mechanism |

---

## Critical Technical Notes

### Temporal Alignment (Level 4 Tasks)
```python
# Convert Gentle timestamps to fMRI TRs
word_time_scan = word_time_audio + stimulus_onset  # from events.tsv
TR_index = floor(word_time_scan / TR)

# HRF delay: ~4 TRs (~6s) for peak response
fmri_response = fmri_data[TR_index + 4]
```

### ISC as Noise Ceiling
```python
# Normalized performance for cross-dataset comparison
normalized_perf = model_correlation / dataset_isc
# Narratives EAC ISC ≈ 0.55 (left), 0.49 (right)
```

### Sparsity-Aware Metrics (from Emotion-Decoding project)
- **Non-zero MSE**: Performance on events only
- **Peak F1**: Temporal precision (tolerance-based)
- **Variance ratio**: Detect flat predictions

---

## Workflow

### 4-Track Parallelization Strategy

```
Track A (Data)     : Narratives → 2nd dataset → 3rd
Track B (Task)     : Scalar → Timeseries → Event
Track C (Model)    : Baselines → SwiFT → Brain-JEPA → NeuroMamba
Track D (Writing)  : Intro → Related Work → Methods
```

> 각 Track은 독립적. 하나가 막혀도 다른 Track 진행 가능.

### Weekly Checkpoints (Go/No-Go)

| Date | Checkpoint | Action if Failed |
|------|-----------|-----------------|
| 12/21 | Dataset loader 2개+ | No dataset = pivot |
| 12/28 | Foundation model wrapper 1개 | Baselines only |
| 1/10 | Table 1 draft | Scope 축소 |
| 1/20 | Figures complete | Delay submission |

### Documentation Flow
```
Obsidian (here) → 05-Published/ → GitHub docs/
```

### Code Flow (future)
```
Local Mac → GitHub → Lab server (experiments)
```

---

## Related Resources

- [GitHub Repo](https://github.com/Transconnectome/naturalistic-brain-benchmark)
- [OpenNeuro - Narratives](https://openneuro.org/datasets/ds002345)
- [Brain-JEPA](https://github.com/Eric-LRL/Brain-JEPA)
- [SwiFT](https://github.com/Transconnectome/SwiFT)

---

## Language Convention

- Research notes: Korean (한국어)
- Code & READMEs: English
- This CLAUDE.md: English
