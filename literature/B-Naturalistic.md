# B. Naturalistic Neuroscience

> Status: Core papers identified
> Last Updated: 2025-01-04

## B1. Naturalistic vs Traditional Paradigms

### Definition

**Naturalistic stimuli**: Complex, continuous, real-world stimuli (movies, audiobooks, music) that engage multiple cognitive processes simultaneously, as opposed to controlled, isolated experimental conditions.

### Foundational Paper

| Paper | Year | Key Contribution |
|-------|------|------------------|
| [Hasson et al. (2004)](https://science.sciencemag.org/content/303/5664/1634) | 2004 | Introduced ISC for movie-watching fMRI |

> "Naturalistic stimuli such as longer movies and stories have emerged as a possibility to merge ecologically valid stimuli and laboratory settings to study human cognition." (Hasson et al., 2004)

### Why Naturalistic?

| Aspect | Traditional | Naturalistic |
|--------|-------------|--------------|
| **Stimulus** | Isolated, controlled | Complex, continuous |
| **Duration** | Seconds | Minutes to hours |
| **Cognitive Load** | Single process | Multiple interacting |
| **Ecological Validity** | Low | High |
| **Analysis** | GLM-based | ISC, encoding models |

---

## B2. Ecological Validity

### Definition

**Ecological validity**: The degree to which research findings can be generalized to real-world settings.

### Core Paper

| Paper | Year | Venue | Focus |
|-------|------|-------|-------|
| [Neuroimaging of learning and development: improving ecological validity](https://pmc.ncbi.nlm.nih.gov/articles/PMC6887532/) | 2019 | PMC | 4 approaches to improve validity |

### Four Approaches to Improve Ecological Validity

1. **Naturalistic stimuli and tasks**
   - Movies, stories, music instead of isolated stimuli

2. **Naturalistic settings**
   - Portable neuroimaging (fNIRS, mobile EEG)

3. **Lab + real-life integration**
   - Combine controlled measurements with real-world variables

4. **Stakeholder involvement**
   - Include end-users in research design

### Challenges

- Low ecological validity makes it hard to translate findings to real-life
- Need balance between experimental control and naturalistic richness

---

## B3. Inter-Subject Correlation (ISC)

### Definition

**ISC**: A data-driven method that quantifies the similarity of neural responses across participants by calculating correlations between corresponding time series.

### Core Papers

| Paper | Year | Venue | Contribution |
|-------|------|-------|--------------|
| [Hasson et al. (2004)](https://science.sciencemag.org/content/303/5664/1634) | 2004 | Science | Original ISC introduction |
| [Measuring shared responses using ISC](https://pmc.ncbi.nlm.nih.gov/articles/PMC6688448/) | 2019 | SCAN | Comprehensive tutorial |
| [ISC Toolbox](https://www.frontiersin.org/journals/neuroinformatics/articles/10.3389/fninf.2014.00002/full) | 2014 | Front Neuroinform | Software package |

### How ISC Works

```
Subject A time series: [x1, x2, x3, ..., xT]
Subject B time series: [y1, y2, y3, ..., yT]
                           ↓
              ISC = correlation(A, B)
                           ↓
           Average across all subject pairs
```

### Advantages

1. **No a priori model needed** - purely data-driven
2. **Works with complex stimuli** - movies, narratives, music
3. **Measures stimulus-driven reliability** - shared responses across subjects
4. **Cross-modality applicable** - fMRI, EEG, ECoG, fNIRS

### Sample Size Considerations

> "With 20 subjects, on average, the ISC statistics had converged close to a large sample ISC statistic with 130 subjects."

### ISC vs GLM Comparison

| Aspect | GLM | ISC |
|--------|-----|-----|
| Model requirement | Explicit task model | None |
| Stimulus type | Simple, controlled | Complex, naturalistic |
| Output | Beta weights | Correlation values |
| Interpretation | Task-related activation | Shared response reliability |

---

## B4. Temporal Receptive Windows

### Concept

Different brain regions have different "temporal receptive windows" - the timescale over which they integrate information.

| Region Type | Timescale | Example |
|-------------|-----------|---------|
| Sensory | Short (seconds) | A1, V1 - low-level features |
| High-order | Long (minutes) | TPJ, PFC - narrative integration |

### Key Papers

- Hasson et al. (2008) - Hierarchy of temporal receptive windows
- Lerner et al. (2011) - Time-scrambling experiments

---

## B5. Naturalistic Datasets Overview

| Dataset | Stimulus | Duration | Subjects |
|---------|----------|----------|----------|
| Le Petit Prince | Audiobook | ~90 min | 112 (EN+CN+FR) |
| Forrest Gump | Movie + Audio | ~2 hours | 15+ |
| Raiders | Movie | ~2 hours | 11 |
| Narratives | Stories | ~4.6 hours | 345 |

---

## Key Questions for BEACON

1. **Why naturalistic for benchmarking?**
   - Tests models on ecologically valid, complex cognition
   - Enables encoding/decoding of continuous features (prosody, semantics)

2. **What ISC tells us about model quality?**
   - If model captures shared variance, it captures stimulus-driven processing
   - Can use ISC as upper bound for prediction performance

---

## Citation Format

```bibtex
@article{hasson2004intersubject,
  title={Intersubject synchronization of cortical activity during natural vision},
  author={Hasson, Uri and Nir, Yuval and Levy, Ifat and Fuhrmann, Galit and Malach, Rafael},
  journal={Science},
  volume={303},
  pages={1634--1640},
  year={2004}
}

@article{nastase2019measuring,
  title={Measuring shared responses across subjects using intersubject correlation},
  author={Nastase, Samuel A and Gazzola, Valeria and Hasson, Uri and Keysers, Christian},
  journal={Social Cognitive and Affective Neuroscience},
  volume={14},
  pages={667--685},
  year={2019}
}
```
