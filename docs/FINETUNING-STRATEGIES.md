# Fine-tuning Strategies for fMRI Foundation Models

> **연구 노트**: Encoder Domain Adaptation 문헌 리뷰 및 BEACON 적용 분석
>
> Last updated: 2026-01-05

---

## Table of Contents

1. [배경: 왜 Fine-tuning 전략이 중요한가?](#1-배경-왜-fine-tuning-전략이-중요한가)
2. [연구 흐름: PEFT는 왜, 어떻게 발전했는가?](#2-연구-흐름-peft는-왜-어떻게-발전했는가)
3. [Fine-tuning 전략 총정리 (2024-2025)](#3-fine-tuning-전략-총정리-2024-2025)
4. [LP-FT: 왜 효과적인가?](#4-lp-ft-왜-효과적인가)
5. [LP-FT vs LoRA: 근본적 차이](#5-lp-ft-vs-lora-근본적-차이)
6. [Task/Dataset별 최적 전략](#6-taskdataset별-최적-전략)
7. [BEACON 실험 설계](#7-beacon-실험-설계)
8. [Web Visualization 설계](#8-web-visualization-설계)
9. [결론 및 권장사항](#9-결론-및-권장사항)
10. [References](#10-references)

---

## 1. 배경: 왜 Fine-tuning 전략이 중요한가?

### 1.1 현재 문제

BEACON 벤치마크에서 NeuroMamba pretrained checkpoint (5M_E256.pt)를 사용한 sex classification 실험 결과:

```
Job 70634 결과:
- CV balanced_accuracy = 0.5000 (모든 fold에서 동일)
- Loss ≈ 0.66-0.69 (ln(2) ≈ 0.693, random 수준)
- Predictions: [1 1 1 1 1 1 1 1 1 1] (모든 sample을 같은 class로 예측)
```

**해석**: Frozen encoder + linear head 방식이 이 case에서 완전히 실패. Autoregressive pretrained features가 sex classification에 대해 linearly separable하지 않음.

### 1.2 핵심 질문

1. **LP-FT가 최선인가?** 그 근거는?
2. **LoRA와 LP-FT의 차이점**은 무엇인가?
3. **Task/Dataset별로 최적 전략이 다른가?**
4. 실험 결과를 **웹에서 어떻게 효과적으로 시각화**할 것인가?

---

## 2. 연구 흐름: PEFT는 왜, 어떻게 발전했는가?

### 2.1 문제의 시작: Full Fine-tuning의 한계

```
┌─────────────────────────────────────────────────────────────────────────┐
│  2018-2019: BERT/GPT 시대의 딜레마                                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Pretrained Model (110M params)                                         │
│         │                                                               │
│         ▼                                                               │
│  ┌─────────────────┐                                                    │
│  │ Full Fine-tune  │ → Task A용 모델 (110M) ─┐                          │
│  └─────────────────┘                         │                          │
│         │                                    ├→ 저장공간: 330M+         │
│         ▼                                    │   GPU 메모리: 매번 Full  │
│  ┌─────────────────┐                         │   Catastrophic forgetting│
│  │ Full Fine-tune  │ → Task B용 모델 (110M) ─┤                          │
│  └─────────────────┘                         │                          │
│         │                                    │                          │
│         ▼                                    │                          │
│  ┌─────────────────┐                         │                          │
│  │ Full Fine-tune  │ → Task C용 모델 (110M) ─┘                          │
│  └─────────────────┘                                                    │
│                                                                         │
│  문제: 모델이 커질수록 (GPT-3: 175B) 이 방식은 불가능                      │
└─────────────────────────────────────────────────────────────────────────┘
```

**핵심 문제들:**
1. **메모리**: 175B 모델 full fine-tuning → 수백 GB GPU 메모리 필요
2. **저장공간**: Task마다 전체 모델 복사 → 비현실적
3. **Catastrophic Forgetting**: Fine-tuning이 pretrained knowledge 파괴
4. **Overfitting**: 작은 데이터셋에서 전체 파라미터 학습 → 과적합

### 2.2 해결책의 진화: "어떤 파라미터를 학습할 것인가?"

```
연구 질문의 변천:

2019: "전체를 학습하지 않고도 adaptation이 가능할까?"
      └─→ Adapter Tuning 탄생

2020: "더 적은 파라미터로도 가능할까?"
      └─→ Prefix Tuning, Prompt Tuning

2021: "Weight 자체를 효율적으로 update할 수 있을까?"
      └─→ LoRA (Low-Rank Adaptation)

2022: "Fine-tuning이 pretrained features를 망가뜨린다고?"
      └─→ LP-FT (Linear Probe then Fine-tune)

2023: "메모리를 더 줄일 수 없을까?"
      └─→ QLoRA (4-bit quantization)

2024: "LoRA를 더 개선할 수 없을까?"
      └─→ DoRA (magnitude/direction 분리)

2024-25: "fMRI에 특화된 방법은?"
      └─→ NeuroSTORM TPT, BrainGFM Graph Prompts
```

### 2.3 핵심 통찰의 발전

| 시기 | 핵심 발견 | 논문 | 영향 |
|------|----------|------|------|
| 2019 | "Adaptation은 low-dimensional subspace에서 일어난다" | Intrinsic Dimensionality | 모든 PEFT의 이론적 기반 |
| 2021 | "Weight update는 low-rank로 근사 가능" | LoRA | 현재 가장 널리 사용 |
| 2022 | "Random head에서 오는 gradient가 features를 파괴" | LP-FT | OOD 성능 혁신 |
| 2023 | "Frozen weights는 4-bit로 quantize 가능" | QLoRA | Consumer GPU에서 LLM 학습 |
| 2024 | "Magnitude와 Direction을 분리하면 더 좋다" | DoRA | LoRA의 후계자 |

### 2.4 연구 흐름 다이어그램

```
                            PEFT 연구의 계보

     ┌──────────────────────────────────────────────────────────────┐
     │                                                              │
     │   Intrinsic Dimensionality (2020)                           │
     │   "Adaptation은 저차원 공간에서 충분"                          │
     │              │                                               │
     │              ▼                                               │
     │   ┌─────────────────────────────────────────────────────┐   │
     │   │              PEFT Methods 분기                       │   │
     │   └─────────────────────────────────────────────────────┘   │
     │         │              │              │              │       │
     │         ▼              ▼              ▼              ▼       │
     │   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐    │
     │   │ Additive│   │Selective│   │Reparame-│   │  Side   │    │
     │   │ Methods │   │ Methods │   │terized  │   │ Network │    │
     │   └────┬────┘   └────┬────┘   └────┬────┘   └────┬────┘    │
     │        │             │             │             │          │
     │   Adapter       BitFit         LoRA          LST           │
     │   Prefix        FISH Mask      DoRA          Side-Tuning   │
     │   Prompt        Diff Pruning   AdaLoRA                     │
     │                                QLoRA                        │
     │                                VeRA                         │
     │                                                              │
     └──────────────────────────────────────────────────────────────┘

                    LoRA 계열의 세부 진화

     LoRA (2021) ─────┬────────────────────────────────────────────
                      │
                      ├─→ QLoRA (2023): + 4-bit quantization
                      │         └─→ 메모리 90% 감소
                      │
                      ├─→ AdaLoRA (2023): + adaptive rank
                      │         └─→ 중요한 layer에 더 많은 rank
                      │
                      ├─→ DoRA (2024): + magnitude/direction 분리
                      │         └─→ ICML 2024 Oral, LoRA+3.7%
                      │
                      ├─→ VeRA (2024): frozen random matrices
                      │         └─→ 극한의 파라미터 효율
                      │
                      └─→ DyLoRA, MoRA, LoRA-XS, ...
```

---

## 3. Fine-tuning 전략 총정리 (2024-2025)

### 3.1 Low-Rank Adaptation 계열

| Method | Year | 핵심 아이디어 | Params | 특징 |
|--------|------|--------------|--------|------|
| **LoRA** | 2021 | W + A×B low-rank decomposition | 0.1-1% | 기본형, 가장 널리 사용 |
| **QLoRA** | 2023 | LoRA + 4-bit quantization | 0.1% | 메모리 90%↓, 65B→48GB GPU |
| **DoRA** | 2024 | Weight → Magnitude + Direction 분리 | 0.1% | **ICML 2024 Oral**, LoRA+3.7% |
| **AdaLoRA** | 2023 | 중요도 기반 adaptive rank 할당 | 0.1-1% | 중요한 layer에 더 많은 rank |
| **DyLoRA** | 2023 | 학습 중 rank 동적 조정 | 0.1-1% | Task 복잡도에 맞춤 |
| **VeRA** | 2024 | Frozen random matrices + vectors만 학습 | <0.1% | 극한의 파라미터 효율 |
| **MoRA** | 2024 | High-rank updates | 1-2% | 복잡한 task용 |
| **LoRA-XS** | 2024 | Extremely small LoRA | <0.01% | 초경량 |

**조합형:**
- **QDoRA**: QLoRA + DoRA → Full FT보다 0.05% 높은 성능
- **DVoRA**: DoRA + VeRA → 0.02% params 추가로 성능 향상

### 3.2 Adapter 계열

| Method | Year | 핵심 아이디어 | Params | 특징 |
|--------|------|--------------|--------|------|
| **Adapter** | 2019 | Layer 사이에 bottleneck module 삽입 | 1-5% | **최초의 PEFT** |
| **Parallel Adapter** | 2022 | Attention과 병렬로 adapter 배치 | 1-5% | 더 나은 gradient flow |
| **AdapterFusion** | 2021 | 여러 adapter 결합 | 1-5% | Multi-task |
| **Compacter** | 2021 | Low-rank + Kronecker product | 0.1% | 더 작은 adapter |
| **MAM Adapter** | 2022 | Parallel FFN + Scaled Parallel Attention | 1-3% | Multi-head adapter |

### 3.3 Prompt/Prefix 계열

| Method | Year | 핵심 아이디어 | Params | 특징 |
|--------|------|--------------|--------|------|
| **Prompt Tuning** | 2021 | Input에 learnable tokens 추가 | <0.1% | 가장 간단 |
| **Prefix Tuning** | 2021 | 모든 layer에 prefix 추가 | 0.1% | 더 강력 |
| **P-Tuning v2** | 2022 | Deep prompt tuning | 0.1-1% | NLU에 효과적 |
| **NeuroSTORM TPT** | 2024 | fMRI용 Task-specific Prompt | <0.1% | **fMRI 특화** |
| **Graph Prompt** | 2025 | Graph-level learnable prompts | <0.1% | BrainGFM |

### 3.4 Selective/Sparse 계열

| Method | Year | 핵심 아이디어 | Params | 특징 |
|--------|------|--------------|--------|------|
| **BitFit** | 2022 | Bias terms만 학습 | 0.1% | 극단적 simple |
| **Diff Pruning** | 2021 | Sparse difference vector 학습 | 0.5% | L0 regularization |
| **FISH Mask** | 2021 | Fisher information 기반 선택 | 0.5-2% | 중요한 weight만 |
| **SPT** | 2022 | Sensitivity 기반 선택 | 1-2% | Task-specific |
| **SSF** | 2022 | Scale-Shift Fine-tuning | 0.1% | Activation 조정 |
| **IA3** | 2022 | Activation scaling vectors | <0.1% | 극경량 |

### 3.5 Side Network 계열

| Method | Year | 핵심 아이디어 | Params | 특징 |
|--------|------|--------------|--------|------|
| **Side-Tuning** | 2020 | 별도 side network 학습 | 5-10% | Backbone freeze |
| **LST** | 2022 | Ladder 연결로 side network | 2-5% | **메모리 69%↓**, QLoRA보다 효율 |
| **LAST** | 2024 | Low-rank attention side network | 1-2% | 병렬 처리 가능 |

### 3.6 Learning Rate 전략

| Method | Year | 핵심 아이디어 | 특징 |
|--------|------|--------------|------|
| **LLRD** | 2020 | Layer별 다른 LR (상위→높음, 하위→낮음) | decay 0.8-0.9 권장 |
| **LP-FT** | 2022 | Linear Probe → Fine-tune 2단계 | **OOD +10%** |
| **Gradual Unfreezing** | 2018 | 상위 layer부터 점진적 unfreeze | Overfitting 방지 |

### 3.7 Model Merging (Post-hoc)

| Method | Year | 핵심 아이디어 | 특징 |
|--------|------|--------------|------|
| **Model Soup** | 2022 | Fine-tuned 모델들 weight 평균 | Simple but effective |
| **TIES-Merging** | 2023 | Sign conflict 해결 + trimming | 간섭 최소화 |
| **DARE** | 2023 | 90% delta params drop + rescale | 극단적 sparsity |
| **DELLA** | 2024 | Drop + Elect + Fuse | TIES, DARE 능가 |
| **EMR-Merging** | 2024 | NeurIPS 2024 | 성능 저하 12%→1.6% |

### 3.8 Hybrid/Unified 접근

| Method | Year | 핵심 아이디어 | 특징 |
|--------|------|--------------|------|
| **UniPELT** | 2022 | LoRA + Adapter + Prefix 통합 | 자동 가중치 학습 |
| **NOAH** | 2023 | NAS로 PEFT 조합 탐색 | AutoML |
| **AUTOPEFT** | 2024 | 자동 PEFT 전략 선택 | Task-adaptive |

### 3.9 fMRI Foundation Model 특화

| Method | Model | 핵심 아이디어 | 특징 |
|--------|-------|--------------|------|
| **TPT** | NeuroSTORM | Task-specific Prompt Tuning | Mamba 기반 |
| **Graph Prompt** | BrainGFM | Graph-level learnable prompts | 25개 disorder |
| **ScaPT** | - | Scaffold Prompt Tuning | MICCAI 2024 |
| **Contrastive→FT** | SwiFT | Contrastive pretrain → Full FT | 원논문 방식 |

### 3.10 한눈에 보는 비교표

```
                     Trainable Params (log scale)

   0.01%   0.1%    1%     10%    100%
     │      │      │       │       │
     ▼      ▼      ▼       ▼       ▼
     ┌──────┬──────┬───────┬───────┬──────┐
     │VeRA  │LoRA  │Adapter│ Side  │Full  │
     │IA3   │DoRA  │       │Tuning │ FT   │
     │      │QLoRA │       │       │LP-FT │
     │Prompt│BitFit│       │       │      │
     └──────┴──────┴───────┴───────┴──────┘

     ◄─────── 메모리 효율 ───────►
     ◄─────── 성능 (일반적) ──────►
```

---

## 4. LP-FT: 왜 효과적인가?

### 4.1 원본 발견 (ICLR 2022)

**논문**: "Fine-Tuning can Distort Pretrained Features and Underperform Out-of-Distribution"
**저자**: Kumar et al.
**링크**: [OpenReview](https://openreview.net/forum?id=UYneFzXSJWh)

#### 핵심 발견

| Method | ID Accuracy | OOD Accuracy | 특징 |
|--------|-------------|--------------|------|
| Full Fine-tuning | +2% | **-7%** | Feature distortion |
| Linear Probing | Baseline | Baseline | Features 보존 |
| **LP-FT** | **+1%** | **+10%** | Best of both |

#### Feature Distortion 메커니즘

```
Full Fine-tuning의 문제:

  Random Head ──► Large Gradients ──► Feature Distortion ──► OOD 성능↓
       │                                      │
       │    초기 head가 random이므로           │
       │    gradient가 크고 noisy함            │
       │                                      ▼
       └─────────────────────────────► Pretrained features 파괴

LP-FT의 해결:

  Stage 1: Linear Probing
  ┌─────────────────────────────────────────────────────────────┐
  │  Frozen Encoder ──► Train Head ──► Well-initialized Head    │
  │       │                                    │                │
  │  Features 보존                    Classification margin 확보 │
  └─────────────────────────────────────────────────────────────┘
                              │
                              ▼
  Stage 2: Fine-tuning
  ┌─────────────────────────────────────────────────────────────┐
  │  Good Head ──► Small Gradients ──► Gentle Feature Adaptation│
  │       │                                    │                │
  │  이미 좋은 head이므로              Features 보존하면서 적응   │
  │  gradient가 작고 stable                                     │
  └─────────────────────────────────────────────────────────────┘
```

### 4.2 이론적 근거 (NeurIPS 2024)

**논문**: "Understanding LP-FT from NTK Perspective"
**링크**: [arXiv](https://arxiv.org/abs/2405.16747)

NTK(Neural Tangent Kernel) 이론으로 LP-FT 성공 원리 수학적 증명:

| Metric | FT | LoRA | LP-FT | LP-LoRA |
|--------|-----|------|-------|---------|
| Feature Change (↓) | High | Medium | **Low** | **Low** |
| Head Norm (↑) | Low | Low | **High** | **High** |
| ID Accuracy | ++ | + | **++** | + |
| OOD Accuracy | -- | - | **++** | + |

---

## 5. LP-FT vs LoRA: 근본적 차이

### 5.1 메커니즘 비교

```
┌───────────────────────────────────────────────────────────────┐
│                         LP-FT                                  │
├───────────────────────────────────────────────────────────────┤
│  Stage 1: Linear Probing          Stage 2: Fine-tuning        │
│  ┌────────────────────┐           ┌────────────────────┐      │
│  │ Encoder: Frozen    │           │ Encoder: Trainable │      │
│  │ Head: Trainable    │    ──►    │ Head: Trainable    │      │
│  │ LR: 1e-3           │           │ LR: 1e-5 (low!)    │      │
│  └────────────────────┘           └────────────────────┘      │
└───────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────┐
│                         LoRA                                   │
├───────────────────────────────────────────────────────────────┤
│  Single Stage:                                                 │
│  ┌────────────────────────────────────────────────────────┐   │
│  │  Original Weight W (frozen)                             │   │
│  │         │                                               │   │
│  │         └──► Output = W·x + (A·B)·x                     │   │
│  │                         ▲                               │   │
│  │              Low-rank matrices (trainable, rank << dim) │   │
│  └────────────────────────────────────────────────────────┘   │
└───────────────────────────────────────────────────────────────┘
```

### 5.2 정량적 비교

| Aspect | LP-FT | LoRA | DoRA |
|--------|-------|------|------|
| **Trainable Params** | 100% (stage 2) | 0.1-1% | 0.1-1% |
| **Memory (Training)** | Full gradients | Low-rank only | Low-rank only |
| **Training Time** | 2× (two stages) | 1× | 1× |
| **ID Performance** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **OOD Performance** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Overfitting Risk** | Medium | Low | Low |
| **Multi-task** | Separate models | Shared base | Shared base |

### 5.3 의사결정 가이드

```
                        메모리 제약
                     Low          High
                  ┌──────────────────────┐
    데이터       │                      │
    많음 (>1K)   │  LP-FT / Full FT     │  QLoRA / QDoRA
                 │                      │
                 ├──────────────────────┤
    중간         │  LP-FT / DoRA        │  LoRA / LST
    (100-1K)     │                      │
                 ├──────────────────────┤
    적음 (<100)  │  LoRA / VeRA         │  Prompt Tuning
                 │  Adapter             │  BitFit
                 └──────────────────────┘
```

---

## 6. Task/Dataset별 최적 전략

### 6.1 Task Type별

#### Classification (Sex, Disease)
| Dataset Size | Strategy | 이유 |
|--------------|----------|------|
| N < 50 | LoRA (rank 4-8) | Overfitting 방지 |
| 50 ≤ N < 200 | LP-FT | Moderate adaptation |
| N ≥ 200 | LP-FT / Full FT | Sufficient data |

#### Regression (Age)
- Classification과 유사
- MSE loss → Head norm 문제 적음

#### Timeseries (Prosody)
| Component | Strategy |
|-----------|----------|
| Encoder | LoRA or Partial unfreeze |
| Decoder | Full training |
| Cross-attention | Train from scratch |

### 6.2 BEACON Datasets

| Dataset | N | Domain Distance | 권장 |
|---------|---|-----------------|------|
| Sherlock | 16 | High | LoRA (rank 4) |
| SONG | 27 | Medium | LoRA |
| Mr. Bean | 53 | High | LoRA / LP-FT |
| Le Petit Prince | 112 | High | LP-FT |
| Narratives | 345 | Medium | LP-FT |

### 6.3 Model별

| Model | Pretraining | Best Strategy |
|-------|-------------|---------------|
| **SwiFT** | Contrastive | LP-FT / Full FT |
| **Brain-JEPA** | JEPA | LP-FT |
| **NeuroMamba** | Autoregressive | LP-FT + Low LR |

---

## 7. BEACON 실험 설계

### 7.1 실험 매트릭스

```
Models (3) × Tasks (3) × Strategies (6) × Datasets (5) = 270 experiments

Strategies:
├── Linear Probing (LP)
├── Full Fine-tuning (FT)
├── LP-FT (Two-stage)
├── LoRA (rank 8)
├── DoRA
└── LLRD
```

### 7.2 구현 우선순위

| Phase | Task | Timeline |
|-------|------|----------|
| 1 | freeze_encoder=False 실험 | Immediate |
| 2 | LP-FT 2-stage pipeline | Short-term |
| 3 | LoRA/DoRA 구현 | Medium-term |
| 4 | Cross-dataset OOD 평가 | Long-term |

---

## 8. Web Visualization 설계

### 8.1 Strategy Leaderboard

```
┌─────────────────────────────────────────────────────────────┐
│  Fine-tuning Strategy Comparison                             │
├─────────────────────────────────────────────────────────────┤
│  Strategy    │ Bal.Acc │ Params │ Time  │ OOD Gap           │
│  ───────────────────────────────────────────────────────    │
│  🥇 LP-FT    │  0.82   │  100%  │ 2.0x  │ +5.2%             │
│  🥈 DoRA     │  0.80   │  0.5%  │ 1.0x  │ +3.1%             │
│  🥉 LoRA-16  │  0.79   │  0.8%  │ 1.0x  │ +2.1%             │
│     Full FT  │  0.78   │  100%  │ 1.0x  │ -3.4%             │
│     LP       │  0.50   │  0.1%  │ 0.5x  │  0.0%             │
└─────────────────────────────────────────────────────────────┘
```

### 8.2 Efficiency Frontier Plot

```
Performance (Bal.Acc)
     ▲
0.85 │                        ★ LP-FT
     │                   ◆ DoRA
0.80 │              ● LoRA-16
     │          ○ LoRA-8
0.75 │
0.50 │ ○ LP (baseline)
     └────────────────────────────────────▶
     0.1%    1%      10%      100%
                Trainable Parameters
```

### 8.3 eval.yaml v1.3 Schema

```yaml
fine_tuning:
  strategy: "lp_ft"  # lp, ft, lp_ft, lora, dora, llrd
  lora_config:
    rank: 8
    alpha: 16
  lp_ft_config:
    stage1_epochs: 20
    stage2_lr: 1e-5
```

---

## 9. 결론 및 권장사항

### 9.1 핵심 결론

| Question | Answer |
|----------|--------|
| LP-FT가 최선? | 대부분 Yes, 단 small data/memory 제약 시 LoRA |
| LP-FT 근거? | NTK 이론 + 10개 OOD 데이터셋 실험 |
| 2024 트렌드? | DoRA 부상, QLoRA 일반화, Hybrid 접근 |

### 9.2 BEACON 구현 우선순위

1. **LP-FT** - OOD 성능 검증됨, 구현 간단
2. **DoRA** - LoRA보다 우수, peft 라이브러리 지원
3. **LLRD** - 추가 파라미터 없이 성능 향상
4. **QLoRA** - 메모리 제약 시

---

## 10. References

### Core Papers
1. Kumar et al. (2022). "Fine-Tuning can Distort Pretrained Features." ICLR. [Link](https://openreview.net/forum?id=UYneFzXSJWh)
2. "Understanding LP-FT from NTK Perspective." NeurIPS 2024. [Link](https://arxiv.org/abs/2405.16747)
3. Hu et al. (2021). "LoRA." ICLR 2022. [Link](https://arxiv.org/abs/2106.09685)
4. "DoRA." ICML 2024 Oral. [Link](https://arxiv.org/abs/2402.09353)
5. "QLoRA." NeurIPS 2023. [Link](https://arxiv.org/abs/2305.14314)

### fMRI Foundation Models
6. SwiFT. NeurIPS 2023. [Link](https://github.com/Transconnectome/SwiFT)
7. Brain-JEPA. NeurIPS 2024 Spotlight. [Link](https://github.com/Eric-LRL/Brain-JEPA)
8. NeuroMamba. [Link](https://openreview.net/forum?id=kftg4lmQi8)
9. NeuroSTORM. [Link](https://github.com/CUHK-AIM-Group/NeuroSTORM)

### Surveys
10. "PEFT: A Comprehensive Survey." [Link](https://arxiv.org/abs/2403.14608)
11. "Revisiting Fine-Tuning: A Survey." [Link](https://www.preprints.org/manuscript/202504.0743)

---

*BEACON Benchmark Project | Transconnectome Lab, Seoul National University*
