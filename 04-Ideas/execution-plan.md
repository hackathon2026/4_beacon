# BEACON – Unified Execution Plan

> **(Dual-Lane Integrated, Developer-Friendly Version)**
>
> **BEACON**: Benchmark for Ecological Assessment of Cognitive/Neural Function
> Version: 1.2 (Lab Internal)
> Last updated: 2025-12-24
> Based on: PRD v2.1 + Dual-Lane framework
> 운영 모드: **랩 내부 연구용** (CLI 기반, 서버 없음)

---

## 0. 이 문서는 무엇을 위한 문서인가

이 문서는 BEACON 프로젝트를 실제로 **"진행하기 위해"** 쓰는 실행계획 문서다.

**이 문서를 읽고 나면 다음 질문에 답할 수 있어야 한다:**

- 지금 무엇을 만들어야 하는가?
- 어떤 것은 고정이고, 어떤 것은 실험 대상인가?
- 개발자는 어디까지 책임지면 되는가?
- 연구(논문)는 어디서부터 시작되는가?

**핵심 원칙은 단 하나다:**

> **구현은 흔들리지 않게,**
> **해석과 주장은 실험으로 검증한다.**

이를 위해 이 문서는 작업을 **두 개의 레인(Lane)**으로 나눈다.

---

## 1. Dual-Lane 구조 개요

### 1.1 Execution Lane (구현 레인, PRD-fixed)

**목적:** 연구가 돌아가기 위한 시스템을 만든다

**성격:**
- 반드시 구현
- 코드/시스템으로 고정
- "틀리면 다시 만들 필요 없음"

**대상:**
- 데이터 로더
- 태스크/모델 인터페이스
- 평가 파이프라인
- CLI, 결과 포맷

👉 **개발자가 집중하는 영역**

---

### 1.2 Research Lane (연구 레인, Hypothesis-driven)

**목적:** 과학적 주장과 논문 근거를 만든다

**성격:**
- 실패 가능
- 결과에 따라 폐기/수정 가능
- "틀릴 가능성 자체가 정보"

**대상:**
- metric 타당성
- task 의미성
- 모델 비교 해석
- taxonomy 검증

👉 **연구자가 집중하는 영역**

---

### 1.3 가장 중요한 규칙 (반드시 기억)

| 규칙 | 설명 |
|------|------|
| 모든 작업은 **하나의 레인에만** 속한다 | 중복 금지 |
| Research 결과는 Execution 구현을 **즉시 바꾸지 않는다** | 구현 안정성 보장 |
| 구현 변경이 필요하면 → **다음 Phase의 Execution Task로 승격** | 계획적 변경 |

---

## 2. 이 문서를 실제로 어떻게 쓰는가 (중요)

이 문서는 **"계획 설명서"가 아니라 "운영 기준표"**다.

### 실제 사용법

**1. Execution Lane만 보고**
- 이번 주 / 이번 달에 만들 것 체크

**2. Research Lane은**
- "지금 당장 구현에 영향 주지 않는 실험"으로만 운영

**3. 매 Phase(Alpha / Beta / v1.0) 끝날 때:**
- Execution: Done / Not Done
- Research: 무엇을 배웠는지 1줄 요약

---

## 3. Phase별 Execution Plan (고정 구현)

아래는 개발자가 **그대로 따라가면 되는** 실행계획이다.

---

### Phase 1: Alpha (MVP – 반드시 돌아가야 함)

#### ✅ E01. 프로젝트 기본 구조 생성 (완료: 2025-12-24)

| 항목 | 내용 |
|------|------|
| Category | Infrastructure |
| Description | Python 패키지 구조 생성 (beacon/, tests/, configs/) |
| Deliverable | `pyproject.toml`, 패키지 import 가능 |
| Done 기준 | `pip install -e .` 성공 |

---

#### ✅ E02. BaseDataset 인터페이스 정의 (완료: 2025-12-24)

| 항목 | 내용 |
|------|------|
| Category | Data Layer |
| Description | 모든 데이터셋의 공통 추상 클래스 |
| Deliverable | `beacon/datasets/base.py` |
| Done 기준 | NarrativesDataset이 이 인터페이스를 구현 가능 |

---

#### E03. NarrativesDataset 구현

| 항목 | 내용 |
|------|------|
| Category | Data Layer |
| Description | OpenNeuro Narratives fMRI 로딩 |
| Deliverable | `beacon/datasets/narratives.py` |
| Done 기준 | fMRI + 메타데이터 로딩 성공 |

---

#### ✅ E04. BaseTask 인터페이스 정의 (완료: 2025-12-24)

| 항목 | 내용 |
|------|------|
| Category | Task Layer |
| Description | 모든 task의 공통 인터페이스 |
| Deliverable | `beacon/tasks/base.py` |
| Done 기준 | Scalar task가 이 인터페이스로 실행 가능 |

---

#### E05. Scalar Task 1개 구현 (Sex 또는 Age)

| 항목 | 내용 |
|------|------|
| Category | Task Layer |
| Description | 첫 end-to-end 테스트용 task |
| Deliverable | `beacon/tasks/scalar.py` |
| Done 기준 | 데이터 → 예측 → metric 계산 가능 |

---

#### ✅ E06. BaseModel 인터페이스 정의 (완료: 2025-12-24)

| 항목 | 내용 |
|------|------|
| Category | Model Layer |
| Description | 모든 모델 래퍼의 공통 인터페이스 |
| Deliverable | `beacon/models/base.py` |
| Done 기준 | Ridge 모델 래핑 가능 |

---

#### E07. Ridge Baseline 구현

| 항목 | 내용 |
|------|------|
| Category | Model Layer |
| Description | scikit-learn Ridge 래핑 |
| Deliverable | `beacon/models/ridge.py` |
| Done 기준 | Scalar task에서 학습/예측 가능 |

---

#### E08. Evaluation Engine (기본)

| 항목 | 내용 |
|------|------|
| Category | Evaluation |
| Description | CV + metric 계산 |
| Deliverable | `beacon/evaluation/engine.py` |
| Done 기준 | fold별 결과 반환 |

---

#### E09. CLI 실행 (beacon run)

| 항목 | 내용 |
|------|------|
| Category | Infrastructure |
| Description | 전체 파이프라인 실행 커맨드 |
| Deliverable | `beacon/cli.py` |
| Done 기준 | 터미널에서 한 줄 실행 성공 |

---

#### E10. eval.yaml 결과 저장

| 항목 | 내용 |
|------|------|
| Category | Evaluation |
| Description | 평가 결과 표준 포맷 저장 |
| Deliverable | `beacon/evaluation/results.py` |
| Done 기준 | eval.yaml 파일 생성 |

---

#### ✅ Alpha 완료 기준 (아주 중요)

터미널에서:

```bash
beacon run --benchmark BM-SEX --model ridge --dataset narratives
```

**이 명령이 에러 없이 끝나고 `eval.yaml`이 생기면 Alpha 성공.**

---

### Phase 2: Beta (확장 – 다중 데이터셋, Timeseries)

#### E11. Timeseries Task 구현 (Surprisal)

| 항목 | 내용 |
|------|------|
| Category | Task Layer |
| Description | fMRI → surprisal 시계열 예측 |
| Deliverable | `beacon/tasks/timeseries.py` |
| Done 기준 | correlation metric 계산 가능 |

---

#### E12. Temporal Metrics 구현

| 항목 | 내용 |
|------|------|
| Category | Evaluation |
| Description | correlation, temporal_mse, peak_f1 |
| Deliverable | `beacon/evaluation/metrics.py` 확장 |
| Done 기준 | Timeseries task에서 3개 metric 모두 계산 |

---

#### E13. SherlockDataset 구현

| 항목 | 내용 |
|------|------|
| Category | Data Layer |
| Description | OpenNeuro ds001132 로딩 |
| Deliverable | `beacon/datasets/sherlock.py` |
| Done 기준 | fMRI + event boundary annotation 로딩 |

---

#### E14. EmoFilMDataset 구현

| 항목 | 내용 |
|------|------|
| Category | Data Layer |
| Description | OpenNeuro ds004892 로딩 |
| Deliverable | `beacon/datasets/emofilm.py` |
| Done 기준 | fMRI + 50-item emotion annotation 로딩 |

---

#### E15. EmotionTask 구현 (Timeseries)

| 항목 | 내용 |
|------|------|
| Category | Task Layer |
| Description | fMRI → emotion 시계열 예측 |
| Deliverable | `beacon/tasks/timeseries.py` 확장 |
| Done 기준 | EmoFilM에서 emotion tracking 가능 |

---

#### E16. Foundation Model Wrapper 1개

| 항목 | 내용 |
|------|------|
| Category | Model Layer |
| Description | Brain-JEPA 또는 SwiFT 래핑 |
| Deliverable | `beacon/models/wrappers/brain_jepa.py` |
| Done 기준 | pretrained weights 로딩 + 예측 가능 |

---

#### E17. Comparison Report 생성기

| 항목 | 내용 |
|------|------|
| Category | Presentation |
| Description | 여러 모델 비교 Markdown 리포트 생성 |
| Deliverable | `beacon/evaluation/report.py`, `beacon report` CLI |
| Done 기준 | `beacon report --models ridge swift` → comparison.md 생성 |

---

#### ✅ Beta 완료 기준

- 3개 데이터셋 로딩 가능 (Narratives, Sherlock, EmoFilM)
- 2개 task 유형 동작 (Scalar, Timeseries)
- 2개 모델 비교 가능 (Ridge, Foundation Model 1개)
- 비교 리포트 (Markdown) 생성 가능

---

### Phase 3: v1.0 (논문 제출 – Full Suite)

#### E18. EventTask 구현

| 항목 | 내용 |
|------|------|
| Category | Task Layer |
| Description | fMRI → sparse event 예측 (event boundary) |
| Deliverable | `beacon/tasks/event.py` |
| Done 기준 | Sherlock event boundary detection 가능 |

---

#### E19. 추가 Foundation Model Wrappers

| 항목 | 내용 |
|------|------|
| Category | Model Layer |
| Description | SwiFT, NeuroMamba 래핑 |
| Deliverable | `beacon/models/wrappers/swift.py`, `neuromamba.py` |
| Done 기준 | 3개 FM 모두 동일 인터페이스로 실행 가능 |

---

#### E20. Capability Report 생성기

| 항목 | 내용 |
|------|------|
| Category | Presentation |
| Description | 모델별 Cognitive Profile 자동 생성 |
| Deliverable | `beacon/evaluation/report.py` |
| Done 기준 | Markdown/PDF 리포트 자동 생성 |

---

#### E21. ISC Noise Ceiling 계산

| 항목 | 내용 |
|------|------|
| Category | Evaluation |
| Description | 데이터셋별 ISC 사전 계산 |
| Deliverable | `beacon/evaluation/isc.py` |
| Done 기준 | 정규화된 성능 (score / ISC) 계산 가능 |

---

#### E22. 전체 Benchmark Suite 통합

| 항목 | 내용 |
|------|------|
| Category | Integration |
| Description | 6개 task 모두 한 번에 실행 |
| Deliverable | `beacon run --suite full` 명령어 |
| Done 기준 | Table 1 (Model × Task × Dataset) 자동 생성 |

---

#### ✅ v1.0 완료 기준

- 6개 Task 모두 동작 (Sex, Age, Story ID, Surprisal, Emotion, Event)
- 3개+ Foundation Model 평가 완료
- Table 1 완성
- Capability Report 자동 생성 (Markdown)
- GitHub 공개 + 문서화
- **논문 제출 준비 완료**

---

## 4. Research Lane Plan (구현과 분리된 실험)

아래는 **논문과 직결되는 실험**들이며,
Execution이 끝난 뒤 **또는 병렬로** 수행한다.

---

### R01. Baseline 성능 검증

| 항목 | 내용 |
|------|------|
| Question | Ridge로 Sex 예측이 가능한가? |
| Setup | Narratives + Sex + Ridge + 5-fold CV |
| Decision | Accuracy > 0.7 → baseline 유효 |
| 목적 | "벤치마크가 작동한다"는 최소 증거 |
| Trigger | Alpha 완료 후 |

---

### R02. Timeseries Task 가능성 검증

| 항목 | 내용 |
|------|------|
| Question | fMRI로 시계열 타깃 예측이 가능한가? |
| Setup | Narratives + Surprisal + Ridge + correlation |
| Decision | r > 0.2 → Timeseries task 채택 |
| 목적 | Temporal task의 존재 이유 확보 |
| Trigger | E11 완료 후 |

---

### R03. Task 유형별 모델 차이 검증

| 항목 | 내용 |
|------|------|
| Question | Scalar 잘하는 모델 ≠ Timeseries 잘하는 모델인가? |
| Setup | 동일 모델로 Scalar vs Timeseries 비교 |
| Decision | 순위 차이 존재 → taxonomy 근거 확보 |
| 목적 | 2-Axis 논문의 핵심 주장 준비 |
| Trigger | Beta 완료 후 |

---

### R04. Foundation Model 우위 검증

| 항목 | 내용 |
|------|------|
| Question | Brain-JEPA/SwiFT가 Ridge보다 유의하게 우수한가? |
| Setup | 동일 task에서 Ridge vs FM 비교 |
| Decision | 평균 성능 차이 > 10% AND p < 0.05 |
| 목적 | FM의 가치 입증 또는 "왜 안 되는가" 분석 |
| Trigger | E16 완료 후 |

---

### R05. Model-Task 적합성 분석

| 항목 | 내용 |
|------|------|
| Question | 특정 모델이 특정 task에 더 적합한가? |
| Setup | 모델 × Task 매트릭스 분석 |
| Decision | 상호작용 효과 유의 → Capability Report 근거 |
| 목적 | "어떤 모델을 언제 쓰는가" 가이드 제공 |
| Trigger | v1.0 직전 (전체 결과 필요) |

---

### R06. Cross-Dataset 일반화

| 항목 | 내용 |
|------|------|
| Question | 한 데이터셋에서의 순위가 다른 데이터셋에서도 유지되는가? |
| Setup | 동일 task를 여러 데이터셋에서 평가 |
| Decision | Spearman 순위 상관 > 0.7 → 일반화 성립 |
| 목적 | 벤치마크 신뢰도 확보 |
| Trigger | E14, E15 완료 후 |

---

## 5. Execution Flow (한눈에 보기)

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   Phase 1: Alpha                                                │
│   ──────────────                                                │
│                                                                 │
│   E01 → E02 → E03 ─────┬──→ E04 → E05 ────┐                    │
│                        │                   │                    │
│   E06 → E07 ───────────┴───────────────────┼──→ E08 → E09 → E10│
│                                            │                    │
│                                            ▼                    │
│                                      [Alpha Done]               │
│                                            │                    │
│                                            ▼                    │
│                                     R01 (Baseline)              │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   Phase 2: Beta                                                 │
│   ─────────────                                                 │
│                                                                 │
│   E11 (Surprisal) ────────────────────┐                        │
│   E12 (Metrics) ──────────────────────┤                        │
│   E13 (Sherlock) ─────────────────────┼──→ E17 (Streamlit)     │
│   E14 (EmoFilM) → E15 (Emotion) ──────┤                        │
│   E16 (FM Wrapper) ───────────────────┘                        │
│                                            │                    │
│                                            ▼                    │
│                                      [Beta Done]                │
│                                            │                    │
│                                            ▼                    │
│                              R02, R03, R04, R06                 │
│                                                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   Phase 3: v1.0                                                 │
│   ─────────────                                                 │
│                                                                 │
│   E18 (Event) ────────────────────────┐                        │
│   E19 (More FM) ──────────────────────┼──→ E22 (Full Suite)    │
│   E20 (Report) ───────────────────────┤                        │
│   E21 (ISC) ──────────────────────────┘                        │
│                                            │                    │
│                                            ▼                    │
│                                      [v1.0 Done]                │
│                                            │                    │
│                                            ▼                    │
│                                     R05 (Final)                 │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 6. Quick Reference

### Execution Lane 요약

| Phase | Tasks | 핵심 산출물 |
|-------|-------|-------------|
| Alpha | E01-E10 | CLI 동작 + eval.yaml 생성 |
| Beta | E11-E17 | 3 datasets + Timeseries + 비교 리포트 |
| v1.0 | E18-E22 | Full suite + Capability Report + 논문 준비 |

### Research Lane 요약

| ID  | Question        | Decision Rule | Trigger    |
| --- | --------------- | ------------- | ---------- |
| R01 | Baseline 유효?    | Acc > 0.7     | Alpha 후    |
| R02 | Timeseries 가능?  | r > 0.2       | E11 후      |
| R03 | Task별 모델 차이?    | 순위 다름         | Beta 후     |
| R04 | FM 우위?          | 차이 > 10%      | E16 후      |
| R05 | Model-Task fit? | 상호작용 유의       | v1.0 전     |
| R06 | 일반화?            | 순위 상관 > 0.7   | E14, E15 후 |

---

## 7. Fallback Scenarios

| 상황 | 대응 |
|------|------|
| Alpha 실패 | Narratives 로딩만 완료해도 가치 있음. CLI 없이 script로 대체 |
| Timeseries 불가 (R02 실패) | Scalar only 벤치마크로 scope 축소 |
| FM 우위 없음 (R04 실패) | "왜 안 되는가" 분석으로 논문 방향 전환 |
| Event task 불가 | Scalar + Timeseries만으로 v1.0 가능 |

---

## 8. Related Documents

- [[prd]] - Product Requirements Document (v2.0)
- [[task-taxonomy]] - 2-Axis Task Taxonomy
- [[dataset-mapping]] - Dataset-Task Mapping

---

#beacon #execution-plan #dual-lane #developer-friendly
