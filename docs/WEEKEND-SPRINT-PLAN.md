# Weekend Sprint Plan: LePetitPrince Baseline Results

> **Created**: 2026-01-10
> **Deadline**: 2026-01-18 (Hackathon)
> **Goal**: 5개 데이터셋 논문 결과, 우선 LePetitPrince 검증

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [실험 매트릭스](#2-실험-매트릭스)
3. [기술 결정 근거](#3-기술-결정-근거)
4. [실행 계획](#4-실행-계획)
5. [Pretrained Checkpoints](#5-pretrained-checkpoints)
6. [성공 기준](#6-성공-기준)
7. [References](#7-references)
8. [Progress Tracking](#8-progress-tracking) ⭐ **실험 결과**
9. [Learning Notes](#9-learning-notes)
10. [일일 로그](#10-일일-로그)

---

## 1. Executive Summary

### 핵심 결정사항

| 질문 | 결정 | 근거 |
|------|------|------|
| **Seq2Seq Decoder** | Cross-Attention Decoder | ASR/AVSR/Video SOTA (docs/seq2seq-wrapper-analysis.md) |
| **Fine-tuning 전략** | LP-FT (two-stage) | OOD +10% (Kumar et al. 2022) |
| **작은 데이터셋** | LoRA (rank 4-8) | Overfitting 방지 |

### 실험 Scope

```
필수 (이번 주말):
├── LePetitPrince EN (N=49)
│   ├── Tasks: sex, age, f0
│   ├── Models: NeuroMamba, PCA Ridge (baseline)
│   └── Strategies: Scratch, LP, LP-FT
│
└── Cross-Attention Decoder for f0 (timeseries)

Optional (시간 되면):
├── LoRA/DoRA 비교
├── MLP + Interpolation baseline (for f0)
└── 다른 데이터셋 확장
```

---

## 2. 실험 매트릭스

### Phase 1: Scalar Tasks (sex, age)

| Model | Strategy | Task | Node | Priority |
|-------|----------|------|------|----------|
| NeuroMamba | Scratch | sex | node1 | P0 |
| NeuroMamba | Scratch | age | node1 | P0 |
| NeuroMamba | LP (frozen) | sex | node3 | P0 |
| NeuroMamba | LP (frozen) | age | node3 | P0 |
| PCA Ridge | - | sex | node2 | P0 |
| PCA Ridge | - | age | node4 | P0 |

### Phase 2: LP-FT (Pretrained)

| Model | Strategy | Task | Node | Priority |
|-------|----------|------|------|----------|
| NeuroMamba | LP-FT | sex | node1 | P1 |
| NeuroMamba | LP-FT | age | node1 | P1 |

### Phase 3: Timeseries (f0)

| Model | Decoder | Strategy | Node | Priority |
|-------|---------|----------|------|----------|
| NeuroMamba | Cross-Attention | Scratch | node1 | P1 |
| NeuroMamba | Cross-Attention | LP-FT | node1 | P2 |
| PCA Ridge | Linear | - | node2 | P1 |

---

## 3. 기술 결정 근거

### 3.1 Seq2Seq Decoder: Cross-Attention

**문제**: Encoder output (T'=75) ≠ Target (T=300)

**선택**: Cross-Attention Decoder

**근거** (beacon-notes/04-Ideas/seq2seq-wrapper-analysis.md):
- ASR: CTC/Attention Hybrid (IEEE JSTSP 2017+)
- AVSR: Unified Cross-Modal Attention (IEEE TASLP 2024)
- Video: Cross-Attention Transformer Decoder (ACCV 2024)
- **ECCV 2022**: Perceiver vs Cross-Attention 직접 비교 → Cross-Attention이 20-69% 우수

**구현**:
```python
class CrossAttentionDecoder(nn.Module):
    def __init__(self, d_model, output_len, num_classes, num_heads=4):
        self.output_queries = nn.Parameter(torch.randn(output_len, d_model))
        self.cross_attn = nn.MultiheadAttention(d_model, num_heads, batch_first=True)
        self.norm = nn.LayerNorm(d_model)
        self.proj = nn.Linear(d_model, num_classes)
```

### 3.2 Fine-tuning: LP-FT

**문제**: Pretrained features가 random head gradient로 파괴됨

**선택**: LP-FT (Linear Probe → Fine-tune)

**근거** (docs/FINETUNING-STRATEGIES.md):
- Kumar et al. (2022) ICLR: OOD +10%
- NTK 이론으로 수학적 증명 (NeurIPS 2024)

**구현**:
```
Stage 1: Linear Probing (10-20 epochs)
- Encoder: Frozen
- Head: Train (LR=1e-3)

Stage 2: Fine-tuning (10-20 epochs)
- Encoder: Unfreeze
- All: Train (LR=1e-5, low!)
```

### 3.3 Dataset Size별 전략

| Dataset | N | 권장 전략 |
|---------|---|----------|
| LePetitPrince | 112 | LP-FT |
| Narratives | 345 | LP-FT |
| SONG | 27 | LoRA |
| Mr. Bean | 53 | LP-FT |
| Sherlock | 16 | LoRA |

---

## 4. 실행 계획

### Day 1-2 (오늘~내일)
- [x] Frame 캐시 생성 완료 (49명, 24.6분)
- [x] NeuroMamba LP: sex=0.50, age=0.02 (chance level - 실패)
- [x] PCA Ridge: sex=0.58, age=0.04 (baseline)
- [ ] NeuroMamba scratch: sex, age (실행중)
- [ ] NeuroMamba LP-FT: sex, age (실행중)

### Day 3-4
- [ ] 결과 분석
- [ ] LP-FT 구현 및 실행
- [ ] f0 task (Cross-Attention Decoder)

### Day 5-6
- [ ] 다른 데이터셋 확장 (Narratives, SONG)
- [ ] 결과 정리

### Day 7-8 (해커톤 전)
- [ ] 논문 figure 생성
- [ ] 결과 검증

---

## 5. Pretrained Checkpoints

| Model | Variant | Path |
|-------|---------|------|
| NeuroMamba | 5M_E256 (default) | `/storage/connectome/jubin/neuromamba/5M_E256.pt` |
| NeuroMamba | 3M_E192 | `/storage/connectome/jubin/neuromamba/3M_E192.pt` |
| NeuroMamba | 1M_E128 | `/storage/connectome/jubin/neuromamba/1M_E128.pt` |
| Brain-JEPA | jepa-ep300 | `/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar` |

---

## 6. 성공 기준

| Metric | Baseline (PCA Ridge) | Target (NeuroMamba LP-FT) |
|--------|---------------------|---------------------------|
| Sex (Bal.Acc) | ~0.5-0.6 | >0.7 |
| Age (Corr) | ~0.2-0.3 | >0.5 |
| f0 (Corr) | ~0.1 | >0.3 |

---

## 7. References

- seq2seq-wrapper-analysis.md: Seq2Seq decoder 선택 근거
- FINETUNING-STRATEGIES.md: Fine-tuning 전략 근거
- Kumar et al. (2022). "Fine-Tuning can Distort Pretrained Features." ICLR.

---

## 8. Progress Tracking

### 실험 결과 (2026-01-10 기준)

| Model | Strategy | Sex (Bal.Acc) | Age (Corr) | GPU Mem | 상태 |
|-------|----------|---------------|------------|---------|------|
| PCA Ridge | Baseline | 0.58 | 0.04 | - | ✅ 완료 |
| NeuroMamba | LP (frozen) | ~~0.50~~ | ~~0.02~~ | 3.5 GB | 🐛 **버그! 재실행 필요** |
| NeuroMamba | **Scratch** | **0.72** | **0.24** | 17.8 GB | ✅ **Best** |
| NeuroMamba | LP-FT (v1) | ~~0.50~~ | ~~0.007~~ | 8.9 GB | 🐛 버그 (pretrained 미로드) |
| NeuroMamba | LP-FT (v2) | **0.72** | 0.008 | 8.9 GB | ✅ 완료 (sex만 성공) |
| NeuroMamba | LP-FT (v3) | 0.69 | -0.05 | 8.9 GB | ✅ 완료 |
| NeuroMamba | LP-FT (v4) | 0.68 | -0.09 | 8.9 GB | ✅ 완료 |
| NeuroMamba | LP (fixed) | - | - | - | 🔄 재실행 예정 |

### LP-FT 버전 비교

| Version | Stage2 LR | Weight Decay | Warmup | LR Schedule | LLRD |
|---------|-----------|--------------|--------|-------------|------|
| **v1** | 1e-5 ❌ | 0 | ❌ | Fixed | ❌ |
| **v2** | 1e-4 ✅ | 0 | ❌ | Fixed | ❌ |
| **v3** | 1e-4 ✅ | 0.01 ✅ | 10% ✅ | Cosine ✅ | ❌ |
| **v4** | layer별 | 0.01 ✅ | 10% ✅ | Cosine ✅ | **decay=0.9** ✅ |

### v4 LLRD 설정

```
embedder:       LR = 4.30e-05  (lowest - general features)
mamba_layer_0:  LR = 4.78e-05
mamba_layer_1:  LR = 5.31e-05
mamba_layer_2:  LR = 5.90e-05
mamba_layer_3:  LR = 6.56e-05
mamba_layer_4:  LR = 7.29e-05
mamba_layer_5:  LR = 8.10e-05
mamba_layer_6:  LR = 9.00e-05
mamba_layer_7:  LR = 1.00e-04  (highest encoder layer)
head:           LR = 1.00e-03  (10x base)
```

**핵심 발견:**
1. **Scratch >> LP** → Fine-tuning 필수 (Sex: +0.22, Age: +0.22)
2. **Scratch > PCA Ridge** → Foundation model이 baseline 능가 (Sex: +0.14, Age: +0.20)
3. ~~**LP 실패** → Pretrained features가 linearly separable하지 않음~~ **⚠️ 버그로 인한 잘못된 결론!**
4. **LP-FT v1 실패** → Stage 2 LR=1e-5가 너무 낮음 (Scratch는 1e-4 사용)
5. **v2 vs v3 vs v4** → 3가지 전략 비교 실험 중

### 🐛 Critical Bug 발견 (2026-01-10)

**문제**: LP 실험에서 Pretrained weights가 로드되지 않았음!

**원인**: Checkpoint 키 prefix 불일치
```
Checkpoint 키: _forward_module.model.embedder.pos
Model 기대 키: embedder.pos
```

**버그 코드** (`test_lazy_neuromamba.py:104-117`):
```python
if "state_dict" in checkpoint:  # ← FALSE! checkpoint 자체가 state_dict
    ...
    if k.startswith("model."):   # ← "model."만 체크
        encoder_state[k[6:]] = v
else:
    encoder.load_state_dict(checkpoint, strict=False)  # ← 키 불일치로 로드 실패
    print("Loaded pretrained weights...")  # ← 거짓 성공 메시지!
```

**증거** (debug 로그):
```
⚠️  Missing keys (123): ['embedder.projection', 'embedder.pos', ...]
⚠️  Unexpected keys (113): ['_forward_module.model.embedder.pos', ...]
```

**영향**:
- LP 실험: Random weights가 frozen됨 → Chance level (0.5)
- LP-FT 실험: Stage 1에서 random weights → Stage 2에서 scratch처럼 학습

**수정** (2026-01-10):
```python
# Handle DDP _forward_module.model. prefix
if k.startswith("_forward_module.model."):
    encoder_state[k[22:]] = v
elif k.startswith("model."):
    encoder_state[k[6:]] = v
```

**수정된 파일**:
- `scripts/test_lazy_neuromamba.py`
- `scripts/test_lp_ft.py`
- `scripts/test_lp_ft_v3.py`
- `scripts/test_lp_ft_v4.py`
- `scripts/test_timeseries_f0.py`

**다음 단계**: LP 실험 재실행하여 실제 pretrained features 성능 확인

### 완료된 작업

| 날짜 | 작업 | 상태 | 비고 |
|------|------|------|------|
| 2026-01-10 | Frame 캐시 생성 (49명) | ✅ 완료 | 24.6분 소요, 73 frames/subject |
| 2026-01-10 | LazyVoxelDataset 구현 | ✅ 완료 | OOM 문제 해결 (6.3GB → 1.8GB) |
| 2026-01-10 | Phase 1 실험 (LP, PCA) | 🐛 버그 | Pretrained weights 미로드 |
| 2026-01-10 | NeuroMamba Scratch | ✅ 완료 | sex=0.72, age=0.24 |
| 2026-01-10 | LP-FT v1 실험 | 🐛 버그 | Pretrained weights 미로드 |
| 2026-01-10 | LP-FT v2 완료 | ✅ 완료 | sex=0.72, age=0.008 (버그 상태) |
| 2026-01-10 | LP-FT v3 완료 | ✅ 완료 | sex=0.69, age=-0.05 (버그 상태) |
| 2026-01-10 | LP-FT v4 완료 | ✅ 완료 | sex=0.68, age=-0.09 (버그 상태) |
| 2026-01-10 | **🐛 버그 발견** | ✅ 수정 | `_forward_module.model.` prefix 처리 |
| 2026-01-10 | 모든 스크립트 수정 | ✅ 완료 | 5개 파일 수정 |
| 2026-01-10 | LP (fixed) 제출 | 🔄 실행중 | 올바른 pretrained weights로 재실행 |

### 현재 실행 중인 Job (2026-01-10)

| Job ID | Name | Node | 예상 시간 | 설정 |
|--------|------|------|----------|------|
| 71303 | lpft_v2_sex | node1 | ~2시간 | LR=1e-4 only |
| 71304 | lpft_v2_age | node3 | ~2시간 | LR=1e-4 only |
| 71305 | lpft_v3_sex | node1 | ~2시간 | +warmup+cosine+wd+clip |
| 71306 | lpft_v3_age | node3 | ~2시간 | +warmup+cosine+wd+clip |
| 71308 | lpft_v4_sex | node1 | ~2시간 | +LLRD (decay=0.9) |
| 71309 | lpft_v4_age | node3 | ~2시간 | +LLRD (decay=0.9) |

### 남은 작업

| 우선순위 | 작업 | 상태 | 예상 시간 |
|----------|------|------|----------|
| P0 | LP-FT v2 vs v3 vs v4 결과 비교 | ⏳ 대기 | Job 완료 후 (~2시간) |
| P1 | Cross-Attention Decoder 구현 | 📝 TODO | 1시간 |
| P1 | f0 task 실험 | 📝 TODO | 제출 후 1시간 |
| P2 | 다른 데이터셋 확장 | 📝 TODO | 데이터셋당 1시간 |
| P2 | Finetuning Strategy 추상화 | 📝 TODO | 2-3시간 (나중에) |

### 코드베이스 현황 (2026-01-10 업데이트)

**오늘 구현 완료:**
- ✅ `scripts/test_lp_ft.py` - LP-FT v2 (LR fix only)
- ✅ `scripts/test_lp_ft_v3.py` - LP-FT v3 (best practices)
- ✅ `scripts/test_lp_ft_v4.py` - LP-FT v4 (LLRD) **NEW**
- ✅ `beacon/datasets/lazy_voxel_dataset.py` - OOM-free lazy loading
- ✅ `beacon/preprocessing/frames.py` - Frame 캐시 생성
- ✅ `docs/FINETUNING-IMPLEMENTATION-GUIDE.md` - 구현 가이드 (v1-v4 비교, LLRD 설명)

**현재 구조:**
```
scripts/
├── test_lazy_neuromamba.py  ← LP, Scratch 실험
├── test_lp_ft.py            ← LP-FT v2 (LR=1e-4 only)
├── test_lp_ft_v3.py         ← LP-FT v3 (+warmup+cosine+wd+clip)
├── test_lp_ft_v4.py         ← LP-FT v4 (+LLRD decay=0.9) NEW
├── test_pca_ridge.py        ← PCA Ridge baseline
└── jobs/
    ├── lp_ft_sex.sh         ← LP-FT v2 job
    ├── lp_ft_age.sh         ← LP-FT v2 job
    ├── lp_ft_v3_sex.sh      ← LP-FT v3 job
    ├── lp_ft_v3_age.sh      ← LP-FT v3 job
    ├── lp_ft_v4_sex.sh      ← LP-FT v4 job NEW
    └── lp_ft_v4_age.sh      ← LP-FT v4 job NEW
```

---

## 9. Learning Notes

### LP vs LP-FT 차이

**LP (Linear Probing)**
- Pretrained encoder를 **frozen** 상태로 두고 head만 학습
- 빠르고 안전함 (pretrained features 보존)
- Pretrained 품질 평가용

```
[Encoder] 🔒 frozen → [Head] 🔓 학습
Trainable params: ~257개
```

**LP-FT (Linear Probe → Fine-Tune)**
- 2단계 학습:
  1. Stage 1: LP처럼 head만 학습 (안정화)
  2. Stage 2: 전체를 낮은 LR로 fine-tune

```
Stage 1: [Encoder 🔒] + [Head 🔓 lr=1e-3]
Stage 2: [Encoder 🔓] + [Head 🔓 lr=1e-5]
```

**왜 2단계?**
- 처음부터 fine-tune하면 random head의 큰 gradient가 pretrained features를 망침
- Head를 먼저 안정화한 후 전체 조정 → OOD 성능 +10% (Kumar et al. 2022)

### 비교표

| | Scratch | LP | LP-FT |
|---|---|---|---|
| Encoder | 🔓 학습 | 🔒 frozen | 🔒→🔓 2단계 |
| Trainable | 4.2M | 257 | 4.2M |
| 속도 | 느림 | 빠름 | 중간 |
| OOD 성능 | 보통 | 좋음 | **최고** |
| 용도 | Pretrained 없을 때 | 빠른 평가 | 최종 성능 |

### LLRD (Layer-wise Learning Rate Decay)

**개념**: "깊은 레이어일수록 낮은 learning rate"

```
Layer 12 (top):     LR = 1e-4          ← 가장 높음 (task-specific)
Layer 6 (middle):   LR = 1e-4 × 0.9⁶   ← 중간
Layer 1 (bottom):   LR = 1e-4 × 0.9¹¹  ← 가장 낮음 (general features)
```

**왜 효과적?**
- 하위 레이어: General features → 많이 바꾸면 안 됨
- 상위 레이어: Task-specific → 적극적 adaptation 필요

**LP-FT와 조합 가능**: Stage 2에서 LLRD 적용하면 더 안정적

**구현**: `docs/FINETUNING-IMPLEMENTATION-GUIDE.md` 참조

### PCA n_components 제한

**문제**: `n_components=50` 설정 시 에러 발생
```
ValueError: n_components=50 must be between 0 and min(n_samples, n_features)=39
```

**원인**: PCA는 공분산 행렬의 고유벡터를 찾는데, 이 행렬의 rank가 `min(n_samples, n_features)`로 제한됨.
- 39개 샘플 → 최대 38차원 부분공간만 span 가능
- 따라서 38개 이상의 독립적인 component는 존재할 수 없음

**해결**: `n_components = min(50, n_train - 1)`로 자동 조정

### OOM 문제 해결 과정

**문제**: run_benchmark.py가 모든 데이터를 메모리에 로드 → OOM

**해결**: Frame-level lazy loading
- 기존: 49 subjects × 130MB = 6.3GB 한번에 로드
- 개선: batch_size=2 × 20 frames × 1.8MB = 72MB만 로드

**구현**:
1. `FramePreprocessor`: NIfTI → frame_*.pt (96×96×96 per timepoint)
2. `LazyVoxelDataset`: frame_*.pt를 on-demand로 로드

---

## 10. 일일 로그

### 2026-01-10 (Day 1)

**오전:**
- PM 분석: REFACTORING_PLAN.md 검토
- OOM 문제 원인 파악 및 해결책 논의
- Frame cache 방식 (Option B) 선택

**오후:**
- Frame 캐시 생성 (49명, 24.6분)
- LazyVoxelDataset 테스트 성공 (GPU 1.8GB)
- Phase 1 실험 6개 제출 (모두 running)

**저녁:**
- LP vs LP-FT 개념 정리
- Finetuning strategy 코드베이스 분석
- Option C 결정 (빠른 구현 우선)

**다음 작업:**
- [ ] Phase 1 결과 확인
- [ ] LP-FT 스크립트 구현
- [ ] LP-FT 실험 제출

---

*BEACON Benchmark Project | Transconnectome Lab*
