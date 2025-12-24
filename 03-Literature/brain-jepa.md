# Brain-JEPA: Brain Dynamics Foundation Model

> **논문**: Brain-JEPA: Brain Dynamics Foundation Model with Gradient Positioning and Spatiotemporal Masking
> **저자**: Zijian Dong, Ruilin Li, Yilei Wu et al. (NUS)
> **학회**: NeurIPS 2024 (Spotlight)
> **arXiv**: https://arxiv.org/abs/2409.19407
> **GitHub**: https://github.com/Eric-LRL/Brain-JEPA

---

## 한줄 요약

JEPA 기반 fMRI foundation model. Brain Gradient Positioning + Spatiotemporal Masking으로 ROI 간 기능적 관계 학습.

---

## 핵심 Contribution (3가지)

### 1. Brain Gradient Positioning
- ROI의 위치 정보를 **functional gradient space**에서 인코딩
- 기존: 단순 인덱스 기반 positional encoding
- 제안: BrainSpace toolbox로 gradient 계산 → sine/cosine 함수로 인코딩
- **효과**: 기능적으로 가까운 ROI들이 유사한 positional embedding을 가짐

### 2. Spatiotemporal Masking
- fMRI 특성에 맞춘 3가지 마스킹 전략:
  - **Cross-ROI**: 시간은 고정, ROI만 마스킹
  - **Cross-Time**: ROI는 고정, 시간만 마스킹
  - **Double-Cross**: 둘 다 마스킹
- **효과**: 공간적/시간적 dynamics 동시 학습

### 3. JEPA Architecture (I-JEPA 기반)
- 마스킹된 입력에서 **representation을 예측** (픽셀 재구성 X)
- Encoder + Predictor 구조
- Self-supervised learning

---

## Input Format (중요!)

| 항목 | 스펙 |
|------|------|
| **ROI 개수** | 450 (50 subcortical + 400 cortical) |
| **Subcortical atlas** | Tian Scale III |
| **Cortical atlas** | Schaefer 400 |
| **Input shape** | `(N, 450, T)` where T = timepoints |

### 전처리 요구사항
1. fMRI → 450 ROI parcellation
2. **Brain gradient 계산 필요** (BrainSpace toolbox)
   - Population-level gradient from UK Biobank
   - 새 데이터셋에 적용 시 gradient 재계산 필요할 수 있음

---

## 코드 구조

```
Brain-JEPA/
├── configs/
│   ├── ukb_vitb_ep300.yaml    # UKB pretraining config
│   └── downstream/             # Fine-tuning configs
├── src/
│   ├── datasets/               # Data loading
│   ├── masks/                  # Spatiotemporal masking
│   ├── models/                 # ViT-based encoder
│   ├── utils/
│   ├── helper.py
│   └── train.py
├── downstream_tasks/           # Fine-tuning & linear probing
├── scripts/
│   └── classification/         # Downstream task scripts
├── data/                       # Data directory
└── logs/                       # Checkpoints
```

---

## Pretrained Weights

- **다운로드**: [Google Drive](https://drive.google.com/drive/folders/1zoe5zjWkj2KY824XWTukrXxrMno2mlN5?usp=sharing)
- **학습 데이터**: UK Biobank (resting-state fMRI)
- **학습 환경**: 4x A100 40GB, 300 epochs

---

## Downstream Tasks (논문에서 평가한 것)

| Task | Dataset | Type |
|------|---------|------|
| Sex classification | UKB, HCP-Aging | Scalar |
| Age prediction | UKB | Scalar |
| NC/MCI classification | ADNI | Scalar (clinical) |
| Cognitive assessment | MACC | Scalar |

### 평가 방식
- **Fine-tuning**: 전체 모델 학습
- **Linear probing**: Encoder freeze, classifier만 학습

---

## NBB 적용 가능성 분석

### 장점
- [x] Pretrained weights 공개
- [x] 코드 구조 깔끔 (configs, src 분리)
- [x] Downstream task 파이프라인 있음
- [x] ViT 기반이라 embedding 추출 용이

### 도전과제
- [ ] **Parcellation 호환**: Narratives는 다른 atlas 사용할 수 있음
  - 해결: 동일 atlas로 재전처리 or atlas 변환
- [ ] **Brain gradient**: 새 데이터셋용 gradient 계산 필요
  - 해결: BrainSpace로 Narratives에서 gradient 계산
- [ ] **Resting-state → Naturalistic**: Domain gap 존재
  - 해결: Fine-tuning으로 adaptation

### NBB Task 매핑

| NBB Task | Brain-JEPA 적용 | 난이도 |
|----------|----------------|--------|
| Story ID (Scalar) | Linear probing | 쉬움 |
| Subject ID (Scalar) | Linear probing | 쉬움 |
| Surprisal (Timeseries) | Encoder + temporal head | 중간 |
| Event boundary | Encoder + segmentation head | 어려움 |

---

## 코드 활용 방법 (예상)

### Step 1: 데이터 준비
```python
# Narratives fMRI → 450 ROI parcellation
# Schaefer 400 + Tian 50 atlas 적용
```

### Step 2: Pretrained model 로드
```python
# logs/에 checkpoint 다운로드
# src/helper.py로 모델 초기화
```

### Step 3: Embedding 추출
```python
# Encoder forward pass
# Output: (batch, num_roi, hidden_dim) or pooled
```

### Step 4: Downstream head 추가
```python
# Scalar task: MLP classifier
# Timeseries task: Temporal decoder
```

---

## 관련 논문/모델

- **I-JEPA** (Assran et al., CVPR 2023): 원본 JEPA for vision
- **BrainLM** (Ortega Caro et al., 2023): 다른 brain foundation model
- **BrainHarmonix**: Brain-JEPA 후속작 (multimodal)

---

## Quick Reference

| 항목 | 값 |
|------|-----|
| Input | 450 ROI × T timepoints |
| Architecture | ViT-Base |
| Pretraining | JEPA (representation prediction) |
| Pretrained data | UK Biobank (resting-state) |
| Downstream | Fine-tuning, Linear probing |
| Code quality | Good (modular, config-based) |

---

## 다음 단계

- [ ] Narratives → 450 ROI parcellation 확인
- [ ] Pretrained checkpoint 다운로드 테스트
- [ ] Embedding 추출 코드 실행 테스트

---

#nbb #foundation-model #brain-jepa #literature
