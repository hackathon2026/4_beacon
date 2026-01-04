# BEACON Community Strategy

> **목적**: CASP처럼 Brain Foundation Model 분야의 표준 벤치마크가 되기 위한 전략
> **작성일**: 2026-01-04

---

## 1. 현황 진단

### 잘 되어 있는 것 (Strong Foundation)

| 영역 | 현황 | 완성도 |
|------|------|--------|
| 코드 프레임워크 | Dataset → Preprocessor → Model → Task → Metrics 파이프라인 완성 | 90% |
| 모델 통합 | Brain-JEPA, SwiFT, NeuroMamba + Baselines | 80% |
| 웹 대시보드 | Leaderboard, Comparison, Submit 탭 구현 | 70% |
| 문서화 | README, CLAUDE.md 상세 | 85% |
| 전략 문서 | SUBMISSION-REVIEW.md 분석 탁월 | 90% |

### 부족한 것 (Critical Gaps)

| 영역 | 현황 | CASP와의 격차 |
|------|------|---------------|
| 실제 벤치마크 결과 | 없음 (dummy data만) | **치명적** |
| Hidden Test Set | 계획만 | **치명적** |
| 커뮤니티 | 없음 (Lab 내부만) | **치명적** |
| 외부 검증 | 없음 | 높음 |
| 논문 | 미발표 | 높음 |

---

## 2. CASP vs BEACON - 핵심 차이

```
CASP 성공 공식:
┌────────────────────────────────────────────────────────────┐
│  1. BLIND DATA  ─────▶  2. COMPETITION  ─────▶  3. PUBLICATION  │
│     (신뢰성)              (참여 동기)            (권위)           │
│                                                              │
│     새 단백질 구조        전 세계 팀 참여        Nature 논문       │
│     발표 전 비공개        2년마다 개최           커뮤니티 표준     │
└────────────────────────────────────────────────────────────┘

현재 BEACON:
┌────────────────────────────────────────────────────────────┐
│  1. PUBLIC DATA  ─────▶  2. NO COMMUNITY  ─────▶  3. NO PAPER  │
│     (신뢰↓)               (참여↓)                 (권위↓)        │
│                                                              │
│     OpenNeuro 공개        Lab 내부만 사용        미발표          │
│     테스트셋 노출         외부 팀 없음           인용 불가        │
└────────────────────────────────────────────────────────────┘
```

---

## 3. Step-by-Step 발전 로드맵

### Phase 0: Credibility (지금 ~ 2주) **← 가장 급함**

> "빈 리더보드를 채워라"

```
문제: 웹 대시보드는 있지만 실제 결과가 없음
      → 방문자가 "이게 뭐지?" 하고 떠남

해결:
1. 내부 벤치마크 완주
   ├── pca_ridge on Sex/Age (LePetitPrince)
   ├── BrainJEPA on Sex/Age
   └── SwiFT on Sex/Age

2. 결과를 eval.yaml로 제출 (자체 제출)

3. 리더보드에 "Baseline" 결과 표시
   └── 이제 외부인이 와도 "기준점"이 보임
```

**왜 급한가**: 빈 플랫폼은 아무도 신뢰하지 않음. CASP도 첫 대회 때 organizer들이 직접 baseline 제출했음.

---

### Phase 1: Visibility (2주 ~ 1개월)

> "존재를 알려라"

```
1. 논문 초안 작성 (arXiv preprint)
   ├── "BEACON: A Benchmark for Brain Foundation Models"
   ├── 벤치마크 설계 철학
   ├── 초기 baseline 결과 포함
   └── "call for participation" 메시지

2. 온라인 공개
   ├── GitHub public으로 전환
   ├── HuggingFace Spaces에 데모 배포
   └── X/Twitter에 론칭 공지

3. 타겟 커뮤니티 접촉
   ├── Brain-JEPA 저자에게 이메일 (참여 요청)
   ├── SwiFT/BrainLM 저자에게 이메일
   ├── NeuroAI Slack/Discord에 공유
   └── OHBM 2026 submission 준비
```

---

### Phase 2: Participation (1 ~ 3개월)

> "참여자를 만들어라"

```
1. Early Adopter 프로그램
   ├── 5개 외부 랩 초대 (1:1 이메일)
   ├── 온보딩 서포트 제공
   ├── 첫 제출 팀에 "Pioneer" 배지
   └── 논문 공저자 자격 제안

2. 진입 장벽 최소화
   ├── Google Colab 튜토리얼
   ├── 전처리된 데이터 제공 (HuggingFace)
   └── 5분 안에 baseline 돌리기 가능하게

3. 인센티브 설계
   ├── Monthly Leaderboard Update 뉴스레터
   ├── "Model of the Month" 하이라이트
   └── 최고 성능 모델 논문 인용 약속
```

---

### Phase 3: Trust (3 ~ 6개월)

> "신뢰를 구축하라" (CASP 핵심)

```
1. Hidden Test Set 구축
   ├── Option A: 기존 데이터 20% 비공개화
   │   └── 문제: 이미 공개된 OpenNeuro
   │
   ├── Option B: 새 데이터셋 확보 (권장)
   │   ├── Mr. Bean (Lab 내부) → Hidden으로 활용
   │   ├── 다른 Lab과 협력 (데이터 교환)
   │   └── 새로운 Naturalistic stimuli 수집
   │
   └── Option C: Temporal split
       └── 새로 수집되는 피험자만 hidden으로

2. Verified Evaluation 시스템
   ├── Singularity 컨테이너 표준
   ├── Lab 서버에서 blind 재실행
   └── "Verified ✓" 배지 부여

3. 거버넌스 문서화
   ├── SOTA 인정 기준 명시
   ├── 이의제기 프로세스
   └── 운영위원회 구성 (외부 포함)
```

---

### Phase 4: Authority (6개월 ~ 1년)

> "표준이 되어라"

```
1. 피어 리뷰 논문 발표
   ├── Nature Methods / Nature Neuroscience
   ├── NeurIPS Dataset Track
   └── PNAS

2. 정기 대회 개최
   ├── "BEACON Challenge 2026"
   ├── NeurIPS/OHBM 워크샵 연계
   └── 수상 및 논문 기회 제공

3. 확장
   ├── 새 데이터셋 추가 (Narratives, Sherlock)
   ├── 새 Task 추가 (Emotion, Memory)
   └── EEG/MEG 모달리티 확장

4. 파트너십
   ├── OpenNeuro 공식 협력
   ├── HuggingFace "Featured Space"
   └── Foundation Model 저자들 Advisory Board
```

---

## 4. 즉시 실행 가능한 액션

| 우선순위 | 액션 | 예상 시간 |
|----------|------|-----------|
| P0 | pca_ridge baseline 벤치마크 완주 | 1-2일 |
| P0 | 결과를 eval.yaml로 리더보드에 등록 | 2시간 |
| P0 | 지도교수님과 인프라/데이터 정책 논의 | 1시간 |
| P1 | arXiv preprint 초안 시작 | 1주 |
| P1 | Brain-JEPA 저자 접촉 이메일 초안 | 2시간 |

---

## 5. CASP가 된다는 것의 의미

```
CASP (Critical Assessment of Structure Prediction)
├── 1994년 시작 → 30년간 단백질 구조 예측의 "골든 스탠다드"
├── AlphaFold가 CASP14에서 우승 → Nature 표지, 노벨상
└── 모든 새 모델이 "CASP 성능"을 보고함

BEACON이 그렇게 되려면:
├── 모든 Brain Foundation Model 논문이 BEACON 결과 보고
├── "BrainGPT가 BEACON에서 SOTA 달성" 같은 뉴스
├── 리뷰어가 "BEACON 결과 없으면 reject" 하는 문화
└── 분야 발전의 "나침반" 역할
```

**가장 중요한 통찰**: CASP는 기술이 아니라 **커뮤니티**입니다. 코드 품질보다 **참여자**가 핵심입니다.

---

## 6. 현실적 조언

지금 BEACON의 가장 큰 리스크는 **"잘 만들어놓고 아무도 안 쓰는 것"**입니다.

```
피해야 할 함정:
├── ❌ "기능 더 추가하고 공개하자" → 영원히 공개 안 됨
├── ❌ "완벽한 hidden test 만들고..." → 오버엔지니어링
├── ❌ "논문 나오면 그때 홍보" → 이미 늦음
└── ❌ "좋은 코드면 알아서 쓰겠지" → 절대 아님

해야 할 것:
├── ✅ 불완전해도 지금 공개
├── ✅ baseline 결과라도 리더보드 채우기
├── ✅ 외부 랩 1곳만이라도 먼저 참여시키기
└── ✅ 피드백 받으면서 개선 (iterate)
```

---

## 7. 내부 활용 기회

### 해커톤 워크샵 활용 아이디어

1. **내부 경쟁**: 랩 멤버들이 각자 모델로 BEACON 제출
2. **피드백 수집**: 사용성, 문서, 에러 메시지 개선점
3. **데모 데이**: 외부 초청하여 플랫폼 시연
4. **튜토리얼 테스트**: Colab 노트북 실제 사용자로 검증

---

*Last updated: 2026-01-04*
