# Brain-JEPA 코드 분석: Seq-to-Seq 수정 가이드

> 작성일: 2025-12-19
> 목적: Brain-JEPA를 NBB의 timeseries task에 적용하기 위한 코드 분석

---

## 1. 전체 구조 한눈에 보기

```
┌─────────────────────────────────────────────────────────────┐
│                        Brain-JEPA                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Input: (B, 1, 450, T)                                      │
│         (배치, 채널, ROI, 시간)                              │
│                    │                                        │
│                    ▼                                        │
│  ┌─────────────────────────────────┐                       │
│  │         PatchEmbed              │                       │
│  │   Conv2d(1, 768, (1,16))        │                       │
│  │   시간 축만 16개씩 묶음           │                       │
│  └─────────────────────────────────┘                       │
│                    │                                        │
│                    ▼                                        │
│  Tokens: (B, 450×30, 768)                                   │
│          = (B, 13500, 768)                                  │
│                    │                                        │
│                    ▼                                        │
│  ┌─────────────────────────────────┐                       │
│  │   Brain Gradient Positioning    │                       │
│  │   + Positional Encoding         │                       │
│  └─────────────────────────────────┘                       │
│                    │                                        │
│                    ▼                                        │
│  ┌─────────────────────────────────┐                       │
│  │     Transformer Encoder         │                       │
│  │     (Self-attention × N)        │                       │
│  │        *** Pretrained ***       │                       │
│  └─────────────────────────────────┘                       │
│                    │                                        │
│                    ▼                                        │
│  Features: (B, 13500, 768)                                  │
│                    │                                        │
│         ┌─────────┴─────────┐                              │
│         ▼                   ▼                              │
│  ┌─────────────┐     ┌─────────────┐                       │
│  │ 현재: Scalar │     │ 목표: Seq   │                       │
│  │   Pooling   │     │  to Seq     │                       │
│  └─────────────┘     └─────────────┘                       │
│         │                   │                              │
│         ▼                   ▼                              │
│  (B, num_classes)    (B, T, output_dim)                    │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. 데이터 흐름 상세 설명

### Step 1: 원본 데이터 (Dataset)

```python
# ukbiobank_scale.py에서
return {'fmri': tensor}  # shape: (1, 450, T)
```

| 차원 | 의미 | 예시 값 |
|------|------|---------|
| 1 | 채널 (이미지의 RGB처럼) | 항상 1 |
| 450 | ROI 수 (뇌 영역) | Schaefer 400 + Tian 50 |
| T | 시간 포인트 | 490 또는 160 (downsampled) |

**비유**:
- 일반 이미지: (3, 224, 224) = (RGB색상, 세로, 가로)
- fMRI: (1, 450, T) = (채널, 뇌영역, 시간)

---

### Step 2: PatchEmbed (토큰화)

```python
Conv2d(in_chans=1, embed_dim=768, kernel_size=(1, 16), stride=(1, 16))
```

**이게 무슨 뜻이냐면:**

```
kernel_size = (1, 16)
    - 높이 방향(ROI): 1칸씩 봄 → ROI는 섞지 않음
    - 너비 방향(시간): 16칸씩 봄 → 16개 시간포인트를 하나로 묶음

stride = (1, 16)
    - 높이 방향: 1칸씩 이동 → 모든 ROI 처리
    - 너비 방향: 16칸씩 이동 → 겹치지 않게 패치 생성
```

**적용 예시:**

```
Input: (B, 1, 450, 480)

Conv2d 적용 후:
- ROI 방향: 450개 그대로
- 시간 방향: 480 ÷ 16 = 30개 패치

Output: (B, 768, 450, 30)
```

**Flatten + Transpose:**

```
(B, 768, 450, 30)
    → flatten(2): (B, 768, 13500)  # 450×30 = 13500
    → transpose: (B, 13500, 768)   # 토큰 형태로
```

---

### Step 3: 토큰의 의미

13500개 토큰이 생겼는데, 각 토큰은 뭘 의미하나?

```
토큰 배열 순서:
┌─────────────────────────────────────────────────────┐
│ ROI 1:  [t1-16] [t17-32] [t33-48] ... [t465-480]   │  ← 30개 토큰
│ ROI 2:  [t1-16] [t17-32] [t33-48] ... [t465-480]   │  ← 30개 토큰
│ ...                                                 │
│ ROI 450: [t1-16] [t17-32] [t33-48] ... [t465-480]  │  ← 30개 토큰
└─────────────────────────────────────────────────────┘
                                          총 450 × 30 = 13500개 토큰
```

**각 토큰 = 하나의 ROI에서 16개 시간포인트를 768차원으로 압축한 것**

---

### Step 4: Transformer Encoder

```
Tokens: (B, 13500, 768)
            │
            ▼
    ┌───────────────────┐
    │  Self-Attention   │ ← 모든 토큰이 서로를 봄
    │  + Feed Forward   │
    │  × N layers       │
    └───────────────────┘
            │
            ▼
Features: (B, 13500, 768)
```

**중요**:
- 토큰 수는 변하지 않음 (13500 → 13500)
- 각 토큰이 다른 토큰들의 정보를 흡수
- Pretrained 가중치 사용 (학습된 지식 활용)

---

### Step 5: 현재 Head (Scalar 출력)

```python
# 현재 구현
class ScalarHead:
    def forward(self, x):
        # x: (B, 13500, 768)

        # 방법 1: 전체 평균
        x = x.mean(dim=1)  # (B, 768)

        # 방법 2: CLS 토큰만
        # x = x[:, 0]  # (B, 768)

        x = self.linear(x)  # (B, num_classes)
        return x
```

**문제**: 13500개 토큰 → 1개 벡터로 압축 → 시간 정보 사라짐!

---

## 3. Seq-to-Seq으로 수정하기

### 핵심 아이디어

```
현재:  13500 토큰 → 평균 → 1개 벡터 → scalar
목표:  13500 토큰 → 재배열 → 30개 시간대 → 30개 예측값
```

### 토큰 재배열 이해하기

```
현재 토큰 순서 (flatten된 상태):
[ROI1_t1, ROI1_t2, ..., ROI1_t30, ROI2_t1, ROI2_t2, ..., ROI450_t30]
 ↑_____________________________↑
         ROI 1의 30개 패치

재배열 후 (2D 격자):
         시간 →
         t1    t2    t3   ...  t30
ROI ↓
 1      ●     ●     ●    ...   ●
 2      ●     ●     ●    ...   ●
 3      ●     ●     ●    ...   ●
...
450     ●     ●     ●    ...   ●
```

### 구현 코드

```python
class SeqToSeqHead(nn.Module):
    """
    Transformer 출력을 시간별 예측으로 변환
    """
    def __init__(self, embed_dim=768, output_dim=1, n_roi=450):
        super().__init__()
        self.n_roi = n_roi
        self.linear = nn.Linear(embed_dim, output_dim)

    def forward(self, x, n_time_patches=30, T_original=None):
        """
        Args:
            x: (B, n_roi × n_time_patches, embed_dim)
               예: (B, 13500, 768)
            n_time_patches: 시간 패치 수 (예: 30)
            T_original: 원본 시간 해상도 (예: 480), None이면 upsample 안 함

        Returns:
            (B, n_time_patches, output_dim) 또는
            (B, T_original, output_dim) if upsampling
        """
        B = x.shape[0]
        embed_dim = x.shape[-1]

        # Step 1: 재배열 - flat → (ROI, time)
        # (B, 13500, 768) → (B, 450, 30, 768)
        x = x.view(B, self.n_roi, n_time_patches, embed_dim)

        # Step 2: 각 시간대별로 ROI 평균
        # (B, 450, 30, 768) → (B, 30, 768)
        x = x.mean(dim=1)  # ROI 차원 평균

        # Step 3: 각 시간대별로 예측
        # (B, 30, 768) → (B, 30, output_dim)
        x = self.linear(x)

        # Step 4: (선택) 원본 해상도로 복원
        if T_original is not None:
            # (B, 30, 1) → (B, 1, 30) → interpolate → (B, 1, 480) → (B, 480, 1)
            x = x.permute(0, 2, 1)  # (B, output_dim, 30)
            x = F.interpolate(x, size=T_original, mode='linear', align_corners=False)
            x = x.permute(0, 2, 1)  # (B, 480, output_dim)

        return x
```

---

## 4. 전체 흐름 (수정 후)

```
Input: (B, 1, 450, 480)
    │
    ▼ PatchEmbed
Tokens: (B, 13500, 768)
    │
    ▼ Transformer Encoder [Pretrained - 건드리지 않음]
Features: (B, 13500, 768)
    │
    ▼ view(B, 450, 30, 768)  [재배열]
Grid: (B, 450, 30, 768)
    │   ↑ROI  ↑시간
    │
    ▼ mean(dim=1)  [ROI 평균]
Temporal: (B, 30, 768)
    │
    ▼ Linear  [예측]
Output: (B, 30, 1)
    │
    ▼ interpolate (선택)
Final: (B, 480, 1)
```

---

## 5. 해상도 손실 문제

### 문제
- 원본: 480 시간포인트
- 패치 후: 30 시간패치
- **16배 해상도 감소**

### 해결 옵션

| 옵션 | 방법 | 장점 | 단점 |
|------|------|------|------|
| A | 그냥 30개 쓰기 | 간단 | 세밀한 패턴 못 잡음 |
| B | Interpolation | 원본 해상도 복원 | 인위적 보간 |
| C | Patch size 줄이기 | 해상도 유지 | 메모리 폭발 |
| D | Temporal decoder 추가 | 유연함 | 구현 복잡 |

### 권장: 옵션 A로 시작, 필요시 B 적용

```python
# Task에 따라 결정
if task == 'coarse_emotion':  # 대략적인 감정 흐름
    return x  # (B, 30, 1) 그대로 사용

elif task == 'fine_surprisal':  # 세밀한 surprisal
    return F.interpolate(...)  # 원본 해상도로
```

---

## 6. 시니어 연구자의 체크리스트

### 구현 전 확인

- [ ] Pretrained weights 잘 로드되는지
- [ ] 토큰 순서가 정말 [ROI1_t1, ROI1_t2, ...] 인지 (코드로 검증)
- [ ] n_time_patches 계산이 맞는지 (T // patch_size)

### 구현 후 확인

- [ ] Output shape이 예상대로인지
- [ ] Gradient가 잘 흐르는지 (학습 가능한지)
- [ ] Pretrained encoder가 freeze 되어있는지 (의도한 대로)

### 실험 시 확인

- [ ] 30개 시간패치로 충분한지 (task dependent)
- [ ] ROI 평균이 최선인지 (attention pooling 등 시도)
- [ ] Interpolation artifact 없는지

---

## 7. 다음 단계

1. **코드 구현**: SeqToSeqHead 클래스 작성
2. **Smoke test**: 더미 데이터로 shape 확인
3. **통합 테스트**: Pretrained encoder + 새 head
4. **실험**: Narratives 데이터로 surprisal prediction

---

#nbb #brain-jepa #code-analysis #seq-to-seq
