# 심원목 교수님 (PECON Lab) 공개 데이터셋 및 논문 정리

> **작성일**: 2025-12-15
> **목적**: NBB 협업 + 개인 공부용 상세 자료
> **랩**: PECON Lab (Perceptual and Cognitive Neuroscience Lab)

---

## 1. 개요

### 1.1 심원목 교수님 프로필

| 항목                 | 내용                                                               |
| ------------------ | ---------------------------------------------------------------- |
| **소속**             | 성균관대학교 바이오의공학과 / IBS 뇌과학이미징연구단 (CNIR)                            |
| **직위**             | 부교수 (Associate Professor)                                        |
| **학력**             | Harvard University Ph.D. (Experimental/Cognitive Psychology)     |
| **경력**             | Harvard → MIT (postdoc) → Dartmouth (2010-2016) → SKKU (2016-현재) |
| **연구실**            | https://www.wshimlab.com/                                        |
| **Google Scholar** | https://scholar.google.com/citations?user=OSml3gQAAAAJ           |

### 1.2 연구 주제

- **Naturalistic Cognition**: 자연스러운 자극(영화, 드라마)을 사용한 인지 연구
- **Memory**: 서사 기억, 사건 인코딩, 해마 표상
- **Attention**: 시각적 주의, 주의 상태 동역학
- **Visual Perception**: 동적 시각 객체, 색 지각

### 1.3 연구 철학

> "자연스러운 자극으로 인지 과정 연구" - Controlled lab tasks와 naturalistic paradigm의 통합

- 실험실 통제 vs 생태적 타당성의 균형
- 영화/드라마로 복잡한 인지 과정 (서사 이해, 기억 형성) 연구
- 행동 데이터와 신경 데이터의 연계

### 1.4 NBB 협업 맥락

- **5-dataset plan**의 4번째 데이터셋 후보
- **한국어 자극** 데이터 (Love Playlist) - 다양성 확보
- 협업을 통한 추가 데이터/annotation 확보 가능성

---

## 2. 공개 데이터셋 요약표

| Dataset | OpenNeuro ID | Year | N | Stimulus | Duration | Behavioral Data | Paper |
|---------|--------------|------|---|----------|----------|-----------------|-------|
| **SONG** | ds004592 | 2023 | 27 | Sitcom 2편 + Documentary 1편 + gradCPT | ~70min | Attention (gradCPT d') | eLife |
| **Event Encoding** | ds005215 | 2025 | 65 | Mr. Bean animated (scrambled) | 10min | Content/Ordering score | Comm Bio |
| **Hippocampal Subspaces** | ds005468 | 2025 | 24 | Love Playlist (한국어) | ~43min | Memorability score | Nature Comm |

**공통 fMRI 파라미터**:
- Scanner: 3T Siemens Prisma, 64-channel head coil
- TR: 1000ms
- Resolution: 3mm isotropic
- Coverage: 48 slices, whole brain

---

## 3. 데이터셋 상세

### 3.1 SONG Dataset (ds004592) - eLife 2023

#### 기본 정보

| 항목 | 내용 |
|------|------|
| **OpenNeuro ID** | ds004592 |
| **공개일** | 2023-06-16 |
| **피험자** | N=27 (15 female, 2 left-handed, 18-30세) |
| **DOI** | 10.18112/openneuro.ds004592.v1.0.1 |

#### 자극 상세

| Run | 자극                   | 길이     | 설명                          |
| --- | -------------------- | ------ | --------------------------- |
| 1   | Resting-state        | 10분    | 눈 고정, 휴식                    |
| 2   | **gradCPT**          | -      | faces/scenes attention task |
| 3   | **Sitcom Episode 1** | ~24분   | Comedy sitcom               |
| 4   | **Sitcom Episode 2** | ~24분   | Comedy sitcom               |
| 5   | **Documentary**      | ~21.5분 | Educational documentary     |
| 6   | gradCPT              | -      | faces/scenes attention task |
| 7   | Resting-state        | 10분    | 눈 고정, 휴식                    |

**총 7 runs per subject** (2일에 걸쳐 수집)

#### gradCPT (Gradual-onset Continuous Performance Task)

- **목적**: 지속적 주의력 측정
- **자극**: Faces와 scenes 이미지가 점진적으로 전환
- **반응**: 특정 카테고리(예: scenes)에만 반응
- **측정**: d' (sensitivity), response time variability
- **의의**: Attention lapses 탐지 가능

#### fMRI 파라미터

| 파라미터 | 값 |
|----------|-----|
| Scanner | 3T Siemens MAGNETOM Prisma |
| Coil | 64-channel head coil |
| Sequence | T2*-weighted EPI |
| TR | 1000 ms |
| TE | 30 ms |
| Flip angle | 90° |
| Voxel size | 3 mm isotropic |
| Slices | 48 (whole brain) |
| Multiband factor | 3 |

#### 분석 방법론: HMM (Hidden Markov Model)

**개념**: 연속적 fMRI 시계열을 이산적 latent states의 전이로 모델링

**발견된 4개 Latent Neural States**:

| State | 대응 네트워크 | 특징 |
|-------|---------------|------|
| **DMN State** | Default Mode Network | 내적 사고, 자기참조 |
| **DAN State** | Dorsal Attention Network | 외부 주의, 목표지향 |
| **SM State** | Somatosensory-Motor | 감각운동 처리 |
| **Base State** | 전환 허브 | States 간 유연한 전환 |

**핵심 발견**:
1. State 전이 전 global neural desynchronization 발생
2. Base state가 specialized states 간 허브 역할
3. Movie 시청 중 피험자 간 state dynamics 동기화
4. 특정 state가 attention lapses 예측

#### 원 논문 요약

**제목**: "Large-scale neural dynamics in a shared low-dimensional state space reflect cognitive and attentional dynamics"

**저자**: Hayoung Song, Won Mok Shim, Monica D. Rosenberg

**저널**: eLife (2023), DOI: 10.7554/eLife.85487

**인용수**: 58회 (2025.12 기준)

**핵심 발견 3가지**:
1. 뇌 활동이 4개의 반복되는 latent states를 순환
2. 이 states는 기능적 뇌 조직의 gradient와 정렬
3. 동일한 states가 서로 다른 맥락(휴식, 과제, 영화)에서 재현

#### NBB 활용성 (Task Taxonomy 2축 매핑)

| Output Type | Target Complexity | Task | 난이도 | 설명 |
|-------------|-------------------|------|--------|------|
| Scalar | Demographic | Age/Sex classification | ★☆☆ | 기본 인구통계 예측 |
| Scalar | Perceptual | Attention state prediction | ★★☆ | gradCPT d' 예측 |
| Scalar | Cognitive | Attention lapse prediction | ★★★ | 주의 이탈 시점 예측 |
| Timeseries | Cognitive | Neural state dynamics | ★★★ | HMM state 시계열 예측 |

**장점**: 다양한 자극 조건 (휴식, 과제, 영화)으로 state 비교 가능
**한계**: 피험자 수 적음 (27명)

---

### 3.2 Event Encoding Dataset (ds005215) - Communications Biology 2025

#### 기본 정보

| 항목 | 내용 |
|------|------|
| **OpenNeuro ID** | ds005215 |
| **버전** | 1.0.2 |
| **피험자** | N=65 (71명 모집, 6명 제외) |
| **DOI** | 10.18112/openneuro.ds005215.v1.0.2 |

#### 자극 상세

| 항목 | 내용 |
|------|------|
| **영상** | Mr. Bean: The Animated Series, "Art Thief" (Season 2, Episode 13, 2003) |
| **길이** | 10분 |
| **사건 수** | 17 events (~36초/event) |
| **핵심 조작** | **Scrambled 순서로 제시** |
| **연습 자극** | Oggy and the Cockroaches (Season 4, Episode 8) |

**Scrambled Paradigm의 의미**:
- 원래 시간순서가 무작위로 섞여서 제시됨
- 피험자는 scrambled 영상 시청 후 **원래 순서로 recall** 해야 함
- Content encoding vs Sequence encoding을 분리하여 측정 가능

#### 실험 패러다임

```
Phase 1: Scrambled Movie Viewing (fMRI)
    ↓
Phase 2: Free Recall (원래 순서로 구술 회상)
    ↓
Behavioral Scoring: Content + Ordering
```

#### 행동 데이터 (GitHub: jwparks/NarrativePuzzle)

**GitHub**: https://github.com/jwparks/NarrativePuzzle

##### Content Score
- **정의**: 개별 사건의 기억 정확도
- **측정**: Topic modeling 기반
- **해석**: "무엇이" 일어났는지 기억하는 능력

##### Ordering Score
- **정의**: 사건 순서 기억 정확도
- **측정**: Topic modeling 기반
- **해석**: 사건들의 "시간적 관계" 기억 능력

##### Free Recall Data
- **언어**: 한국어 구술 회상
- **형식**: 텍스트 전사본
- **분석**: 자연어 처리로 content/ordering 추출

##### GitHub 구조

```
jwparks/NarrativePuzzle/
├── _DATA/ (Google Drive 링크)
│   ├── behavioral scores (Content, Ordering)
│   ├── ROI time series
│   └── functional connectivity matrices
├── utils/
│   ├── behavioral data (free recall)
│   ├── movie annotations
│   └── brain atlases
├── notebooks/
│   ├── 01_preprocessing.ipynb
│   ├── 02_analysis.ipynb
│   ├── 03_visualization.ipynb
│   └── 04_statistics.ipynb
└── requirements.txt (Python 3.10)
```

**연락처**: jiwoongpark@skku.edu

#### 분석 방법론

**Connectome-based Predictive Modeling (CPM)**:
- Hippocampus와 cortex 간 기능적 연결성으로 행동 예측

**BERT Language Model Analysis**:
- 대규모 언어 모델로 narrative coherence moments 탐지
- High-coherence moments에서 memory sequencing 능력 예측

#### 원 논문 요약

**제목**: "Hippocampal systems for event encoding and sequencing during ongoing narrative comprehension"

**저자**: Jiwoong Park, Hayoung Song, Won Mok Shim

**저널**: Communications Biology (2025), DOI: 10.1038/s42003-025-08377-1

**인용수**: 3회 (2025.12 기준)

**핵심 발견**:

| 기억 과정 | 관련 연결성 | 시점 |
|----------|------------|------|
| **Content Encoding** | Hippocampus-PMC (posterior medial cortex) | Event boundaries 직후 |
| **Sequencing** | Hippocampus-vmPFC (ventromedial prefrontal) | Integration moments |

**해석**: 해마는 두 개의 분리된 피질 시스템과 협력하여 "무엇이" 일어났는지와 "언제" 일어났는지를 각각 처리

#### NBB 활용성 (Task Taxonomy 2축 매핑)

| Output Type | Target Complexity | Task | 난이도 | 설명 |
|-------------|-------------------|------|--------|------|
| Scalar | Narrative | Content recall score prediction | ★★☆ | 개별 피험자 기억 점수 예측 |
| Scalar | Narrative | Ordering score prediction | ★★★ | 순서 기억 점수 예측 |
| Event | Narrative | Event boundary detection | ★★★ | 17개 사건 경계 탐지 |
| Timeseries | Semantic | Encoding dynamics | ★★★ | 인코딩 강도 시계열 예측 |

**장점**:
- Content vs Sequence 분리 가능
- 대규모 (65명)
- Free recall behavioral data 풍부

**한계**:
- 짧은 자극 (10분)
- 인위적 scrambling (ecologically 제한적)

---

### 3.3 Hippocampal Subspaces Dataset (ds005468) - Nature Communications 2025

#### 기본 정보

| 항목 | 내용 |
|------|------|
| **OpenNeuro ID** | ds005468 |
| **버전** | 1.0.1 |
| **피험자** | N=24 (19-25세, 6 female) |
| **DOI** | 10.18112/openneuro.ds005468 |

#### 자극 상세 ⭐ 한국어!

| 항목 | 내용 |
|------|------|
| **영상** | **"Love Playlist" (연플리)** Season 1 |
| **플랫폼** | YouTube 웹드라마 |
| **장르** | 로맨틱 코미디, 대학생 이야기 |
| **등장인물** | 6명의 대학생 (사회적 관계 역동) |
| **길이** | ~43분 (3 episodes, 각 ~14분) |
| **언어** | **한국어** |

**Love Playlist 특징**:
- 대학생 6명 간의 복잡한 사회적 관계
- 연애, 우정, 갈등 등 다양한 감정적 상황
- Naturalistic social narrative의 좋은 예시

#### 실험 패러다임

```
Run 1: Episode 1 Viewing (fMRI)
Run 2: Episode 1 Free Recall (fMRI)
Run 3: Episode 2 Viewing (fMRI)
Run 4: Episode 2 Free Recall (fMRI)
Run 5: Episode 3 Viewing (fMRI)
Run 6: Episode 3 Free Recall (fMRI)
```

**총 6 runs**: Movie watching과 recall이 교대

#### 행동 데이터 (GitHub: somvid/Hippocampal-subspaces)

**GitHub**: https://github.com/somvid/Hippocampal-subspaces

##### Memorability Score
- **정의**: 각 장면의 기억 가능성
- **측정**: Free recall에서 해당 장면 언급 빈도
- **해석**: 어떤 장면이 더 잘 기억되는가

##### Hippocampal Patterns
- **파일**: `Hippocampal_patterns_during_movie_watching.npy`
- **내용**: 영화 시청 중 해마 활성화 패턴
- **분석**: TDR (Targeted Dimensionality Reduction)

##### GitHub 구조

```
somvid/Hippocampal-subspaces/
├── Notebook_1_preprocessing.ipynb
├── Notebook_2_subspace_extraction.ipynb
├── Notebook_3_analysis.ipynb
├── Notebook_4_visualization.ipynb
├── util_func.py
└── Results/
```

#### 분석 방법론: TDR (Targeted Dimensionality Reduction)

**개념**: 특정 행동 변수와 관련된 neural subspace 추출

**발견된 Subspaces**:

| Subspace | 관련 변수 | 특징 |
|----------|----------|------|
| **Novelty Subspace** | Character co-occurrence novelty | 새로운 조합 등장 시 활성화 |
| **Memorability Subspace** | 장면 기억 점수 | 잘 기억되는 장면에서 활성화 |

**핵심 발견**: Novelty와 Memorability가 **반대 방향**으로 정렬됨!

#### 원 논문 요약

**제목**: "Coordinated representations for naturalistic memory encoding and retrieval in hippocampal neural subspaces"

**저자**: Dasom Kwon, Jungwoo Kim, Seng Bum Michael Yoo, Won Mok Shim

**저널**: Nature Communications (2025), DOI: 10.1038/s41467-025-55833-x

**인용수**: 5회 (2025.12 기준)

**핵심 발견**:
1. 해마에서 novelty와 memorability가 분리된 subspace에 표상됨
2. Event boundary 이후 novelty-memorability alignment 발생
3. Encoding과 retrieval이 다른 computational mechanisms 사용
4. 이 subspaces가 해마의 내재적 기능 조직을 반영

#### NBB 활용성 (Task Taxonomy 2축 매핑)

| Output Type | Target Complexity | Task | 난이도 | 설명 |
|-------------|-------------------|------|--------|------|
| Scalar | Affective | Memorability prediction | ★★★ | 장면별 기억 점수 예측 |
| Scalar | Narrative | Recall quality prediction | ★★☆ | 전체 회상 품질 예측 |
| Timeseries | Narrative | Encoding-retrieval dynamics | ★★★ | 인코딩/회상 강도 시계열 |
| Event | Narrative | Memory formation moments | ★★★ | 기억 형성 시점 탐지 |

**특별 가치**:
- ⭐ **한국어 자극** - NBB 다양성 확보
- ⭐ **Social narrative** - 복잡한 사회적 상호작용
- ⭐ **Encoding + Retrieval** 쌍 데이터

**한계**:
- 피험자 수 적음 (24명)
- 특정 연령대 (대학생)

---

## 4. 진행 중 프로젝트: NatPAC (7T)

### 4.1 개요

**NatPAC** = Naturalistic Perception, Action, and Cognition Dataset

**목표**: 개인별 인지 지형도(cognitive landscape) 매핑

### 4.2 하드웨어

| 항목 | 스펙 |
|------|------|
| **Scanner** | Siemens 7T Terra |
| **Resolution** | 1.5mm isotropic (고해상도!) |
| **추가 측정** | Eye-tracking, Physiological recordings |

### 4.3 데이터 종류

#### Anatomical
- T1-weighted (T1w)
- T2-weighted (T2w)
- Diffusion-weighted imaging (DWI)
- Susceptibility-weighted imaging (SWI)
- Angiogram, Venogram

#### Behavioral
- **22 behavioral tasks**
- **40+ questionnaires**
- Eye-tracking data
- Physiological recordings

#### Functional
- **13 Functional Localizers**:
  - Sensory: visual motion, object categories, motor
  - Cognitive: attention, working memory, language, theory of mind
  - Affective: emotion, pain

- **Naturalistic Paradigms**:
  - Multiple movies (다양한 사회적 복잡도)
  - Free-speaking tasks
  - **Minecraft VR** interactive 3D environments

### 4.4 협력자

| 연구자 | 소속 | 전문 분야 |
|--------|------|----------|
| **Jack Gallant** | UC Berkeley | Visual encoding models |
| **Kendrick Kay** | University of Minnesota | Natural Scenes Dataset |
| **Luke Chang** | Dartmouth College | Social-affective neuroscience |
| Wim Vanduffel | KU Leuven | Comparative neuroimaging |
| Kamil Uludag | University of Toronto | High-field fMRI |

### 4.5 협업 가능성

**질문할 것**:
1. 데이터 공개 일정은?
2. 공개 전 특정 subset 접근 가능한가?
3. Naturalistic movie 데이터만 먼저 공유 가능한가?
4. Emotion annotation 추가 가능한가?

---

## 5. 연구 흐름 분석

### Phase 1 (2010-2016): Visual Perception @ Dartmouth

**시기**: Dartmouth College 조교수 시절

**연구 주제**:
- 동적 시각 객체 표상 (dynamic visual objects)
- Crowding 현상
- 시각적 주의의 precision

**대표 논문**:

| Year | Title | Journal | Citations |
|------|-------|---------|-----------|
| 2016 | Reconstructing representations of dynamic visual objects in early visual cortex | **PNAS** | 67 |
| 2010 | The number of attentional foci and their precision are dissociated | Cerebral Cortex | 43 |
| 2009 | Supercrowding: Weakly masking a target expands the range of crowding | J Vision | 75 |

**특징**:
- 기초 시각 인지 연구
- 통제된 실험 패러다임 위주

---

### Phase 2 (2016-2020): IBS 이동 & Naturalistic Turn

**시기**: IBS CNIR 합류, SKKU 부교수

**연구 주제**:
- 자연스러운 자극으로 전환
- 색 지각의 신경 표상
- 서사 이해 초기 연구

**대표 논문**:

| Year | Title | Journal | Citations |
|------|-------|---------|-----------|
| 2020 | Neural representations of perceptual color experience in the human ventral visual pathway | **PNAS** | 42 |

**전환점**:
- 통제된 실험 → Naturalistic paradigm으로 확장
- 7T 고해상도 연구 시작

---

### Phase 3 (2021-2023): Narrative Cognition

**시기**: Naturalistic narrative 연구 본격화

**연구 주제**:
- 서사 이해의 신경 기반
- HMM latent states
- 대규모 신경 역동

**대표 논문**:

| Year | Title | Journal | Citations | Dataset |
|------|-------|---------|-----------|---------|
| 2021 | Cognitive and neural state dynamics of narrative comprehension | **J Neurosci** | 75 | - |
| 2023 | Large-scale neural dynamics in a shared low-dimensional state space | **eLife** | 58 | SONG (ds004592) |

**방법론적 혁신**:
- HMM을 fMRI에 적용
- Latent state dynamics 분석
- 자연스러운 자극 + 통제된 과제 통합

---

### Phase 4 (2024-2025): Memory & Hippocampus

**시기**: 해마 기반 기억 연구 집중

**연구 주제**:
- Event encoding vs sequencing
- Hippocampal subspaces
- Naturalistic memory formation

**대표 논문**:

| Year | Title | Journal | Citations | Dataset |
|------|-------|---------|-----------|---------|
| 2025 | Hippocampal systems for event encoding and sequencing | **Comm Bio** | 3 | ds005215 |
| 2025 | Coordinated representations for naturalistic memory encoding and retrieval | **Nature Comm** | 5 | ds005468 |

**방법론적 혁신**:
- Targeted Dimensionality Reduction (TDR)
- Topic modeling + fMRI 연계
- Free recall behavioral data 활용

---

### Phase 5 (진행중): Large-scale 7T & Individual Differences

**시기**: 현재 진행 중

**연구 주제**:
- NatPAC 대규모 7T 데이터 수집
- 개인차 연구
- Eye-tracking + fMRI 통합

**최신 연구**:

| Year | Title | Status |
|------|-------|--------|
| 2025 | Motion-corrected eye tracking (MoCET) improves gaze accuracy during visual fMRI | bioRxiv preprint |

---

## 6. 논문 목록

### 6.1 데이터셋 공개 논문

| Year | Title | Journal | Dataset | Citations | DOI |
|------|-------|---------|---------|-----------|-----|
| 2023 | Large-scale neural dynamics in a shared low-dimensional state space reflect cognitive and attentional dynamics | **eLife** | SONG (ds004592) | 58 | 10.7554/eLife.85487 |
| 2025 | Hippocampal systems for event encoding and sequencing during ongoing narrative comprehension | **Communications Biology** | ds005215 | 3 | 10.1038/s42003-025-08377-1 |
| 2025 | Coordinated representations for naturalistic memory encoding and retrieval in hippocampal neural subspaces | **Nature Communications** | ds005468 | 5 | 10.1038/s41467-025-55833-x |

### 6.2 관련 연구 (Naturalistic cognition)

| Year | Title | Journal | Citations | Topic |
|------|-------|---------|-----------|-------|
| 2021 | Cognitive and neural state dynamics of narrative comprehension | **J Neurosci** | 75 | Narrative processing |
| 2022 | Act natural: Functional connectivity from naturalistic stimuli fMRI outperforms resting-state | **NeuroImage** | - | Naturalistic vs resting |
| 2020 | Neural representations of perceptual color experience in the human ventral visual pathway | PNAS | 42 | Visual perception |
| 2016 | Reconstructing representations of dynamic visual objects in early visual cortex | PNAS | 67 | Dynamic vision |

### 6.3 최신 연구 (2025)

| Title | Status | Topic |
|-------|--------|-------|
| Motion-corrected eye tracking (MoCET) improves gaze accuracy during visual fMRI experiments | bioRxiv preprint | Eye-tracking methodology |

---

## 7. NBB 협업 시사점

### 7.1 즉시 활용 가능 데이터셋

| 우선순위 | Dataset | 이유 |
|----------|---------|------|
| ⭐⭐⭐ | **ds005468 (Love Playlist)** | 한국어 자극, social narrative, 24명, recall task |
| ⭐⭐⭐ | **ds005215 (Mr. Bean)** | Event boundary + sequencing, 65명 대규모 |
| ⭐⭐ | **ds004592 (SONG)** | 다양한 자극 조건, attention + narrative |

### 7.2 Task Taxonomy 종합 매핑 (2축 매트릭스)

#### Output Type × Target Complexity

|  | Demographic | Perceptual | Semantic | Affective | Narrative |
|--|-------------|------------|----------|-----------|-----------|
| **Scalar** | Age/Sex (all) | Attention d' (SONG) | - | Memorability (ds005468) | Content/Ordering (ds005215) |
| **Timeseries** | - | - | Encoding dynamics (ds005215) | - | State dynamics (SONG) |
| **Event** | - | - | - | - | Event boundary (ds005215), Memory moments (ds005468) |

### 7.3 협업 요청 가능 항목

#### 단기 (즉시 가능)
- [ ] ds005468 Love Playlist의 **emotion annotation** 추가 가능 여부
- [ ] ds005215의 **topic modeling 결과** 공유
- [ ] 기존 데이터의 추가 메타데이터

#### 중기 (협의 필요)
- [ ] NatPAC naturalistic movie 데이터 **조기 접근**
- [ ] Love Playlist **추가 피험자** 수집 가능성
- [ ] **새로운 annotation** (semantic, emotion) 공동 작업

#### 장기 (협력 연구)
- [ ] NBB 벤치마크에 **공동 저자**로 참여
- [ ] 한국어 naturalistic 데이터셋 **공동 구축**

---

## 8. 참고 자료

### 8.1 OpenNeuro 데이터셋

| Dataset | URL |
|---------|-----|
| SONG | https://openneuro.org/datasets/ds004592 |
| Event Encoding | https://openneuro.org/datasets/ds005215 |
| Hippocampal Subspaces | https://openneuro.org/datasets/ds005468 |

### 8.2 GitHub 레포지토리

| Repository | URL | 내용 |
|------------|-----|------|
| NarrativePuzzle | https://github.com/jwparks/NarrativePuzzle | ds005215 행동 데이터 |
| Hippocampal-subspaces | https://github.com/somvid/Hippocampal-subspaces | ds005468 분석 코드 |

### 8.3 연구실 정보

| 항목 | 링크 |
|------|------|
| PECON Lab 홈페이지 | https://www.wshimlab.com/ |
| NatPAC 프로젝트 | https://www.wshimlab.com/natpac/ |
| Publications | https://www.wshimlab.com/publications/ |
| Google Scholar | https://scholar.google.com/citations?user=OSml3gQAAAAJ |

### 8.4 연락처

- **랩 이메일**: wmshimlab@gmail.com
- **NarrativePuzzle 문의**: jiwoongpark@skku.edu

---

*이 문서는 NBB (Naturalistic Brain Benchmark) 프로젝트를 위한 문헌 조사의 일부입니다.*
*심원목 교수님과의 협업을 위한 기초 자료로 활용됩니다.*
