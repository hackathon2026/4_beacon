# BEACON

**B**enchmark for **E**cological **A**ssessment of **C**ognitive/**O**perative **N**eural function

A standardized benchmark for evaluating Brain Foundation Models on naturalistic fMRI data.

---

## Highlights

- **3 Foundation Model Wrappers**: Brain-JEPA, SwiFT, NeuroMamba
- **2 Task Types**: Scalar (sex/age prediction) + Timeseries (prosody/linguistic features)
- **Unified Preprocessing**: ROI extraction, voxel resampling with automatic atlas handling
- **CLI-first**: Simple `beacon run` command for benchmarking

---

## Installation

```bash
# Basic installation
pip install -e .

# With deep learning (PyTorch, nibabel, nilearn)
pip install -e ".[deep]"

# Full installation (dev tools + deep learning)
pip install -e ".[all]"

# Verify installation
beacon --version
```

---

## Quick Start

### CLI Usage

```bash
# Sex classification with PCA+Ridge
beacon run --benchmark BM-SEX --model pca_ridge --dataset lepetitprince

# Timeseries prediction (prosody features)
beacon run --benchmark BM-TIMESERIES --model ridge --dataset lepetitprince

# List available components
beacon list datasets
beacon list models
beacon list tasks
```

### Python API

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import SexClassificationTask
from beacon.models import PCARidgeModel

# Load dataset
dataset = LePetitPrinceDataset(
    data_dir='/path/to/ds003643',
    language='EN'
)

# Setup task and model
task = SexClassificationTask(dataset)
model = PCARidgeModel(n_components=50)

# Train and evaluate
X_train, y_train, X_test, y_test = task.prepare_data()
model.fit(X_train, y_train)
predictions = model.predict(X_test)
results = task.evaluate(predictions, y_test)

print(f"Accuracy: {results['accuracy']:.2f}")
```

---

## Models

### Baselines

| Model | Description | Status |
|-------|-------------|--------|
| `ridge` | Ridge Regression | Ready |
| `pca_ridge` | PCA + Ridge | Ready |

### Foundation Models

| Model | Input Type | Preprocessor | Status |
|-------|------------|--------------|--------|
| `brain_jepa` | ROI (434 regions) | `ROIExtractor` | Ready |
| `swift` | Voxel 4D (96x96x96) | `VoxelResampler` | Ready |
| `neuromamba` | Voxel 4D (96x96x96) | `VoxelResampler` | Ready |

### Using Foundation Models

```python
from beacon.preprocessing import ROIExtractor, VoxelResampler
from beacon.models import BrainJEPAModel, SwiFTModel, NeuroMambaModel

# Brain-JEPA: uses ROI-level features
extractor = ROIExtractor()  # Schaefer400 + Tian50
roi_data = extractor.transform(fmri_data, affine)  # (1, 434, T)
model = BrainJEPAModel(task_type="classification", num_classes=2)

# SwiFT / NeuroMamba: uses voxel-level features
resampler = VoxelResampler(target_shape=(96, 96, 96))
voxel_data = resampler.transform(fmri_data, affine)  # (1, 96, 96, 96, T)
model = SwiFTModel(task_type="classification", num_classes=2)
```

---

## Tasks

### Scalar Tasks (Subject-level prediction)

| Task | Target | Metric |
|------|--------|--------|
| Sex Classification | M/F | Balanced Accuracy |
| Age Regression | Years | MSE, MAE |

### Timeseries Tasks (TR-level prediction)

| Task | Target | Metric |
|------|--------|--------|
| Prosody Prediction | Pitch, intensity, RMS | Correlation |
| Word Feature Prediction | Frequency, surprisal | Correlation |

---

## Datasets

| Dataset | Modality | Subjects | Status |
|---------|----------|----------|--------|
| Le Petit Prince | Audio story | 49 (EN/CN/FR) | Ready |
| Narratives | Audio stories | 345 | Planned |
| Sherlock | Movie | - | Planned |

---

## Project Structure

```
beacon/
├── datasets/          # Dataset loaders (LePetitPrinceDataset)
├── tasks/             # Task definitions (scalar, timeseries)
├── models/
│   ├── baselines/     # Ridge, PCA+Ridge
│   └── foundation/    # Brain-JEPA, SwiFT, NeuroMamba
├── preprocessing/     # ROIExtractor, VoxelResampler
├── evaluation/        # Metrics and result handling
└── cli.py             # Command-line interface

configs/               # YAML configurations
results/               # Benchmark outputs (eval.yaml)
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
- [ ] **Phase 2**: Large-scale experiments (all models x all tasks)
- [ ] **Phase 3**: Paper and arXiv submission

---

## License

MIT

## Citation

```bibtex
@software{beacon2025,
  title={BEACON: Benchmark for Ecological Assessment of Cognitive/Neural function},
  author={Kim, Bogyeom},
  year={2025},
  url={https://github.com/Transconnectome/beacon-benchmark}
}
```
