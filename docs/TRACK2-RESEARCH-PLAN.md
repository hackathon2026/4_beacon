# Track 2 Research Plan: Small fMRI Dataset Fine-tuning for Brain Foundation Models

## Executive Summary

Brain Foundation Models (SwiFT, BrainJEPA, NeuroMamba)이 small fMRI dataset에서 overfitting으로 인해 chance level (0.5) 성능만 보이는 문제를 체계적으로 분석하고 해결하는 연구.

**Target Venue**: Nature Methods / Nature Communications
**Research Scope**: LP-FT + LoRA/PEFT 전략 종합 비교
**Model Priority**: NeuroMamba (1M) → BrainJEPA (~10M) → SwiFT (~50M)

---

## Model Parameter Sizes (Reference)

| Model | Params | Architecture | Input | Notes |
|-------|--------|--------------|-------|-------|
| **NeuroMamba** | 1M / 3M / 5M | Mamba SSM | Voxel patches | 가장 작음, 시작점 |
| **BrainJEPA** | ~10-50M | ViT (768 hidden) | ROI (450) | JEPA objective |
| **SwiFT** | ~20-100M | Swin 4D | Voxel (96³×T) | 158× fewer than TFF |

**실험 순서**: NeuroMamba 1M부터 시작 → 성공하면 다른 모델로 확장

---

## Part 1: Why This Research Matters (Impact)

### 1.1 The Fundamental Problem

**Observation (from current BEACON experiments):**
```
Model           Dataset         Task   N_train  Performance
-----------------------------------------------------------
SwiFT           LePetitPrince   Sex    ~89      BA = 0.50 (chance)
NeuroMamba      LePetitPrince   Sex    ~89      BA = 0.50 (chance)
BrainJEPA       LePetitPrince   Sex    ~89      BA = 0.50 (chance)
PCA-Ridge       LePetitPrince   Age    ~89      Train R²=1.0, Test R²=-0.37
```

Foundation models with millions of parameters are failing on datasets with < 100 subjects.

### 1.2 Why This Is Important

**Scientific Impact:**
1. **Neuroimaging Reality**: Most cognitive neuroscience studies have N=20-100
   - fMRI scanning is expensive ($500-1000/hour)
   - Naturalistic paradigms (movies, stories) require long sessions
   - Clinical populations are inherently small

2. **Foundation Model Promise vs Reality**:
   - Promise: "Pre-train once, fine-tune anywhere"
   - Reality: Fine-tuning fails when N < 100 for fMRI
   - Gap: No systematic study of optimal strategies for brain domain

3. **Field-wide Problem**:
   > "Overfitting is a major concern in fMRI analysis as brain signals of interest may be highly influenced by noise" — Frontiers in Neuroimaging (2022)

   > "Given the smaller sample size and sparser information density in fMRI datasets compared to ImageNet, learning in fMRI requires a stronger inductive bias" — Brain-JEPA (NeurIPS 2024)

**Practical Impact:**
- Provide actionable guidelines: "When you have N subjects, use X strategy"
- Enable Brain Foundation Model adoption in typical research settings
- Bridge the gap between CV/NLP advances and neuroimaging practice

### 1.3 Research Questions (Nature Methods Level)

**Central Question:**
> **How can we effectively adapt Brain Foundation Models to small neuroimaging datasets while preserving their generalization capacity?**

**Mechanistic Questions (for scientific depth):**

| Question | Why It Matters | Expected Insight |
|----------|----------------|------------------|
| At what N does full fine-tuning become viable? | Practical guideline | "Crossover at N≈50-100" |
| Does LP-FT's OOD advantage transfer to brain domain? | Validates CV→brain transfer | "Feature distortion also occurs in brain FM" |
| Why does linear probing alone fail for brain FM? | Mechanistic understanding | "Pretrained features not linearly decodable for demographics" |
| How does architecture affect optimal strategy? | Model-specific insights | "ROI models (BrainJEPA) may need different strategy than Voxel (SwiFT)" |
| What brain representations are preserved/lost during fine-tuning? | Neuroscience interpretation | "Which functional networks are affected by feature distortion?" |

**Brain-Specific Hypotheses (Novel Contribution):**

1. **Hypothesis A: Information Density Difference**
   - Brain FM pretrained on resting-state has different feature structure than vision FM
   - Naturalistic tasks (movie, speech) may require more adaptation than vision tasks
   - *Test*: Compare fine-tuning dynamics between brain and vision FM

2. **Hypothesis B: ROI vs Voxel Architecture Effect**
   - BrainJEPA (ROI) has implicit regularization from parcellation
   - SwiFT (Voxel) preserves spatial detail but more prone to overfitting
   - *Test*: Compare optimal N threshold between architectures

3. **Hypothesis C: Task-Specific Optimal Strategy**
   - Demographic tasks (sex, age) may be more "linear" in feature space
   - Cognitive tasks (emotion, language) may require more adaptation
   - *Test*: LP vs LP-FT performance difference across task types

### 1.4 Expected Contributions (Nature Methods Standard)

| Contribution | Type | Novelty |
|--------------|------|---------|
| Systematic empirical analysis of FM fine-tuning on small brain data | Empirical | First comprehensive study |
| Mechanistic explanation of failure modes | Theoretical | Connects CV theory to brain domain |
| Practical guidelines for neuroimaging community | Practical | "When to use what" decision tree |
| Open-source implementation integrated with BEACON | Resource | Reproducible, accessible |
| Insights on brain FM architecture effects | Scientific | Novel understanding |

---

## Part 2: Literature Foundation

### 2.1 Core Papers (Must Understand Deeply)

| Paper | Venue | Key Contribution | Relevance |
|-------|-------|------------------|-----------|
| Kumar et al. "Fine-Tuning can Distort Pretrained Features" | ICLR 2022 | LP-FT: +10% OOD over full FT | Foundation of our approach |
| NeurIPS 2024 NTK Analysis | NeurIPS 2024 | Why LP-FT works mathematically | Theoretical grounding |
| Hu et al. "LoRA" | ICLR 2022 | Low-rank adaptation | Small data solution |
| Liu et al. "DoRA" | ICML 2024 Oral | Improved LoRA | Potential best method |
| Brain-JEPA | NeurIPS 2024 Spotlight | Brain FM architecture | Target model |
| SwiFT | NeurIPS 2023 | 4D Swin Transformer for fMRI | Target model |

### 2.2 Key Findings from Literature

**From CV/NLP (already validated):**

| Finding | Source | Implication for Brain |
|---------|--------|----------------------|
| LP-FT: +2% ID, +10% OOD vs full FT | Kumar ICLR 2022 | Should test on brain data |
| LoRA: 0.01% params, matches full FT | Hu ICLR 2022 | Critical for N < 50 |
| Feature distortion from random head init | NeurIPS 2024 NTK | Explains current failures |
| LLRD preserves lower layer features | Empirical | Add to LP-FT |
| 1% pretraining data prevents forgetting | ICLR 2024 | Maybe mix with brain data? |

**From Neuroimaging (domain-specific):**

| Finding | Source | Implication |
|---------|--------|-------------|
| fMRI data has lower information density than ImageNet | Brain-JEPA | Need stronger regularization |
| SVM still competitive on small samples | PMC 2024 Review | Baseline comparison needed |
| Transfer learning works for tumor detection | PMC 2025 | Brain transfer possible |
| Data augmentation helps | Frontiers 2022 | Consider for future work |

### 2.3 Existing BEACON Documentation

Already have extensive documentation (need to build on, not reinvent):

- `docs/FINETUNING-STRATEGIES.md` (165KB): 30+ methods, theoretical background
- `docs/FINETUNING-IMPLEMENTATION-GUIDE.md` (533KB): Code, hyperparameters, v1-v4 iterations
- Implementation: `scripts/test_lp_ft*.py`, model `freeze_encoder` support

**Current Status:**
- LP-FT v1-v3 implemented and tested
- LP-FT v4 with LLRD in progress
- LoRA not yet implemented for brain models
- Systematic comparison not yet done

---

## Part 3: Research Methodology

### 3.1 Experimental Design

**Independent Variables:**

| Variable | Levels | Rationale |
|----------|--------|-----------|
| **Fine-tuning Strategy** | Full FT, Linear Probe, LP-FT, LoRA, LoRA+LP | Core comparison |
| **Dataset Size** | 16, 27, 50, 100, 200 (subsampling) | Learning curve |
| **Model Architecture** | BrainJEPA (ROI), SwiFT (Voxel), NeuroMamba (Voxel) | Architecture effect |
| **Task Type** | Sex (easy), Age (medium), Emotion (hard) | Task complexity |
| **LoRA Rank** | 4, 8, 16, 32 | Capacity vs regularization |

**Dependent Variables:**
1. **Test Balanced Accuracy / R²** (primary)
2. **Train-Test Gap** (overfitting indicator)
3. **Cross-dataset Transfer** (OOD generalization)
4. **Training Time** (practical consideration)

**Control Variables:**
- Random seed: 42
- CV: 5-fold
- Test split: 20% hold-out
- Epochs: 50 (or early stopping)
- Hardware: RTX A5000 24GB

### 3.2 Datasets for Experiments

| Dataset | N | Task | Role |
|---------|---|------|------|
| LePetitPrince | 112 | Sex, Age | Primary testbed |
| Narratives | 345 | Sex, Age | Larger comparison |
| Sherlock | 16 | Emotion | Very small N stress test |
| SONG | 27 | Sex | Small N test |
| Mr. Bean | 53 | Emotion | Medium N test |

### 3.3 Experiment Phases

**Phase 1: Reproduce the Problem (1 week)**
- Systematically document overfitting on all (model, dataset, task) combinations
- Quantify train-test gap
- Create baseline table

**Phase 2: LP-FT Validation (1-2 weeks)**
- Implement LP-FT properly with correct hyperparameters
- Test on all datasets
- Compare to Full FT and Linear Probe

**Phase 3: LoRA Implementation (2 weeks)**
- Implement LoRA for BrainJEPA, SwiFT, NeuroMamba
- Test rank sensitivity
- Compare to LP-FT

**Phase 4: Learning Curve Analysis (2 weeks)**
- Subsample datasets to N = 16, 27, 50, 100, 200
- Find crossover points between strategies
- Generate practical guidelines

**Phase 5: Cross-Dataset Transfer (1-2 weeks)**
- Train on Dataset A, test on Dataset B
- Evaluate OOD performance of each strategy
- Validate LP-FT's OOD advantage in brain domain

### 3.4 Expected Outputs

1. **Main Figure**: Performance vs Sample Size for each strategy
2. **Decision Tree**: "Given N and task type, use X strategy"
3. **Best Practices Table**: Hyperparameters for each regime
4. **Theoretical Connection**: Why LP-FT/LoRA work for brain data

---

## Part 4: Implementation Plan (Nature Methods Timeline)

### Phase 0: Immediate First Steps (This Week)

**Goal**: 지금 바로 시작할 수 있는 것들

| Task | Time | Output | Why First |
|------|------|--------|-----------|
| 1. Kumar et al. 2022 논문 정독 | 2시간 | 핵심 이론 이해 | 이론 기반 필요 |
| 2. 현재 overfitting 결과 정리 | 1시간 | Evidence table | 논문 Figure 1 소스 |
| 3. NeuroMamba 1M으로 1-epoch 테스트 | 30분 | 환경 확인 | 가장 작은 모델부터 |
| 4. LP-FT 코드 확인 (`test_lp_ft_v4.py`) | 1시간 | 코드 이해 | 구현 상태 파악 |

**오늘 해야 할 것:**
```bash
# 1. 현재 결과 확인
ls -la results/*.yaml | head -10

# 2. NeuroMamba 환경 확인
/scratch/connectome/kimbo/env/neuromamba/bin/python -c "import torch; print(torch.cuda.is_available())"

# 3. LP-FT 코드 상태 확인
head -50 scripts/test_lp_ft_v4.py
```

---

### Phase 1: Foundation Building (Week 1-2)

**Goal**: 문제를 체계적으로 증명하고 baseline 확보

| Week | Focus | Tasks | Deliverable |
|------|-------|-------|-------------|
| 1 | Problem Documentation | Full FT on NeuroMamba (1M, 3M, 5M) × LePetitPrince | "Table 1: Overfitting Evidence" |
| 1 | Literature Deep Dive | Kumar 2022, NeurIPS 2024 NTK 정독 | Annotated notes |
| 2 | LP-FT Baseline | LP-FT 구현 검증, hyperparameter 확인 | Working LP-FT |
| 2 | Initial Comparison | Full FT vs LP vs LP-FT on NeuroMamba | "Figure 2: LP-FT Advantage" |

**Success Criteria Week 2:**
- NeuroMamba LP-FT: Test BA > 0.55 (vs 0.50 chance)
- Train-Test gap < 15% (vs current >30%)

---

### Phase 2: Strategy Comparison (Week 3-4)

**Goal**: LP-FT vs LoRA 체계적 비교

| Week | Focus | Tasks | Deliverable |
|------|-------|-------|-------------|
| 3 | LoRA Implementation | HuggingFace PEFT로 NeuroMamba에 LoRA 추가 | Working LoRA code |
| 3 | Rank Sensitivity | LoRA rank 4, 8, 16, 32 테스트 | "Figure 3: Rank vs Performance" |
| 4 | Full Comparison | LP-FT vs LoRA (best rank) vs Full FT | "Table 2: Strategy Comparison" |
| 4 | Extend to BrainJEPA | 같은 실험을 BrainJEPA에 적용 | Cross-model validation |

**Implementation Notes:**
```python
# LoRA 구현 방향
from peft import LoraConfig, get_peft_model

config = LoraConfig(
    r=8,              # rank
    lora_alpha=16,    # scaling
    target_modules=["q_proj", "v_proj"],  # attention Q, V
    lora_dropout=0.1,
)
model = get_peft_model(neuromamba, config)
```

---

### Phase 3: Sample Size Analysis (Week 5-6)

**Goal**: N에 따른 optimal strategy 도출

| Week | Focus | Tasks | Deliverable |
|------|-------|-------|-------------|
| 5 | Subsampling | LePetitPrince → N=16, 27, 50, 100 subsamples | Subsampled datasets |
| 5 | Learning Curves | 각 N에서 Full FT, LP-FT, LoRA 실행 | "Figure 4: Performance vs N" |
| 6 | Crossover Analysis | 어떤 N에서 전략이 바뀌는가? | Decision boundaries |
| 6 | Practical Guidelines | Decision flowchart 제작 | "Figure 5: Decision Tree" |

**Expected Finding:**
```
N < 30:  LoRA (rank 4-8) > LP-FT > Full FT
30 < N < 100: LP-FT ≈ LoRA > Full FT
N > 100: LP-FT ≈ Full FT > LoRA (LoRA bottleneck)
```

---

### Phase 4: Mechanistic Understanding (Week 7-8)

**Goal**: Nature Methods 수준의 과학적 깊이

| Week | Focus | Tasks | Deliverable |
|------|-------|-------|-------------|
| 7 | Feature Analysis | CKA/RSA로 fine-tuning 전후 representation 비교 | "Figure 6: Feature Distortion" |
| 7 | Layer-wise Analysis | 어떤 layer가 가장 많이 변하는가? | Layer importance map |
| 8 | Brain Network Interpretation | 어떤 functional network의 feature가 보존/손실? | Neuroscience insight |
| 8 | OOD Generalization | Cross-dataset transfer 실험 | "Table 3: OOD Performance" |

**Mechanistic Analysis Methods:**
```python
# CKA (Centered Kernel Alignment) for feature comparison
from sklearn.metrics.pairwise import linear_kernel

def cka(X, Y):
    """Compare feature representations before/after fine-tuning"""
    K_X = linear_kernel(X)
    K_Y = linear_kernel(Y)
    # HSIC calculation...
```

---

### Phase 5: Paper Writing (Week 9-12)

**Goal**: Nature Methods submission-ready manuscript

| Week | Focus | Deliverable |
|------|-------|-------------|
| 9 | Figure Design | All main figures (5-6) drafted |
| 10 | Results Writing | Methods + Results sections |
| 11 | Introduction + Discussion | Full manuscript draft |
| 12 | Revision + Submission | Polished manuscript |

**Figure Outline:**
1. **Figure 1**: Problem overview - FM overfitting on small fMRI data
2. **Figure 2**: LP-FT vs Full FT comparison
3. **Figure 3**: LoRA rank sensitivity analysis
4. **Figure 4**: Performance vs Sample Size learning curves
5. **Figure 5**: Decision tree for strategy selection
6. **Figure 6**: Mechanistic - feature distortion visualization

---

### Immediate Action Items (오늘/내일)

1. **Read**: Kumar et al. 2022 "Fine-Tuning can Distort Pretrained Features"
2. **Document**: 현재 overfitting 결과를 표로 정리
3. **Test**: NeuroMamba 1M으로 LP-FT 1-epoch 실행
4. **Plan**: 다음 주 실험 일정 확정

---

## Part 5: Success Metrics

### 5.1 Research Success

| Metric | Target | Current |
|--------|--------|---------|
| Test Balanced Accuracy (Sex) | > 0.65 | 0.50 |
| Train-Test Gap | < 10% | > 30% |
| OOD Transfer Performance | > 0.55 | Unknown |
| Clear strategy recommendation | Yes | No |

### 5.2 Paper Components

| Component | Status |
|-----------|--------|
| Problem motivation | Clear (overfitting evidence) |
| Literature positioning | Strong (LP-FT, LoRA theory) |
| Experimental design | Defined |
| Expected contributions | Defined |
| Implementation | Partial (LP-FT exists) |

---

## Part 6: Key Risks & Mitigations

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| LP-FT doesn't help brain domain | Medium | High | Try LoRA, ensemble |
| LoRA implementation difficult | Low | Medium | Use PEFT library |
| No clear pattern emerges | Low | High | Focus on negative results paper |
| Compute limits | Low | Medium | Prioritize key experiments |

---

## Part 7: Verification Plan

### How to Verify Progress

1. **Weekly Check**: Compare test accuracy to chance (0.5 for binary)
2. **Train-Test Gap**: Should decrease with better strategies
3. **Cross-Validation Stability**: Standard deviation across folds should decrease
4. **Learning Curves**: Performance should improve with N, stabilize at some point

### End-to-End Test

```bash
# After implementing LP-FT properly:
python scripts/run_benchmark.py \
    --model brainjepa \
    --dataset lepetitprince \
    --task sex \
    --strategy lpft \
    --epochs 50

# Expected: Test BA > 0.60 (vs current 0.50)
```

---

## Summary: Research Roadmap

```
Week 1-2: Baselines & LP-FT
    │
    ├── Confirm overfitting problem
    ├── Validate LP-FT implementation
    └── Compare Full FT vs LP-FT
    │
Week 3-4: LoRA Implementation
    │
    ├── Add LoRA to brain models
    ├── Test rank sensitivity
    └── Compare to LP-FT
    │
Week 5-6: Learning Curve Analysis
    │
    ├── Subsample experiments
    ├── Find crossover points
    └── Create decision guidelines
    │
Week 7-8: OOD Generalization
    │
    ├── Cross-dataset transfer
    └── Validate OOD advantage
    │
    ▼
Paper Draft
```

---

## References

### Core Papers
- [Kumar et al. ICLR 2022 - Fine-Tuning can Distort Pretrained Features](https://arxiv.org/abs/2202.10054)
- [NeurIPS 2024 - Understanding LP-FT from NTK Perspective](https://proceedings.neurips.cc/paper_files/paper/2024/file/fcc22e5b7d5d2155d994da22d045f0a6-Paper-Conference.pdf)
- [Hu et al. ICLR 2022 - LoRA](https://arxiv.org/abs/2106.09685)
- [Brain-JEPA NeurIPS 2024](https://arxiv.org/abs/2409.19407)
- [SwiFT NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023)

### Reviews
- [Deep Learning in Neuroimaging: Overcoming Challenges](https://pmc.ncbi.nlm.nih.gov/articles/PMC9200984/)
- [Brain Foundation Models Survey 2025](https://arxiv.org/html/2503.00580v1)
- [LoRA Recycle CVPR 2025 - Few-shot Adaptability](https://openaccess.thecvf.com/content/CVPR2025/papers/Hu_LoRA_Recycle_Unlocking_Tuning-Free_Few-Shot_Adaptability_in_Visual_Foundation_Models_CVPR_2025_paper.pdf)
