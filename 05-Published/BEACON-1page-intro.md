# BEACON: Benchmark for Ecological Assessment of Neural Function

> (가제) Brain Foundation Model 평가를 위한 표준 벤치마크
> 담당: 김보겸 | 목표: ICML 2026

---

## 한 줄 요약

**Brain Foundation Model이 인간의 neural function을 얼마나 잘 이해하는지 평가하는 표준 벤치마크**

---

## 왜 필요한가?

| 분야 | 벤치마크 | 결과 |
|------|----------|------|
| 단백질 | CASP (1994~) | AlphaFold 혁명 |
| NLP | GLUE/SuperGLUE | BERT/GPT 혁명 |
| **Brain AI** | **없음** | **??? → BEACON** |

**현재 문제**: Brain Foundation Model들이 무엇을 이해하고 있는지에 대한 task를 수행하지 않고 있음. 단순한 sex, age prediction으로 "우리가 SOTA"라고 주장. 진정한 의미로 BFM을 만들기 위해서. 

---

## BEACON의 세 가지 평가 트랙

| Track | Modality | 특징 | 예시 |
|-------|----------|------|------|
| **Naturalistic** | fMRI | 생태학적 타당성 | 영화 시청, 이야기 청취 |
| **Model-based** | fMRI | 해석 가능한 파라미터 | RL, 의사결정, 예측 코딩 |
| **Electrophysiology** | ECoG/EEG | 높은 시간 해상도 | ms 단위 temporal dynamics |

---

## 계층적 Neural Function 평가

```
쉬움                                                        어려움
  │                                                            │
  ▼                                                            ▼
Demographic → Perceptual → Semantic → Affective → Narrative
(성별, 나이)   (청각, 시각)  (언어, 놀람)  (감정, 각성)   (이야기, 이벤트)
```

**Output Type**: Scalar(단일값) → Timeseries(연속) → Event(희소 탐지)

---

## 비교 대상 모델

| 모델 | 입력 방식 | 강점 |
|------|----------|------|
| **Brain-JEPA** | ROI (450개) | 효율적, 해석 가능 |
| **SwiFT** | Voxel (4D) | 공간 정보 보존 |
| **NeuroMamba** | Long-sequence | 긴 시퀀스, 시간 역학 |
| Ridge, LSTM | - | Baseline |

---

## 핵심 연구 질문

1. **Model-Task Suitability**: 어떤 모델이 어떤 neural function에 적합한가?
2. **Spatial vs Temporal**: 공간 정보 vs 시간 역학, 언제 뭐가 중요한가?
3. **Gap Analysis**: 현재 모델들이 어디서 실패하는가?

---

## 기대 Contribution

1. **표준화된 벤치마크**: 공정한 비교 기준 제공
2. **3개 트랙**: Naturalistic + Model-based + Electrophysiology
3. **계층적 평가**: Perception → Affect → Narrative
4. **실용적 가이드**: 연구자를 위한 모델 선택 가이드
5. **Gap 분석**: 현재 한계 명확화 → 미래 연구 방향

---

## 타임라인

| 시기 | 마일스톤 |
|------|----------|
| ~1/28 | ICML 2026 제출 (Core: fMRI, Naturalistic 중심) |
| ~4월 | NeurIPS 2026 (Extended: ECoG, Model-based 추가) |

---

## Key Technology / Field

**Brain Foundation Models, Ecological Validity, fMRI, ECoG/EEG, Model-based Neuroscience, Naturalistic Paradigm, Neural Function, Temporal Dynamics, Multi-task Benchmark**

---

---

# 설득적 말하기 버전 (1분 피치)

## 오프닝 (문제 제기)

> "AlphaFold가 단백질 구조 예측을 혁신할 수 있었던 이유가 뭘까요?
> 바로 CASP라는 벤치마크가 30년간 공정한 경쟁의 장을 만들어왔기 때문입니다.
>
> 그런데 Brain AI 분야는요?
> 각 모델이 다른 데이터셋, 다른 기준으로 '우리가 최고'라고 주장합니다.
> 누가 진짜 좋은지, 어떤 모델을 써야 하는지 알 수가 없어요."

## 핵심 (솔루션)

> "BEACON은 이 문제를 해결합니다.
>
> 세 가지 트랙으로 Brain Foundation Model을 평가합니다:
> - 영화 보고 이야기 듣는 **Naturalistic**
> - RL, 의사결정 같은 **Model-based**
> - 밀리초 단위 시간 해상도의 **Electrophysiology**
>
> 그리고 perception에서 emotion, narrative까지
> 계층적으로 neural function을 평가합니다."

## 클로징 (임팩트)

> "BEACON이 완성되면, 연구자들은 더 이상
> '어떤 모델을 써야 하지?' 고민하지 않아도 됩니다.
>
> 'Emotion decoding에는 NeuroMamba가 좋고,
> Age prediction에는 SwiFT가 적합하다' —
> 이런 실용적인 가이드를 제공할 수 있습니다.
>
> Brain AI의 AlphaFold 순간을 앞당기는 것,
> 그게 BEACON의 목표입니다."

---

#beacon #발표 #1page #2025-12-23
