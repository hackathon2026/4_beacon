# CLAUDE.md

This file provides guidance to Claude Code when working with this repository.

## Quick Start

```bash
# Install
pip install -e ".[all]"

# Run benchmark
python scripts/run_benchmark.py --model neuromamba --task sex

# CLI usage
beacon run --benchmark BM-SEX --model pca_ridge --dataset lepetitprince
beacon list models
```

## Project Structure

```
beacon/
├── core/                  # Config, registry
├── datasets/              # Dataset loaders (LePetitPrinceDataset)
├── tasks/                 # Sex/Age classification, Timeseries
├── models/
│   ├── baselines/         # Ridge, PCA+Ridge
│   └── foundation/        # BrainJEPA, SwiFT, NeuroMamba
├── preprocessing/         # ROIExtractor, VoxelResampler
└── evaluation/            # Metrics, EvalResult

scripts/
├── run_benchmark.py       # Standard benchmark script
└── slurm_benchmark.sh     # SLURM job template

results/                   # YAML output files
```

## Models & Environments

| Model | Input | Conda | Python Path |
|-------|-------|-------|-------------|
| Brain-JEPA | ROI (434) | brainjepa | `/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python` |
| SwiFT | Voxel (96³) | swiftio | `/home/connectome/kimbo/.conda/envs/swiftio/bin/python` |
| NeuroMamba | Voxel (96³) | swiftio | (same as SwiFT) |
| PCA+Ridge | Flattened | beacon | `/home/connectome/kimbo/.conda/envs/beacon/bin/python` |

## Lab Server Nodes

| Node | Type | Usage |
|------|------|-------|
| node1, node3 | GPU | Foundation Models (8x RTX A5000) |
| node2, node4 | CPU | fMRIPrep, Baselines |

## Benchmark Protocol

- **Test split**: 20% hold-out
- **CV**: 5-fold on 80% train pool
- **Random state**: 42

```bash
# Submit benchmark job
sbatch --nodelist=node1 --gres=gpu:1 \
  --wrap="PYTHON_PATH -u scripts/run_benchmark.py --model MODEL --task TASK"
```

## Data Paths

```bash
# LePetitPrince dataset
/storage/connectome/kimbo/ds003643/

# Foundation model checkpoints
/scratch/connectome/kimbo/Brain-JEPA/
/scratch/connectome/kimbo/SwiFT_v2/
```

## Key APIs

```python
# Standard evaluation
from beacon.datasets import LePetitPrinceDataset
from beacon.models.foundation import NeuroMambaModel

dataset = LePetitPrinceDataset(data_dir='...', language='EN')
model = NeuroMambaModel(task_type="classification", num_classes=2)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
```

## Git Workflow

Two remotes are configured:

| Remote | URL | Purpose |
|--------|-----|---------|
| `origin` | github.com/BogyeomKim/beacon-benchmark | Personal backup |
| `lab` | github.com/Transconnectome/beacon-benchmark | Lab sharing |

```bash
# Push to both remotes
git push origin main   # Personal
git push lab main      # Lab

# Or push to both at once
git push origin main && git push lab main
```

**Note**: Both remotes receive the same content. Personal experiment logs in `logs/*.md` are gitignored and won't be pushed to either.
