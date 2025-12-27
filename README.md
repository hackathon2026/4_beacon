# BEACON

**B**enchmark for **E**cological **A**ssessment of **C**ognitive/**O**perative **N**eural function

A standardized benchmark for evaluating Brain Foundation Models on naturalistic fMRI data.

## Features

- **Foundation Model Support**: Brain-JEPA, SwiFT, NeuroMamba wrappers with automatic preprocessing
- **Multiple Tasks**: Sex/age prediction (scalar) and prosody prediction (timeseries)
- **Simple CLI**: One command to run benchmarks

## Installation

```bash
pip install -e ".[deep]"
beacon --version
```

## Quick Start

```bash
# Run a benchmark
beacon run --benchmark BM-SEX --model pca_ridge --dataset lepetitprince

# List available options
beacon list models
beacon list datasets
```

### Python API

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import SexClassificationTask
from beacon.models import PCARidgeModel

dataset = LePetitPrinceDataset(data_dir='/path/to/ds003643', language='EN')
task = SexClassificationTask(dataset)
model = PCARidgeModel(n_components=50)

X_train, y_train, X_test, y_test = task.prepare_data()
model.fit(X_train, y_train)
results = task.evaluate(model.predict(X_test), y_test)
```

## Models

| Model | Type | Input |
|-------|------|-------|
| `ridge`, `pca_ridge` | Baseline | Flattened voxels |
| `brain_jepa` | Foundation | ROI (450 regions) |
| `swift`, `neuromamba` | Foundation | Voxel 4D (96³) |

Foundation models include automatic preprocessing:
```python
from beacon.models import SwiFTModel

model = SwiFTModel(
    task_type="classification",
    num_classes=2,
    auto_preprocess=True,
    data_dir="/path/to/dataset"
)
```

## Project Structure

```
beacon/
├── datasets/       # Data loaders
├── tasks/          # Task definitions
├── models/         # Baselines + Foundation models
├── preprocessing/  # ROI extraction, voxel resampling
└── cli.py          # Command-line interface
```

## Development

```bash
pip install -e ".[dev]"
pytest
black beacon/ tests/
```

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
