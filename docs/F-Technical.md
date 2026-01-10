# F. Technical Methods

> Status: Core papers identified
> Last Updated: 2025-01-04

## F1. fMRIPrep Preprocessing

### Primary Paper

**Esteban, O., Markiewicz, C.J., Blair, R.W. et al. "fMRIPrep: a robust preprocessing pipeline for functional MRI."** *Nature Methods* 16, 111-116 (2019).
- DOI: [10.1038/s41592-018-0235-4](https://www.nature.com/articles/s41592-018-0235-4)
- Website: [fmriprep.org](https://fmriprep.org/)

### What fMRIPrep Does

**Minimal preprocessing**:
1. Motion correction
2. Field unwarping
3. Normalization (to MNI152)
4. Bias field correction
5. Brain extraction

### Key Features

| Feature | Benefit |
|---------|---------|
| **Analysis-agnostic** | Works for any downstream analysis |
| **Automatic adaptation** | Handles dataset idiosyncrasies |
| **Reproducible** | Containerized (Docker/Singularity) |
| **Multi-tool integration** | FSL, ANTs, FreeSurfer, AFNI |

### Validation

> "Validated on a diverse fMRI data collection comprising participants from 54 different studies in the OpenfMRI repository."

### Less Spatial Smoothness

fMRIPrep introduces less uncontrolled spatial smoothness than commonly used preprocessing tools.

### BEACON Usage

```bash
fmriprep /bids_dir /output_dir participant \
  --output-spaces MNI152NLin2009cAsym:res-2 \
  --fs-license-file /path/to/license.txt
```

---

## F2. Parcellation Atlases

### Schaefer Atlas (Cortical)

**Schaefer, A. et al. "Local-Global Parcellation of the Human Cerebral Cortex from Intrinsic Functional Connectivity MRI."** *Cerebral Cortex* 28(9), 3095-3114 (2018).
- DOI: [10.1093/cercor/bhx179](https://academic.oup.com/cercor/article/28/9/3095/3978804)
- GitHub: [ThomasYeoLab/CBIG](https://github.com/ThomasYeoLab/CBIG/tree/master/stable_projects/brain_parcellation/Schaefer2018_LocalGlobal)
- Nilearn: [schaefer_2018 atlas](https://nilearn.github.io/dev/modules/description/schaefer_2018.html)

#### Available Resolutions

| Parcels | Networks |
|---------|----------|
| 100 | 7 or 17 |
| 200 | 7 or 17 |
| **400** | 7 or 17 |
| 600 | 7 or 17 |
| 800 | 7 or 17 |
| 1000 | 7 or 17 |

#### BEACON Choice: 400 parcels, 17 networks

**Rationale**:
- Good balance between resolution and computational cost
- 17-network solution provides finer functional distinction
- Widely used in literature

#### Method

- **Gradient-weighted Markov Random Field (gwMRF)**
- Integrates local gradient + global similarity
- Trained on 1489 subjects

#### Network Labels (17-network)

1. Visual A/B
2. Somatomotor A/B
3. Dorsal Attention A/B
4. Salience/Ventral Attention A/B
5. Limbic A/B
6. Control A/B/C
7. Default A/B/C
8. Temporoparietal

---

### Tian Atlas (Subcortical)

For subcortical structures (not covered by Schaefer):

| Atlas | Regions | Coverage |
|-------|---------|----------|
| Tian 2020 | 50 | Subcortex (striatum, thalamus, etc.) |

#### BEACON: Schaefer400 + Tian50 = 450 ROIs

This combination provides whole-brain coverage for ROI-based models like Brain-JEPA.

---

## F3. Spatial Preprocessing

### For Voxel-based Models (SwiFT, NeuroMamba)

```python
from beacon.preprocessing import VoxelResampler

resampler = VoxelResampler(
    target_shape=(96, 96, 96),
    normalization_method="swift_znorm"
)
```

**Steps**:
1. Resample to 96×96×96 isotropic
2. Z-score normalization per volume
3. Optional: spatial smoothing

### For ROI-based Models (Brain-JEPA)

```python
from beacon.preprocessing import ROIExtractor

extractor = ROIExtractor(
    n_cortical_rois=400,  # Schaefer
    n_subcortical_rois=50  # Tian
)
```

**Steps**:
1. Apply parcellation masks
2. Extract mean timeseries per ROI
3. Z-score normalization per ROI

---

## F4. Quality Control

### Metrics to Check

| Metric | Threshold | Tool |
|--------|-----------|------|
| Framewise Displacement (FD) | < 0.5 mm | fMRIPrep |
| DVARS | Within 2 SD | fMRIPrep |
| tSNR | > 40 | Custom |
| ISC | Positive in expected regions | Custom |

### Exclusion Criteria

- Mean FD > 0.5 mm
- > 20% volumes with FD > 0.5 mm
- Major artifacts visible in visual QC

---

## F5. Statistical Considerations

### Multiple Comparisons

For voxelwise analyses:
- FDR correction (q < 0.05)
- Cluster-based thresholding

For ROI analyses:
- Bonferroni or FDR

### Effect Sizes

Report effect sizes, not just p-values:
- Cohen's d for group comparisons
- R² for regression
- Pearson r for correlation

---

## Key Technical Papers

| Topic | Paper |
|-------|-------|
| Preprocessing | Esteban et al. 2019 (fMRIPrep) |
| Parcellation | Schaefer et al. 2018 |
| Motion artifacts | Power et al. 2012 (FD/DVARS) |
| Physiological noise | Glover et al. 2000 (RETROICOR) |
| Normalization | Avants et al. 2011 (ANTs) |

---

## Questions for BEACON

1. **Smoothing or not?**
   - Voxel models: No smoothing (preserves spatial info)
   - ROI models: Inherent smoothing via averaging

2. **Which MNI template?**
   - MNI152NLin2009cAsym (fMRIPrep default)

3. **High-pass filtering?**
   - Standard: 0.01 Hz cutoff
   - Or include cosine regressors in model

---

## Citation Format

```bibtex
@article{esteban2019fmriprep,
  title={fMRIPrep: a robust preprocessing pipeline for functional MRI},
  author={Esteban, Oscar and Markiewicz, Christopher J and Blair, Ross W and others},
  journal={Nature Methods},
  volume={16},
  pages={111--116},
  year={2019}
}

@article{schaefer2018local,
  title={Local-global parcellation of the human cerebral cortex from intrinsic functional connectivity MRI},
  author={Schaefer, Alexander and Kong, Ru and Gordon, Evan M and others},
  journal={Cerebral Cortex},
  volume={28},
  number={9},
  pages={3095--3114},
  year={2018}
}
```
