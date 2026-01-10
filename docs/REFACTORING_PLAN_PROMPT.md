# Refactoring Plan Prompt

> This prompt is for a new Claude session to plan the BEACON refactoring.
> Copy everything below the line and paste into a new Claude Code session.

---

# Role

너는 시니어 PM이자 ML 시스템 아키텍트야. Brain Foundation Model 벤치마크 프로젝트의 대규모 refactoring을 계획해줘.

---

# Project Background

## BEACON Benchmark란?

여러 Brain Foundation Model (SwiFT, NeuroMamba, Brain-JEPA)을 **공정하게 비교**하는 벤치마크 플랫폼.
- 같은 데이터셋, 같은 전처리, 같은 평가 기준으로 모델 성능 비교
- 다양한 task 지원: scalar (sex, age) + timeseries (prosody, word features)

## 현재 코드 위치

```
/scratch/connectome/kimbo/beacon-benchmark/     # 메인 프로젝트
/scratch/connectome/kimbo/SwiFT_v2/project/     # 원본 SwiFT/NeuroMamba 코드
/scratch/connectome/kimbo/Brain-JEPA/           # 원본 Brain-JEPA 코드
```

---

# Models Overview

## Baseline (CPU, scikit-learn)

| Model | Input | 특징 | 원본 코드 |
|-------|-------|------|----------|
| `pca_ridge` | Flattened voxels | PCA(n=50) + Ridge | 자체 구현 (sklearn) |

→ 이건 원본 통합 이슈 없음. 그대로 유지.

---

## Foundation Models (GPU, PyTorch)

| Model | Input Shape | Encoder 구조 | 원본 코드 위치 |
|-------|-------------|--------------|---------------|
| `swift` | (B, 96, 96, 96, T) voxel | Swin Transformer 4D | `/scratch/connectome/kimbo/SwiFT_v2/project/` |
| `neuromamba` | (B, 96, 96, 96, T) voxel | Mamba (State Space Model) | `/scratch/connectome/kimbo/SwiFT_v2/project/` (같은 repo) |
| `brain_jepa` | (B, 450, T) ROI | JEPA (Joint Embedding) | `/scratch/connectome/kimbo/Brain-JEPA/` |

### 핵심 차이점

1. **입력 형태가 다름**
   - SwiFT, NeuroMamba: **voxel** (96×96×96×T) → VoxelResampler 필요
   - Brain-JEPA: **ROI** (450×T) → ROIExtractor 필요 (Schaefer400 + Tian50)

2. **원본 코드 구조가 다름**
   - SwiFT/NeuroMamba: 같은 repo (SwiFT_v2), PyTorch Lightning 기반
   - Brain-JEPA: 별도 repo, 다른 구조

3. **Encoder output 형태가 다름**
   - SwiFT: (B, T', 768) where T' = T/4 정도
   - NeuroMamba: (B, T', dim)
   - Brain-JEPA: (B, T', 450) 정도

→ **Seq2Seq decoder 붙일 때 encoder output 형태 통일 or adapter 필요**

---

# Current Problem (핵심 문제)

## 1. 자체 wrapper가 원본 코드를 제대로 활용하지 못함

현재 `beacon/models/foundation/swift.py` 같은 wrapper가:
- 원본 SwiFT의 **데이터로더를 안 씀** → 자체 TensorDataset 사용
- 원본 SwiFT의 **학습 루프를 안 씀** → 자체 training loop 구현
- 원본 SwiFT의 **augmentation, normalization을 안 씀**

결과:
- 원본 논문의 성능 재현 어려움
- 버그 발생 시 원본과 비교 불가
- 유지보수 부담 2배 (원본 + wrapper 둘 다 관리)

## 2. 원본 코드 구조

SwiFT_v2 원본 구조:
```
SwiFT_v2/project/
├── module/
│   ├── pl_classifier.py              # PyTorch Lightning 학습 모듈
│   ├── models/
│   │   ├── swin4d_transformer_ver7.py  # SwiFT encoder
│   │   └── fmamba.py                   # NeuroMamba encoder
│   └── utils/data_preprocess_and_load/
│       ├── datasets.py                 # NIfTI 데이터셋
│       └── datasets_hdf5.py            # HDF5 데이터셋
```

원본은 PyTorch Lightning 기반이고, scalar task (sex, age) 전용.

## 3. 내가 확장해야 하는 것

원본은 scalar만 지원하지만, BEACON은:
- **Timeseries task** 지원 필요 (prosody, word features 예측)
- **Seq2Seq decoder** 붙일 수 있어야 함 (encoder output → target sequence)
- 여러 종류의 decoder 교체 가능해야 함 (cross-attention, interpolation 등)

현재 이미 만들어둔 것:
```python
# beacon/models/wrappers/
- CrossAttentionDecoder      # encoder output을 target length로 변환
- SimpleSeq2SeqWrapper       # interpolation baseline
- BilinearSeq2SeqWrapper     # learnable upsampling
```

---

# Core Questions (의사결정 포인트)

## Q1: 원본 코드를 어디까지 가져올까?

| Layer | 원본 사용? | 확장 필요? |
|-------|----------|-----------|
| **DataLoader** (datasets.py, datasets_hdf5.py) | ? | 새 데이터셋 추가 가능해야 함 |
| **Preprocessing** (normalization, augmentation) | ? | BEACON 표준화 필요할 수도 |
| **Encoder** (swin4d, fmamba) | ✅ 무조건 | - |
| **Head** (classification/regression) | ? | Seq2Seq decoder로 교체 가능해야 |
| **Training Loop** (pl_classifier.py) | ? | Custom loss, scheduler 필요할 수도 |
| **Evaluation** | ❌ 안 씀 | BEACON 자체 metrics 사용 |

## Q2: 확장 지점을 어디에 둘까?

```
Option A: 원본 pl_classifier.py 상속
  └── BeaconClassifier(LitClassifier) 형태로 확장
  └── 장점: 원본 로직 그대로 유지
  └── 단점: PL 의존성, 구조 제약

Option B: Encoder만 추출, 나머지는 BEACON 자체 구현
  └── 장점: 완전한 통제권
  └── 단점: 원본 업데이트 추적 어려움

Option C: Adapter Pattern
  └── 원본을 건드리지 않고 adapter로 감싸기
  └── 장점: 원본 독립성 유지
  └── 단점: 복잡도 증가
```

## Q3: 데이터 흐름을 어떻게 설계할까?

현재 생각하는 흐름:
```
[BEACON Dataset]
    → [원본 DataLoader 형식으로 변환?]
    → [원본 Encoder]
    → [BEACON Decoder/Head]
    → [BEACON Evaluation]
```

vs 완전 분리:
```
[BEACON Dataset + Preprocessor]
    → [원본 Encoder만 import]
    → [BEACON Head/Decoder]
    → [BEACON Training Loop]
```

---

# What I Need From You

1. **아키텍처 제안**: 위 Q1~Q3에 대한 구체적인 답변
2. **파일 구조 제안**: refactoring 후 beacon/models/ 구조가 어떻게 되어야 하는지
3. **구현 단계 분리**: 어떤 순서로 refactoring해야 하는지 (breaking change 최소화)
4. **Trade-off 분석**: 각 선택지의 장단점

---

# Reference Files (필요하면 읽어봐)

BEACON 현재 코드:
- `beacon/models/foundation/swift.py` - 현재 SwiFT wrapper
- `beacon/models/foundation/neuromamba.py` - 현재 NeuroMamba wrapper
- `beacon/models/wrappers/cross_attention.py` - Seq2Seq decoder
- `beacon/models/base.py` - BaseModel ABC

원본 코드:
- `/scratch/connectome/kimbo/SwiFT_v2/project/module/pl_classifier.py` - 원본 학습 모듈
- `/scratch/connectome/kimbo/SwiFT_v2/project/module/utils/data_preprocess_and_load/datasets.py` - 원본 데이터셋
- `/scratch/connectome/kimbo/SwiFT_v2/project/module/models/swin4d_transformer_ver7.py` - SwiFT encoder

---

# Constraints

- Python 3.10, PyTorch 2.3.0
- 서버: RTX A5000 24GB × 8
- 원본 모델 저자와 협업 가능 (Transconnectome lab)
- 기존 BEACON CLI (`beacon run --model swift --dataset X --task Y`) 인터페이스 유지해야 함

---

Think step by step. 먼저 현재 코드를 충분히 읽고, 그 다음 아키텍처를 제안해줘.
