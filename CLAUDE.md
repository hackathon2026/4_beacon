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
beacon run --benchmark BM-SEX --model pca_ridge --dataset lepetitprince
beacon run --benchmark BM-TIMESERIES --model ridge --dataset lepetitprince
beacon list datasets
beacon list models
beacon list tasks

# E2E tests (Foundation Models)
PYTHONPATH=~/.local/lib/python3.7/site-packages:$PYTHONPATH python scripts/test_brain_jepa_e2e.py
PYTHONPATH=~/.local/lib/python3.7/site-packages:$PYTHONPATH python scripts/test_swift_e2e.py
PYTHONPATH=~/.local/lib/python3.7/site-packages:$PYTHONPATH python scripts/test_neuromamba_e2e.py
```

## Code Architecture

```
beacon/
├── core/
│   ├── config.py          # YAML config loading
│   └── registry.py        # Central registry for datasets/tasks/models
├── datasets/
│   ├── base.py            # BaseDataset ABC
│   └── lepetitprince.py   # LePetitPrinceDataset (EN/CN/FR)
├── tasks/
│   ├── base.py            # BaseTask ABC
│   ├── scalar.py          # SexClassificationTask, AgeRegressionTask
│   └── timeseries.py      # TimeseriesTask (prosody, word features)
├── models/
│   ├── base.py            # BaseModel ABC with input_type
│   ├── baselines/
│   │   ├── ridge.py       # RidgeModel
│   │   └── pca_ridge.py   # PCARidgeModel
│   ├── foundation/
│   │   ├── brain_jepa.py  # BrainJEPAModel (ROI input)
│   │   ├── swift.py       # SwiFTModel (voxel input)
│   │   └── neuromamba.py  # NeuroMambaModel (voxel input)
│   └── wrappers/          # Seq2Seq wrappers (Timeseries용)
│       ├── base.py        # BaseSeq2SeqWrapper ABC
│       ├── interpolation.py  # SimpleSeq2SeqWrapper, BilinearSeq2SeqWrapper
│       └── cross_attention.py  # CrossAttentionDecoder (권장)
├── preprocessing/
│   ├── base.py            # BasePreprocessor ABC
│   ├── spatial.py         # SpatialSmoother (FWHM smoothing)
│   ├── roi.py             # ROIExtractor (Schaefer400 + Tian50)
│   └── voxel.py           # VoxelResampler (96x96x96 for SwiFT/NeuroMamba)
├── evaluation/
│   ├── metrics.py         # accuracy, correlation, mse, non_zero_mse, peak_f1
│   └── results.py         # EvalResult dataclass
└── cli.py                 # Entry point: `beacon run/list`

configs/
├── benchmarks/            # Benchmark definitions (BM-SEX.yaml, BM-TIMESERIES.yaml)
└── datasets/              # Dataset configs (lepetitprince.yaml)

scripts/
├── test_brain_jepa_e2e.py # Brain-JEPA E2E test
├── test_swift_e2e.py      # SwiFT E2E test
└── test_neuromamba_e2e.py # NeuroMamba E2E test

logs/                      # Experiment logs (E01-E17+)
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

### Quick Start Example

```python
# Sex Classification with PCA+Ridge
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import SexClassificationTask
from beacon.models import PCARidgeModel

dataset = LePetitPrinceDataset(
    data_dir='/storage/connectome/kimbo/ds003643',
    language='EN'
)
task = SexClassificationTask(dataset)
model = PCARidgeModel(n_components=50)

X_train, y_train, X_test, y_test = task.prepare_data()
model.fit(X_train, y_train)
predictions = model.predict(X_test)
results = task.evaluate(predictions, y_test)
```

```python
# Brain-JEPA with ROI Extraction
from beacon.preprocessing import ROIExtractor
from beacon.models import BrainJEPAModel

extractor = ROIExtractor(n_cortical_rois=400, n_subcortical_rois=50)
roi_data = extractor.transform(fmri_data, affine=affine)  # (1, 434, T)

model = BrainJEPAModel(task_type="classification", num_classes=2)
model.fit(X_train, y_train)
```

```python
# SwiFT/NeuroMamba with Voxel Resampling
from beacon.preprocessing import VoxelResampler
from beacon.models import SwiFTModel, NeuroMambaModel

resampler = VoxelResampler(
    target_shape=(96, 96, 96),
    normalization_method="swift_znorm",
    background_mode="minback"
)
voxel_data = resampler.transform(fmri_data, affine)  # (1, 96, 96, 96, T)

model = SwiFTModel(task_type="classification", num_classes=2)
# or model = NeuroMambaModel(...)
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

**Baselines** (✅ 구현 완료):
| Model | Description | Status |
|-------|-------------|--------|
| Ridge | Linear + L2 regularization | ✅ `ridge.py` |
| PCA + Ridge | Dimensionality reduction + Ridge | ✅ `pca_ridge.py` |
| PCA + SVR | Dimensionality reduction + SVM | ⏸️ Planned |
| LSTM | Sequence baseline (Timeseries용) | ⏸️ Planned |

**Foundation Models** (✅ Wrappers 구현 완료):
| Model | Input Type | Preprocessor | Status |
|-------|------------|--------------|--------|
| Brain-JEPA | ROI (434) | `ROIExtractor` | ✅ `brain_jepa.py` |
| SwiFT | Voxel 4D (96³) | `VoxelResampler` | ✅ `swift.py` |
| NeuroMamba | Voxel 4D (96³) | `VoxelResampler` | ✅ `neuromamba.py` |
| MBBN | TBD | TBD | ⏸️ Planned |

**Preprocessors** (✅ 구현 완료):
| Preprocessor | Output | For Models |
|--------------|--------|------------|
| `SpatialSmoother` | Smoothed voxels | Baselines |
| `ROIExtractor` | (1, 434, T) ROI | Brain-JEPA |
| `VoxelResampler` | (1, 96, 96, 96, T) | SwiFT, NeuroMamba |

---

## Project Overview

**BEACON** (Benchmark for Ecological Assessment of Cognitive/Neural function) - A standardized benchmark for evaluating Brain Foundation Models on ecologically valid neural data.

**Package**: `beacon` (pip install beacon-benchmark)
**Current Phase**: 1 완료 → Phase 2 준비 중
**PRD**: `04-Ideas/prd.md`

### Phase 1 완료 사항 (2025-12-26 기준)

| Component | Status | Details |
|-----------|--------|---------|
| Dataset | ✅ | LePetitPrinceDataset (EN/CN/FR, 49 subjects) |
| Tasks | ✅ | ScalarTask (sex/age), TimeseriesTask (prosody) |
| Baselines | ✅ | Ridge, PCA+Ridge |
| Foundation | ✅ | Brain-JEPA, SwiFT, NeuroMamba wrappers |
| Preprocessors | ✅ | ROIExtractor, VoxelResampler, SpatialSmoother |
| CLI | ✅ | `beacon run --benchmark --model --dataset` |
| E2E Pipeline | ✅ | Dataset → Preprocess → Model → Eval → YAML |

### Core Research Question
How well do brain foundation models capture temporal dynamics in naturalistic stimuli (speech, movies)?

---

## 45-Day Roadmap (12/15 ~ 1/31)

```
Phase 1 (12/15~31): Backbone 구축 ✅ DONE
├── ✅ Dataset loaders (LePetitPrince)
├── ✅ Task implementations (Scalar + Timeseries)
├── ✅ Model wrappers (Baselines + 3 Foundation)
├── ✅ Preprocessors (ROI, Voxel, Spatial)
└── ✅ End-to-end pipeline with CLI

Phase 2 (1/1~20): 1회독 실험 ← 현재 단계
├── [ ] Narratives dataset 추가 (전처리 후)
├── [ ] All dataset × All task × All model 실험
├── [ ] Table 1 완성
└── [ ] Gap analysis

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

| Date | Checkpoint | Status |
|------|-----------|--------|
| 12/21 | Dataset loader 1개+ | ✅ PASS (LePetitPrince) |
| 12/28 | Foundation model wrapper 1개 | ✅ PASS (3개: Brain-JEPA, SwiFT, NeuroMamba) |
| 1/10 | Table 1 draft | ⏳ Pending |
| 1/20 | Figures complete | ⏳ Pending |

### Documentation Flow
```
Obsidian (here) → 05-Published/ → GitHub docs/
```

### Code Flow (future)
```
Local Mac → GitHub → Lab server (experiments)
```

---

## Conda Environments (Foundation Models)

**중요**: 각 Foundation Model은 다른 conda 환경에서 실행해야 함!

| Model | Conda 환경 | Python 경로 | 비고 |
|-------|-----------|-------------|------|
| **Brain-JEPA** | `brainjepa` | `/home/connectome/kimbo/.conda/envs/brainjepa/bin/python` | flash-attn 2.5.5 필요 |
| **SwiFT** | `swiftio` | `/home/connectome/kimbo/.conda/envs/swiftio/bin/python` | torch 2.0.1+cu117 |
| **NeuroMamba** | `swiftio` | `/home/connectome/kimbo/.conda/envs/swiftio/bin/python` | SwiFT와 같은 환경 |
| **Baselines** | `beacon` | `/home/connectome/kimbo/.conda/envs/beacon/bin/python` | sklearn만 필요 |

```bash
# Brain-JEPA 테스트 실행
/home/connectome/kimbo/.conda/envs/brainjepa/bin/python scripts/test_brainjepa_seq2seq.py

# SwiFT + NeuroMamba 테스트 실행
/home/connectome/kimbo/.conda/envs/swiftio/bin/python scripts/test_swift_neuromamba_seq2seq.py
```

---

## Data Paths (Lab Server)

```bash
# LePetitPrince (ds003643) - 현재 사용 중
/storage/connectome/kimbo/ds003643/
├── derivatives/           # fMRIPrep 출력
│   └── sub-*/func/       # MNI152 normalized .nii.gz
├── annotation/           # prosody, word_information 등
│   ├── EN/
│   ├── CN/
│   └── FR/
└── stimuli/              # 오디오 + 단어 시간 정보

# Narratives (ds002345) - 전처리 대기
/storage/connectome/kimbo/ds002345/

# Foundation Model Source Code & Checkpoints
/scratch/connectome/kimbo/Brain-JEPA/
├── data/gradient_mapping_450.csv    # positional embedding용
└── checkpoints/                      # (다운로드 필요)

/scratch/connectome/kimbo/SwiFT/
/scratch/connectome/kimbo/SwiFT_v2/  # FMamba/NeuroMamba 포함
```

## Related Resources

- [GitHub Repo](https://github.com/Transconnectome/naturalistic-brain-benchmark)
- [OpenNeuro - LePetitPrince](https://openneuro.org/datasets/ds003643)
- [OpenNeuro - Narratives](https://openneuro.org/datasets/ds002345)
- [Brain-JEPA](https://github.com/Eric-LRL/Brain-JEPA)
- [SwiFT](https://github.com/Transconnectome/SwiFT)

---

## Experiment Logs

실험 진행 상황은 `logs/` 폴더에서 추적:
```bash
logs/
├── 00-STATUS-2025-12-24.md       # 전체 상태 요약
├── E01-ProjectStructure-DONE     # 프로젝트 구조 설정
├── E03b-LePetitPrince-READY      # LePetitPrince 데이터셋 구현
├── E06b-Preprocessor-DONE        # Preprocessor 인터페이스
├── E11-TimeseriesTask-DONE       # Timeseries 태스크
├── E16-FoundationModelWrappers   # Brain-JEPA, SwiFT 구현
├── E17-NeuroMamba-RESEARCH       # NeuroMamba 구현
└── E18-Seq2SeqWrapper-PLAN       # Seq2Seq Wrappers (Timeseries용) ← 최신
```

### E18 Seq2Seq Wrapper (2025-12-26)

Timeseries Task용 Seq2Seq Wrapper 구현 완료:
- **문제**: Encoder output (T') ≠ Target (T) 길이 불일치
- **해결**: Cross-Attention Decoder로 upsampling

| Wrapper | 용도 | 파라미터 수 |
|---------|------|------------|
| `SimpleSeq2SeqWrapper` | Baseline (interpolation) | ~300K |
| `CrossAttentionDecoder` | 권장 (cross-attention) | ~19M |

**테스트 결과** (shape + gradient 검증):
- Brain-JEPA + interpolation: ✅
- Brain-JEPA + cross_attention: ✅
- SwiFT + interpolation: ✅
- SwiFT + cross_attention: ✅
- NeuroMamba + interpolation: ✅
- NeuroMamba + cross_attention: ✅

결과는 `results/` 폴더에 YAML로 저장:
```bash
results/
└── sex_pca_ridge_20251226_*.yaml  # benchmark + model + timestamp
```

---

## Language Convention

- Research notes: Korean (한국어)
- Code & READMEs: English
- This CLAUDE.md: English

---

## Next Steps (Phase 2)

1. **Narratives 데이터셋 추가** - fMRIPrep 전처리 후 NarrativesDataset 구현
2. **대규모 실험** - All models × All tasks × All datasets
3. **Pretrained checkpoints 테스트** - 실제 학습된 Foundation Model 가중치로 성능 측정
4. **Table 1 작성** - 벤치마크 결과 정리
