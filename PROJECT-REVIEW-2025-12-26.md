# BEACON 프로젝트 종합 점검 리포트

> 작성일: 2025-12-26  
> 작성자: 시니어 PM 관점  
> 목적: NeurIPS 벤치마크 제출을 위한 현재 상태 점검 및 엣지 확보 전략

---

## Executive Summary

### 현재 상태 (2025-12-26)

| 항목 | 상태 | 완성도 |
|------|------|--------|
| **Phase** | Alpha 완료 → Beta 진행 중 | 40% |
| **데이터셋** | 1개 완료 (LePetitPrince), 2개 계획 (Narratives, Sherlock) | 33% |
| **Task** | Scalar 완료, Timeseries 완료, Event 미구현 | 67% |
| **모델** | Baseline 2개 완료, Foundation Model 3개 래핑 완료 | 60% |
| **평가** | CV 엔진 완료, eval.yaml 생성 완료 | 80% |
| **논문 준비** | PRD/실행계획 완료, 실험 결과 부족 | 30% |

### 핵심 판단

✅ **강점**: Alpha Phase 완료, Timeseries Task 구현, Foundation Model 래핑 완료  
⚠️ **약점**: 데이터셋 다양성 부족, Event Task 미구현, 실제 성능 비교 결과 부족  
🎯 **NeurIPS 엣지**: 2-Axis Taxonomy, Temporal Dynamics 평가, Model-Task 적합성 분석

---

## 1. 현재 구현 상태 상세 분석

### 1.1 완료된 항목 (Alpha Phase)

#### ✅ E01-E10: 핵심 인프라 (완료)

| Task | 상태 | 산출물 | 품질 |
|------|------|--------|------|
| E01 | ✅ | 프로젝트 구조 | 우수 |
| E02 | ✅ | BaseDataset 인터페이스 | 우수 |
| E03b | ✅ | LePetitPrinceDataset | 우수 (112 subjects) |
| E04 | ✅ | BaseTask 인터페이스 | 우수 |
| E05 | ✅ | ScalarTask (Classification + Regression) | 우수 |
| E06 | ✅ | BaseModel 인터페이스 | 우수 |
| E06b | ✅ | Preprocessor 인터페이스 | 우수 |
| E07 | ✅ | Ridge, PCA+Ridge baselines | 우수 |
| E08 | ✅ | Evaluation Engine (5-Fold CV) | 우수 |
| E09 | ✅ | CLI (`beacon run`) | 우수 |
| E10 | ✅ | eval.yaml 저장 | 우수 |

**Alpha 완료 기준 달성**: ✅
```bash
beacon run --task sex --model pca_ridge --dataset lepetitprince \
    --data-dir /storage/connectome/kimbo/ds003643 --language EN
# → eval.yaml 생성 성공
```

#### ✅ E11: Timeseries Task (Beta Phase 완료)

**구현 내용:**
- HRF 보정 (shift, convolve)
- Temporal alignment (10ms → 2s TR)
- Aggregation methods (mean, max, median)
- Temporal derivative 지원

**품질**: ⭐⭐⭐⭐⭐ (매우 우수)
- HRF convolution 구현으로 신경과학적 타당성 확보
- 다양한 옵션으로 실험 유연성 확보

#### ✅ E16: Foundation Model Wrappers (부분 완료)

| Model | 상태 | 입력 형태 | 전처리 | E2E 테스트 |
|-------|------|----------|--------|-----------|
| Brain-JEPA | ✅ | ROI (450) | ROIExtractor | ✅ (balanced_acc: 0.50) |
| SwiFT | ✅ | Voxel 4D | VoxelResampler | ✅ (balanced_acc: 0.50) |
| NeuroMamba | ✅ | Voxel patches | - | ⬜ 미완료 |

**품질**: ⭐⭐⭐⭐ (우수)
- 통일된 인터페이스 설계
- Preprocessor 분리로 확장성 확보
- ⚠️ 실제 pretrained checkpoint 로딩 테스트 필요

---

### 1.2 진행 중 / 미완료 항목

#### ⏸️ E03: NarrativesDataset (블로킹)

| 항목 | 상태 | 블로커 |
|------|------|--------|
| 데이터 접근 | ⏸️ DEFERRED | 전처리 필요 (fMRIPrep) |
| 우선순위 | 중간 | LePetitPrince로 대체 가능 |

**대응 방안:**
- LePetitPrince로 먼저 파이프라인 구축 (✅ 완료)
- Narratives는 Beta Phase에서 재시도
- 필요시 fMRIPrep 전처리 파이프라인 추가

#### ⬜ E13-E15: 추가 데이터셋 (미구현)

| Dataset | 상태 | 우선순위 | 이유 |
|---------|------|----------|------|
| Sherlock | ⬜ | 높음 | Event boundary task 필수 |
| EmoFilM | ⬜ | 높음 | Affective timeseries 필수 |
| Horikawa 2020 | ⬜ | 중간 | 27 emotion categories |

**영향도**: 🔴 **높음** (논문의 데이터셋 다양성 부족)

#### ⬜ E18: EventTask (미구현)

| 항목 | 상태 | 우선순위 |
|------|------|----------|
| Event boundary detection | ⬜ | 높음 |
| Emotion peak detection | ⬜ | 중간 |

**영향도**: 🔴 **높음** (2-Axis Taxonomy의 Event 축 미완성)

#### ⬜ E19-E22: v1.0 필수 항목 (미구현)

| Task | 상태 | 우선순위 |
|------|------|----------|
| E19 | Foundation Model 전처리 완성 | 높음 |
| E20 | Capability Report 생성기 | 높음 |
| E21 | ISC Noise Ceiling | 중간 |
| E22 | 전체 Benchmark Suite 통합 | 높음 |

---

## 2. NeurIPS 벤치마크 제출을 위한 엣지 분석

### 2.1 현재 엣지 (강점)

#### 🎯 엣지 #1: 2-Axis Task Taxonomy

**차별화 요소:**
- Output Type (Scalar → Timeseries → Event) × Target Complexity (Demographic → Narrative)
- 기존 벤치마크(AI4H Hub)는 Scalar only
- BEACON은 **Temporal Dynamics 평가** 포함

**논문 가치**: ⭐⭐⭐⭐⭐
- 명확한 과학적 프레임워크
- 모델 선택 가이드 제공
- 필드 발전 방향 제시

#### 🎯 엣지 #2: HRF-aware Timeseries Evaluation

**차별화 요소:**
- HRF convolution 구현 (SPM canonical, Glover)
- Temporal derivative 지원
- 10ms → 2s TR alignment

**논문 가치**: ⭐⭐⭐⭐
- 신경과학적 타당성 확보
- Naturalistic paradigm의 핵심 문제 해결

#### 🎯 엣지 #3: Model-Task Suitability Analysis

**차별화 요소:**
- ROI vs Voxel 접근법 비교
- Foundation Model별 task 적합성 분석
- Capability Report 자동 생성

**논문 가치**: ⭐⭐⭐⭐⭐
- 실용적 가이드 제공
- "어떤 모델을 언제 쓰는가" 명확화

### 2.2 부족한 엣지 (약점)

#### ⚠️ 약점 #1: 데이터셋 다양성 부족

**현재**: LePetitPrince 1개만 완료  
**필요**: 최소 3개 (Narratives, Sherlock, EmoFilM)

**영향도**: 🔴 **매우 높음**
- 논문의 일반화성 검증 불가
- Cross-dataset 비교 불가

**대응 방안:**
1. **우선순위 재조정**: Sherlock (Event) → EmoFilM (Affective) → Narratives
2. **협업 데이터 활용**: 심원목 교수님 데이터 (Narrative recall)
3. **최소 기준**: 3개 데이터셋으로 논문 제출 가능

#### ⚠️ 약점 #2: Event Task 미구현

**현재**: Scalar + Timeseries만 완료  
**필요**: Event boundary detection

**영향도**: 🔴 **높음**
- 2-Axis Taxonomy의 Event 축 미완성
- Narrative complexity 평가 불가

**대응 방안:**
1. **Sherlock 데이터셋 우선 구현** (Event boundary annotation 있음)
2. **EventTask 최소 구현**: Peak detection, Boundary detection
3. **Fallback**: Scalar + Timeseries만으로도 논문 가능 (scope 축소)

#### ⚠️ 약점 #3: 실제 성능 비교 결과 부족

**현재**: E2E 테스트만 완료 (balanced_acc: 0.50)  
**필요**: Foundation Model vs Baseline 비교 결과

**영향도**: 🔴 **매우 높음**
- 논문의 핵심 결과 (Table 1) 부족
- Model-Task 적합성 분석 불가

**대응 방안:**
1. **즉시 실행**: Brain-JEPA, SwiFT, Ridge 비교 실험
2. **최소 기준**: 3개 모델 × 3개 task × 1개 데이터셋 = 9개 결과
3. **목표**: 5개 모델 × 6개 task × 3개 데이터셋 = 90개 결과

---

## 3. NeurIPS 제출을 위한 필수 작업

### 3.1 Critical Path (반드시 필요)

#### 🔴 Priority 1: 데이터셋 확보 (2주)

| Dataset | Task | 우선순위 | 예상 시간 |
|---------|------|----------|----------|
| Sherlock | Event boundary | 최고 | 1주 |
| EmoFilM | Affective timeseries | 높음 | 1주 |
| Narratives | Semantic timeseries | 중간 | 0.5주 |

**마일스톤**: 2026-01-10까지 3개 데이터셋 완료

#### 🔴 Priority 2: Event Task 구현 (1주)

| Task | Dataset | 우선순위 |
|------|---------|----------|
| Event boundary detection | Sherlock | 최고 |
| Emotion peak detection | EmoFilM | 중간 |

**마일스톤**: 2026-01-15까지 Event Task 완료

#### 🔴 Priority 3: 실험 실행 및 결과 수집 (2주)

| 실험 | 모델 | Task | Dataset | 우선순위 |
|------|------|------|---------|----------|
| Baseline 비교 | Ridge, PCA+Ridge | Scalar, Timeseries | LePetitPrince | 최고 |
| FM 비교 | Brain-JEPA, SwiFT | Scalar, Timeseries | LePetitPrince | 최고 |
| Cross-dataset | Ridge, Brain-JEPA | Scalar | All 3 datasets | 높음 |
| Event 평가 | Ridge, Brain-JEPA | Event | Sherlock | 높음 |

**마일스톤**: 2026-01-20까지 Table 1 완성

### 3.2 Important (가능하면 필요)

#### 🟡 Priority 4: Capability Report (1주)

- 모델별 Cognitive Profile 자동 생성
- Model-Task 적합성 분석
- Gap Analysis

**마일스톤**: 2026-01-25까지 완료

#### 🟡 Priority 5: ISC Noise Ceiling (0.5주)

- 데이터셋별 ISC 계산
- 정규화된 성능 비교

**마일스톤**: 2026-01-27까지 완료

### 3.3 Nice to Have (시간 있으면)

#### 🟢 Priority 6: 추가 Foundation Model

- NeuroMamba E2E 테스트
- NeuroSTORM 래핑 (선택)

**마일스톤**: 2026-01-28까지 완료

---

## 4. 논문 구조 제안

### 4.1 최소 논문 구조 (3개 데이터셋, 2개 Task Type)

#### Abstract
- 문제: Brain Foundation Model 비교 불가능
- 해결: BEACON 벤치마크 (2-Axis Taxonomy)
- 결과: Model-Task 적합성 분석

#### Introduction
- CASP 벤치마크의 성공 사례
- Brain AI 분야의 벤치마크 부재
- BEACON의 기여

#### Methods
- **2-Axis Task Taxonomy**: Output Type × Target Complexity
- **데이터셋**: LePetitPrince, Sherlock, EmoFilM
- **모델**: Ridge, Brain-JEPA, SwiFT
- **평가**: CV, Metrics, ISC

#### Results
- **Table 1**: Model × Task × Dataset 매트릭스
- **Figure 1**: 2-Axis Taxonomy 시각화
- **Figure 2**: Model-Task 적합성 히트맵
- **Figure 3**: Cross-dataset 일반화

#### Discussion
- Model-Task 적합성 해석
- ROI vs Voxel 접근법 비교
- 향후 연구 방향

### 4.2 확장 논문 구조 (5개 데이터셋, 3개 Task Type)

- Event Task 추가
- NeuroMamba 포함
- Capability Report 분석
- ISC Noise Ceiling 분석

---

## 5. 리스크 관리

### 5.1 High Risk

| 리스크 | 확률 | 영향 | 완화 방안 |
|--------|------|------|----------|
| 데이터셋 접근 불가 | 중간 | 높음 | 협업 데이터 활용, 범위 축소 |
| Foundation Model 성능 낮음 | 중간 | 높음 | "왜 안 되는가" 분석으로 논문 방향 전환 |
| Event Task 구현 실패 | 낮음 | 중간 | Scalar + Timeseries만으로 논문 가능 |

### 5.2 Medium Risk

| 리스크 | 확률 | 영향 | 완화 방안 |
|--------|------|------|----------|
| 시간 부족 | 높음 | 중간 | 최소 논문 구조로 제출 |
| 모델 래핑 버그 | 중간 | 중간 | E2E 테스트 강화 |

---

## 6. 다음 액션 아이템 (즉시 실행)

### Week 1 (2025-12-27 ~ 2026-01-02)

1. **Sherlock 데이터셋 구현** (E13)
   - Event boundary annotation 로딩
   - Dataset wrapper 완성
   - E2E 테스트

2. **Event Task 구현** (E18)
   - Event boundary detection
   - Peak detection
   - Metrics (peak_f1, temporal_precision)

3. **실험 실행 시작**
   - Ridge × Scalar × LePetitPrince
   - Brain-JEPA × Scalar × LePetitPrince

### Week 2 (2026-01-03 ~ 2026-01-09)

1. **EmoFilM 데이터셋 구현** (E14)
   - 50-item emotion annotation 로딩
   - Dataset wrapper 완성

2. **Affective Timeseries Task** (E15)
   - Emotion tracking
   - Valence/Arousal 예측

3. **실험 확장**
   - SwiFT × Timeseries × LePetitPrince
   - Cross-dataset 비교 시작

### Week 3 (2026-01-10 ~ 2026-01-16)

1. **Table 1 완성**
   - 모든 모델 × Task × Dataset 결과 수집
   - 통계 분석

2. **Figure 제작**
   - 2-Axis Taxonomy 시각화
   - Model-Task 적합성 히트맵

### Week 4 (2026-01-17 ~ 2026-01-23)

1. **논문 초안 작성**
   - Introduction, Methods
   - Results, Discussion

2. **Capability Report** (E20)
   - 자동 생성 파이프라인
   - 모델별 Profile 분석

### Week 5 (2026-01-24 ~ 2026-01-30)

1. **논문 완성**
   - Abstract, Conclusion
   - Figure polish
   - Internal review

2. **NeurIPS 제출**
   - 2026-01-31 제출 목표

---

## 7. 성공 기준 (Go/No-Go)

### Minimum Viable Paper (MVP)

- ✅ 3개 데이터셋 (LePetitPrince, Sherlock, EmoFilM)
- ✅ 2개 Task Type (Scalar, Timeseries)
- ✅ 3개 모델 (Ridge, Brain-JEPA, SwiFT)
- ✅ Table 1 완성
- ✅ Model-Task 적합성 분석

### Stretch Goal

- ✅ 5개 데이터셋
- ✅ 3개 Task Type (Event 포함)
- ✅ 5개 모델 (NeuroMamba 포함)
- ✅ Capability Report
- ✅ ISC Noise Ceiling

---

## 8. 결론 및 권고사항

### 현재 강점

1. **Alpha Phase 완료**: 핵심 인프라 구축 완료
2. **Timeseries Task**: HRF-aware 평가로 신경과학적 타당성 확보
3. **Foundation Model 래핑**: Brain-JEPA, SwiFT 통합 완료
4. **2-Axis Taxonomy**: 명확한 과학적 프레임워크

### 즉시 해결 필요

1. **데이터셋 다양성**: Sherlock, EmoFilM 우선 구현
2. **Event Task**: 2-Axis Taxonomy 완성
3. **실험 결과**: Foundation Model vs Baseline 비교

### NeurIPS 엣지 확보 전략

1. **2-Axis Taxonomy 강조**: 기존 벤치마크와 차별화
2. **Temporal Dynamics 평가**: Naturalistic paradigm의 핵심
3. **Model-Task 적합성**: 실용적 가이드 제공
4. **Cross-dataset 일반화**: 벤치마크 신뢰도 확보

### 최종 권고

**현재 상태로는 NeurIPS 제출 가능하나, 다음 3가지를 반드시 완료해야 함:**

1. ✅ **Sherlock 데이터셋** (Event Task 필수)
2. ✅ **실험 결과 수집** (Table 1 완성)
3. ✅ **Model-Task 적합성 분석** (핵심 Contribution)

**타임라인**: 2026-01-31 제출 목표 달성 가능 (현실적)

---

#beacon #project-review #neurips #benchmark #2025-12-26

