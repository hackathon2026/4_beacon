# Brain Foundation Models 비교 분석

피드백
* perceiver IO가 최신인가? - SOTA - seq to seq에 있어서? (어떤 점에서?)
* limitation 해결하는 새로운 모델이 어떤 방향으로 연구되고 있는지. + 고안까지 하면. 
* multimodal sequence modeling .


> 작성일: 2025-12-22
> 목적: NBB 프로젝트를 위한 foundation model + baseline 핵심 비교
> 면담용

---

## Executive Summary

| 모델             | 입력                 | 핵심 메커니즘                | 장점            | 단점                        |
| -------------- | ------------------ | ---------------------- | ------------- | ------------------------- |
| **Brain-JEPA** | ROI (450)          | JEPA + Brain Gradient  | 효율적, 해석 가능    | fine-grained 손실           |
| **SwiFT**      | Voxel (4D grid)    | Swin + Contrastive     | 공간 정보 보존      | background 비효율, 짧은 window |
| **NeuroMamba** | Voxel (4D patches) | Mamba + Autoregressive | Long-seq, 효율적 | spatial 정보 손실 가능성.        |

---

## SwiFT vs NeuroSTORM vs NeuroMamba 비교

| 항목 | SwiFT | NeuroSTORM | NeuroMamba |
|------|-------|------------|------------|
| **Backbone** | Swin Transformer | Mamba + Shifted-window | Mamba2 (pure) |
| **구조** | Hierarchical (grid-based) | Hierarchical (grid-based) | Flat sequence |
| **Pre-training** | Contrastive + MIM | MIM | Autoregressive |
| **Background 처리** | 포함 (padding) | 포함 (padding) | 제거 가능 |
| **Spatial 정보** | ✅ 보존 (계층적 축소) | ✅ 보존 (계층적 축소) | ⚠️ 순서로만 인코딩 |
| **Temporal 길이** | 제한적 (window 크기) | 제한적 (window 크기) | ✅ 긴 시퀀스 가능 |
| **Params** | 4.6M | 5.0M | 3.1M |
| **HCP Sex** | 92.9% | 93.3% | 94.9%* |

*NeuroMamba는 80/10/10 split (다른 모델은 70/15/15)

---

## Spatial vs Temporal 트레이드오프: 신경과학적 해석

### 각 모델이 강조하는 뇌의 측면

| 모델 | 강조 | 약화 | 신경과학적 의미 |
|------|------|------|----------------|
| **SwiFT/NeuroSTORM** | 공간 구조 | 긴 시간 시퀀스 | **"어디서"** 일어나는가 (Localization) |
| **NeuroMamba** | 시간 역학 | 원본 공간 구조 | **"어떻게 전개"**되는가 (Dynamics) |

### Task별 적합성 가설

```
Scalar tasks (trait-level):
├── Sex, Age → 뇌 구조/연결성의 개인차 → Spatial 중요
├── 예측: SwiFT/NeuroSTORM이 유리할 것
└── 왜? 성별/연령에 따른 뇌 영역별 차이가 핵심

Timeseries tasks (state-level):
├── Emotion, Surprisal → 자극에 대한 반응의 시간적 전개 → Temporal 중요
├── 예측: NeuroMamba가 유리할 것
└── 왜? 감정/놀람은 시간에 따라 변화하는 "과정"
```

### 신경과학자/심리학자로서의 해석 가능성

단순히 "어떤 모델이 좋다"를 넘어서:

```
만약 NeuroMamba가 Emotion tracking에서 압도적으로 좋다면?
→ "감정 처리는 공간적 위치보다 시간적 역학이 더 중요하다"
→ 신경과학적 가설 생성 가능

만약 SwiFT가 Age prediction에서 압도적으로 좋다면?
→ "노화는 특정 영역의 변화로 특징지어진다"
→ 어떤 영역이 중요한지 해석 가능 (attention map 등)
```

### Model Interpretability: 졸업 연구로의 확장

> **NBB 1달 플랜**: "어떤 모델이 어떤 task에 좋은가?" (What)
> **졸업 연구 확장**: "왜 그런가?" (Why) + 신경과학적 의미

```
연구 방향 예시:

1. Attention/State 분석
   - SwiFT: 어떤 공간 영역에 attention이 집중되는가?
   - NeuroMamba: 어떤 시간대의 state가 예측에 기여하는가?

2. Ablation으로 가설 검증
   - 특정 뇌 영역 마스킹 → 성능 변화 → 해당 영역의 중요성
   - 특정 시간대 제거 → 성능 변화 → critical time window 발견

3. 신경과학 문헌과의 연결
   - 모델이 발견한 중요 영역/시간대가 기존 연구와 일치하는가?
   - 새로운 발견이 있다면 → 신경과학적 가설 제안

4. Cross-task 일반화
   - Emotion에서 학습한 표상이 Arousal에도 전이되는가?
   - → 감정 처리의 공통 신경 기반에 대한 통찰
```

**핵심 메시지**:
> Foundation model 벤치마크가 단순 "leaderboard"가 아니라,
> **"뇌가 정보를 처리하는 방식에 대한 통찰"**을 제공할 수 있다.
> 이것이 NBB를 engineering paper가 아닌 **neuroscience paper**로 만드는 포인트.

---

## 용어 설명

### Pre-training 방식

**MIM (Masked Image Modeling)**
- 입력의 일부를 마스킹하고 복원하도록 학습
- 예: 전체 패치 중 75%를 가리고 → 원본 복원
- BERT의 MLM을 이미지/영상에 적용한 것
- **학습하는 것**: 전체 구조에서 빠진 부분을 채우는 능력

**Contrastive Learning**
- 같은 대상의 다른 view는 가깝게, 다른 대상은 멀게
- SwiFT: 같은 사람의 다른 시간대 fMRI는 유사하게 학습
- **학습하는 것**: 개인 간 차이를 구별하는 표상

**Autoregressive (Next-token Prediction)**
- GPT처럼 "다음에 뭐가 올까?" 예측
- NeuroMamba: t시점 패치들 → t+1 시점 패치 예측
- **학습하는 것**: 시간적 인과 관계, 뇌 활동의 흐름
```
[t=1] → [t=2] → [t=3] → [?]
                         ↑
                    이걸 예측하도록 학습
```

### 구조 관련

**Grid-based 구조**
```
┌───┬───┬───┬───┐
│ W │ W │ W │ W │  ← 고정된 window 크기 (예: 7×7×7)
├───┼───┼───┼───┤
│ W │ W │ W │ W │  ← window 내에서만 attention 계산
├───┼───┼───┼───┤
│ W │🧠│🧠│ W │  ← 뇌가 있든 없든 같은 grid로 처리
├───┼───┼───┼───┤
│ W │🧠│🧠│ W │
└───┴───┴───┴───┘
- 장점: 공간적 위치 관계가 구조적으로 보존
- 단점: 빈 window도 연산 → 비효율
```

**Flat sequence 구조**
```
[🧠1] → [🧠2] → [🧠3] → ... → [🧠N]

- 뇌 패치만 추출해서 1D 시퀀스로 나열
- 장점: 빈 공간 제외 → 효율적
- 단점: 원래 3D 위치 정보 손실 (positional encoding으로 보완)
```

**Background 처리**
```
원본 fMRI 볼륨 (96×96×96):
┌─────────────────┐
│     빈 공간      │  ← 두개골 바깥, 공기
│   ┌─────────┐   │
│   │   🧠    │   │  ← 실제 뇌 (~40-50%)
│   └─────────┘   │
│     빈 공간      │
└─────────────────┘

Grid-based: 빈 공간도 0으로 padding해서 연산
NeuroMamba: 뇌 아닌 패치는 시퀀스에서 제외
```

---

## 성능 비교 (Downstream Tasks)

### HCP Sex Classification (공통 벤치마크)

| Model | Accuracy | AUC | 비고 |
|-------|----------|-----|------|
| SwiFT | 92.9% | 98.0 | 70/15/15 split |
| NeuroSTORM | 93.3% | 97.6 | 70/15/15 split |
| **NeuroMamba** | **94.9%** | **98.9** | 80/10/10 split, SOTA |

### Brain-JEPA 추가 Task (논문에서)

| Task | Dataset | Metric | 결과 |
|------|---------|--------|------|
| Sex classification | UKB, HCP-Aging | Accuracy | SOTA (구체적 수치 논문 참조) |
| Age prediction | UKB | MAE | Linear probing으로도 좋은 성능 |
| NC/MCI classification | ADNI | Accuracy | Clinical task에서 유효 |
| Cognitive assessment | MACC | Correlation | 인지 점수 예측 가능 |

### NeuroMamba (현재 평가된 것)

| Task | Dataset | 결과 | 비고 |
|------|---------|------|------|
| Sex classification | HCP | 94.9% | SOTA |
| (다른 task 미평가) | - | - | Work-in-progress |

> **Note**: NeuroMamba는 NeurIPS 2025 제출 중이라 Sex만 평가됨. 우리 연구실에서 진행 중이므로 추가 task 평가 가능.

---

## 1. Brain-JEPA

### 핵심 구조
- **입력**: 450 ROI × T timepoints
- **Tokenization**: Conv2d(1, 768, (1,16)) → 시간축 16배 압축
- **Pre-training**: JEPA (representation prediction)
- **특징**: Brain Gradient Positioning (기능적 좌표계)

### 장점
- 계산 효율적 (토큰 수 적음: 450 × T/16)
- 해석 가능 (어떤 ROI인지 알 수 있음)
- 노이즈에 강건 (ROI 평균으로 denoising 효과)
- 코드 공개 (GitHub)

### 단점
- Fine-grained spatial 정보 손실 (voxel → ROI 평균)
- Atlas 선택에 의존 (Schaefer 400 + Tian 50)
- 시간 해상도 16배 감소 (480 TR → 30 patches)

### Seq-to-seq 변경 가능성

**현재 구조:**
```
Input (1, 450, T) → PatchEmbed → Tokens (B, 13500, 768) → Transformer → mean pool → scalar
```

**문제점:**
- Mean pooling이 모든 temporal 정보를 하나로 압축
- 13500 토큰 = 450 ROI × 30 time patches인데, 이 구조가 flatten되어 있음

**해결 방법 (쉬움):**
```python
# Tokens: (B, 13500, 768) = (B, 450*30, 768)
# Step 1: Reshape to 2D grid
tokens = tokens.view(B, 450, 30, 768)  # (B, ROI, Time, Dim)

# Step 2: Average over ROI dimension
temporal_features = tokens.mean(dim=1)  # (B, 30, 768)

# Step 3: Linear head for each time point
output = self.linear(temporal_features)  # (B, 30, output_dim)

# Step 4: (Optional) Upsample to original resolution
output = F.interpolate(output, size=T_original)  # (B, T, output_dim)
```

**왜 Perceiver IO가 필요 없는가:**
- 이미 토큰 순서가 (ROI, Time) 구조로 되어 있음
- Reshape만으로 temporal 구조 복원 가능
- 추가적인 cross-attention 메커니즘 불필요

---

## 2. SwiFT

### 핵심 구조
- **입력**: 4D fMRI volume (voxel-level, e.g., 96×96×96×T)
- **Tokenization**: 4D Swin Transformer (shifted window)
- **Pre-training**: Contrastive + Masked Image Modeling
- **특징**: Hierarchical spatial-temporal attention

### 장점
- Voxel-level 정보 완전 보존
- Spatial pattern 학습 가능
- 기존 연구실 코드 + Perceiver IO 경험 있음

### 단점
- Non-brain background도 처리해야 함 (60% 낭비)
- Window 크기 제약 → 긴 시퀀스 처리 어려움
- 메모리 intensive

### Seq-to-seq 변경 가능성

**현재 구조:**
```
Input (B, 1, D, H, W, T) → Swin4D → hierarchical features → pool → scalar
```

**문제점:**
- Swin Transformer는 hierarchical downsampling 수행
- 최종 feature map의 temporal 해상도가 크게 줄어듦
- Window attention이라 global temporal context 부족

**왜 Perceiver IO가 필요한가:**

1. **Temporal 해상도 손실 문제**
   - Swin의 hierarchical 구조로 T → T/2 → T/4... 로 줄어듦
   - 원본 temporal 해상도로 복원하려면 별도 메커니즘 필요

2. **Long-range dependency 문제**
   - Window attention은 local context만 봄
   - 전체 시퀀스의 global pattern을 잡으려면 cross-attention 필요

3. **Perceiver IO 해결책**
   ```python
   # Swin encoder output: (B, C, D', H', W', T')
   # Flatten to sequence: (B, N, C) where N = D'*H'*W'*T'

   # Perceiver IO:
   # - Latent array: (B, num_latents, latent_dim)
   # - Cross-attend: latents query encoder output
   # - Self-attend: latents attend to each other
   # - Decode: cross-attend back to desired output shape

   latents = self.latent_array  # learnable
   latents = cross_attention(latents, encoder_output)
   latents = self_attention(latents)
   output = cross_attention(query_positions, latents)  # (B, T_original, output_dim)
   ```

**Perceiver IO의 역할:**
- Encoder의 compressed representation → 원하는 temporal 해상도로 "decode"
- Latent bottleneck으로 효율적
- Flexible output length

---

## 3. NeuroMamba

### 핵심 구조
- **입력**: 4D patches (6×6×6×2) → brain-only tokens
- **Tokenization**: 4D patch embedding + NeRF positional encoding
- **Pre-training**: Autoregressive (next-token prediction)
- **특징**: Mamba2 backbone (O(n) linear complexity)

### 핵심 혁신
1. **Adaptive background removal**: non-brain 토큰 제거 → 46.5% FLOPs 감소
2. **NeRF-style positional encoding**: 피험자 간 해부학적 차이에 강건
3. **Direct sequence modeling**: 전체 4D fMRI를 하나의 긴 시퀀스로

### 장점
- Long sequence 처리 가능 (Mamba의 O(n) complexity)
- Background 제거로 효율적
- Voxel-level 정보 보존
- **연구실 내부 코드 사용 가능**

### 단점
- 대규모 pre-training 필요 (50K+ subjects)
- 11.9M 모델에서 training instability 발생
- Autoregressive라서 bidirectional context 제한

### Seq-to-seq 변경 가능성

**현재 구조:**
```
Input 4D → patches → brain-only tokens → Mamba blocks → output tokens
                                                          ↓
                                          Linear head: mean pool → scalar
                                          Mamba head: 3 Mamba blocks → final token → scalar
```

**Autoregressive의 장점:**
- **Temporal-first ordering**: t → z → y → x 순서로 serialize
- 자연스럽게 temporal structure 보존됨
- 각 시간점의 representation이 이전 context 반영

**Seq-to-seq 방법:**

```python
# 방법 1: Linear head with temporal grouping
# tokens: (B, N_brain_tokens, D)
# tokens are ordered temporally first, so group by time

tokens_per_timepoint = N_brain_tokens // T
temporal_features = tokens.view(B, T, tokens_per_timepoint, D)
temporal_features = temporal_features.mean(dim=2)  # (B, T, D)
output = self.linear(temporal_features)  # (B, T, output_dim)

# 방법 2: Mamba head (논문에서 제안)
# 3 Mamba blocks로 temporal sequence 처리
# 각 시간점에서 output 생성 가능
```

**왜 Perceiver IO가 덜 필요한가:**
- Autoregressive 구조가 이미 sequential dependency 학습
- Mamba head가 temporal aggregation 역할 수행
- 단, bidirectional context가 필요하면 Perceiver IO 고려

---

## 4. Perceiver IO vs Mamba Head 비교

### 구조적 차이

| 측면 | Perceiver IO | Mamba Head |
|------|-------------|------------|
| **메커니즘** | Cross-attention + Self-attention | State Space Model (SSM) |
| **Complexity** | O(n·m) where m=latents | O(n) linear |
| **Context** | Bidirectional (전체 봄) | Unidirectional (이전만) |
| **Memory** | Latent bottleneck으로 효율적 | Hidden state로 효율적 |
| **Output flexibility** | 임의의 query position 가능 | Sequential output |

### 언제 무엇을 써야 하나

**Perceiver IO가 적합한 경우:**
- Encoder output이 heavily downsampled 되었을 때 (SwiFT)
- Bidirectional context가 중요할 때
- Output length가 input과 다를 때
- Flexible한 query position이 필요할 때

**Mamba Head가 적합한 경우:**
- 이미 sequential structure가 보존되어 있을 때 (NeuroMamba)
- Unidirectional modeling이 충분할 때
- 효율성이 중요할 때 (O(n))
- Autoregressive prediction이 자연스러울 때

### 코드 비교

```python
# Perceiver IO
class PerceiverIOHead(nn.Module):
    def __init__(self, input_dim, output_dim, num_latents=256):
        self.latents = nn.Parameter(torch.randn(num_latents, input_dim))
        self.cross_attn = CrossAttention(input_dim)
        self.self_attn = SelfAttention(input_dim)
        self.output_cross_attn = CrossAttention(input_dim)
        self.output_proj = nn.Linear(input_dim, output_dim)

    def forward(self, encoder_output, output_positions):
        # encoder_output: (B, N, D)
        # output_positions: (B, T_out, D) - query positions
        latents = self.cross_attn(self.latents, encoder_output)
        latents = self.self_attn(latents)
        output = self.output_cross_attn(output_positions, latents)
        return self.output_proj(output)  # (B, T_out, output_dim)

# Mamba Head
class MambaHead(nn.Module):
    def __init__(self, input_dim, output_dim, num_layers=3):
        self.mamba_blocks = nn.ModuleList([
            Mamba2Block(input_dim) for _ in range(num_layers)
        ])
        self.output_proj = nn.Linear(input_dim, output_dim)

    def forward(self, encoder_output):
        # encoder_output: (B, N, D) - temporally ordered
        x = encoder_output
        for block in self.mamba_blocks:
            x = block(x)
        return self.output_proj(x)  # (B, N, output_dim)
```

---

## 5. Baseline Models

Foundation model과의 비교를 위해 전통적인 baseline이 필수. 이들이 간단하지만 강력한 경우가 많음.

### Ridge Regression

**왜 필요한가:**
- Linear baseline으로 "foundation model이 정말 필요한가?" 검증
- 놀랍게도 많은 fMRI task에서 Ridge가 잘 작동함
- Interpretable (weight = feature importance)

**구현:**
```python
from sklearn.linear_model import RidgeCV

# Scalar task
X = fmri_data.reshape(n_subjects, -1)  # flatten
y = labels
model = RidgeCV(alphas=[0.1, 1, 10, 100])
model.fit(X_train, y_train)

# Timeseries task (TR별로)
# X: (n_subjects, n_voxels) per TR
# y: (n_subjects,) per TR
# 각 TR에 대해 Ridge 학습하거나, 전체를 한번에
```

**장점:**
- 빠름, 해석 가능
- Regularization으로 overfitting 방지
- Cross-validation으로 alpha 자동 선택

**단점:**
- Non-linear pattern 못 잡음
- Temporal dependency 무시 (TR별 독립 예측)

### Support Vector Machine (SVM)

**왜 필요한가:**
- Non-linear kernel로 Ridge보다 flexible
- 특히 classification task에서 강력
- fMRI 분야에서 오랫동안 standard baseline

**구현:**
```python
from sklearn.svm import SVC, SVR
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

# Classification
clf = Pipeline([
    ('scaler', StandardScaler()),
    ('svm', SVC(kernel='rbf', C=1.0))
])

# Regression
reg = Pipeline([
    ('scaler', StandardScaler()),
    ('svr', SVR(kernel='rbf', C=1.0))
])
```

**장점:**
- RBF kernel로 non-linear decision boundary
- Max-margin으로 generalization 좋음
- Sparse solution (support vectors만 사용)

**단점:**
- Large-scale data에서 느림 (O(n²) ~ O(n³))
- Hyperparameter tuning 필요 (C, gamma)
- Temporal structure 무시

### PCA + Classifier

**왜 필요한가:**
- Dimensionality reduction으로 noise 제거
- Voxel 수 >> sample 수 문제 해결
- Foundation model의 "learned representation"과 비교

**구현:**
```python
from sklearn.decomposition import PCA

# PCA로 차원 축소 후 classifier
pca = PCA(n_components=100)
X_reduced = pca.fit_transform(X_train)

# 이후 Ridge, SVM 등 적용
```

### LSTM (Sequence Baseline)

**왜 필요한가:**
- Temporal dependency modeling
- Foundation model의 temporal modeling과 비교
- RNN 계열 baseline

**구현:**
```python
import torch.nn as nn

class LSTMBaseline(nn.Module):
    def __init__(self, input_dim, hidden_dim, output_dim):
        super().__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, batch_first=True)
        self.fc = nn.Linear(hidden_dim, output_dim)

    def forward(self, x):
        # x: (B, T, input_dim)
        lstm_out, _ = self.lstm(x)
        # Scalar: last hidden state
        # Timeseries: all hidden states
        return self.fc(lstm_out)  # (B, T, output_dim)
```

**장점:**
- Temporal dependency 학습
- Variable length input 처리 가능
- 간단한 구조

**단점:**
- Long-range dependency 어려움
- Sequential 처리라 느림
- Vanishing gradient 문제

### Baseline 비교 요약

| Model | Complexity | Temporal | Nonlinear | Speed |
|-------|------------|----------|-----------|-------|
| Ridge | Linear | No | No | Fast |
| SVM | Kernel | No | Yes | Slow |
| PCA+Ridge | Linear | No | No | Fast |
| LSTM | RNN | Yes | Yes | Medium |

### 예상 결과

| Task | Ridge | SVM | LSTM | Foundation |
|------|-------|-----|------|------------|
| Sex (Scalar) | Good | Good | - | Better |
| Age (Scalar) | Good | Good | - | Better |
| Surprisal (Timeseries) | Poor | Poor | Medium | Best? |
| Emotion (Timeseries) | Poor | Poor | Medium | Best? |

> **핵심 가설**: Scalar task에서는 baseline이 foundation model과 비슷할 수 있음. Timeseries task에서 foundation model의 진가가 드러날 것.

---

## NBB의 의의: 왜 이 연구가 필요한가?

### 현재 문제: Brain Foundation Model 연구의 혼란

```
Brain-JEPA: "우리가 SOTA" (UKB, HCP-Aging)
SwiFT: "우리가 SOTA" (HCP, 70/15/15 split)
NeuroMamba: "우리가 SOTA" (HCP, 80/10/10 split)

→ 입력도 다르고, split도 다르고, task도 다름
→ 누가 진짜 좋은지 알 수 없음
→ 연구자가 "내 연구에 뭘 써야 하지?" 판단 불가
```

### NLP/CV에서 벤치마크의 역할

| 분야 | 벤치마크 | 역할 | 결과 |
|------|----------|------|------|
| NLP | GLUE/SuperGLUE | "LLM이 언어를 이해하는가?" | BERT → GPT paradigm shift |
| CV | ImageNet, COCO | "CNN이 시각을 이해하는가?" | AlexNet → ResNet → ViT |
| **Brain** | **없음** ← 여기가 문제 | - | - |

**NBB = Brain Foundation Model의 GLUE/ImageNet**

---

### NBB가 답하는 질문들 (4 Levels)

#### Level 1: Engineering (What works?)
1. 동일 조건에서 어떤 모델이 어떤 task에서 좋은가?
2. Foundation model이 baseline (Ridge, LSTM)보다 얼마나 좋은가?
3. Pre-training이 정말 도움이 되는가?

#### Level 2: Architecture (Why does it work?)
4. **Spatial (SwiFT) vs Temporal (NeuroMamba)**: 언제 어느 게 유리한가?
5. **ROI (Brain-JEPA) vs Voxel**: Task complexity에 따른 적합성
6. **Hierarchical vs Flat sequence**: 각각의 장단점

#### Level 3: Neuroscience (What does it tell us about the brain?)
7. 모델 성능이 **뇌의 정보 처리 방식**에 대해 뭘 말해주는가?
8. Spatial vs Temporal 중요성이 task에 따라 어떻게 다른가?
9. 고차 인지(narrative, emotion)에서 어떤 neural representation이 중요한가?

#### Level 4: Practical (How to use it?)
10. 내 연구에 어떤 모델을 써야 하는가?
11. 어떤 task에서 foundation model이 필수인가, baseline으로 충분한가?
12. Computational cost vs performance trade-off

---

### 왜 "Naturalistic" fMRI인가?

| 패러다임 | 특징 | 측정하는 것 | 한계 |
|----------|------|------------|------|
| Resting-state | 자극 없음 | 개인차 (trait) | 시간 역학 없음 |
| Task-based | 단순 자극 (버튼 누르기) | 특정 인지 기능 | 인위적, 비생태적 |
| **Naturalistic** | 영화, 음악, 이야기 | **연속적 인지 처리** | - |

**Naturalistic의 강점**:
1. **생태학적 타당도**: 실제 생활과 유사
2. **Temporal dynamics**: 시간에 따른 뇌 변화 추적 가능
3. **복잡한 인지**: 시각 + 청각 + 감정 + 서사 이해 + 예측 동시에

→ Foundation model이 **고차원적 인지 능력**을 포착하는지 평가 가능

---

### 심리과학 × 신경과학 × AI 융합

**단순 "AI 모델을 뇌에 적용"이 아님**

```
양방향 가치:

AI → 신경과학:
├── 더 좋은 decoding 도구 제공
├── 복잡한 인지 과정 모델링
└── 대규모 데이터 분석 가능

신경과학 → AI:
├── 뇌에서 영감받은 architecture 설계
├── "어떤 구조가 인지에 효과적인가?"
└── Biological plausibility 검증
```

**Task Taxonomy가 심리학적 구조 반영**:
```
Demographic → Perceptual → Semantic → Affective → Narrative
   (trait)      (low)        (mid)      (high)     (highest)
```
= 심리학의 **인지 처리 수준**

---

### NBB의 핵심 메시지

> **Engineering paper가 아닌 Neuroscience paper**
>
> "어떤 모델이 좋다"를 넘어서
> "왜 그런가" + "뇌에 대해 뭘 알려주는가"까지

> **Brain Foundation Model의 GLUE/ImageNet이 되어,**
> **공정한 비교 + 연구 방향 제시 + 신경과학적 통찰을 제공한다**

---

## References

- Brain-JEPA: NeurIPS 2024 Spotlight, GitHub 공개
- SwiFT: arXiv 2023, 연구실 코드
- NeuroMamba: NeurIPS 2025 submitted, 연구실 코드

---

#nbb #foundation-model #baseline #comparison #면담자료
