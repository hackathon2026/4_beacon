# BEACON

**B**enchmark for **E**cological **A**ssessment of **C**ognitive/**O**perative **N**eural function

A standardized benchmark for evaluating Brain Foundation Models on naturalistic fMRI data.

---

## Table of Contents

- [Quick Start](#quick-start)
- [Installation](#installation)
- [Features](#features)
- [Web Platform](#web-platform)
- [Evaluation Protocol](#evaluation-protocol)
- [Expected Performance](#expected-performance)
- [Preprocessing Pipeline](#preprocessing-pipeline)
- [Models](#models)
- [Tasks](#tasks)
- [Datasets](#datasets)
- [Project Structure](#project-structure)
- [Development](#development)
- [Roadmap](#roadmap)
- [Citation](#citation)

---

## Quick Start

### CLI Usage

```bash
# Sex classification with PCA+Ridge baseline
beacon run --benchmark BM-SEX --model pca_ridge --dataset lepetitprince

# Age regression
beacon run --benchmark BM-AGE --model pca_ridge --dataset lepetitprince

# List available components
beacon list models      # pca_ridge, brain_jepa, swift, neuromamba
beacon list datasets    # lepetitprince
beacon list tasks       # sex, age, timeseries
```

### Python API

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import SexClassificationTask
from beacon.models import PCARidgeModel

# Load dataset (112 subjects total: EN 49, CN 35, FR 28)
dataset = LePetitPrinceDataset(
    data_dir='/path/to/ds003643',
    language='EN'  # EN, CN, or FR
)

# Setup task and model
task = SexClassificationTask(dataset)
model = PCARidgeModel(n_components=50)

# Train and evaluate
X_train, y_train, X_test, y_test = task.prepare_data()
model.fit(X_train, y_train)
predictions = model.predict(X_test)
results = task.evaluate(predictions, y_test)

print(f"Accuracy: {results['accuracy']:.2%}")
```

### Foundation Models

```python
from beacon.models.foundation import SwiFTModel, BrainJEPAModel

# SwiFT (voxel-based, 96x96x96)
model = SwiFTModel(
    task_type="classification",
    num_classes=2,
    auto_preprocess=True,
    data_dir="/path/to/dataset"
)

# Brain-JEPA (ROI-based, 450 regions)
model = BrainJEPAModel(
    task_type="classification",
    num_classes=2,
    auto_preprocess=True,
    data_dir="/path/to/dataset"
)

# Fit with raw fMRI data - preprocessing happens automatically
model.fit(X_train, y_train, subject_ids=train_subject_ids)
predictions = model.predict(X_test, subject_ids=test_subject_ids)
```

### Timeseries Prediction

```python
from beacon.models.foundation import SwiFTModel
from beacon.models.wrappers import CrossAttentionDecoder

# Wrap encoder for timeseries output
encoder = SwiFTModel(task_type="regression", auto_preprocess=True)
model = CrossAttentionDecoder(
    encoder=encoder,
    encoder_dim=768,
    target_seq_len=300,  # Number of TRs
    output_dim=3         # Prosody features (pitch, intensity, rms)
)
```

---

## Installation

```bash
# Clone the repository
git clone https://github.com/Transconnectome/beacon-benchmark.git
cd beacon-benchmark

# Basic installation
pip install -e .

# With deep learning support (PyTorch, nibabel, nilearn)
pip install -e ".[deep]"

# Full installation (includes dev tools)
pip install -e ".[all]"

# Verify installation
beacon --version
```

---

## Features

| Feature | Description |
|---------|-------------|
| **3 Foundation Models** | Brain-JEPA, SwiFT, NeuroMamba with pretrained weights |
| **1 Baseline Model** | PCA+Ridge for comparison |
| **Scalar Tasks** | Sex classification, age regression |
| **Timeseries Tasks** | Prosody prediction, linguistic feature prediction |
| **Auto Preprocessing** | ROI extraction (450 regions) or voxel resampling (96³) |
| **Caching** | Preprocessed data cached as `.pt` files |
| **CLI + Python API** | Use via command line or import as library |
| **Web Dashboard** | Gradio-based leaderboard, comparison, and result submission |

---

## Why BEACON?

Brain Foundation Models (Brain-JEPA, SwiFT, NeuroMamba, etc.) are pretrained on large-scale fMRI datasets, but there's no unified benchmark to compare them on **ecologically valid** tasks using naturalistic stimuli (audio stories, movies). BEACON fills this gap by providing:

- **Standardized evaluation protocol** (20% test, 5-fold CV)
- **Multiple task types** from simple demographics to complex temporal predictions
- **Unified preprocessing** with automatic caching
- **Fair comparison** across different model architectures

---

## Web Platform

Interactive dashboard for exploring benchmark results and comparing models.

### Launch

```bash
python -m beacon.web.app
# Local: http://localhost:7860
# Public: https://xxxxx.gradio.live (shared URL, valid for 1 week)
```

> **Note**: `share=True` is enabled by default, generating a public URL via Gradio's tunneling service. This is useful for accessing the dashboard from outside the server (e.g., behind a firewall). To disable, set `share=False` in `beacon/web/app.py`.

### Tabs

| Tab | Purpose |
|-----|---------|
| **Leaderboard** | Rankings by benchmark, filterable by metric |
| **Datasets** | 6 datasets, 583 subjects, detailed task catalog with difficulty |
| **Comparison** | Multi-model comparison with Radar & Bar charts |
| **Submit** | Upload eval.yaml, auto-validate, add to leaderboard |

### Usage Scenarios

| Scenario | Action |
|----------|--------|
| "How does my model rank?" | Submit result → Check Leaderboard |
| "Compare against baselines" | Comparison tab (multi-select models) |
| "Which tasks are hardest?" | Datasets tab (see difficulty levels) |
| "Need figures for paper" | Comparison tab (Radar/Bar charts) |

---

## Evaluation Protocol

| Setting | Value |
|---------|-------|
| **Train/Test Split** | 80% / 20% (stratified for classification) |
| **Cross-Validation** | 5-fold on training set |
| **Random State** | 42 (reproducibility) |
| **Metrics** | Task-specific (accuracy, correlation, MSE) |

---

## Expected Performance

> **Note**: Experiments in progress. Results will be updated.

| Model | Sex (Acc) | Age (MAE) | Prosody (Corr) |
|-------|-----------|-----------|----------------|
| pca_ridge | TBD | TBD | TBD |
| brain_jepa | TBD | TBD | TBD |
| swift | TBD | TBD | TBD |
| neuromamba | TBD | TBD | TBD |

---

## Preprocessing Pipeline

BEACON uses a two-stage preprocessing pipeline:

1. **fMRIPrep** (standardized preprocessing)
2. **BEACON Preprocessing** (model-specific transformations)

```
Raw BIDS Data
     │
     ▼
┌─────────────────────────────────────────────────────────────┐
│  fMRIPrep 23.2.1                                            │
│  ├─ Anatomical                                              │
│  │   • Skull-stripping (ANTs antsBrainExtraction)           │
│  │   • Tissue segmentation (FSL FAST)                       │
│  │   • MNI normalization (ANTs SyN, nonlinear)              │
│  │                                                          │
│  └─ Functional                                              │
│      • Motion correction (FSL MCFLIRT, 6-param rigid)       │
│      • Slice timing correction (AFNI 3dTshift)              │
│      • Susceptibility distortion correction (ANTs SyN-SDC)  │
│      • EPI→T1w registration (FSL FLIRT + BBR)               │
│      • MNI resampling (single interpolation)                │
│      • Confounds: 24-param motion, FD, DVARS, aCompCor      │
└─────────────────────────────────────────────────────────────┘
     │
     ▼  MNI152NLin2009cAsym 2mm (91×109×91, T)
     │
┌─────────────────────────────────────────────────────────────┐
│  BEACON Preprocessing (beacon/preprocessing/)               │
│                                                             │
│  ┌─────────────────────┐     ┌─────────────────────┐       │
│  │    ROIExtractor     │     │   VoxelResampler    │       │
│  │    (Brain-JEPA)     │     │  (SwiFT/NeuroMamba) │       │
│  │                     │     │                     │       │
│  │  • Schaefer 400     │     │  • Center-pad to    │       │
│  │    (cortical)       │     │    96×96×96         │       │
│  │  • Tian S3 50       │     │  • No resampling    │       │
│  │    (subcortical)    │     │    (preserve res)   │       │
│  │                     │     │                     │       │
│  │  • Robust scaling   │     │  • SwiFT z-norm     │       │
│  │    (median/IQR)     │     │    (brain-only)     │       │
│  │                     │     │                     │       │
│  │  Output: (1,450,T)  │     │  Output: (1,96³,T)  │       │
│  └──────────┬──────────┘     └──────────┬──────────┘       │
│             │                           │                   │
│             ▼                           ▼                   │
│         .pt cache                   .pt cache               │
└─────────────────────────────────────────────────────────────┘
     │                                    │
     ▼                                    ▼
 Brain-JEPA                        SwiFT / NeuroMamba
```

### Key Design Decisions

| Decision | Rationale |
|----------|-----------|
| **No spatial smoothing** | Foundation models learn spatial features; smoothing loses information |
| **Brain-only normalization** | Background voxels excluded from mean/std calculation |
| **Center-padding vs resampling** | Preserves native 2mm resolution, avoids interpolation artifacts |
| **ROI parcellation** | Brain-JEPA designed for region-level representations (Schaefer + Tian) |
| **`.pt` caching** | Preprocessed tensors cached to avoid redundant computation |

### Preprocessing Details

**ROIExtractor** (for Brain-JEPA):
- 400 cortical ROIs from [Schaefer et al. (2018)](https://doi.org/10.1093/cercor/bhx179)
- 50 subcortical ROIs from [Tian et al. (2020)](https://doi.org/10.1038/s41593-020-00711-6)
- Robust scaling: `(x - median) / IQR` per ROI (outlier-resistant)

**VoxelResampler** (for SwiFT, NeuroMamba):
- Center-pads to 96×96×96 (fits most brains in MNI 2mm space)
- Global z-normalization on brain voxels only
- Background filled with `min(z-score)` of brain (SwiFT convention)

---

## Models

### Baselines

| Model | Description | Input |
|-------|-------------|-------|
| `pca_ridge` | PCA dimensionality reduction + Ridge | Flattened voxels |

### Foundation Models

| Model | Input Shape | Preprocessor | Description |
|-------|-------------|--------------|-------------|
| `brain_jepa` | (batch, 450, T) | ROIExtractor | Joint-Embedding Predictive Architecture |
| `swift` | (batch, 96, 96, 96, T) | VoxelResampler | Swin Transformer for fMRI |
| `neuromamba` | (batch, 96, 96, 96, T) | VoxelResampler | Mamba-based architecture |

### Seq2Seq Wrappers (for Timeseries)

| Wrapper | Method | Use Case |
|---------|--------|----------|
| `SimpleSeq2SeqWrapper` | Linear interpolation | Fast baseline |
| `CrossAttentionDecoder` | Cross-attention | Recommended for accuracy |

---

## Tasks

### Scalar Tasks (Subject-level)

| Task | Target | Metric |
|------|--------|--------|
| Sex Classification | M/F | Balanced Accuracy |
| Age Regression | Years | MAE, MSE |

### Timeseries Tasks (TR-level)

| Task | Target | Metric |
|------|--------|--------|
| Prosody Prediction | Pitch, intensity, RMS | Correlation |
| Word Feature Prediction | Frequency, surprisal | Correlation |

---

## Datasets

| Dataset | Modality | Subjects | Languages | Status |
|---------|----------|----------|-----------|--------|
| Le Petit Prince | Audio story | 112 | EN, CN, FR | Ready |
| Narratives | Audio stories | 345 | EN | Ready |
| Sherlock | Movie | 16 | EN | Ready |
| Mr. Bean | Movie (comedy) | 53 | Non-verbal | Ready |
| SONG | Movie + CPT | 27 | Korean | Ready |
| GBU Temporal | Movie | 30 | EN | Preprocessing |
| **Total** | | **583** | | |

### fMRI Acquisition Parameters

| Dataset | TR | Voxel Size | Matrix Size | MNI Space |
|---------|-----|------------|-------------|-----------|
| Le Petit Prince | 2.0s | 2×2×2 mm | 73×90×74 | MNIColin27 |
| Narratives | 1.5s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |
| Sherlock | 1.5s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |
| Mr. Bean | 1.0s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |
| SONG | 1.0s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |
| GBU Temporal | 1.5s | 2×2×2 mm | 97×115×97 | MNI152NLin2009cAsym |

> See [DATASETS.md](DATASETS.md) for detailed information, annotations, and possible tasks.

---

## Project Structure

```
beacon/
├── core/               # Config loading, registry
├── datasets/           # Dataset loaders
│   └── lepetitprince.py
├── tasks/              # Task definitions
│   ├── scalar.py       # Sex, Age
│   └── timeseries.py   # Prosody, Word features
├── models/
│   ├── baselines/      # PCA+Ridge
│   ├── foundation/     # Brain-JEPA, SwiFT, NeuroMamba
│   └── wrappers/       # Seq2Seq wrappers for timeseries
├── preprocessing/
│   ├── roi.py          # ROIExtractor (Schaefer 400 + Tian 50)
│   └── voxel.py        # VoxelResampler (96x96x96)
├── evaluation/         # Metrics and result handling
├── web/                # Gradio dashboard
│   ├── app.py          # Main app (port 7860)
│   └── tabs/           # Leaderboard, Datasets, Comparison, Submit
└── cli.py              # Command-line interface

configs/                # YAML benchmark configurations
results/                # Output files (eval.yaml)
```

---

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black beacon/ tests/
ruff check beacon/ tests/
```

---

## Roadmap

- [x] **Phase 1**: Core framework (datasets, tasks, models, CLI)
- [ ] **Phase 2**: Large-scale experiments across all models and tasks
- [ ] **Phase 3**: Paper submission

---

## License

MIT

---

## Citation

```bibtex
@software{beacon2025,
  title={BEACON: Benchmark for Ecological Assessment of Cognitive/Neural function},
  author={Transconnectome Lab},
  year={2025},
  url={https://github.com/Transconnectome/beacon-benchmark}
}
```

---

## Acknowledgments

- [Brain-JEPA](https://github.com/Eric-LRL/Brain-JEPA)
- [SwiFT](https://github.com/Transconnectome/SwiFT)
- [OpenNeuro](https://openneuro.org) for hosting datasets
