# BEACON Task Taxonomy (2축 체계)

> ICML 2026 (1/28) 목표
> Last Updated: 2025-12-24
> 패키지: `beacon`

---

## Scope 한정 (ICML 라운드)

- **Paradigm**: Naturalistic Passive Stimulus Processing only
  - 영화 시청, 오디오 청취, narrative comprehension
  - Goal-directed task: 데이터 부족으로 이번 라운드 제외 (필요시 별도 섹션)
- **Direction**: Decoding only (brain → behavior)
- **Coverage**: Whole-brain, end-to-end

---

## 최종 2축 체계

### 축 1: Output Type (모델링 난이도)

```
Scalar      → Timeseries    → Event
(단일 값)     (연속 예측)      (sparse discrete)
```

| Type | 설명 | 예시 |
|------|------|------|
| Scalar | fMRI 전체 → 하나의 값 | Age, Sex, Story ID |
| Timeseries | fMRI → 시간별 연속값 | Emotion, Surprisal |
| Event | fMRI → sparse 이벤트 탐지 | Event boundary, Peak |

**난이도 증가 이유:**
- Scalar: 전체 요약으로 noise 평균화
- Timeseries: temporal dynamics 포착 필요
- Event: sparse prediction, precision 중요

---

### 축 2: Target Complexity (예측 대상의 인지적 수준)

```
Demographic → Perceptual → Semantic → Affective → Narrative
(trait)       (low-level)   (mid)      (high)      (highest)
```

| Level | 설명 | 예시 |
|-------|------|------|
| Demographic | Stable trait | Age, Sex |
| Perceptual | Low-level features | Acoustic, Visual |
| Semantic | Word/content meaning | Surprisal, Word embedding |
| Affective | Emotion/feeling | Valence, Arousal |
| Narrative | Story structure | Event boundary, Recall |

**난이도 증가 이유:**
- Demographic: stable, direct mapping
- Perceptual: sensory processing
- Semantic: abstract representation 필요
- Affective: subjective, individual difference
- Narrative: highest-level comprehension

---

## 2축 Grid (5×3 = 15 cells)

|  | Scalar | Timeseries | Event |
|--|--------|------------|-------|
| **Demographic** | Age, Sex | - | - |
| **Perceptual** | - | Acoustic features | - |
| **Semantic** | Story ID | Surprisal, Word embedding | - |
| **Affective** | - | Emotion tracking | Emotion peak |
| **Narrative** | - | - | Event boundary |

> 모든 cell이 의미 있는 건 아님. 대각선 근처가 핵심.

---

## 축별 난이도 설명

### Output Type 난이도

| Level | 왜 어려운가? | 필요한 모델 능력 |
|-------|-------------|-----------------|
| Scalar | 가장 쉬움 - noise 평균화 | Global pooling |
| Timeseries | Temporal dynamics 포착 | Sequential modeling |
| Event | Sparse prediction, precision | Attention, fine-grained |

### Target Complexity 난이도

| Level | 왜 어려운가? | Brain region |
|-------|-------------|--------------|
| Demographic | Stable trait | Whole-brain structure |
| Perceptual | Direct mapping | Primary sensory |
| Semantic | Abstract representation | Language network |
| Affective | Subjective, variable | Limbic, PFC |
| Narrative | Integration required | DMN, Hippocampus |

---

## 모델 × Task 가설

| Task 특성 | 유리한 모델 특성 | 예상 모델 |
|-----------|-----------------|----------|
| Scalar | Global pooling | Ridge, PCA+SVR |
| Timeseries | Sequential modeling | LSTM, Transformer |
| Event | Attention mechanism | Brain-JEPA?, SwiFT? |

---

## 관련 문서

- [[dataset-mapping]] - 데이터셋 → Task 매핑
- [[icml-plan]] - ICML 2026 계획
- [[representation-landscape]] - Input representation (예정)

---

#beacon #task #taxonomy #icml
