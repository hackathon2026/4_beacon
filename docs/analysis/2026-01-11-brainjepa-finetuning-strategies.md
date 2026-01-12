# Brain-JEPA Fine-tuning 전략 비교: Sex Classification에서 FT vs LP-FT

**날짜**: 2026-01-11
**작성자**: 김보겸
**상태**: 실험 분석 리포트

---

## 요약

이 리포트는 fMRI 자기지도 학습 기반 foundation model인 Brain-JEPA의 fine-tuning 전략 효과를 분석한다. 이진 성별 분류 태스크에서 4가지 방법을 비교: PCA Ridge 베이스라인, 랜덤 초기화(Scratch), 표준 Fine-tuning(FT), Linear Probe then Fine-tune(LP-FT). 컴퓨터 비전 분야의 연구 결과(Kumar et al., 2022)와 달리, **LP-FT가 직접 FT보다 낮은 성능**을 보였다.

---

## 목차

1. [결과 요약](#1-결과-요약)
   - [성능 테이블](#11-성능-테이블)
   - [Overfitting 분석](#12-overfitting-분석)
   - [클래스 분포](#13-클래스-분포)
2. [실험 설정](#2-실험-설정)
3. [Fine-tuning 전략](#3-fine-tuning-전략)
4. [구현 세부사항](#4-구현-세부사항)
5. [결과 분석](#5-결과-분석)
6. [해석 및 시사점](#6-해석-및-시사점)
7. [결론](#7-결론)
8. [참고문헌](#참고문헌)
9. [부록: 원본 결과](#부록-원본-결과)

---

## 1. 결과 요약

### 1.1 성능 테이블

| 전략 | Train | CV (5-fold) | Test | 시간 | 파라미터 |
|------|-------|-------------|------|------|----------|
| **PCA Ridge** | 1.00 | 0.68 ± 0.08 | 0.58 | 48초 | ~50 |
| **Scratch** | 0.60* | - | 0.50 | 612초 | 86.8M |
| **FT** | ~1.00 | - | **0.67** | 1500초 | 86.8M |
| **LP-FT** | ~1.00 | - | 0.54 | 1073초 | 3K → 86.8M |

*모든 값은 Balanced Accuracy. "Train"은 최종 학습 성능.*
*\*Scratch는 majority class(Male)만 예측하도록 수렴, epoch 21에서 early stop.*

**핵심 결과**: FT > PCA Ridge > LP-FT > Scratch

#### FT Confusion Matrix (Test Set, N=90)

```
                    Predicted
                    Female(0)  Male(1)
Actual Female(0)       18        18      | 36
Actual Male(1)          9        45      | 54
```

| 메트릭 | 값 | 설명 |
|--------|-----|------|
| Recall (Female) | 50.0% | 36명 중 18명 정답 |
| Recall (Male) | 83.3% | 54명 중 45명 정답 |
| Precision (Female) | 66.7% | Female 예측 27개 중 18개 정답 |
| Precision (Male) | 71.4% | Male 예측 63개 중 45개 정답 |

*FT는 Male을 잘 맞추지만 (83%), Female은 절반만 맞춤 (50%).*

#### Brain-JEPA 논문과의 비교 (참고용)

| 설정 | Dataset | Metric | 성능 |
|------|---------|--------|------|
| **논문 (In-distribution)** | HCP-Aging | Accuracy | 81.5% |
| **우리 (OOD)** | LePetitPrince | Accuracy | 70.0% |
| | | Balanced Acc | 66.7% |

**실험 조건의 차이:**
- **논문**: UKB + HCP-Aging으로 pretrain → **HCP-Aging**에서 sex classification (동일 데이터셋)
- **우리**: UKB + HCP-Aging으로 pretrain → **LePetitPrince**에서 sex classification (다른 데이터셋)

**해석 (보류):**
- 우리 실험은 resting-state → naturalistic fMRI로의 domain shift가 있는 OOD 세팅
- In-dist 81% → OOD 70%로 약 11%p 하락은 domain shift를 고려하면 예상 범위 내일 수 있음
- 단, 직접 비교는 어려움: 데이터셋 크기, 피험자 특성, metric 차이 등 교란 요인 존재
- **추가 실험 없이 성능의 "좋고 나쁨"을 판단하기 어려움**

*참고: HCP에서 sex classification은 일반적으로 85-92% accuracy 달성 ([Cerebral Cortex, 2020](https://academic.oup.com/cercor/article/30/2/824/5524764)). 단, 이는 in-distribution 세팅.*

### 1.2 Overfitting 분석

| 전략 | Train → Test 차이 | 해석 |
|------|-------------------|------|
| PCA Ridge | 1.00 → 0.58 | 심한 overfitting, 하지만 chance보다는 일반화됨 |
| Scratch | 0.60 → 0.50 | 학습 실패; majority class만 예측 |
| FT | ~1.00 → 0.67 | Overfitting이지만 가장 좋은 일반화 |
| LP-FT | ~1.00 → 0.54 | Overfitting, 일반화 성능 낮음 |

### 1.3 클래스 분포

| Split | Female (0) | Male (1) | 전체 |
|-------|-----------|----------|------|
| Train | 135 (38%) | 216 (62%) | 351 |
| Test | 36 (40%) | 54 (60%) | 90 |
| **전체** | **171 (39%)** | **270 (61%)** | **441** |

**메트릭 참고:**
- **Balanced Accuracy** = 클래스별 recall 평균 → chance level = 0.50
- **Accuracy**에서 majority class(Male)만 예측하면 = 0.60 (이건 "chance"가 아님)

---

## 2. 실험 설정

### 2.1 모델: Brain-JEPA

- **아키텍처**: Vision Transformer (ViT-Base)
  - 12 transformer blocks
  - Hidden dim: 768
  - 전체 파라미터: ~86M
- **사전학습**: Joint-Embedding Predictive Architecture (JEPA)
  - 데이터셋: UK Biobank + HCP-Aging (휴지기 fMRI)
  - Epochs: 300
  - 체크포인트: `jepa-ep300.pth.tar`
- **입력**: ROI 시계열 (450 ROIs × T timepoints)
  - Schaefer 400 피질 + Tian 50 피질하 parcellation

### 2.2 데이터셋: LePetitPrince-EN

- **유형**: 자연적 fMRI (오디오북 청취)
- **피험자**: 49명
- **샘플**: 441개 (피험자 × run 조합, expand_runs=True)
- **자극**: "어린 왕자" 영어 오디오북 (~90분)
- **출처**: OpenNeuro ds003643

### 2.3 태스크: 이진 성별 분류

- **입력**: ROI 시계열의 시간 평균 (450차원 벡터)
- **출력**: 이진 레이블 (Female=0, Male=1)
- **메트릭**: Balanced Accuracy (주), Accuracy (부)
- **Split**: 피험자 단위 80/20 train/test (39명 train, 10명 test)

---

## 3. Fine-tuning 전략

### 3.1 PCA Ridge (베이스라인)

딥러닝 없는 전통적 머신러닝 베이스라인.

```
fMRI → 시간 평균 → Flatten → PCA (50 components) → Ridge → 예측
```

- **목적**: 비신경망 베이스라인 비교
- **설정**: n_components=50, 하이퍼파라미터 선택을 위한 5-fold CV
- **왜 48초?**: 피험자 단위 분할 (39명 train, 10명 test). sklearn 최적화 구현으로 351 샘플 × 450 features에서 PCA + Ridge는 빠름.

### 3.2 Scratch (랜덤 초기화)

사전학습 없이 랜덤 가중치로 전체 모델 학습.

```
Encoder (랜덤) → Head → Cross-Entropy Loss
     ↑                         |
     └─── Backprop ────────────┘
```

- **목적**: 하한선; 아키텍처 자체만으로 가치가 있는지 테스트
- **설정**: 50 epochs, LR=1e-3, batch_size=4, early stopping (patience=15)

### 3.3 FT (표준 Fine-tuning)

사전학습된 가중치로 encoder 초기화 후 모든 파라미터 공동 학습.

```
Encoder (사전학습) → Head → Cross-Entropy Loss
     ↑                            |
     └─── Backprop (전체) ────────┘
```

- **목적**: 사전학습된 표현을 활용하여 완전 적응
- **설정**: 50 epochs, LR=1e-4, batch_size=4

### 3.4 LP-FT (Linear Probe then Fine-tune)

Kumar et al. (2022)의 2단계 학습:

**Stage 1 - Linear Probing (LP)**:
```
Encoder (사전학습, 고정) → Head → Loss
                           ↑        |
                           └── Backprop (head만)
```

**Stage 2 - Fine-tuning (FT)**:
```
Encoder (사전학습, 해제) → Head → Loss
     ↑                              |
     └─── Backprop (전체) ──────────┘
```

- **목적**: 먼저 좋은 head를 학습하여 "feature distortion" 방지
- **이론적 근거**: Kumar et al. (2022)는 OOD transfer에서 직접 FT가 유용한 사전학습 특징을 왜곡할 수 있음을 보여줌. LP-FT는 먼저 고정된 특징에 맞춰 head를 학습하여 이를 보존.
- **설정**:
  - Stage 1: 20 epochs, LR=1e-3, 학습 파라미터=3,074 (head + BatchNorm)
  - Stage 2: 30 epochs, LR=1e-4 (Stage 1의 1/10), 전체 86.8M params

---

## 4. 구현 세부사항

### 4.1 LP-FT 구현

```python
def train_lpft(model, X_train, y_train, task, settings, device):
    """2단계 LP-FT 학습 (Kumar et al. 2022)."""

    # Encoder와 head 구성
    encoder = model._encoder  # 사전학습된 ViT
    head = nn.Sequential(
        nn.BatchNorm1d(768),  # LP 안정성을 위해 추가
        nn.Linear(768, num_classes)
    )

    # === Stage 1: Linear Probing ===
    for param in encoder.parameters():
        param.requires_grad = False  # Encoder 고정

    optimizer = AdamW(head.parameters(), lr=1e-3)
    for epoch in range(20):
        with torch.cuda.amp.autocast():  # FlashAttention용 mixed precision
            features = encoder(X_batch)
            loss = criterion(head(features), y_batch)
        loss.backward()
        optimizer.step()

    # === Stage 2: Fine-tuning ===
    for param in encoder.parameters():
        param.requires_grad = True  # Encoder 해제

    optimizer = AdamW(
        list(encoder.parameters()) + list(head.parameters()),
        lr=1e-4  # Stage 1 LR의 1/10
    )
    for epoch in range(30):
        # 전체 params로 동일한 학습 루프
```

### 4.2 주요 하이퍼파라미터 (Kumar et al. 2022 기반)

| 파라미터 | 값 | 근거 |
|----------|-----|------|
| LP epochs | 20 | Head 수렴에 충분 |
| FT epochs | 30 | 논문 Table 9: 10-50 범위 |
| LP LR | 1e-3 | Linear probing 표준값 |
| FT LR | 1e-4 | LP LR의 1/10 (논문 권장) |
| Batch size | 8 | GPU 메모리 제약 |

---

## 5. 결과 분석

### 5.1 전략별 학습 과정

#### PCA Ridge
```
Train balanced accuracy: 1.00 (완벽한 fit)
CV balanced accuracy:    0.68 ± 0.08
Test balanced accuracy:  0.58
```
- **관찰**: 명확한 overfitting (train 1.00 → test 0.58), 하지만 유용한 패턴은 학습됨

#### Scratch (랜덤 초기화)
| Epoch | Train Loss |
|-------|------------|
| 10 | 0.67 |
| 20 | 0.68 |
| 21 | Early stop |

- **최종 Test**: Balanced accuracy = 0.50
- **예측**: 모든 샘플을 Male (class 1)로 예측
- **관찰**: 모델이 majority class 예측으로 붕괴됨. 랜덤 초기화와 제한된 데이터(351 샘플)로는 86.8M 파라미터가 의미 있는 특징을 학습할 수 없음.

#### FT (사전학습 → Fine-tune)
| Epoch | Train Loss |
|-------|------------|
| 10 | 0.0004 |
| 20 | 0.0003 |
| 30 | 0.0002 |
| 50 | 0.0001 |

- **최종 Test**: Balanced accuracy = 0.67
- **관찰**: 극심한 overfitting (loss → 0), 하지만 사전학습된 특징이 일반화를 가능하게 함

#### LP-FT (Linear Probe → Fine-tune)

**Stage 1 (LP) - Encoder 고정**:
| Epoch | Loss |
|-------|------|
| 1 | 0.63 |
| 5 | 0.26 |
| 10 | 0.11 |
| 20 | 0.08 |

**Stage 2 (FT) - Encoder 해제**:
| Epoch | Loss |
|-------|------|
| 1 | **1.19** ← Loss 급증! |
| 5 | 0.34 |
| 10 | 0.19 |
| 30 | 0.03 |

- **최종 Test**: Balanced accuracy = 0.54

### 5.2 LP-FT Loss 급증 문제

LP에서 FT로 전환할 때의 loss 급증이 핵심 관찰:

```
Stage 1 최종 loss: 0.08 (고정된 encoder에서 학습된 head)
Stage 2 초기 loss: 1.19 (encoder 해제됨, head가 깨짐)
```

**무슨 일이 일어났나**: Head가 고정된 encoder의 정확한 특징에 overfitting됨. Encoder가 해제되고 가중치가 업데이트되기 시작하자, 신중하게 학습된 head-encoder 매핑이 깨짐.

*주의: 이것은 loss dynamics에 기반한 해석이며, 검증된 인과 메커니즘이 아님.*

### 5.3 Kumar et al. 설정과의 차이

| 측면 | Kumar et al. (2022) | 우리 실험 |
|------|---------------------|-----------|
| 도메인 | 비전 (ImageNet → OOD 이미지) | 신경영상 (휴지기 → 자연적 fMRI) |
| LP-FT vs FT | LP-FT가 더 좋음 | FT가 더 좋음 |
| 사전학습 데이터 | ~14M 이미지 | ~5K 피험자 |
| Fine-tuning 데이터 | 수천 개 이상 | 351 샘플 |
| 결과 | LP-FT가 feature distortion 방지 | LP-FT 성능 저하 |

**다른 결과를 설명할 수 있는 주요 차이점**:
1. 훨씬 작은 사전학습 및 fine-tuning 데이터셋
2. 다른 modality (fMRI vs 자연 이미지)
3. 잠재적으로 더 큰 domain shift (휴지기 → 자연적)

*어떤 요인이 차이를 유발했는지 확정할 수 없음.*

---

## 6. 해석 및 시사점

### 6.1 가능한 설명 (가설)

LP-FT 실패에 대해 두 가지 가설을 고려:

**가설 A: Domain Gap**
- 휴지기 fMRI (사전학습) vs 자연적 fMRI (태스크)가 매우 다를 수 있음
- 휴지기: 자발적 활동, default mode network
- 자연적: 자극 유발 활동, 언어/주의 네트워크
- *문제*: 이 "domain gap"을 정량화할 방법이 없음

**가설 B: 데이터셋 크기**
- 351개 fine-tuning 샘플이 LP-FT에 너무 작을 수 있음
- LP 단계가 제한된 데이터로 고정된 특징에 overfitting될 수 있음
- *문제*: "데이터가 더 많았다면"을 테스트할 수 없음 - 자연적 데이터셋은 본질적으로 작음

**솔직한 결론**: 어떤 가설이 맞는지, 또는 둘 다 기여하는지 알 수 없음.

### 6.2 알고 있는 것 vs 추측하는 것

이 섹션은 경험적 발견과 사후 해석을 명시적으로 분리함.

#### 경험적 사실 (관찰됨)

| 발견 | 증거 |
|------|------|
| 이 태스크에서 FT > LP-FT | 0.67 vs 0.54 balanced accuracy |
| LP-FT > Scratch | 0.54 vs 0.50 (근소한 차이) |
| Stage 2 loss 급증 | encoder 해제 시 0.08 → 1.19 |
| LP 단계 수렴 | Loss가 0.63 → 0.08로 감소 |

#### 사후 해석 (추측)

LP-FT 실패에 대해 두 가지 가설을 제안:

1. **Domain gap 가설**: 휴지기 → 자연적 fMRI shift가 너무 큼
2. **데이터 크기 가설**: 351개 fine-tuning 샘플이 LP-FT에 너무 작음

**솔직한 평가**: 현재 데이터로는 이 가설들을 구별할 수 없음.

- **Domain gap**: 휴지기와 자연적 fMRI 간 "domain shift"의 정량적 측정 방법이 없음. 사후 해석이며, 검증되지 않음.
- **데이터 크기**: 자연적 fMRI 데이터셋은 본질적으로 작음. "데이터가 더 많았다면"을 쉽게 테스트할 수 없음.

#### 검증이 어려운 이유

| 제안된 실험 | 문제 |
|------------|------|
| 데이터 크기 ablation (10%, 50%) | 351 샘플도 이미 작음. 35 샘플은 의미 없음. |
| 더 많은 데이터셋 추가 (Narratives 등) | 교란 요인 도입: 다른 자극, 스캐너, 피험자. 데이터 크기 효과를 분리할 수 없음. |
| Domain shift 정량화 | 휴지기→태스크 fMRI domain gap에 대한 확립된 메트릭이 문헌에 없음 (우리가 아는 한). |

### 6.3 실용적 권장사항

자연적 fMRI 연구의 제약을 고려할 때:

1. **데이터셋은 본질적으로 작음** - fMRI는 비용이 높고, 자연적 패러다임은 드묾
2. **더 많은 데이터를 쉽게 얻을 수 없음** - 이것은 해결 가능한 문제가 아닌 근본적 제약
3. **FT > LP-FT를 관찰함** - 이것은 우리 설정에서의 경험적 사실

**따라서: 그냥 FT를 사용하라.**

왜 FT가 더 잘 작동하는지 *모름*. Domain gap, 데이터 크기, 또는 완전히 다른 무언가일 수 있음. 하지만 현재 제약을 고려할 때, FT가 자연적 fMRI foundation model에 실용적인 선택임.

### 6.4 한계점

1. **단일 데이터셋**: LePetitPrince-EN에서만 테스트
2. **단일 태스크**: 성별 분류만 (비교적 정적인 특성)
3. **제한된 하이퍼파라미터 탐색**: 튜닝 없이 Kumar et al. 기본값 사용
4. **작은 테스트 세트**: 10명 (90 샘플)으로 통계적 검정력 제한
5. **인과 메커니즘 불명**: LP-FT가 왜 실패했는지 모르고, 실패했다는 것만 앎
6. **Domain shift 정량화 없음**: "큰 domain gap"은 해석이지 측정이 아님

---

## 7. 결론

### 알고 있는 것 (경험적)

1. **Brain-JEPA 성별 분류에서 FT가 LP-FT보다 우수** (0.67 vs 0.54 balanced accuracy)

2. **사전학습된 Brain-JEPA가 scratch보다 가치 있음** (0.67 vs 0.50), 하지만 직접 FT에서만

3. **PCA Ridge 베이스라인 (0.58)이 경쟁력 있음**, 정적 특성 예측에는 간단한 모델로 충분할 수 있음을 시사

4. **LP-FT의 Stage 2에서 loss 급증**, LP로 학습된 head가 encoder 해제 시 일반화되지 않음을 나타냄

### 모르는 것 (불확실성)

1. **왜 LP-FT가 실패했는지**: Domain gap? 데이터 크기? 하이퍼파라미터? 원인을 분리할 수 없음.

2. **더 많은 데이터에서 LP-FT가 작동할지**: 그럴듯한 가설이지만 현재 자원으로 테스트 불가.

3. **fMRI domain shift를 어떻게 정량화하는지**: 휴지기→자연적 gap을 측정하는 확립된 방법 없음.

### 실용적 권장사항

```
자연적 fMRI에서 foundation model 사용 시:
  → 직접 FT 사용 (LP-FT 아님)
  → 현재 제약을 고려한 실용적 선택
  → 이유는 모르지만, 우리 설정에서 더 잘 작동함
```

이 권장사항은 다음과 같은 경우 변경될 수 있음:
- 더 큰 자연적 데이터셋이 사용 가능해짐
- fMRI domain shift 정량화 방법이 개발됨
- LP-FT 하이퍼파라미터가 신경영상에 맞게 체계적으로 최적화됨

---

## 참고문헌

1. Kumar, A., Raghunathan, A., Jones, R.M., Ma, T., & Liang, P. (2022). Fine-tuning can distort pretrained features and underperform out-of-distribution. *ICLR 2022*.

2. Chen, Z., et al. (2024). Brain-JEPA: Brain Dynamics Foundation Model with Gradient Positioning and Spatiotemporal Masking. *arXiv:2409.19407*.

3. LePetitPrince 데이터셋: OpenNeuro ds003643

---

## 부록: 원본 결과

### A.1 PCA Ridge 베이스라인
```yaml
# results/pca_ridge_sex_20260104_232756.yaml
metrics:
  accuracy: 0.60
  balanced_accuracy: 0.58
cv_results:
  mean_balanced_accuracy: 0.675
  std_balanced_accuracy: 0.078
metadata:
  train_metrics:
    accuracy: 1.0
    balanced_accuracy: 1.0
  n_train: 39  # 피험자
  n_test: 10
  train_time_seconds: 48.2
```

### A.2 Brain-JEPA Scratch
```yaml
# results/brainjepa_scratch_sex_20260110_201232.yaml
metrics:
  accuracy: 0.60
  balanced_accuracy: 0.50
settings:
  epochs: 50  # epoch 21에서 early stop
  lr: 0.001
  batch_size: 4
train_time_seconds: 612.1
note: 모든 예측 = 1 (Male) - 모델이 majority class로 붕괴
```

### A.3 Brain-JEPA FT
```yaml
# results/brainjepa_ft_sex_20260110_235808.yaml
metrics:
  accuracy: 0.70
  balanced_accuracy: 0.67
settings:
  epochs: 50
  lr: 0.0001
  batch_size: 4
checkpoint: jepa-ep300.pth.tar
train_time_seconds: 1499.7
```

### A.4 Brain-JEPA LP-FT
```yaml
# results/brainjepa_lpft_sex_20260111_203131.yaml
metrics:
  accuracy: 0.60
  balanced_accuracy: 0.54
settings:
  lp_epochs: 20
  lp_lr: 0.001
  ft_epochs: 30
  ft_lr: 0.0001
  batch_size: 8
checkpoint: jepa-ep300.pth.tar
train_time_seconds: 1072.8
```
