# BEACON

**B**enchmark for **E**cological **A**ssessment of **C**ognitive/**O**perative **N**eural function

A standardized benchmark for evaluating Brain Foundation Models on naturalistic fMRI data.

## Why BEACON?

Brain Foundation Models (Brain-JEPA, SwiFT, NeuroMamba, etc.) are pretrained on large-scale fMRI datasets, but there's no unified benchmark to compare them on **ecologically valid** tasks using naturalistic stimuli (audio stories, movies). BEACON fills this gap by providing:

- **Standardized evaluation protocol** (20% test, 5-fold CV)
- **Multiple task types** from simple demographics to complex temporal predictions
- **Unified preprocessing** with automatic caching
- **Fair comparison** across different model architectures

## Features

| Feature | Description |
|---------|-------------|
| **3 Foundation Models** | Brain-JEPA, SwiFT, NeuroMamba with pretrained weights |
| **2 Baseline Models** | Ridge, PCA+Ridge for comparison |
| **Scalar Tasks** | Sex classification, age regression |
| **Timeseries Tasks** | Prosody prediction, linguistic feature prediction |
| **Auto Preprocessing** | ROI extraction (450 regions) or voxel resampling (96³) |
| **Caching** | Preprocessed data cached as `.pt` files |
| **CLI + Python API** | Use via command line or import as library |
| **Web Dashboard** | Gradio-based leaderboard, comparison, and result submission |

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

## Quick Start

### CLI Usage

```bash
# Sex classification with PCA+Ridge baseline
beacon run --benchmark BM-SEX --model pca_ridge --dataset lepetitprince

# Age regression
beacon run --benchmark BM-AGE --model ridge --dataset lepetitprince

# List available components
beacon list models      # ridge, pca_ridge, brain_jepa, swift, neuromamba
beacon list datasets    # lepetitprince
beacon list tasks       # sex, age, timeseries
```

### Python API

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import SexClassificationTask
from beacon.models import PCARidgeModel

# Load dataset (49 subjects listening to "Le Petit Prince")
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

### Foundation Models with Auto Preprocessing

```python
from beacon.models.foundation import SwiFTModel, NeuroMambaModel, BrainJEPAModel

# SwiFT or NeuroMamba (voxel-based, 96x96x96)
model = SwiFTModel(
    task_type="classification",
    num_classes=2,
    auto_preprocess=True,  # Automatically resample to 96³
    data_dir="/path/to/dataset"
)

# Brain-JEPA (ROI-based, 450 regions)
model = BrainJEPAModel(
    task_type="classification",
    num_classes=2,
    auto_preprocess=True,  # Automatically extract ROIs
    data_dir="/path/to/dataset"
)

# Fit with raw fMRI data - preprocessing happens automatically
model.fit(X_train, y_train, subject_ids=train_subject_ids)
predictions = model.predict(X_test, subject_ids=test_subject_ids)
```

### Timeseries Prediction with Seq2Seq Wrappers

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

## Web Platform

Interactive dashboard for exploring benchmark results and comparing models.

### Launch

```bash
python -m beacon.web.app
# Open http://localhost:7860
```

### When to Use

| Scenario | Action |
|----------|--------|
| **"How does my model rank?"** | Submit result → Check Leaderboard |
| **"Compare against baselines"** | Comparison tab (multi-select models) |
| **"Which tasks are hardest?"** | Datasets tab (see difficulty levels) |
| **"Need figures for paper"** | Comparison tab (Radar/Bar charts) |
| **"Share results with team"** | Submit eval.yaml → Share URL |

### Tabs

| Tab | Purpose |
|-----|---------|
| **Leaderboard** | Rankings by benchmark, filterable by metric |
| **Datasets** | 5 datasets, 555 subjects, detailed task catalog with difficulty |
| **Comparison** | Multi-model comparison with Radar & Bar charts |
| **Submit** | Upload eval.yaml, auto-validate, add to leaderboard |

### Usage Scenarios

**Scenario 1: Quick Feedback During Model Development**
> "How does my fine-tuned SwiFT compare to baselines?"
1. Run `scripts/run_benchmark.py` → generates `results/eval_001.yaml`
2. Upload via Submit tab
3. Check ranking on Leaderboard
4. Compare with pca_ridge in Comparison tab

**Scenario 2: Planning New Experiments**
> "Which tasks are most challenging in the SONG dataset?"
1. Expand SONG card in Datasets tab
2. Review difficulty levels: Easy (Context-3) → Very Hard (State Decoding)
3. Select tasks aligned with research goals

**Scenario 3: Preparing Paper/Presentation Figures**
> "I need a figure comparing 3 foundation models"
1. Select brain_jepa, swift, neuromamba in Comparison tab
2. Use Radar chart for capability profiles
3. Use Bar chart for task-by-task comparison

## Models

### Baselines

| Model | Description | Input |
|-------|-------------|-------|
| `ridge` | Ridge Regression (L2) | Flattened voxels |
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

## Datasets

| Dataset | Modality | Subjects | Languages | Status |
|---------|----------|----------|-----------|--------|
| Le Petit Prince | Audio story | 49 | EN, CN, FR | Ready |
| Narratives | Audio stories | 345 | EN | Planned |
| Sherlock | Movie | TBD | EN | Planned |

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
│   ├── baselines/      # Ridge, PCA+Ridge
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

## Evaluation Protocol

- **Train/Test Split**: 80% / 20% (stratified for classification)
- **Cross-Validation**: 5-fold on training set
- **Random State**: 42 (reproducibility)
- **Metrics**: Task-specific (accuracy, correlation, MSE)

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

## Roadmap

- [x] **Phase 1**: Core framework (datasets, tasks, models, CLI)
- [ ] **Phase 2**: Large-scale experiments across all models and tasks
- [ ] **Phase 3**: Paper submission

## License

MIT

## Citation

```bibtex
@software{beacon2025,
  title={BEACON: Benchmark for Ecological Assessment of Cognitive/Neural function},
  author={Transconnectome Lab},
  year={2025},
  url={https://github.com/Transconnectome/beacon-benchmark}
}
```

## Acknowledgments

- [Brain-JEPA](https://github.com/Eric-LRL/Brain-JEPA)
- [SwiFT](https://github.com/Transconnectome/SwiFT)
- [OpenNeuro](https://openneuro.org) for hosting datasets
