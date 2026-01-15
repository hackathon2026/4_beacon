# Literature Guide: Naturalistic Neuroscience & Benchmarking

> **목적**: 논자시 킥오프 전까지 스스로 관점을 세우기 위한 읽기 가이드
> Created: 2026-01-15
> Updated: 2026-01-15
> For: 김보겸 박사과정

---

## TL;DR: Naturalistic Paradigm의 고유 가치

**핵심 질문**: "Naturalistic fMRI가 Resting-state보다 나은 점이 무엇인가?"

**답변 (문헌 근거)**:
1. **Prediction 성능**: Movie FC가 Rest FC보다 cognition/emotion 예측 더 잘함 ([Finn & Bandettini 2021](https://doi.org/10.1016/j.neuroimage.2021.117963))
2. **Brain State Dynamics**: Movie viewing이 더 풍부하고 구분 가능한 brain states 유발 ([Meer et al. 2020](https://doi.org/10.1038/s41467-020-18717-w))
3. **Temporal Alignment**: 자극의 시간 구조가 뇌 반응에 정보를 담음 ([Hasson 2008](https://doi.org/10.1523/JNEUROSCI.3506-08.2008))

**따라서**: Naturalistic의 고유 가치는 **temporal dynamics**와 **stimulus-locked processing**에 있음.
- Sex/Age prediction (temporal mean 사용)은 이 고유 가치를 활용하지 않음
- Naturalistic-Specific task = 시간 구조를 활용하는 예측 (Event boundary, Arousal tracking 등)

---

## 핵심 질문 3가지

이 문서를 읽으며 답해야 할 질문:

1. **"Naturalistic"은 정말 ecological하게 valid한가?**
2. **Movie watching의 과학적 한계는 무엇인가?**
3. **좋은 벤치마크는 어떤 속성을 가져야 하는가?**

---

## Part 0: Naturalistic의 고유 가치 (Positive Case)

> **이 섹션의 목적**: 비판만이 아닌, naturalistic paradigm이 **왜 가치 있는지**에 대한 문헌 근거

### 핵심 발견 1: Movie > Rest for Prediction

> **"Compared to the resting state, functional connectivity measured during naturalistic viewing—i.e., movie watching—yields more accurate predictions of trait-like phenotypes in the domains of both cognition and emotion."**
> - [Finn & Bandettini (2021) NeuroImage](https://doi.org/10.1016/j.neuroimage.2021.117963)

**구체적 발견**:
- HCP 7T 데이터 (N=176), Movie vs Rest 비교
- **3분 데이터**만으로도 trait 예측 가능
- **Social content가 높은 클립**이 예측 성능 가장 높음
- 동일 피험자, 동일 분석 방법 → Movie가 더 좋음

**의미**: Naturalistic paradigm이 Rest보다 **더 많은 개인차 정보**를 담음

### 핵심 발견 2: Richer Brain State Dynamics

> **"Brain states during movie viewing are reshaped from predominantly bistable transitions between two relatively indistinct states at rest, toward a sequence of well-defined functional states whose transitions are temporally aligned to specific features of the movie."**
> - [Meer et al. (2020) Nature Communications](https://doi.org/10.1038/s41467-020-18717-w)

**구체적 발견**:
- Rest: 2개의 모호한 상태 사이 전환
- Movie: 여러 개의 **명확히 구분되는 상태**
- 상태 전환이 **영화 특성과 시간적으로 정렬**됨

**의미**: Movie viewing이 뇌의 **더 풍부한 dynamics**를 유발

### 핵심 발견 3: Temporal Receptive Windows

> **"Different brain regions have different 'temporal receptive windows' - the timescale over which they integrate information. Primary sensory regions respond to fast-changing inputs, while higher-order association areas integrate information over longer timescales."**
> - [Hasson et al. (2008) J Neurosci](https://doi.org/10.1523/JNEUROSCI.3506-08.2008)

**구체적 발견**:
- V1, A1: 초 단위 integration
- TPJ, PFC: 분 단위 integration
- **시간 구조를 scramble하면** 고차 영역 반응 사라짐 ([Lerner et al. 2011](https://doi.org/10.1523/JNEUROSCI.3684-10.2011))

**의미**: **시간 구조 자체가 정보**를 담음 → temporal mean으로는 이 정보 손실

### 최신 연구 (2023-2025)

| 논문 | 핵심 발견 | 링크 |
|------|----------|------|
| Xu et al. (2024) Cereb Cortex | Brain age: Movie vs Rest 비슷하지만 다른 connections 기여 | [링크](https://doi.org/10.1093/cercor/bhad407) |
| MIT Press (2024) | Movie FC reliability ≥ Rest, TPJ에서 더 좋음 | [링크](https://doi.org/10.1162/imag_a_00411) |
| bioRxiv (2025) | Feature-specific temporal alignment이 prediction에 중요 | [링크](https://doi.org/10.1101/2025.11.07.687226) |
| Predictive representations (2023) | Hierarchical predictive coding in naturalistic | [링크](https://doi.org/10.1038/s41467-023-39355-y) |

### Naturalistic-Specific vs Naturalistic-Neutral Tasks

위 문헌 근거를 바탕으로 task를 분류:

| 분류 | 정의 | 예시 |
|------|------|------|
| **Naturalistic-Specific** | 시간 구조/dynamics를 활용하는 예측 | Event boundary, Arousal tracking, Memory encoding |
| **Naturalistic-Neutral** | Temporal mean 사용, Rest에서도 동등 | Sex classification, Age regression (temporal mean) |

**BEACON 원칙**: Naturalistic-Specific tasks가 벤치마크의 **핵심 가치**

---

## Part 1: "Naturalistic"의 정의 문제

### 핵심 발견

> **"Naturalistic behavior, by definition, is characterized by context-sensitivity and variability. Constraining what counts as 'natural' or 'in the wild' exposes a tension in the very rationale for studying behavior in context."**
> - Nemati (2024)

### 스펙트럼으로서의 "자연스러움"

```
Task fMRI          Movie fMRI           VR/Interactive        Real Life
    │                   │                    │                    │
    ▼                   ▼                    ▼                    ▼
0.5초 자극          1-2시간 영화         가상현실 상호작용      24시간
버튼 반응           Passive viewing      Semi-active           Active
완전 통제           부분 통제            제한된 통제           통제 없음
```

**문제**: "Naturalistic fMRI"는 스펙트럼의 왼쪽에 더 가깝다.

### 읽어야 할 논문 (우선순위 순)

| # | 논문 | 핵심 기여 | 읽을 이유 |
|---|------|----------|----------|
| **1** | **Nemati (2024) "What is 'Natural' about Naturalistic Neuroscience?"** | 철학적 비판 | 정의의 불명확성 지적 |
| 2 | Sonkusare et al. (2019) TiCS "Naturalistic Stimuli in Neuroscience" | 표준 리뷰 | 장점/한계 균형잡힌 서술 |
| 3 | Ulanovsky (2024) "Natural Neuroscience" MIT Press | 책, 종합적 | 방법론 전체 조망 |
| 4 | Toward a neuroscience of natural behavior (2024) Curr Opin Neurobiol | 최신 프레임워크 | 현재 방향성 |

### 비판적으로 읽을 포인트

- "Naturalistic"이라는 용어가 **rhetorical**(수사적)으로 사용되고 있지 않은가?
- **정의 없이** 진보를 주장하고 있지 않은가?
- Movie watching이 "자연스럽다"는 주장의 **근거**는 무엇인가?

---

## Part 2: Movie-Watching Paradigm의 한계

### 핵심 발견 (반드시 인지할 것)

> **"Using a specific movie in neuroscience should be treated similarly to using a particular task, requiring a comparable characterization of the constituent cognitive elements. Broad generalizations about 'naturalistic imaging' or 'movie watching' are not warranted."**
> - Hebart et al. (2024) bioRxiv

### 구체적 한계 목록

| 한계 | 근거 논문 | 의미 |
|------|----------|------|
| **1. 영화 간 변동성** | Hebart et al. (2024) | ISC가 높은 영역이 오히려 영화 간 변동성 큼 → 일반화 불가 |
| **2. Passive viewing** | Science Advances (2024) | Movie watching은 hierarchy가 "평탄화"됨 → 실제 능동적 인지와 다름 |
| **3. 개인차 필터링** | Finn et al. (2020) | ISC는 공유 반응만 포착, 개인 차이 무시 |
| **4. 시간 정보 손실** | SCAN (2023) | FC는 정적 측정 → 정서 경험의 temporal dynamics 놓침 |
| **5. 사회적 맥락 부재** | Social Neuroscience (2024) | MRI는 ecological validity 낮음, 사회적 상황 단순화 |

### 읽어야 할 논문 (우선순위 순)

| # | 논문 | 핵심 기여 | 읽을 이유 |
|---|------|----------|----------|
| **1** | **Hebart et al. (2024) "Between-movie variability..." bioRxiv** | 영화 간 변동성 | **가장 직접적인 비판** |
| **2** | **Finn et al. (2020) "Idiosynchrony"** | 개인차 방법론 | ISC의 한계 + 대안 제시 |
| 3 | Science Advances (2024) "Flattening of brain hierarchy" | 뇌 계층 평탄화 | Passive viewing의 신경적 근거 |
| 4 | SCAN (2023) "Probing neurodynamics of experienced emotions" | 시간 정보 손실 | Emotion 연구 한계 |
| 5 | eLife (2024) "Mapping patterns of thought..." | 경험 샘플링 한계 | 방법론적 한계 |

### Movie Watching이 할 수 있는 것

한계만 있는 것은 아님:

| 장점 | 근거 |
|------|------|
| Resting-state보다 높은 신뢰도 | Vanderwal et al. (2017) |
| 풍부한 뇌 상태 역동성 | Meer et al. (2020) Nature Comm |
| 소아 연구에 적합 (움직임 감소) | 다수 연구 |

**핵심**: 한계를 **인정하면서** 장점을 활용하는 것이 과학적 태도

---

## Part 3: Ecological Validity의 트레이드오프

### 핵심 긴장

> **"An essential tension can be found between researchers interested in ecological validity and those concerned with maintaining experimental control... The cost of using rich, ecologically valid, unmanipulated stimuli is a decrease of experimental control."**
> - PMC8631428

### 문제의 양 극단

**극단 1: 과도한 통제**
```
- "Experimental Endemism": 너무 특수해서 재현 불가
- 실제 뇌 기능을 반영하지 못하는 모델
- 예: 0.5초 단어 제시 → 실제 언어 처리와 다름
```

**극단 2: 과도한 자연스러움**
```
- 메커니즘 분리 불가능
- 혼란 변수 통제 불가
- 결과 해석 모호
```

### 대안적 접근들

| 접근 | 설명 | 논문 |
|------|------|------|
| **VR/AR** | Control + Ecological validity 중간 | PMC4675850 |
| **Second-person neuroscience** | Interactive paradigm | Nature Rev Neurosci (2019) |
| **Portable neuroimaging** | 실제 환경에서 측정 | PMC6887532 |
| **Lab + Field 결합** | 실험실 + 실생활 추적 | 여러 연구 |

### 읽어야 할 논문

| # | 논문 | 핵심 기여 |
|---|------|----------|
| **1** | **PMC8631428 "Challenging Paradigms Through Ecological Neuroscience"** | Control vs Validity 논쟁 정리 |
| 2 | Social Neuroscience (2024) MRI + EMA 체계적 리뷰 | fMRI ecological validity 한계 |
| 3 | PMC4675850 VR 논문 | 대안적 접근 |

---

## Part 4: 좋은 벤치마크의 속성

### 핵심 발견

> **"When a classifier as simple as logistic regression is applied to feature-engineered fMRI data, it can match or even outperform more sophisticated recent models."**
> - NeuroImage (2024)

→ **정확도만으로는 부족**, 더 많은 기준 필요

### Leenings et al. (2022)의 벤치마크 기준

| 기준 | 설명 | BEACON 적용 |
|------|------|-------------|
| **Explainability** | 모델이 무엇을 학습했는지 이해 | Failure mode 분석 |
| **Robustness** | 다른 데이터셋/사이트에서도 작동 | Cross-dataset 평가 |
| **Uncertainty** | 모델이 모르는 것을 아는지 | Confidence estimation |
| **Computational efficiency** | 실용적 자원 요구량 | 리포트 포함 |
| **Code quality** | 재현 가능성 | 공개 코드 |

### 추가 기준 (일반 ML 벤치마크)

| 기준 | 설명 |
|------|------|
| **Clear task definition** | 태스크가 명확히 정의됨 |
| **Transparent evaluation** | 평가 방법 투명 |
| **Appropriate difficulty** | Chance < Performance < Ceiling |
| **Community adoption** | 커뮤니티가 사용 |

### 읽어야 할 논문

| # | 논문 | 핵심 기여 |
|---|------|----------|
| **1** | **Leenings et al. (2022) NeuroImage** | fMRI 벤치마크 권고안 |
| **2** | **NeuroImage (2024) "Simple but tough-to-beat baseline"** | 단순 모델의 중요성 |
| 3 | Comm Biol (2024) "Individual characteristics outperform rsfMRI" | fMRI 예측 한계 |
| 4 | FOMO 2025 Challenge | 최신 뇌 영상 벤치마크 |

---

## Part 5: Second-Person Neuroscience (대안적 패러다임)

### 핵심 개념

> **"Second-person neuroscience is based on the assumption that social cognition during social interaction is fundamentally different than social cognition during social observation."**
> - Nature Reviews Neuroscience (2019)

### Movie Watching vs Interactive Paradigm

| 측면 | Movie Watching | Second-Person |
|------|---------------|---------------|
| 관점 | Third-person (관찰) | Second-person (상호작용) |
| 참여 | Passive | Active |
| 사회성 | 없음 | 있음 |
| 실시간 | 없음 | 있음 |
| 상호성 | 없음 | 있음 |

### Hyperscanning의 한계

> **"It is quite possible that by doing the same task in the same environment, two brains activate in similar ways, having little to do with the presence of the other human."**
> - Neuron (2020)

### 읽어야 할 논문

| # | 논문 | 핵심 기여 |
|---|------|----------|
| 1 | Nature Rev Neurosci (2019) "Second-person neuroscience" | 개념 정립 |
| 2 | Perspectives on Psych Sci (2024) Active Inference 접근 | 최신 이론 |
| 3 | Neuron (2020) "Hyperscanning: Beyond the Hype" | 비판적 관점 |

---

## Part 6: Brain Foundation Models 평가

### 현재 평가 방식의 문제

> **"Model evaluations remain heterogeneous and largely limited, making it challenging to assess their practical off-the-shelf utility... The lack of common tasks makes understanding the state of the art challenging."**
> - EEG Foundation Models Survey (2025)

### 주요 모델들의 평가 방식

| 모델 | 평가 데이터 | 평가 지표 | 한계 |
|------|-----------|----------|------|
| Brain-JEPA | UK Biobank, HCP | Age, Sex, Disease | Demographic 위주 |
| SwiFT | Various | Classification | 표준화 부족 |
| NeuroSTORM | Multiple | Diverse tasks | 최신, 검증 필요 |

### 읽어야 할 논문

| # | 논문 | 핵심 기여 |
|---|------|----------|
| 1 | Brain-JEPA (NeurIPS 2024) | 현재 SOTA |
| 2 | NeuroSTORM (2025) | 새로운 벤치마크 제안 |
| 3 | Brain FM Survey (arXiv 2025) | 전체 조망 |

---

## 읽기 계획 (우선순위)

### Tier 1: 반드시 읽어야 함 (해커톤 전)

| # | 논문 | 왜 중요 | 예상 시간 |
|---|------|--------|----------|
| 1 | **Hebart et al. (2024) bioRxiv - Between-movie variability** | Movie watching 비판의 핵심 | 2h |
| 2 | **Nemati (2024) - What is 'Natural'?** | 정의 문제 | 1.5h |
| 3 | **Leenings et al. (2022) - Benchmark recommendations** | 벤치마크 기준 | 1.5h |
| 4 | **Finn et al. (2020) - Idiosynchrony** | ISC 한계 + 대안 | 2h |

**총 예상 시간: 7시간**

### Tier 2: 해커톤 중 또는 직후

| # | 논문 | 왜 중요 |
|---|------|--------|
| 5 | Sonkusare et al. (2019) TiCS | 표준 리뷰 |
| 6 | PMC8631428 Ecological Neuroscience | Control vs Validity |
| 7 | Nature Rev Neurosci (2019) Second-person | 대안 패러다임 |
| 8 | NeuroImage (2024) Simple baseline | 벤치마크 겸손함 |

### Tier 3: 논자시 준비 기간

| # | 논문 | 왜 중요 |
|---|------|--------|
| 9 | Brain-JEPA (NeurIPS 2024) | 현재 SOTA 이해 |
| 10 | NeuroSTORM (2025) | 새로운 벤치마크 |
| 11 | Neuron (2020) Hyperscanning critique | 비판적 시각 |
| 12 | Social Neurosci (2024) MRI + EMA | 방법론 한계 |

---

## 관점 형성을 위한 질문들

### 읽으면서 답해야 할 질문

**정의에 관해:**
1. "Naturalistic"이라는 용어를 어떻게 정의할 것인가?
2. 내 벤치마크는 이 정의에 부합하는가?
3. 정의의 한계를 어떻게 인정할 것인가?

**한계에 관해:**
4. Movie watching의 한계 중 내 연구에서 가장 문제가 되는 것은?
5. 이 한계를 어떻게 완화할 수 있는가?
6. 한계에도 불구하고 할 수 있는 것은 무엇인가?

**벤치마크에 관해:**
7. 내 벤치마크는 정확도 외에 무엇을 평가하는가?
8. 단순한 baseline과 비교했을 때 Foundation Model의 가치는?
9. 커뮤니티가 내 벤치마크를 사용할 이유는?

**대안에 관해:**
10. Interactive paradigm을 포함할 수 있는가?
11. 포함할 수 없다면, 그 한계를 어떻게 인정할 것인가?
12. Future work로 제안할 수 있는 방향은?

---

## 내 관점 정리 템플릿

논문을 읽은 후 아래를 채워보세요:

```markdown
## 내 관점 정리

### 1. Naturalistic의 정의
나는 "naturalistic"을 다음과 같이 정의한다:
[작성]

이 정의의 한계:
[작성]

### 2. Movie watching의 가치와 한계
할 수 있는 것:
[작성]

할 수 없는 것:
[작성]

BEACON에서의 입장:
[작성]

### 3. 좋은 벤치마크의 조건
BEACON이 갖춰야 할 것:
1. [작성]
2. [작성]
3. [작성]

### 4. 연구 질문
내가 답하고 싶은 질문:
[작성]

이 질문이 중요한 이유:
[작성]

이 데이터/방법으로 답할 수 있는 근거:
[작성]
```

---

## 참고 문헌 (전체)

### Naturalistic Neuroscience 정의
- Nemati (2024) "What is 'Natural' about Naturalistic Neuroscience?" philsci-archive
- Sonkusare et al. (2019) "Naturalistic Stimuli in Neuroscience" TiCS
- Ulanovsky (2024) "Natural Neuroscience" MIT Press
- "Toward a neuroscience of natural behavior" (2024) Curr Opin Neurobiol

### Movie-Watching 한계
- Hebart et al. (2024) "Between-movie variability..." bioRxiv
- Finn et al. (2020) "Idiosynchrony" NeuroImage
- "Flattening of brain hierarchy" (2024) Science Advances
- "Probing neurodynamics of experienced emotions" (2023) SCAN
- "Mapping patterns of thought during movie-watching" (2024) eLife

### Ecological Validity
- "Challenging Paradigms Through Ecological Neuroscience" PMC8631428
- Social Neuroscience (2024) MRI + EMA systematic review
- "Virtual Reality for Ecological Validity" PMC4675850

### Benchmarking
- Leenings et al. (2022) "Recommendations for ML benchmarks" NeuroImage
- "Simple but tough-to-beat baseline for fMRI" (2024) NeuroImage
- "Individual characteristics outperform rsfMRI" (2024) Comm Biol
- FOMO 2025 Challenge

### Second-Person Neuroscience
- "Using second-person neuroscience" (2019) Nature Rev Neurosci
- "Active-Inference Approach" (2024) Perspectives on Psych Sci
- "Hyperscanning: Beyond the Hype" (2020) Neuron

### Brain Foundation Models
- Brain-JEPA (NeurIPS 2024)
- NeuroSTORM (2025)
- Brain FM Survey (arXiv 2025)
