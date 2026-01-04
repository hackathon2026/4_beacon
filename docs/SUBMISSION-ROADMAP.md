# BEACON Submission & Leaderboard Roadmap

> 다른 사람들이 모델을 제출하고 중앙 리더보드에서 비교할 수 있게 하는 방법

## 현재 상황 분석

```
현재: Local-only 구조
┌─────────────────┐     ┌─────────────────┐
│   kimbo (you)   │     │    User A       │
│  ┌───────────┐  │     │  ┌───────────┐  │
│  │ results/  │  │     │  │ results/  │  │
│  │ web app   │  │     │  │ web app   │  │
│  └───────────┘  │     │  └───────────┘  │
└─────────────────┘     └─────────────────┘
      서로 분리됨 ❌
```

**문제점:**
1. 각자 로컬에서만 결과가 보임
2. 중앙 리더보드가 없음
3. 다른 사람 모델을 어떻게 통합할지 불명확

---

## 핵심 질문 3가지

### Q1. 다른 사람의 모델을 어떻게 BEACON에 맞출 것인가?

**Option A: 코드 제출 (Code Submission)**
```python
# User A가 작성해야 할 것
from beacon.models.base import BaseModel

class UserAModel(BaseModel):
    input_type = "roi"  # or "voxel"

    def fit(self, X, y): ...
    def predict(self, X): ...
```
- 장점: 완전한 재현 가능
- 단점: 사용자 부담 큼, 의존성 충돌

**Option B: 예측 결과만 제출 (Prediction Submission)** ⭐ 권장
```bash
# User A가 자기 모델로 예측 생성
python my_model.py --output predictions.npy

# BEACON CLI로 평가
beacon evaluate --predictions predictions.npy --benchmark BM-SEX
```
- 장점: 모델 구조 무관, 간단
- 단점: 재현 검증 어려움

**Option C: 컨테이너 제출 (Docker)**
```bash
# User A가 Docker image 제출
docker run user-a-model --input /data --output /predictions
```
- 장점: 환경 독립적
- 단점: 무거움, 진입장벽

### Q2. 결과를 어떻게 중앙에 모을 것인가?

**Option 1: GitHub PR 방식** (현실적)
```
Transconnectome/beacon-benchmark
└── submissions/
    ├── kimbo_swift_001.yaml
    ├── userA_mymodel_001.yaml  ← PR로 제출
    └── userB_newmodel_001.yaml
```

**Option 2: HuggingFace 활용** ⭐ 권장
```
HuggingFace Spaces: beacon-benchmark (웹앱 호스팅)
HuggingFace Dataset: beacon-results (결과 저장)
```

**Option 3: 자체 서버**
- API endpoint로 결과 수신
- 비용/관리 부담

### Q3. 제출 결과가 진짜인지 어떻게 검증할 것인가?

| 방법 | 난이도 | 신뢰도 |
|------|--------|--------|
| Honor system (자기 신고) | 쉬움 | 낮음 |
| 코드 공개 요구 | 중간 | 중간 |
| Hidden test set | 어려움 | 높음 |
| 자동 재현 파이프라인 | 매우 어려움 | 매우 높음 |

---

## PM 제안: 3-Phase 계획

### Phase 1: GitHub-based (지금 가능)

```
구조:
beacon-benchmark/
├── submissions/           ← 새 폴더
│   └── README.md         ← 제출 가이드
├── results/              ← 로컬 테스트용 (gitignore)
└── leaderboard/          ← 검증된 결과만
    └── verified_results.yaml
```

**제출 프로세스:**
1. User A가 fork → 자기 모델 테스트
2. `submissions/userA_model_001.yaml` 추가
3. PR 생성
4. Maintainer (kimbo) 가 검토 후 merge
5. CI가 자동으로 leaderboard 업데이트

**장점:** 지금 바로 가능, GitHub이 인프라 역할
**단점:** 수동 검토 필요, 확장성 제한

### Phase 2: HuggingFace Integration (1-2주)

```
┌─────────────────────────────────────────────┐
│         HuggingFace Spaces                  │
│  ┌─────────────────────────────────────┐   │
│  │     BEACON Web Dashboard            │   │
│  │  - Leaderboard (전체 결과)          │   │
│  │  - Submit (yaml 업로드)             │   │
│  │  - Compare (모델 비교)              │   │
│  └─────────────────────────────────────┘   │
│                    ↓                        │
│  ┌─────────────────────────────────────┐   │
│  │   HuggingFace Dataset               │   │
│  │   beacon-benchmark/results          │   │
│  │   (중앙 결과 저장소)                 │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
           ↑                    ↑
     kimbo 제출            User A 제출
```

**장점:** 무료 호스팅, 커뮤니티 접근성, Dataset versioning
**단점:** HuggingFace 의존

### Phase 3: Automated Verification (장기)

```
Hidden Test Set 구조:
┌──────────────────┐
│  Public Data     │ ← 모두 접근 가능 (train/val)
├──────────────────┤
│  Hidden Test     │ ← 서버에서만 접근 (20%)
└──────────────────┘

제출 → 자동 평가 → 결과 공개
```

---

## 즉시 실행 가능한 액션

### Action 1: 제출 가이드 작성
```markdown
# How to Submit Your Model

1. Run BEACON benchmark on your model
2. Generate eval.yaml with schema v1.2
3. Submit via GitHub PR to `submissions/`
```

### Action 2: submissions/ 폴더 구조
```
submissions/
├── README.md              # 제출 가이드
├── TEMPLATE.yaml          # yaml 템플릿
└── verified/              # 검증된 결과
    ├── swift_sex_001.yaml
    └── ...
```

### Action 3: 자동 리더보드 업데이트
```yaml
# .github/workflows/update-leaderboard.yml
on:
  push:
    paths: ['submissions/**']
jobs:
  update:
    - aggregate submissions/*.yaml
    - update leaderboard/
```

---

## 결론: 권장 로드맵

| Phase | 목표 | 기간 | 핵심 |
|-------|------|------|------|
| **1** | GitHub PR 기반 제출 | 지금 | `submissions/` 폴더 + 가이드 |
| **2** | HuggingFace 통합 | 1-2주 | Spaces + Dataset |
| **3** | Hidden test + 자동 검증 | 1-2달 | 신뢰성 확보 |

**가장 현실적인 첫 단계:**
1. `submissions/` 폴더 만들기
2. 제출 가이드 (SUBMISSION.md) 작성
3. yaml 템플릿 제공
4. PR 기반 워크플로우

---

*Last updated: 2026-01-04*
