# RTX A5000 + Mamba2 Triton 커널 호환성 문제

**날짜**: 2025-01-10
**환경**: Transconnectome Lab Server (RTX A5000 24GB × 8, node1/node3)
**상태**: Hold (GPU 호환성 문제로 중단)

---

## 사용 중인 코드베이스

### 1. 원본 코드 (주빈 선생님)

- **Repository**: `https://github.com/Transconnectome/SwiFT_v2`
- **Branch**: `aurora`
- **경로**: `/scratch/connectome/kimbo/SwiFT_v2/project/module/models/fmamba.py`

Aurora 브랜치는 Intel Aurora 슈퍼컴퓨터용으로 작성되어 다음 import 포함:
```python
import intel_extension_for_pytorch as ipex
import oneccl_bindings_for_pytorch as torch_ccl
```

### 2. 로컬 수정 버전

Aurora import를 제거하고 표준 mamba-ssm 사용하도록 수정:
- **경로**: `/scratch/connectome/kimbo/beacon-benchmark/scripts/fmamba_local/fmamba.py`

주요 수정사항:
```python
# Aurora imports 제거
# import intel_extension_for_pytorch as ipex  # 제거
# import oneccl_bindings_for_pytorch as torch_ccl  # 제거

# Mamba1 → Mamba2 변경 (체크포인트 호환)
from mamba_ssm import Mamba2

# headdim 파라미터 추가 (nheads=2에 맞춤)
Mamba2(d_model=embed_dim, headdim=256, ...)
```

### 3. 체크포인트 호환성 수정

5M_E256.pt 체크포인트와 호환되도록 아키텍처 수정:

| 설정 | 기존 코드 | 체크포인트 실제값 | 수정 |
|------|----------|------------------|------|
| Mamba 버전 | Mamba1 | Mamba2 | Mamba2로 변경 |
| num_layers | 8 | 12 | 12로 변경 |
| nheads | 8 | 2 | headdim=256 추가 |
| key name | conv1d | conv_xBC | 매핑 추가 |

---

## 실험 스크립트

### 메인 스크립트

**경로**: `/scratch/connectome/kimbo/beacon-benchmark/scripts/run_neuromamba_fixed.py`

```python
# 주요 설정
CHECKPOINT_PATH = "/storage/connectome/jubin/neuromamba/5M_E256.pt"
EMBED_DIM = 256

# 모델 생성 (수정된 아키텍처)
encoder = FMamba(
    embed_dim=256,
    num_layers=12,      # 체크포인트에 맞춤
    headdim=256,        # nheads=2에 맞춤
    d_state=64,
    d_conv=4,
    expand=2,
    img_size=(96, 96, 96, 20),
    patch_size=(6, 6, 6, 2),
    ...
)
```

지원 전략:
- `scratch`: 랜덤 초기화, 전체 학습
- `lp`: Linear Probing (encoder frozen)
- `lpft`: LP-FT (Stage1: LP, Stage2: Fine-tune)
- `lpft_v3`: + warmup, cosine schedule
- `lpft_v4`: + LLRD (Layer-wise LR Decay)

### Job 스크립트

**경로**: `/scratch/connectome/kimbo/beacon-benchmark/scripts/jobs/nm_scratch_sex_v2.sh`

```bash
#!/bin/bash
#SBATCH --job-name=nm_scratch_sex
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00

export PYTHONUNBUFFERED=1

/storage/connectome/jubin/neuromamba_env/bin/python scripts/run_neuromamba_fixed.py \
    --task sex \
    --strategy scratch \
    --epochs 50 \
    --batch-size 4
```

---

## 데이터 전처리

### 전처리 파이프라인

1. **입력**: fMRIPrep 출력 NIfTI (MNIColin27 space)
2. **리샘플링**: 96×96×96 voxel로 변환
3. **정규화**: z-score (zero background)
4. **출력**: frame_*.pt 파일 (per-run)

### 전처리 스크립트

**경로**: `/scratch/connectome/kimbo/beacon-benchmark/scripts/preprocess_lpp_parallel.py`

```python
# 병렬 처리 (32 workers)
# 출력: .beacon_cache/frames/lepetitprince/{subject}/run-{XX}/frame_*.pt
```

### 전처리 현황

| 언어 | Subjects | Runs | 상태 |
|------|----------|------|------|
| EN | 49 | 441 | 완료 |
| CN | 35 | 315 | 완료 |
| FR | 28 | 252 | 완료 |

### LazyVoxelDataset

**경로**: `/scratch/connectome/kimbo/beacon-benchmark/beacon/datasets/lazy_voxel_dataset.py`

Multi-run 지원 추가:
```python
LazyVoxelDataset(
    subject_dict={"sub-EN057": (0, 25.0), ...},
    frames_dir=".beacon_cache/frames/lepetitprince",
    multi_run=True,  # run-* 하위 폴더 탐색
    ...
)
```

---

## 실행 환경

### Python 환경

**경로**: `/storage/connectome/jubin/neuromamba_env`

```
Python: 3.10
PyTorch: 2.3.0+cu121
mamba-ssm: 2.2.5
causal-conv1d: 1.4.0
triton: 2.3.0
```

### 하드웨어

| 항목 | 스펙 |
|------|------|
| GPU | NVIDIA RTX A5000 24GB × 8 |
| Compute Capability | 8.6 (Ampere) |
| Shared Memory/SM | 100KB |
| 노드 | node1, node3 (GPU), node2, node4 (CPU) |

---

## 오류 메시지

```
triton.runtime.errors.OutOfResources: out of resource: shared memory
Required: 336128 bytes (328KB)
Hardware limit: 101376 bytes (99KB)
```

## 문제 원인

### 1. GPU Shared Memory 제한

GPU는 각 Streaming Multiprocessor(SM)당 "shared memory"라는 빠른 메모리를 가지고 있습니다.

| GPU | Compute Capability | Shared Memory/SM |
|-----|-------------------|------------------|
| RTX A5000 | 8.6 (Ampere) | 100KB |
| RTX A6000 | 8.6 (Ampere) | 100KB |
| H100 | 9.0 (Hopper) | 228KB |
| A100 | 8.0 (Ampere) | 164KB |

### 2. Mamba2 Triton 커널 요구사항

Mamba2는 Triton으로 최적화된 커널을 사용합니다. 이 커널이 backward pass에서 **328KB의 shared memory**를 요구하는데, RTX A5000은 **99KB**만 제공합니다.

```
Required: 336,128 bytes ≈ 328KB
Available: 101,376 bytes ≈ 99KB
Gap: ~3.3배 부족
```

### 3. 왜 Forward는 되고 Backward에서 실패?

```python
# Forward pass - 성공
features = encoder(frames)  # 작동

# Backward pass - 실패
loss.backward()  # _chunk_state_bwd_db_kernel에서 OOM
```

Forward pass 커널은 더 작은 shared memory를 사용하지만, backward pass 커널(`_chunk_state_bwd_db_kernel`)은 gradient 계산을 위해 더 많은 shared memory가 필요합니다.

## 전체 에러 로그

```
  File "/scratch/connectome/kimbo/beacon-benchmark/scripts/run_neuromamba_fixed.py", line 274, in train_epoch
    loss.backward()
  File "/storage/connectome/jubin/neuromamba_env/lib/python3.10/site-packages/torch/_tensor.py", line 581, in backward
    torch.autograd.backward(
  ...
  File "/storage/connectome/jubin/neuromamba_env/lib/python3.10/site-packages/mamba_ssm/ops/triton/ssd_chunk_state.py", line 832, in _chunk_state_bwd_db
    _chunk_state_bwd_db_kernel[grid_db](
  ...
  File "/storage/connectome/jubin/neuromamba_env/lib/python3.10/site-packages/triton/compiler/compiler.py", line 374, in _init_handles
    raise OutOfResources(self.metadata.shared, max_shared, "shared memory")
triton.runtime.errors.OutOfResources: out of resource: shared memory, Required: 336128, Hardware limit: 101376.
```

## 주빈 선생님 환경 추정

주빈 선생님은 아마도:
- **A100/H100 GPU** (shared memory가 더 큼)
- **Aurora 슈퍼컴퓨터** (Intel GPU, 다른 백엔드)

에서 테스트했을 것입니다. Aurora 브랜치에 `intel_extension_for_pytorch` import가 있었던 것도 이를 뒷받침합니다.

## 해결 방안

1. **A100/H100 GPU 사용** - shared memory 충분
2. **Mamba1 사용** - 다른 커널 구현 (호환성 확인 필요)
3. **chunk_size 줄이기** - Mamba2 설정 수정 (성능 저하 가능)
4. **CUDA fallback** - Triton 대신 순수 CUDA 커널 (느림)

## 확인 필요 사항

- [ ] 주빈 선생님께 학습에 사용한 GPU 종류 확인
- [ ] Mamba2 설정에서 chunk_size 조절 가능 여부 확인
- [ ] mamba-ssm 버전별 RTX A5000 호환성 확인

## 관련 정보

- **Checkpoint**: `/storage/connectome/jubin/neuromamba/5M_E256.pt`
- **Environment**: `/storage/connectome/jubin/neuromamba_env`
- **mamba-ssm version**: 2.2.5
- **PyTorch version**: 2.3.0+cu121

---

## 추가 테스트 결과 (2026-01-10)

주빈 선생님 제안: "체크포인트 불러와서 말고 embed_dim 128로 줄여서 돌려보실 수 있나요?"

### 테스트 1: embed_dim=128 scratch (성공 ✅)

**설정:**
```python
embed_dim = 128
d_state = 64      # 기존 코드 기본값
headdim = 128     # min(256, embed_dim)
```

**결과:**
```
[Stage1] Epoch 1/2 | Train Loss: 0.6087, Acc: 0.6286
[Stage1] Epoch 2/2 | Train Loss: 0.0108, Acc: 1.0000

Total time: 8.0 min
GPU memory: 12.22 GB / 24GB (51%)
```

**결론:** embed_dim=128, d_state=64 조합은 RTX A5000에서 작동!

### 테스트 2: 1M_E128.pt 체크포인트 분석

**체크포인트 경로:** `/storage/connectome/jubin/neuromamba/1M_E128.pt`

**아키텍처 분석 결과:**
```python
# 체크포인트에서 추출한 shape
mamba_layers.0.1.dt_bias: torch.Size([2])     # nheads=2
mamba_layers.0.1.in_proj.weight: torch.Size([578, 128])
mamba_layers.0.1.conv_xBC.weight: torch.Size([320, 1, 4])
```

**계산:**
- nheads = 2 (dt_bias shape)
- d_inner = embed_dim × expand = 128 × 2 = 256
- headdim = d_inner / nheads = 256 / 2 = 128
- conv_xBC: 320 = d_inner + 2×d_state = 256 + 64? → **d_state = 32**

| 파라미터 | 1M_E128.pt | scratch 성공 설정 |
|---------|-----------|-----------------|
| embed_dim | 128 | 128 |
| d_state | **32** | **64** |
| headdim | 128 | 128 |
| nheads | 2 | 2 |

### 테스트 3: 1M_E128.pt LP (실패 ❌)

**설정 (체크포인트에 맞춤):**
```python
embed_dim = 128
d_state = 32      # 체크포인트에 맞춤
headdim = 128
```

**결과:**
```
✅ Loaded pretrained weights from 1M_E128.pt
   Missing keys: 0
   Unexpected keys: 2
🔒 Encoder frozen (LP mode)

[4/5] Training...
shape of patch_x: torch.Size([4, 40960, 432])
# ... 30분 후 TIME LIMIT으로 종료, 0 epochs 완료
```

**결론:** d_state=32 설정은 RTX A5000에서 **hang** (에러 없이 멈춤)

### 요약: RTX A5000 호환성

| 설정 | embed_dim | d_state | headdim | 결과 |
|------|-----------|---------|---------|------|
| 5M_E256.pt | 256 | 64 | 256 | ❌ Triton shared memory 에러 |
| scratch (수정) | 128 | 64 | 128 | ✅ 작동 (8분/2epochs) |
| 1M_E128.pt | 128 | 32 | 128 | ❌ Hang (30분/0epochs) |

### 핵심 발견

1. **embed_dim 줄이기만으로는 부족** - d_state도 영향을 미침
2. **d_state=64는 작동**, d_state=32는 hang
3. **기존 체크포인트 호환 불가** - 1M_E128.pt는 d_state=32로 학습됨
4. **Aurora에서 학습된 모델** - Intel GPU 기준으로 설계되어 NVIDIA RTX A5000과 호환 안 됨

### 다음 단계

1. **Perlmutter (A100) 사용** - 주빈 선생님 제안대로 서버 이전
2. **scratch 학습** - RTX A5000에서 d_state=64로 새로 학습 (체크포인트 없이)
3. **주빈 선생님께 확인** - d_state=64인 체크포인트 존재 여부
