# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build & Development Commands

```bash
# Install (development mode)
pip install -e .                    # Basic install
pip install -e ".[dev]"             # With dev tools (pytest, black, ruff, mypy)
pip install -e ".[deep]"            # With deep learning (torch, nibabel, nilearn)
pip install -e ".[all]"             # Everything

# Run tests
pytest                              # All tests
pytest tests/test_imports.py        # Single test file
pytest -v --tb=short                # Verbose with short tracebacks

# Code formatting
black beacon/ tests/
ruff check beacon/ tests/

# CLI usage
beacon --version
beacon run --benchmark BM-SEX --model ridge --dataset narratives
beacon list datasets
```

## Code Architecture

```
beacon/
├── core/
│   ├── config.py      # YAML config loading
│   └── registry.py    # Central registry for datasets/tasks/models
├── datasets/
│   └── base.py        # BaseDataset ABC - implement __len__, __getitem__, get_subjects()
├── tasks/
│   └── base.py        # BaseTask ABC - implement prepare_data(), evaluate()
├── models/
│   └── base.py        # BaseModel ABC - implement fit(), predict()
├── evaluation/
│   ├── metrics.py     # accuracy, correlation, mse, non_zero_mse, peak_f1
│   └── results.py     # EvalResult dataclass
└── cli.py             # Entry point: `beacon run/list`

configs/
├── benchmarks/        # Benchmark definitions (e.g., BM-SEX.yaml)
└── datasets/          # Dataset configs (e.g., narratives.yaml)
```

### Registry Pattern

All components register via decorators:
```python
from beacon.core.registry import Registry

@Registry.register_dataset("narratives")
class NarrativesDataset(BaseDataset): ...

@Registry.register_task("sex_classification")
class SexClassificationTask(BaseTask): ...

@Registry.register_model("ridge")
class RidgeModel(BaseModel): ...
```

### 2-Axis Task Taxonomy

Tasks are defined by two dimensions:
- **Output Type**: `scalar` → `timeseries` → `event` (increasing difficulty)
- **Target Complexity**: `demographic` → `perceptual` → `semantic` → `affective` → `narrative`

### Sparsity-Aware Metrics

For zero-inflated neural data (e.g., sparse emotion ratings):
- `non_zero_mse()` - MSE on non-zero targets only
- `peak_f1()` - F1 score for temporal peak detection with tolerance

### Data Flow

```
Dataset → Preprocessor → Model → Task → Metrics → eval.yaml
(원본 로딩)  (모델별 변환)  (예측)   (X,y 준비)  (평가)    (결과 저장)
```

### Component Responsibilities

| Component | 역할 | 예시 |
|-----------|------|------|
| **Dataset** | 원본 fMRI + 메타데이터 로딩 | `LePetitPrinceDataset` |
| **Preprocessor** | 모델 입력 형태로 변환 | Voxel → ROI (Brain-JEPA용) |
| **Model** | 예측 수행 | Ridge, Brain-JEPA |
| **Task** | X, y 쌍 준비 + metric 정의 | SexClassificationTask |
| **Metrics** | 성능 계산 | accuracy, correlation |

**핵심 원칙**: Dataset은 원본만 반환, 전처리는 Preprocessor에서

### Models

**Baselines** (Alpha):
| Model | Description |
|-------|-------------|
| Ridge | Linear + L2 regularization |
| PCA + Ridge | Dimensionality reduction + Ridge |
| PCA + SVR | Dimensionality reduction + SVM |
| LSTM | Sequence baseline (Timeseries용) |

**Foundation Models** (Beta~v1.0):
| Model | Input Type | Source |
|-------|------------|--------|
| Brain-JEPA | ROI (450) | GitHub |
| SwiFT-IO | Voxel 4D | 연구실 |
| NeuroMamba | Voxel patches | 연구실 |
| MBBN | TBD | 확인 필요 |

---

## Project Overview

**BEACON** (Benchmark for Ecological Assessment of Cognitive/Neural function) - A standardized benchmark for evaluating Brain Foundation Models on ecologically valid neural data.

**Package**: `beacon` (pip install beacon-benchmark)
**Current Phase**: 1 (Backbone) - Dataset loaders, Task implementations, Model wrappers
**PRD**: `04-Ideas/prd.md`

### Core Research Question
How well do brain foundation models capture temporal dynamics in naturalistic stimuli (speech, movies)?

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

---

## Critical Technical Notes

### Temporal Alignment (Timeseries Tasks)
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
