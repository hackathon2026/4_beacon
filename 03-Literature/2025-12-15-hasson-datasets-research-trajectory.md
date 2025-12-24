# Uri Hasson 교수 공개 데이터셋 분석 및 연구 흐름 (2001-2025)

> **작성일**: 2025-12-15
> **목적**: Naturalistic fMRI 분야 대가인 Uri Hasson 교수의 공개 데이터셋 현황과 20년간 연구 방향성 분석
> **제외**: Narratives (ds002345), Sherlock (ds001132) - 별도 분석 완료

---

## 1. 개요

### Uri Hasson 교수 프로필

| 항목 | 내용 |
|------|------|
| **소속** | Princeton University, Psychology & Princeton Neuroscience Institute |
| **총 인용** | 34,776회 (Google Scholar, 2025.12 기준) |
| **논문 수** | 171편 |
| **h-index** | 약 70+ |
| **연구 철학** | "Real-life → Lab" - 자연스러운 자극으로 뇌 기능 연구 |

### 핵심 기여

1. **Intersubject Correlation (ISC)** 개념 최초 도입 (2004 Science)
2. **Temporal Receptive Windows (TRW)** 계층 구조 발견 (2008)
3. **Brain-to-brain coupling** 프레임워크 정립 (2010-2012)
4. **Event segmentation** 신경 기반 규명 (2017)
5. **Deep Language Models ↔ Brain** 연결 (2022-현재)

---

## 2. 공개 데이터셋 상세표

### 2.1 Hasson Lab 직접 공개 (Narratives/Sherlock 제외)

| 항목 | Film Festival | Twilight Zone |
|------|---------------|---------------|
| **OpenNeuro ID** | ds004042 | ds001145 |
| **공개 연도** | 2022 | 2016/2019 |
| **피험자 수** | 20명 | ~17명 |
| **자극 유형** | 10개 단편 영화 + 구술 회상 | TV 에피소드 (Twilight Zone) |
| **자극 길이** | 각 2-8분 | ~22분 |
| **모달리티** | 시청각 (audiovisual) | 시청각 (audiovisual) |
| **TR** | - | - |
| **전처리** | BIDS format | BIDS format |
| **핵심 특징** | **Encoding + Recall** 패러다임 | Event boundary 연구에 최적 |
| **원 논문** | Lee, Chen, Hasson (2023) Data in Brief | Chen et al. (2016) Cerebral Cortex |
| **DOI** | 10.1016/j.dib.2022.108788 | 10.1093/cercor/bhv155 |

### 2.2 Janice Chen Lab 추가 데이터셋 (Hasson 공동연구)

| Dataset | 설명 | 공개 위치 |
|---------|------|----------|
| **Pieman** | 오디오 스토리 (~7분), 82 subjects | Narratives (ds002345) 내 포함 |
| **Tunnel Under the World** | 오디오 스토리 | jchenlab.johnshopkins.edu |
| **Green Eyes** | 오디오 스토리 | jchenlab.johnshopkins.edu |
| **Merlin + Sherlock Listening** | 오디오 버전 | jchenlab.johnshopkins.edu |

### 2.3 진행 중/비공개 프로젝트

| 프로젝트 | 설명 | 상태 |
|----------|------|------|
| **First 1,000 Days (1kD)** | 15 babies × 12h/day × 1000일 모니터링 | 진행 중 (Wellcome Leap 지원) |
| **ECoG Conversations** | 간질 환자의 자유 대화 중 ECoG 기록 | 임상 데이터로 공개 제한적 |

---

## 3. 주요 논문 목록

### 3.1 Top 10 고인용 논문 (>600 citations)

| 순위 | 연도 | 제목 | 저널 | 인용수 | 핵심 기여 |
|------|------|------|------|--------|-----------|
| 1 | **2004** | Intersubject synchronization of cortical activity during natural vision | **Science** | 2,266 | ISC 개념 최초 도입 |
| 2 | **2010** | Speaker-listener neural coupling underlies successful communication | **PNAS** | 1,495 | Brain-to-brain coupling |
| 3 | **2012** | Brain-to-brain coupling: mechanism for creating and sharing a social world | **TiCS** | 1,429 | Multi-brain 프레임워크 |
| 4 | 2005 | Coupling between neuronal firing, field potentials, and fMRI | Science | 1,235 | Electrophysiology-fMRI |
| 5 | **2017** | Discovering event structure in continuous narrative perception and memory | **Neuron** | 1,071 | Event segmentation |
| 6 | **2008** | A hierarchy of temporal receptive windows in human cortex | **J Neurosci** | 1,020 | TRW hierarchy |
| 7 | 2011 | Topographic mapping of a hierarchy of TRW | J Neurosci | 1,018 | TRW topography |
| 8 | 2001 | Center-periphery organization of human object areas | Nature Neurosci | 894 | Visual cortex organization |
| 9 | **2015** | Hierarchical process memory | **TiCS** | 887 | 시간 통합 이론 |
| 10 | **2008** | Neurocinematics: The neuroscience of film | Projections | 831 | 영화인지신경과학 |

### 3.2 데이터셋 공개 관련 논문

| 연도 | 데이터셋 | 논문 | OpenNeuro | 피험자 |
|------|----------|------|-----------|--------|
| 2016 | Twilight Zone | Chen et al. Cereb Cortex | ds001145 | ~17 |
| 2017 | Sherlock | Chen et al. Nature Neurosci | ds001132 | 17 |
| **2021** | **Narratives** | Nastase et al. Sci Data | ds002345 | 345 |
| **2023** | **Film Festival** | Lee et al. Data in Brief | ds004042 | 20 |

---

## 4. 연구 흐름 분석 (6 Phases, 2001-2025)

### Phase 0 (2001-2005): 시각 피질 연구 @ Weizmann Institute

**멘토**: Rafael Malach (Weizmann Institute of Science)

| 연도 | 주요 논문 | 기여 |
|------|----------|------|
| 2001 | Center-periphery organization (Nature Neurosci) | Visual object areas 조직 원리 |
| 2002 | Eccentricity bias (Neuron) | High-order visual areas |
| 2003 | Large-scale mirror-symmetry (Neuron) | Occipito-temporal cortex |
| **2004** | **ISC during natural vision (Science)** | **ISC 개념 최초 도입** |
| 2005 | Neuronal firing ↔ fMRI coupling (Science) | Electrophysiology-fMRI 연결 |

**전환점**: 2004 Science 논문에서 "The Good, the Bad and the Ugly" 영화를 사용한 ISC 분석으로 **naturalistic paradigm의 기초** 확립

---

### Phase 1 (2006-2009): Naturalistic Paradigm 확립 @ Princeton

**Princeton으로 이직 후 독립 연구실 설립**

| 연도 | 주요 논문 | 인용수 | 기여 |
|------|----------|--------|------|
| **2008** | TRW hierarchy (J Neurosci) | 1,020 | 피질 시간 계층 구조 발견 |
| **2008** | Neurocinematics (Projections) | 831 | 영화인지신경과학 개념화 |
| 2009 | Reliability during natural stimulation (TiCS) | 755 | 신뢰도 평가 방법론 |

**방법론적 혁신**:
- **Reverse correlation**: 뇌 신호로부터 최적 자극 발견
- **Natural stimuli validation**: 통제된 실험 결과의 실제 상황 검증

---

### Phase 2 (2010-2014): Brain-to-Brain Coupling & Communication

**핵심 주제**: 화자-청자 간 신경 결합

| 연도 | 주요 논문 | 인용수 | 기여 |
|------|----------|--------|------|
| **2010** | Speaker-listener neural coupling (PNAS) | 1,495 | 성공적 소통의 신경 기반 |
| 2011 | TRW topographic mapping (J Neurosci) | 1,018 | 스토리 기반 TRW 매핑 |
| **2012** | Brain-to-brain coupling (TiCS) | 1,429 | Multi-brain 프레임워크 이론화 |
| 2012 | Slow cortical dynamics (Neuron) | 659 | 장시간 정보 축적 |
| 2014 | Coupled neural systems (PNAS) | - | 발화 생성 & 이해의 공유 신경계 |

**방법론적 혁신**:
- **Hyperscanning**: 두 뇌 동시 측정
- **Speaker-listener coupling analysis**: 발화자-청자 시간 정렬

---

### Phase 3 (2015-2018): Memory, Events & Dataset 공개

**핵심 주제**: 기억, 사건 경계, 데이터셋 공개 시작

| 연도 | 주요 논문/데이터셋 | 기여 |
|------|-------------------|------|
| **2015** | Hierarchical process memory (TiCS, 887 citations) | 기억을 정보 처리의 핵심 요소로 이론화 |
| 2016 | **Twilight Zone dataset (ds001145)** | 첫 번째 주요 데이터셋 공개 |
| **2017** | Discovering event structure (Neuron, 1,071 citations) | Event segmentation 신경 기반 |
| 2017 | **Sherlock dataset (ds001132)** | 두 번째 주요 데이터셋 공개 |
| 2017 | How we transmit memories (Cereb Cortex) | 기억 전달의 신경 메커니즘 |

**방법론적 혁신**:
- **Event segmentation algorithm**: 연속 자극에서 사건 경계 탐지
- **Shared neural representations**: 여러 피험자 간 공유 표상

---

### Phase 4 (2019-2021): 오픈 사이언스 & 대규모 데이터 공개

**핵심 주제**: 재현성, 오픈 사이언스, 대규모 벤치마크

| 연도 | 주요 논문/데이터셋 | 기여 |
|------|-------------------|------|
| 2019 | "Nature abhors a paywall" (NeuroImage) | 오픈 사이언스 선언 |
| 2020 | Robust fit to nature (Neuron) | 진화적 관점에서 DNN-Brain 비교 |
| 2020 | Keep it real (NeuroImage) | Naturalistic paradigm 우선성 주장 |
| 2020 | Infant-adult brain coupling (Psychol Sci) | 영아-성인 신경 결합 |
| **2021** | **Narratives dataset (Sci Data, ds002345)** | **345명, 27 stories, 4.6시간** |
| 2021 | BrainIAK toolkit (Aperture) | 분석 도구 공개 |

**전략적 의미**:
- **벤치마크화**: 언어 이해 모델 평가 표준
- **재현성**: BIDS 포맷, 메타데이터 완비
- **커뮤니티 기여**: 후속 연구 촉진

---

### Phase 5 (2022-2025): LLM-Brain Alignment & Real-world Cognition

**핵심 주제**: 대규모 언어 모델과 뇌의 공유 원리

| 연도 | 주요 논문/데이터셋 | 기여 |
|------|-------------------|------|
| **2022** | Shared computational principles (Nature Neurosci, 548 citations) | Deep LM ↔ Brain 공유 원리 |
| 2022 | Naturalistic imaging special issue (NeuroImage) | 분야 리뷰 (Guest editor) |
| **2023** | **Film Festival dataset (ds004042)** | Encoding + Recall 패러다임 |
| 2024 | Brain-LLM embedding alignment (Nature Comm) | 임베딩 기하 비교 |
| 2024 | Shared functional specialization (Nature Comm) | Transformer와 뇌의 기능 특화 |
| 2024 | Scale matters: billions > millions (bioRxiv) | 모델 크기와 뇌 정렬 |
| 2024 | Shared linguistic space (Neuron) | 대화 중 공유 표상 |
| **2025** | Unified acoustic-speech-language embedding (Nature Human Behaviour) | 음향-언어 통합 임베딩 |
| 2025 | Timescale hierarchy review (J Neurosci) | 20년 연구 종합 리뷰 |
| 2025 | Incremental linguistic context (Nature Comm) | 맥락 축적의 신경 기반 |

**현재 연구 방향**:
1. **Deep learning as cognitive models**: DNN을 인지 모델로 활용
2. **ECoG during natural conversations**: 자연 대화 중 두개내 기록
3. **1kD child development**: 영아 발달 종단 연구
4. **Face-to-Face hyperscanning**: 대면 상호작용 연구

---

## 5. 시니어 연구자 관점 인사이트

### 5.1 연구 트렌드 관점

#### Hasson의 연구 철학 진화

```
시각 피질 (2001-05)
    ↓ ISC 발견으로 전환
Naturalistic Paradigm (2006-09)
    ↓ 소통으로 확장
Brain-to-Brain Coupling (2010-14)
    ↓ 기억/사건으로 심화
Memory & Events (2015-18)
    ↓ 공유로 확대
Open Science & Benchmarks (2019-21)
    ↓ AI와 통합
LLM-Brain Alignment (2022-25)
```

#### Naturalistic Paradigm이 Field에 미친 영향

1. **방법론적 영향**: ISC, TRW, event segmentation 등이 표준 분석 기법으로 정착
2. **데이터 공유 문화**: Narratives, Sherlock이 수십 개 후속 연구에 활용
3. **AI 연구와의 연결**: Brain-LLM alignment 연구의 기반 제공
4. **임상 응용 가능성**: 자폐, 조현병 등 사회인지 장애 연구에 적용

#### 향후 연구 방향 예측

1. **Real-time brain-to-brain**: 실시간 신경 결합 기반 BCI
2. **Multimodal foundation models**: 시청각-언어 통합 모델과 뇌 비교
3. **Developmental trajectories**: 1kD 프로젝트 결과 기반 발달 모델
4. **Clinical applications**: Naturalistic paradigm의 진단/치료 응용

### 5.2 NBB 벤치마크 관점

#### Film Festival (ds004042) 활용 제안

| Task Taxonomy | 활용 가능성 |
|---------------|-------------|
| **Output Type** | Scalar (recall quality), Timeseries (encoding dynamics) |
| **Target Complexity** | Narrative (recall), Affective (emotional scenes) |
| **특장점** | Encoding-Recall 쌍 데이터로 memory benchmark 가능 |
| **한계** | 피험자 수 적음 (20명), 영어 자극 |

#### Twilight Zone (ds001145) 활용 제안

| Task Taxonomy | 활용 가능성 |
|---------------|-------------|
| **Output Type** | Event (boundary detection), Timeseries |
| **Target Complexity** | Narrative (plot understanding), Semantic |
| **특장점** | Event boundary 연구에 최적, audiovisual integration |
| **한계** | 피험자 수 적음, 공개 annotation 제한적 |

#### Task Taxonomy 매핑 (2-Axis System)

| Dataset | Output Type | Target Complexity | 권장 Task |
|---------|-------------|-------------------|-----------|
| Film Festival | Scalar/Timeseries | Narrative | Recall prediction, Encoding dynamics |
| Twilight Zone | Event | Narrative | Event boundary detection |
| Pieman (in Narratives) | Timeseries | Semantic | Surprisal prediction |

---

## 6. NBB 프로젝트 시사점

### 6.1 5-Dataset Plan에 추가 고려

| 우선순위 | 데이터셋 | 이유 |
|----------|----------|------|
| **높음** | Film Festival | Encoding+Recall 쌍으로 narrative understanding 평가 가능 |
| 중간 | Twilight Zone | Event boundary 연구에 최적, 단 annotation 추가 필요 |
| 낮음 | Pieman | Narratives에 이미 포함, 별도 추가 불필요 |

### 6.2 Hasson 데이터셋의 장점/한계

#### 장점
- **높은 품질**: BIDS 포맷, 완비된 메타데이터
- **자극 공개**: Fair use 하에 자극 접근 가능
- **후속 연구 풍부**: 분석 코드, 파생 연구 다수
- **이론적 기반**: 20년 연구의 이론적 프레임워크 동반

#### 한계
- **피험자 수**: Film Festival (20), Twilight Zone (~17) - 비교적 소규모
- **인구통계**: 주로 영어권 성인, 다양성 제한
- **자극 길이**: 짧은 편 (~20분 이하) - 장시간 dynamics 연구 제한

### 6.3 구체적 활용 방안

1. **Baseline 구축**: Film Festival의 recall 데이터로 narrative understanding baseline
2. **Event benchmark**: Twilight Zone + 별도 annotation으로 event boundary 벤치마크
3. **Cross-dataset validation**: Narratives ↔ Film Festival 간 모델 일반화 검증
4. **LLM comparison**: Hasson의 2022-25 연구 방법론 적용하여 brain-LLM alignment 평가

---

## 7. 참고 자료

### 주요 링크
- **Hasson Lab**: https://hassonlab.princeton.edu/
- **Janice Chen Lab**: https://jchenlab.johnshopkins.edu/
- **Narratives**: https://openneuro.org/datasets/ds002345
- **Film Festival**: https://openneuro.org/datasets/ds004042
- **Twilight Zone**: https://openneuro.org/datasets/ds001145
- **Google Scholar**: https://scholar.google.com/citations?user=VRw8v4kAAAAJ

### 핵심 리뷰 논문
1. Hasson et al. (2015) Hierarchical process memory. TiCS.
2. Nastase et al. (2020) Keep it real. NeuroImage.
3. Hasson et al. (2020) Robust fit to nature. Neuron.
4. Hasson (2025) Uncovering a timescale hierarchy. J Neurosci.

---

*이 문서는 NBB (Naturalistic Brain Benchmark) 프로젝트를 위한 문헌 조사의 일부입니다.*
