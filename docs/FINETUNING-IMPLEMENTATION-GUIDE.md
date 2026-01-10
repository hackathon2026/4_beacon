# Fine-tuning Implementation Guide

> **목적**: BEACON 벤치마크에서 사용하는 fine-tuning 전략의 **실제 구현 방법**
>
> **관련 문서**: `FINETUNING-STRATEGIES.md` (문헌 리뷰/이론), 이 문서 (구현 가이드)
>
> **Last updated**: 2026-01-10

---

## 문서 구분

| 문서 | 내용 | 용도 |
|------|------|------|
| `FINETUNING-STRATEGIES.md` | PEFT 문헌 리뷰, 이론적 배경, 전략 비교표 | 연구 참고용 |
| **이 문서** | 실제 구현 코드, 하이퍼파라미터, 실험 결과 | 코드 작성용 |

---

## 1. Fine-tuning 전략 요약

### 1.1 전략 비교

| 전략 | Encoder | Head | 학습 파라미터 | LR | 언제 사용 |
|------|---------|------|--------------|-----|----------|
| **Scratch** | 🔓 학습 | 🔓 학습 | 전체 (4.2M) | 1e-4 | Pretrained 없을 때 |
| **LP** | 🔒 frozen | 🔓 학습 | Head만 (~257) | 1e-3 | 빠른 평가, baseline |
| **LP-FT** | 🔒→🔓 2단계 | 🔓 학습 | Stage2: 전체 | 1e-3→1e-4 | **일반적 권장** |
| **LLRD** | 🔓 layer별 LR | 🔓 학습 | 전체 | layer별 다름 | LP-FT 개선 |
| **LoRA** | 🔒+adapter | 🔓 학습 | Low-rank (~0.1%) | 1e-4 | 작은 데이터셋 |

### 1.2 데이터셋 크기별 권장

| N (샘플 수) | 권장 전략 | 이유 |
|-------------|----------|------|
| N < 30 | LoRA (rank 4-8) | Overfitting 방지 |
| 30 ≤ N < 100 | LP-FT | Moderate adaptation |
| N ≥ 100 | LP-FT 또는 Full FT | 충분한 데이터 |

---

## 2. LP-FT (Linear Probe → Fine-tune)

### 2.1 왜 2단계인가?

**문제**: 처음부터 전체 fine-tune하면 random head의 큰 gradient가 pretrained features를 망침

```
Full Fine-tune의 문제:
Random Head → Large Gradients → Feature Distortion → OOD 성능↓

LP-FT의 해결:
Stage 1: Head만 학습 → Head 안정화 (small gradients 준비)
Stage 2: 전체 학습 → 안정적인 head로 gentle adaptation
```

**결과**: OOD 성능 **+10%** 향상 (Kumar et al. 2022 ICLR)

### 2.2 구현 코드

```python
def train_lp_ft(encoder, head, train_loader, val_loader, device, config):
    """
    LP-FT (Linear Probe then Fine-tune) 2-stage training.

    Args:
        encoder: Pretrained encoder (e.g., NeuroMamba, SwiFT)
        head: Classification/regression head
        config: {
            'stage1_epochs': 20,
            'stage1_lr': 1e-3,
            'stage2_epochs': 30,
            'stage2_lr': 1e-4,  # 10x lower (NOT 100x - too low!)
        }
    """

    # ===== Stage 1: Linear Probing =====
    print("Stage 1: Linear Probing (head only)")

    # Freeze encoder
    for param in encoder.parameters():
        param.requires_grad = False
    encoder.eval()

    # Train head only
    optimizer = torch.optim.AdamW(head.parameters(), lr=config['stage1_lr'])

    for epoch in range(config['stage1_epochs']):
        train_loss, train_metric = train_epoch(encoder, head, train_loader, optimizer, ...)
        val_loss, val_metric = evaluate(encoder, head, val_loader, ...)
        print(f"[LP] Epoch {epoch+1}: train={train_metric:.4f}, val={val_metric:.4f}")

    # ===== Stage 2: Fine-tuning =====
    print("Stage 2: Fine-tuning (all layers)")

    # Unfreeze encoder
    for param in encoder.parameters():
        param.requires_grad = True
    encoder.train()

    # Train all with LOWER learning rate
    optimizer = torch.optim.AdamW(
        list(encoder.parameters()) + list(head.parameters()),
        lr=config['stage2_lr']  # 10x lower than stage 1
    )

    for epoch in range(config['stage2_epochs']):
        train_loss, train_metric = train_epoch(encoder, head, train_loader, optimizer, ...)
        val_loss, val_metric = evaluate(encoder, head, val_loader, ...)
        print(f"[FT] Epoch {epoch+1}: train={train_metric:.4f}, val={val_metric:.4f}")

    return encoder, head
```

### 2.3 하이퍼파라미터 가이드

| Parameter | 권장값 | 범위 | 비고 |
|-----------|--------|------|------|
| `stage1_epochs` | 20 | 10-30 | Head 수렴까지 |
| `stage1_lr` | 1e-3 | 1e-4 ~ 1e-2 | 상대적으로 높음 |
| `stage2_epochs` | 30 | 20-50 | Full 수렴까지 |
| `stage2_lr` | **1e-4** | 5e-5 ~ 5e-4 | **Stage1의 1/10** |
| `weight_decay` | 0.01 | 0.001 ~ 0.1 | AdamW L2 regularization |
| `warmup_ratio` | 0.1 | 0.05 ~ 0.15 | Stage2 초반 warmup |
| `grad_clip` | 1.0 | 0.5 ~ 2.0 | Gradient clipping norm |

**핵심**:
- Stage 2 LR이 너무 높으면 feature distortion 발생
- **너무 낮으면 학습이 안 됨** (1e-5는 NeuroMamba에서 실패함)
- **Warmup**은 Stage 2 시작 시 중요 (갑작스런 LR로 인한 distortion 방지)
- Cosine LR schedule이 고정 LR보다 효과적

### 2.4 개선된 Stage 2 구현

```python
# Stage 2: Fine-tuning with best practices
import torch
from torch.optim.lr_scheduler import CosineAnnealingLR, LinearLR, SequentialLR

# Unfreeze encoder
for param in encoder.parameters():
    param.requires_grad = True
encoder.train()

# Optimizer with weight decay
optimizer = torch.optim.AdamW(
    list(encoder.parameters()) + list(head.parameters()),
    lr=config['stage2_lr'],        # 1e-4
    weight_decay=config.get('weight_decay', 0.01),  # L2 regularization
    betas=(0.9, 0.999),
)

# Learning rate schedule with warmup
total_steps = len(train_loader) * config['stage2_epochs']
warmup_steps = int(total_steps * config.get('warmup_ratio', 0.1))

warmup_scheduler = LinearLR(optimizer, start_factor=0.1, total_iters=warmup_steps)
cosine_scheduler = CosineAnnealingLR(optimizer, T_max=total_steps - warmup_steps)
scheduler = SequentialLR(optimizer, [warmup_scheduler, cosine_scheduler], [warmup_steps])

# Training loop with gradient clipping
for epoch in range(config['stage2_epochs']):
    for batch in train_loader:
        optimizer.zero_grad()
        loss = compute_loss(encoder, head, batch)
        loss.backward()

        # Gradient clipping
        torch.nn.utils.clip_grad_norm_(
            list(encoder.parameters()) + list(head.parameters()),
            max_norm=config.get('grad_clip', 1.0)
        )

        optimizer.step()
        scheduler.step()  # Step per batch, not per epoch!
```

### 2.5 Hyperparameter 우선순위

실험 시 튜닝 우선순위:

1. **Stage 2 LR** (가장 중요) - 1e-5 ~ 5e-4 sweep
2. **Weight Decay** - 0, 0.01, 0.1 시도
3. **Warmup Ratio** - 0.05, 0.1, 0.15 시도
4. **Stage 2 Epochs** - 20, 30, 50 시도
5. **Gradient Clipping** - 보통 1.0으로 고정

---

## 3. LLRD (Layer-wise Learning Rate Decay)

### 3.1 개념

"깊은 레이어일수록 낮은 learning rate"

```
Layer 12 (top):     LR = 1e-4          ← 가장 높음 (task-specific)
Layer 11:           LR = 1e-4 × 0.9
Layer 10:           LR = 1e-4 × 0.9²
...
Layer 1 (bottom):   LR = 1e-4 × 0.9¹¹  ← 가장 낮음 (general features)
Embeddings:         LR = 1e-4 × 0.9¹²
```

### 3.2 왜 효과적인가?

- **하위 레이어**: General features (언어 구조, 기본 패턴) → 많이 바꾸면 안 됨
- **상위 레이어**: Task-specific features → 적극적으로 adaptation 필요

### 3.3 구현 코드

```python
def get_layer_wise_lr_params(model, base_lr=1e-4, decay=0.9):
    """
    Layer-wise Learning Rate Decay 파라미터 그룹 생성.

    Args:
        model: Encoder model with named parameters
        base_lr: Top layer learning rate
        decay: Multiplicative decay per layer (0.8-0.95)

    Returns:
        List of parameter groups for optimizer
    """
    param_groups = []

    # Get layer names and depths
    layer_depths = {}
    max_depth = 0

    for name, param in model.named_parameters():
        if not param.requires_grad:
            continue

        # Parse layer number from name (model-specific)
        # Example: "encoder.layers.5.mlp.weight" → depth 5
        if 'layers.' in name:
            depth = int(name.split('layers.')[1].split('.')[0])
        elif 'embed' in name:
            depth = -1  # Embeddings get lowest LR
        else:
            depth = max_depth  # Default to top

        layer_depths[name] = depth
        max_depth = max(max_depth, depth)

    # Group by depth and assign LR
    depth_params = {}
    for name, param in model.named_parameters():
        if not param.requires_grad:
            continue
        depth = layer_depths.get(name, max_depth)
        if depth not in depth_params:
            depth_params[depth] = []
        depth_params[depth].append(param)

    # Create param groups with decayed LR
    for depth, params in sorted(depth_params.items(), reverse=True):
        # Top layer (max_depth) gets base_lr
        # Each layer below gets decay * previous
        lr = base_lr * (decay ** (max_depth - depth))
        param_groups.append({
            'params': params,
            'lr': lr,
            'name': f'layer_{depth}'
        })
        print(f"Layer {depth}: LR = {lr:.2e}")

    return param_groups


# Usage
param_groups = get_layer_wise_lr_params(encoder, base_lr=1e-4, decay=0.9)
param_groups.append({'params': head.parameters(), 'lr': 1e-3, 'name': 'head'})
optimizer = torch.optim.AdamW(param_groups)
```

### 3.4 하이퍼파라미터

| Parameter | 권장값 | 범위 | 비고 |
|-----------|--------|------|------|
| `base_lr` | 1e-4 | 1e-5 ~ 1e-3 | Top layer LR |
| `decay` | 0.9 | 0.8 ~ 0.95 | 레이어당 감소율 |
| `head_lr` | 1e-3 | 1e-4 ~ 1e-2 | Head는 별도로 높게 |

### 3.5 LP-FT + LLRD 조합

```python
# Stage 1: LP (head only)
for param in encoder.parameters():
    param.requires_grad = False
optimizer = AdamW(head.parameters(), lr=1e-3)
# ... train stage 1 ...

# Stage 2: FT with LLRD
for param in encoder.parameters():
    param.requires_grad = True
param_groups = get_layer_wise_lr_params(encoder, base_lr=1e-4, decay=0.9)
param_groups.append({'params': head.parameters(), 'lr': 1e-3})  # Head LR slightly higher
optimizer = AdamW(param_groups)
# ... train stage 2 ...
```

---

## 4. LoRA (Low-Rank Adaptation)

### 4.1 개념

Weight matrix를 low-rank decomposition으로 근사:

```
Original: W (d × d)
LoRA:     W + A × B  where A (d × r), B (r × d), r << d

예: d=256, r=8
- Original params: 256 × 256 = 65,536
- LoRA params: 256 × 8 + 8 × 256 = 4,096 (6% of original)
```

### 4.2 언제 사용?

| 상황 | LoRA 사용 |
|------|-----------|
| N < 30 | **강력 권장** (overfitting 방지) |
| GPU 메모리 부족 | 권장 (gradient 저장 적음) |
| 여러 task 동시 학습 | 권장 (base model 공유) |
| N > 100, 메모리 충분 | LP-FT 권장 |

### 4.3 구현 (peft 라이브러리)

```python
from peft import LoraConfig, get_peft_model

lora_config = LoraConfig(
    r=8,                      # Rank (4-16 권장)
    lora_alpha=16,            # Scaling factor (보통 r의 2배)
    target_modules=["q_proj", "v_proj"],  # 어떤 layer에 적용?
    lora_dropout=0.1,
    bias="none",
)

model = get_peft_model(encoder, lora_config)
print(f"Trainable params: {model.print_trainable_parameters()}")
# 예: trainable params: 0.5% of total
```

### 4.4 Rank 선택 가이드

| Rank | Trainable % | 용도 |
|------|-------------|------|
| 4 | ~0.1% | 극소량 데이터 (N < 20) |
| 8 | ~0.3% | 적은 데이터 (N < 50) |
| 16 | ~0.5% | 일반적 |
| 32+ | ~1%+ | 복잡한 task |

---

## 5. 실험 결과 로그

### 5.1 LePetitPrince (N=49, EN)

| Strategy | Sex (Bal.Acc) | Age (Corr) | Notes |
|----------|---------------|------------|-------|
| **PCA Ridge** | 0.58 | 0.04 | Baseline |
| **LP** | 0.50 | 0.02 | Chance level (expected) |
| **Scratch** | **0.72** | **0.24** | Best result, LR=1e-4 |
| **LP-FT (v1)** | 0.50 | 0.007 | ❌ Failed: Stage2 LR=1e-5 too low |
| **LP-FT (v2)** | - | - | 🔄 Job 71303, 71304: LR=1e-4 only |
| **LP-FT (v3)** | - | - | 🔄 Job 71305, 71306: +warmup+cosine+wd |

### v2 vs v3 비교

| Version | Stage2 LR | Weight Decay | Warmup | LR Schedule | Grad Clip |
|---------|-----------|--------------|--------|-------------|-----------|
| **v1** | 1e-5 | 0 | ❌ | Fixed | ❌ |
| **v2** | 1e-4 | 0 | ❌ | Fixed | ❌ |
| **v3** | 1e-4 | 0.01 | ✅ 10% | Cosine | ✅ 1.0 |

**핵심 발견**:
- LP 실패 → pretrained features가 sex/age에 대해 linearly separable하지 않음
- Scratch 성공 (LR=1e-4) → fine-tuning이 필수
- LP-FT v1 실패 → Stage 2 LR이 1e-5로 너무 낮았음 (Scratch의 1/10)
- v2 vs v3 결과 대기 중 → warmup/cosine이 도움되는지 확인 예정

*Updated: 2026-01-10*

---

## 6. Troubleshooting

### 6.1 PCA n_components 에러

```
ValueError: n_components=50 must be between 0 and min(n_samples, n_features)=39
```

**원인**: PCA 공분산 행렬의 rank가 `min(n_samples, n_features)`로 제한됨

**해결**: `n_components = min(50, n_train - 1)`

### 6.2 Stage 2에서 성능 변화 없음 / 하락

**증상 A**: LP-FT Stage 2에서 성능이 Stage 1과 동일하거나 약간 하락
- 예: sex bal_acc가 0.50에서 변화 없음

**원인**: Stage 2 LR이 **너무 낮음** → weights가 거의 안 바뀜

**해결**: Stage 2 LR을 높이기 (1e-5 → 1e-4, Scratch와 동일)

---

**증상 B**: LP-FT Stage 2에서 성능이 크게 하락
- 예: validation loss 급증, train acc 급감

**원인**: Stage 2 LR이 **너무 높음** → feature distortion

**해결**: Stage 2 LR을 낮추기 (1e-3 → 1e-4)

### 6.3 LP에서 Balanced Accuracy = 0.5

**증상**: LP가 random 수준 (모든 샘플 같은 class로 예측)

**원인**: Pretrained features가 해당 task에 대해 linearly separable하지 않음

**해결**:
1. Fine-tuning 필요 (LP-FT, LoRA)
2. 또는 다른 pretrained checkpoint 시도

---

## 7. References

### LP-FT 원논문
- [Kumar et al. 2022 (ICLR)](https://arxiv.org/abs/2202.10054) - LP-FT 원논문 "Fine-Tuning can Distort Pretrained Features"
- [NeurIPS 2024](https://arxiv.org/abs/2405.16747) - LP-FT NTK 이론적 분석

### Fine-tuning Hyperparameters
- [How to Fine-Tune Vision Models with SGD](https://arxiv.org/pdf/2211.09359) - LR, Weight Decay 권장값
- [Advanced Techniques for Fine-tuning Transformers](https://towardsdatascience.com/advanced-techniques-for-fine-tuning-transformers-82e4e61e16e/) - Warmup, Scheduler 가이드
- [Fine-tuning LLMs Hyperparameters Glossary](https://modal.com/blog/fine-tuning-llms-hyperparameters-glossary-article) - 하이퍼파라미터 용어집

### 기타
- [LoRA](https://arxiv.org/abs/2106.09685) - Low-Rank Adaptation
- [Layer-wise LR in PyTorch](https://www.kozodoi.me/blog/20220329/discriminative-lr)
- `FINETUNING-STRATEGIES.md` - 전체 문헌 리뷰

---

*BEACON Benchmark Project | Transconnectome Lab*
