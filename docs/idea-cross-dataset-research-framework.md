# Cross-Dataset fMRI Learning: 세 논문의 재구성

> 융합연구자 관점 (뇌-심리-AI)
> Created: 2025-01-10

---

## 공통 철학: 왜 이 연구가 필요한가?

현재 fMRI Foundation Model 연구의 근본적 한계:

```
[현재 상태]
UK Biobank 40,000명 → 모델 학습 → "뇌를 이해했다"고 주장

[문제]
- 모두 resting-state (아무것도 안 하는 뇌)
- 모두 비슷한 인구 (백인, 서양인, 중산층)
- 모두 같은 scanner 환경
```

**핵심 질문**: 이렇게 학습된 모델이 정말 "뇌"를 이해한 것인가, 아니면 "UK Biobank에서 resting-state로 측정된 뇌"를 이해한 것인가?

**이 연구가 답할 수 있는 것**: Naturalistic paradigm (실제 세계와 유사한 자극)에서, 다양한 조건에서, 뇌 표상의 **일반성(generality)**을 검증

---

## 논문 1: 벤치마크 → 과학적 질문으로

### 약한 버전 (Engineering 중심)
> "Naturalistic fMRI Cross-Dataset Benchmark"
> - 8개 데이터셋 평가
> - Leave-one-dataset-out protocol

**문제**: "우리가 데이터 많이 모았어요, 평가해봤어요" → So what?

### 강한 버전 (Science 중심)

#### 연구 제목
> **"Do Foundation Models Learn 'Brain' or 'Dataset'?
> Testing Representational Generality Across Naturalistic Cognitive Experiences"**

#### 핵심 연구 질문
> 서로 다른 인지 경험(영화 시청, 오디오 청취, 이야기 읽기)에서 학습된 뇌 표상이 **공유되는 구조(shared structure)**를 가지는가?

#### 왜 이게 중요한가 (과학적 필요성)

**인지과학적 맥락**:
- 인간은 영화를 보든, 음악을 듣든, 책을 읽든 "이야기"를 이해함
- 이 **modality-invariant narrative processing**이 뇌에 어떻게 구현되어 있는가?
- 기존 연구: 단일 자극에서 ISC(피험자 간 상관) 연구 → 일반화 불가

**AI 맥락**:
- LLM은 text만으로 학습해도 vision task에 일부 transfer됨 (multimodal alignment)
- 뇌도 마찬가지인가? 오디오로 학습된 표상이 비디오에 transfer되는가?
- **Foundation Model이 이 "인간 뇌의 일반성"을 포착했다면, cross-modality transfer가 가능해야 함**

#### 구체적 가설

```
H1: Foundation Model은 같은 modality 내에서는 transfer 성공
    (영화A → 영화B: OK)

H2: 다른 modality로는 transfer 실패
    (영화 → 오디오 스토리: Fail)

H3: 만약 H2가 참이면, 현재 Foundation Model은
    "뇌의 일반적 표상"이 아닌 "자극 특이적 표상"을 학습한 것
```

#### Contribution 재정의

| 측면 | 기여 |
|------|------|
| **인지과학** | Modality-invariant processing의 존재/부재 검증 |
| **AI** | Foundation Model의 진정한 일반화 능력 평가 |
| **방법론** | Cross-paradigm evaluation protocol 제시 |

---

## 논문 2: 분석 → 인과적 이해로

### 약한 버전 (Descriptive)
> "When Does Cross-Dataset Transfer Fail?"
> - Ablation study
> - 요소별 영향 분석

**문제**: "이거 안 되고, 저거 안 되고" → 그래서?

### 강한 버전 (Mechanistic)

#### 연구 제목
> **"The Hierarchy of Variance in Neural Representations:
> Disentangling Stimulus, Individual, and Measurement Sources"**

#### 핵심 연구 질문
> 뇌 활동의 분산(variance) 중 얼마나 많은 부분이 **자극(stimulus)**, **개인(individual)**, **측정(scanner)**에 기인하는가? 그리고 Foundation Model은 어느 수준의 variance를 포착하는가?

#### 왜 이게 중요한가 (과학적 필요성)

**심리학적 맥락**:
```
전통적 심리학의 가정:
  "같은 자극 → 같은 뇌 반응" (자극 결정론)

실제:
  같은 영화를 봐도 뇌 반응이 다름 (개인차)
  같은 사람이 다른 날 봐도 다름 (측정 노이즈)
  다른 scanner로 찍으면 또 다름 (기기 효과)
```

**핵심 질문**: 이 variance들의 **상대적 크기**는 얼마인가?

| Variance Source | 의미 | Foundation Model에 대한 함의 |
|-----------------|------|------------------------------|
| **Stimulus** | 자극에 따른 뇌 반응 차이 | 이걸 포착하면 "task understanding" |
| **Individual** | 개인의 trait/state 차이 | 이걸 포착하면 "personalization" 가능 |
| **Measurement** | Scanner/protocol 차이 | 이건 **노이즈**, 제거해야 함 |

#### Variance Decomposition Framework

```
Total Variance = V_stimulus + V_individual + V_measurement + V_residual

질문: Foundation Model의 representation은 어떤 variance를 설명하는가?

만약 V_measurement를 주로 설명 → 모델이 "scanner"를 학습한 것
만약 V_stimulus를 주로 설명 → 모델이 "task"를 학습한 것
만약 V_individual를 설명 → 모델이 "개인차"를 포착한 것 (가장 가치 있음)
```

#### 구체적 가설

```
H1: 현재 Foundation Model은 V_stimulus > V_individual > V_measurement 순으로 설명
    (자극 효과가 지배적)

H2: Cross-dataset transfer 실패는 주로 V_measurement 때문
    (harmonization으로 해결 가능)

H3: 또는, Cross-dataset transfer 실패는 V_stimulus 때문
    (자극이 다르면 transfer 불가 → 근본적 한계)
```

#### Contribution 재정의

| 측면 | 기여 |
|------|------|
| **심리학** | 뇌 반응에서 자극/개인/측정의 상대적 기여 정량화 |
| **신경과학** | Individual difference의 신경적 기반 이해 |
| **AI** | Foundation Model이 "무엇을" 학습하는지 해석 |

---

## 논문 3: 방법론 → 인간 학습과의 연결로

### 약한 버전 (Engineering trick)
> "Efficient Fine-Tuning Strategies"
> - LoRA, Adapter 비교
> - 계산 효율성

**문제**: "이 방법이 더 효율적" → 기술 블로그 수준

### 강한 버전 (Cognitive Science 연결)

#### 연구 제목
> **"Few-Shot Brain Learning:
> Can Neural Foundation Models Generalize Like Humans Do?"**

#### 핵심 연구 질문
> 인간은 몇 번의 경험만으로 새로운 개념을 학습한다 (few-shot learning). Foundation Model도 적은 뇌 데이터로 새로운 인지 과제를 학습할 수 있는가? 어떤 조건에서 가능한가?

#### 왜 이게 중요한가 (과학적 필요성)

**인지과학적 맥락**:
```
인간 학습의 특징:
  - 한 번 보고 얼굴 기억 (one-shot)
  - 몇 개 예시로 개념 형성 (few-shot)
  - 이전 지식을 새 상황에 적용 (transfer)

Deep Learning의 전통적 문제:
  - 수천~수만 예시 필요
  - 새 도메인에서 from scratch 학습
  - Transfer가 제한적
```

**질문**: Foundation Model이 "사전 지식"으로 작동한다면, 인간처럼 few-shot 학습이 가능해야 한다.

#### Cognitive-Inspired Framework

```
인간 학습 전략           AI Fine-tuning 전략         검증 가설
─────────────────────────────────────────────────────────────
Schema activation    →   Full fine-tuning         기존 지식 전체 수정
  (기존 스키마 수정)

Slot filling         →   Adapter/LoRA             기존 구조 유지, 일부만 수정
  (기존 구조에 채우기)

Analogical transfer  →   Meta-learning            유사 과제에서 학습 방법 학습
  (유사 상황에서 추론)

Exemplar memory      →   In-context learning      예시 기반 즉시 적용
  (예시 기억 후 적용)
```

#### 구체적 가설

```
H1: Fine-tuning 전략의 효과는 "source-target 유사도"에 따라 달라짐
    - 유사하면: Adapter로 충분 (slot filling)
    - 다르면: Full fine-tuning 필요 (schema modification)

H2: Meta-learning은 "어떻게 학습하는가"를 학습
    → 새로운 paradigm에서도 빠른 적응 가능
    → 인간의 analogical transfer와 유사

H3: 효율적 fine-tuning이 가능한 조건 =
    Foundation Model이 "domain-general representation"을 학습한 조건
```

#### Contribution 재정의

| 측면 | 기여 |
|------|------|
| **인지과학** | 인간 학습 전략과 AI fine-tuning의 대응 관계 |
| **AI** | Low-resource setting에서의 optimal 전략 |
| **임상적** | 희귀 질환/소규모 연구에서 Foundation Model 활용 가이드 |

---

## 세 논문의 연결: Grand Narrative

```
┌─────────────────────────────────────────────────────────────────┐
│                    Grand Research Question:                      │
│  "Foundation Model은 정말 '뇌'를 이해했는가,                      │
│   아니면 '특정 조건의 뇌 데이터'를 외웠는가?"                      │
└─────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
   ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
   │   논문 1      │   │   논문 2      │   │   논문 3      │
   │  (현상 기술)   │   │  (원인 분석)   │   │  (해결책)     │
   │              │   │              │   │              │
   │ Cross-paradigm│   │ Variance     │   │ Few-shot    │
   │ 에서 실패하는가│   │ 분해로 원인   │   │ 학습으로     │
   │              │   │ 규명         │   │ 한계 극복    │
   └──────────────┘   └──────────────┘   └──────────────┘
          │                   │                   │
          └───────────────────┼───────────────────┘
                              ▼
   ┌─────────────────────────────────────────────────────────────┐
   │                    Unified Contribution:                      │
   │  "뇌의 일반적 표상"을 학습하기 위한 조건과 방법을 밝힘          │
   │  → 더 나은 Foundation Model 설계 원칙 제시                    │
   │  → 인간 인지의 일반화 메커니즘에 대한 통찰                     │
   └─────────────────────────────────────────────────────────────┘
```

---

## 요약: 각 논문의 "왜 필요한가"

| 논문 | 약한 질문 | 강한 질문 | 필요성 |
|------|----------|----------|--------|
| **1** | "여러 데이터셋에서 얼마나 잘 되나?" | "다양한 인지 경험에서 공유되는 뇌 표상이 있는가?" | 인간 인지의 modality-invariance 검증 |
| **2** | "언제 실패하나?" | "뇌 반응의 variance 중 무엇이 지배적인가?" | 개인차 vs 자극 효과의 근본적 이해 |
| **3** | "어떤 fine-tuning이 효율적인가?" | "AI가 인간처럼 few-shot 학습할 수 있는가?" | 인간 학습과 AI 학습의 대응 관계 |

이렇게 framing하면 각 논문이:
- **공학적 기여**: 방법론, 벤치마크, 가이드라인
- **과학적 기여**: 인지과학/신경과학적 통찰
- **철학적 함의**: "이해"란 무엇인가?

를 모두 담게 됩니다.

---

## Appendix: Variance Decomposition의 방법론적 근거

> 논문 2에서 사용하는 Variance Decomposition은 신규 방법론이 아닌, **10년 이상 축적된 확립된 프레임워크**입니다.

### 핵심 방법론적 기반

| 방법론 | 기원 | fMRI 적용 |
|--------|------|-----------|
| **G-Theory** (Generalizability Theory) | Cronbach 1960-70년대 | Variance를 다양한 facet으로 분해 |
| **ICC** (Intraclass Correlation) | 심리측정학 표준 | ICC = 개인차 Variance / 전체 Variance |
| **Mixed Effects Models** | 통계학 | Fixed effects (자극) vs Random effects (피험자, site) |
| **ISC Framework** | Naturalistic fMRI | Shared vs Individual vs Noise 분해 |

### 가장 직접적 선행연구

#### Gratton et al. (2018, Neuron)
> **"Functional Brain Networks Are Dominated by Stable Group and Individual Factors, Not Cognitive or Daily Variation"**

이 논문이 **정확히 이 분해**를 수행했습니다:

```
분해한 요소:
├── Group (모든 피험자 공유)
├── Individual (안정적 개인 특성)
├── Task-state (과제에 따른 변화)
└── Day-to-day (일간 변동)

결과:
→ Group + Individual이 지배적
→ Task-state와 Day-to-day는 상대적으로 작음
```

### 정량적 근거: 실제로 얼마나 설명되는가?

#### Elliott et al. (2020) - Meta-analysis

| 데이터 | ICC (개인차 비율) | 해석 |
|--------|------------------|------|
| Task-fMRI (90개 실험, N=1,008) | **0.397** (평균) | 40%만 안정적 개인차 |
| HCP 11개 과제 | 0.067-0.485 | 과제마다 크게 다름 |
| Resting-state FC | **0.29** (평균) | 30%만 개인차 |

**해석**: Task-fMRI variance의 **~60%는 측정 노이즈 또는 session 변동**

### Naturalistic fMRI 특화: ISC Framework

Nastase et al. (2019), Finn (2020)이 제안한 분해:

```
Total Brain Activity =
    Shared Stimulus-driven (모든 피험자 공유, 자극에 동기화)
  + Idiosyncratic (개인별 자극 반응)
  + Intrinsic (자극과 무관한 자발적 활동)
  + Noise (측정 오차)
```

이 Framework과의 대응:

| 본 연구의 용어 | ISC Framework 용어 |
|---------------|-------------------|
| V_stimulus | Shared stimulus-driven |
| V_individual | Idiosyncratic responses |
| V_measurement | Noise |
| V_residual | Intrinsic activity |

### 통계적 구현 방법

#### 1. ICC 기반 (가장 간단)
```
ICC = σ²_between-subject / (σ²_between-subject + σ²_within-subject)
```
AFNI의 `3dICC` 도구로 구현 가능

#### 2. Mixed Effects Model 기반
```r
# R formula 예시
response ~ stimulus + (1|subject) + (1|site) + (1|session)

# 분산 성분 추출
VarCorr(model)  # subject, site, session 각각의 variance
```

#### 3. ISC 기반 (Naturalistic 특화)
```
ISC = 피험자 간 시계열 상관
    = Shared stimulus-driven variance의 추정치
```

### 필수 인용 논문

| 논문 | 인용 이유 |
|------|----------|
| **Gratton et al. (2018)** Neuron | 직접적 선행연구 - fMRI variance decomposition |
| **Elliott et al. (2020)** Psych Science | ICC meta-analysis - 정량적 근거 |
| **Nastase et al. (2019)** SCAN | ISC framework 방법론 |
| **Finn (2020)** NeuroImage | Idiosynchrony 개념 |
| **Chen et al. (2018)** HBM | ICC 방법론 neuroimaging 적용 |

### 본 연구의 Novelty

Variance Decomposition 자체는 확립된 방법론이지만, **Foundation Model 평가에 이를 적용한 연구는 없습니다**:

- 기존: "ICC로 측정 신뢰도 평가" 또는 "site effect 제거"
- 본 연구: "Foundation Model이 어떤 variance를 포착하는가?"를 분해로 검증

이것이 방법론적 novelty입니다.
