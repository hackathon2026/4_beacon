# E. Tasks, Losses & Metrics

> Status: Core papers identified
> Last Updated: 2025-01-04

## E1. Encoding Models (Stimulus → fMRI)

### Definition

**Encoding model**: Predicts brain activity (fMRI) from stimulus features. "Given the stimulus, what will the brain do?"

### Key Tutorial

**Nunez-Elizalde, A.O. et al. "The Voxelwise Encoding Model framework: A tutorial introduction."** *Imaging Neuroscience* (2024).
- DOI: [10.1162/imag_a_00575](https://direct.mit.edu/imag/article/doi/10.1162/imag_a_00575/128936)

### Core Methods

| Method | Description | Use Case |
|--------|-------------|----------|
| Ridge Regression | L2-regularized linear | Standard baseline |
| Banded Ridge | Different regularization per feature group | Multi-modal features |
| Sparse (Lasso) | L1-regularized | Feature selection |

### Scalability Paper

**Dupré la Tour, T. et al. "Scaling up ridge regression for brain encoding."** (2024)
- arXiv: [2403.19421](https://arxiv.org/html/2403.19421v1)
- Challenge: 10⁵ voxels per dataset
- Solution: Efficient ridge regression at scale

---

## E2. Decoding Models (fMRI → Stimulus)

### Definition

**Decoding model**: Predicts stimulus features from brain activity. "Given the brain activity, what was the stimulus?"

### Seminal Paper

**Miyawaki, Y. et al. "Visual image reconstruction from human brain activity."** *Neuron* (2008).
- Nilearn tutorial: [Encoding models example](https://nilearn.github.io/dev/auto_examples/02_decoding/plot_miyawaki_encoding.html)

### BEACON Tasks

| Task | Type | Target |
|------|------|--------|
| Sex Classification | Decoding | Binary label |
| Age Regression | Decoding | Continuous value |
| Prosody Prediction | Encoding | Timeseries (pitch, intensity) |
| Word Features | Encoding | Timeseries (semantic features) |

---

## E3. Timeseries Prediction Losses

### The Challenge

For timeseries prediction (e.g., prosody from fMRI):
- Target is continuous, potentially sparse
- Need to handle variable-length sequences
- May have different temporal resolutions

### Loss Functions

| Loss | Formula | Properties |
|------|---------|------------|
| **MSE** | `(y - ŷ)²` | Standard, sensitive to outliers |
| **MAE (L1)** | `|y - ŷ|` | Robust to outliers |
| **Huber** | MSE if small, MAE if large | Best of both |
| **Correlation Loss** | `1 - corr(y, ŷ)` | Scale-invariant |

### Key Finding

> "The absolute loss function versus the standard squared loss leads to significantly better predictive performance for regularization methods in almost all cases."

### Sparse Regression

For sparse targets (many zeros), consider:

| Method | Description |
|--------|-------------|
| **Lasso (L1)** | Enforces sparsity in coefficients |
| **Elastic Net** | L1 + L2 combination |
| **k-support norm** | Sparse with grouping |

### Recommended for BEACON Timeseries

1. **Primary**: Correlation (scale-invariant, interpretable)
2. **Secondary**: MSE (standard comparison)
3. **For sparse targets**: Consider weighted loss or focal loss

---

## E4. Metrics

### Classification (Sex)

| Metric | Description | When to Use |
|--------|-------------|-------------|
| **Accuracy** | Correct / Total | Balanced classes |
| **Balanced Accuracy** | Mean of per-class accuracy | Imbalanced classes |
| **AUC-ROC** | Area under ROC curve | Probability outputs |
| **F1** | Harmonic mean of P & R | Imbalanced classes |

### Regression (Age)

| Metric | Description | When to Use |
|--------|-------------|-------------|
| **MSE** | Mean squared error | Standard |
| **MAE** | Mean absolute error | Robust |
| **R²** | Variance explained | Interpretability |
| **Pearson r** | Correlation | Scale-invariant |

### Timeseries (Prosody, Features)

| Metric | Description | When to Use |
|--------|-------------|-------------|
| **Pearson r** | Per-timepoint correlation | Primary metric |
| **MSE** | Per-timepoint error | Secondary |
| **Segment-wise r** | Correlation per segment | Long sequences |
| **DTW distance** | Dynamic time warping | Shifted predictions |

---

## E5. Cross-Validation Strategies

### BEACON Protocol

```
Data: 100%
├── Test: 20% (held out)
└── Train Pool: 80%
    └── 5-fold CV
        ├── Fold 1: Train 64% / Val 16%
        ├── Fold 2: Train 64% / Val 16%
        └── ...
```

### Subject-Level Split (Important!)

For fMRI, always split by **subject**, not by sample:
- All runs from one subject go to same split
- Prevents data leakage from subject-specific patterns

### Random Seed

`random_state=42` for reproducibility

---

## Key Papers for Deep Dive

### Regularization

| Paper | Focus |
|-------|-------|
| [Sparse spatial linear regression](https://link.springer.com/chapter/10.1007/978-3-642-12842-4_24) | Spatial priors for fMRI |
| [Fast L1-regularized estimation](https://link.springer.com/article/10.1007/s12021-020-09489-1) | Scalable Lasso |
| [k-support norm for fMRI](https://pubmed.ncbi.nlm.nih.gov/25861834/) | Improved sparsity |

### Nonlinear Models

| Paper | Focus |
|-------|-------|
| [V-SPAM encoding](https://pmc.ncbi.nlm.nih.gov/articles/PMC3329873/) | Sparse additive nonparametric |
| Deep encoding models | Neural network encoders |

---

## Questions for BEACON

1. **Which loss for prosody prediction?**
   - Correlation loss (scale-invariant) vs MSE
   - Consider Huber for robustness

2. **How to handle sparse word features?**
   - Weighted loss for rare events
   - Focal loss adaptation

3. **Evaluation at different temporal scales?**
   - Per-TR correlation
   - Segment-wise correlation (e.g., per sentence)

---

## Citation Format

```bibtex
@article{nunez2024vem,
  title={The Voxelwise Encoding Model framework: A tutorial introduction},
  author={Nunez-Elizalde, Alexander O and others},
  journal={Imaging Neuroscience},
  year={2024}
}

@article{miyawaki2008visual,
  title={Visual image reconstruction from human brain activity},
  author={Miyawaki, Yoichi and others},
  journal={Neuron},
  year={2008}
}
```
