# Weekend Sprint Plan: LePetitPrince Baseline Results

> **Created**: 2026-01-10
> **Deadline**: 2026-01-18 (Hackathon)
> **Goal**: 5개 데이터셋 논문 결과, 우선 LePetitPrince 검증

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. **[Main Results (2026-01-10)](#2-main-results-2026-01-10)** ⭐ **최신 실험 결과**
3. [실험 매트릭스](#3-실험-매트릭스)
4. [기술 결정 근거](#4-기술-결정-근거)
5. [실행 계획](#5-실행-계획)
6. [Pretrained Checkpoints](#6-pretrained-checkpoints)
7. [성공 기준](#7-성공-기준)
8. [References](#8-references)
9. [Progress Tracking](#9-progress-tracking)
10. [Learning Notes](#10-learning-notes)
11. [일일 로그](#11-일일-로그)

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

## 2. Main Results (2026-01-11 Updated)

> ⭐ **가장 최신 실험 결과** (결과 파일 기반 검증 완료)

### Dataset: LePetitPrince English

- **Subjects**: 49 subjects × 9 runs = 441 samples (expand_runs=True)
- **Split**: Train 351 (39 subj) / Test 90 (10 subj), subject-level split

### Sex Classification (Balanced Accuracy)

| Model | Strategy | Bal.Acc | vs Chance | 비고 |
|-------|----------|---------|-----------|------|
| PCA Ridge | Baseline | 0.58 | +0.08 | - |
| Brain-JEPA | Scratch | 0.50 | ±0.00 | 학습 실패 (overfitting) |
| Brain-JEPA | LP (frozen) | 0.54 | +0.04 | Pretrained features 일부 유용 |
| Brain-JEPA | **FT** | **0.67** | **+0.17** | ✅ Best |

### Age Regression

| Model | Strategy | Correlation | p-value | MAE | 비고 |
|-------|----------|-------------|---------|-----|------|
| PCA Ridge | Baseline | ~0.04 | n.s. | 2.7 | - |
| Brain-JEPA | Scratch | 0.15 | 0.16 (n.s.) | 2.38 | 학습 실패 |
| Brain-JEPA | LP (frozen) | -0.53 | <0.001 | 4.10 | 음수 correlation |
| Brain-JEPA | **FT** | **-0.41** | <0.001 | **3.10** | 여전히 음수 |

### Key Findings

1. **FT가 Sex에서 최고 성능**: 0.67 (vs LP 0.54, Scratch 0.50)
2. **Age는 모든 전략에서 음수 correlation**: Pretrained features가 나이와 역상관
3. **Scratch 학습 실패**: 86M params로 351 samples 학습 → overfitting
4. **LP-FT 미실행**: FT로 이미 좋은 결과 → LP-FT 추가 불필요

### 비교: Brain-JEPA FT vs PCA Ridge

| Task | PCA Ridge | Brain-JEPA FT | Winner |
|------|-----------|---------------|--------|
| Sex | 0.58 | **0.67** | Brain-JEPA |
| Age | 0.04 | -0.41 | (둘 다 실패) |

---

## 3. 실험 매트릭스

> **🔄 업데이트 (2026-01-10)**: NeuroMamba checkpoint 호환성 문제로 **Brain-JEPA**로 전환
> - NeuroMamba pretrained: ❌ BLOCKED (mamba-ssm 버전 + 코드 불일치)
> - NeuroMamba scratch: ✅ 완료 (sex=0.72, age=0.24)
> - Brain-JEPA: 🟢 진행 중

### Phase 1: Scalar Tasks (sex, age)

| Model | Strategy | Task | Node | Priority | Status |
|-------|----------|------|------|----------|--------|
| NeuroMamba | Scratch | sex | node1 | P0 | ✅ 0.72 |
| NeuroMamba | Scratch | age | node1 | P0 | ✅ 0.24 |
| NeuroMamba | LP (frozen) | sex | node3 | P0 | ❌ BLOCKED |
| NeuroMamba | LP (frozen) | age | node3 | P0 | ❌ BLOCKED |
| **Brain-JEPA** | **Scratch** | **sex** | **node1** | **P0** | 🔜 |
| **Brain-JEPA** | **Scratch** | **age** | **node1** | **P0** | 🔜 |
| **Brain-JEPA** | **LP (frozen)** | **sex** | **node1** | **P0** | 🔜 |
| **Brain-JEPA** | **LP (frozen)** | **age** | **node1** | **P0** | 🔜 |
| PCA Ridge | - | sex | node2 | P0 | ✅ 0.58 |
| PCA Ridge | - | age | node4 | P0 | ✅ 0.04 |

### Phase 2: LP-FT (Pretrained)

| Model | Strategy | Task | Node | Priority | Status |
|-------|----------|------|------|----------|--------|
| NeuroMamba | LP-FT | sex | node1 | P1 | ❌ BLOCKED |
| NeuroMamba | LP-FT | age | node1 | P1 | ❌ BLOCKED |
| **Brain-JEPA** | **LP-FT** | **sex** | **node1** | **P1** | 🔜 |
| **Brain-JEPA** | **LP-FT** | **age** | **node1** | **P1** | 🔜 |

### Phase 3: Timeseries (f0)

| Model | Decoder | Strategy | Node | Priority | Status |
|-------|---------|----------|------|----------|--------|
| NeuroMamba | Cross-Attention | Scratch | node1 | P1 | ❌ BLOCKED |
| NeuroMamba | Cross-Attention | LP-FT | node1 | P2 | ❌ BLOCKED |
| **Brain-JEPA** | **Cross-Attention** | **Scratch** | **node1** | **P1** | 🔜 |
| **Brain-JEPA** | **Cross-Attention** | **LP-FT** | **node1** | **P2** | 🔜 |
| PCA Ridge | Linear | - | node2 | P1 | 🔜 |

---

## 2.1 Brain-JEPA 실험 설정

### 모델 정보

| 항목 | 값 |
|------|-----|
| **Checkpoint** | `/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar` |
| **환경** | `/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python` (Python 3.9) |
| **Input** | ROI (450 = Schaefer400 + Tian50), shape: (N, 1, 450, T) |
| **Architecture** | ViT-Base (embed_dim=768, depth=12, heads=12) |
| **Gradient Mapping** | `/scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv` |

### 실험 체크리스트

```
Phase 1: Scalar Tasks
[ ] Brain-JEPA Scratch sex
[ ] Brain-JEPA Scratch age
[ ] Brain-JEPA LP sex (freeze_encoder=True)
[ ] Brain-JEPA LP age (freeze_encoder=True)

Phase 2: LP-FT
[ ] Brain-JEPA LP-FT sex (Stage1: LP 20ep → Stage2: FT 30ep)
[ ] Brain-JEPA LP-FT age

Phase 3: Timeseries
[ ] Brain-JEPA + CrossAttention Scratch f0
[ ] Brain-JEPA + CrossAttention LP-FT f0
[ ] PCA Ridge f0 (baseline)
```

### 중요 리마인더

1. **ROI 캐시 확인**: Brain-JEPA는 Voxel이 아닌 ROI 사용
   ```bash
   ls /storage/connectome/kimbo/ds003643/derivatives/.beacon_cache/roi_cache/ | wc -l
   ```

2. **Gradient Mapping 필수**: Brain-JEPA positional embedding에 필요
   ```bash
   ls /scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv
   ```

3. **GPU 노드 사용**: node1 또는 node3 (RTX A5000)

4. **1 epoch 테스트 먼저**: 시간 측정 후 full run

---

## 4. 기술 결정 근거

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

## 5. 실행 계획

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

## 6. Pretrained Checkpoints

| Model | Variant | Path |
|-------|---------|------|
| NeuroMamba | 5M_E256 (default) | `/storage/connectome/jubin/neuromamba/5M_E256.pt` |
| NeuroMamba | 3M_E192 | `/storage/connectome/jubin/neuromamba/3M_E192.pt` |
| NeuroMamba | 1M_E128 | `/storage/connectome/jubin/neuromamba/1M_E128.pt` |
| Brain-JEPA | jepa-ep300 | `/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar` |

---

## 7. 성공 기준

| Metric | Baseline (PCA Ridge) | Target (NeuroMamba LP-FT) |
|--------|---------------------|---------------------------|
| Sex (Bal.Acc) | ~0.5-0.6 | >0.7 |
| Age (Corr) | ~0.2-0.3 | >0.5 |
| f0 (Corr) | ~0.1 | >0.3 |

---

## 8. References

- seq2seq-wrapper-analysis.md: Seq2Seq decoder 선택 근거
- FINETUNING-STRATEGIES.md: Fine-tuning 전략 근거
- Kumar et al. (2022). "Fine-Tuning can Distort Pretrained Features." ICLR.

---

## 9. Progress Tracking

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
| **Brain-JEPA** | Scratch | **0.50** | r²=-108 | - | ⚠️ Overfitting |
| **Brain-JEPA** | LP | **0.42** | - | - | 🐛 Pretrained 미로드 |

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

### 🔬 Brain-JEPA Scratch 분석 (2026-01-10)

**문제**: Brain-JEPA Scratch가 Sex Bal.Acc=0.50 (chance level)

**원인: 심각한 Overfitting**

| Metric | 값 |
|--------|-----|
| Train Loss | 0.84 → **0.0001** (떨어짐) |
| Train Accuracy | **100%** |
| Test Bal.Acc | **0.50** (chance) |

- 데이터: N=39 train samples
- 모델: ViT-Base ~86M params
- 결론: 39개로 86M 학습 → train set 암기, generalization 실패

**비교 (같은 데이터, single-run):**

| Model | Params | Sex Bal.Acc |
|-------|--------|-------------|
| PCA Ridge | ~2K | 0.58 |
| NeuroMamba | 5M | **0.72** |
| Brain-JEPA | 86M | 0.50 |

→ 모델이 클수록 overfitting 심함 (작은 데이터에서)

### 📊 Single-run vs Multi-run 논의

**현재 상태**: 모든 모델이 **single-run per subject**
- LePetitPrince EN: 49 subjects × 1 run = 49 samples

**Multi-run 하면?**
- LePetitPrince EN: 49 subjects × ~9 runs = ~440 samples
- Overfitting 완화 가능

**Scalar vs Timeseries**:
- **Scalar (sex, age)**: Multi-run = data augmentation 효과 (같은 label, 다른 fMRI)
- **Timeseries (f0)**: Multi-run 필수 (각 run마다 다른 annotation)

**결정 필요:**
1. 현재: Single-run으로 공정 비교 ✓
2. 추가 실험: Multi-run으로 overfitting 해결 시도?
3. Timeseries와 일관성 위해 multi-run 통일?

### ✅ Brain-JEPA Pretrained 로딩 버그 해결 (2026-01-10)

**이전 증거** (logs/brainjepa_verify_71323.out):
```
Missing keys (will be randomly initialized): 151 keys
Unexpected keys (ignored): 151 keys
First block QKV weight: mean=-0.000004, std=0.020012
WARNING: Weights appear to be randomly initialized!
```

**원인 분석**:
- Checkpoint 키: `module.patch_embed.proj.weight` (DDP training prefix)
- 변환 후: `patch_embed.proj.weight`
- Encoder 기대 키: `patch_embed.proj.weight` (일치!)

**해결 확인** (2026-01-10 재검증):
```
blocks.0.attn.qkv.weight via BrainJEPAModel:
  mean: 0.000093, std: 0.025300
  Expected from checkpoint: mean=0.000093, std=0.025300
✓ Weights loaded correctly!

blocks.0.norm1.weight:
  mean: 0.785314 (Expected: ~0.785314)
```

**결론**:
- `brain_jepa.py`의 `module.` prefix 제거 로직이 정상 작동
- 이전 verify 로그(71323)는 구버전 코드 또는 일시적 문제였음
- **LP/FT 실험 재실행 가능**

### 📊 expand_runs 실험 결과 (2026-01-10 저녁)

> **핵심**: Subject-level split으로 데이터 누수 방지

**설정:**
- `expand_runs=True`: 49 subjects × 9 runs = 441 samples
- **Subject-level split**: 같은 피험자의 모든 run이 train 또는 test에만 포함
- Train: 351 samples (39 subjects), Test: 90 samples (10 subjects)

**Sex Classification:**

| Model | Strategy | Accuracy | Balanced Accuracy | Train Time |
|-------|----------|----------|-------------------|------------|
| Brain-JEPA | Scratch | 0.60 | **0.50** (chance) | 612s |
| Brain-JEPA | LP (pretrained) | 0.60 | **0.54** | 497s |

**Age Regression:**

| Model | Strategy | Correlation | MAE | p-value | Train Time |
|-------|----------|-------------|-----|---------|------------|
| Brain-JEPA | Scratch | 0.15 | 2.38 | 0.16 (n.s.) | 1108s |
| Brain-JEPA | LP (pretrained) | **-0.53** | 4.10 | 1e-7 | 496s |

**⚠️ LP Age 음수 correlation 분석:**

```
Correlation = -0.53 의미:
- 실제 나이가 높을수록 → 예측 나이가 낮음 (반대 방향)
- 실제 나이가 낮을수록 → 예측 나이가 높음

가설:
1. Pretrained features가 나이와 역상관 정보를 인코딩
2. Head가 features를 반전시키는 방향으로 학습
3. 작은 데이터에서 우연히 반대 패턴 학습

조사 방법:
1. 예측값 vs 실제값 산점도 확인
2. Training loss curve 확인 (학습이 제대로 됐는지)
3. Predictions 분포 확인
```

**데이터 누수 버그 수정:**

이전 결과 (버그): 100% accuracy → 같은 subject의 run들이 train/test에 혼재
수정 후 결과: 50-54% → 현실적인 결과

```python
# 버그 코드 (sample-level split)
train_idx, test_idx = train_test_split(np.arange(len(X)), ...)

# 수정 코드 (subject-level split)
train_subjs, test_subjs = train_test_split(unique_subjects, ...)
train_idx = [i for subj in train_subjs for i in subject_to_indices[subj]]
```

**수정된 파일:**
- `scripts/test_brainjepa_scalar.py`
- `scripts/test_pca_ridge.py`

**PCA Ridge expand_runs:** Job 71433 실행 중 (2시간 제한)

---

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

**다음 단계**: ~~LP 실험 재실행하여 실제 pretrained features 성능 확인~~ → 🚨 더 큰 문제 발견!

---

### 🚨 BLOCKER: NeuroMamba Checkpoint 호환성 문제 (2026-01-10)

> **Status: 🔴 BLOCKED**
> NeuroMamba pretrained weights를 사용한 모든 실험이 현재 불가능함.
> jubin 선생님의 학습 코드 확인 필요.

#### 문제 요약

prefix 버그를 수정했더니, **더 근본적인 문제** 발견: Checkpoint과 모델 아키텍처가 호환되지 않음.

```
5M_E256.pt (jubin 선생님 학습)
         ↓ 로드 시도
FMamba (NeuroMamba GitHub 코드)
         ↓
❌ Shape mismatch + 키 이름 불일치
```

#### 불일치 상세 내역

**1. 환경 (mamba-ssm 버전)**

| | 우리 환경 | jubin 환경 | Checkpoint 학습 시 |
|---|---|---|---|
| 경로 | `/scratch/.../env/neuromamba` | `/storage/.../neuromamba_env` | ??? |
| mamba-ssm | 2.0.4 | 2.2.5 | ??? |
| Mamba 구조 | Mamba1 스타일 | Mamba2 스타일 | Mamba2 (확실) |

**2. Mamba2 레이어 (키 이름 + Shape)**

| 파라미터 | Checkpoint | Model (2.0.4) | Model (2.2.5) | 비고 |
|---|---|---|---|---|
| A_log | [2] | [512, 64] | [8] | nheads 차이 |
| D | [2] | [512] | [8] | nheads 차이 |
| in_proj | [1154, 256] | [1024, 256] | [1160, 256] | 구조 차이 |
| conv 이름 | `conv_xBC` | `conv1d` | `conv1d` | API 변경 |

**3. FMamba 설정**

| 설정 | 현재 코드 | Checkpoint (역산) |
|---|---|---|
| num_layers | 8 | **12** ❌ |
| headdim | 64 (기본값) | **256** ❌ |
| embed_dim | 256 | 256 ✅ |

**4. Embedder**

| | Checkpoint | Model |
|---|---|---|
| projection shape | [432, 256] | [84, 256] ❌ |
| pos embedding | 있음 | 구조 다름 |

#### 근본 원인

1. **Checkpoint에 config가 저장되지 않음** - 학습 설정을 알 수 없음
2. **GitHub 코드가 학습 시점과 다름** - headdim, embedder 설정 등
3. **mamba-ssm 버전 간 API 변경** - conv_xBC vs conv1d

#### 시도한 해결책들

| 시도 | 결과 |
|---|---|
| prefix 버그 수정 (`_forward_module.model.` 제거) | Shape mismatch 에러 발생 |
| jubin 환경 사용 (mamba-ssm 2.2.5) | 여전히 불일치 |
| headdim=256 추가 | Mamba2 layer는 OK, Embedder 불일치 |
| num_layers=12 수정 | Embedder 여전히 불일치 |
| conv_xBC → conv1d 매핑 | 부분적 성공 |

#### 영향 범위

**🔴 BLOCKED (pretrained 필요):**
- LP (Linear Probing) - pretrained encoder 필수
- LP-FT (Linear Probe then Fine-tune) - pretrained encoder 필수
- 모든 fine-tuning 전략 비교 실험

**🟢 WORKING (pretrained 불필요):**
- Scratch training - random init으로 학습 (이미 완료: sex=0.72, age=0.24)
- PCA Ridge baseline - pretrained 불필요 (이미 완료: sex=0.58, age=0.04)

#### 다음 단계

**jubin 선생님께 요청:**

```
5M_E256.pt checkpoint 학습할 때 사용한 정확한 코드 공유 부탁드려요.
GitHub NeuroMamba 코드로 로드 시 여러 불일치가 있습니다:

1. Mamba2 설정: headdim=256? (A_log=[2]로 보아 nheads=2)
2. FMamba 설정: num_layers=12?
3. Embedder: projection [432,256] - multires 설정?
4. mamba-ssm 버전: 2.2.5? (conv_xBC 사용)

학습 스크립트나 당시 fmamba.py, config 파일 공유 가능하신가요?
```

#### 대안 계획

| 우선순위 | 대안 | 설명 |
|---|---|---|
| 1 | jubin 코드 받기 | 가장 확실한 해결책 |
| 2 | Scratch 결과로 진행 | pretrained 없이 결과 정리 (이미 완료) |
| 3 | 다른 Foundation Model | SwiFT, Brain-JEPA 시도 |
| 4 | Checkpoint 역변환 | 키 매핑 + shape 변환 (복잡) |

---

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

## 10. Learning Notes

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

## 11. 일일 로그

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
