# BEACON ICML 2026 Plan

> **BEACON: Benchmark for Ecological Assessment of Neural Function** (가제)
> Deadline: 2026-01-28
> Last Updated: 2025-12-23 (네이밍 업데이트)
> Status: Phase 1 (Backbone) | **Ambitious Plan** | 철학적 기반 확립

---

## Summary (TL;DR / Key Idea)

A standardized benchmark for evaluating Brain Foundation Models on ecologically valid neural data, assessing model-task suitability across hierarchical neural function (perception → affect → narrative). BEACON covers three evaluation tracks:
1. **Naturalistic** (fMRI: movie, narrative)
2. **Model-based** (computational: RL, decision-making)
3. **Electrophysiology** (ECoG/EEG: temporal dynamics)

### Key Technology / Field

**Brain Foundation Models, Ecological Validity, fMRI, ECoG/EEG, Model-based Neuroscience, Naturalistic Paradigm, Neural Function, Temporal Dynamics, Multi-task Benchmark**

---

## 핵심 요약 (1 Page)

### What
**BEACON**: Brain Foundation Model 평가를 위한 ecologically valid 벤치마크

### Why (Updated 12/22)

> **"AlphaFold가 나온 배경 > CASP 벤치마크가 있었기 때문"** - 교수님

| CASP (단백질) | BEACON (뇌) |
|--------------|----------|
| 1994년부터 2년마다 개최 | **아직 없음** |
| 명확한 평가 기준 | 각 논문이 다른 기준 사용 |
| 동일 테스트셋으로 공정 비교 | 공정한 비교 불가 |
| 2020년 AlphaFold2 혁명 | ??? |

**우리 필드의 GAP**:
- 기존 벤치마크는 task-based fMRI에 집중
- Naturalistic paradigm의 temporal dynamics 평가 부재
- **어떤 cognitive capacity를 타겟팅하는지 명확한 정의 없음**
- Foundation model들의 실제 인지 처리 능력 검증 필요

### Contribution (Updated 12/22)

1. **3-Way 모델 비교**: ROI vs Voxel vs Long-sequence
   - Brain-JEPA (ROI): 효율적, 해석 가능
   - SwiFT+Perceiver (Voxel): 공간 정보 보존
   - NeuroMamba (Long-seq): 긴 시퀀스 처리

2. **Task-specific 접근법 적합성**
   - "어떤 task에 어떤 접근법이 적합한가?"
   - 모델 경쟁이 아닌 접근법 가이드 제공

3. **Multi-dataset Benchmark**: 3개+ 대표 데이터셋

4. **Gap Analysis**: 어떤 task에서 어떤 모델이 실패하는가?

5. **(NEW) Cognitive Capacity 정의**: 뇌가 무엇을 할 수 있는지 계층적 정의

> **핵심 Insight** (12/19 발견):
> ROI vs Voxel 입력이 다르면 공정한 모델 비교 불가.
> 따라서 "모델 A vs B" 대신 "접근법별 task 적합성"이 contribution.
> 상세: [[roi-vs-voxel-insight]]

---

## 벤치마크 철학 (NEW - 12/22 팀미팅)

### 좋은 벤치마크의 조건 (CASP, GLUE에서 배우기)

1. **명확한 문제 정의**: 무엇을 측정하는가?
2. **계층적 Task 구조**: 쉬운 것 → 어려운 것 (progression)
3. **다양한 측면 평가**: 한 능력만이 아닌 여러 능력 평가
4. **재현 가능성**: 동일 조건에서 비교 가능
5. **과학적 질문 내포**: 단순 순위가 아닌 insight 제공

### 핵심 질문

> "모델이 무엇을 이해하고 있는가?"
> "기능을 단계별로 나누고 어디까지 할 수 있는지"

### 도메인 지식의 중요성

> "도메인 지식 적극 활용. 알파폴드 만든 그들도 도메인 연구자였음" - 교수님

- 심리학: 인지 기능의 계층 (perception → memory → reasoning)
- 신경과학: 뇌 영역별 기능 (sensory → association → prefrontal)
- AI: 모델 구조가 어떤 기능에 적합한가

---

## Scope

| 항목 | ICML (Core) | NeurIPS/저널 (Extended) |
|-----|-------------|------------------------|
| Paradigm | Passive Stimulus Processing | + Goal-directed tasks |
| Direction | Decoding (brain → behavior) | + Model-based |
| Modality | **fMRI only** | + ECoG |
| Coverage | Whole-brain, end-to-end | + Domain adaptation 평가 |
| Data | Naturalistic (movie, audio) | + Model-based paradigm |

---

## Task 체계 (3축 - Updated)

> 상세: [[task-taxonomy]], [[dataset-mapping]]

### 축 1: Output Type
```
Scalar → Timeseries → Event
(쉬움)    (중간)      (어려움)
```

### 축 2: Target Complexity (5-Category)
```
Demographic → Perceptual → Semantic → Affective → Narrative
(trait)       (low)        (mid)      (high)      (highest)
```

### 축 3: Cognitive Capacity (NEW - 교수님 제안)
```
Prediction → Reasoning → Prescriptive → Personalized
(기본)       (중급)       (고급)         (최고급)
```

> **3축 체계의 의미**:
> - 축1 (Output): 기술적 난이도
> - 축2 (Target): 인지적 복잡도
> - 축3 (Capacity): 모델이 갖춰야 할 능력

### 핵심 Task (Ambitious) - Easy → Hard Progression

| # | Task | Output | Target | Capacity | 데이터셋 | Priority |
|---|------|--------|--------|----------|---------|----------|
| 1 | **Sex classification** | Scalar | Demographic | Prediction | All | Must |
| 2 | **Age prediction** | Scalar | Demographic | Prediction | All | Must |
| 3 | **Story ID** | Scalar | Semantic | Prediction | Narratives | Must |
| 4 | **Surprisal tracking** | Timeseries | Semantic | Prediction | Narratives | Must |
| 5 | **Emotion tracking** | Timeseries | Affective | Reasoning | Emo-FilM | Should |
| 6 | **Arousal tracking** | Timeseries | Affective | Reasoning | Sherlock | Should |
| 7 | **Recall accuracy** | Scalar | Narrative | Reasoning | 심원목 | Could |
| 8 | **Event boundary** | Event | Narrative | Reasoning | Sherlock | Could |

---

## 데이터셋 (Updated 12/22)

> 상세: [[dataset-mapping]]

### 데이터셋 테이블 구조 (교수님 제안)

| 칼럼 | 설명 |
|------|------|
| **Brain Function** | Demo, Perceptual, Social, Affective, Memory |
| **Domain** | Listening, Visual, VR-based, Goal-directed |
| **Modality** | fMRI, EEG, ECoG |
| **Stimulus Info** | 길이, 해상도, 대사 비중, 코미디(surprise) |
| **Technical** | N수, TR, Scanner (3T/7T) |
| **Limitation** | 각 데이터의 한계점 |

### Core (ICML)

| # | 데이터셋 | Modality | Domain | Task | N | TR | 상태 |
|---|---------|----------|--------|------|---|-----|------|
| 1 | **Narratives** | fMRI | Audio | Story ID, Surprisal | 345 | 1.5s | Ready |
| 2 | **Sherlock** | fMRI | Movie | Arousal, Event | 16 | 1.5s | 조사 중 |
| 3 | **Emo-FilM** | fMRI | Movie | Emotion (CPM) | 30 | ? | 조사 중 |

### 확장 (Phase 2 / NeurIPS)

| # | 데이터셋 | Modality | Task | 상태 |
|---|---------|----------|------|------|
| 4 | Horikawa 2020 | fMRI | Emotion classification | 조사 완료 |
| 5 | 심원목 교수님 | fMRI | Recall, Narrative | 협업 필요 |
| 6 | **Hasson Lab ECoG** | ECoG | Podcast | **NEW - 보안 유의** |

### Hasson Lab ECoG 데이터 (NEW)

> **보안 주의**: 아직 공식 발표 전, 메일로 공유받은 것

- **논문**: https://www.nature.com/articles/s41597-025-05462-2
- **데이터 위치**: `/scratch/connectome/ahhyun724/DIVER/DATA/Uri_podcast/`
- **벤치마크 코드**: https://github.com/hassonlab/podcast-benchmark
- **담당**: 아현쌤 (DIVER에 연결 셋업됨)

**BEACON에서의 의미**:
1. fMRI → ECoG로 modality 확장 (Electrophysiology 트랙)
2. Temporal dynamics 검증 (ms 단위)
3. Cross-modal validation 가능

---

## 모델 (5개 - Updated)

### 3-Way Foundation Model 비교

| 모델 | 입력 | 사전학습 | 특징 | 시퀀스 처리 |
|------|------|----------|------|------------|
| **Brain-JEPA** | ROI (450) | JEPA (mask-predict) | Spatial 보존, 해석 가능 | 16배 압축 (패치) |
| **SwiFT+Perceiver** | Voxel (4D) | Contrastive + MIM | 공간 정보 보존 | 짧은 윈도우 + Perceiver |
| **NeuroMamba** | Voxel (flat) | Autoregressive | 긴 시퀀스 가능 | Mamba2 (linear) |

> 상세 비교: [[../03-Literature/brain-foundation-models-comparison]]

### Spatial vs Temporal 트레이드오프

| 접근법 | Spatial 정보 | Temporal 길이 | 적합한 Task |
|--------|-------------|---------------|-------------|
| Grid-based (SwiFT) | 보존 | 제한적 | 공간 패턴 중요한 task |
| Flat sequence (NeuroMamba) | 손실 | 긴 시퀀스 | 시간 역학 중요한 task |
| ROI (Brain-JEPA) | 압축 | 중간 | 효율성 + 해석 가능성 |

### Baselines

| 모델 | 역할 |
|------|------|
| **Ridge** | Linear baseline |
| **LSTM** | Sequence baseline |

### 가설: Model × Task 적합성

| Task | ROI (Brain-JEPA) | Voxel (SwiFT) | Long-seq (NeuroMamba) |
|------|------------------|---------------|----------------------|
| Scalar | 충분? | 과할 수도 | ? |
| Timeseries | 해상도 손실 | 짧은 윈도우 | 유리? |

---

## 기술적 이슈 (NEW - 12/22 피드백)

### TR(Repetition Time) 문제

> "SwiFT - TR에 대한 이해가 없다" - 교수님

**문제**:
- SwiFT는 4D (x, y, z, t)로 처리
- TR=0.72초 (HCP): 100 timepoints = 72초
- TR=2.0초 (다른 데이터): 100 timepoints = 200초
- 모델은 이걸 구분 못함 → temporal dynamics 학습 왜곡

**Action Plan**:
1. **단기**: TR 1~1.5초로 통일하여 테스트
2. **중기**: TR embedding 또는 resampling 전략 연구
3. **장기**: TR-aware 모델 구조 (position encoding 수정)

### Domain Adaptation 문제

**이슈**: 서로 다른 세팅(3T/7T, Siemens/GE, 다른 TR)의 데이터 통합

**접근**:
- **ICML (Core)**: 모델 × Task 적합성에 집중
- **NeurIPS (Extended)**: Domain generalization 평가 추가

---

## 실험 매트릭스

### Must Have (ICML Core)

| 데이터셋 | Task | Output | Brain-JEPA | SwiFT | NeuroMamba | Ridge | LSTM |
|---------|------|--------|------------|-------|------------|-------|------|
| All | Sex | Scalar | ✓ | ✓ | ✓ | ✓ | - |
| All | Age | Scalar | ✓ | ✓ | ✓ | ✓ | - |
| Narratives | Story ID | Scalar | ✓ | ✓ | ✓ | ✓ | - |
| Narratives | Surprisal | Timeseries | ✓ | ✓ | ✓ | ✓ | ✓ |

= **4 tasks × ~4-5 models × 3 datasets = ~48-60개 실험**

### Should Have (ICML Extended)

| 데이터셋 | Task | Output | 모델 |
|---------|------|--------|------|
| Emo-FilM | Emotion tracking | Timeseries | All |
| Sherlock | Arousal tracking | Timeseries | All |

### Could Have (NeurIPS)

| 데이터셋 | Task | Output | 모델 |
|---------|------|--------|------|
| 심원목 | Recall accuracy | Scalar | TBD |
| Sherlock | Event boundary | Event | TBD |
| Hasson ECoG | Podcast | Timeseries | TBD |

---

## 주말 로드맵 (12/19-22) - 완료 체크

### 금요일 (12/19)
- [x] Brain-JEPA 분석 완료
- [x] 경진샘 미팅
- [x] NeuroMamba 논문 분석
- [ ] SwiFT 기존 코드 복습

### 토요일 (12/20)
- [ ] BEACON 공통 인터페이스 설계
- [ ] Brain-JEPA wrapper 구현
- [ ] SwiFT+Perceiver wrapper 구현

### 일요일 (12/21)
- [x] Brain Foundation Model 비교 문서 작성
- [ ] NeuroMamba wrapper 구현
- [ ] Baseline wrappers (Ridge, LSTM)
- [ ] Narratives dataset loader
- [ ] 통합 테스트
- [x] 월요일 면담 자료 준비

### 월요일 (12/22)
- [x] 교수님 팀미팅 완료
- [x] icml-plan.md 업데이트

---

## 45일 로드맵 (Updated 12/22)

```
Phase 1 (12/15~24): Backbone 구축 ← 현재
├── Model wrappers (5개)
├── Dataset loaders (3개)
├── 공통 인터페이스
└── End-to-end smoke test

Phase 2 (12/25~1/15): 실험
├── 20개 실험 실행
├── Table 1 완성
├── Key figures
└── Gap analysis

Phase 3 (1/16~28): 논문화
├── Full draft
├── Polished figures
└── arXiv submission
```

---

## 타겟 저널 (Updated)

| 저널 | 데드라인 | 산출물 |
|------|----------|--------|
| **ICML 2026** | 2026-01-28 | Core benchmark (fMRI, 핵심 tasks) |
| **NeurIPS 2026** | 2026-04/05 | Extended (ECoG, 데이터 수집, Domain adaptation) |

> "데드라인 잡고 어떻게 산출물을 만들지는 열려있음. 고집할 것은 없음." - 교수님

---

## 이번 주 Action Items (12/22-28)

### 행정
- [ ] 과 행정실에 논자시/프로포절 데드라인 확인 (12/24)
- [ ] 위원회 교수님들께 1월 초 미팅 문의 (12/26)

### 연구
- [ ] Hasson lab ECoG 데이터 구조 파악 (아현쌤)
- [ ] CASP benchmark 구조 분석 (참고용)
- [ ] 경진쌤과 perspective 명확화 미팅

### 코딩
- [ ] Narratives 첫 실험 결과 (12/28 checkpoint)

---

## Weekly Checkpoints

| 날짜 | 체크포인트 | Go/No-Go |
|------|-----------|----------|
| ~~12/22 (월)~~ | ~~5개 모델 wrapper 동작~~ | 팀미팅 완료, 방향성 확립 |
| **12/28** | Narratives 첫 실험 결과 | 없으면 scope 축소 |
| 1/10 | Table 1 초안 | 없으면 데이터셋 축소 |
| 1/20 | Figure 완성 | 없으면 submission 연기 |

---

## Fallback Plan

| 만약 | 그러면 |
|------|--------|
| NeuroMamba 안 됨 | Brain-JEPA + SwiFT (ROI vs Voxel) |
| SwiFT 안 됨 | Brain-JEPA + Ridge (Foundation vs Baseline) |
| Timeseries 안 됨 | Scalar only |
| 데이터셋 1개만 | Narratives single-dataset benchmark |

### Minimum Viable Paper
- 2개 모델 (Brain-JEPA + SwiFT)
- 1개 데이터셋 (Narratives)
- 2개 task (Scalar + Timeseries)
- Clear gap analysis

---

## 확장 방향 (졸업논문용)

### Model-based 접근 (NEW)

> "Naturalistic에 구애받지 않아도 된다? Model-based" - 교수님

**Computational Psychiatry/Psychology**:
- Stephan 2012 Neuron 논문 (Predictive Coding?)
- Hierarchical Gaussian Filtering, RL 모델, Drift-diffusion
- **핵심**: Parameter가 interpretable

**관련 연구자**: 안우영 교수님

### ECoG 확장

- Hasson Lab 데이터로 temporal dynamics 검증
- fMRI vs ECoG cross-modal validation

### Model Interpretability (보겸 관심)

- 모델의 어떤 요인에서 어떤 task가 잘 나오는가
- 신경과학적 해석까지 연결

---

## 코드 아키텍처

> 패키지명: `beacon` (pip install beacon-benchmark)

```
beacon/
├── datasets/
│   ├── base.py          # BaseDataset
│   ├── narratives.py
│   ├── sherlock.py
│   └── emofilm.py
├── models/
│   ├── base.py          # BaseModel
│   ├── brain_jepa.py
│   ├── swift.py
│   ├── neuromamba.py
│   ├── ridge.py
│   └── lstm.py
├── tasks/
│   ├── scalar.py
│   └── timeseries.py
└── evaluation/
    └── metrics.py
```

### 핵심 인터페이스

```python
class BaseModel:
    def encode(self, x) -> (B, T, D):
        """fMRI → representation"""

    def predict_scalar(self, x) -> (B, C):
        """fMRI → scalar prediction"""

    def predict_timeseries(self, x) -> (B, T, C):
        """fMRI → timeseries prediction"""
```

---

## 관련 문서

- [[task-taxonomy]] - 2축 Task 체계
- [[dataset-mapping]] - 데이터셋 매핑
- [[roi-vs-voxel-insight]] - ROI vs Voxel 핵심 insight (12/19)
- [[../03-Literature/brain-jepa]] - Brain-JEPA 논문 요약
- [[../03-Literature/brain-jepa-code-analysis]] - Brain-JEPA 코드 분석 (12/19)
- [[../03-Literature/brain-foundation-models-comparison]] - 모델 비교 분석 (12/22)
- [[../01-Daily/2025-12-22]] - 팀미팅 노트 (12/22)

---

#beacon #icml #plan #2026 #ambitious #updated-12-24
