# BEACON Foundation Model Refactoring Plan

> 작성일: 2026-01-09
> 목적: Brain Foundation Model wrapper를 원본 코드와 통합하여 **재현성 확보** 및 **OOM 문제 해결**

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [현재 문제점 분석](#2-현재-문제점-분석)
   - 2.1 [OOM 문제의 근본 원인](#21-oom-문제의-근본-원인)
   - 2.2 [원본 대비 누락된 기능들](#22-원본-대비-누락된-기능들)
3. [모델별 원본 코드 분석](#3-모델별-원본-코드-분석)
   - 3.1 [SwiFT / NeuroMamba (SwiFT_v2)](#31-swift--neuromamba-swift_v2)
   - 3.2 [Brain-JEPA](#32-brain-jepa)
   - 3.3 [비교 요약](#33-비교-요약)
4. [아키텍처 설계: 경계선 정의](#4-아키텍처-설계-경계선-정의)
   - 4.1 [핵심 원칙](#41-핵심-원칙)
   - 4.2 [BEACON vs 원본 책임 분리](#42-beacon-vs-원본-책임-분리)
   - 4.3 [데이터 흐름도](#43-데이터-흐름도)
5. [캐시 형식 전략](#5-캐시-형식-전략)
   - 5.1 [모델별 캐시 형식](#51-모델별-캐시-형식)
   - 5.2 [SwiFT/NeuroMamba: frame_*.pt 형식](#52-swiftneuromamba-frame_pt-형식)
   - 5.3 [Brain-JEPA: ROI CSV/PT 형식](#53-brain-jepa-roi-csvpt-형식)
6. [구현 상세](#6-구현-상세)
   - 6.1 [SwiFT/NeuroMamba 통합](#61-swiftneuromamba-통합)
   - 6.2 [Brain-JEPA 통합](#62-brain-jepa-통합)
   - 6.3 [run_benchmark.py 수정](#63-run_benchmarkpy-수정)
7. [파일 구조](#7-파일-구조)
8. [구현 단계 (Phase)](#8-구현-단계-phase)
9. [검증 계획](#9-검증-계획)
10. [참조](#10-참조)

---

## 1. Executive Summary

### 문제
현재 BEACON의 Foundation Model wrapper가 **OOM 에러**를 발생시킴. 원인은 원본의 **lazy loading** 방식을 사용하지 않고 전체 데이터를 메모리에 올리기 때문.

### 해결책
**원본 코드를 최대한 그대로 사용**. BEACON은 캐시 생성 + 원본 호출 + 결과 수집만 담당.

### 핵심 결정

| 항목 | 결정 |
|------|------|
| **PyTorch Lightning** | 원본이 쓰면 씀 (SwiFT=PL, Brain-JEPA=Custom) |
| **DataLoader** | 원본 그대로 사용 (lazy loading 유지) |
| **캐시 형식** | 모델별로 원본 형식 맞춤 |
| **Training Loop** | 원본 그대로 사용 |
| **BEACON 역할** | 캐시 생성 → 원본 호출 → 결과 수집 |

---

## 2. 현재 문제점 분석

### 2.1 OOM 문제의 근본 원인

**현재 BEACON 코드 (문제)**:
```python
# run_benchmark.py:481-486
X_pool = [X_raw[i] for i in train_idx]  # 전체 데이터를 리스트로 메모리에

# swift.py fit()
def fit(self, X, y, ...):
    # 전체를 한번에 전처리
    X_preprocessed = self._preprocess_data(X, ...)  # 전체가 np.array로!

    # 전체를 TensorDataset으로
    dataset = TensorDataset(
        torch.from_numpy(X_preprocessed),  # 전체가 GPU로!
        torch.from_numpy(y)
    )
```

**원본 SwiFT_v2 코드 (정상)**:
```python
# datasets.py - __getitem__에서 필요한 것만 로드
def __getitem__(self, index):
    _, subject_name, subject_path, start_frame, ... = self.data[index]

    # 그때그때 파일에서 로드 (lazy loading)
    y = self.load_sequence(subject_path, start_frame, sequence_length, num_frames)

    return {"fmri_sequence": y, ...}

def load_sequence(self, subject_path, start_frame, sample_duration, num_frames):
    y = []
    for frame in range(start_frame, start_frame + sample_duration, stride):
        img_path = os.path.join(subject_path, f'frame_{frame}.pt')
        y_loaded = torch.load(img_path)  # 필요한 frame만!
        y.append(y_loaded)
    return torch.cat(y, dim=4)
```

**차이점**:
| 항목 | 현재 BEACON | 원본 SwiFT_v2 |
|------|-------------|---------------|
| 데이터 저장 | 메모리 (np.array) | 디스크 (frame_*.pt) |
| 로딩 시점 | fit() 호출 시 전체 | __getitem__에서 필요한 것만 |
| 메모리 사용 | O(N × 96³ × T) | O(batch × 96³ × seq_len) |
| GPU 메모리 | 전체 올림 | 배치만 올림 |

### 2.2 원본 대비 누락된 기능들

| 기능 | 원본 위치 | BEACON 현재 | 영향 |
|------|----------|-------------|------|
| **Lazy Loading** | `datasets.py:51-103` | ❌ 미구현 | **OOM 원인** |
| **Sliding Window** | `datasets.py:111-125` | ❌ 미구현 | 데이터 활용도 저하 |
| **Subject-wise Eval** | `pl_classifier.py:464-561` | ❌ 미구현 | 성능 과대평가 |
| **Augmentation** | `pl_classifier.py:157-193` | ❌ 미구현 | 재현성 저하 |
| **Label Scaling** | `pl_classifier.py:66-77` | ❌ 미구현 | Regression 성능 저하 |
| **Input Scaling** | `datasets.py:30-49` | 부분 구현 | 일부 방식 누락 |

---

## 3. 모델별 원본 코드 분석

### 3.1 SwiFT / NeuroMamba (SwiFT_v2)

**경로**: `/scratch/connectome/kimbo/SwiFT_v2/project/`

#### 구조
```
SwiFT_v2/project/
├── module/
│   ├── pl_classifier.py           # PyTorch Lightning 모듈 (핵심)
│   ├── models/
│   │   ├── swin4d_transformer_ver7.py  # SwiFT encoder
│   │   └── fmamba.py                   # NeuroMamba encoder
│   └── utils/data_preprocess_and_load/
│       ├── datasets.py             # Dataset 클래스들 (S1200, ABCD, UKB 등)
│       └── datasets_hdf5.py        # HDF5 버전
└── main.py                         # Entry point
```

#### Framework
- **PyTorch Lightning** 사용 ✅
- `pl.LightningModule` 상속
- `pl.Trainer`로 학습

#### 데이터 형식
```
{data_root}/
└── img/
    └── {subject_id}/
        ├── frame_0.pt      # (1, 96, 96, 96) 단일 timepoint
        ├── frame_1.pt
        ├── ...
        ├── frame_299.pt
        └── global_stats.pt  # mean, std, max 등 통계
```

#### 데이터 로딩 방식
```python
# datasets.py:51-103
def load_sequence(self, subject_path, start_frame, sample_duration, num_frames):
    y = []
    load_fnames = [f'frame_{frame}.pt' for frame in range(start_frame, start_frame+sample_duration, stride)]

    for fname in load_fnames:
        img_path = os.path.join(subject_path, fname)
        y_loaded = torch.load(img_path).unsqueeze(0)  # Lazy loading!
        y.append(y_loaded)

    y = torch.cat(y, dim=4)
    y = self.scale_input(y, subject_path)  # Normalization
    return y
```

#### Sliding Window
```python
# datasets.py:111-125
def _make_data_tuple_list(self, subject_path, i, subject_name, target, sex):
    num_frames = len(glob.glob(os.path.join(subject_path, 'frame_*')))
    session_duration = num_frames - self.sample_duration + 1

    start_frames = []
    for start_i in range(self.stride_within_seq):
        start_frames.extend(range(start_i, session_duration, self.stride))

    # (subject_idx, subject_name, path, start_frame, duration, num_frames, target, sex)
    data_tuple_list = [...]
    return data_tuple_list
```

#### Augmentation (monai 기반)
```python
# pl_classifier.py:157-193
def augment(self, img):
    B, C, H, W, D, T = img.shape
    img = rearrange(img, 'b c h w d t -> b t c h w d')

    rand_affine = monai_t.RandAffine(
        prob=0.5,
        rotate_range=(0.175, 0.175, 0.175),  # 10 degrees
        scale_range=(0.1, 0.1, 0.1),
        mode="bilinear",
        padding_mode="border",
    )
    rand_noise = monai_t.RandGaussianNoise(prob=0.3, std=0.1)
    rand_smooth = monai_t.RandGaussianSmooth(...)

    # 같은 시점의 모든 frame에 동일한 augmentation 적용
    for b in range(B):
        aug_seed = torch.randint(0, 10000000, (1,)).item()
        for t in range(T):
            comp.set_random_state(seed=aug_seed)
            img[b, t] = comp(img[b, t])

    return rearrange(img, 'b t c h w d -> b c h w d t')
```

#### Subject-wise Evaluation
```python
# pl_classifier.py:464-561
def _evaluate_metrics(self, aggregated_outputs, mode):
    subj_array = aggregated_outputs['subjects']
    subjects = np.unique(subj_array)

    subj_avg_logits = []
    for subj in subjects:
        # 같은 subject의 모든 segment logits 평균
        subj_logits = F.softmax(aggregated_outputs['logits'][subj_array == subj], -1)
        subj_logits = torch.mean(subj_logits, 0)
        subj_avg_logits.append(F.softmax(subj_logits, -1))

    # Subject-level에서 metric 계산
    bal_acc = balanced_accuracy_score(subj_targets, torch.argmax(subj_avg_logits, -1))
```

### 3.2 Brain-JEPA

**경로**: `/scratch/connectome/kimbo/Brain-JEPA/`

#### 구조
```
Brain-JEPA/
├── src/
│   ├── train.py                    # Custom training loop (핵심)
│   ├── helper.py                   # Model init, checkpoint
│   ├── datasets/
│   │   ├── ukbiobank_scale.py      # Pre-training dataset
│   │   └── hca_sex_datasets.py     # Downstream dataset
│   ├── models/
│   │   └── vision_transformer.py   # ViT encoder
│   └── masks/
│       └── spatialtemporal_multiblock.py  # Masking
└── configs/
    └── ukb_vitb_ep300.yaml         # Config
```

#### Framework
- **PyTorch Lightning 사용 안 함** ❌
- Custom training loop
- `torch.nn.parallel.DistributedDataParallel` 직접 사용

#### 데이터 형식
```
{data_root}/
└── time_series/
    └── {subject_id}/
        ├── fMRI.Schaefer17n400p.csv.gz      # 400 cortical ROIs
        └── fMRI.Tian_Subcortex_S3_3T.csv.gz # 50 subcortical ROIs
```

- **ROI가 이미 추출됨** (Schaefer400 + Tian50 = 450 ROIs)
- Voxel 데이터가 아님
- CSV 형식 (gzip 압축)

#### 데이터 로딩 방식
```python
# ukbiobank_scale.py:59-85
def __getitem__(self, idx):
    id = self.ids[idx]

    # CSV에서 로드 (ROI 이미 추출됨)
    ts_cortical = self._load_ts(id, self.cortical_file)      # (400, T)
    ts_subcortical = self._load_ts(id, self.subcortical_file) # (50, T)
    ts_array = np.concatenate((ts_subcortical, ts_cortical), axis=0)  # (450, T)

    # Robust scaling
    median, iqr = self.normalization_params['medians'], self.normalization_params['iqrs']
    ts_array = (ts_array - median[:, None]) / iqr[:, None]

    # Temporal downsampling (490 → 160)
    if self.downsample:
        ts_array = self._temporal_sampling(ts_array, start_idx, end_idx, num_frames=160)

    return {'fmri': ts}  # (1, 450, T)
```

#### Training Loop (Custom)
```python
# train.py:67-150
def main(args):
    # DDP 초기화
    world_size, rank = init_distributed()

    # DataLoader (원본 Dataset 사용)
    _, unsupervised_loader, unsupervised_sampler = make_ukbiobank1k(
        batch_size=batch_size,
        collator=mask_collator,
        ...
    )

    # Model 초기화
    encoder, predictor = init_model(...)
    encoder = DistributedDataParallel(encoder, ...)

    # Custom training loop
    for epoch in range(num_epochs):
        for batch in unsupervised_loader:
            # Forward
            loss = forward_pass(encoder, predictor, batch)

            # Backward
            loss.backward()
            optimizer.step()
```

### 3.3 비교 요약

| 항목 | SwiFT / NeuroMamba | Brain-JEPA |
|------|-------------------|------------|
| **경로** | `/scratch/.../SwiFT_v2/` | `/scratch/.../Brain-JEPA/` |
| **Framework** | PyTorch Lightning ✅ | Custom loop ❌ |
| **입력 형태** | Voxel (96×96×96×T) | ROI (450×T) |
| **데이터 형식** | `frame_*.pt` | CSV (gzip) |
| **전처리** | VoxelResampler 필요 | ROI 이미 추출됨 |
| **Lazy Loading** | frame 단위 `.pt` 로드 | CSV 전체 로드 |
| **Normalization** | znorm, minmax, robust | robust (IQR) |
| **학습 모듈** | `pl_classifier.py` | `train.py` |
| **Distributed** | PL Trainer | DDP 직접 |

---

## 4. 아키텍처 설계: 경계선 정의

### 4.1 핵심 원칙

1. **원본 코드 최대한 그대로 사용**
   - DataLoader, Training Loop, Evaluation 모두 원본 사용
   - 버그 추적, 재현성, 유지보수 용이

2. **모델별로 다른 전략**
   - SwiFT/NeuroMamba: PyTorch Lightning
   - Brain-JEPA: Custom loop
   - 통일하려고 하면 오히려 버그 발생

3. **BEACON은 인터페이스만 제공**
   - 캐시 생성
   - 원본 코드 호출
   - 결과 수집 및 저장

### 4.2 BEACON vs 원본 책임 분리

```
┌─────────────────────────────────────────────────────────────────┐
│                        BEACON 담당                              │
├─────────────────────────────────────────────────────────────────┤
│  1. 데이터셋 로드 및 발견                                        │
│     - LePetitPrinceDataset, NarrativesDataset, SONGDataset      │
│     - 메타데이터 관리 (sex, age, subject_id)                     │
│                                                                  │
│  2. 모델별 캐시 생성                                             │
│     - SwiFT/NeuroMamba → frame_*.pt (원본 형식)                  │
│     - Brain-JEPA → ROI CSV (원본 형식)                           │
│                                                                  │
│  3. CLI 인터페이스                                               │
│     - beacon run --model swift --dataset lepetitprince --task sex│
│                                                                  │
│  4. 결과 저장 및 평가                                            │
│     - EvalResult → YAML                                          │
│     - Web dashboard 연동                                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                     모델별 캐시 디렉토리
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              원본 코드 그대로 사용 (모델별로 다름)                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────┐  ┌─────────────────────────┐       │
│  │  SwiFT / NeuroMamba     │  │  Brain-JEPA             │       │
│  ├─────────────────────────┤  ├─────────────────────────┤       │
│  │ • PyTorch Lightning     │  │ • Custom training loop  │       │
│  │ • pl_classifier.py      │  │ • train.py              │       │
│  │ • datasets.py (S1200등) │  │ • ukbiobank_scale.py    │       │
│  │ • frame_*.pt lazy load  │  │ • CSV lazy load         │       │
│  │ • monai augmentation    │  │ • Masking collator      │       │
│  │ • Subject-wise eval     │  │ • DDP                   │       │
│  └─────────────────────────┘  └─────────────────────────┘       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### 4.3 데이터 흐름도

#### SwiFT / NeuroMamba
```
[BEACON]                              [원본 SwiFT_v2]
────────                              ────────────────

beacon run --model swift
    │
    ▼
LePetitPrinceDataset
    │ fMRI (T, X, Y, Z)
    ▼
VoxelResampler
    │ (96, 96, 96, T)
    ▼
┌─────────────────────┐
│ frame_*.pt 캐시 생성 │
│ (원본 형식 맞춤)     │
└─────────────────────┘
    │
    ▼
subject_dict 생성 ──────────────────► S1200 Dataset (원본)
                                          │
                                          ▼
                                      DataLoader (lazy load)
                                          │
                                          ▼
                                      LitClassifier (원본)
                                          │
                                          ├── augment()
                                          ├── forward()
                                          └── _evaluate_metrics()
                                          │
                                          ▼
결과 수집 ◄──────────────────────────  metrics dict
    │
    ▼
EvalResult → YAML
```

#### Brain-JEPA
```
[BEACON]                              [원본 Brain-JEPA]
────────                              ─────────────────

beacon run --model brainjepa
    │
    ▼
LePetitPrinceDataset
    │ fMRI (T, X, Y, Z)
    ▼
ROIExtractor
    │ (450, T)
    ▼
┌─────────────────────┐
│ ROI CSV 캐시 생성    │
│ (원본 형식 맞춤)     │
└─────────────────────┘
    │
    ▼
ids 리스트 생성 ────────────────────► fMRIDataset (원본)
                                          │
                                          ▼
                                      DataLoader (CSV load)
                                          │
                                          ▼
                                      train.py (원본)
                                          │
                                          ├── DDP
                                          ├── forward()
                                          └── evaluation
                                          │
                                          ▼
결과 수집 ◄──────────────────────────  metrics dict
    │
    ▼
EvalResult → YAML
```

---

## 5. 캐시 형식 전략

### 5.1 모델별 캐시 형식

**원칙**: 원본 DataLoader가 기대하는 형식 그대로 생성

| 모델 | 캐시 형식 | 이유 |
|------|----------|------|
| SwiFT | `frame_*.pt` | 원본 `load_sequence()` 그대로 사용 |
| NeuroMamba | `frame_*.pt` | SwiFT와 동일 (같은 repo) |
| Brain-JEPA | ROI CSV/PT | 원본 `_load_ts()` 그대로 사용 |

```
{cache_root}/
├── swift_frames/                    # SwiFT/NeuroMamba용
│   └── {dataset_name}/
│       └── {subject_id}/
│           ├── frame_0.pt
│           ├── frame_1.pt
│           ├── ...
│           └── global_stats.pt
│
└── brainjepa_roi/                   # Brain-JEPA용
    └── {dataset_name}/
        └── {subject_id}/
            ├── fMRI.Schaefer17n400p.csv.gz
            └── fMRI.Tian_Subcortex_S3_3T.csv.gz
```

### 5.2 SwiFT/NeuroMamba: frame_*.pt 형식

#### 원본이 기대하는 형식
```python
# 원본 datasets.py:51-64
def load_sequence(self, subject_path, start_frame, sample_duration, num_frames):
    load_fnames = [f'frame_{frame}.pt' for frame in range(start_frame, start_frame+sample_duration, stride)]
    for fname in load_fnames:
        img_path = os.path.join(subject_path, fname)
        y_loaded = torch.load(img_path).unsqueeze(0)  # 기대: (96, 96, 96)
        y.append(y_loaded)
    ...
```

#### BEACON이 생성해야 하는 것
```python
# beacon/preprocessing/cache_generator.py
class SwiFTCacheGenerator:
    def generate(self, fmri_4d: np.ndarray, subject_id: str, output_dir: Path):
        """
        Args:
            fmri_4d: (T, X, Y, Z) raw fMRI
            subject_id: e.g., "sub-EN001"
            output_dir: cache root directory
        """
        # 1. Resample to 96x96x96
        resampled = self.resampler.transform(fmri_4d)  # (96, 96, 96, T)

        # 2. Compute global stats
        global_mean = resampled.mean()
        global_std = resampled.std()
        global_max = resampled.max()

        # 3. Save frame by frame (원본 형식)
        subj_dir = output_dir / subject_id
        subj_dir.mkdir(parents=True, exist_ok=True)

        T = resampled.shape[-1]
        for t in range(T):
            frame = torch.from_numpy(resampled[..., t])  # (96, 96, 96)
            torch.save(frame, subj_dir / f'frame_{t}.pt')

        # 4. Save global stats (원본이 사용)
        torch.save({
            'global_mean': torch.tensor(global_mean),
            'global_std': torch.tensor(global_std),
            'global_max': torch.tensor(global_max),
        }, subj_dir / 'global_stats.pt')
```

### 5.3 Brain-JEPA: ROI CSV/PT 형식

#### 원본이 기대하는 형식
```python
# 원본 ukbiobank_scale.py:179-185
def _load_ts(self, id, file):
    file_path = os.path.join(self.ts_dir, id, file)
    df = pd.read_csv(file_path)  # gzip 자동 처리
    return df.iloc[:, 1:self.seq_length+1].values  # (n_rois, T)
```

#### BEACON이 생성해야 하는 것
```python
# beacon/preprocessing/cache_generator.py
class BrainJEPACacheGenerator:
    def generate(self, fmri_4d: np.ndarray, affine: np.ndarray,
                 subject_id: str, output_dir: Path):
        """
        Args:
            fmri_4d: (T, X, Y, Z) raw fMRI
            affine: NIfTI affine matrix
            subject_id: e.g., "sub-EN001"
            output_dir: cache root directory
        """
        # 1. Extract ROIs (Schaefer400 + Tian50)
        cortical_ts = self.roi_extractor.extract_schaefer400(fmri_4d, affine)  # (400, T)
        subcortical_ts = self.roi_extractor.extract_tian50(fmri_4d, affine)    # (50, T)

        # 2. Create DataFrames (원본 형식)
        subj_dir = output_dir / subject_id
        subj_dir.mkdir(parents=True, exist_ok=True)

        # Cortical
        df_cortical = pd.DataFrame(cortical_ts.T)  # (T, 400)
        df_cortical.insert(0, 'label_name', self.schaefer_labels)
        df_cortical.to_csv(subj_dir / 'fMRI.Schaefer17n400p.csv.gz',
                          compression='gzip', index=False)

        # Subcortical
        df_subcortical = pd.DataFrame(subcortical_ts.T)  # (T, 50)
        df_subcortical.insert(0, 'label_name', self.tian_labels)
        df_subcortical.to_csv(subj_dir / 'fMRI.Tian_Subcortex_S3_3T.csv.gz',
                             compression='gzip', index=False)
```

---

## 6. 구현 상세

### 6.1 SwiFT/NeuroMamba 통합

#### BEACON Wrapper 구조
```python
# beacon/models/foundation/swift.py

import sys
from pathlib import Path

@Registry.register_model("swift")
class SwiFTModel(BaseModel):
    """SwiFT wrapper - 원본 pl_classifier 직접 호출."""

    input_type = "voxel"

    def __init__(
        self,
        task_type: str = "classification",
        num_classes: int = 2,
        sequence_length: int = 20,
        stride_between_seq: float = 0.5,
        stride_within_seq: int = 1,
        checkpoint_path: Optional[str] = None,
        cache_dir: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.task_type = task_type
        self.num_classes = num_classes
        self.sequence_length = sequence_length
        self.stride_between_seq = stride_between_seq
        self.stride_within_seq = stride_within_seq
        self.checkpoint_path = checkpoint_path
        self.cache_dir = Path(cache_dir) if cache_dir else None

        # 원본 코드 경로 추가
        self._swift_path = Path("/scratch/connectome/kimbo/SwiFT_v2/project")

    def fit(self, X_raw, y, subject_ids, affine, **kwargs):
        """
        Args:
            X_raw: List of raw fMRI arrays [(T, X, Y, Z), ...]
            y: Labels array
            subject_ids: List of subject IDs
            affine: NIfTI affine matrix
        """
        # Step 1: 캐시 생성 (BEACON 담당)
        cache_dir = self._prepare_cache(X_raw, subject_ids, affine)

        # Step 2: subject_dict 생성 (원본 형식)
        subject_dict = self._make_subject_dict(subject_ids, y)

        # Step 3: 원본 코드 import
        sys.path.insert(0, str(self._swift_path))
        from module.pl_classifier import LitClassifier
        from module.utils.data_preprocess_and_load.datasets import S1200

        # Step 4: 원본 Dataset 생성 (lazy loading!)
        dataset = S1200(
            root=str(cache_dir),
            subject_dict=subject_dict,
            sequence_length=self.sequence_length,
            stride_between_seq=self.stride_between_seq,
            stride_within_seq=self.stride_within_seq,
            train=True,
            downstream_task="sex" if self.task_type == "classification" else "age",
            input_scaling_method="znorm_zeroback",
            shuffle_time_sequence=False,
            contrastive=False,
        )

        # Step 5: 원본 LitClassifier 생성
        import pytorch_lightning as pl

        data_module = self._create_data_module(dataset, subject_dict)

        model = LitClassifier(
            data_module=data_module,
            model="swin4d_small",  # or "fmamba_base" for NeuroMamba
            downstream_task="sex" if self.task_type == "classification" else "age",
            downstream_task_type=self.task_type,
            pretraining=False,
            num_classes=self.num_classes,
            learning_rate=1e-4,
            # ... 기타 하이퍼파라미터
        )

        # Checkpoint 로드 (있으면)
        if self.checkpoint_path:
            model.load_state_dict(torch.load(self.checkpoint_path))

        # Step 6: PyTorch Lightning Trainer
        trainer = pl.Trainer(
            max_epochs=50,
            accelerator="gpu",
            devices=1,
            callbacks=[
                pl.callbacks.EarlyStopping(monitor="valid_balacc", patience=10, mode="max"),
            ],
        )

        trainer.fit(model, data_module)

        self._model = model
        self._trainer = trainer
        return self

    def _prepare_cache(self, X_raw, subject_ids, affine) -> Path:
        """frame_*.pt 캐시 생성."""
        cache_generator = SwiFTCacheGenerator()

        for fmri, subj_id in zip(X_raw, subject_ids):
            subj_cache = self.cache_dir / subj_id
            if not subj_cache.exists():
                cache_generator.generate(fmri, subj_id, self.cache_dir)

        return self.cache_dir

    def _make_subject_dict(self, subject_ids, y) -> dict:
        """원본 Dataset이 기대하는 subject_dict 형식."""
        # {subject_id: (sex, target)}
        subject_dict = {}
        for subj_id, label in zip(subject_ids, y):
            sex = label if self.task_type == "classification" else 0
            target = label
            subject_dict[subj_id] = (sex, target)
        return subject_dict

    def predict(self, X_raw, subject_ids, affine, **kwargs):
        """Prediction with subject-wise aggregation."""
        # 원본의 validation_epoch_end 로직 사용
        ...
```

### 6.2 Brain-JEPA 통합

```python
# beacon/models/foundation/brain_jepa.py

@Registry.register_model("brainjepa")
class BrainJEPAModel(BaseModel):
    """Brain-JEPA wrapper - 원본 train.py 직접 호출."""

    input_type = "roi"

    def __init__(
        self,
        task_type: str = "classification",
        num_classes: int = 2,
        n_cortical_rois: int = 400,
        n_subcortical_rois: int = 50,
        checkpoint_path: Optional[str] = None,
        cache_dir: Optional[str] = None,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.task_type = task_type
        self.num_classes = num_classes
        self.n_cortical_rois = n_cortical_rois
        self.n_subcortical_rois = n_subcortical_rois
        self.checkpoint_path = checkpoint_path
        self.cache_dir = Path(cache_dir) if cache_dir else None

        # 원본 코드 경로
        self._jepa_path = Path("/scratch/connectome/kimbo/Brain-JEPA")

    def fit(self, X_raw, y, subject_ids, affine, **kwargs):
        """
        Args:
            X_raw: List of raw fMRI arrays [(T, X, Y, Z), ...]
            y: Labels array
            subject_ids: List of subject IDs
            affine: NIfTI affine matrix
        """
        # Step 1: ROI 캐시 생성 (BEACON 담당)
        cache_dir = self._prepare_cache(X_raw, subject_ids, affine)

        # Step 2: 원본 코드 import
        sys.path.insert(0, str(self._jepa_path))
        from src.datasets.ukbiobank_scale import fMRIDataset
        from src.train import main as train_main
        from src.helper import init_model, init_opt

        # Step 3: 원본 Dataset 생성
        # (원본은 ids 파일을 로드하므로, 우리 ids로 대체)
        dataset = self._create_dataset(cache_dir, subject_ids)

        # Step 4: 원본 training (Custom loop, no PL!)
        # 원본 train.py의 main() 함수 수정 필요하거나
        # 핵심 로직만 추출해서 호출

        # Option A: 원본 config 파일 생성 후 train_main() 호출
        # Option B: 핵심 로직만 복사해서 실행

        self._train_custom_loop(dataset, y)

        return self

    def _prepare_cache(self, X_raw, subject_ids, affine) -> Path:
        """ROI CSV 캐시 생성."""
        cache_generator = BrainJEPACacheGenerator()

        for fmri, subj_id in zip(X_raw, subject_ids):
            subj_cache = self.cache_dir / subj_id
            if not subj_cache.exists():
                cache_generator.generate(fmri, affine, subj_id, self.cache_dir)

        return self.cache_dir

    def _train_custom_loop(self, dataset, y):
        """원본 train.py의 custom loop 실행."""
        from torch.utils.data import DataLoader
        from torch.nn.parallel import DistributedDataParallel as DDP

        # 원본과 동일한 학습 로직
        loader = DataLoader(dataset, batch_size=16, shuffle=True)

        # Model init (원본 helper.py 사용)
        encoder, predictor = init_model(...)

        # Training loop (원본 train.py 로직)
        for epoch in range(num_epochs):
            for batch in loader:
                ...
```

### 6.3 run_benchmark.py 수정

```python
# scripts/run_benchmark.py (수정 버전)

def create_model(model_name: str, task_type: str, config: Dict, data_dir: str = None):
    """Create model instance - 원본 코드를 직접 사용하도록 수정."""

    # 캐시 디렉토리 설정
    cache_dir = Path(data_dir) / "derivatives" / ".beacon_cache"

    if model_name == "swift":
        from beacon.models.foundation.swift import SwiFTModel
        return SwiFTModel(
            task_type="classification" if task_type == "sex" else "regression",
            num_classes=2 if task_type == "sex" else 1,
            cache_dir=str(cache_dir / "swift_frames"),
            sequence_length=config.get("sequence_length", 20),
            checkpoint_path=config.get("checkpoint_path"),
        )

    elif model_name == "neuromamba":
        from beacon.models.foundation.neuromamba import NeuroMambaModel
        return NeuroMambaModel(
            task_type="classification" if task_type == "sex" else "regression",
            num_classes=2 if task_type == "sex" else 1,
            cache_dir=str(cache_dir / "swift_frames"),  # 같은 형식
            model_name=config.get("model_name", "fmamba_base"),
            checkpoint_path=config.get("checkpoint_path"),
        )

    elif model_name == "brainjepa":
        from beacon.models.foundation.brain_jepa import BrainJEPAModel
        return BrainJEPAModel(
            task_type="classification" if task_type == "sex" else "regression",
            num_classes=2 if task_type == "sex" else 1,
            cache_dir=str(cache_dir / "brainjepa_roi"),
            checkpoint_path=config.get("checkpoint_path"),
        )

    elif model_name == "pca_ridge":
        # Baseline은 기존 방식 유지
        from beacon.models.baselines import PCARidgeBaseline
        return PCARidgeBaseline(**config)


def run_evaluation(...):
    """원본이 subject-wise evaluation을 하므로 별도 처리 불필요."""

    # 기존 CV 로직은 유지하되,
    # model.fit()이 내부적으로 원본의 모든 기능 (augmentation, subject-wise eval) 사용

    model = create_model(model_name, task_type, config, data_dir)

    # fit()이 내부적으로 원본 pl_classifier 또는 train.py 호출
    model.fit(X_train, y_train, subject_ids=train_ids, affine=affine)

    # predict()도 원본의 subject-wise aggregation 사용
    y_pred = model.predict(X_test, subject_ids=test_ids, affine=affine)

    ...
```

---

## 7. 파일 구조

```
beacon/
├── models/
│   ├── base.py                      # BaseModel ABC (유지)
│   │
│   ├── baselines/
│   │   └── pca_ridge.py             # CPU baseline (유지)
│   │
│   ├── foundation/
│   │   ├── __init__.py
│   │   ├── swift.py                 # SwiFT wrapper (리팩토링)
│   │   ├── neuromamba.py            # NeuroMamba wrapper (리팩토링)
│   │   └── brain_jepa.py            # Brain-JEPA wrapper (리팩토링)
│   │
│   └── wrappers/                    # Seq2Seq wrappers (유지)
│       ├── base.py
│       ├── cross_attention.py
│       └── interpolation.py
│
├── preprocessing/
│   ├── base.py                      # BasePreprocessor (유지)
│   ├── voxel.py                     # VoxelResampler (유지)
│   ├── roi.py                       # ROIExtractor (유지)
│   │
│   └── cache/                       # NEW: 캐시 생성
│       ├── __init__.py
│       ├── base.py                  # BaseCacheGenerator
│       ├── swift_cache.py           # frame_*.pt 생성
│       └── brainjepa_cache.py       # ROI CSV 생성
│
└── core/
    └── config.py                    # 원본 코드 경로 설정 등

scripts/
├── run_benchmark.py                 # 수정 (원본 코드 호출)
├── run_benchmark_timeseries_fm.py   # 수정
└── submit_benchmark.sh              # 유지
```

---

## 8. 구현 단계 (Phase)

### Phase 1: 캐시 생성기 구현 (1주)

**목표**: 원본 DataLoader가 기대하는 형식으로 캐시 생성

| Task | 파일 | 설명 |
|------|------|------|
| SwiFT 캐시 생성기 | `preprocessing/cache/swift_cache.py` | frame_*.pt 생성 |
| Brain-JEPA 캐시 생성기 | `preprocessing/cache/brainjepa_cache.py` | ROI CSV 생성 |
| 테스트 | `tests/test_cache_generators.py` | 원본 DataLoader로 로드 가능 확인 |

### Phase 2: SwiFT/NeuroMamba 통합 (1주)

**목표**: 원본 pl_classifier 직접 호출

| Task | 파일 | 설명 |
|------|------|------|
| SwiFT wrapper 리팩토링 | `models/foundation/swift.py` | 원본 호출 |
| NeuroMamba wrapper 리팩토링 | `models/foundation/neuromamba.py` | 원본 호출 |
| 통합 테스트 | `tests/test_swift_integration.py` | 전체 파이프라인 테스트 |

### Phase 3: Brain-JEPA 통합 (1주)

**목표**: 원본 train.py 직접 호출

| Task | 파일 | 설명 |
|------|------|------|
| Brain-JEPA wrapper 리팩토링 | `models/foundation/brain_jepa.py` | 원본 호출 |
| 통합 테스트 | `tests/test_brainjepa_integration.py` | 전체 파이프라인 테스트 |

### Phase 4: run_benchmark.py 수정 및 검증 (1주)

**목표**: 전체 벤치마크 파이프라인 검증

| Task | 파일 | 설명 |
|------|------|------|
| run_benchmark.py 수정 | `scripts/run_benchmark.py` | 새 wrapper 사용 |
| 원본 재현 테스트 | - | 원본 코드 결과와 비교 |
| OOM 테스트 | - | 대규모 데이터셋에서 메모리 확인 |

---

## 9. 검증 계획

### 9.1 재현성 테스트

| 테스트 | 방법 | 기대 결과 |
|--------|------|----------|
| 원본 결과 재현 | 원본 SwiFT_v2로 학습 vs BEACON으로 학습 | 동일한 성능 |
| Subject-wise eval | segment-wise vs subject-wise 비교 | subject-wise가 더 낮음 (올바름) |
| Augmentation 효과 | aug on vs off | aug on이 더 높음 |

### 9.2 OOM 테스트

| 테스트 | 데이터셋 | 기대 결과 |
|--------|---------|----------|
| 소규모 | LePetitPrince (N=73) | 통과 |
| 중규모 | Narratives (N=345) | 통과 |
| 대규모 | 전체 합산 (N=500+) | 통과 |

### 9.3 성능 벤치마크

| 모델 | 데이터셋 | Task | 기대 성능 |
|------|---------|------|----------|
| SwiFT | LePetitPrince | sex | Balanced Acc > 0.7 |
| NeuroMamba | LePetitPrince | sex | Balanced Acc > 0.7 |
| Brain-JEPA | LePetitPrince | sex | Balanced Acc > 0.7 |

---

## 10. 참조

### 원본 코드 경로

| 모델 | 경로 |
|------|------|
| SwiFT/NeuroMamba | `/scratch/connectome/kimbo/SwiFT_v2/project/` |
| Brain-JEPA | `/scratch/connectome/kimbo/Brain-JEPA/` |

### 핵심 파일

**SwiFT_v2**:
- `module/pl_classifier.py` - PyTorch Lightning 모듈
- `module/utils/data_preprocess_and_load/datasets.py` - Dataset 클래스들
- `module/models/swin4d_transformer_ver7.py` - SwiFT encoder
- `module/models/fmamba.py` - NeuroMamba encoder

**Brain-JEPA**:
- `src/train.py` - Custom training loop
- `src/datasets/ukbiobank_scale.py` - Dataset
- `src/models/vision_transformer.py` - ViT encoder

### BEACON 현재 코드

- `beacon/models/foundation/swift.py` - 현재 SwiFT wrapper
- `beacon/models/foundation/neuromamba.py` - 현재 NeuroMamba wrapper
- `beacon/models/foundation/brain_jepa.py` - 현재 Brain-JEPA wrapper
- `scripts/run_benchmark.py` - 벤치마크 스크립트
