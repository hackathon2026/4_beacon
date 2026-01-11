# Brain-JEPA Fine-tuning Strategies: FT vs LP-FT on Sex Classification

**Date**: 2026-01-11
**Author**: Bogyeom Kim
**Status**: Experimental Analysis Report

---

## Executive Summary

This report analyzes the effectiveness of different fine-tuning strategies for Brain-JEPA, a self-supervised foundation model for fMRI, on a binary sex classification task. We compare four approaches: PCA Ridge baseline, training from scratch, standard fine-tuning (FT), and Linear Probe then Fine-tune (LP-FT). Contrary to findings in computer vision (Kumar et al., 2022), **LP-FT underperformed direct FT** in our neuroimaging transfer learning setting.

---

## 1. Results Summary

### 1.1 Performance Table

| Strategy | Balanced Accuracy | Accuracy | Training Time | Trainable Params |
|----------|------------------|----------|---------------|------------------|
| **FT (Fine-tune)** | **0.67** | 0.70 | 1500s | 86.8M |
| PCA Ridge (Baseline) | 0.58 | 0.60 | 48s | ~50 |
| LP-FT | 0.54 | 0.60 | 1073s | 3K → 86.8M |
| Scratch | 0.50 | 0.60 | 612s | 86.8M |
| *Chance Level* | *0.50* | *0.61* | - | - |

**Key Finding**: FT > Baseline > LP-FT ≈ Scratch ≈ Chance

### 1.2 Class Distribution

| Split | Female (0) | Male (1) | Total |
|-------|-----------|----------|-------|
| Train | 135 | 216 | 351 |
| Test | 36 | 54 | 90 |
| **Total** | **171 (39%)** | **270 (61%)** | **441** |

*Note: Imbalanced dataset (61% male). Chance accuracy = 0.61, chance balanced accuracy = 0.50.*

---

## 2. Experimental Setup

### 2.1 Model: Brain-JEPA

- **Architecture**: Vision Transformer (ViT-Base)
  - 12 transformer blocks
  - Hidden dim: 768
  - Total params: ~86M
- **Pretraining**: Joint-Embedding Predictive Architecture (JEPA)
  - Dataset: UK Biobank + HCP-Aging (resting-state fMRI)
  - Epochs: 300
  - Checkpoint: `jepa-ep300.pth.tar`
- **Input**: ROI time series (450 ROIs × T timepoints)
  - Schaefer 400 cortical + Tian 50 subcortical parcellation

### 2.2 Dataset: LePetitPrince-EN

- **Type**: Naturalistic fMRI (audiobook listening)
- **Subjects**: 49 unique subjects
- **Samples**: 441 (subject × run pairs, expand_runs=True)
- **Stimulus**: "The Little Prince" English audiobook (~90 min)
- **Source**: OpenNeuro ds003643

### 2.3 Task: Binary Sex Classification

- **Input**: Temporal mean of ROI time series (450-dim vector)
- **Output**: Binary label (Female=0, Male=1)
- **Metric**: Balanced Accuracy (primary), Accuracy (secondary)
- **Split**: Subject-level 80/20 train/test (39 train, 10 test subjects)

---

## 3. Fine-tuning Strategies

### 3.1 Scratch (Random Initialization)

Train the entire model from random weights without using pretrained features.

```
Encoder (random) → Head → Cross-Entropy Loss
     ↑                         |
     └─── Backprop ────────────┘
```

- **Purpose**: Lower bound; tests if architecture alone provides value
- **Settings**: 50 epochs, LR=1e-3, batch_size=4

### 3.2 FT (Standard Fine-tuning)

Initialize encoder from pretrained weights, then train all parameters jointly.

```
Encoder (pretrained) → Head → Cross-Entropy Loss
     ↑                            |
     └─── Backprop (all) ─────────┘
```

- **Purpose**: Leverage pretrained representations with full adaptation
- **Settings**: 50 epochs, LR=1e-4, batch_size=4

### 3.3 LP-FT (Linear Probe then Fine-tune)

Two-stage training following Kumar et al. (2022):

**Stage 1 - Linear Probing (LP)**:
```
Encoder (pretrained, FROZEN) → Head → Loss
                                ↑        |
                                └── Backprop (head only)
```

**Stage 2 - Fine-tuning (FT)**:
```
Encoder (pretrained, UNFROZEN) → Head → Loss
     ↑                                    |
     └─── Backprop (all) ────────────────┘
```

- **Purpose**: Prevent "feature distortion" by first learning a good head
- **Theoretical Basis**: Kumar et al. (2022) showed that in OOD transfer, direct FT can distort useful pretrained features. LP-FT preserves them by first training the head to align with frozen features.
- **Settings**:
  - Stage 1: 20 epochs, LR=1e-3, trainable params=3,074 (head + BatchNorm)
  - Stage 2: 30 epochs, LR=1e-4 (1/10 of Stage 1), all 86.8M params

### 3.4 PCA Ridge (Baseline)

Classical machine learning baseline without deep learning.

```
fMRI → Flatten → PCA (50 components) → Ridge Regression → Prediction
```

- **Purpose**: Non-neural baseline for comparison
- **Settings**: n_components=50, 5-fold CV for hyperparameter selection

---

## 4. Implementation Details

### 4.1 LP-FT Implementation

```python
def train_lpft(model, X_train, y_train, task, settings, device):
    """Two-stage LP-FT training (Kumar et al. 2022)."""

    # Build encoder and head
    encoder = model._encoder  # Pretrained ViT
    head = nn.Sequential(
        nn.BatchNorm1d(768),  # Added for LP stability
        nn.Linear(768, num_classes)
    )

    # === Stage 1: Linear Probing ===
    for param in encoder.parameters():
        param.requires_grad = False  # Freeze encoder

    optimizer = AdamW(head.parameters(), lr=1e-3)
    for epoch in range(20):
        with torch.cuda.amp.autocast():  # Mixed precision for FlashAttention
            features = encoder(X_batch)
            loss = criterion(head(features), y_batch)
        loss.backward()
        optimizer.step()

    # === Stage 2: Fine-tuning ===
    for param in encoder.parameters():
        param.requires_grad = True  # Unfreeze encoder

    optimizer = AdamW(
        list(encoder.parameters()) + list(head.parameters()),
        lr=1e-4  # 1/10 of Stage 1 LR
    )
    for epoch in range(30):
        # Same training loop with all params
```

### 4.2 Key Hyperparameters (from Kumar et al. 2022)

| Parameter | Value | Justification |
|-----------|-------|---------------|
| LP epochs | 20 | Sufficient for head convergence |
| FT epochs | 30 | Table 9 in paper: 10-50 range |
| LP LR | 1e-3 | Standard for linear probing |
| FT LR | 1e-4 | 1/10 of LP LR (paper recommendation) |
| Batch size | 8 | GPU memory constraint |

---

## 5. Results Analysis

### 5.1 Training Dynamics

#### Stage 1 (LP) - Loss Progression
| Epoch | Loss |
|-------|------|
| 1 | 0.63 |
| 5 | 0.26 |
| 10 | 0.11 |
| 15 | 0.10 |
| 20 | 0.08 |

*Observation: LP converged well, suggesting the frozen encoder features are learnable.*

#### Stage 2 (FT) - Loss Progression
| Epoch | Loss |
|-------|------|
| 1 | **1.19** |
| 5 | 0.34 |
| 10 | 0.19 |
| 15 | 0.25 |
| 20 | 0.13 |
| 30 | 0.03 |

*Critical Observation: Loss INCREASED from 0.08 → 1.19 when encoder was unfrozen.*

### 5.2 What Happened When LP-FT Failed?

The loss spike at Stage 2 is the key observation:

```
Stage 1 final loss: 0.08 (head trained on frozen encoder)
Stage 2 initial loss: 1.19 (encoder unfrozen)
```

**Observation**: The LP-trained head didn't generalize when the encoder started updating.

**Possible explanation**: The head became too specialized to the frozen encoder's exact feature distribution. When encoder weights changed, the head's learned mapping broke.

*Note: This is our interpretation of the loss dynamics, not a verified causal mechanism.*

### 5.3 Differences from Kumar et al. Setting

| Aspect | Kumar et al. (2022) | Our Experiment |
|--------|---------------------|----------------|
| Domain | Vision (ImageNet → OOD images) | Neuroimaging (rest → naturalistic fMRI) |
| LP-FT vs FT | LP-FT better | FT better |
| Pretrain data | ~14M images | ~5K subjects |
| Finetune data | Thousands+ | 351 samples |
| Result | LP-FT prevents feature distortion | LP-FT underperformed |

**Key differences** that might explain the different outcomes:
1. Much smaller pretraining and finetuning datasets
2. Different modality (fMRI vs natural images)
3. Potentially larger domain shift (resting-state → naturalistic)

*We cannot determine which factor(s) caused the difference.*

---

## 6. Interpretation and Implications

### 6.1 Possible Explanations (Hypotheses)

We consider two hypotheses for why LP-FT failed:

**Hypothesis A: Domain Gap**
- Resting-state fMRI (pretraining) vs naturalistic fMRI (task) may be very different
- Resting-state: spontaneous activity, default mode network
- Naturalistic: stimulus-driven, language/attention networks
- *Problem*: We have no way to quantify this "domain gap"

**Hypothesis B: Dataset Size**
- 351 finetuning samples may be too small for LP-FT
- LP stage may overfit to frozen features with limited data
- *Problem*: We can't test "what if we had more data" - naturalistic datasets are inherently small

**Honest conclusion**: We don't know which hypothesis is correct, or if both contribute.

### 6.2 What We Know vs. What We're Speculating

This section explicitly separates empirical findings from post-hoc interpretations.

#### Empirical Facts (Observed)

| Finding | Evidence |
|---------|----------|
| FT > LP-FT on this task | 0.67 vs 0.54 balanced accuracy |
| LP-FT > Scratch | 0.54 vs 0.50 (marginal) |
| Stage 2 loss spike | 0.08 → 1.19 when encoder unfroze |
| LP stage converged | Loss decreased 0.63 → 0.08 |

#### Post-hoc Interpretations (Speculation)

We proposed two hypotheses for LP-FT's failure:

1. **Domain gap hypothesis**: Resting-state → naturalistic fMRI shift is too large
2. **Data size hypothesis**: 351 finetuning samples is too small for LP-FT

**Honest assessment**: We cannot distinguish between these hypotheses with current data.

- **Domain gap**: We have no quantitative measure of "domain shift" between resting-state and naturalistic fMRI. This is post-hoc interpretation, not verified.
- **Data size**: Naturalistic fMRI datasets are inherently small. We cannot easily test "what if we had more data?"

#### Why Validation Is Difficult

| Proposed Experiment | Problem |
|---------------------|---------|
| Data size ablation (10%, 50%) | 351 samples is already small. 35 samples would be meaningless. |
| Add more datasets (Narratives, etc.) | Introduces confounds: different stimuli, scanners, subjects. Can't isolate data size effect. |
| Quantify domain shift | No established metric for resting→task fMRI domain gap in literature (to our knowledge). |

### 6.3 Pragmatic Recommendation

Given the constraints of naturalistic fMRI research:

1. **Datasets are small by nature** - fMRI is expensive, naturalistic paradigms are rare
2. **We can't easily get more data** - this is a fundamental constraint, not a solvable problem
3. **We observed FT > LP-FT** - this is an empirical fact in our setting

**Therefore: Just use FT.**

We don't know *why* FT works better. It could be domain gap, data size, or something else entirely. But given current constraints, FT is the pragmatic choice for naturalistic fMRI foundation models.

### 6.4 Limitations

1. **Single dataset**: Only tested on LePetitPrince-EN
2. **Single task**: Only sex classification (a relatively static trait)
3. **Limited hyperparameter search**: Used Kumar et al. defaults without tuning
4. **Small test set**: 10 subjects (90 samples) limits statistical power
5. **Causal mechanism unknown**: We don't know why LP-FT failed, only that it did
6. **No domain shift quantification**: "Large domain gap" is interpretation, not measurement

---

## 7. Conclusions

### What We Know (Empirical)

1. **FT outperforms LP-FT for Brain-JEPA on sex classification** (0.67 vs 0.54 balanced accuracy)

2. **Pretrained Brain-JEPA provides value over training from scratch** (0.67 vs 0.50), but only with direct FT

3. **PCA Ridge baseline (0.58) is competitive**, suggesting simple models may suffice for static trait prediction

4. **LP-FT's Stage 2 shows loss spike**, indicating the LP-trained head doesn't generalize when encoder unfreezes

### What We Don't Know (Uncertainty)

1. **Why LP-FT failed**: Domain gap? Data size? Hyperparameters? We can't isolate the cause.

2. **Whether LP-FT would work with more data**: Plausible hypothesis, but untestable with current resources.

3. **How to quantify fMRI domain shift**: No established method to measure resting→naturalistic gap.

### Practical Recommendation

```
For naturalistic fMRI with foundation models:
  → Use direct FT (not LP-FT)
  → This is a pragmatic choice given current constraints
  → We don't know why, but it works better in our setting
```

This recommendation may change if:
- Larger naturalistic datasets become available
- Methods to quantify fMRI domain shift are developed
- LP-FT hyperparameters are systematically optimized for neuroimaging

---

## References

1. Kumar, A., Raghunathan, A., Jones, R.M., Ma, T., & Liang, P. (2022). Fine-tuning can distort pretrained features and underperform out-of-distribution. *ICLR 2022*.

2. Chen, Z., et al. (2024). Brain-JEPA: Brain Dynamics Foundation Model with Gradient Positioning and Spatiotemporal Masking. *arXiv:2409.19407*.

3. LePetitPrince dataset: OpenNeuro ds003643

---

## Appendix: Raw Results

### A.1 PCA Ridge Baseline
```yaml
metrics:
  accuracy: 0.60
  balanced_accuracy: 0.58
cv_results:
  mean_balanced_accuracy: 0.675
  std_balanced_accuracy: 0.078
```

### A.2 Brain-JEPA Scratch
```yaml
metrics:
  accuracy: 0.60
  balanced_accuracy: 0.50
settings:
  epochs: 50
  lr: 0.001
```

### A.3 Brain-JEPA FT
```yaml
metrics:
  accuracy: 0.70
  balanced_accuracy: 0.67
settings:
  epochs: 50
  lr: 0.0001
checkpoint: jepa-ep300.pth.tar
```

### A.4 Brain-JEPA LP-FT
```yaml
metrics:
  accuracy: 0.60
  balanced_accuracy: 0.54
settings:
  lp_epochs: 20
  lp_lr: 0.001
  ft_epochs: 30
  ft_lr: 0.0001
checkpoint: jepa-ep300.pth.tar
```
