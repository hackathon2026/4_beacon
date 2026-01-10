# D. Foundation Models for fMRI

> Status: Core papers identified
> Last Updated: 2025-01-04

## Overview

| Model | Year | Venue | Input | Key Innovation |
|-------|------|-------|-------|----------------|
| SwiFT | 2023 | NeurIPS | 4D Voxel | Swin Transformer for fMRI |
| Brain-JEPA | 2024 | NeurIPS Spotlight | ROI | JEPA + Gradient Positioning |
| NeuroMamba | 2025 | NeurIPS Workshop | 4D Voxel | Mamba backbone + autoregressive |

---

## D1. SwiFT: Swin 4D fMRI Transformer

### Primary Paper

**Kim, P., Kwon, J., Joo, S. et al. "SwiFT: Swin 4D fMRI Transformer."** *NeurIPS 2023*, pages 42015-42037.
- arXiv: [2307.05916](https://arxiv.org/abs/2307.05916)
- NeurIPS: [Proceedings](https://papers.nips.cc/paper_files/paper/2023/hash/8313b1920ee9c78d846c5798c1ce48be-Abstract-Conference.html)
- GitHub: [Transconnectome/SwiFT](https://github.com/Transconnectome/SwiFT)

### Key Contributions

1. **First 4D Swin Transformer for fMRI**
   - Extends Swin Transformer to 4D (3D spatial + time)
   - 4D window multi-head self-attention
   - Absolute positional embeddings

2. **End-to-end learning from volumes**
   - No manual feature engineering
   - Direct voxel-level input

3. **Pre-train and fine-tune framework**
   - Contrastive loss self-supervised pre-training
   - Transfer to downstream tasks

### Pre-training Data

| Dataset | Subjects |
|---------|----------|
| HCP | ~1,200 |
| ABCD | ~10,000 |
| UK Biobank | ~40,000 |

### Performance

Evaluated on sex, age, and cognitive intelligence prediction.

### Authors

Peter Kim, Junbeom Kwon, Sunghwan Joo, Sangyoon Bae, Donggyu Lee, Yoonho Jung, Shinjae Yoo, Jiook Cha, Taesup Moon

**Collaboration**: SNU M.IN.D Lab (Taesup Moon) + Connectome Lab (Jiook Cha)

---

## D2. Brain-JEPA

### Primary Paper

**Dong, Z., Li, R., Wu, Y. et al. "Brain-JEPA: Brain Dynamics Foundation Model with Gradient Positioning and Spatiotemporal Masking."** *NeurIPS 2024 Spotlight*.
- arXiv: [2409.19407](https://arxiv.org/abs/2409.19407)
- NeurIPS: [Proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/9c3828adf1500f5de3c56f6550dfe43c-Abstract-Conference.html)
- GitHub: [Eric-LRL/Brain-JEPA](https://github.com/Eric-LRL/Brain-JEPA)

### Key Contributions

1. **Joint-Embedding Predictive Architecture (JEPA)**
   - Predicts abstract representations (not raw inputs)
   - More robust to noise in fMRI

2. **Brain Gradient Positioning**
   - Functional coordinate system for parcellation
   - Enhanced positional encoding for ROIs

3. **Spatiotemporal Masking**
   - Tailored to fMRI's heterogeneous time-series patches
   - Addresses unique characteristics of brain data

### Input Format

- ROI-based (e.g., Schaefer400 + Tian50 = 450 ROIs)
- Shape: (batch, 450, T)

### Performance Claims

- SOTA on demographic prediction
- SOTA on disease diagnosis/prognosis
- SOTA on trait prediction
- Superior generalizability across ethnic groups

### Authors

Zijian Dong, Ruilin Li, Yilei Wu, Thuan Tinh Nguyen, Joanna Su Xian Chong, Fang Ji, Nathanael Ren Jie Tong, Christopher Li Hsian Chen, Juan Helen Zhou

---

## D3. NeuroMamba

### Primary Reference

**Choi, J., Park, D.K., Kwon, J., Yoo, S., Cha, J. "NeuroMamba: A State-Space Foundation Model for Functional MRI."** *NeurIPS 2025 Workshop on Foundation Models for Brain and Body*.
- OpenReview: [Forum](https://openreview.net/forum?id=kftg4lmQi8)

### Key Contributions

1. **Mamba backbone for fMRI**
   - Linear-time efficiency (vs quadratic for Transformers)
   - Enables whole-brain pre-training

2. **Autoregressive pre-training**
   - First successful autoregressive pre-training on full-resolution fMRI
   - Small spatiotemporal patches

3. **Adaptive background suppression**
   - Removes nuisance signals efficiently
   - Core efficiency bottleneck addressed

4. **Frequency-based positional encodings**
   - Handles anatomical variability across subjects

### Authors

Jubin Choi, David Keetae Park, Junbeom Kwon, Shinjae Yoo, Jiook Cha

---

## D4. Related Foundation Models

### Brain-Mamba (2024)

**Behrouz et al. "Brain-Mamba: Encoding Brain Activity via Selective State Space Models."** *CHIL 2024* (PMLR 248:233-250).
- Focus: Representation learning for neurological disease diagnosis
- Method: Selective state space models

### FST-Mamba (2024)

**"Hierarchical Spatio-Temporal State-Space Modeling for fMRI Analysis."**
- arXiv: [2408.13074](https://arxiv.org/abs/2408.13074)
- Focus: Dynamic functional network connectivity (dFNC)
- Method: Hierarchical spatiotemporal Mamba

### NeuroSTORM (2025)

**"Towards a general-purpose foundation model for fMRI analysis."**
- arXiv: [2506.11167](https://arxiv.org/abs/2506.11167)
- Scale: 28.65M fMRI frames, >9,000 hours, 50,000+ subjects
- Method: Mamba + shifted scanning strategy

---

## Comparison Table

| Model | Architecture | Input | Pre-training | Scale |
|-------|--------------|-------|--------------|-------|
| SwiFT | Swin Transformer | 4D Voxel (96³×T) | Contrastive | HCP+ABCD+UKB |
| Brain-JEPA | JEPA | ROI (450×T) | Predictive | Multi-site |
| NeuroMamba | Mamba SSM | 4D Voxel | Autoregressive | Multi-site |
| NeuroSTORM | Mamba | 4D Volume | Autoregressive | 50K+ subjects |

---

## Questions for BEACON

1. **Which model architecture is best for naturalistic fMRI?**
   - Transformers vs SSMs for long sequences
   - ROI vs Voxel inputs

2. **Pre-training data overlap with test sets?**
   - Need to verify no data leakage

3. **How to adapt for timeseries prediction?**
   - Encoding models require sequence-to-sequence
   - Wrapper modules needed

---

## Citation Format

```bibtex
@inproceedings{kim2023swift,
  title={SwiFT: Swin 4D fMRI Transformer},
  author={Kim, Peter and Kwon, Junbeom and Joo, Sunghwan and others},
  booktitle={NeurIPS},
  pages={42015--42037},
  year={2023}
}

@inproceedings{dong2024brainjepa,
  title={Brain-JEPA: Brain Dynamics Foundation Model with Gradient Positioning and Spatiotemporal Masking},
  author={Dong, Zijian and Li, Ruilin and Wu, Yilei and others},
  booktitle={NeurIPS},
  year={2024}
}

@inproceedings{choi2025neuromamba,
  title={NeuroMamba: A State-Space Foundation Model for Functional MRI},
  author={Choi, Jubin and Park, David Keetae and Kwon, Junbeom and Yoo, Shinjae and Cha, Jiook},
  booktitle={NeurIPS Workshop on Foundation Models for Brain and Body},
  year={2025}
}
```
