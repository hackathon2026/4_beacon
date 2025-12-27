# E17: NeuroMamba Implementation

**Date**: 2025-12-27
**Status**: DONE

---

## Overview

NeuroMamba는 State Space Model (Mamba) 기반의 4D fMRI Foundation Model로, SwiFT_v2 (FMamba) 논문에서 제안됨.

## Architecture

### 핵심 특징

| 특성 | 값 | 비고 |
|------|---|------|
| **Input** | (N, 1, 96, 96, 96, T) | Voxel 4D fMRI |
| **Encoder** | FMamba (State Space Model) | O(n) linear complexity |
| **Sequence Length** | 20 (default) | 시간축 길이 |
| **Output** | (N, T', D) | T' = sequence_length, D = embed_dim |

### Transformer vs Mamba

```
Transformer: O(n²) attention complexity
     ↓
Mamba: O(n) linear complexity → 긴 시퀀스에 효율적
```

### FMAMBA_CONFIG (모델 크기별 설정)

```python
FMAMBA_CONFIG = {
    'small': {
        'embed_dim': 96,
        'depth': 24,
        'num_heads': 6,
    },
    'base': {  # Default
        'embed_dim': 768,
        'depth': 12,
        'num_heads': 12,
    },
    'large': {
        'embed_dim': 1024,
        'depth': 24,
        'num_heads': 16,
    }
}
```

---

## Model Components

### 1. PatchEmbed3D
4D fMRI를 패치로 분할하여 임베딩:
```python
# Input: (B, 1, 96, 96, 96, T)
# After PatchEmbed: (B, num_patches, embed_dim)
# num_patches = (96/16)³ × T = 6³ × 20 = 4320 patches (patch_size=16)
```

### 2. FMamba Encoder (Fallback: SimpleMambaEncoder)

**FMamba (원본)**:
- Intel Extension for PyTorch (IPEX) 필요
- SSM (State Space Model) 기반

**SimpleMambaEncoder (Fallback)**:
- FMamba 사용 불가시 자동 사용
- Linear + LayerNorm + GELU 구조
- 기능적으로 동등하지만 SSM 특성 없음

```python
# Fallback 사용 조건
try:
    from fmamba import FMamba
except ImportError:
    # "FMamba not available, using fallback encoder"
    self.encoder = SimpleMambaEncoder(...)
```

### 3. Task-Specific Heads

**Classification (sex)**:
```python
self.head = nn.Sequential(
    nn.LayerNorm(embed_dim),
    nn.Linear(embed_dim, num_classes)  # 2 for binary
)
# Output: (N,) logits → BCEWithLogitsLoss
```

**Regression (age)**:
```python
self.head = nn.Sequential(
    nn.LayerNorm(embed_dim),
    nn.Linear(embed_dim, 1)
)
# Output: (N,) predictions → MSELoss
```

---

## Preprocessing Pipeline

### VoxelResampler

SwiFT와 동일한 전처리:

```python
resampler = VoxelResampler(
    target_shape=(96, 96, 96),
    normalization_method='swift_znorm',  # Z-normalization per subject
    cache_dir=cache_dir,                 # 캐싱 지원
    target_time_len=20,                  # 시간축 패딩/자르기
    use_center_padding=True,             # 중앙 패딩
)

# Input: Raw fMRI (X, Y, Z, T) 다양한 크기
# Output: (1, 96, 96, 96, T) 정규화된 voxel
```

### Auto-Preprocessing with Caching

```python
model = NeuroMambaModel(
    auto_preprocess=True,
    cache_dir="/path/to/cache",
    data_dir="/path/to/dataset"
)

# 첫 실행: fMRI → resample → .pt 저장
# 이후 실행: .pt 파일 직접 로드 (빠름)
```

캐시 경로:
```
{data_dir}/derivatives/.beacon_cache/voxel_cache/
├── sub-EN057_task-lppEN_bold_resampled.pt
├── sub-EN058_task-lppEN_bold_resampled.pt
└── ...
```

---

## Training Details

### Hyperparameters

```python
TRAINING_CONFIG = {
    'learning_rate': 1e-4,
    'weight_decay': 0.01,
    'epochs': 50,
    'batch_size': 4,
    'patience': 5,  # Early stopping
}
```

### Loss Functions

| Task | Loss | 비고 |
|------|------|------|
| Classification | BCEWithLogitsLoss | Binary (sex) |
| Regression | MSELoss | Continuous (age) |

### Training Loop

```python
for epoch in range(epochs):
    for batch in dataloader:
        outputs = model(batch_x)

        if classification:
            outputs = outputs.view(-1)  # 중요: batch_size=1 대응
            loss = criterion(outputs, batch_y)
        else:
            loss = criterion(outputs.squeeze(), batch_y)

        loss.backward()
        optimizer.step()

    # Early stopping check
    if val_loss < best_loss:
        patience_counter = 0
    else:
        patience_counter += 1
        if patience_counter >= patience:
            break
```

---

## Bug Fixes

### 1. BCE Loss Shape Mismatch (2025-12-27)

**문제**:
```python
# batch_size=1일 때
outputs.squeeze()  # torch.Size([]) - scalar!
batch_y            # torch.Size([1])
# → ValueError: Target size (torch.Size([1])) != input size (torch.Size([]))
```

**해결**:
```python
outputs = outputs.view(-1)  # Always (batch_size,) 유지
```

### 2. FMamba Import Error

**문제**: `intel_extension_for_pytorch` 없으면 FMamba import 실패

**해결**: SimpleMambaEncoder fallback 사용
```
FMamba not available (No module named 'intel_extension_for_pytorch'), using fallback encoder
```

---

## Performance (Preliminary)

### LePetitPrince (49 subjects)

| Task | Metric | Value | 비고 |
|------|--------|-------|------|
| Sex | Balanced Acc | ~0.60 | Fold 1 결과 |
| Age | MSE | ~87.6 | Fold 1 진행 중 |

**Note**: Fallback encoder 사용, pretrained weights 미사용

---

## File Locations

| 파일 | 경로 |
|------|------|
| Model | `beacon/models/foundation/neuromamba.py` |
| Preprocessor | `beacon/preprocessing/voxel.py` |
| Benchmark | `scripts/run_benchmark.py` |
| E2E Test | `scripts/test_neuromamba_e2e.py` |

---

## Usage

### 표준 벤치마크 실행

```bash
# SLURM 제출
sbatch --job-name=neuromamba_sex \
  --partition=debug \
  --nodelist=node1 \
  --gres=gpu:1 \
  --wrap="/home/connectome/kimbo/.conda/envs/swiftio/bin/python -u \
    scripts/run_benchmark.py --model neuromamba --task sex"
```

### Python API

```python
from beacon.models.foundation import NeuroMambaModel

model = NeuroMambaModel(
    task_type="classification",
    num_classes=2,
    auto_preprocess=True,
    data_dir="/storage/connectome/kimbo/ds003643"
)

model.fit(X_train, y_train, subject_ids=train_ids, affine=affine)
predictions = model.predict(X_test, subject_ids=test_ids, affine=affine)
```

---

## Related Logs

- E16: Foundation Model Wrappers (Brain-JEPA, SwiFT)
- E18: Seq2Seq Wrappers (Timeseries용)
- E06b: Preprocessor Interface

---

## TODO

- [ ] Pretrained checkpoint 적용
- [ ] FMamba (원본 SSM encoder) 테스트 (IPEX 환경 구축)
- [ ] Timeseries task 지원 (Seq2Seq wrapper 적용)
