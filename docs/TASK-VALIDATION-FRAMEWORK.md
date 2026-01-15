# Task Validation Framework for BEACON

> **목적**: 각 벤치마크 Task가 과학적으로 타당한지 검증하는 프레임워크
> **핵심 원칙**: "Naturalistic-Specific & Validated" - naturalistic의 고유 가치를 활용하는 검증된 task를 우선
> **Last Updated**: 2026-01-15
> **Related**: [Naturalistic Neuroscience Guide](literature/NATURALISTIC-NEUROSCIENCE-GUIDE.md) - 문헌 근거

---

## 1. 배경: 왜 Task Validation이 중요한가?

### 교수님 피드백 요약

1. **벤치마크 의미 재확인**: 각 데이터셋의 task가 왜 의미있는지 명확해야 함
2. **Validation 기준**: 해당 논문 또는 후속 연구에서 벤치마크로서 검증된 task여야 함
3. **논리적 근거**: 왜 이 데이터로 이 task를 예측하는지 설명 가능해야 함
4. **GLM 검증**: 선행연구에서 확립되지 않은 task는 GLM으로 association 확인 필요
5. **⭐ Naturalistic 고유 가치**: Sex/Age (temporal mean)는 naturalistic의 고유 가치를 활용하지 않음

### 핵심 질문

각 task에 대해:
- **Q1**: 이 task가 원 논문에서 검증되었는가?
- **Q2**: 후속 연구에서 재현되었는가?
- **Q3**: Brain signal과 target annotation 간 association이 확인되었는가?
- **Q4**: 이 task의 과학적/임상적 의미는 무엇인가?
- **Q5 (NEW)**: 이 task가 **naturalistic의 고유 가치**(temporal dynamics, stimulus-locked processing)를 활용하는가?

### Naturalistic-Specific vs Naturalistic-Neutral

> 문헌 근거: [Naturalistic Neuroscience Guide - Part 0](literature/NATURALISTIC-NEUROSCIENCE-GUIDE.md#part-0-naturalistic의-고유-가치-positive-case)

| 분류 | 정의 | 예시 | BEACON 우선순위 |
|------|------|------|----------------|
| **Naturalistic-Specific** | 시간 구조/dynamics를 활용하는 예측 | Event boundary, Arousal tracking, Memory encoding | ⭐ **Core** |
| **Naturalistic-Neutral** | Temporal mean 사용, Rest에서도 동등 | Sex, Age (temporal mean) | Baseline only |

**핵심 원칙**: Naturalistic-Specific tasks가 벤치마크의 **핵심 기여**

---

## 2. Task Validation Tiers

### Tier 정의 (Updated)

| Tier | 이름 | 정의 | Naturalistic-Specific? | 신뢰도 | 예시 |
|------|------|------|----------------------|--------|------|
| **Tier 0** | Validated & Naturalistic-Specific | 개인 수준 예측 검증 + 시간 구조 활용 | ✅ Yes | ⭐⭐⭐⭐⭐ | Mr. Bean Content, Sherlock Event, HCP Cognition |
| **Tier 1** | Replicated | 후속 연구에서 재현 또는 확장 | ✅ Yes | ⭐⭐⭐⭐ | ParanoiaStory Paranoia |
| **Tier 2** | GLM-Validated | BEACON 팀이 GLM으로 association 확인 | ✅ Yes | ⭐⭐⭐ | (우리가 검증 필요) |
| **Tier 3** | Baseline (Naturalistic-Neutral) | 검증됨 but 시간 구조 미활용 | ❌ No | ⭐⭐ | Sex/Age (temporal mean) |
| **Tier 4** | Exploratory | 탐색적, 검증 필요 | ? | ⭐ | (주의 필요) |

### ⚠️ 중요 변경: Sex/Age의 재분류

**이전**: Tier 3 (Theoretically Motivated)
**현재**: Tier 3 (Baseline, Naturalistic-Neutral)

**이유**:
- Sex/Age prediction은 temporal mean 사용 → **시간 구조 정보 미활용**
- Resting-state에서도 동등하게 가능 → **naturalistic의 고유 가치 없음**
- 여전히 baseline으로 사용 가능하지만, **BEACON의 핵심 기여가 아님**

> 문헌 근거: [Finn & Bandettini 2021](https://doi.org/10.1016/j.neuroimage.2021.117963) - Movie의 장점은 dynamic FC에 있음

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

## 5. 데이터셋별 상세 분석 결과

> **분석 완료일**: 2026-01-15
> **분석 방법**: 원 논문 + 후속 연구 조사, 개인 수준(individual-level) 예측 검증 여부 확인

---

### 5.1 Mr. Bean (ds005071) ⭐ BEST VALIDATION

**원 논문**: Finn et al. (2018) Nature Communications - "Idiosyncratic patterns of representational similarity in prefrontal cortex predict individual differences in narrative interpretation"

#### Validated Tasks (Tier 0)

| Task | Tier | 검증 논문 | 핵심 발견 | Effect Size |
|------|------|----------|----------|-------------|
| **Content Score** | **Tier 0** | Finn 2018 | CPM으로 HC-PMC similarity → Content prediction | **r=0.45** (p<0.05) |
| **Ordering Score** | **Tier 0** | Finn 2018 | CPM으로 HC-vmPFC similarity → Ordering prediction | **r=0.40** (p<0.05) |

#### 검증 상세

**핵심**: 논문에서 **CPM(Connectome-based Predictive Modeling)**으로 개인 수준 예측 직접 검증

> "We used a cross-validation approach to ask whether intersubject similarity in PMC-hippocampal and vmPFC-hippocampal connectivity patterns could predict narrative interpretation scores."

- **Leave-one-out cross-validation** 사용
- **Individual-level prediction** 명시적 수행
- **Permutation test**로 통계적 유의성 확인

#### 1순위 Task

- **Primary**: Content Score + Ordering Score (Tier 0)
- **이유**: BEACON 내 유일하게 CPM으로 개인 수준 예측 검증된 task

---

### 5.2 Sherlock (ds001132)

**원 논문**: Chen et al. (2017) Nature Neuroscience - "Shared memories reveal shared structure in neural activity across individuals"

#### Validated Tasks (Tier 0-1)

| Task | Tier | 검증 논문 | 핵심 발견 | Effect Size |
|------|------|----------|----------|-------------|
| **Event Boundary** | **Tier 0** | Baldassano 2017 Neuron | HMM으로 event boundary 검출, 행동과 일치 | Significant |

#### External Annotation Tasks (Tier 2)

| Task | Tier | 검증 논문 | 이론적 근거 | GLM 검증 필요 |
|------|------|----------|------------|--------------|
| Arousal | Tier 2 | Ke et al. 2025 | External raters, Sherlock 데이터 사용 | **✅ 필요** |
| Valence | Tier 4 | Ke 2025 (실패) | **Cross-movie generalization 실패** | ❌ 제외 권장 |

#### 핵심 발견

- **Event Boundary**: Baldassano et al. (2017)에서 HMM 기반 event segmentation 검증
- **Arousal**: Ke et al. (2025) PLOS Comp Bio에서 외부 평가자로 annotation 후 예측
- **Valence**: 영화 간 일반화 실패 → BEACON에서 제외 고려

#### 1순위 Task

- **Primary**: Event Boundary (Tier 0)
- **이유**: 후속 연구에서 명확히 검증됨

---

### 5.3 SONG (ds004592) ⚠️ 수정됨

**원 논문**: Song et al. (2023) eLife - "Large-scale neural dynamics in a shared low-dimensional state space reflect cognitive and attentional dynamics"

#### ❌ Tier 0 해당 없음 (수정)

**중요**: 이전 분석에서 Tier 0로 분류했으나, 재검토 결과 **개인 수준 예측이 수행되지 않음**

**원 논문 방법론 재확인**:
- PCA로 집단 수준 state space 구축 → **group-level analysis**
- HMM으로 attentional state 분류 → **집단 평균에 대한 분석**
- ISC로 engagement 상관 확인 → **집단 간 일관성 확인**

> ❌ "27명 전원에서 개인별 engagement 예측" → **실제로는 집단 평균 분석**

#### Proposed Tasks (모두 Tier 2-3)

| Task | Tier | 이론적 근거 | GLM 검증 필요 |
|------|------|------------|--------------|
| Engagement (Group ISC) | Tier 2 | 집단 수준에서 검증됨 | GLM 후 개인 수준 검증 |
| HMM State | Tier 2 | 집단 평균에서 검증됨 | GLM 후 개인 수준 검증 |
| Sex/Age | Tier 3 | Demographics baseline | X (표준 task) |

#### 1순위 Task

- **Primary**: 없음 (Tier 0-1)
- **Fallback**: Engagement prediction (Tier 2로 GLM 검증 후 사용)

---

### 5.4 Emo-FilM (ds004892) ⚠️ Data Descriptor Only

**원 논문**: Morgenroth et al. (2025) Scientific Data - "Emo-FilM: A multimodal affective neuroscience dataset"

#### ❌ Tier 0 해당 없음

**핵심**: 논문이 **순수 데이터 기술자(data descriptor)**로, brain-behavior 분석 없음

> "We describe Emo-FilM, a multimodal dataset for studying emotion perception..."
> ❌ No brain-behavior correlation analysis performed
> ❌ No individual-level prediction validated

#### Proposed Tasks (모두 Tier 3-4)

| Task | Tier | 이론적 근거 | GLM 검증 필요 |
|------|------|------------|--------------|
| CPM 50-item Emotion | Tier 3 | CPM 이론 기반 | **✅ 필요** |
| Valence/Arousal | Tier 3 | 기본 정서 차원 | **✅ 필요** |
| Sex/Age | Tier 3 | Demographics baseline | X (표준 task) |

#### 1순위 Task

- **Primary**: 없음 (Tier 0-1)
- **Fallback**: Valence/Arousal (Tier 2로 GLM 검증 후 사용)
- **강점**: 44명 independent raters로 inter-rater reliability 높음

---

### 5.5 Narratives (ds002345) ⚠️ Data Descriptor Only

**원 논문**: Nastase et al. (2021) Scientific Data - "The 'Narratives' fMRI dataset for evaluating models of naturalistic language comprehension"

#### ❌ Tier 0 해당 없음

**핵심**: 논문이 **순수 데이터 기술자(data descriptor)**로, 예측 분석 없음

원 논문 분석:
- ISC 계산 → **품질 검증(QC)** 용도로만 사용
- Comprehension score 수집 → 문서화만, **예측 분석 없음**

> "Comprehension scores...are reported in the participants.tsv file"
> ❌ No predictive modeling performed

#### Proposed Tasks (모두 Tier 3-4)

| Task | Tier | 이론적 근거 | GLM 검증 필요 |
|------|------|------------|--------------|
| Comprehension | Tier 3 | 340/891 scans만 보유 | **✅ 필요** |
| Sex/Age | Tier 3 | Demographics baseline | X (표준 task) |

#### 1순위 Task

- **Primary**: 없음 (Tier 0-1)
- **강점**: 가장 큰 데이터셋 (345명), 다양한 후속 연구 활용

---

## 6. 종합 결과 요약

### Tier 0-1 Tasks (NeurIPS v1.0 사용 가능) - EXPANDED

| Dataset | Task | Tier | Naturalistic-Specific | 근거 | Effect Size |
|---------|------|------|----------------------|------|-------------|
| **Mr. Bean** | Content Score | **Tier 0** | ✅ | CPM 개인 예측 검증 | r=0.45 |
| **Mr. Bean** | Ordering Score | **Tier 0** | ✅ | CPM 개인 예측 검증 | r=0.40 |
| **Sherlock** | Event Boundary | **Tier 0** | ✅ | Baldassano 2017 HMM 검증 | Significant |
| **HCP 7T Movie** | Fluid Cognition | **Tier 0** | ✅ | Finn 2021 CPM | r=0.41 |
| **ParanoiaStory** | Trait Paranoia | **Tier 0** | ✅ | Finn 2018 PLSR | 61.5% variance |
| **Stanford SEND** | Emotional Valence | **Tier 0** | ✅ | Ong 2021 DMN prediction | Significant |
| **Love Playlist** | Memory Recall | **Tier 0** | ✅ | Kwon 2025 HC prediction | Significant |

### 새로 추가된 Tier 0 데이터셋 상세

#### HCP 7T Movie (N=176)
- **논문**: [Finn & Bandettini 2021 NeuroImage](https://doi.org/10.1016/j.neuroimage.2021.117963)
- **Task**: Fluid Cognition prediction from movie-watching FC
- **핵심**: Movie FC > Rest FC for cognition prediction
- **Effect Size**: r=0.41

#### ParanoiaStory (ds001338, N=22)
- **논문**: [Finn et al. 2018 Nature Communications](https://doi.org/10.1038/s41467-018-04387-2)
- **Task**: Trait paranoia prediction from brain activity during paranoia-inducing story
- **핵심**: PLSR로 개인 수준 paranoia 예측
- **Effect Size**: 61.5% variance explained

#### Stanford SEND (ds006111, N=100)
- **논문**: [Ong et al. 2021 IEEE TAFFC](https://doi.org/10.1109/TAFFC.2019.2955949)
- **Task**: Emotional valence prediction from observer brain activity
- **핵심**: DMN이 emotion prediction에 가장 기여
- **Effect Size**: Significant correlation with empathic accuracy

#### Love Playlist (ds005468)
- **논문**: [Kwon et al. 2025 Nature Communications](https://doi.org/10.1038/s41467-025-55833-x)
- **Task**: Memory recall prediction from hippocampal activity
- **핵심**: Hippocampal novelty subspaces predict subsequent recall
- **Effect Size**: Significant prediction

### Tier 2 Tasks (GLM 검증 필요)

| Dataset | Task | 현재 상태 | 검증 후 예상 Tier |
|---------|------|----------|------------------|
| **Sherlock** | Arousal | External annotation (Ke 2025) | Tier 1-2 |
| **SONG** | Engagement | 집단 수준만 검증 | Tier 1-2 |
| **Emo-FilM** | Emotion (CPM) | 검증 없음 | Tier 2 |
| **Narratives** | Comprehension | 검증 없음 | Tier 2 |

### Tier 3 Tasks (Baseline용)

모든 데이터셋: **Sex Classification**, **Age Regression**
- 표준 demographics task로 모델 비교 baseline
- 도메인 특화 task는 아님

---

## 7. GLM 검증 우선순위 (수정됨)

### High Priority (NeurIPS v1.0 필수)

| Dataset | Task | 이유 | 예상 난이도 |
|---------|------|------|------------|
| **SONG** | Engagement | 집단 → 개인 수준 검증 필요 | Medium |
| **Sherlock** | Arousal | External annotation 정당화 | Easy |
| **Emo-FilM** | Valence/Arousal | 44 raters agreement 활용 | Medium |

### Medium Priority

| Dataset | Task | 이유 |
|---------|------|------|
| **Narratives** | Comprehension | 부분적 데이터 (340/891) |

---

## 8. Implementation Checklist (업데이트)

### Phase 1: 문헌 검토 ✅ 완료
- [x] 각 데이터셋 원 논문 재검토
- [x] Tier 0-1 task 목록 확정
- [x] 각 task의 effect size 기록

**결과**:
- Tier 0: Mr. Bean (Content, Ordering), Sherlock (Event Boundary)
- 나머지: 모두 Tier 2+ (검증 필요)

### Phase 2: GLM 검증
- [ ] SONG Engagement: 개인 수준 예측 검증
- [ ] Sherlock Arousal: Ke annotation과 brain association
- [ ] Emo-FilM: CPM dimension별 brain correlation

### Phase 3: Priority 재평가
- [ ] DATASETS-PRIORITY.md 업데이트 (Tier 기준)
- [ ] NeurIPS v1.0 task list 확정

---

## 9. NeurIPS v1.0 Task 권고안

### Core Tasks (Tier 0-1, 검증됨)

| Task ID | Dataset | Task | Tier | 근거 |
|---------|---------|------|------|------|
| **BM-CONTENT** | Mr. Bean | Content Score | Tier 0 | Finn 2018 CPM |
| **BM-ORDER** | Mr. Bean | Ordering Score | Tier 0 | Finn 2018 CPM |
| **BM-EVENT** | Sherlock | Event Boundary | Tier 0 | Baldassano 2017 |

### Extended Tasks (GLM 검증 후)

| Task ID | Dataset | Task | 현재 Tier | 비고 |
|---------|---------|------|----------|------|
| BM-ENGAGE | SONG | Engagement | Tier 2 | GLM 검증 필요 |
| BM-AROUSAL | Sherlock | Arousal | Tier 2 | External annotation |
| BM-EMOTION | Emo-FilM | CPM Emotion | Tier 3 | 44 raters |

### Baseline Tasks (Demographics)

모든 데이터셋에서: **BM-SEX**, **BM-AGE**

---

## References

- **Finn et al. (2018)** Nature Communications - Mr. Bean CPM validation
- **Chen et al. (2017)** Nature Neuroscience - Sherlock
- **Baldassano et al. (2017)** Neuron - Event segmentation
- **Song et al. (2023)** eLife - SONG 데이터셋
- **Morgenroth et al. (2025)** Scientific Data - Emo-FilM
- **Nastase et al. (2021)** Scientific Data - Narratives
- **Ke et al. (2025)** PLOS Comp Bio - Sherlock arousal annotation
