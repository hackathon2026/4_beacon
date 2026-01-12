# Emo-FilM Benchmark 구현 계획

> **Created**: 2026-01-12 (Plan Mode)
> **Status**: IN PROGRESS - Phase 2 HOLD (fMRI EDA 대기)
> **Goal**: Emo-FilM 데이터셋으로 pca_ridge, brain_jepa 모델의 sex, age, emotion timeseries prediction 벤치마크 완료

---

## 진행 상황 요약

| Phase | 상태 | 비고 |
|-------|------|------|
| Phase 1: EmoFilMDataset | ✅ 완료 | `beacon/datasets/emofilm.py` |
| Phase 2: EmotionTimeseriesTask | ⏸️ HOLD | Temporal alignment 이슈 발견 |
| Phase 3: W&B 연동 | ✅ 완료 | PRD 기반 naming/tagging |
| Phase 4: Brain-JEPA 전략 | 🔄 부분 완료 | scratch, ft 구현됨, lpft 미완 |
| Phase 5: 실험 스크립트 | 🔄 부분 완료 | scalar 완료, timeseries 수정 필요 |
| Phase 6: 결과 테이블 | ❌ 미시작 | - |

### 발견된 Critical Issue

**Temporal Mismatch** (fMRI EDA로 확인 필요):
- fMRI: 528 TRs (686.4초)
- Annotation: 490초
- Pre-rest offset: ~94초 (events 파일 분석)
- 현재 코드가 offset 미적용 → ~28% 데이터 오염

**다음 단계**: fMRI EDA 완료 후 정확한 offset 확인 → Phase 2 재개

---

## Phase 1: EmoFilMDataset 구현 ✅

### 1.1 데이터셋 클래스 생성

**파일**: `beacon/datasets/emofilm.py`

```python
@Registry.register_dataset("emofilm")
class EmoFilMDataset(BaseDataset):
    """Emo-FilM dataset (ds004892)"""
```

**핵심 정보**:
- fMRI: `/storage/bigdata/Emo-FilM/brain_data/derivatives/preprocessing/sub-S01~S30/`
- TR: 1.3초
- 피험자: 30명 (Female 18, Male 12)
- Annotation: `/storage/bigdata/Emo-FilM/annotations/derivatives/`
- 50개 emotion 변수 (CPM 6 domains)

**구현된 메서드**:
- `__init__()`: data_dir, films 선택, expand_films 옵션
- `__getitem__()`: fMRI + metadata (age, sex, film)
- `load_annotation()`: 50개 emotion timeseries 로드
- `get_emotion_annotation()`: TR에 align된 emotion 반환 (⚠️ offset 수정 필요)

### 1.2 configs/datasets/emofilm.yaml

```yaml
data_dir: /storage/bigdata/Emo-FilM/brain_data
tr: 1.3
n_subjects: 30
films: [AfterTheRain, BigBuckBunny, Sintel, ...]
```

---

## Phase 2: EmotionTimeseriesTask 구현 ⏸️ HOLD

### 2.1 기존 TimeseriesTask 확장

**파일**: `beacon/tasks/emofilm_emotion.py` (생성됨)

**구현된 기능**:
- 50개 emotion 변수 중 선택 가능
- Domain별 그룹핑 (CPM_DOMAINS)
- HRF 보정 옵션 (shift/convolve) - TimeseriesTask에서 재사용
- Enhanced evaluation metrics (segment_corr 추가)

**출력 형태**:
- 단일 emotion: `y.shape = (n_trs,)`
- 다중 emotion: `y.shape = (n_trs, n_emotions)`

### 2.2 도메인별 대표 6개 emotion 선택

| Domain | 대표 변수 | 선택 근거 |
|--------|----------|----------|
| **Appraisal** | PleasantSelf | 긍정 평가의 핵심, Good과 r=0.83 |
| **Motor Expression** | Smile | 관찰 가능한 표현 반응 |
| **Motivation** | Attention | 접근/회피 동기 대표 |
| **Feeling** | Good | Valence 핵심 (PC1 44% 설명) |
| **Physiological** | Alert | 각성 수준 대표 |
| **Discrete Emotion** | Happiness | 기본 감정 중 가장 명확한 신경 상관 |

**구현**: `BENCHMARK_EMOTIONS = ['PleasantSelf', 'Smile', 'Attention', 'Good', 'Alert', 'Happiness']`

### 2.3 EDA 리포트 기반 Task 설계

| Task 유형 | 타겟 | 난이도 | 메트릭 | 예상 성능 |
|-----------|------|--------|--------|----------|
| **Binary Classification** | Good vs Bad | Easy | Balanced Acc | 높음 (r=-0.83 분리) |
| **Regression** | Valence (PC1) | Easy | Correlation | PCA:0.4-0.5, FM:0.6-0.7 |
| **Regression** | Arousal (PC2) | Medium | Correlation | PCA:0.3-0.4, FM:0.5-0.6 |
| **4-class Classification** | Happy/Sad/Fear/Anger | Medium | Balanced Acc | PCA:0.35-0.45, FM:0.50-0.60 |
| **Multi-target Regression** | 6 domain 평균 | Hard | Mean Corr | - |

### 2.4 전처리 권장사항 (EDA 기반)

1. **시간적 평활화**: 높은 자기상관 (lag 10초에서도 r > 0.5)
2. **차원 축소**: PC 3-5개 사용 시 60-70% 분산 보존
3. **HRF 보정**: 기존 TimeseriesTask의 'convolve' 방식 적용

### 2.5 ⚠️ Temporal Alignment Issue

**문제**: fMRI에 pre/post rest 기간이 포함되어 있음
```
Pre-rest:  ~94초 (72 TRs)  <- annotation 없음
Film:      가변 (~490초)   <- annotation 있음
Post-rest: ~90초           <- annotation 없음
```

**현재 상태**:
- `get_emotion_annotation()` 수정됨 (pre_rest_seconds 파라미터 추가)
- `EmotionTimeseriesTask._load_and_align_emotion()` 연동 필요

**TODO** (fMRI EDA 후):
- [ ] 영화별 pre-rest offset 검증
- [ ] EmotionTimeseriesTask 업데이트
- [ ] fMRI truncation 로직 추가

---

## Phase 3: W&B 연동 ✅

### 3.1 wandb 로깅 구현

**파일**: `scripts/run_benchmark_emofilm.py`

**PRD 기반 Naming Convention**:
```
{model}_{input}_{dataset}_{output_type}-{complexity}_{strategy}
예: brain_jepa_roi_emofilm_ts-aff_ft
```

**Tag Categories**:
- Model type: baseline, foundation
- Architecture: arch:predictive, arch:multiscale
- Input: input:roi, input:voxel
- Output: output:scalar, output:timeseries
- Complexity: complexity:demographic, complexity:affective
- Strategy: strategy:ft, strategy:scratch

### 3.2 configs/wandb.yaml

```yaml
api_key: "wandb_v1_..."  # gitignore에 추가됨
project: "beacon"
entity: "snu-connectome"
```

**W&B Dashboard**: https://wandb.ai/snu-connectome/beacon

---

## Phase 4: Brain-JEPA 학습 전략 구현 🔄

### 4.1 학습 전략 정의

| 전략 | 설명 | 구현 상태 |
|------|------|----------|
| **scratch** | 랜덤 초기화 | ✅ 구현됨 |
| **baseline** | PCA Ridge | ✅ 구현됨 |
| **ft** | Fine-tuning | ✅ 구현됨 |
| **lp-ft** | Linear Probe → Fine-tune | ❌ 미구현 |

### 4.2 LP-FT 구현 (TODO)

**파일**: `scripts/run_benchmark_lpft.py` (미생성)

- Stage 1: 20 epochs, encoder frozen, LR=1e-3
- Stage 2: 30 epochs, encoder unfrozen, LR=1e-4

---

## Phase 5: 실험 실행 스크립트 🔄

### 5.1 구현된 스크립트

- `scripts/run_benchmark_emofilm.py` - 메인 벤치마크 스크립트
- `scripts/slurm_emofilm_ts_test.sh` - Timeseries 테스트
- `scripts/slurm_emofilm_scalar_test.sh` - Scalar 테스트

### 5.2 Task 지원 현황

| Task | PCA Ridge | BrainJEPA | 상태 |
|------|-----------|-----------|------|
| sex | ✅ | ✅ | 테스트 중 |
| age | ✅ | ✅ | 테스트 중 |
| emotion_good (scalar) | ✅ | ✅ | Deprecated |
| emotion_ts_good (timeseries) | ❌ | ✅ | HOLD |

---

## Phase 6: 결과 테이블 생성 ❌

### 6.1 예상 결과 테이블 형식

| Task | Metric | PCA Ridge | Scratch | FT | LP-FT |
|------|--------|-----------|---------|-----|-------|
| Sex | Bal. Acc | ? | ? | ? | ? |
| Age | MAE | ? | ? | ? | ? |
| Emotion (Good) | Correlation | ? | ? | ? | ? |

### 6.2 시각화 (TODO)

- `scripts/generate_emofilm_results_table.py`
- W&B 자동 대시보드

---

## 구현 순서 (Dependency Order)

```
1. EmoFilMDataset (Phase 1)          ✅
   ↓
2. EmotionTimeseriesTask (Phase 2)   ⏸️ HOLD
   ↓
3. W&B 연동 (Phase 3)                ✅
   ↓
4. LP-FT 스크립트 (Phase 4.2)        ❌
   ↓
5. 1 epoch 테스트 실행               🔄 진행 중
   ↓
6. Full 실험 제출                    ❌
   ↓
7. 결과 테이블 생성 (Phase 6)        ❌
```

---

## 파일 생성/수정 목록

### 생성됨 ✅
- `beacon/datasets/emofilm.py`
- `beacon/tasks/emofilm_emotion.py`
- `scripts/run_benchmark_emofilm.py`
- `configs/wandb.yaml`

### 미생성 ❌
- `configs/datasets/emofilm.yaml`
- `scripts/run_benchmark_lpft.py`
- `scripts/submit_emofilm_benchmark.sh`
- `scripts/generate_emofilm_results_table.py`

---

## 결정 사항

| 항목 | 결정 |
|------|------|
| **Emotion task** | 도메인별 대표 6개 |
| **LP-FT 구현** | 별도 스크립트 |
| **W&B API Key** | configs/wandb.yaml (gitignore) |
| **Timeseries metrics** | correlation, segment_corr, r_squared |
| **Multi-task 50개** | 비권장 (6개 또는 PCA 기반 권장) |

---

## 예상 Job 수

- Sex: pca_ridge(1) + brainjepa(3전략) = **4개**
- Age: pca_ridge(1) + brainjepa(3전략) = **4개**
- Emotion 6개: pca_ridge(6) + brainjepa_ft(6) = **12개**
- **Total: 20개 Job**

---

## 관련 문서

- EDA 리포트: `docs/datasets/emofilm/emofilm-emotion-eda-comprehensive.md`
- Temporal alignment: `docs/datasets/emofilm/temporal-alignment-plan.md`
- Brain-JEPA 분석: `docs/analysis/2026-01-11-brainjepa-finetuning-strategies.md`
