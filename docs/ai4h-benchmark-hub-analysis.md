# AI4H Benchmark Hub 분석 및 BEACON 적용 방안

> 작성일: 2025-12-23
> 목적: 은세 선생님의 AI4H Benchmark Hub 분석 및 BEACON 차용 전략 도출

---

## 1. AI4H Benchmark Hub 개요

**GitHub**: https://github.com/allison-eunse/ai4h-inspired-fm-benchmark-hub
**웹사이트**: https://allison-eunse.github.io/ai4h-inspired-fm-benchmark-hub/

### 1.1 핵심 철학

> "Local evaluation with standardized result reporting"

- **모델/코드는 사용자 머신에 남음** (프라이버시 보장)
- **결과(eval.yaml)만 제출** → 자동 리더보드 업데이트
- ITU/WHO FG-AI4H 표준 준수

### 1.2 기술 아키텍처

```
[User Machine - Private]
    │
    ├─ pip install fmbench
    ├─ Wrap model (simple interface)
    ├─ Run benchmarks locally
    └─ Submit only eval.yaml
         │
         ▼
[Leaderboard Server - Public]
    ├─ GitHub Actions: 자동 검증
    ├─ MkDocs: 리더보드 빌드
    └─ GitHub Pages: 웹사이트 호스팅
```

### 1.3 프로젝트 구조

```
ai4h-inspired-fm-benchmark-hub/
├── benchmarks/     # 벤치마크 정의 YAML
├── datasets/       # 데이터셋 메타정보
├── evals/          # 평가 결과 YAML
├── reports/        # 마크다운 리포트
├── fmbench/        # Python 패키지 (CLI)
├── site/           # MkDocs 웹사이트 소스
├── scripts/        # 유틸리티 스크립트
├── tests/          # 테스트 코드
└── toy_data/       # 테스트용 synthetic 데이터
```

### 1.4 CLI 명령어

| 명령어 | 기능 |
|--------|------|
| `list-suites` | 테스트 스위트 목록 |
| `list-benchmarks` | 벤치마크 정의 목록 |
| `run` | 벤치마크 실행 (핵심) |
| `build-leaderboard` | 리더보드 마크다운 생성 |
| `generate-toy-data` | 테스트 데이터 생성 |
| `run-robustness` | Robustness 평가 |
| `download-weights` | 모델 가중치 다운로드 |

### 1.5 도메인 커버리지

| 도메인 | Task | 상태 |
|--------|------|------|
| **Genomics** | DNA Promoter/Enhancer, Cell Type | 활성 |
| **Brain Imaging** | fMRI Classification, Reconstruction | 초기 (Toy 데이터) |

### 1.6 평가 대상 모델 (fMRI)

- **BrainLM** - Transformer 기반
- **Brain-JEPA** - JEPA 기반 (ROI)
- **SWIFT** - 4D Swin Transformer (Voxel)
- Baseline (Random/Majority)

→ **BEACON 타겟과 정확히 일치!**

---

## 2. AI4H Hub 강점

### 2.1 YAML 기반 설정 시스템

```yaml
# benchmarks/BM-TOY-CLASS.yaml
benchmark_id: BM-TOY-CLASS
name: "Toy Classification"
domain: Neurology
task_type: Classification
primary_metric: AUROC
```

**장점**: 새 벤치마크 추가가 코드 수정 없이 가능

### 2.2 Robustness Testing Framework

| Probe | 설명 |
|-------|------|
| channel_dropout | 채널 일부 제거 |
| gaussian_noise | 노이즈 추가 |
| line_interference | 라인 간섭 |
| channel_permutation | 채널 순서 섞기 |
| temporal_shift | 시간 이동 |

→ rAUC (robustness Area Under Curve) 계산

### 2.3 자동화된 파이프라인

1. GitHub Issue로 결과 제출
2. Bot이 자동 검증
3. 리더보드 자동 빌드 (2-3분)

### 2.4 Performance Tiers

| Score Range | Rating | Suitable For |
|-------------|--------|--------------|
| ≥ 0.90 | Excellent | Clinical pilots |
| 0.80-0.89 | Good | Validation studies |
| 0.70-0.79 | Fair | Research only |
| < 0.70 | Developing | Early research |

### 2.5 기술 스택

| 레이어 | 기술 |
|--------|------|
| Package | Python (fmbench) |
| Config | YAML |
| Results | YAML (eval.yaml) |
| Docs | MkDocs-Material |
| Hosting | GitHub Pages |
| CI/CD | GitHub Actions |

---

## 3. AI4H Hub 약점/한계

### 3.1 Scalar Task만 지원

- 현재: Classification, Reconstruction
- **Timeseries, Event task 없음!**
- "Brain Time-Series Modeling" = 빈 칸

### 3.2 Naturalistic Paradigm 부재

- fMRI 벤치마크가 있지만 Toy 데이터만
- **실제 naturalistic stimuli (movie, audio) 없음**

### 3.3 Task Complexity 구분 없음

- 모든 task가 동일 레벨
- "어떤 task가 더 어려운가" 정의 없음

### 3.4 Time-aligned Target 부재

- Surprisal, Emotion rating 같은 temporal target 없음
- 대부분 static binary label

### 3.5 Model Comparison 한계

- ROI vs Voxel 비교 관점 없음
- 입력 형태에 따른 적합성 분석 없음

### 3.6 시각화 미흡

- Training curve 실시간 표시 없음
- WandB 수준에 미달

---

## 4. BEACON vs AI4H Hub 비교

| 측면 | AI4H Hub | BEACON (우리) |
|------|----------|------------|
| **범위** | Genomics + fMRI (Healthcare 전반) | fMRI 특화 (Naturalistic) |
| **Task 유형** | Scalar (Classification) only | **Scalar + Timeseries + Event** |
| **Task 복잡도** | 단일 레벨 | **2-axis 계층** (Output × Target) |
| **데이터** | Toy data + 일부 실데이터 | **Narratives, Sherlock 실데이터** |
| **Paradigm** | Rest-state / Task-based | **Naturalistic** |
| **Target** | Binary label | **Time-aligned** (surprisal, emotion) |
| **모델 비교** | 동일 task 성능 비교 | **ROI vs Voxel 접근법 비교** |
| **표준** | ITU/WHO FG-AI4H | 학술 (ICML) |
| **기술 스택** | CLI + MkDocs | CLI + Streamlit |

---

## 5. BEACON가 차용해야 할 것

### 5.1 반드시 가져올 것 (Must Have)

| 항목 | AI4H 방식 | BEACON 적용 |
|------|-----------|----------|
| **Config 시스템** | YAML 파일 | 동일 채택 |
| **결과 포맷** | eval.yaml | 호환 스키마 유지 |
| **CLI 패턴** | `fmbench run` | `nbb run` |
| **자동화** | GitHub Actions | 채택 |

### 5.2 YAML Config 예시 (BEACON 버전)

```yaml
# configs/datasets/narratives.yaml
dataset_id: DS-NARRATIVES
name: "Narratives (Nastase et al. 2021)"
modality: fMRI
paradigm: naturalistic  # AI4H에 없는 것
n_subjects: 345
tr_seconds: 1.5
data_path: "${DATA_ROOT}/ds002345"
annotations:
  - surprisal
  - word_onset
```

```yaml
# benchmarks/BM-NARRATIVES-SURPRISAL.yaml
benchmark_id: BM-NARRATIVES-SURPRISAL
name: "Surprisal Prediction"
output_type: timeseries      # AI4H에 없는 것!
target_complexity: semantic  # AI4H에 없는 것!
primary_metric: correlation
secondary_metrics:
  - temporal_mse
  - peak_f1               # BEACON 고유
datasets:
  - DS-NARRATIVES
```

### 5.3 eval.yaml 호환 스키마

```yaml
# evals/BM-NARRATIVES-SURPRISAL-ridge-20251226.yaml
schema_version: "1.0"
compatible_with:              # 호환성 명시
  - ai4h-fmbench
  - nbb
experiment_id: "ridge_surprisal_20251226"
benchmark_id: "BM-NARRATIVES-SURPRISAL"
model_id: "ridge_baseline"
metrics:
  correlation: 0.38
  temporal_mse: 0.15
  peak_f1: 0.42           # BEACON 고유 메트릭
metadata:
  input_type: roi          # BEACON 고유
  n_folds: 5
  timestamp: "2025-12-26T14:30:00"
```

---

## 6. BEACON가 발전시켜야 할 것

### 6.1 Timeseries Task (AI4H에 없음)

```python
class TimeseriesTask(BaseTask):
    output_type = "timeseries"  # (B, T, output_dim)

    def evaluate(self, pred, target):
        return {
            "correlation": pearson_correlation(pred, target),
            "temporal_mse": mse_per_timepoint(pred, target),
            "peak_f1": peak_detection_f1(pred, target)  # BEACON 고유
        }
```

### 6.2 2-Axis Task Taxonomy (AI4H에 없음)

```
        Output Type (x축)
        Scalar → Timeseries → Event

Target  Demographic  [Sex/Age]
Complexity  Perceptual   [Audio envelope]  [Beat detection]
(y축)   Semantic     [Story ID]   [Surprisal]    [Word onset]
        Affective               [Emotion]       [Emotion spike]
        Narrative               [Recall score]  [Event boundary]
```

### 6.3 ROI vs Voxel 비교 프레임워크 (AI4H에 없음)

```python
# 같은 task에 대해 입력 형태별 성능 비교
comparison = {
    "surprisal_tracking": {
        "roi_models": {"brain_jepa": 0.45, "ridge_roi": 0.38},
        "voxel_models": {"swift": 0.42, "ridge_voxel": 0.35}
    }
}
# 결론: "이 task는 ROI로 충분 vs Voxel 필요"
```

### 6.4 Temporal-Aware Metrics (AI4H에 없음)

| Metric | 설명 | 용도 |
|--------|------|------|
| correlation | 전체 시계열 상관 | 기본 성능 |
| temporal_mse | 시점별 MSE | Fine-grained 평가 |
| peak_f1 | 피크 검출 정확도 | Event 포착 |
| non_zero_mse | 비영 구간 MSE | Sparse data 대응 |

### 6.5 ISC Noise Ceiling (AI4H에 없음)

```python
# 데이터셋별 upper bound 제공
normalized_score = model_correlation / dataset_isc
# Narratives ISC ≈ 0.55 → 해석 가이드
```

### 6.6 Robustness Probes (fMRI 특화)

| Probe | AI4H | BEACON 특화 |
|-------|------|----------|
| channel_dropout | ✓ | ROI dropout |
| gaussian_noise | ✓ | Physiological noise |
| temporal_shift | ✓ | HRF jitter |
| - | | Subject permutation |

---

## 7. 전략적 포지셔닝

### 7.1 경쟁 vs 협력

| 옵션 | 장점 | 단점 |
|------|------|------|
| **A: AI4H에 기여** | 인프라 활용, visibility | Contribution 희석 |
| **B: BEACON 독립 + 호환** | 명확한 차별화 | 처음부터 구현 |

**추천: 옵션 B (독립 + 호환)**

### 7.2 차별화 메시지

> "AI4H는 Healthcare AI 전반의 표준화된 벤치마크.
> BEACON는 **Naturalistic fMRI Foundation Model**의
> **temporal dynamics 평가에 특화된 심층 벤치마크**."

### 7.3 협업 가능성

- 은세 선생님과 논의: BEACON를 AI4H의 "Naturalistic Track"으로?
- 또는 독립 운영하되 결과 스키마 호환

---

## 8. 수정된 5일 MVP 계획

### 주요 변경점

| 항목 | 기존 계획 | 변경 후 |
|------|-----------|---------|
| Config | Python dict | **YAML 파일** |
| 결과 | JSON | **eval.yaml (AI4H 호환)** |
| CLI | 없음 | **`nbb run`** |
| 자동화 | Manual | **GitHub Actions** |

### Day별 계획 (업데이트)

**Day 1**: 데이터셋 + **YAML Config 시스템**
**Day 2**: Task + **Benchmark YAML 정의**
**Day 3**: 모델 Wrapper + 학습 + **eval.yaml 생성**
**Day 4**: 평가 + **CLI 명령어**
**Day 5**: Streamlit + **build-leaderboard**

---

## 9. 즉시 행동 (Action Items)

1. [x] AI4H Hub 분석 완료
2. [ ] `platform-mvp-5day-plan.md` 업데이트 (YAML 시스템 반영)
3. [ ] 은세 선생님과 협업 가능성 논의
4. [ ] Day 1 시작: YAML config 구조 설계

---

## 10. 결론

### AI4H Hub의 가치

- 우수한 인프라 설계 (YAML, CLI, 자동화)
- Healthcare AI 표준 준수
- Brain Imaging 포함하지만 **temporal task 비어있음**

### BEACON의 기회

- AI4H의 인프라 패턴 차용
- **Naturalistic + Temporal** gap 채우기
- ICML 논문으로 학술적 기여

### 핵심 차별화

| AI4H | BEACON |
|------|-----|
| 넓게 (multi-domain) | **깊게** (fMRI naturalistic) |
| Scalar task | **Timeseries + Event** |
| 단일 레벨 | **2-Axis Taxonomy** |
| 성능 비교 | **접근법 적합성** |

---

#nbb #ai4h #benchmark #analysis #2025-12-23
