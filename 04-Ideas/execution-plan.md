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

#### ✅ E03b. LePetitPrinceDataset 구현 (완료: 2025-12-26)

| 항목 | 내용 |
|------|------|
| Category | Data Layer |
| Description | OpenNeuro ds003643 Le Petit Prince 로딩 |
| Deliverable | `beacon/datasets/lepetitprince.py` |
| Done 기준 | fMRI + 메타데이터 로딩 성공 |

**구현 완료:**
- 112 subjects (CN: 35, EN: 49, FR: 28)
- Language filtering, run selection 지원
- 9/9 tests passed

---

#### ✅ E04. BaseTask 인터페이스 정의 (완료: 2025-12-24)

| 항목 | 내용 |
|------|------|
| Category | Task Layer |
| Description | 모든 task의 공통 인터페이스 |
| Deliverable | `beacon/tasks/base.py` |
| Done 기준 | Scalar task가 이 인터페이스로 실행 가능 |

---

#### ✅ E05. ScalarTask 구현 (완료: 2025-12-26)

| 항목 | 내용 |
|------|------|
| Category | Task Layer |
| Description | Classification (Sex) + Regression (Age) 통합 task |
| Deliverable | `beacon/tasks/scalar.py` |
| Done 기준 | 데이터 → 예측 → metric 계산 가능 |

**구현 완료:**
- `task_type` 자동 추론 (target name 기반)
- `feature_method='mean'`: time average → flatten
- Classification: accuracy, balanced_accuracy, auroc, auprc, sensitivity, specificity
- Regression: mse, mae, correlation
- Youden's J threshold (0.5 대신 최적값)

**⚠️ 개선 필요 (E05-IMPROVE):**
- [ ] `feature_method='pca'` 추가 (현재 ~900K features 직접 입력)
- [ ] `feature_method='roi'` 추가 (Brain-JEPA 호환)

---

#### ✅ E06. BaseModel 인터페이스 정의 (완료: 2025-12-24)

| 항목 | 내용 |
|------|------|
| Category | Model Layer |
| Description | 모든 모델 래퍼의 공통 인터페이스 |
| Deliverable | `beacon/models/base.py` |
| Done 기준 | Ridge 모델 래핑 가능 |

---

#### ✅ E06b. Preprocessor 인터페이스 정의 (완료: 2025-12-26)

| 항목 | 내용 |
|------|------|
| Category | Preprocessing Layer |
| Description | 전처리 추상 클래스 + SpatialSmoother |
| Deliverable | `beacon/preprocessing/` |
| Done 기준 | CLI `--smoothing` 옵션 동작 |

**구현 완료:**
- `BasePreprocessor`: 추상 클래스
- `SpatialSmoother`: Gaussian FWHM smoothing
- CLI: `--smoothing 6.0` 옵션

**추후 확장 (Beta):**
| Model | Preprocessor | Status |
|-------|-------------|--------|
| Brain-JEPA | ROIExtractor | ⬜ |
| SwiFT-IO | VoxelNormalizer | ⬜ |
| NeuroMamba | PatchExtractor | ⬜ |

---

#### E07. Baseline Models 구현 (진행중)

| 항목 | 내용 |
|------|------|
| Category | Model Layer |
| Description | 전통적 ML baseline 래핑 |
| Deliverable | `beacon/models/baselines/` |
| Done 기준 | Scalar task에서 학습/예측 가능 |

**Baseline 목록:**
| Model | Description | Library | Status |
|-------|-------------|---------|--------|
| Ridge | Linear regression + L2 | sklearn.RidgeCV | ✅ 완료 (2025-12-26) |
| PCA + Ridge | Dimensionality reduction + Ridge | sklearn | ✅ 완료 (2025-12-26) |
| PCA + SVR | Dimensionality reduction + SVM regression | sklearn | ⬜ 대기 |
| LSTM | Sequence baseline (Timeseries용) | torch.nn | ⬜ 대기 |

**✅ Ridge 구현 완료:**
- `RidgeClassifier` + `RidgeCV` 자동 선택
- `alpha='auto'`: 내부 CV로 최적 alpha 탐색
- `StandardScaler` 적용
- `predict_proba()`: sigmoid(decision_function)

**✅ PCA+Ridge 구현 완료:**
- `n_components='auto'`: min(n_samples-1, n_features, 500)
- PCA는 training data에서만 fit (data leakage 방지)
- StandardScaler → PCA → RidgeCV 파이프라인

---

#### ✅ E08. Evaluation Engine (완료: 2025-12-26)

| 항목 | 내용 |
|------|------|
| Category | Evaluation |
| Description | CV + metric 계산 |
| Deliverable | `beacon/evaluation/engine.py` |
| Done 기준 | fold별 결과 반환 |

**구현 완료:**
- `EvaluationEngine`: 5-Fold Stratified CV (기본)
  - Classification: label 기준 stratify
  - Regression: quantile binning → stratify
- `CVResult`: fold별 결과 + mean/std 자동 계산
- `run_benchmark()`: 다중 모델 벤치마크 지원

**테스트 결과 (Sex Classification):**
- balanced_accuracy: 0.8651 +/- 0.0353
- auroc: 0.8651 +/- 0.0469

**⚠️ 추후 개선 (필요시):**
- [ ] 8:1:1 hold-out 옵션
- [ ] Leave-one-subject-out CV

---

#### ✅ E09. CLI 실행 (완료: 2025-12-26)

| 항목 | 내용 |
|------|------|
| Category | Infrastructure |
| Description | 전체 파이프라인 실행 커맨드 |
| Deliverable | `beacon/cli.py` |
| Done 기준 | 터미널에서 한 줄 실행 성공 |

**사용법:**
```bash
beacon run --task sex --model pca_ridge --dataset lepetitprince \
    --data-dir /path/to/data --language EN --n-folds 3
```

---

#### ✅ E10. eval.yaml 결과 저장 (완료: 2025-12-26)

| 항목 | 내용 |
|------|------|
| Category | Evaluation |
| Description | 평가 결과 표준 포맷 저장 |
| Deliverable | `beacon/evaluation/results.py` |
| Done 기준 | eval.yaml 파일 생성 |

**출력 예시:** `results/sex_pca_ridge_20251226_091728.yaml`

---

#### ✅ Alpha 완료 기준 (달성: 2025-12-26)

터미널에서:

```bash
beacon run --task sex --model pca_ridge --dataset lepetitprince \
    --data-dir /storage/connectome/kimbo/ds003643 --language EN
# → results/sex_pca_ridge_20251226_091728.yaml 생성!
```

**✅ Alpha 성공! eval.yaml이 생성되었고, 파이프라인 E2E 검증 완료.**

**Sex Classification 결과:**
- balanced_accuracy: 0.8651 +/- 0.0353
- auroc: 0.8651 +/- 0.0469

---

### Phase 2: Beta (확장 – 다중 데이터셋, Timeseries)

#### E11. Timeseries Task 구현 (Prosody/Linguistic)

| 항목 | 내용 |
|------|------|
| Category | Task Layer |
| Description | fMRI → prosody/linguistic 시계열 예측 |
| Deliverable | `beacon/tasks/timeseries.py` |
| Done 기준 | correlation metric 계산 가능 |

**Le Petit Prince 데이터셋 기반 타겟:**

| Target | Source | 해상도 | 설명 |
|--------|--------|--------|------|
| **f0** | prosody.csv | 10ms | 음성 피치 (Hz) - 청각 피질 |
| **intensity** | prosody.csv | 10ms | 음성 강도 (dB) |
| **logfreq** | word_information.csv | 단어별 | 단어 빈도 - 언어 처리 |

**해상도 맞춤 (R07 연계):**
```
prosody (10ms, 555K rows)
    ↓ TR 구간별 평균
fMRI (TR=2s)
```

**구현 순서:**
1. `TimeseriesTask` 클래스 구현
2. Annotation loader (prosody.csv, word_information.csv)
3. TR alignment 함수
4. (선택) HRF convolution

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

#### E16. Foundation Model Wrappers

| 항목 | 내용 |
|------|------|
| Category | Model Layer |
| Description | 5개 Foundation Model 래핑 |
| Deliverable | `beacon/models/foundation/` |
| Done 기준 | pretrained weights 로딩 + 통일된 인터페이스로 예측 가능 |

**Foundation Model 목록:**
| Model | Input | Pre-training | Source |
|-------|-------|--------------|--------|
| Brain-JEPA | ROI (450) | JEPA | GitHub 공개 |
| SwiFT-IO | Voxel 4D | Contrastive + MIM | 연구실 코드 |
| NeuroMamba | Voxel patches | Autoregressive | 연구실 코드 |
| NeuroSTORM | 4D Volume / ROI / FC matrix | MAE + Contrastive | [GitHub](https://github.com/CUHK-AIM-Group/NeuroSTORM) |
| MBBN | TBD | TBD | 확인 필요 |

> Beta에서 최소 1개, v1.0에서 전체 구현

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

#### E19. Foundation Model 전처리 구현

| 항목 | 내용 |
|------|------|
| Category | Preprocessing Layer |
| Description | 각 FM에 맞는 전처리 구현 |
| Deliverable | `beacon/preprocessing/` 하위 모듈 |
| Done 기준 | 5개 FM 모두 동일 데이터에서 실행 가능 |

**전처리 구현:**
| Preprocessor | Target Model | Implementation |
|--------------|--------------|----------------|
| ROIExtractor | Brain-JEPA | Schaefer400 + Tian50 parcellation |
| VoxelNormalizer | SwiFT-IO | MNI space, resolution 맞춤 |
| PatchExtractor | NeuroMamba | Brain-only 4D patches |
| NeuroSTORMPreprocessor | NeuroSTORM | 4D Volume / ROI / FC matrix (다중 입력 지원) |
| MBBNPreprocessor | MBBN | TBD |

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
- 5개 Foundation Model 평가 완료 (Brain-JEPA, SwiFT-IO, NeuroMamba, NeuroSTORM, MBBN)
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

### R07. Temporal Resolution Alignment 연구

| 항목 | 내용 |
|------|------|
| Question | fMRI (TR=2s)와 annotation (10ms) 해상도를 어떻게 맞추는게 최적인가? |
| Setup | 다양한 alignment 방법 비교 |
| Methods | (1) 단순 평균/다운샘플링, (2) HRF convolution + 다운샘플링, (3) 학습 기반 alignment |
| Decision | 가장 높은 correlation 달성하는 방법 채택 |
| 목적 | Timeseries task 최적 전처리 확립 |
| Trigger | E11 구현 중 |

**세부 고려사항:**
- HRF delay: ~4-6초 (2-3 TRs)
- Annotation → TR 변환: 각 TR 구간 내 평균 or peak
- fMRI → high-res 변환: interpolation (권장하지 않음)

---

### R08. ROI-based Prediction 연구

| 항목 | 내용 |
|------|------|
| Question | Whole-brain 대신 task-relevant ROI만 사용하면 성능이 올라가는가? |
| Setup | Whole-brain vs ROI-only 비교 |
| ROI 후보 | Auditory cortex (prosody), Language network (surprisal), DMN (narrative) |
| Decision | ROI-only가 whole-brain 대비 유의하게 높으면 → ROI 옵션 추가 |
| 목적 | Task별 최적 분석 전략 제공 |
| Trigger | E11 완료 후 |

**구현 필요 항목 (E19에 연결):**
- ROIExtractor preprocessor
- Parcellation 지원: Schaefer (400), Harvard-Oxford, Glasser
- CLI: `--roi auditory` 옵션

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
| Alpha | E01-E10 (E06b 포함) | CLI 동작 + eval.yaml 생성 + Preprocessor 인터페이스 |
| Beta | E11-E17 | 3 datasets + Timeseries + FM 1개 + 비교 리포트 |
| v1.0 | E18-E22 (E19 전처리 포함) | Full suite + 5 FM + Capability Report + 논문 준비 |

### Model 요약

| 구분 | Models | 구현 시점 |
|------|--------|----------|
| **Baselines** | Ridge, PCA+Ridge, PCA+SVR, LSTM | Alpha (E07) |
| **Foundation** | Brain-JEPA, SwiFT-IO, NeuroMamba, NeuroSTORM, MBBN | Beta~v1.0 (E16) |
| **전처리** | ROI, Voxel, Patch extractors | Alpha 인터페이스, v1.0 구현 (E06b, E19) |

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
