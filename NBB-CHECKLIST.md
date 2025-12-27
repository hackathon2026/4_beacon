# NBB 실행 체크리스트

> 생성일: 2025-12-16
> 목표: arXiv 제출 (1/31)
> **이 파일은 매주 점검용. 약속을 지키자.**

---

## 나와의 약속

1. **매주 일요일 저녁**: 이번 주 체크리스트 점검 + 다음 주 계획
2. **Go/No-Go 체크포인트**: 빨간불이면 scope 조정, 무시하고 넘어가지 않기
3. **막히면 바로 말하기**: Claude한테든 교수님한테든

---

## Phase 1: Backbone (12/15~31)

### Week 1 (12/15~21) - 데이터 이해 + 기반 구축

#### 데이터 숙지 (이번 주 핵심!)
- [ ] **Narratives** 데이터 구조 직접 확인
  - [ ] OpenNeuro에서 1-2명 샘플 다운로드
  - [ ] 파일 구조 파악 (derivatives/afni-smooth/ 등)
  - [ ] fMRI shape, TR 확인
  - [ ] events.tsv 구조 확인 (stimulus onset)
  - [ ] transcript 구조 확인 (Gentle timestamps)
- [ ] **Sherlock** 또는 **Emo-FilM** 중 1개 샘플 확인
  - [ ] 데이터 접근 방법 확인
  - [ ] Annotation 파일 구조 확인

#### Task Definition 정리
- [ ] Scalar task 명확화
  - [ ] Story ID classification: input/output 정의
  - [ ] 평가 metric 결정 (accuracy? F1?)
- [ ] Timeseries task 명확화
  - [ ] Surprisal tracking: temporal alignment 방법
  - [ ] 평가 metric 결정 (correlation? MSE?)
- [ ] [[04-Ideas/task-definition.md]] 문서 작성

#### 면담 & 협업
- [ ] **12/17 (화)**: 교수님 면담
  - [ ] 심원목 교수님 데이터 상세 확인
  - [ ] Dataset-Task Matrix 1장 준비
  - [ ] 면담 후 기록 작성

#### 코드 시작
- [ ] Narratives dataset loader 초안
- [ ] Smoke test (데이터 로드 → shape 확인)

#### Week 1 체크포인트 (12/21 일요일)
```
□ Narratives 데이터 구조 이해했다 (Y/N)
□ Task definition 문서 작성했다 (Y/N)
□ Dataset loader 1개 동작한다 (Y/N)
□ 심원목 교수님 데이터 정보 확보했다 (Y/N)

→ 3개 이상 Y = Go
→ 2개 이하 Y = 다음 주 catch-up 필요
```

---

### Week 2 (12/22~28) - 파이프라인 구축

#### 데이터
- [ ] 2nd dataset loader (Sherlock or Emo-FilM)
- [ ] 데이터 전처리 파이프라인

#### Task 구현
- [ ] Scalar task 구현 (Story ID)
- [ ] Timeseries task 구현 시작 (Surprisal)

#### Model
- [ ] Baseline wrapper (Ridge)
- [ ] (stretch) Foundation model wrapper 1개

#### Week 2 체크포인트 (12/28 토요일)
```
□ Dataset loader 2개 동작 (Y/N)
□ Scalar task end-to-end 동작 (Y/N)
□ Baseline 결과 1개 이상 (Y/N)

→ 3개 Y = Go to Phase 2
→ 2개 이하 = scope 축소 결정 필요
```

**Go/No-Go 결정**:
- Foundation model 안 되면 → Baselines only로 진행
- Dataset 1개만 되면 → Single-dataset 버전으로 축소

---

## Phase 2: 실험 (1/1~20)

### Week 3 (12/29~1/4) - 첫 번째 실험 사이클

- [ ] Narratives × Scalar tasks × Baselines
- [ ] 결과 정리 시작
- [ ] Timeseries task 완성

### Week 4 (1/5~11) - 확장

- [ ] 2nd dataset 실험
- [ ] Foundation model 1개 추가 (가능하면)
- [ ] **Table 1 초안**

#### Week 4 체크포인트 (1/11)
```
□ Table 1 숫자 50% 이상 채움 (Y/N)
□ 2개 이상 dataset 결과 있음 (Y/N)
□ Story가 보인다 (Y/N)

→ 모두 Y = Go
→ Table 1 안 되면 = scope 축소
```

### Week 5 (1/12~18) - Gap Analysis

- [ ] 전체 결과 분석
- [ ] 어떤 모델이 어떤 task에서 실패하는가?
- [ ] Key figures 제작
- [ ] **1/15**: Figure 초안 완성

---

## Phase 3: 논문화 (1/19~31)

### Week 6 (1/19~25)

- [ ] Introduction draft
- [ ] Methods draft
- [ ] Results draft

### Week 7 (1/26~31)

- [ ] Discussion & Conclusion
- [ ] Abstract
- [ ] Figure polish
- [ ] **1/28**: Internal review
- [ ] **1/31**: arXiv 제출

---

## 매주 자기 점검 질문

매주 일요일에 답하기:

1. **이번 주 약속 지켰나?**
   - 지켰다 → 다음 주 계획 세우기
   - 못 지켰다 → 왜? 다음 주 어떻게 조정?

2. **막힌 부분 있나?**
   - 있다 → 누구한테 물어볼까? (Claude / 교수님 / 동료)
   - 없다 → Good

3. **다음 주 가장 중요한 것 1가지는?**
   - 이것만 하면 진전이다

4. **현실적으로 가능한가?**
   - 너무 많으면 줄이기
   - 완벽보다 진행

---

## Scope 조정 시나리오

### 상황별 대응

| 상황 | 조치 |
|------|------|
| Dataset 1개만 동작 | Single-dataset benchmark로 축소 |
| Foundation model 안 됨 | Baselines-only comparison |
| Timeseries task 실패 | Scalar tasks에 집중 |
| 시간 부족 | Event task 제외 |
| 심원목 교수님 데이터 못 받음 | 4개 dataset으로 진행 |

### Minimum Viable Paper
- 2개 dataset
- Scalar + Timeseries tasks
- Ridge + 1 Foundation model
- Clear gap analysis

---

## Quick Reference

### 핵심 링크
- [[00-Index]] - 프로젝트 홈
- [[04-Ideas/icml-plan]] - 전체 계획
- [[04-Ideas/task-taxonomy]] - Task 체계
- [[04-Ideas/dataset-mapping]] - 데이터셋 정보

### 데이터 접근
- Narratives: https://openneuro.org/datasets/ds002345
- Sherlock: (확인 필요)
- Emo-FilM: (확인 필요)

---

#nbb #checklist #accountability
