# CLAUDE.md

This file provides guidance to Claude Code when working with this repository.

## Environment Prerequisites

**상위 폴더 설정 확인**: `/scratch/connectome/kimbo/CLAUDE.md` 참조

```bash
# TMPDIR 확인 (공유 서버 필수)
echo $TMPDIR
# 예상 출력: /scratch/connectome/kimbo/tmp

# 설정 안 되어 있으면
source ~/.bashrc
```

## Session Start Checklist (IMPORTANT)

**벤치마크 실험 관련 작업 시작 전 반드시 확인:**

1. **Batch 최적화 제안 확인**:
   ```bash
   cat configs/optimal/suggestions.yaml
   ```
   - `pending_suggestions`가 있으면 사용자에게 알림
   - 예: "SwiFT lepetitprince sex: batch_size 2→4 권장 (GPU 42% 사용)"

2. **실행 중인 작업 확인**:
   ```bash
   squeue -u $(whoami) --format="%.10i %.15j %.8T %.10M"
   ```

3. **최근 완료된 결과 확인** (필요시):
   ```bash
   ls -lt results/*.yaml | head -5
   ```

## Build & Development Commands

```bash
# Install
pip install -e .                    # Basic install
pip install -e ".[dev]"             # With dev tools (pytest, black, ruff)
pip install -e ".[deep]"            # With deep learning (torch, nibabel, nilearn)
pip install -e ".[all]"             # Everything

# Run tests
pytest
pytest tests/test_imports.py -v

# Code formatting
black beacon/ tests/
ruff check beacon/ tests/

# CLI usage
beacon --version
beacon run --benchmark BM-SEX --model pca_ridge --dataset lepetitprince
beacon list models
beacon list datasets
```

## Project Structure

```
beacon/
├── core/
│   ├── config.py              # YAML config loading
│   └── registry.py            # Central registry for datasets/tasks/models
├── datasets/
│   ├── base.py                # BaseDataset ABC
│   └── lepetitprince.py       # LePetitPrinceDataset (EN/CN/FR)
├── tasks/
│   ├── base.py                # BaseTask ABC
│   ├── scalar.py              # SexClassificationTask, AgeRegressionTask
│   └── timeseries.py          # TimeseriesTask (prosody, word features)
├── models/
│   ├── base.py                # BaseModel ABC with input_type
│   ├── baselines/
│   │   └── pca_ridge.py       # PCARidgeBaseline
│   │   └── pca_ridge.py       # PCARidgeModel
│   ├── foundation/
│   │   ├── brain_jepa.py      # BrainJEPAModel (ROI input)
│   │   ├── swift.py           # SwiFTModel (voxel input)
│   │   └── neuromamba.py      # NeuroMambaModel (voxel input)
│   └── wrappers/              # Seq2Seq wrappers (Timeseries용)
│       ├── base.py            # BaseSeq2SeqWrapper ABC
│       ├── interpolation.py   # SimpleSeq2SeqWrapper
│       └── cross_attention.py # CrossAttentionDecoder (권장)
├── preprocessing/
│   ├── base.py                # BasePreprocessor ABC
│   ├── spatial.py             # SpatialSmoother (FWHM smoothing)
│   ├── roi.py                 # ROIExtractor (Schaefer400 + Tian50)
│   └── voxel.py               # VoxelResampler (96x96x96)
├── evaluation/
│   ├── metrics.py             # accuracy, correlation, mse
│   └── results.py             # EvalResult dataclass
├── web/                       # Gradio Web Platform
│   ├── app.py                 # Main app (port 7860)
│   ├── config.py              # WebConfig
│   ├── data/                  # Data loading & schemas
│   └── tabs/                  # Leaderboard, Datasets, Comparison, Submit
└── cli.py                     # Entry point: `beacon run/list`

scripts/
├── run_benchmark.py           # Standard benchmark script
└── slurm_benchmark.sh         # SLURM job template

configs/
├── benchmarks/                # BM-SEX.yaml, BM-TIMESERIES.yaml
└── datasets/                  # lepetitprince.yaml

results/                       # YAML output files
```

## Documentation Structure (IMPORTANT for Team)

문서가 어디에 있는지 혼란을 줄이기 위한 가이드:

### 문서 역할 분리

| 파일 | 역할 | 언제 참조? |
|------|------|-----------|
| **`prd.md`** | 프로젝트 전체 방향, 요약 | 프로젝트 목표/방향 확인 |
| **`docs/TASK-VALIDATION-FRAMEWORK.md`** | Task 선택 기준, Tier 시스템 | 어떤 task를 왜 선택했는지 |
| **`docs/literature/NATURALISTIC-NEUROSCIENCE-GUIDE.md`** | 문헌 근거, 이론적 배경 | 과학적 정당화 필요시 |
| **`configs/datasets/*.yaml`** | 데이터셋별 SSOT (Single Source of Truth) | 데이터셋 정보 확인 |
| **`DATASETS-*.md`** | 도메인별 데이터셋 요약 | 도메인별 개요 |

### 핵심 원칙

1. **YAML = Single Source of Truth**: 데이터셋 정보는 `configs/datasets/*.yaml`이 정답
2. **Tier 0 = Naturalistic-Specific + Validated**: Task 선택 기준은 `TASK-VALIDATION-FRAMEWORK.md`
3. **문헌 근거**: 과학적 정당화는 `NATURALISTIC-NEUROSCIENCE-GUIDE.md`

### 새로운 내용 추가시

| 추가할 내용 | 어디에? |
|------------|--------|
| 새 데이터셋 정보 | `configs/datasets/NEW.yaml` 생성 |
| Task 검증 결과 | `docs/TASK-VALIDATION-FRAMEWORK.md` |
| 문헌 리뷰 | `docs/literature/NATURALISTIC-NEUROSCIENCE-GUIDE.md` |
| 도메인별 요약 | `DATASETS-XX-domain.md` |

## Component Responsibilities

| Component | Role | Example |
|-----------|------|---------|
| **Dataset** | Load raw fMRI + metadata | `LePetitPrinceDataset` |
| **Preprocessor** | Transform to model input format | ROI (BrainJEPA) or Voxel (SwiFT) |
| **Model** | Predict outputs | PCARidge, BrainJEPA, SwiFT |
| **Task** | Prepare X,y pairs + define metrics | SexClassificationTask |

## Data Flow

```
Dataset → Preprocessor → Model → Task → Metrics → eval.yaml
(load)     (transform)    (predict) (prepare X,y) (evaluate) (save)
```

## Registry Pattern

All components register via decorators:
```python
from beacon.core.registry import Registry

@Registry.register_dataset("lepetitprince")
class LePetitPrinceDataset(BaseDataset): ...

@Registry.register_model("pca_ridge")
class PCARidgeBaseline(BaseModel): ...
```

## Models

### Baselines

| Model | Description | Input |
|-------|-------------|-------|
| `pca_ridge` | PCA (n=50) + Ridge Regression (default baseline) | Flattened voxels |

**PCA n_components 제한**: 기본값 50이지만, `n_train_samples - 1`보다 클 수 없음.
- 이유: 공분산 행렬의 rank가 `min(n_samples, n_features)`로 제한
- 예: Train 39명이면 최대 38 components만 추출 가능
- 코드에서 자동으로 `min(50, n_train - 1)`로 조정됨

### Foundation Models

| Model | Input Shape | Preprocessor | auto_preprocess |
|-------|-------------|--------------|-----------------|
| `brain_jepa` | (batch, 450, T) | `ROIExtractor` | Yes |
| `swift` | (batch, 96, 96, 96, T) | `VoxelResampler` | Yes |
| `neuromamba` | (batch, 96, 96, 96, T) | `VoxelResampler` | Yes |

### Pretrained Checkpoints

Foundation model의 pretrained weights 위치:

| Model | Variant | Path | Params |
|-------|---------|------|--------|
| **NeuroMamba** | 1M_E128 | `/storage/connectome/jubin/neuromamba/1M_E128.pt` | 1M |
| | 3M_E192 | `/storage/connectome/jubin/neuromamba/3M_E192.pt` | 3M |
| | **5M_E256** (default) | `/storage/connectome/jubin/neuromamba/5M_E256.pt` | 5M |
| **Brain-JEPA** | jepa-ep300 | `/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar` | - |
| | downstream | `/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Downstream/checkpoint.pth` | - |
| **SwiFT** | contrastive | `/scratch/connectome/kimbo/SwiFT_test/SwiFT/pretrained_models/contrastive_pretrained.ckpt` | - |

**사용 예시:**
```bash
# NeuroMamba with pretrained (5M_E256)
python scripts/run_benchmark.py --model neuromamba --task sex --pretrained

# NeuroMamba with specific variant
python scripts/run_benchmark.py --model neuromamba --task sex --pretrained --checkpoint 3M_E192
```

### Seq2Seq Wrappers (for Timeseries Tasks)

Wrappers to match encoder output length (T') to target length (T):

| Wrapper | Method | Use Case |
|---------|--------|----------|
| `SimpleSeq2SeqWrapper` | Linear interpolation | Fast baseline |
| `CrossAttentionDecoder` | Cross-attention | Recommended |

```python
from beacon.models.wrappers import CrossAttentionDecoder

# Wrap a foundation model for timeseries prediction
encoder = SwiFTModel(task_type="regression")
model = CrossAttentionDecoder(
    encoder=encoder,
    encoder_dim=768,
    target_seq_len=300,  # Number of TRs to predict
    output_dim=3         # Prosody features (pitch, intensity, rms)
)
```

**auto_preprocess**: When enabled, models automatically handle preprocessing:
```python
model = SwiFTModel(
    task_type="classification",
    num_classes=2,
    auto_preprocess=True,
    data_dir="/path/to/dataset"  # For caching
)
# No need to manually call VoxelResampler
model.fit(raw_fmri_data, labels, subject_ids=["sub-01", "sub-02"])
```

## Preprocessing

### ROIExtractor (for BrainJEPA)
```python
from beacon.preprocessing import ROIExtractor

extractor = ROIExtractor(
    n_cortical_rois=400,      # Schaefer atlas
    n_subcortical_rois=50,    # Tian atlas
    roi_cache_dir="/path/to/cache"  # Optional caching
)
roi_data = extractor.transform(fmri_data, affine, subject_id="sub-01")
# Output: (1, 450, T)
```

### VoxelResampler (for SwiFT, NeuroMamba)
```python
from beacon.preprocessing import VoxelResampler

resampler = VoxelResampler(
    target_shape=(96, 96, 96),
    normalization_method="swift_znorm",
    cache_dir="/path/to/cache"  # Optional caching
)
voxel_data = resampler.transform(fmri_data, affine, subject_id="sub-01")
# Output: (1, 96, 96, 96, T)
```

## Conda Environments

**모든 환경은 `/scratch/` 아래에 있어야 노드 간 공유 가능.**

| Model | Python Path | Note |
|-------|-------------|------|
| Brain-JEPA | `/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python` | GPU (node1) |
| SwiFT | `/home/connectome/kimbo/.conda/envs/swiftio/bin/python` | GPU (node1만), **monai 필수** |
| NeuroMamba | `/scratch/connectome/kimbo/env/neuromamba/bin/python` | GPU (node1/node2 가능) |
| Baselines (pca_ridge) | `/scratch/connectome/kimbo/env/neuromamba/bin/python` | CPU (node2 가능) |

**NeuroMamba 환경 버전 (검증 완료)**:
- PyTorch 2.3.0+cu121
- mamba-ssm 2.0.4
- causal-conv1d 1.4.0

**Note**: mamba-ssm 2.2.x는 PyTorch 2.4+ 필요. 반드시 2.0.4 + causal-conv1d 1.4.0 조합 사용.

## Lab Server

### Nodes

| Node | Type | Usage |
|------|------|-------|
| node1, node3 | GPU (8x RTX A5000) | Foundation Models |
| node2, node4 | CPU | fMRIPrep, Baselines |

**IMPORTANT**: node1/node3만 `/home` 경로 접근 가능. node2/node4는 `/scratch` 경로만 접근 가능.
- GPU 작업 (foundation models): node1 또는 node3 사용
- CPU 작업 (baselines): node1 사용 권장 (환경 접근 가능)

### Data Paths

```bash
# LePetitPrince dataset
/storage/connectome/kimbo/ds003643/
├── derivatives/           # fMRIPrep output
│   └── sub-*/func/       # MNI152 normalized .nii.gz
└── annotation/           # prosody, word features

# Foundation model source code
/scratch/connectome/kimbo/Brain-JEPA/
/scratch/connectome/kimbo/SwiFT_v2/
```

## fMRIPrep Preprocessing

### 경로 및 리소스

```bash
# fMRIPrep 관련 경로
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing"

# fMRIPrep 스크립트 위치
/scratch/connectome/kimbo/beacon-benchmark/scripts/fmriprep/
├── singularity_node4_norecon.sh      # 기본 템플릿
├── singularity_mrbean_node2.sh       # Mr. Bean 예시
├── singularity_song_node4.sh         # SONG 예시
└── rerun_*_failed.sh                 # 실패 재처리 스크립트
```

### 기본 실행 명령어

```bash
singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW_DIR}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 32 \
    --omp-nthreads 8 \
    --mem-mb 115000 \
    -w /work \
    --skip_bids_validation
```

### 데이터셋별 SDC 설정

| Dataset | SDC Option | 이유 |
|---------|------------|------|
| Narratives (ds002345) | `--use-syn-sdc` | PhaseEncodingDirection 있음 |
| Sherlock | `--ignore fieldmaps` | PhaseEncodingDirection 없음 |
| Mr. Bean | `--use-syn-sdc` | PhaseEncodingDirection 있음 |
| SONG | `--use-syn-sdc` | PhaseEncodingDirection 있음 |
| UT Austin NL (ds003020) | `--use-syn-sdc` | PhaseEncodingDirection 있음 |

### 노드 선택

- **node2, node4**: CPU 전용 노드 → fMRIPrep 실행에 적합
- **node1, node3**: GPU 노드 → Foundation model 학습에 사용 (fMRIPrep 비권장)

### 새 데이터셋 fMRIPrep 실행 시

1. 기존 스크립트 복사: `cp scripts/fmriprep/singularity_node4_norecon.sh scripts/fmriprep/singularity_NEWDATA_node2.sh`
2. BIDS_DIR, OUTPUT_DIR, SUBJECTS 수정
3. PhaseEncodingDirection 확인 후 SDC 옵션 결정
4. `sbatch scripts/fmriprep/singularity_NEWDATA_node2.sh`

## Benchmark Protocol

- **Test split**: 20% hold-out
- **CV**: 5-fold on 80% train pool
- **Random state**: 42

### 실험 전 시간 테스트 원칙 (CRITICAL)

**규칙 0: 1 Epoch 테스트 먼저 실행**

Foundation Model 실험은 항상 1 epoch 테스트를 먼저 실행하여 시간을 측정한 후 full run으로 확장한다.

```bash
# Step 1: 1 epoch 테스트 (--test-time 플래그)
./scripts/submit_benchmark.sh --model swift --dataset narratives --tasks "f0" --test-time
# → 15분 타임아웃으로 제출, 1 epoch만 실행

# Step 2: 결과 확인 (자동 or 수동)
# 로그에서 "1 epoch time: XXs" 확인
# 예: 1 epoch = 30s → 50 epochs ≈ 25분 → --time 01:00:00

# Step 3: Full run 제출
./scripts/submit_benchmark.sh --model swift --dataset narratives --tasks "f0" --time 01:00:00
```

**시간 추정 공식:**
```
estimated_time = (1_epoch_time × n_epochs × 1.2) + data_loading_time
```
- 1.2 = 안전 마진 (validation, logging 등)
- data_loading_time = 첫 로그에서 "Loaded X scans" 전까지 시간

**자동화 Flow:**
1. `--test-time` 플래그로 제출 시:
   - `--epochs 1`, `--time 00:15:00` 자동 설정
   - Job 완료 후 로그에서 epoch time 파싱
2. 테스트 완료 후:
   - Claude가 로그 확인하여 시간 계산
   - Full run 시간 추천 및 제출

### Job 제출 규칙 (CRITICAL)

**규칙 1: 1 Job = 1 Model × 1 Task**. 절대로 한 job에서 여러 task를 순차 실행하지 않음.

**규칙 2: 모델별 노드 선택** (submit_benchmark.sh가 자동 처리):
| Model | Node | Reason |
|-------|------|--------|
| `pca_ridge` | **node2** | CPU baseline, `/scratch` 접근만 가능 |
| `swift`, `neuromamba`, `brain_jepa` | **node1** | GPU 필요 |

```bash
# Good: 병렬 실행 (빠름) - 스크립트가 노드 자동 선택
./scripts/submit_benchmark.sh --model pca_ridge --dataset song --tasks "sex age"
# → node2로 자동 제출

./scripts/submit_benchmark.sh --model swift --dataset song --tasks "sex age"
# → node1 + GPU로 자동 제출

# Bad: 순차 실행 (느림) - 사용 금지
python script.py --task all
```

### submit_benchmark.sh 사용법

```bash
# Baseline 모델 (CPU)
./scripts/submit_benchmark.sh \
    --model pca_ridge \
    --dataset song \
    --tasks "sex age context"

# Foundation 모델 (GPU 자동 추가)
./scripts/submit_benchmark.sh \
    --model swift \
    --dataset song \
    --tasks "sex age" \
    --gpu

# Dry-run (명령어만 출력)
./scripts/submit_benchmark.sh \
    --model neuromamba \
    --dataset lepetitprince \
    --tasks "sex f0" \
    --dry-run
```

### 옵션

| Option | Description | Default |
|--------|-------------|---------|
| `--model` | 모델 이름 | (필수) |
| `--dataset` | 데이터셋 이름 | (필수) |
| `--tasks` | 공백으로 구분된 task 목록 | (필수) |
| `--gpu` | GPU 요청 | false |
| `--node` | 노드 지정 | node1 |
| `--time` | 시간 제한 | 01:00:00 |
| `--mem` | 메모리 제한 | 32G |
| `--dry-run` | 제출 없이 명령어만 출력 | false |

### 모델별 환경

스크립트가 자동으로 올바른 Python 환경 선택:

| Model | Python Path | GPU |
|-------|-------------|-----|
| `pca_ridge` | `/scratch/.../neuromamba/bin/python` | No |
| `swift` | `/scratch/.../neuromamba/bin/python` | Yes |
| `neuromamba` | `/scratch/.../neuromamba/bin/python` | Yes |
| `brain_jepa` | `/scratch/.../brainjepa/bin/python` | Yes |

## Optimal Settings (실험별 최적 설정 자동화)

**목적**: (model, dataset, task) 조합별로 최적 설정(batch_size, GPU memory, time limit)을 자동 저장/적용

**현재 환경**: Transconnectome Lab Server (RTX A5000 24GB × 8)
- 다른 서버에서는 `configs/optimal/README.md` 참조하여 설정 수정 필요

### 파일 구조

```
configs/optimal/
├── settings.cache          # Shell-readable 설정 (bash에서 source)
├── settings.yaml           # YAML 설정 (Python용)
├── suggestions.yaml        # Batch 최적화 제안 (Claude 리마인드용)
├── settings.cache.template # 다른 서버용 템플릿
└── README.md               # 환경 문서 + 사용법
```

### 설정 조회 (Pure Bash - 로그인 노드에서 실행 가능)

```bash
# 모든 설정 조회
./scripts/get_optimal_settings.sh --model swift --dataset lepetitprince --task sex
# 출력: BATCH_SIZE="2" TIME_LIMIT="00:30:00" ...

# eval로 변수 설정
eval $(./scripts/get_optimal_settings.sh --model swift --dataset lepetitprince --task sex)
echo $BATCH_SIZE  # 2

# 특정 필드만 조회
./scripts/get_optimal_settings.sh --model neuromamba --dataset song --task age --field BATCH_SIZE
```

### 설정 우선순위

```
1. OVERRIDE__model__dataset__task  # 수동 설정 (최우선, 자동 업데이트 안됨)
2. SETTING__model__dataset__task   # 실험별 자동 학습된 설정
3. DEFAULT__model__SETTING         # 모델 기본값
4. 전역 기본값 (BATCH_SIZE=2, TIME_LIMIT=01:00:00)
```

### 자동 업데이트 (SLURM Job 완료 시)

`run_benchmark.py`가 Job 완료 후 자동으로:
1. `settings.cache`/`settings.yaml`에 GPU memory, time 기록
2. GPU 여유 있으면 `suggestions.yaml`에 batch 증가 제안 추가

```python
# run_benchmark.py에서 자동 호출됨
from beacon.core.optimal_settings import OptimalSettings
opt = OptimalSettings()
opt.update_from_result(result_yaml_path)
```

### Batch Size 제안 확인

Claude 세션 시작 시 `suggestions.yaml` 확인하여 제안 알림:
```yaml
# suggestions.yaml 예시
pending_suggestions:
  - model: swift
    dataset: lepetitprince
    task: sex
    current_batch_size: 2
    suggested_batch_size: 4
    reason: "GPU 사용률 42% (10.2GB / 24GB)"
```

### 다른 서버에서 사용

1. `cp configs/optimal/settings.cache.template configs/optimal/settings.cache`
2. 서버 스펙에 맞게 `SERVER_GPU_MEMORY_GB`, Python 경로 수정
3. 1-epoch 테스트 실행하여 설정 자동 학습

자세한 내용: `configs/optimal/README.md` 참조

## Usage Examples

### Scalar Task (Sex Classification)
```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import SexClassificationTask
from beacon.models import PCARidgeModel

dataset = LePetitPrinceDataset(data_dir='...', language='EN')
task = SexClassificationTask(dataset)
model = PCARidgeModel(n_components=50)

X_train, y_train, X_test, y_test = task.prepare_data()
model.fit(X_train, y_train)
predictions = model.predict(X_test)
results = task.evaluate(predictions, y_test)
```

### Foundation Model with auto_preprocess
```python
from beacon.models.foundation import NeuroMambaModel

model = NeuroMambaModel(
    task_type="classification",
    num_classes=2,
    auto_preprocess=True,
    data_dir="/storage/connectome/kimbo/ds003643"
)
# Pass raw fMRI data - preprocessing is handled internally
model.fit(X_train, y_train, subject_ids=train_ids)
predictions = model.predict(X_test, subject_ids=test_ids)
```

## Web Platform

Gradio-based dashboard for visualizing and sharing benchmark results.

### Launch

```bash
python -m beacon.web.app
# Local: http://localhost:7860
# Public: https://xxxxx.gradio.live (shared URL, 1주일 유효)
```

**Note**: `share=True`가 기본값으로 설정되어 있어 Gradio 터널링을 통해 공개 URL이 생성됨. 방화벽 뒤 서버에서도 외부 접속 가능.

### Tabs

| Tab | Purpose |
|-----|---------|
| Leaderboard | Rankings by benchmark, filterable by metric |
| Datasets | 5 datasets, 555 subjects, task catalog with difficulty |
| Comparison | Multi-model comparison with Radar & Bar charts |
| Submit | Upload eval.yaml, auto-validate, add to leaderboard |

### When to Use

| Scenario | Action |
|----------|--------|
| "How does my model rank?" | Submit result → Check Leaderboard |
| "Compare against baselines" | Comparison tab (multi-select) |
| "Which tasks are hardest?" | Datasets tab (difficulty levels) |
| "Need figures for paper" | Comparison tab (Radar/Bar charts) |

## Folder Structure (IMPORTANT)

**개인 노트와 코드 저장소를 분리**하여 git 문제 방지:

```
/scratch/connectome/kimbo/
├── beacon-benchmark/     ← Git repo (코드만)
│   ├── beacon/           # 패키지 코드
│   ├── configs/          # YAML 설정
│   ├── scripts/          # 실행 스크립트
│   ├── tests/            # 테스트
│   ├── logs/             # 실험 로그 (*.md, slurm_*.out/err)
│   └── results/          # 벤치마크 결과
│
└── beacon-notes/         ← 개인 노트 (Git 밖)
    ├── 00-Index.md       # 프로젝트 개요
    ├── 01-Daily/         # 일일 작업 로그
    ├── 02-Experiments/   # 실험 노트
    ├── 03-Literature/    # 논문 읽기 노트
    ├── 04-Ideas/         # 설계 문서
    └── 05-Published/     # 정리본
```

**규칙:**
- 개인 노트 (00-05)는 `beacon-notes/`에 저장
- 코드와 실험 로그는 `beacon-benchmark/`에서 관리
- 두 repo 모두 GitHub에 백업

## Documentation Rules

### Dataset/Task 추가 시 필수 업데이트

새로운 데이터셋이나 Task를 추가할 때 **반드시** 아래 파일들을 함께 업데이트:

| 파일 | 내용 | 필수 |
|------|------|------|
| `DATASETS.md` | 기술적 정보 (N, TR, storage path, task 목록) | ✅ |
| `TASKS.md` | 과학적 의미 (Why, How, Baseline, References) | ✅ |
| `beacon/web/data/schemas.py` | Web UI용 데이터 (DATASETS, *_TASKS 리스트) | ✅ |
| `beacon/datasets/*.py` | Dataset 클래스 구현 | ✅ |

### TASKS.md 포맷

각 Task는 아래 포맷을 따름:

```markdown
## BM-TASKNAME: Task Display Name

### What (무엇)
- 입력: fMRI 형태 (e.g., temporal mean, full timeseries)
- 출력: 예측 대상 (e.g., 7 classes, continuous value)

### Why (왜 중요한가)
- 뇌과학적 의미 (어떤 뇌 기능/네트워크와 관련?)
- 임상적/응용적 가치

### How (어떻게)
- Metric: Primary metric (e.g., Balanced Accuracy, Correlation)
- Baseline: Chance level, expected performance

### Datasets
- 이 task를 지원하는 데이터셋 목록

### References
- 관련 논문 (해당 task의 과학적 근거)
```

### 체크리스트

```
[ ] DATASETS.md에 데이터셋 기술 정보 추가
[ ] TASKS.md에 각 task의 과학적 의미 추가
[ ] schemas.py에 DatasetInfo, TaskInfo 추가
[ ] Dataset 클래스 구현 (load_annotation 포함)
[ ] 테스트 스크립트 작성 및 Job 제출
```

## Dataset Documentation Sync (IMPORTANT)

**목적**: 데이터셋 메타데이터의 Single Source of Truth (SSOT)를 유지하여 문서 간 불일치 방지

### 구조

```
configs/datasets/
├── _schema.yaml          # 메타데이터 스키마 정의
├── narratives.yaml       # 각 데이터셋의 SSOT
├── sherlock.yaml
├── emofilm.yaml
├── lepetitprince.yaml
└── ...

scripts/
└── sync_dataset_docs.py  # 동기화/검증 스크립트
```

### YAML 메타데이터 필수 필드

```yaml
id: ds00XXXX              # OpenNeuro ID
name: "Dataset Name"      # 전체 이름
n: 100                    # 피험자 수
tr: 1.5                   # TR (초)
scanner: "3T Siemens"     # 스캐너 정보
domains: [Language]       # 도메인 분류
status: ready             # ready/in_progress/blocked/raw
path: "/storage/..."      # 데이터 경로

key_papers:               # 관련 논문 (dataset + derivative)
  - title: "..."
    authors: "..."
    year: 2024
    journal: "Nature"
    doi: "10.1038/..."
    type: "dataset"       # dataset/derivative/extension
```

### 워크플로우

**새 데이터셋 추가 시:**
```bash
# 1. YAML 메타데이터 작성
cp configs/datasets/_schema.yaml configs/datasets/newdata.yaml
# 필드 채우기 (특히 key_papers!)

# 2. 일관성 체크
python scripts/sync_dataset_docs.py --check

# 3. DATASETS.md, 도메인별 md 수동 업데이트
# (TODO: 자동화 예정)

# 4. Comprehensive report 작성
cp docs/datasets/_templates/_DATASET-REPORT-TEMPLATE.md docs/datasets/newdata/newdata-report.md
```

**기존 데이터셋 메타데이터 수정 시:**
```bash
# 1. YAML 수정
vim configs/datasets/emofilm.yaml

# 2. 일관성 체크
python scripts/sync_dataset_docs.py --check

# 3. 불일치 있으면 관련 문서 수동 업데이트
#    - DATASETS.md (Master Table)
#    - DATASETS-0X-domain.md (해당 도메인 파일)
```

### 스크립트 사용법

```bash
# 모든 데이터셋 목록
python scripts/sync_dataset_docs.py --list

# 특정 데이터셋 정보 보기
python scripts/sync_dataset_docs.py --show narratives

# 일관성 체크 (YAML vs 문서)
python scripts/sync_dataset_docs.py --check
python scripts/sync_dataset_docs.py --check --dataset emofilm
```

### 논문 정보 관리 (key_papers)

각 데이터셋 YAML에 반드시 관련 논문 포함:
- **dataset**: 원 데이터셋 논문
- **derivative**: 해당 데이터셋 사용한 후속 연구
- **extension**: 확장 데이터셋

```yaml
key_papers:
  - title: "Original dataset paper"
    type: "dataset"
  - title: "Nature paper using this dataset"
    type: "derivative"
```

**논문 검색 시 참고:**
- OpenNeuro 페이지의 "Publications" 섹션
- Google Scholar에서 데이터셋 ID (dsXXXXXX) 검색
- 원 논문의 citation 추적

## Git Workflow

### Remotes

#### beacon-benchmark (코드)

| Remote | URL | Purpose |
|--------|-----|---------|
| `origin` | github.com/BogyeomKim/beacon-benchmark | Personal backup |
| `lab` | github.com/Transconnectome/beacon-benchmark | Lab sharing |

#### beacon-notes (개인 노트)

| Remote | URL | Purpose |
|--------|-----|---------|
| `origin` | github.com/BogyeomKim/beacon-notes | Personal backup (private) |

### Daily Workflow

```bash
# 1. 코드 작업 (beacon-benchmark/)
cd /scratch/connectome/kimbo/beacon-benchmark
git add . && git commit -m "message"
git push origin main   # Personal GitHub
git push lab main      # Lab GitHub

# 2. 노트 작업 (beacon-notes/)
cd /scratch/connectome/kimbo/beacon-notes
git add -A && git commit -m "Update notes"
git push origin main   # Personal GitHub (private)
```

**Key Points:**
- `beacon-benchmark/`: 코드 repo → origin (개인) + lab (공유)
- `beacon-notes/`: 노트 repo → origin만 (private, 백업용)
- 브랜치 전환 불필요 - 둘 다 `main` 브랜치만 사용
- 실험 로그 (`logs/*.md`)는 beacon-benchmark Git에 포함
