# A. Benchmarking Methodology

> Status: Core papers identified
> Last Updated: 2025-01-04

## A1. ML/DL Benchmark 일반론

### Core Papers

| Paper | Year | Venue | Key Contribution |
|-------|------|-------|------------------|
| [ImageNet: A Large-Scale Hierarchical Image Database](https://ieeexplore.ieee.org/document/5206848) | 2009 | CVPR | "Sparked the deep learning revolution" - 15.3% top-5 error (AlexNet 2012) |
| [GLUE: A Multi-Task Benchmark and Analysis Platform](https://openreview.net/pdf?id=rJ4km2R5t7) | 2019 | ICLR | 9-task NLU benchmark, multi-task evaluation paradigm |
| [Deprecating Benchmarks: Criteria and Framework](https://arxiv.org/html/2507.06434) | 2024 | arXiv | When/how to deprecate outdated benchmarks |

### Key Principles (from literature)

1. **Good Benchmark Criteria**
   - Clear performance baselines enabling objective comparisons
   - Systematic evaluation of trade-offs (complexity, computation, performance)
   - Large scale (ImageNet: 1M+ images, GLUE: diverse NLU tasks)

2. **Common Pitfalls**
   - Outdated/flawed benchmarks persist as "de facto standards"
   - Static benchmarks quickly become outdated as models improve
   - Need for dynamic benchmarking mechanisms

3. **GLUE Design Principles**
   - Require models to share knowledge across tasks
   - Diverse text genres, sizes, and difficulties
   - "Generalizable NLU systems" as explicit goal

### Extended Reading

- [Challenges and Opportunities in NLP Benchmarking](https://www.ruder.io/nlp-benchmarking/) - Sebastian Ruder's comprehensive overview
- [ML Systems Benchmarking Textbook](https://mlsysbook.ai/contents/core/benchmarking/benchmarking.html)
- [DataPerf: Data-Centric ML Benchmarking](https://blog.research.google/2023/03/data-centric-ml-benchmarking-announcing.html)

---

## A2. NeuroImaging Benchmark

### What Makes a Good NeuroImaging Benchmark?

| Element | Requirement | BEACON Status |
|---------|-------------|---------------|
| **Standardized Preprocessing** | fMRIPrep or equivalent | Yes |
| **Multiple Datasets** | Cross-dataset generalization | 5 datasets |
| **Diverse Tasks** | Scalar + Timeseries | Sex, Age, Prosody, Features |
| **Clear Metrics** | Accuracy, Correlation, MSE | Defined |
| **Reproducibility** | Fixed splits, random seeds | CV=5, seed=42 |

### Gaps in Current NeuroImaging Benchmarks

1. Most are single-dataset evaluations
2. Limited to resting-state or simple tasks
3. No standardized comparison framework for foundation models
4. Naturalistic paradigms underrepresented

---

## A3. Reproducibility & Best Practices

### Key Resources

| Resource | Type | URL |
|----------|------|-----|
| COBIDAS | Guidelines | [OHBM Best Practices](https://www.humanbrainmapping.org/cobidas) |
| NeuroImaging Tools | Software | fMRIPrep, Nilearn, BIDS |
| OpenNeuro | Data Sharing | [openneuro.org](https://openneuro.org) |

### Checklist for Benchmark Papers

- [ ] Data publicly available (OpenNeuro, etc.)
- [ ] Preprocessing pipeline documented
- [ ] Code released (GitHub)
- [ ] Fixed train/test splits
- [ ] Random seed specified
- [ ] Multiple metrics reported
- [ ] Baseline comparisons included

---

## Questions to Answer

1. **Why is BEACON needed?**
   - Existing benchmarks (HCP, ABCD) focus on resting-state
   - No standardized naturalistic fMRI benchmark exists
   - Foundation models need diverse evaluation

2. **What makes BEACON unique?**
   - Naturalistic stimuli (movies, audiobooks)
   - Multiple languages (EN, CN, FR)
   - Both scalar and timeseries tasks
   - Pre-defined train/test splits

---

## Citation Format

```bibtex
@article{deng2009imagenet,
  title={ImageNet: A large-scale hierarchical image database},
  author={Deng, Jia and Dong, Wei and Socher, Richard and Li, Li-Jia and Li, Kai and Fei-Fei, Li},
  booktitle={CVPR},
  year={2009}
}

@inproceedings{wang2019glue,
  title={GLUE: A Multi-Task Benchmark and Analysis Platform for Natural Language Understanding},
  author={Wang, Alex and others},
  booktitle={ICLR},
  year={2019}
}
```
