# E19: CLI Foundation Model Integration

**Date**: 2025-12-27
**Status**: IN PROGRESS

## Summary

Integrated Foundation Models (Brain-JEPA, SwiFT, NeuroMamba) into the BEACON CLI with automatic preprocessing routing.

## Changes Made

### 1. CLI Enhancement (`beacon/cli.py`)
- Added Foundation model choices: `brain_jepa`, `swift`, `neuromamba`
- New CLI options:
  - `--checkpoint`: Path to pretrained weights
  - `--freeze-encoder`: Freeze encoder during finetuning
  - `--batch-size`: Batch size for training
  - `--epochs`: Number of training epochs
- Automatic preprocessor routing based on model type

### 2. Auto Preprocessor Routing
```
Model          → Preprocessor      → Output Shape
─────────────────────────────────────────────────
brain_jepa     → ROIExtractor      → (N, 1, 450, 160)
swift          → VoxelResampler    → (N, 1, 96, 96, 96, T)
neuromamba     → VoxelResampler    → (N, 1, 96, 96, 96, T)
ridge/pca_ridge → SpatialSmoother  → (N, voxels, T)
```

### 3. Brain-JEPA Fixes (`beacon/models/foundation/brain_jepa.py`)
- Fixed checkpoint loading: `map_location='cpu'` to avoid GPU OOM during deserialization
- Already had `module.` prefix handling for DDP checkpoints
- Already had `strict=False` loading for positional embedding mismatches

### 4. ROI Extractor Enhancement (`beacon/preprocessing/roi.py`)
- Added `target_n_rois` parameter for padding to fixed ROI count (450)
- Added `target_time_len` parameter for padding/truncating time dimension (160)
- Ensures consistent input shape for Brain-JEPA regardless of source data

### 5. Test Scripts
- `scripts/test_brainjepa_sex.py` - Sex classification test
- `scripts/test_brainjepa_age.py` - Age regression test
- `scripts/test_brainjepa_timeseries.py` - Timeseries prediction test
- All configured for Brain-JEPA original size (450 ROIs, 160 time)

## Usage Examples

```bash
# Sex classification with Brain-JEPA (pretrained)
beacon run --task sex --model brain_jepa \
  --dataset lepetitprince \
  --data-dir /storage/connectome/kimbo/ds003643 \
  --checkpoint /path/to/jepa-ep300.pth.tar \
  --epochs 15

# Sex classification with SwiFT (random init)
beacon run --task sex --model swift \
  --dataset lepetitprince \
  --data-dir /storage/connectome/kimbo/ds003643

# Baseline comparison
beacon run --task sex --model pca_ridge \
  --dataset lepetitprince \
  --data-dir /storage/connectome/kimbo/ds003643
```

## Current SLURM Jobs

| Job ID | Task | Status |
|--------|------|--------|
| 68998 | brain_jepa sex classification | Running |
| 68999 | brain_jepa age regression | Running |
| 69000 | brain_jepa timeseries prediction | Running |

## Remaining Tasks

1. **Verify Brain-JEPA test results** - Waiting for SLURM jobs to complete
2. **SwiFT/NeuroMamba E2E tests** - Run similar tests for voxel-based models
3. **Foundation model config file** - Externalize checkpoint paths to YAML
4. **Tier 2 experiments** - Information-controlled comparison (ROI→Volume for SwiFT)

## Technical Notes

### Atlas Label Warning (Non-fatal)
```
UserWarning: After resampling the label image to the data image,
the following labels were removed: {385.0, 386.0, ...}
```
This occurs because the fMRI FOV doesn't fully cover all Schaefer400 atlas regions.
The ROIExtractor pads missing ROIs with zeros to maintain 450-dimensional output.

### GPU Memory Management
Checkpoint loading now uses `map_location='cpu'` to:
1. Avoid GPU OOM during deserialization
2. Allow multiple jobs to run concurrently
3. Let PyTorch handle GPU transfer after model construction
