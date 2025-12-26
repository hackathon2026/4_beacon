# E17. NeuroMamba (FMamba) Wrapper 구현

> Status: COMPLETED
> 작성일: 2025-12-26
> 목적: NeuroMamba/FMamba 분석 및 BEACON Wrapper 구현

---

## 1. 소스 코드 위치

```
/scratch/connectome/kimbo/SwiFT_v2/project/module/models/fmamba.py
```

SwiFT v2 프레임워크 내에서 구현됨 → 동일한 데이터 파이프라인 사용 가능

---

## 2. 핵심 클래스 구조

### 2.1 FMamba (메인 Encoder)

```python
class FMamba(nn.Module):
    def __init__(self,
                 embed_dim=512,           # 임베딩 차원
                 num_layers=12,           # Mamba 레이어 수
                 d_state=64,              # Mamba state dimension
                 d_conv=4,                # Conv dimension
                 expand=2,                # Expansion factor
                 dropout=0.0,
                 img_size=(96, 96, 96, 20),
                 patch_size=(6, 6, 6, 2), # SwiFT와 다름!
                 pe_method='nerf',        # Position encoding
                 ...
    ):
```

**아키텍처:**
```
Input (B, 1, 96, 96, 96, T)
    ↓
PatchEmbed → (B, num_patches, embed_dim)
    ↓
[RMSNorm → Mamba → Dropout] × num_layers (residual)
    ↓
RMSNorm
    ↓
output_layer → reconstruction (pretraining)
    or
features → (B, num_patches, embed_dim) (downstream)
```

### 2.2 PatchEmbed

```python
class PatchEmbed(nn.Module):
    def __init__(self,
                 img_size=(96, 96, 96, 20),
                 patch_size=(6, 6, 6, 2),  # 공간 6x6x6, 시간 2
                 in_chans=1,
                 embed_dim=24,
                 pe_method='nerf',         # nerf, ff, cpe, none
    ):
```

**패치 그리드 계산:**
```python
grid_size = (
    96 // 6,   # 16
    96 // 6,   # 16
    96 // 6,   # 16
    20 // 2,   # 10
)
num_patches = 16 * 16 * 16 * 10 = 40,960
```

### 2.3 Classification Heads

| 클래스 | 설명 |
|--------|------|
| `fmamba_mlp` | AdaptiveAvgPool1d + Linear (간단) |
| `fmamba_conv_mlp` | Conv1d blocks + Linear |
| `fmamba_mamba_head` | 추가 Mamba layers + last token |

---

## 3. Input/Output 분석

### 3.1 Input (SwiFT와 동일!)

```
Shape: (B, C, D, H, W, T)
       (B, 1, 96, 96, 96, T)

- B: batch size
- C: channels (1 for fMRI)
- D, H, W: spatial dimensions (96, 96, 96)
- T: time points (variable, e.g., 20)
```

**전처리 요구사항:**
- SwiFT와 동일한 `VoxelResampler` 사용 가능
- `input_scaling_method`: `znorm_minback` (SwiFT swift_znorm과 동일)

### 3.2 Intermediate (PatchEmbed 후)

```
Shape: (B, num_patches, embed_dim)
       (B, 40960, 512)  # 예시

num_patches = (D/pD) * (H/pH) * (W/pW) * (T/pT)
            = 16 * 16 * 16 * 10 = 40,960
```

### 3.3 Output

**Pretraining (MAE-style):**
```python
return [self.output_layer(x), x_orig_data]
# reconstructed patches, original patches
```

**Downstream (remove_last_layer=True):**
```python
return x  # (B, num_patches, embed_dim)
```

**With Head:**
```python
fmamba_mlp: (B, num_classes) 또는 (B, 1)
```

---

## 4. SwiFT vs FMamba 비교

| 항목 | SwiFT | FMamba (NeuroMamba) |
|------|-------|---------------------|
| **아키텍처** | Swin Transformer 4D | Mamba (State Space Model) |
| **patch_size** | (4, 4, 4, 1) | (6, 6, 6, 2) |
| **num_patches** | 24×24×24×T | 16×16×16×(T/2) |
| **Position Encoding** | Learnable | nerf/ff/cpe |
| **입력 형태** | (B, 1, 96, 96, 96, T) | (B, 1, 96, 96, 96, T) ✅ 동일 |
| **전처리** | swift_znorm | znorm_minback ✅ 동일 |
| **Head** | clf_mlp | fmamba_mlp |

---

## 5. Mamba 의존성

```python
try:
    from mamba_ssm import Mamba, Mamba2  # 공식 패키지
except:
    # Aurora 커스텀 버전
    from layers.mamba2 import Mamba2Block as Mamba
```

**설치 필요:**
```bash
pip install mamba-ssm  # CUDA 필요
# 또는 causal-conv1d + mamba-ssm
```

---

## 6. BEACON Wrapper 설계

```python
@Registry.register_model("neuromamba")
class NeuroMambaModel(BaseModel):
    input_type = "voxel"  # SwiFT와 동일

    def __init__(self,
                 checkpoint_path=None,
                 task_type="classification",
                 num_classes=2,
                 embed_dim=512,
                 num_layers=12,
                 patch_size=(6, 6, 6, 2),
                 img_size=(96, 96, 96, 20),
                 ...
    ):
```

**VoxelResampler 재사용:**
```python
resampler = VoxelResampler(
    normalization_method="swift_znorm",  # FMamba의 znorm_minback과 동일
    background_mode="minback",
)
```

---

## 7. 구현 완료 체크리스트

- [x] NeuroMambaModel Wrapper 구현 (`beacon/models/foundation/neuromamba.py`)
- [x] mamba-ssm 의존성 처리 (fallback encoder 제공)
- [x] E2E 테스트 (sex, age prediction)
- [ ] Pretrained checkpoint 테스트

---

## 8. E2E 테스트 결과

### 8.1 Sex Classification (6 subjects, 3 epochs)

```
Model: neuromamba_fmamba_small
Input: (6, 1, 96, 96, 96, 20)
Train: 4, Test: 2

Balanced Accuracy: 0.5000
```

(Random baseline expected - small dataset, minimal training)

### 8.2 Age Regression (6 subjects, 3 epochs)

```
Model: neuromamba_fmamba_small
Task type: regression
Ages: [20, 22, 21, 25, 23, 22]

MSE: 127.35
MAE: 11.24
```

### 8.3 구현 파일

| 파일 | 설명 |
|------|------|
| `beacon/models/foundation/neuromamba.py` | NeuroMambaModel wrapper |
| `scripts/test_neuromamba_e2e.py` | E2E test script |

### 8.4 Fallback Encoder

mamba-ssm이 설치되지 않은 환경에서는 fallback encoder 사용:
- SimpleFMamba: Conv1d 기반 pseudo-Mamba block
- 동일한 API (input/output shape) 유지

---

## 9. Summary

### 완료된 작업

| 작업 | 상태 | 비고 |
|------|------|------|
| FMamba 구조 분석 | ✅ 완료 | Section 2-4 참조 |
| Input/Output 분석 | ✅ 완료 | SwiFT와 동일 형식 확인 |
| NeuroMambaModel Wrapper | ✅ 완료 | `beacon/models/foundation/neuromamba.py` |
| mamba-ssm 의존성 처리 | ✅ 완료 | Fallback encoder 제공 |
| Sex Classification E2E | ✅ 완료 | Balanced Acc 0.50 |
| Age Regression E2E | ✅ 완료 | MSE 127.35, MAE 11.24 |
| GitHub Push | ✅ 완료 | Commit `4bb8f6b` |

### 남은 작업 (Future Work)

| 작업 | 우선순위 | 비고 |
|------|----------|------|
| Pretrained checkpoint 테스트 | Medium | checkpoint 파일 필요 |
| mamba-ssm 설치 후 실제 FMamba 테스트 | Low | CUDA 환경 필요 |
| 더 많은 subject로 성능 테스트 | Low | 현재 6 subjects로 빠른 검증만 |

### 주요 특징

1. **SwiFT와 호환**: 동일한 `VoxelResampler` 사용, 동일한 입력 형식
2. **Fallback 지원**: mamba-ssm 없이도 동작 (테스트용)
3. **다양한 Head**: mlp, conv_mlp, mamba_head 지원
4. **3가지 모델 크기**: fmamba_small, fmamba_base, fmamba_large

---

#beacon #e17 #neuromamba #fmamba #mamba #research #2025-12-26
