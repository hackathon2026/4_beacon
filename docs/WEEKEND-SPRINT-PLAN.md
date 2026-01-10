# Weekend Sprint Plan: LePetitPrince Baseline Results

> **Created**: 2026-01-10
> **Deadline**: 2026-01-18 (Hackathon)
> **Goal**: 5개 데이터셋 논문 결과, 우선 LePetitPrince 검증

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
- [x] Frame 캐시 생성 완료
- [ ] NeuroMamba scratch: sex, age
- [ ] NeuroMamba LP: sex, age
- [ ] PCA Ridge: sex, age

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

*BEACON Benchmark Project | Transconnectome Lab*
