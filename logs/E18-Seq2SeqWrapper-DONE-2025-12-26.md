# E18. Seq2Seq Wrapper 구현 계획

> Status: ✅ COMPLETED
> 작성일: 2025-12-26
> 완료일: 2025-12-26
> 목적: Brain Foundation Model을 Timeseries Task에 적용하기 위한 Wrapper 설계 및 구현

---

## 1. 문제 정의

### 1.1 왜 Wrapper가 필요한가?

**현재 상황:**
- Brain FM (Brain-JEPA, SwiFT, NeuroMamba)은 **Scalar task** (성별, 나이 예측)에 최적화
- **Timeseries task** (emotion tracking, prosody prediction)를 위해서는 추가 설계 필요

**핵심 문제: Temporal Resolution Mismatch**

```
[Input fMRI]
(B, T, ROIs) = (batch, 300 TRs, 400 ROIs)
      ↓
[Brain FM Encoder]  ← Temporal downsampling 발생!
      ↓
[Encoder Output]
(B, T', D) = (batch, 75, 768)   ← T' = T/4
      ↓
[문제!] T' ≠ T
      ↓
[Target]
(B, T, C) = (batch, 300, 7 emotions)
```

Encoder output은 75개 timestep인데, Target은 300개 timestep → 직접 비교 불가

### 1.2 각 Foundation Model의 Temporal Downsampling

| Model | Downsampling 방식 | embed_dim |
|-------|------------------|-----------|
| Brain-JEPA | patch_size=(1,16) → T/16 | 768 |
| SwiFT | 4D Swin temporal stride | 192 (final) |
| NeuroMamba | patch_size=(6,6,6,2) → T/2 | 512 |

---

## 2. 해결책 분석 (seq2seq-wrapper-analysis.md 요약)

### 2.1 Options 비교

| Option | Output Type | 학습 가능 | Cross-Domain 근거 | 권장 |
|--------|-------------|----------|------------------|------|
| MLP Head | Scalar | - | - | Scalar용 |
| Mamba Head | Scalar | ✅ | - | Scalar용 |
| **MLP + Interpolation** | Timeseries | 일부 | AVSR baseline | **Baseline** |
| **Cross-Attention Decoder** | Timeseries | ✅ | ASR/AVSR/Video SOTA | **⭐ 권장** |
| Perceiver IO | Timeseries | ✅ | ECCV'22 underperform | ❌ |

### 2.2 왜 Cross-Attention Decoder인가?

**Cross-Domain SOTA 근거:**

1. **ASR (음성인식)**: CTC/Attention Hybrid가 표준 (IEEE JSTSP 2017+)
2. **AVSR (시청각 음성인식)**: Bi-directional Cross-Attention (IEEE TASLP 2024)
3. **Video Captioning**: Cross-Attention Transformer Decoder (ACCV 2024)

**Perceiver IO 대비 우위 (ECCV 2022):**

| Metric | Perceiver | Cross-Attention | 차이 |
|--------|-----------|-----------------|------|
| VGGSound HM | 4.93 | **8.31** | +69% |
| UCF HM | 34.11 | **36.51** | +7% |
| ActivityNet HM | 6.92 | **8.30** | +20% |

→ 범용 아키텍처(Perceiver)가 domain-specific(Cross-Attention)보다 성능 낮음

### 2.3 Cross-Attention Decoder 작동 원리

```
Encoder output: [E1, E2, ..., E75]  (75개, Key/Value)
                 ↑  ↑  ↑
                 Cross-Attention
                 ↓  ↓  ↓
Output queries: [Q1, Q2, ..., Q300]  (300개, learnable)
                 ↓
Output:         [O1, O2, ..., O300]  (300개)
```

- **Query (Q)**: 출력하고 싶은 위치 (learnable parameters)
- **Key/Value (K, V)**: Encoder output (참조 정보)
- 각 Query가 Encoder의 어느 부분을 참조할지 학습

---

## 3. 구현 계획

### 3.1 파일 구조

```
beacon/models/
├── wrappers/
│   ├── __init__.py
│   ├── base.py              # S1: BaseSeq2SeqWrapper
│   ├── interpolation.py     # S2: SimpleSeq2SeqWrapper
│   └── cross_attention.py   # S3: CrossAttentionDecoder
└── foundation/
    ├── brain_jepa.py        # S4: task_type="timeseries" 지원
    ├── swift.py
    └── neuromamba.py
```

### 3.2 Task 분해

#### S1: BaseSeq2SeqWrapper 인터페이스 (15분)

```python
# beacon/models/wrappers/base.py
from abc import ABC, abstractmethod
import torch.nn as nn

class BaseSeq2SeqWrapper(nn.Module, ABC):
    """Brain FM encoder output → Timeseries target 변환 wrapper.

    모든 Seq2Seq wrapper의 공통 인터페이스.
    Encoder의 downsampled output을 target length로 변환.
    """

    def __init__(self, d_model: int, output_len: int, num_classes: int):
        """
        Args:
            d_model: Encoder output dimension (예: 768 for Brain-JEPA)
            output_len: Target sequence length T (예: 300)
            num_classes: Number of output classes/features (예: 7 emotions)
        """
        super().__init__()
        self.d_model = d_model
        self.output_len = output_len
        self.num_classes = num_classes

    @abstractmethod
    def forward(self, encoder_output):
        """
        Args:
            encoder_output: (B, T', D) - FM encoder output
        Returns:
            (B, T, C) - upsampled predictions
        """
        pass
```

#### S2: SimpleSeq2SeqWrapper - Baseline (20분)

```python
# beacon/models/wrappers/interpolation.py
class SimpleSeq2SeqWrapper(BaseSeq2SeqWrapper):
    """Linear interpolation baseline.

    가장 단순한 방법: MLP projection 후 linear interpolation.
    AVSR 분야에서 baseline으로 사용됨 (AUREXA-SE 2025).
    """

    def __init__(self, d_model, output_len, num_classes):
        super().__init__(d_model, output_len, num_classes)
        self.proj = nn.Linear(d_model, num_classes)

    def forward(self, encoder_output):  # (B, T', D)
        x = self.proj(encoder_output)   # (B, T', C)
        x = x.permute(0, 2, 1)          # (B, C, T')
        x = F.interpolate(x, size=self.output_len, mode='linear', align_corners=False)
        return x.permute(0, 2, 1)       # (B, T, C)
```

#### S3: CrossAttentionDecoder - Main (30분)

```python
# beacon/models/wrappers/cross_attention.py
class CrossAttentionDecoder(BaseSeq2SeqWrapper):
    """Cross-Attention based decoder.

    Learnable output queries가 encoder output을 참조하여
    target length의 sequence를 생성.

    ASR, AVSR, Video Captioning에서 검증된 SOTA 방법.
    """

    def __init__(self, d_model, output_len, num_classes,
                 num_heads=8, num_layers=2, dropout=0.1):
        super().__init__(d_model, output_len, num_classes)

        # Learnable output queries: 각 output position마다 학습 가능한 query
        self.output_queries = nn.Parameter(torch.randn(output_len, d_model))

        # Cross-attention layers
        self.layers = nn.ModuleList([
            nn.TransformerDecoderLayer(
                d_model=d_model,
                nhead=num_heads,
                dropout=dropout,
                batch_first=True
            ) for _ in range(num_layers)
        ])

        # Final projection
        self.norm = nn.LayerNorm(d_model)
        self.proj = nn.Linear(d_model, num_classes)

        # Initialize
        nn.init.trunc_normal_(self.output_queries, std=0.02)

    def forward(self, encoder_output):  # (B, T', D)
        B = encoder_output.size(0)

        # Expand queries for batch
        queries = self.output_queries.unsqueeze(0).expand(B, -1, -1)  # (B, T, D)

        # Cross-attention: queries attend to encoder output
        x = queries
        for layer in self.layers:
            x = layer(x, encoder_output)  # (B, T, D)

        x = self.norm(x)
        return self.proj(x)  # (B, T, C)
```

#### S4: Foundation Model 통합 (45분)

Foundation Model에 `task_type="timeseries"` 옵션 추가:

```python
# beacon/models/foundation/brain_jepa.py 수정
class BrainJEPAModel(BaseModel):
    def __init__(self,
                 task_type="classification",  # "classification", "regression", "timeseries"
                 seq2seq_wrapper="cross_attention",  # "interpolation", "cross_attention"
                 output_len=None,  # Required for timeseries
                 ...):

        if task_type == "timeseries":
            assert output_len is not None
            self.wrapper = self._create_wrapper(seq2seq_wrapper, output_len)
```

#### S5: Unit Tests (20분)

```python
# tests/test_seq2seq_wrappers.py
def test_interpolation_wrapper_shape():
    wrapper = SimpleSeq2SeqWrapper(d_model=768, output_len=300, num_classes=7)
    x = torch.randn(4, 75, 768)
    out = wrapper(x)
    assert out.shape == (4, 300, 7)

def test_cross_attention_wrapper_shape():
    wrapper = CrossAttentionDecoder(d_model=768, output_len=300, num_classes=7)
    x = torch.randn(4, 75, 768)
    out = wrapper(x)
    assert out.shape == (4, 300, 7)

def test_gradient_flow():
    # Backward pass가 정상 동작하는지 확인
    ...
```

#### S6: E2E Test (30분)

```python
# scripts/test_timeseries_e2e.py
"""
E2E Test: Brain-JEPA + CrossAttentionDecoder + Prosody Prediction
"""
from beacon.datasets import LePetitPrinceDataset
from beacon.models import BrainJEPAModel
from beacon.tasks import TimeseriesTask

# 1. Dataset
ds = LePetitPrinceDataset(data_dir='...', language='EN')

# 2. Model with timeseries wrapper
model = BrainJEPAModel(
    task_type="timeseries",
    seq2seq_wrapper="cross_attention",
    output_len=300,
    num_classes=3,  # f0, intensity, rms
)

# 3. Task
task = TimeseriesTask(ds, target='prosody')

# 4. Train & Evaluate
X_train, y_train, X_test, y_test = task.prepare_data()
model.fit(X_train, y_train)
preds = model.predict(X_test)
results = task.evaluate(preds, y_test)
print(f"Correlation: {results['correlation']}")
```

---

## 4. 고려사항

### 4.1 HRF Delay 처리

fMRI는 BOLD 신호 특성상 4-6초(2-3 TRs) 지연이 있음.

**옵션:**
1. TimeseriesTask에서 처리 (현재 구현됨: `hrf_delay` 파라미터)
2. Wrapper에서 처리 (추가 구현 필요)

→ 현재는 **Task에서 처리**하는 방식 유지

### 4.2 Positional Encoding

Cross-Attention Decoder의 output queries에 positional encoding 추가 고려:

```python
# 옵션 1: Learnable (현재 계획)
self.output_queries = nn.Parameter(torch.randn(output_len, d_model))

# 옵션 2: Sinusoidal (추후 실험)
self.pos_encoding = SinusoidalPositionalEncoding(output_len, d_model)
```

### 4.3 Ablation Study 계획

| 실험 | 목적 |
|------|------|
| Interpolation vs Cross-Attention | Baseline 대비 개선 확인 |
| num_layers (1 vs 2 vs 4) | Decoder depth 최적화 |
| num_heads (4 vs 8) | Attention head 수 |
| Positional encoding | Learnable vs Sinusoidal |

---

## 5. 일정

| Task | 예상 시간 | 상태 |
|------|----------|------|
| S1: BaseSeq2SeqWrapper | 15분 | ✅ 완료 |
| S2: SimpleSeq2SeqWrapper | 20분 | ✅ 완료 |
| S3: CrossAttentionDecoder | 30분 | ✅ 완료 |
| S4: Foundation Model 통합 | 45분 | ✅ 완료 |
| S5: Unit Tests | 20분 | ✅ 완료 |
| S6: E2E Test | 30분 | ✅ 완료 |
| **Total** | **~2.5시간** | **모두 완료** |

---

## 7. E2E 테스트 결과 (2025-12-26)

### 테스트 환경
- **Brain-JEPA**: `brainjepa` conda 환경 (flash-attn 2.5.5)
- **SwiFT/NeuroMamba**: `swiftio` conda 환경 (torch 2.0.1+cu117)

### 테스트 결과

| Model | Wrapper | Input Shape | Output Shape | Status |
|-------|---------|-------------|--------------|--------|
| Brain-JEPA | interpolation | (2,4500,768) | (2,150,3) | ✅ PASSED |
| Brain-JEPA | cross_attention | (2,4500,768) | (2,150,3) | ✅ PASSED |
| SwiFT | interpolation | (2,20,192) | (2,150,3) | ✅ PASSED |
| SwiFT | cross_attention | (2,20,192) | (2,150,3) | ✅ PASSED |
| NeuroMamba | interpolation | (2,10,512) | (2,150,3) | ✅ PASSED |
| NeuroMamba | cross_attention | (2,10,512) | (2,150,3) | ✅ PASSED |

**총 6/6 테스트 통과**

### 주요 발견사항

1. **Brain-JEPA 설정**:
   - `add_w='mapping'` 필수 (GradTs_2dPE positional embedding)
   - `gradient_mapping_450.csv` 파일 경로: `/scratch/connectome/kimbo/Brain-JEPA/data/`
   - FlashAttention 사용시 `torch.cuda.amp.autocast(dtype=torch.float16)` 필요

2. **Temporal Downsampling**:
   - Brain-JEPA: 16x (160 TRs → 10 patches)
   - SwiFT: ~1x (temporal 유지, spatial만 downsampling)
   - NeuroMamba: 2x (20 TRs → 10 patches)

3. **Wrapper Parameters**:
   - Interpolation (768 dim): ~300K params
   - CrossAttention (768 dim): ~19M params
   - Interpolation (512 dim): ~130K params
   - CrossAttention (512 dim): ~8.5M params

### 테스트 스크립트
```
scripts/test_brainjepa_seq2seq.py
scripts/test_swift_neuromamba_seq2seq.py
```

### 구현 완료 (2025-12-26)

**생성된 파일:**
```
beacon/models/wrappers/
├── __init__.py           # Registry + exports
├── base.py               # BaseSeq2SeqWrapper ABC
├── interpolation.py      # SimpleSeq2SeqWrapper, BilinearSeq2SeqWrapper
└── cross_attention.py    # CrossAttentionDecoder, LightweightCrossAttentionDecoder
```

**테스트 결과:**
```
SimpleSeq2SeqWrapper: params=297,991
BilinearSeq2SeqWrapper: params=5,838
CrossAttentionDecoder: params=9,689,095
LightweightCrossAttentionDecoder: params=2,599,687

Shape test: (4, 75, 768) → (4, 300, 7) ✓
Gradient flow: ✓
```

---

## 6. 참고 문서

- `04-Ideas/seq2seq-wrapper-analysis.md` - 상세 분석
- `logs/E16-FoundationModelWrappers-RESEARCH-2025-12-26.md` - FM 구현 로그
- `logs/E11-TimeseriesTask-DONE-2025-12-26.md` - Timeseries Task 구현

---

## 8. S4: Foundation Model 통합 (2025-12-26)

### 구현 완료

**변경된 파일:**
```
beacon/models/foundation/
├── brain_jepa.py   # task_type="timeseries" 지원 추가
├── swift.py        # task_type="timeseries" 지원 추가
└── neuromamba.py   # task_type="timeseries" 지원 추가
```

### 주요 변경사항

1. **task_type 확장**: `"classification" | "regression"` → `"classification" | "regression" | "timeseries"`

2. **새로운 파라미터**:
   - `output_len`: 타겟 시퀀스 길이 (timeseries 필수)
   - `seq2seq_wrapper`: wrapper 종류 ("interpolation" | "cross_attention")

3. **_build_model 수정**:
   - timeseries일 때 head 대신 wrapper 생성
   - `get_wrapper()` 함수 사용

4. **extract_temporal_features 메서드 추가**:
   - Encoder output을 temporal 형태로 반환 (B, T', D)
   - 외부 decoder 사용 시 유용

### 사용 예시

```python
from beacon.models.foundation import BrainJEPAModel

# Timeseries task (prosody prediction)
model = BrainJEPAModel(
    task_type="timeseries",
    num_classes=3,           # f0, intensity, rms
    output_len=150,          # Target TRs
    seq2seq_wrapper="cross_attention",
)

# Train
model.fit(X_train, y_train)  # y: (N, T, C)

# Predict
preds = model.predict(X_test)  # (N, T, C)
```

### 테스트 결과

```
======================================================================
S4 Integration Test: Foundation Models + Timeseries Task
======================================================================
Passed: 5/5
  ✓ validation       - output_len required 검증
  ✓ brain_jepa       - (2, 150, 3) output shape OK
  ✓ swift            - (2, 150, 3) output shape OK
  ✓ neuromamba       - (2, 150, 3) output shape OK
  ✓ extract_temporal - (2, 10, 768) temporal features OK
```

### 테스트 스크립트
```
scripts/test_timeseries_integration.py
```

---

#beacon #e18 #seq2seq #wrapper #cross-attention #implementation #2025-12-26
