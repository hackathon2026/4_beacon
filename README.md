# BEACON

**B**enchmark for **E**cological **A**ssessment of **C**ognitive/**O**perative **N**eural function

A benchmark platform for evaluating brain foundation models on naturalistic fMRI data.

## Installation

```bash
# Development installation
pip install -e .

# With deep learning dependencies
pip install -e ".[deep]"

# With all dependencies (dev + deep)
pip install -e ".[all]"
```

## Quick Start

```bash
# Check installation
beacon --version

# Run a benchmark (Alpha milestone)
beacon run --benchmark BM-SEX --model ridge --dataset narratives
```

## Project Status

**Current Phase**: Alpha (E01-E10)

- [x] E01: Project structure
- [ ] E02: BaseDataset interface
- [ ] E03: NarrativesDataset implementation
- [ ] E04-E10: In progress...

## Key Features

### 2-Axis Task Taxonomy

| Axis | Levels |
|------|--------|
| **Output Type** | Scalar → Timeseries → Event |
| **Target Complexity** | Demographic → Perceptual → Semantic → Affective → Narrative |

### Datasets (Planned)

1. **Narratives** - Audio stories (Nastase et al., 2021)
2. **Sherlock** - Movie watching (Chen et al., 2017)
3. **Emo-FilM** - Emotion tracking (30 subjects, 14 films)
4. **Horikawa 2020** - 27 emotion categories
5. **TBD** - Collaboration dataset

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black beacon/ tests/
ruff check beacon/ tests/
```

## License

MIT

## Citation

```bibtex
@software{beacon2025,
  title={BEACON: Benchmark for Ecological Assessment of Cognitive/Neural function},
  author={Kim, Bogyeom},
  year={2025},
  url={https://github.com/Transconnectome/beacon-benchmark}
}
```
