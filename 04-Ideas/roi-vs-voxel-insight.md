# ROI vs Voxel: NBB의 진짜 Research Question

> 작성일: 2025-12-19
> 맥락: Brain-JEPA 논문 스터디 중 발견한 통찰

---

## 고민의 시작

Brain-JEPA를 공부하다가 의문이 생김:

### Brain-JEPA vs SwiFT 비교가 논문에 있긴 한데...

| | SwiFT | Brain-JEPA |
|---|---|---|
| Input | Voxel (수만 개) | ROI (450개) |
| 결과 | 낮음 | 높음 |

**Brain-JEPA 승!** ...인가?

---

## 의문: 이게 공정한 비교야?

```
SwiFT:      Voxel → 모델 → 결과
Brain-JEPA: ROI   → 모델 → 결과
```

**입력 자체가 다른데 비교가 가능해?**

- 모델 성능 차이인지?
- 입력 차원 차이인지?
- 학습 방법 (JEPA vs MIM) 차이인지?

→ **분리가 안 됨**

---

## 처음 생각: NBB가 공정한 비교를 하면 되지 않나?

> "같은 데이터, 같은 task로 여러 모델 돌려서 공정한 비교 제공"

**근데 문제:**
- Brain-JEPA는 ROI input만 받음
- SwiFT는 Voxel input 받음
- 입력을 통일할 수가 없음

→ **결국 공정한 비교 불가능**

---

## 깨달음: 질문을 바꿔야 한다

### ❌ 잘못된 질문
> "모델 A vs 모델 B, 뭐가 더 좋아?"

→ 입력이 다르니까 답할 수 없음

### ✅ 올바른 질문
> "어떤 task에 어떤 접근법(ROI vs Voxel)이 적합해?"

→ 이건 과학적으로 의미 있는 질문

---

## 새로운 Research Question

> **"Naturalistic fMRI에서 ROI-level 정보로 충분한 task는 무엇이고,
> Voxel-level 정보가 필요한 task는 무엇인가?"**

### 이 질문이 중요한 이유

| Task | ROI로 충분? | Voxel 필요? | 가설 |
|------|-------------|-------------|------|
| Scalar (Age, Sex) | ? | ? | ROI로 충분할 듯 (global feature) |
| Timeseries (Surprisal) | ? | ? | 모르겠음 |
| Event (Boundary) | ? | ? | Voxel 필요할 수도 (fine-grained) |

### 과학적 의미

1. **ROI로 충분하면**
   - 계산 효율적 (450 vs 수만)
   - 해석 쉬움 (어떤 영역인지 알 수 있음)
   - 노이즈 감소 (평균 내니까)

2. **Voxel이 필요하면**
   - 어떤 공간 정보가 중요한지 알 수 있음
   - ROI 평균이 놓치는 패턴이 있다는 증거
   - 더 정교한 전처리/모델 필요

---

## NBB의 진짜 Contribution

### 기존 문제
- 각 논문이 자기 모델만 보여줌
- 입력 형태가 달라서 비교 불가
- "우리가 SOTA" 주장만 난무

### NBB가 제공할 수 있는 것

**모델 비교표가 아니라, Task별 접근법 가이드:**

> "emotion tracking 하고 싶으면 ROI 모델로 충분"
> "event boundary 잡으려면 Voxel 모델 필요"

→ 연구자들에게 **실용적 가이드** 제공

---

## 실험 설계 시사점

### 해야 할 것
1. 같은 task에 ROI 모델과 Voxel 모델 둘 다 돌리기
2. Task별로 성능 차이 분석
3. 차이가 큰 task에서 왜 그런지 해석

### 보고할 것
- "Brain-JEPA가 SwiFT보다 좋다" (X)
- "이 task는 ROI로 충분하고, 저 task는 Voxel이 필요하다" (O)

---

## 한줄 정리

> **모델 경쟁이 아니라 접근법 적합성을 보여주는 것이 NBB의 contribution**

---

## 후속 질문 (추후 탐구)

- [ ] ROI 평균이 놓치는 정보가 정확히 뭐지?
- [ ] Task 복잡도와 필요한 입력 해상도 사이 관계?
- [ ] Hybrid 접근 (ROI + Voxel subset) 가능?

---

#nbb #research-question #roi #voxel #insight
