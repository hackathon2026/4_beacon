# E11 Timeseries Task Implementation

**Date**: 2025-12-26
**Status**: DONE
**Phase**: Beta Phase

## Objective

Implement `TimeseriesTask` for predicting continuous signals (prosody, linguistic features) from fMRI timeseries data. This is a key task type for evaluating brain-stimulus alignment.

## Key Challenges

### 1. Temporal Resolution Mismatch
- fMRI: TR = 2.0 seconds (0.5 Hz)
- Prosody annotation: 10ms resolution (100 Hz)
- Ratio: **200x difference** in temporal resolution

### 2. HRF Delay
- Hemodynamic response lags ~5 seconds behind stimulus
- Need to shift target backward to align with brain response

### 3. Run-Section Mapping
- Different languages use different BIDS run numbering:
  - EN: runs 15-23 → sections 1-9
  - CN: runs 04-12 → sections 1-9
  - FR: runs 01-09 → sections 1-9
- Fixed `LePetitPrinceDataset` to map run numbers to story sections

## Implementation Details

### Files Created/Modified

1. **`beacon/tasks/timeseries.py`** (NEW)
   - `TimeseriesTask` class with registry decorator
   - Annotation loaders for prosody.csv and word_information.csv
   - TR alignment function with HRF delay compensation
   - Targets: f0 (pitch), intensity, logfreq

2. **`beacon/datasets/lepetitprince.py`** (MODIFIED)
   - Added run-to-section mapping
   - Metadata now includes `section`, `run`, `tr`, `runs_loaded`
   - Supports section-based indexing (run=1 → first section)

3. **`beacon/tasks/__init__.py`** (MODIFIED)
   - Exported `TimeseriesTask`

### Available Targets (Le Petit Prince)

| Target | Source | Resolution | Description |
|--------|--------|------------|-------------|
| f0 | prosody.csv | 10ms | Pitch in Hz |
| intensity | prosody.csv | 10ms | Loudness in dB |
| logfreq | word_information.csv | word-level | Word frequency |

## E2E Test Results

```
Dataset: Le Petit Prince (EN, section 1)
Subjects: 3 (sub-EN057, sub-EN058, sub-EN059)
Model: PCA(50) + Ridge(100)

Data shapes:
- X: (846, 486180) = 282 TRs × 3 subjects, 73×90×74 voxels
- y: (846,) = f0 values aligned to TRs

Results:
- Correlation: 0.0858
- MSE: 72509.59
```

The low correlation is expected:
1. Only 3 subjects for train/test
2. Whole-brain features (not auditory ROI)
3. Challenging task (TR=2s vs 10ms annotation)

## Code Example

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import TimeseriesTask

# Load section 1 data
dataset = LePetitPrinceDataset(
    data_dir='/path/to/ds003643',
    language='EN',
    run=1  # section 1
)

# Create f0 prediction task
task = TimeseriesTask(
    dataset=dataset,
    target='f0',
    annotation_dir='/path/to/annotation/EN',
    hrf_delay=5.0,  # seconds
)

# Prepare data
X, y = task.prepare_data()
# X: (n_subjects * n_TRs, n_voxels)
# y: (n_subjects * n_TRs,)
```

## Next Steps

1. **R07 (Temporal Resolution Alignment)**: Investigate better alignment methods
   - Convolution with HRF kernel instead of simple shift
   - Multi-lag models
   - Deconvolution approaches

2. **R08 (ROI-based Prediction)**: Use auditory cortex ROIs
   - Tonotopic regions for f0
   - Primary auditory cortex for intensity

3. **More subjects**: Run with all EN subjects (49) for realistic baseline

## Related Research

- Added R07 (Temporal Resolution) and R08 (ROI Prediction) to `04-Ideas/execution-plan.md`
