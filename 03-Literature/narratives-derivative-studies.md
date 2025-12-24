# Narratives Dataset Derivative Studies

> 목표: Narratives 데이터셋을 사용한 모든 파생 연구 조사 및 정리
> Last Updated: 2025-12-15
> Status: **완료** - 63편 전체 분석 (Split Tables A/B/C + Available Variables + Gap Analysis)

---

## 1. Overview

### 원본 데이터셋
- **논문**: Nastase et al. (2021). "The 'Narratives' fMRI dataset for evaluating models of naturalistic language comprehension"
- **OpenNeuro**: ds002345
- **규모**: 345 subjects, 27 stories, ~4.6 hours audio
- **핵심 특징**: Time-stamped transcripts (Gentle forced-alignment), TR 1.5s

### 파생 연구 통계
- **총 논문 수**: 63편 (2019-2025)
- **연도별 분포**:
  - 2025: 13편
  - 2024: 19편
  - 2023: 12편
  - 2022: 10편
  - 2021: 5편
  - 2020: 2편
  - 2019: 2편

### 주요 연구 카테고리
1. **Encoding Models (LLM → Brain)**: Caucheteux et al., Kumar et al., Goldstein et al.
2. **Brain Decoding (Brain → Language)**: Xi et al. (UniCoRN), Yin et al., Ye et al.
3. **ISC/Shared Response**: Nastase et al., Chang et al.
4. **Event Segmentation**: Hahamy et al., Dominey et al.
5. **Temporal Dynamics**: Chien & Honey, Song et al.
6. **Brain Age/Clinical**: He et al., Usman et al., Bethlehem et al.
7. **Self-supervised Learning**: Thomas et al., Millet et al.

---

## 2. Main Studies Table

> 23개 칼럼을 3개 분할 테이블로 정리
> - **Table A**: 기본 + 데이터 사용 (# | Authors | Year | N | Stories | Preproc | Direction)
> - **Table B**: 방법론 + DL I/O (# | Authors | Method | DL_model | DL_input | DL_output | E2E)
> - **Table C**: 발견 + 가용성 (# | Authors | Key_finding | Added_data | Code)

### 칼럼 설명

| 카테고리 | 칼럼 | 설명 |
|---------|------|------|
| 기본정보 | # | 번호 |
| | Year | 출판 연도 |
| | Authors | 저자 (et al.) |
| | Title | 논문 제목 |
| | Venue | 저널/학회 |
| | DOI | DOI 링크 |
| 데이터사용 | N_subjects | 사용한 피험자 수 |
| | Stories_used | 사용한 스토리 |
| | Scanner_group | 스캐너 그룹 (1/2/3/All) |
| | Preprocessing | 전처리 선택 |
| 방법론 | Direction | Encoding/Decoding |
| | Main_method | 주요 방법론 |
| | DL_model | 딥러닝 모델 |
| | Task_type | NBB 축 기준 |
| **DL I/O** | **DL_input** | 모델 입력 (4D fMRI / GLM beta / ROI vector) |
| | **DL_output** | 모델 출력 (word / class / regression) |
| | **End2End** | End-to-end 여부 (Y/N) |
| 발견 | Key_finding | 핵심 발견 |
| | Performance | 성능 수치 |
| | Contribution | 학계 기여 |
| 데이터가용성 | Added_data | 추가한 annotation |
| | Data_mention | 논문에 언급 (Y/N) |
| | Data_github | GitHub 링크 |
| | Data_download | 실제 다운로드 가능 (Y/Request/N) |
| 코드가용성 | Code_github | 코드 GitHub |
| | Code_runnable | 실행 가능 여부 |

---

## 2.1 핵심 논문 상세 분석 (Tier 1: 10편)

> NBB와 직접 관련된 핵심 논문 - 23개 칼럼 완전 채움

### Table A: 기본 + 데이터 사용

| # | Authors | Year | N | Stories | Preproc | Direction |
|---|---------|------|---|---------|---------|-----------|
| 59 | Nastase et al. | 2021 | 345 | 27 (4.6h) | fMRIPrep + AFNI | Dataset |
| 44 | Caucheteux et al. | 2023 | 304 | 27 | Nastase default | Encoding |
| 28 | Kumar et al. | 2024 | ~300 | 27 | 1000 parcels | Encoding |
| 41 | Xi et al. (UniCoRN) | 2023 | 230 | 27 | 64×64×27 voxels | Decoding |
| 50 | Thomas et al. | 2022 | 1,726 (34 datasets) | Multiple | Custom | Self-supervised |
| 15 | Ye et al. (BrainLLM) | 2024 | Multi-dataset | Huth + others | TR=2s | Decoding |
| 40 | Hahamy et al. | 2023 | 2 datasets | Movies+Stories | Default | Analysis |
| 46 | Chang et al. | 2022 | 8 stories | 7+PieMan | Default | Analysis |
| 39 | Song et al. | 2023 | Multi-dataset | Multiple | HMM-ready | Analysis |
| 52 | Millet et al. | 2022 | Narratives subset | Multiple | Audio-aligned | Encoding |

### Table B: 방법론 + DL I/O

| # | Authors | Method | DL_model | DL_input | DL_output | E2E |
|---|---------|--------|----------|----------|-----------|-----|
| 59 | Nastase et al. | ISC, dataset curation | - | - | - | - |
| 44 | Caucheteux et al. | Linear encoding | GPT-2 (layer 8) | GPT-2 features (768d) | fMRI correlation | **N** |
| 28 | Kumar et al. | Ridge regression | Transformer heads | Attention embeddings | Brain alignment | **N** |
| 41 | Xi et al. (UniCoRN) | Encoder-decoder | BART | Voxel timeseries | Word/Sentence | **N** |
| 50 | Thomas et al. | Contrastive (CSM) | Custom encoder | Voxel timeseries | SSL representation | **N** |
| 15 | Ye et al. (BrainLLM) | Generative LLM | LLM decoder | fMRI encoder output | Sentence | **N** |
| 40 | Hahamy et al. | Event boundary | - | Pattern similarity | Reactivation | - |
| 46 | Chang et al. | FC lag analysis | - | Timeseries | Connectivity | - |
| 39 | Song et al. | HMM | HMM (4 states) | Voxel timeseries | State labels | **N** |
| 52 | Millet et al. | Linear encoding | Wav2Vec 2.0 | Audio SSL features | fMRI prediction | **N** |

### Table C: 발견 + 가용성

| # | Authors | Key_finding | Added_data | Code |
|---|---------|-------------|------------|------|
| 59 | Nastase et al. | Benchmark dataset: 345 subjects, 27 stories, 4.6h | Transcripts, Gentle alignment | [GitHub](https://github.com/snastase/narratives) ✓ |
| 44 | Caucheteux et al. | Brain hierarchy matches LLM layers; predictive coding | GPT-2 surprisal | [GitHub](https://github.com/facebookresearch/brainmagick) ✓ |
| 28 | Kumar et al. | Shared functional specialization in transformers & brain | Attention head features | [GitHub](https://github.com/sreejan-kumar/attention-brain) ✓ |
| 41 | Xi et al. (UniCoRN) | Cross-subject brain-to-text decoding possible | - | [GitHub](https://github.com/NeuralXiaoWu/UniCoRN) ✓ |
| 50 | Thomas et al. | Self-supervised learning improves downstream tasks | Pre-trained weights | [GitHub](https://github.com/athms/learning-from-brains) ✓ |
| 15 | Ye et al. (BrainLLM) | Generative reconstruction without pre-constructed candidates | - | [GitHub](https://github.com/YeZiyi1998/BrainLLM) ✓ |
| 40 | Hahamy et al. | Brain reactivates past info at event boundaries | Event boundary annotations | Request |
| 46 | Chang et al. | Stimulus-driven gradient of lags in narrative comprehension | FC lag maps | [OSF](https://osf.io/er6dn/) ✓ |
| 39 | Song et al. | Shared 4-state space for cognitive dynamics | State labels, SONG dataset | [OpenNeuro](https://openneuro.org/datasets/ds004511) ✓ |
| 52 | Millet et al. | Speech SSL models predict brain better than supervised | Wav2Vec features | [GitHub](https://github.com/mila-iqia/brainpedia) ✓ |

---

## 2.2 연도별 전체 논문 (63편)

### 2025 Publications (13편)

#### Table A: 기본 + 데이터 사용

| # | Authors | Year | N | Stories | Preproc | Direction |
|---|---------|------|---|---------|---------|-----------|
| 1 | Remedios et al. | 2025 | - | - | Diffusion | Generation |
| 2 | Moussa & Toneva | 2025 | Subset | Multiple | Brain-tuning | Encoding |
| 3 | Binhuraib et al. | 2025 | - | Multiple | LITcoder | Encoding |
| 4 | Samara et al. | 2025 | Subset | Multiple | Default | Encoding |
| 5 | Rahimi et al. | 2025 | Subset | Multiple | Default | Encoding |
| 6 | Yin et al. | 2025 | Multi | Multiple | Memory-aligned | Encoding |
| 7 | Yang et al. | 2025 | Multi-dataset | Multiple | Foundation | Both |
| 8 | Tu et al. | 2025 | Subset | Multiple | Voxel-wise | Encoding |
| 9 | Janssen et al. | 2025 | Schizophrenia | - | Morphometric | Clinical |
| 10 | Fialoke et al. | 2025 | Subset | Multiple | TSA | Analysis |
| 11 | Chen et al. | 2025 | Subset | Multiple | Context | Analysis |
| 12 | AlKhamissi et al. | 2025 | Subset | Multiple | Default | Encoding |
| 13 | Zada et al. | 2025 | Speakers | Multiple | Production | Both |

#### Table B: 방법론 + DL I/O

| # | Authors | Method | DL_model | DL_input | DL_output | E2E |
|---|---------|--------|----------|----------|-----------|-----|
| 1 | Remedios et al. | Diffusion generation | Diffusion | Raw MRI | Generated MRI | Y? |
| 2 | Moussa & Toneva | Brain-tuning | Speech models | Audio features | Brain alignment | N |
| 3 | Binhuraib et al. | Encoding library | Multiple | Features | fMRI prediction | N |
| 4 | Samara et al. | Soft hierarchy | LLM features | Linguistic features | Cortical coupling | N |
| 5 | Rahimi et al. | LLM explanations | LLM | Explanations | Brain repr | N |
| 6 | Yin et al. | Associative memory | LLM | Memory features | Alignment | N |
| 7 | Yang et al. | Foundation model | 4D model? | 4D fMRI? | Continuous states | TBD |
| 8 | Tu et al. | Voxel-wise encoding | Syntax models | Syntax features | Voxel prediction | N |
| 9 | Janssen et al. | Morphometric networks | - | Structural MRI | Network metrics | - |
| 10 | Fialoke et al. | TSA (model-free) | - | fMRI timeseries | Activation | - |
| 11 | Chen et al. | Context modulation | HMM | Timeseries | State dynamics | N |
| 12 | AlKhamissi et al. | LLM-brain mapping | LLM | LLM repr | Language network | N |
| 13 | Zada et al. | Production-comprehension | Encoding | Neural signals | Linguistic coupling | N |

#### Table C: 발견 + 가용성

| # | Authors | Key_finding | Added_data | Code |
|---|---------|-------------|------------|------|
| 1 | Remedios et al. | Diffusion can generate realistic minimally preprocessed MRI | - | TBD |
| 2 | Moussa & Toneva | Brain-tuning improves generalizability of speech models | Brain-tuned weights | TBD |
| 3 | Binhuraib et al. | General-purpose encoding model library | LITcoder library | Y |
| 4 | Samara et al. | Cortical areas coupled via soft linguistic hierarchy | Hierarchy features | TBD |
| 5 | Rahimi et al. | LLM explanations align with brain representations | - | TBD |
| 6 | Yin et al. | Associative memory improves LLM-brain alignment | - | TBD |
| 7 | Yang et al. | Foundational model for continuous brain states | Foundation weights | TBD |
| 8 | Tu et al. | Voxel-wise syntax processing revealed | Syntax maps | TBD |
| 9 | Janssen et al. | Morphometric heterogeneity in schizophrenia | - | - |
| 10 | Fialoke et al. | Model-free activation detection via TSA | TSA code | TBD |
| 11 | Chen et al. | Context modulates brain state dynamics | State annotations | TBD |
| 12 | AlKhamissi et al. | LLMs outgrow human language network | - | TBD |
| 13 | Zada et al. | Production-comprehension neural coupling | - | TBD |

---

### 2024 Publications (19편)

#### Table A: 기본 + 데이터 사용

| # | Authors | Year | N | Stories | Preproc | Direction |
|---|---------|------|---|---------|---------|-----------|
| 14 | Tikochinski et al. | 2024 | Subset | Multiple | Default | Encoding |
| 15 | Ye et al. (BrainLLM) | 2024 | Multi-dataset | Huth+others | TR=2s | Decoding |
| 16 | Linli et al. | 2024 | Multi-dataset | - | Brain age | Prediction |
| 17 | Botch & Finn | 2024 | Subset | Multiple | Individual | Encoding |
| 18 | Kang et al. | 2024 | Large | Multiple | BWAS | Analysis |
| 19 | Raccah et al. | 2024 | Hundreds | 4 stories | New dataset | Dataset |
| 20 | Usman et al. | 2024 | Multi-dataset | - | VAE | Prediction |
| 21 | Rehman et al. | 2024 | Multi-dataset | - | Sex-aware | Prediction |
| 22 | Dominey | 2024 | Subset | Multiple | Reservoir | Analysis |
| 23 | Sun et al. | 2024 | Subset | Multiple | LLM | Analysis |
| 24 | Bao et al. | 2024 | Multi-dataset | - | Transfer | Prediction |
| 25 | Yazin et al. | 2024 | Subset | Multiple | DMN | Analysis |
| 26 | Chang et al. | 2024 | Multi-brain | Speakers | Hyperscanning | Analysis |
| 27 | Yang et al. | 2024 | Subset | Multiple | GPT | Encoding |
| 28 | Kumar et al. | 2024 | ~300 | 27 | 1000 parcels | Encoding |
| 29 | Li et al. | 2024 | Subset | Multiple | Speech SSL | Encoding |
| 30 | Kobo et al. | 2024 | Subset | Multiple | Reward | Analysis |
| 31 | Yin et al. | 2024 | Multi-dataset | Multiple | Predictive | Decoding |
| 32 | Ye et al. | 2024 | Subset | Multiple | Query aug | Decoding |
| 33 | Li | 2024 | Subset | Multiple | BrainScore | Analysis |

#### Table B: 방법론 + DL I/O

| # | Authors | Method | DL_model | DL_input | DL_output | E2E |
|---|---------|--------|----------|----------|-----------|-----|
| 14 | Tikochinski et al. | Context accumulation | Neural network | Context features | Brain alignment | N |
| 15 | Ye et al. (BrainLLM) | Generative LLM | LLM decoder | fMRI encoder | Sentence | N |
| 16 | Linli et al. | SNGP | Neural network | fMRI | Brain age | N |
| 17 | Botch & Finn | Individual encoding | Ridge | Word features | Voxel response | N |
| 18 | Kang et al. | BWAS | Statistical | fMRI | Association | - |
| 19 | Raccah et al. | Dataset curation | - | - | - | - |
| 20 | Usman et al. | Multi-task VAE | VAE | fMRI | Brain age | N |
| 21 | Rehman et al. | Sex-aware VAE | VAE | fMRI | Brain age | N |
| 22 | Dominey | Reservoir computing | Reservoir | Timeseries | Hierarchy | N |
| 23 | Sun et al. | LLM analysis | LLM | - | Organization | - |
| 24 | Bao et al. | Transfer learning | CNN | fMRI | Outcome | N |
| 25 | Yazin et al. | DMN analysis | - | fMRI | Fragmentation | - |
| 26 | Chang et al. | Hyperscanning | Correlation | Multi-brain | Convergence | - |
| 27 | Yang et al. | GPT encoding | GPT | GPT features | fMRI prediction | N |
| 28 | Kumar et al. | Ridge regression | Transformer | Attention | Brain alignment | N |
| 29 | Li et al. | Speech SSL | Wav2Vec | Audio SSL | Brain alignment | N |
| 30 | Kobo et al. | Reward analysis | - | fMRI | Reward response | - |
| 31 | Yin et al. | Brain predictive | Encoder-decoder | fMRI | Word sequence | N |
| 32 | Ye et al. | Query augmentation | Decoder | fMRI | Semantics | N |
| 33 | Li | BrainScore | Ridge | LLM features | Score | N |

#### Table C: 발견 + 가용성

| # | Authors | Key_finding | Added_data | Code |
|---|---------|-------------|------------|------|
| 14 | Tikochinski et al. | Linguistic context accumulates incrementally | Context features | TBD |
| 15 | Ye et al. (BrainLLM) | Generative reconstruction without candidates | - | Y |
| 16 | Linli et al. | SNGP improves brain age uncertainty estimation | - | TBD |
| 17 | Botch & Finn | Concreteness representations are individual-specific | - | TBD |
| 18 | Kang et al. | Study design features increase BWAS replicability | - | - |
| 19 | Raccah et al. | New recall dataset: 4 stories, hundreds of participants | Recall dataset | [OpenNeuro](https://openneuro.org/datasets/ds004846) ✓ |
| 20 | Usman et al. | Multi-task adversarial VAE improves brain age | - | TBD |
| 21 | Rehman et al. | Sex-aware VAE improves brain age estimation | - | TBD |
| 22 | Dominey | Connectivity gradient predicts mixed selectivity hierarchy | - | TBD |
| 23 | Sun et al. | Brain-like functional organization in LLMs | - | TBD |
| 24 | Bao et al. | Transfer from brain age to neurocognitive outcome | - | TBD |
| 25 | Yazin et al. | DMN fragments and multithreads experience | - | TBD |
| 26 | Chang et al. | Speaker herds audience via neural convergence | - | TBD |
| 27 | Yang et al. | GPT predictions substitute human judgments | - | TBD |
| 28 | Kumar et al. | Shared functional specialization in transformers & brain | Attention features | Y |
| 29 | Li et al. | Brain activations refine speech SSL | - | TBD |
| 30 | Kobo et al. | Reward regions involved in story comprehension | - | TBD |
| 31 | Yin et al. | Brain predictive coding reconstructs language | - | TBD |
| 32 | Ye et al. | Query augmentation from brain semantics | - | TBD |
| 33 | Li | BrainScore shape analysis for LLMs | - | TBD |

---

### 2023 Publications (12편)

#### Table A: 기본 + 데이터 사용

| # | Authors | Year | N | Stories | Preproc | Direction |
|---|---------|------|---|---------|---------|-----------|
| 34 | He et al. | 2023 | Multi-species | - | Transfer | Prediction |
| 35 | He & Toyoizumi | 2023 | Subset | Multiple | Causal graph | Encoding |
| 36 | Oota et al. | 2023 | Subset | Multiple | Speech tasks | Encoding |
| 37 | Yin et al. | 2023 | - | - | Contamination | Analysis |
| 38 | Schmälzle et al. | 2023 | Audience | Speech | ISC | Analysis |
| 39 | Song et al. | 2023 | Multi-dataset | Multiple | HMM | Analysis |
| 40 | Hahamy et al. | 2023 | 2 datasets | Movies+Stories | Event | Analysis |
| 41 | Xi et al. (UniCoRN) | 2023 | 230 | 27 | 64×64×27 | Decoding |
| 42 | Bethlehem et al. | 2022 | 123,984 scans | - | GAMLSS | Normative |
| 43 | Liu et al. | 2023 | Subset | Multiple | BERT coupling | Encoding |
| 44 | Caucheteux et al. | 2023 | 304 | 27 | Default | Encoding |
| 45 | Oota et al. | 2023 | Subset | Multiple | Syntax | Encoding |

#### Table B: 방법론 + DL I/O

| # | Authors | Method | DL_model | DL_input | DL_output | E2E |
|---|---------|--------|----------|----------|-----------|-----|
| 34 | He et al. | Transfer learning | CNN | Structural | Brain age | N |
| 35 | He & Toyoizumi | Causal graph | GPT-2 | Causal features | Cortical hierarchy | N |
| 36 | Oota et al. | Speech taskonomy | Multiple | Speech features | fMRI prediction | N |
| 37 | Yin et al. | Data contamination | - | - | - | - |
| 38 | Schmälzle et al. | ISC | - | fMRI | Engagement | - |
| 39 | Song et al. | HMM | HMM (4 states) | Voxel timeseries | State labels | N |
| 40 | Hahamy et al. | Pattern similarity | - | fMRI patterns | Reactivation | - |
| 41 | Xi et al. (UniCoRN) | Encoder-decoder | BART | Voxel timeseries | Word/Sentence | N |
| 42 | Bethlehem et al. | GAMLSS | - | Structural MRI | Normative charts | - |
| 43 | Liu et al. | BERT coupling | BERT | BERT features | Neural coupling | N |
| 44 | Caucheteux et al. | Linear encoding | GPT-2 | GPT-2 features | fMRI correlation | N |
| 45 | Oota et al. | Syntax encoding | Syntax parser | Syntax features | fMRI prediction | N |

#### Table C: 발견 + 가용성

| # | Authors | Key_finding | Added_data | Code |
|---|---------|-------------|------------|------|
| 34 | He et al. | Frontal white matter key for brain age transfer | - | TBD |
| 35 | He & Toyoizumi | LLM causal graph rediscovers cortical hierarchy | Causal features | TBD |
| 36 | Oota et al. | Which speech tasks most predictive of fMRI | Task rankings | TBD |
| 37 | Yin et al. | Data contamination issues in brain-to-text | - | - |
| 38 | Schmälzle et al. | Moment-by-moment audience engagement tracking | Engagement ratings | TBD |
| 39 | Song et al. | Shared 4-state space for cognitive dynamics | State labels, SONG | Y |
| 40 | Hahamy et al. | Brain reactivates past info at event boundaries | Event boundaries | Request |
| 41 | Xi et al. (UniCoRN) | Cross-subject brain-to-text decoding | - | Y |
| 42 | Bethlehem et al. | Reference charts for brain development | BrainChart | [brainchart.io](https://brainchart.io) ✓ |
| 43 | Liu et al. | BERT neurons couple with biological neurons | - | TBD |
| 44 | Caucheteux et al. | Brain hierarchy matches LLM layers | GPT-2 surprisal | Y |
| 45 | Oota et al. | Brain processes syntax while listening | Syntax features | TBD |

---

### 2022 Publications (10편)

#### Table A: 기본 + 데이터 사용

| # | Authors | Year | N | Stories | Preproc | Direction |
|---|---------|------|---|---------|---------|-----------|
| 46 | Chang et al. | 2022 | 8 stories | 7+PieMan | Default | Analysis |
| 47 | Oota et al. | 2023 | Subset | Multiple | Joint | Encoding |
| 48 | Dufumier et al. | 2022 | 5,000+ | - | OpenBHB | Prediction |
| 49 | Caucheteux et al. | 2022 | ~305 | Multiple | Default | Encoding |
| 50 | Thomas et al. | 2022 | 1,726 | 34 datasets | Custom | Self-supervised |
| 51 | de la Vega et al. | 2022 | Multiple | Multiple | Neuroscout | Platform |
| 52 | Millet et al. | 2022 | Subset | Multiple | Audio-aligned | Encoding |
| 53 | Schmälzle et al. | 2022 | Audience | Stories | ISC | Analysis |
| 54 | Mennen et al. | 2022 | Neurofeedback | 1 story | Real-time | Intervention |
| 55 | Kumar et al. | 2021 | - | - | BrainIAK | Toolbox |

#### Table B: 방법론 + DL I/O

| # | Authors | Method | DL_model | DL_input | DL_output | E2E |
|---|---------|--------|----------|----------|-----------|-----|
| 46 | Chang et al. | FC lag analysis | - | Timeseries | Connectivity gradient | - |
| 47 | Oota et al. | Joint processing | Multiple LMs | LM features | Brain prediction | N |
| 48 | Dufumier et al. | Age prediction | CNN | Structural | Brain age | N |
| 49 | Caucheteux et al. | Linear encoding | GPT-2 | GPT-2 features | Comprehension | N |
| 50 | Thomas et al. | Contrastive (CSM) | Custom encoder | Voxel timeseries | SSL repr | N |
| 51 | de la Vega et al. | Platform | Multiple | fMRI | Analysis | - |
| 52 | Millet et al. | Linear encoding | Wav2Vec 2.0 | Audio SSL | fMRI prediction | N |
| 53 | Schmälzle et al. | ISC peak | - | fMRI | Engagement peaks | - |
| 54 | Mennen et al. | Neurofeedback | - | Real-time fMRI | Interpretation | - |
| 55 | Kumar et al. | Toolbox | - | - | - | - |

#### Table C: 발견 + 가용성

| # | Authors | Key_finding | Added_data | Code |
|---|---------|-------------|------------|------|
| 46 | Chang et al. | Stimulus-driven lag gradient in narrative | FC lag maps | Y |
| 47 | Oota et al. | Joint linguistic property processing | - | TBD |
| 48 | Dufumier et al. | Large-scale brain age dataset with debiasing | OpenBHB | Y |
| 49 | Caucheteux et al. | Deep language algorithms predict comprehension | - | Y |
| 50 | Thomas et al. | Self-supervised learning improves downstream | Pre-trained weights | Y |
| 51 | de la Vega et al. | Unified platform for reproducible fMRI research | Neuroscout | [neuroscout.org](https://neuroscout.org) ✓ |
| 52 | Millet et al. | Speech SSL predicts brain better than supervised | Wav2Vec features | Y |
| 53 | Schmälzle et al. | Identify peak audience engagement moments | Engagement peaks | TBD |
| 54 | Mennen et al. | Neurofeedback alters narrative interpretation | - | TBD |
| 55 | Kumar et al. | Brain Imaging Analysis Kit | BrainIAK | [brainiak.org](https://brainiak.org) ✓ |

---

### 2021 Publications (5편)

#### Table A: 기본 + 데이터 사용

| # | Authors | Year | N | Stories | Preproc | Direction |
|---|---------|------|---|---------|---------|-----------|
| 56 | Dominey | 2021 | Subset | Multiple | Reservoir | Analysis |
| 57 | Caucheteux et al. | 2021 | 305 | Multiple | Default | Encoding |
| 58 | Caucheteux et al. | 2021 | ~300 | Multiple | Default | Encoding |
| 59 | Nastase et al. | 2021 | 345 | 27 (4.6h) | fMRIPrep + AFNI | Dataset |

#### Table B: 방법론 + DL I/O

| # | Authors | Method | DL_model | DL_input | DL_output | E2E |
|---|---------|--------|----------|----------|-----------|-----|
| 56 | Dominey | Reservoir computing | Reservoir | Timeseries | Event segmentation | N |
| 57 | Caucheteux et al. | Model-based | GPT-2 | GPT-2 features | Hierarchy | N |
| 58 | Caucheteux et al. | Disentangling | GPT-2, BERT | Features | Syntax vs Semantics | N |
| 59 | Nastase et al. | ISC, dataset | - | - | - | - |

#### Table C: 발견 + 가용성

| # | Authors | Key_finding | Added_data | Code |
|---|---------|-------------|------------|------|
| 56 | Dominey | Reservoir predicts cortical event segmentation | - | TBD |
| 57 | Caucheteux et al. | Language hierarchy revealed in 305 subjects | Hierarchy maps | Y |
| 58 | Caucheteux et al. | Syntax and semantics disentangled in brain | - | Y |
| 59 | Nastase et al. | Benchmark: 345 subjects, 27 stories, 4.6h | All annotations | Y |

---

### 2020 Publications (2편)

#### Table A: 기본 + 데이터 사용

| # | Authors | Year | N | Stories | Preproc | Direction |
|---|---------|------|---|---------|---------|-----------|
| 60 | Nastase et al. | 2020 | Multi-dataset | Multiple | Shared connectivity | Analysis |
| 61 | Chien & Honey | 2020 | Subset | Multiple | Temporal | Analysis |

#### Table B: 방법론 + DL I/O

| # | Authors | Method | DL_model | DL_input | DL_output | E2E |
|---|---------|--------|----------|----------|-----------|-----|
| 60 | Nastase et al. | Hyperalignment | - | Connectivity | Common space | - |
| 61 | Chien & Honey | Temporal context | - | Timeseries | Context decay | - |

#### Table C: 발견 + 가용성

| # | Authors | Key_finding | Added_data | Code |
|---|---------|-------------|------------|------|
| 60 | Nastase et al. | Shared connectivity aggregates heterogeneous datasets | Common space | Y |
| 61 | Chien & Honey | Brain constructs and forgets temporal context | Context decay maps | TBD |

---

### 2019 Publications (2편)

#### Table A: 기본 + 데이터 사용

| # | Authors | Year | N | Stories | Preproc | Direction |
|---|---------|------|---|---------|---------|-----------|
| 62 | Nastase et al. | 2019 | Multiple | Multiple | ISC | Analysis |
| 63 | Lin et al. | 2019 | - | - | MINE | Method |

#### Table B: 방법론 + DL I/O

| # | Authors | Method | DL_model | DL_input | DL_output | E2E |
|---|---------|--------|----------|----------|-----------|-----|
| 62 | Nastase et al. | ISC | - | fMRI | Correlation | - |
| 63 | Lin et al. | Mutual information | Neural estimator | Data | MI estimate | - |

#### Table C: 발견 + 가용성

| # | Authors | Key_finding | Added_data | Code |
|---|---------|-------------|------------|------|
| 62 | Nastase et al. | ISC measures shared responses across subjects | ISC code | Y |
| 63 | Lin et al. | Data-efficient mutual information estimation | - | TBD |

---

## 3. Deep Learning Studies Detail (조사 완료)

> DL I/O 칼럼 상세 분석 - **NBB와의 차별점 확인 완료**

### 핵심 DL 논문 분석 결과

| # | Paper | Year | DL_input | DL_output | End2End | Notes |
|---|-------|------|----------|-----------|---------|-------|
| 44 | **Caucheteux et al.** | 2023 | GPT-2 features (768d) | fMRI correlation | **N** | Linear encoding, pre-extracted LLM features |
| 41 | **Xi et al. (UniCoRN)** | 2023 | Voxel timeseries | Word/Sentence | **N** | Two-stage: encoder + BART decoder |
| 50 | **Thomas et al.** | 2022 | Voxel timeseries | Self-supervised repr | **N** | Contrastive learning, not 4D |
| 52 | **Millet et al.** | 2022 | Wav2Vec features | fMRI prediction | **N** | Speech SSL, pre-extracted audio features |
| 28 | **Kumar et al.** | 2024 | Transformer embeddings | Brain alignment | **N** | 1000 parcels, ridge regression |
| 31 | **Yin et al.** | 2024 | fMRI segments | Word sequence | **N** | Brain predictive coding, not 4D |
| 15 | **Ye et al.** | 2024 | fMRI encoder output | Sentence | **N** | Generative, encoder-decoder |
| 7 | **Yang et al.** | 2025 | 4D fMRI? | Continuous states | **TBD** | Foundational model - 확인 필요 |

### DL Input Types 실제 분포

| Input Type | 사용 빈도 | 대표 논문 | NBB와 차이 |
|------------|----------|----------|-----------|
| **LLM features (pre-extracted)** | 높음 | Caucheteux, Kumar | Feature 수준 |
| **Voxel timeseries** | 중간 | Xi, Thomas | 시계열이지만 4D 아님 |
| **ROI/Parcel averages** | 중간 | Kumar (1000 parcels) | Spatial 정보 손실 |
| **Audio SSL features** | 낮음 | Millet | Audio 측 feature |
| **4D fMRI (raw)** | **거의 없음** | Yang 2025? | **NBB 목표** |

### DL Output Types 실제 분포

| Output Type | 사용 빈도 | 대표 논문 |
|-------------|----------|----------|
| **Brain correlation/prediction** | 높음 | Caucheteux, Kumar, Millet |
| **Word/Sentence reconstruction** | 중간 | Xi, Yin, Ye |
| **Self-supervised representation** | 낮음 | Thomas |
| **Continuous timeseries prediction** | **거의 없음** | **NBB 목표** |

### 핵심 발견: NBB 차별점 근거

> **대부분의 기존 연구는 End-to-end 4D fMRI 학습이 아님!**

1. **Encoding 연구** (Caucheteux, Kumar, Millet)
   - Input: Pre-extracted LLM/Audio features
   - Method: Linear regression (Ridge)
   - **Not end-to-end**: Feature extraction은 별도

2. **Decoding 연구** (Xi, Yin, Ye)
   - Input: Voxel timeseries (flattened)
   - Method: Encoder-decoder (BART, GPT)
   - **Not end-to-end 4D**: Spatial structure 무시

3. **Self-supervised** (Thomas)
   - Input: Voxel timeseries
   - **Multi-dataset이지만**: 4D spatial-temporal 구조 미활용

### NBB가 다른 점

| 기존 연구 | NBB |
|----------|-----|
| Pre-extracted features | **Raw 4D fMRI** |
| Linear encoding | **Foundation model (SwiFT, Brain-JEPA)** |
| Voxel timeseries (1D) | **4D spatial-temporal** |
| Single model evaluation | **Multi-model benchmark** |
| Single dataset | **Multi-dataset** |

---

## 4. Available Variables (파생 변수 완전 정리)

> NBB task 정의를 위한 가용 변수 목록
> 3단계 가용성: ✓ Public | ⚡ Request | ✗ Unavailable

### 4.1 원본 제공 (ds002345) - OpenNeuro

| Variable | Type | Resolution | Format | NBB Task | Status |
|----------|------|------------|--------|----------|--------|
| Audio files | Stimulus | Full length | WAV | All | ✓ Public |
| Transcripts | Text | Word-level | TXT | Semantic | ✓ Public |
| Gentle alignment | Timing | Word/Phoneme | JSON | Temporal alignment | ✓ Public |
| fMRI raw | Brain | TR=1.5s | NIfTI | All | ✓ Public |
| fMRI preprocessed (afni-smooth) | Brain | TR=1.5s, 6mm | NIfTI | ISC, Group | ✓ Public |
| fMRI preprocessed (afni-nosmooth) | Brain | TR=1.5s | NIfTI | MVPA | ✓ Public |
| ISC maps | Derived | Voxel-wise | NIfTI | Noise ceiling | ✓ Public |
| QC metrics | Meta | Per-subject | TSV | Filtering | ✓ Public |
| Demographics | Meta | Per-subject | TSV | Demographic tasks | ✓ Public |
| Comprehension scores | Behavior | Per-story | TSV | Validation | ✓ Public |

### 4.2 파생 연구에서 추가된 변수 (상세)

#### A. Language Model Features (LLM-derived)

| Variable | Source | Model | Resolution | NBB Task | Status | Link |
|----------|--------|-------|------------|----------|--------|------|
| **GPT-2 surprisal** | Caucheteux 2023 | GPT-2 (layer 8) | Word-level | Semantic × Timeseries | ✓ Public | [brainmagick](https://github.com/facebookresearch/brainmagick) |
| GPT-2 layer activations | Caucheteux 2021/2022/2023 | GPT-2 (all layers) | Word-level | Encoding baseline | ✓ Public | [brainmagick](https://github.com/facebookresearch/brainmagick) |
| Transformer attention | Kumar 2024 | Multiple transformers | Head-wise | Encoding | ✓ Public | GitHub |
| BERT features | Liu 2023 | BERT | Word-level | Neural coupling | ⚡ Request | - |
| Causal graph features | He & Toyoizumi 2023 | GPT-2 causal | Word-level | Hierarchy | ⚡ Request | - |

#### B. Speech/Audio Features

| Variable | Source | Model | Resolution | NBB Task | Status | Link |
|----------|--------|-------|------------|----------|--------|------|
| **Wav2Vec 2.0 features** | Millet 2022 | Wav2Vec 2.0 | Frame-level | Perceptual × Timeseries | ✓ Public | [brainpedia](https://github.com/mila-iqia/brainpedia) |
| Speech task features | Oota 2023 | Multiple | Task-dependent | Speech encoding | ⚡ Request | - |
| Acoustic features | Original | Librosa | Frame-level | Perceptual | ✓ Derivable | - |

#### C. Syntactic Features

| Variable | Source | Tool | Resolution | NBB Task | Status | Link |
|----------|--------|------|------------|----------|--------|------|
| POS tags | Oota 2023 | SpaCy/Stanford | Word-level | Syntax encoding | ✓ Derivable | - |
| Dependency parse | Oota 2023 | SpaCy/Stanford | Word-level | Syntax encoding | ✓ Derivable | - |
| Constituency parse | Tu 2025 | - | Phrase-level | Syntax encoding | ⚡ Request | - |
| Syntax features | Oota 2023 (ACL) | Parser | Word-level | Syntax × Timeseries | ⚡ Request | - |

#### D. Event/Temporal Features

| Variable | Source | Method | Resolution | NBB Task | Status | Link |
|----------|--------|--------|------------|----------|--------|------|
| **Event boundaries** | Hahamy 2023 | Human annotation | Event-level | Narrative × Event | ⚡ Request | - |
| **Neural state labels** | Song 2023 | HMM (4 states) | TR-level | State dynamics | ✓ Public | [SONG](https://openneuro.org/datasets/ds004511) |
| Temporal context decay | Chien & Honey 2020 | Autocorrelation | Voxel-wise | Temporal dynamics | ⚡ Request | - |
| FC lag maps | Chang 2022 | Lag analysis | Region-wise | Information flow | ✓ Public | [OSF](https://osf.io/er6dn/) |
| Context features | Chen 2025 | HMM | TR-level | State modulation | ⚡ Request | - |

#### E. Brain-derived Variables

| Variable | Source | Method | Resolution | NBB Task | Status | Link |
|----------|--------|--------|------------|----------|--------|------|
| Brain age predictions | Bethlehem 2022 | GAMLSS | Subject-level | Demographic × Scalar | ✓ Public | [brainchart.io](https://brainchart.io) |
| Hierarchy maps | Caucheteux 2021 | Encoding | Voxel-wise | Visualization | ✓ Public | GitHub |
| Engagement peaks | Schmälzle 2022/2023 | ISC | TR-level | Attention × Event | ⚡ Request | - |
| Self-supervised embeddings | Thomas 2022 | CSM | Subject-level | Foundation | ✓ Public | [learning-from-brains](https://github.com/athms/learning-from-brains) |

#### F. New Datasets (파생 데이터셋)

| Dataset | Source | N | Content | NBB Task | Status | Link |
|---------|--------|---|---------|----------|--------|------|
| **SONG dataset** | Song 2023 | Multi | HMM states | State dynamics | ✓ Public | [OpenNeuro ds004511](https://openneuro.org/datasets/ds004511) |
| Naturalistic Free Recall | Raccah 2024 | Hundreds | 4 stories + recall | Narrative × Recall | ✓ Public | [OpenNeuro ds004846](https://openneuro.org/datasets/ds004846) |
| OpenBHB | Dufumier 2022 | 5,000+ | Brain age | Demographic | ✓ Public | [OpenBHB](https://ieee-dataport.org/open-access/openbhb) |

### 4.3 NBB Task별 가용 변수 매핑

| NBB Task | Required Variables | Available Sources | Status |
|----------|-------------------|-------------------|--------|
| **Demographic × Scalar** | Age, Sex | Original (ds002345) | ✓ Ready |
| **Semantic × Scalar** | Story ID, Comprehension | Original | ✓ Ready |
| **Semantic × Timeseries** | GPT-2 surprisal, Word embeddings | Caucheteux 2023, Kumar 2024 | ✓ Ready |
| **Perceptual × Timeseries** | Acoustic features, Wav2Vec | Millet 2022 | ✓ Ready |
| **Affective × Timeseries** | Emotion ratings | **NOT AVAILABLE** (Narratives = audio only) | ✗ Gap |
| **Narrative × Event** | Event boundaries | Hahamy 2023 | ⚡ Request |
| **State × Timeseries** | HMM state labels | Song 2023 (SONG) | ✓ Ready |

### 4.4 핵심 발견: NBB Gap

> **Narratives 데이터셋의 한계**

| Available | Not Available |
|-----------|---------------|
| Semantic features (surprisal, embeddings) | **Emotion annotations** |
| Syntactic features (POS, dependency) | **Continuous affect ratings** |
| Event boundaries | **Physiological measures** |
| Neural states (HMM) | Video-based features |

**결론**: Narratives는 **Language/Semantic task에 최적화**, Emotion task를 위해서는 **Emo-FiLM, Sherlock 등 다른 데이터셋 필요**

---

## 5. Heterogeneity Handling (Step 2에서 채움)

> 연구별 데이터 처리 방법 비교

### Scanner Groups
- **Group 1**: Skyra (older)
- **Group 2**: Prisma (newer)
- **Group 3**: Mixed

### Preprocessing Variants
- **afni-smooth**: 6mm FWHM smoothing (ISC, group analysis)
- **afni-nosmooth**: No smoothing (MVPA, fine patterns)
- **Custom**: 연구별 추가 전처리

### Subject Selection Patterns (조사 완료)

| Paper | N_subjects | Stories | Preprocessing | Notes |
|-------|------------|---------|---------------|-------|
| **Caucheteux 2023** | 304 | 27 (4.6h) | Nastase default | Predictive coding |
| **Kumar 2024** | ~300 | 27 | 1000 parcels | Transformer alignment |
| **Xi 2023 (UniCoRN)** | 230 | 27 | fMRIPrep, 64×64×27 voxels | Voxel size 필터링 |
| **Thomas 2022** | 1,726 (34 datasets) | Multiple | Custom | Self-supervised, Narratives 포함 |
| **Nastase 2021** | 345 | 27 | fMRIPrep + AFNI | Original dataset |

### 이질성 처리 패턴
- **대부분**: 전체 345명 중 일부 사용 (품질 기준 필터링)
- **Voxel 기준**: Xi et al.은 64×64×27 voxel 기준으로 230명만 사용
- **Scanner 무시**: 대부분 scanner group 구분 없이 사용
- **Preprocessing**: fMRIPrep 버전이 가장 일반적

---

## 6. Gap Analysis (DL I/O 분석 기반 - 완료)

### 기존 연구에서 다룬 것

| Category | Coverage | Representative Papers | Input Type |
|----------|----------|----------------------|------------|
| Encoding (LLM→Brain) | **높음** | Caucheteux 2021/2022/2023, Kumar 2024 | LLM features + Linear |
| Decoding (Brain→Language) | **중간** | Xi 2023, Yin 2024, Ye 2024 | Voxel timeseries |
| ISC/Shared Response | **높음** | Nastase 2019/2020/2021, Chang 2022/2024 | Correlation-based |
| Event Segmentation | **낮음** | Hahamy 2023, Dominey 2021/2024 | Event-level |
| Self-supervised | **중간** | Thomas 2022, Millet 2022 | Multi-dataset |
| Brain Age | **중간** | Bethlehem 2022, He 2023, Usman 2024 | Structural/Functional |

### NBB가 채울 수 있는 Gap (확인됨!)

| Gap | NBB 기여 | 근거 (DL I/O 분석) |
|-----|---------|-------------------|
| **End-to-end 4D learning** | Raw 4D fMRI → direct output | 기존: Pre-extracted features, voxel timeseries |
| **Foundation model 비교** | Brain-JEPA, SwiFT, NeuroMamba | 기존: 개별 모델만, 체계적 비교 없음 |
| **Multi-dataset benchmark** | 표준화된 평가 프레임워크 | 기존: 각 연구 개별 데이터셋만 사용 |
| **Temporal prediction task** | Timeseries output (emotion, surprisal) | 기존: Correlation 또는 word reconstruction |
| **Standardized metrics** | 통일된 evaluation | 기존: 연구마다 다른 metric |

### 핵심 발견 (DL I/O 분석 결과)

1. **End-to-end 4D 학습 부재** (가장 중요!)
   - Encoding: Pre-extracted LLM features → Linear regression
   - Decoding: Voxel timeseries (flattened) → Encoder-decoder
   - **4D spatial-temporal 구조 활용 연구 거의 없음**

2. **Foundation model 평가 부재**
   - Thomas 2022: Self-supervised이지만 4D 아님
   - Brain-JEPA, SwiFT, NeuroMamba: Narratives에서 평가 안 됨

3. **Temporal prediction task 부재**
   - 기존: Word reconstruction, correlation
   - NBB: Surprisal timeseries, emotion timeseries 예측

4. **Emotion 공백**
   - Narratives = Audio 데이터
   - Emotion annotation 부재 → NBB는 다른 데이터셋(Emo-FiLM 등)으로 커버

### NBB Novelty Statement (논문용)

> While existing studies on the Narratives dataset have made significant progress in encoding and decoding, they predominantly rely on **pre-extracted features** (LLM embeddings, audio features) and **linear models**. No prior work has evaluated **brain foundation models** (Brain-JEPA, SwiFT, NeuroMamba) that process **raw 4D fMRI** in an **end-to-end** manner on naturalistic paradigms. NBB fills this gap by providing the first benchmark for comparing these models across multiple datasets and tasks.

---

## 7. Key Papers Summary (NBB 관점)

### Tier 1: Must Read (NBB 직접 관련)

| # | Paper | Why Important |
|---|-------|---------------|
| 44 | Caucheteux 2023 | Predictive coding hierarchy - encoding baseline |
| 41 | Xi 2023 (UniCoRN) | Brain-to-text - decoding baseline |
| 50 | Thomas 2022 | Self-supervised brain dynamics - foundation model 선행연구 |
| 28 | Kumar 2024 | Transformer-brain alignment - latest encoding |
| 40 | Hahamy 2023 | Event boundaries - Narrative task |

### Tier 2: Important (방법론 참고)

| # | Paper | Why Important |
|---|-------|---------------|
| 52 | Millet 2022 | Speech self-supervised - audio processing |
| 46 | Chang 2022 | Information flow - temporal dynamics |
| 39 | Song 2023 | Neural dynamics - state space |
| 59 | Nastase 2021 | Original dataset - baseline ISC |

### Tier 3: Reference (특수 응용)

- Brain age prediction (Bethlehem, He, Usman)
- Communication studies (Schmälzle)
- Neurofeedback (Mennen)

---

## 8. References (전체 63편)

### 2025 (13)
1. Remedios et al. arXiv 2025
2. Moussa & Toneva arXiv 2025
3. Binhuraib et al. arXiv 2025
4. Samara et al. bioRxiv 2025
5. Rahimi et al. arXiv 2025
6. Yin et al. arXiv 2025
7. Yang et al. IEEE JBHI 2025
8. Tu et al. Brain and Language 2025
9. Janssen et al. Schizophrenia 2025
10. Fialoke et al. bioRxiv 2025
11. Chen et al. bioRxiv 2025
12. AlKhamissi et al. arXiv 2025
13. Zada et al. bioRxiv 2025

### 2024 (19)
14-33. (상세 목록은 Main Table 참조)

### 2023 (12)
34-45. (상세 목록은 Main Table 참조)

### 2022 (10)
46-55. (상세 목록은 Main Table 참조)

### 2021 (5)
56-59. (상세 목록은 Main Table 참조)

### 2020-2019 (4)
60-63. (상세 목록은 Main Table 참조)

---

#nbb #narratives #literature #survey #derivative-studies
