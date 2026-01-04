# C. Datasets

> Status: Core papers identified for all 5 datasets
> Last Updated: 2025-01-04

## Overview

| Dataset | OpenNeuro ID | Stimulus | Subjects | Language | Key Paper |
|---------|--------------|----------|----------|----------|-----------|
| Le Petit Prince | ds003643 | Audiobook | 112 | EN/CN/FR | Li et al. 2022 |
| Forrest Gump | ds000113 | Movie | 15 | DE | Hanke et al. 2014 |
| Raiders | ds002345 | Movie | 11 | EN | Haxby Lab 2017 |
| Narratives | ds002345 | Stories | 345 | EN | Nastase et al. 2021 |
| SONG | ds005920 | Public Speaking | TBD | EN | TBD |

---

## C1. Le Petit Prince (LPPC-fMRI)

### Primary Paper

**Li, J., Bhattasali, S., Zhang, S. et al. "Le Petit Prince multilingual naturalistic fMRI corpus."** *Scientific Data* 9, 530 (2022).
- DOI: [10.1038/s41597-022-01625-7](https://www.nature.com/articles/s41597-022-01625-7)
- OpenNeuro: [10.18112/openneuro.ds003643.v2.0.0](https://openneuro.org/datasets/ds003643)

### Dataset Details

| Aspect | Details |
|--------|---------|
| **Subjects** | 49 EN + 35 CN + 28 FR = 112 total |
| **Stimulus** | "The Little Prince" audiobook (~90 min) |
| **Acquisition** | Multi-echo fMRI |
| **Annotations** | Time-aligned speech, word-by-word predictors |
| **Quality** | High tSNR, high inter-subject correlation |

### Unique Features

- **Multilingual**: Same story in 3 languages
- **Long stimulus**: ~90 min (vs. 6-12 min for other datasets)
- **Rich annotations**: Prosody, word features, NLP predictors

### Related Papers

| Paper | Focus |
|-------|-------|
| Original data descriptor | Li et al. 2022 (Sci Data) |
| LPP Multi-talker 7T | [2025 Sci Data](https://www.nature.com/articles/s41597-025-05158-7) - 7T extension |

### GitHub

- Data scripts: https://github.com/jixing-li/lpp_data

---

## C2. Forrest Gump (StudyForrest)

### Primary Paper

**Hanke, M. et al. "A high-resolution 7-Tesla fMRI dataset from complex natural stimulation with an audio movie."** *Scientific Data* 1, 140003 (2014).
- DOI: [10.1038/sdata.2014.3](https://www.nature.com/articles/sdata20143)
- OpenNeuro/OpenfMRI: ds000113

### Dataset Details

| Aspect | Details |
|--------|---------|
| **Subjects** | 20 (original), expanding |
| **Stimulus** | "Forrest Gump" movie + audio description |
| **Field Strength** | 7 Tesla (high resolution) |
| **Duration** | ~2 hours |
| **Auxiliary Data** | T1w, T2w, DTI, SWI, angiography |

### Extension Papers

| Paper | Year | Extension |
|-------|------|-----------|
| [Eye gaze recordings](https://www.nature.com/articles/sdata201692) | 2016 | Simultaneous fMRI + eye tracking |
| [Musical genres](https://f1000research.com/articles/4-174) | 2015 | Music perception 7T data |
| [Language annotations](https://pmc.ncbi.nlm.nih.gov/articles/PMC7921887/) | 2021 | German audio description annotations |

### Website

- https://www.studyforrest.org/

---

## C3. Raiders of the Lost Ark

### Primary Reference

**Haxby Lab (2017). "Raiders of the Lost Ark fMRI Dataset."** Dartmouth Brain Imaging Center.
- DOI: [10.1016/j.neuron.2011.08.026](https://doi.org/10.1016/j.neuron.2011.08.026) (Haxby et al. 2011)
- DataLad: datasets.datalad.org/labs/haxby/raiders

### Dataset Details

| Aspect | Details |
|--------|---------|
| **Subjects** | 11 (4F, mean age 24.6) |
| **Stimulus** | "Raiders of the Lost Ark" movie (~2 hours) |
| **Runs** | 8 runs × ~14.5 min each |
| **Scanner** | Philips 3T, 8-channel coil |
| **Resolution** | 0.938 × 0.938 × 1.0 mm (anatomical) |

### Key Use Cases

- **Hyperalignment** studies
- Cross-subject functional alignment
- Naturalistic movie paradigm validation

### GitHub

- https://github.com/HaxbyLab/raiders_data

---

## C4. Narratives Dataset

### Primary Paper

**Nastase, S.A. et al. "The 'Narratives' fMRI dataset for evaluating models of naturalistic language comprehension."** *Scientific Data* 8, 250 (2021).
- DOI: [10.1038/s41597-021-01033-3](https://www.nature.com/articles/s41597-021-01033-3)
- PMC: [PMC8479122](https://pmc.ncbi.nlm.nih.gov/articles/PMC8479122/)

### Dataset Details

| Aspect | Details |
|--------|---------|
| **Subjects** | 345 unique (891 scans) |
| **Stimulus** | 27 spoken stories (~4.6 hours total) |
| **Duration per story** | 3-56 minutes |
| **Collection period** | 7 years |
| **Labs** | Hasson Lab + Norman Lab (Princeton) |

### Unique Features

- **Largest naturalistic language fMRI dataset**
- Multiple story lengths and genres
- Ideal for language encoding models

---

## C5. SONG Dataset

### OpenNeuro Entry

**ds005920**: "A naturalistic fMRI dataset in response to public speaking"
- URL: https://openneuro.org/datasets/ds005920

### Details (TBD)

*Note: Need to investigate this dataset further for full paper citation.*

---

## Cross-Dataset Considerations for BEACON

### Harmonization Challenges

| Challenge | Solution |
|-----------|----------|
| Different TRs | Interpolation/resampling |
| Different resolutions | Standardize to MNI152 2mm |
| Different preprocessings | fMRIPrep for all |
| Different stimulus types | Task-specific evaluation |

### What Papers to Follow Up

1. **Each data descriptor paper** - For acquisition details
2. **Encoding model papers** - How researchers use the data
3. **Hyperalignment papers** - Cross-subject methods
4. **Language processing papers** - For annotation validation

---

## Citation Format

```bibtex
@article{li2022lepetitprince,
  title={Le Petit Prince multilingual naturalistic fMRI corpus},
  author={Li, Jixing and Bhattasali, Shohini and Zhang, Shulin and others},
  journal={Scientific Data},
  volume={9},
  pages={530},
  year={2022}
}

@article{hanke2014studyforrest,
  title={A high-resolution 7-Tesla fMRI dataset from complex natural stimulation with an audio movie},
  author={Hanke, Michael and Baumgartner, Florian J and Ibe, Pierre and others},
  journal={Scientific Data},
  volume={1},
  pages={140003},
  year={2014}
}

@article{nastase2021narratives,
  title={The "Narratives" fMRI dataset for evaluating models of naturalistic language comprehension},
  author={Nastase, Samuel A and Liu, Yun-Fei and Hillman, Hanna and others},
  journal={Scientific Data},
  volume={8},
  pages={250},
  year={2021}
}
```
