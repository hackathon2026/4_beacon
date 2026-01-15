# BEACON Hackathon Plan (2026.01.18-23)

> **5박 6일 해커톤 실행 계획**
> Author: kimbo
> Created: 2026-01-15
> 논자시 킥오프: 2026-02-03

---

## Executive Summary

### 상황

- **논자시 킥오프**: 2/3 → 연구질문 명확화 필수
- **해커톤 성격**: 벤치마크 데이터셋 수집 논의 + Report 작성
- **참여자**: 5명 (토론 파트너, 협업 아님)
- **내 역할**: 모든 output을 글로 작성, 혼자 잘하기

### 핵심 목표

| 우선순위 | 목표 | 결과물 |
|---------|------|--------|
| **P0** | 연구질문 명확화 + 교수님 디펜스 준비 | 논자시 킥오프 자료 |
| **P1** | 기존 데이터셋 한계 분석 | **Report 1: Data Landscape** |
| **P2** | 1 Dataset × 1 Model 성능 시연 | **Report 2: Benchmark Pilot** |
| **P3** | 서버 환경 검증 | NIPA/KISTI 동작 확인 |

### 시간 분배 원칙

```
읽기/쓰기 : 코딩 = 7 : 3
```

- **읽기**: Priority 데이터셋 Key Papers, 기존 벤치마크 한계
- **쓰기**: Report 2개, 토론 정리, 연구질문 문서
- **코딩**: 최소한 (1 dataset × neuromamba × sex만, 나머지 bonus)

---

## 데이터셋 선정 (TBD)

### Priority Top 5 (DATASETS-PRIORITY.md 기준)

| 순위 | Dataset | Domain | N | Score | 핵심 강점 |
|------|---------|--------|---|-------|----------|
| 1 | **SONG** | Engagement | 27 | 29 | Individual engagement timeseries, TR=1.0s |
| 2 | **Mr. Bean** | Memory | 53 | 29 | Individual recall scores, Korean |
| 3 | **Emo-FiLM** | Emotion | 30 | 26 | Individual physio (HR, EDA, Resp) |
| 4 | **Narratives** | Language | 345 | 27 | N 최대, ISC 표준 |
| 5 | **Sherlock** | Narrative | 16 | 24 | Event segmentation 표준 |

### 선정 기준 (교수님 디펜스용)

**"왜 이 데이터셋을 선택했는가?"에 대한 답변 준비:**

1. **Temporal annotation의 풍부함** → PRD Q3 (Temporal Dynamics) 답변 가능
2. **Individual annotation 존재** → 개인차 예측 가능 (stimulus-driven만이 아님)
3. **통계적 견고성** → N수, Sex balance
4. **실용적 준비도** → 바로 사용 가능 (Ready 상태)

### 해커톤 전 결정 필요

- [ ] Priority 논문들 읽고 1개 데이터셋 확정
- [ ] 해당 데이터셋의 한계점 정리
- [ ] 교수님 질문 예상 & 답변 준비

---

## Phase 1: Pre-Hackathon (D-3, 1/15-17)

### 필수 완료 항목

| Task | 상태 | 소요시간 | 비고 |
|------|------|----------|------|
| **Priority 데이터셋 Key Papers 읽기** | ⬜ | 8h | SONG, Emo-FiLM, Mr. Bean 중심 |
| 데이터셋 1개 확정 | ⬜ | - | 논문 읽고 결정 |
| NIPA 환경 테스트 | ⬜ | 2h | 데이터 이동 완료됨 |
| KISTI 데이터 이동 | ⬜ | 4h | 선정 데이터셋 1개만 |
| KISTI 환경 설정 | ⬜ | 3h | conda, mamba-ssm |

### 읽어야 할 논문 (최소한)

| 데이터셋 | Key Paper | 읽을 포인트 |
|---------|-----------|------------|
| **SONG** | Song et al. 2023 eLife | Individual engagement annotation 방법, HMM states |
| **Emo-FiLM** | Morgenroth et al. 2025 Sci Data | CPM 50-item, Physio 측정, 14개 film |
| **Mr. Bean** | Park et al. 2025 Commun Biol | Ordering/Content score, LLM sequencing |
| **Sherlock** | Chen et al. 2017 Nature Neurosci | Event boundary, Recall reinstatement |
| **Narratives** | Nastase et al. 2021 Sci Data | ISC 표준, 27 stories |

### 서버 준비

**NIPA** (데이터 완료, 환경 테스트 필요):
```bash
ssh nipa-server
python -c "import torch; print(torch.cuda.is_available())"
python -c "import mamba_ssm; print(mamba_ssm.__version__)"
```

**KISTI** (선정 후 진행):
```bash
# 선정된 데이터셋 1개만 이동
rsync -avP /storage/connectome/kimbo/[DATASET]/ kisti:/path/
```

---

## Phase 2: Hackathon (D1-D6)

### 일정 개요

| Day | 날짜 | 오전 (개인) | 오후 (토론 + 작업) | 저녁 |
|-----|------|------------|------------------|------|
| **D1** | 1/18 | 논문 읽기 | 문제 정의 토론 | 토론 정리 |
| **D2** | 1/19 | 논문 읽기 | 데이터 한계 토론 | 한계점 정리 |
| **D3** | 1/20 | 한계점 통합 | 극복 방안 토론 | **Report 1 초안** |
| **D4** | 1/21 | 코딩 | 코딩 | 결과 정리 |
| **D5** | 1/22 | 성능 분석 | 성능 토론 | **Report 2 초안** |
| **D6** | 1/23 | Report 마무리 | 발표 준비 | 귀가 |

---

### Day 1 (1/18, Sat): 문제 정의

**목표**: 연구질문 명확화, 토론 방향 설정

#### 오전: 개인 작업
- Priority 논문 심층 읽기
- PRD Core Questions 재검토
- 연구질문 후보 5개 정리

#### 오후: 토론
- BEACON 소개 (10분)
- "왜 기존 벤치마크가 부족한가?" 토론
- "우리가 답하고 싶은 질문" 토론
- 6일 방향 확정

#### 저녁: 정리
- 토론 내용 문서화
- 연구질문 후보 정리

---

### Day 2 (1/19, Sun): 데이터 한계 분석

**목표**: 기존 데이터셋의 한계점 파악

#### 오전: 개인 작업
- 각 데이터셋 논문에서 한계점 추출
- Limitation 섹션 집중 분석

#### 오후: 토론
- 데이터셋별 한계점 공유
- 분류: Annotation / Subject / Paradigm / Technical
- "이 한계 때문에 답할 수 없는 질문" 정리

#### 저녁: 정리
- 한계점 분류 문서화
- Report 1 outline 작성

**토론 가이드 질문:**
1. "이 데이터셋으로 할 수 없는 분석은?"
2. "Annotation이 부족한 부분은?"
3. "Subject diversity가 충분한가?"
4. "Temporal resolution이 충분한가?"

---

### Day 3 (1/20, Mon): 극복 방안

**목표**: Report 1 초안 완성

#### 오전: 개인 작업
- 한계점 통합 정리
- 보완 방안 초안 작성

#### 오후: 토론
- 극복 방안 브레인스토밍
- 우선순위 선정
- 실현 가능성 평가

#### 저녁: 작업
- **Report 1 초안 작성**

**Report 1 구조:**
```markdown
# BEACON Data Landscape Report

## 1. Executive Summary
## 2. Evaluation Framework
   - 5-Tier 평가 기준 설명
## 3. Current Dataset Inventory (12개 Ready)
   - Domain별 분류
   - Task coverage matrix
## 4. Identified Limitations
   ### 4.1 Annotation Gaps
   - Temporal annotation 부족
   - Individual vs External annotation 불균형
   ### 4.2 Subject Diversity
   - Age range 제한
   - Clinical sample 부족
   ### 4.3 Paradigm Limitations
   - Cross-dataset 표준화 부재
   - Stimulus diversity
   ### 4.4 Technical Issues
   - Preprocessing 일관성
   - TR variation
## 5. Recommendations for Data Collection
   - Priority 1: ...
   - Priority 2: ...
## 6. Conclusion
## Appendix: Dataset Cards
```

---

### Day 4 (1/21, Tue): 코딩 Sprint

**목표**: 1 Dataset × NeuroMamba × Sex task 완료

#### Scope (최소한)
- **Dataset**: [선정 데이터셋]
- **Model**: NeuroMamba (주빈쌤 코웍)
- **Task**: Sex classification만
- **Bonus**: Age regression (시간 여유 시)

#### 체크리스트
```bash
# 1. 데이터 로딩 확인
python -c "from beacon.datasets import [Dataset]; ..."

# 2. Preprocessing 확인
python -c "from beacon.preprocessing import ROIExtractor; ..."

# 3. 1 epoch 테스트
./scripts/submit_benchmark.sh --model neuromamba --dataset [dataset] --tasks "sex" --test-time

# 4. Full run (시간 확인 후)
./scripts/submit_benchmark.sh --model neuromamba --dataset [dataset] --tasks "sex" --time [estimated]
```

#### 시간 관리
- 오전: 환경 점검 + 데이터 로딩
- 오후: Training 실행
- 저녁: 결과 확인 + 디버깅

**Fallback**: NeuroMamba 실패 시 PCA Ridge로 baseline만

---

### Day 5 (1/22, Wed): 성능 분석

**목표**: Report 2 초안 완성

#### 오전: 개인 작업
- 결과 분석
- Figure 생성

#### 오후: 토론
- 결과 해석 토론
- "이 성능이 의미하는 것"
- Baseline 비교 토론

#### 저녁: 작업
- **Report 2 초안 작성**

**Report 2 구조:**
```markdown
# BEACON Benchmark Pilot Report

## 1. Executive Summary
## 2. Experimental Setup
   - Dataset: [선정 데이터셋]
   - Model: NeuroMamba (5M_E256)
   - Task: Sex Classification
   - Protocol: 5-fold CV, 20% test holdout
## 3. Results
   - Accuracy, Balanced Accuracy, AUC
   - Confusion Matrix
   - Per-fold variance
## 4. Comparison with Baseline
   - PCA Ridge baseline
   - Performance gap
## 5. Analysis
   - What worked
   - What didn't
   - Failure cases
## 6. Implications
   - 이 결과가 PRD 질문에 어떻게 기여하는가?
## 7. Next Steps
   - 추가 실험 방향
## Appendix: Detailed Results
```

---

### Day 6 (1/23, Thu): 마무리

**목표**: Report 최종화 + 귀가

#### 오전: 개인 작업
- Report 1, 2 최종 수정
- 오탈자, 논리 점검

#### 오후: 정리
- 발표 자료 준비 (필요시)
- 향후 계획 정리
- GitHub 정리

---

## Phase 3: Post-Hackathon (1/24 - 2/2)

### 논자시 킥오프 준비

| Task | 마감 | 비고 |
|------|------|------|
| Report 1, 2 최종 정리 | 1/27 | GitHub 업로드 |
| 연구질문 최종 선정 | 1/29 | 해커톤 토론 기반 |
| 논자시 발표 자료 | 2/2 | PPT 15분 |

### 교수님 예상 질문 & 답변 준비

| 질문 | 준비할 답변 |
|------|-----------|
| "왜 이 데이터셋?" | Priority 평가 기준 + 해당 데이터셋 강점 |
| "기존 벤치마크와 차이?" | PRD Core Questions + 2-Axis Taxonomy |
| "왜 Foundation Model?" | Temporal dynamics 포착 한계 + 해결 가능성 |
| "연구질문이 뭐야?" | Q2 (Architecture-Cognition) 또는 Q3 (Temporal) |

---

## Deliverables

### Report 1: Data Landscape

**목표**: 기존 데이터셋의 체계적 한계 분석

- [ ] 12개 Ready 데이터셋 inventory
- [ ] Domain별 coverage matrix
- [ ] 4가지 한계점 분류 (Annotation, Subject, Paradigm, Technical)
- [ ] 극복 방안 우선순위
- [ ] 해커톤 토론 내용 반영

### Report 2: Benchmark Pilot

**목표**: 1개 조합으로 벤치마크 가능성 시연

- [ ] [Dataset] × NeuroMamba × Sex
- [ ] PCA Ridge baseline 비교
- [ ] 결과 해석
- [ ] PRD 질문에 대한 기여

---

## 해커톤 토론 가이드

### 매일 토론 주제

| Day | 주제 | 핵심 질문 |
|-----|------|----------|
| D1 | 문제 정의 | "왜 기존 벤치마크가 부족한가?" |
| D2 | 한계 분석 | "이 데이터로 답할 수 없는 질문은?" |
| D3 | 극복 방안 | "어떤 데이터를 수집하면 답할 수 있는가?" |
| D4 | (코딩) | - |
| D5 | 결과 해석 | "이 성능이 의미하는 것은?" |
| D6 | 마무리 | "다음에 할 일은?" |

### 토론 기록 템플릿

```markdown
# Day X 토론 기록

## 참석자
## 주요 논점
### 1. ...
### 2. ...
## 합의 사항
## 미해결 이슈
## 다음 단계
```

---

## Risk Mitigation

| 위험 | 영향 | 완화 방안 |
|------|------|----------|
| 서버 환경 문제 | 높음 | 해커톤 전 NIPA 테스트 필수 |
| NeuroMamba 오류 | 중간 | PCA Ridge fallback |
| 시간 부족 | 높음 | 코딩 scope 최소화, Report 우선 |
| 데이터셋 미선정 | 높음 | 1/17까지 반드시 결정 |

---

## Appendix

### A. PRD Core Questions 요약

| Q# | 질문 | 해커톤 검증 가능성 |
|----|------|-------------------|
| Q1 | ROI vs Voxel trade-off | Low (시간 부족) |
| Q2 | Architecture-Cognition mapping | **Medium** (pilot 결과로 일부) |
| Q3 | Temporal dynamics capture | Low (timeseries task 필요) |
| Q4 | Generalization patterns | Low (multi-dataset 필요) |
| Q5 | Failure mode taxonomy | **High** (pilot 결과 분석) |

### B. 환경 버전

```
Python: 3.10
PyTorch: 2.3.0+cu121
mamba-ssm: 2.0.4
causal-conv1d: 1.4.0
```

### C. 서버 정보

| 서버 | 접속 | GPU | 데이터 상태 |
|------|------|-----|------------|
| Lab (node1) | ssh node1 | RTX A5000 × 8 | Ready |
| NIPA | ssh nipa | ? | 이동 완료 |
| KISTI | ? | ? | 이동 필요 |
