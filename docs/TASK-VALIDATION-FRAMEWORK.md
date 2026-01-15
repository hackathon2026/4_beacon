# Task Validation Framework for BEACON

> **목적**: 각 벤치마크 Task가 과학적으로 타당한지 검증하는 프레임워크
> **핵심 원칙**: "Published & Validated" - 선행연구에서 확립된 task를 우선
> **Last Updated**: 2026-01-15

---

## 1. 배경: 왜 Task Validation이 중요한가?

### 교수님 피드백 요약

1. **벤치마크 의미 재확인**: 각 데이터셋의 task가 왜 의미있는지 명확해야 함
2. **Validation 기준**: 해당 논문 또는 후속 연구에서 벤치마크로서 검증된 task여야 함
3. **논리적 근거**: 왜 이 데이터로 이 task를 예측하는지 설명 가능해야 함
4. **GLM 검증**: 선행연구에서 확립되지 않은 task는 GLM으로 association 확인 필요

### 핵심 질문

각 task에 대해:
- **Q1**: 이 task가 원 논문에서 검증되었는가?
- **Q2**: 후속 연구에서 재현되었는가?
- **Q3**: Brain signal과 target annotation 간 association이 확인되었는가?
- **Q4**: 이 task의 과학적/임상적 의미는 무엇인가?

---

## 2. Task Validation Tiers

### Tier 정의

| Tier | 이름 | 정의 | 신뢰도 | 예시 |
|------|------|------|--------|------|
| **Tier 0** | Published & Validated | 원 논문에서 **직접** brain-behavior 관계 검증 | ⭐⭐⭐⭐⭐ | SONG engagement (Song 2023) |
| **Tier 1** | Replicated | 후속 연구에서 재현 또는 확장 | ⭐⭐⭐⭐ | Sherlock event boundary (Baldassano 2017) |
| **Tier 2** | GLM-Validated | BEACON 팀이 GLM으로 association 확인 | ⭐⭐⭐ | (우리가 검증 필요) |
| **Tier 3** | Theoretically Motivated | 이론적 근거는 있으나 실험적 검증 없음 | ⭐⭐ | Sex/Age prediction |
| **Tier 4** | Exploratory | 탐색적, 검증 필요 | ⭐ | (주의 필요) |

### Tier별 사용 가이드

```
Tier 0-1: NeurIPS v1.0 핵심 Task
  → 논문 claim의 근거로 사용 가능
  → "State-of-the-art" 비교에 적합

Tier 2: GLM 검증 후 포함
  → BEACON 내 검증 결과 포함 필요
  → Supplementary에서 validation 과정 설명

Tier 3: Baseline으로만 사용
  → Demographics (Sex/Age)는 모든 모델 비교의 baseline
  → 도메인 특화 task는 아님

Tier 4: v2.0+ 또는 제외
  → 추가 검증 없이 claim에 사용 금지
```

---

## 3. Validation 방법론

### 3.1 Tier 0-1 확인 방법

**Step 1**: 원 논문 확인
```
- 데이터셋 paper에서 brain-behavior 분석 수행했는가?
- 어떤 ROI/Network에서 유의미한 correlation 보고했는가?
- Effect size는 어느 정도인가?
```

**Step 2**: 후속 논문 확인
```
- Google Scholar에서 데이터셋 ID (dsXXXXXX) 검색
- 해당 task를 재현한 연구가 있는가?
- 결과가 일관적인가?
```

### 3.2 Tier 2 GLM 검증 절차

**목적**: 선행연구에서 확립되지 않은 task에 대해 brain-annotation association 확인

**방법**:
```python
# Step 1: 선행연구 관련 ROI 선정
rois = ["Amygdala", "Insula", "ACC"]  # Emotion 관련 예시

# Step 2: GLM 수행
# Y = X * beta + error
# Y: fMRI signal (해당 ROI)
# X: target annotation (HRF convolved)

# Step 3: 유의성 검증
# p < 0.05 (FDR corrected)
# Effect size (R²) 보고
```

**필수 보고 항목**:
- 유의미한 ROI/voxel 목록
- Effect size (R², correlation)
- Multiple comparison correction 방법
- Visualization (brain map)

---

## 4. 데이터셋별 Task Validation Status

### Template

```markdown
### [Dataset Name] (dsXXXXXX)

**원 논문**: [Citation]

#### Validated Tasks (Tier 0-1)
| Task | Tier | 검증 논문 | 핵심 발견 | Effect Size |
|------|------|----------|----------|-------------|
| ... | ... | ... | ... | ... |

#### Proposed Tasks (Tier 2-4)
| Task | Tier | 이론적 근거 | GLM 검증 필요 |
|------|------|------------|--------------|
| ... | ... | ... | ... |

#### 1순위 Task
- **Primary**: [Task] (Tier X)
- **이유**: [왜 이 task가 이 데이터셋의 핵심인가]
```

---

## 5. SONG 예시 분석

### SONG (ds004592)

**원 논문**: Song et al. (2023) eLife - "Large-scale neural dynamics in a shared low-dimensional state space reflect cognitive and attentional dynamics"

#### Validated Tasks (Tier 0-1)

| Task | Tier | 검증 논문 | 핵심 발견 | Effect Size |
|------|------|----------|----------|-------------|
| **Engagement Prediction** | **Tier 0** | Song 2023 | PCA 기반 state space에서 engagement rating 예측 가능 | ISC r=0.55 (sitcom) |
| **HMM State Classification** | Tier 0 | Song 2023 | 6-state HMM으로 attentional state 분류 | Accuracy: ~70% |
| **RTV (Reaction Time Variability)** | Tier 0 | Song 2023 | gradCPT 중 in-scanner RTV와 brain state 연관 | Significant |

#### 의문점: gradCPT 예측

**Q**: "gradCPT에서의 brain signal로 engagement를 예측하는 것이 의미있는가?"

**A (Song 2023 논문 기반)**:
- gradCPT는 sustained attention task
- 영화 시청 중 engagement와 gradCPT 성능이 **동일한 neural state space**에서 설명됨
- 즉, **cross-task generalization** 검증에 사용 가능

**그러나 주의점**:
- gradCPT → Engagement 직접 예측은 원 논문에서 수행 안 함
- 이건 **Tier 2 (GLM 검증 필요)**

#### 1순위 Task

- **Primary**: Engagement Prediction (Tier 0)
- **이유**: 원 논문의 핵심 contribution, 27명 전원 individual annotation 있음, ISC로 검증됨

#### Proposed but Needs Validation

| Task | Tier | 이론적 근거 | GLM 검증 필요 |
|------|------|------------|--------------|
| Sex Classification | Tier 3 | Demographics baseline | X (표준 task) |
| Age Regression | Tier 3 | Demographics baseline | X (표준 task) |
| gradCPT → Engagement | Tier 2 | Same state space (Song 2023) | **✅ 필요** |

---

## 6. GLM 검증 우선순위

### High Priority (NeurIPS v1.0 필수)

| Dataset | Task | 이유 |
|---------|------|------|
| **SONG** | gradCPT → Engagement | Cross-task claim의 근거 |
| **Emo-FiLM** | CPM Emotion (External) | External annotation 사용 정당화 |
| **Sherlock** | Arousal (Ke et al.) | External annotation 사용 정당화 |

### Medium Priority

| Dataset | Task | 이유 |
|---------|------|------|
| Narratives | Comprehension | 부분적으로만 측정됨 (340/769) |
| Mr. Bean | Content Score | LDA similarity 기반, 검증 필요 |

---

## 7. Implementation Checklist

### Phase 1: 문헌 검토 (이번 주)
- [ ] 각 데이터셋 원 논문 재검토
- [ ] Tier 0-1 task 목록 확정
- [ ] 각 task의 effect size 기록

### Phase 2: GLM 검증 (다음 주)
- [ ] Tier 2 task 대상 GLM 수행
- [ ] 유의미한 ROI/voxel 보고
- [ ] Validation 결과 문서화

### Phase 3: Priority 재평가
- [ ] Tier 0-1 task 기준으로 데이터셋 재평가
- [ ] DATASETS-PRIORITY.md 업데이트
- [ ] NeurIPS v1.0 task list 확정

---

## References

- Song et al. (2023) eLife - SONG 데이터셋
- Chen et al. (2017) Nature Neuroscience - Sherlock
- Baldassano et al. (2017) Neuron - Event segmentation
- Morgenroth et al. (2025) Scientific Data - Emo-FiLM
