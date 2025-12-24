# Sherlock Dataset (Chen et al., 2017)

> **논문**: "Shared experience, shared memory: a common structure for brain activity during naturalistic recall"
> **저널**: Nature Neuroscience (2017)
> **DOI**: https://doi.org/10.1038/nn.4450
> **데이터**: OpenNeuro ds001132
> **Last Updated**: 2025-12-15

---

## 1. 논문 개요

### 1.1 Citation
```
Chen, J., Leong, Y.C., Norman, K.A., & Hasson, U. (2017).
Shared experience, shared memory: a common structure for brain activity
during naturalistic recall. Nature Neuroscience, 20(1), 115-125.
```

### 1.2 저자 및 소속
- **Janice Chen** - Princeton Neuroscience Institute (현재 Johns Hopkins)
- **Yuan Chang Leong** - Princeton (현재 U Chicago)
- **Kenneth A. Norman** - Princeton Neuroscience Institute
- **Uri Hasson** - Princeton Neuroscience Institute (Hasson Lab)

### 1.3 Impact
- Nature Neuroscience: 최상위 신경과학 저널
- Naturalistic fMRI + memory 연구의 landmark paper
- OpenNeuro에서 가장 많이 다운로드되는 데이터셋 중 하나

---

## 2. 연구 질문 및 동기

### 2.1 왜 이 데이터를 만들었나?

**핵심 질문**: 복잡한 실제 경험은 어떻게 기억으로 변환되고, 그 기억은 어떻게 다른 사람에게 전달되는가?

**기존 연구의 한계**:
- 대부분의 기억 연구는 단순한 자극 (단어 목록, 이미지) 사용
- 실제 경험의 복잡성, 연속성, 맥락을 반영하지 못함
- Encoding과 Retrieval 사이의 neural correspondence 연구 부족

**이 연구의 접근**:
- **Naturalistic stimulus**: 50분 TV 에피소드 (BBC Sherlock)
- **Free recall**: 스캐너 안에서 자유롭게 기억 회상
- **Inter-subject analysis**: 개인 간 neural pattern 비교

### 2.2 핵심 가설

> "Shared experience, shared memory"
> 같은 경험을 한 사람들은 비슷한 neural pattern으로 기억을 표상한다

1. Movie watching 중 특정 scene에서 유사한 brain state 형성
2. 자유 회상 시에도 scene-specific brain state가 재현됨
3. 이 패턴은 개인 간에 공유됨 (shared neural code)

---

## 3. 실험 설계

### 3.1 참가자
| 항목 | 값 |
|------|-----|
| 원래 참가자 | 17명 |
| 최종 공개 | **16명** (1명 데이터 일부 누락으로 제외) |
| 연령 | 18-47세 (mean 21.7 ± 4.7) |
| 성별 | 정보 없음 |

### 3.2 자극
| 항목 | 값 |
|------|-----|
| 자극 | BBC Sherlock Season 1, Episode 1 "A Study in Pink" |
| 총 길이 | **50분** |
| 분할 | Part 1 (~25분) + Part 2 (~25분) |
| Scene 수 | **50 scenes** (연구자가 수동 segmentation) |
| 언어 | 영어 |

**Scene 예시**:
- John Watson의 전쟁 악몽
- Sherlock과 Molly의 플러팅 장면
- 택시 기사와의 대결

### 3.3 Task Paradigm

```
[Phase 1: Movie Watching]
     ↓
Part 1 (~25min) - fMRI Scan 1
     ↓
Part 2 (~25min) - fMRI Scan 2
     ↓
[짧은 휴식 - 다음 스캔 준비]
     ↓
[Phase 2: Free Verbal Recall]
     ↓
스캐너 안에서 기억나는 대로 자유롭게 이야기
(noise-cancelling microphone 사용)
```

**Free Recall 특징**:
- 구조화되지 않은 자유 회상
- 각 참가자가 자신만의 단어로 표현
- 평균 회상 길이: ~15-20분
- 회상 내용은 연구자가 50개 scene에 매핑

### 3.4 fMRI 획득 파라미터

| 파라미터 | 값 |
|----------|-----|
| Scanner | 3T (Princeton) |
| TR | **1.5s** |
| Voxel size | 3mm isotropic |
| Smoothing | 6mm FWHM (일부 분석) |

**Scan 길이**:
| Scan | 원본 TRs | Cropping 후 |
|------|---------|------------|
| Movie Part 1 | ~970 TRs | **946 TRs** (모든 피험자 동일) |
| Movie Part 2 | ~1050 TRs | **1030 TRs** (모든 피험자 동일) |
| Recall | 가변 | 피험자별 상이 |

**중요: Cropping 필수!**
- 각 피험자별로 시작/끝 TRs를 crop해야 scene timestamp가 맞음
- OpenNeuro README에 피험자별 crop 정보 포함

---

## 4. 주요 발견

### 4.1 Main Results

#### Finding 1: Scene-specific brain states during movie watching
- 같은 scene을 볼 때 참가자들 간 유사한 brain pattern
- **Inter-subject correlation (ISC)** 높음
- 특히 Default Mode Network (DMN), Posterior Medial Cortex (PMC) 영역

#### Finding 2: Reinstatement during recall
- 특정 scene을 회상할 때, movie watching 시의 brain pattern이 재현됨
- "Neural reinstatement" 현상
- Scene-specific: 각 scene마다 고유한 brain state

#### Finding 3: Shared neural code across individuals
- **핵심 발견**: 개인마다 다른 단어로 회상해도, brain pattern은 유사
- Movie watching과 Recall 사이 correlation (PCC ROI):
  - 피험자 평균 r = 0.08 ~ 0.25 (피험자별 상이)

#### Finding 4: Default Mode Network의 역할
- **Posterior Cingulate Cortex (PCC)**: 가장 강한 Movie-Recall correlation
- **Angular Gyrus, Medial Prefrontal Cortex**: 유사한 패턴
- DMN이 episodic memory의 encoding & retrieval에 핵심

### 4.2 핵심 뇌 영역

| 영역 | 역할 | Movie-Recall Correlation |
|------|------|-------------------------|
| **PCC** (Posterior Cingulate) | 가장 높은 상관 | r ≈ 0.15-0.25 |
| **Angular Gyrus** | Semantic integration | r ≈ 0.10-0.20 |
| **mPFC** (Medial Prefrontal) | Self-referential processing | r ≈ 0.08-0.15 |
| **Hippocampus** | Memory encoding | 분석됨 but 덜 강조 |

### 4.3 분석 방법

1. **Inter-subject correlation (ISC)**
   - 같은 scene에서 피험자 간 voxel pattern 유사도

2. **Representational Similarity Analysis (RSA)**
   - Scene × Scene correlation matrix
   - Movie watching vs Recall 비교

3. **Scene-based pattern analysis**
   - 50개 scene 각각에 대한 average pattern
   - Within-subject: Movie-Recall correlation
   - Between-subject: 다른 사람의 recall이 내 movie pattern과 일치하는지

---

## 5. 데이터 가용성

### 5.1 OpenNeuro ds001132

**URL**: https://openneuro.org/datasets/ds001132

| 항목 | 값 |
|------|-----|
| 크기 | ~6.2 GB |
| 파일 수 | 1078 |
| 포맷 | BIDS |
| 라이센스 | CC0 |

**포함된 데이터**:
```
ds001132/
├── sub-01/ ~ sub-16/
│   ├── anat/
│   │   └── T1w.nii.gz
│   └── func/
│       ├── sub-XX_task-sherlockPart1_bold.nii.gz
│       ├── sub-XX_task-sherlockPart2_bold.nii.gz
│       └── sub-XX_task-freerecall_bold.nii.gz
├── derivatives/
│   └── PCC_481vox_3mm/  # PCC ROI mask
└── README.txt  # 중요! Cropping 정보
```

### 5.2 Scene Annotations (원본 논문)

**50 Scenes segmentation**:
- Movie Part 1: Scene 1-27
- Movie Part 2: Scene 1-23 (28-50으로 넘버링)
- Onset/Offset: TRs로 제공 (README.txt 참조)

**Recall Scene Onsets**:
- 각 피험자별로 어느 scene을 언제 회상했는지
- 피험자별 가변 길이

### 5.3 관련 데이터셋

| 데이터셋 | OpenNeuro | 설명 |
|---------|-----------|------|
| Sherlock_Merlin | ds001110 | 18명 Sherlock 시청 + Merlin 청취 |
| Narratives | ds002345 | Sherlock recall 음성을 다른 사람이 청취 |

### 5.4 전처리된 버전 (naturalistic-data.org)

**Luke Chang's preprocessed version**:
- URL: https://gin.g-node.org/ljchang/Sherlock
- fMRIPrep + denoising
- **이미 crop됨** (바로 사용 가능)
- 추가 파일:
  - `Sherlock_Recall_Scene_n50_Onsets.csv`
  - `Sherlock_Segments_1000_NN_2017.xlsx`

---

## 6. 파생 논문에서 추가된 Annotations

### 6.1 Emotion Ratings: Ke et al. (2025)

> **논문**: "Dynamic brain connectivity predicts emotional arousal during naturalistic movie-watching"
> **저널**: PLOS Computational Biology, 21(4), e1012994
> **GitHub**: https://github.com/jinke828/AffectPrediction

**수집된 데이터**:
| 항목 | 값 |
|------|-----|
| 참가자 | 120명 (4개 조건 × 30명) |
| 영화 | Sherlock, Friday Night Lights |
| 측정 | **Valence** (positive-negative), **Arousal** (not aroused-aroused) |
| 방식 | 영화 시청 중 연속적 rating (continuous) |

**데이터 위치**:
```
https://github.com/jinke828/AffectPrediction/tree/main/beh_ratings
```

**핵심 발견**:
- Arousal은 dynamic functional connectivity로 예측 가능
- Valence는 예측 불가 (generalize 실패)
- **Arousal ISC**: Sherlock r = 0.502, Friday Night Lights r = 0.787
- **Valence ISC**: Sherlock r = 0.700, Friday Night Lights r = 0.653

**Arousal 예시 장면** (Sherlock):
- High arousal + High negative valence: John Watson 전쟁 악몽
- Low arousal + High positive valence: Molly가 Sherlock에게 플러팅

### 6.2 Attentional Engagement vs Arousal: 개념과 측정 차이

> **관련 논문**: Song et al. (2021) - "Neural signatures of attentional engagement during narratives and its consequences for event memory"
> **저널**: PNAS, 118(33), e2021905118

#### 1. Engagement 정의 및 측정 (Song et al. 2021)

**개념**:
- **Engagement = Attention + Emotion**의 복합 구성개념 (composite construct)
- "이야기에 빠져드는 정도" (how engaging is the story)
- 인지적 요소(주의)와 정서적 요소(감정)가 결합된 상위 개념

**측정 방법**:
- 연속적 dial rating (영상 시청 중)
- 질문: "How engaging is the story right now?"
- 1-10 점수 (1 = not at all, 10 = very engaging)
- 독립 평가자 집단에서 수집 후 ISC 계산

**관련 뇌 영역**:
- Default Mode Network (DMN): 후방 내측 피질, 각회
- Frontoparietal Network: 배외측 전전두피질
- Limbic regions: 편도체, 해마

#### 2. Arousal 정의 및 측정 (Ke et al. 2025)

**개념**:
- Russell의 **Circumplex Model**에서 하나의 축
- 정서적 강도 (emotional intensity): "얼마나 각성되어 있는가"
- 순수 정서 차원 (pure affective dimension)

**측정 방법**:
- 연속적 slider rating (영상 시청 중)
- 질문: "How aroused are you feeling?" (1 = not aroused, 9 = very aroused)
- 120명 참가자, 4개 조건 (Sherlock/FNL × Arousal/Valence)

**관련 뇌 영역**:
- Arousal network: 감각 피질, 전두엽 영역
- Engagement network과 61% 중복

#### 3. 핵심 차이점

| 구분 | Engagement | Arousal |
|------|------------|---------|
| **정의** | 복합 구성개념 (Attention + Emotion) | 단일 정서 차원 (Intensity) |
| **측정 질문** | "How engaging is the story?" | "How aroused are you feeling?" |
| **초점** | 자극 중심 (stimulus-directed) | 내적 상태 (internal state) |
| **예측 모델** | Engagement network | Arousal network |
| **ISC (Sherlock)** | 높음 (논문 참조) | r = 0.502 |
| **NBB 활용** | Event memory 예측 | Emotion tracking task |

#### 4. 관계 분석: 관련되지만 동의어 아님

**높은 상관**:
- Engagement ratings와 Arousal ratings 상관: **r = 0.778** (Sherlock)
- Engagement network과 Arousal network 중첩: **61%**

**Double Dissociation (핵심!)**:
- Engagement ratings로 훈련한 CPM → **Arousal 예측 실패**
- Arousal ratings로 훈련한 CPM → **Engagement 예측 실패**
- 각각의 모델은 자신의 target만 예측 가능

**해석**:
> "Related but non-synonymous constructs"
> 행동적으로 상관있지만, 신경적으로 구분되는 별개의 처리 과정

**NBB 시사점**:
- 같은 Sherlock 데이터에서 **두 가지 다른 task** 가능
  1. Arousal tracking (Ke et al. annotation 사용)
  2. Engagement prediction (Song et al. annotation 사용)
- 모델이 affective vs attentional processing을 어떻게 구분하는지 평가 가능

---

### 6.2.1 중요: fMRI 참가자 ≠ 행동 평정 참가자

#### 데이터 수집 구조

| 연구 | fMRI 스캔 | 행동 평정 (Arousal/Engagement) |
|------|----------|-------------------------------|
| **Chen et al. (2017)** | 16명 | ❌ 수집 안 함 |
| **Ke et al. (2025)** | 같은 16명 fMRI 재활용 | **별도 120명** (behavioral only) |
| **Song et al. (2021)** | 같은 16명 fMRI 재활용 | **별도 17명** (behavioral only) |

#### "Group-average" 방식 설명

```
[행동 실험 - 별도 참가자 집단]
   Sherlock 시청하며 연속 rating
   (Engagement: 1-9점, Arousal: 1-9점)
         ↓
   각 시점(매 TR)마다 모든 참가자의 rating 평균
         ↓
   "Group-average engagement/arousal" 시계열 생성
         ↓
[fMRI 분석에 적용]
   이 평균 시계열을 fMRI 참가자 16명의
   뇌 활동 분석에 "ground truth"로 사용
```

#### 왜 이렇게 하나?

1. **스캐너 내 연속 rating 어려움**
   - 움직임 아티팩트 유발
   - 영화 몰입 방해
   - 기술적 제약 (MRI 호환 입력장치 한계)

2. **Naturalistic fMRI의 표준 방식**
   - 핵심 가정: 동일 자극 → 유사 반응 (ISC 기반)
   - 행동 ISC로 검증됨:
     - Engagement ISC: r = 0.230 (Sherlock), 86% 쌍에서 유의미
     - Arousal ISC: r = 0.502 (Sherlock)

#### NBB 시사점

**장점**:
- 행동 ISC가 높으면 그룹 평균이 개인별 반응을 잘 대표
- 별도 대규모 행동 집단에서 안정적인 annotation 확보 가능

**한계**:
- **개인차 분석 불가** - fMRI 참가자 본인의 주관적 경험과 직접 연결 못 함
- Within-subject correlation (본인 rating ↔ 본인 뇌활동) 계산 불가
- 개인별 emotion sensitivity 차이 반영 못 함

**NBB 설계 시 고려사항**:
- Sherlock의 Arousal/Engagement는 **group-level task**로 적합
- **Individual-level task**가 필요하면 fMRI 참가자 본인의 rating이 있는 데이터셋 필요
  - 예: Emo-FilM (30명 fMRI 참가자 본인이 rating)

---

### 6.3 Event Boundary Annotations - Baldassano et al. (2017)

> **논문**: "Discovering event structure in continuous narrative perception and memory"
> **저널**: Neuron, 95(3), 709-721
> **방법론**: BrainIAK HMM/GSBS

**수집 방법**:
- 독립 참가자들이 영화 시청하며 "event 전환" 지점에서 버튼 누름
- **Binary behavioral boundaries**

**데이터**:
- **Ground truth**: 약 **20개 events** (optimal K)
- Neural event segmentation (HMM)으로 검증됨
- Angular Gyrus, PCC 등에서 event boundary 탐지

**NBB 활용**:
- Event boundary detection task (Level 6: Event × Narrative)
- 모델이 narrative transition을 얼마나 잘 탐지하는지 평가

### 6.4 Scene-level Emotional Ratings - Chen et al. (2017) 원본

> 원본 논문에 이미 포함된 annotation

**수집 방법**:
- **4명 independent raters**
- 각 50개 scene별로 평정

**측정 항목**:
| 항목 | 척도 | Interrater reliability |
|------|------|----------------------|
| Valence | Positive/Negative | r = 0.564 ± 0.084 |
| Arousal | 1-5점 | 위와 동일 |

**Ke et al.과의 차이**:
- Chen et al.: Scene-level (50개 점), 4명
- Ke et al.: TR-level (연속), 120명
- 둘 다 활용 가능하지만 temporal resolution이 다름

### 6.5 Social Feature Annotations - 최근 연구

> **논문**: "Multidimensional neural representations of social features during movie watching"
> **저널**: Social Cognitive and Affective Neuroscience, 2024

**수집 방법**:
- 각 video segment별 **social feature** annotation
- Sherlock + 500 Days of Summer 사용

**측정 항목** (추정):
- Character presence
- Social interaction type
- Theory of Mind demands
- Emotional expression

**NBB 활용**:
- Social cognition prediction task
- Character/interaction classification

### 6.6 Naturalistic-data.org 추가 파일들

> **출처**: Luke Chang's preprocessed version
> **URL**: https://gin.g-node.org/ljchang/Sherlock

| 파일 | 내용 | NBB 활용 |
|------|------|---------|
| `Sherlock_Recall_Scene_n50_Onsets.csv` | 각 피험자가 언제 어떤 scene을 recall했는지 | Recall prediction |
| `Sherlock_Segments_1000_NN_2017.xlsx` | **1000개 segment**로 세분화된 scene annotations | Fine-grained scene classification |

### 6.7 Automated Annotations (Pliers)

> **출처**: naturalistic-data.org 튜토리얼
> **URL**: http://naturalistic-data.org/content/Pliers_Tutorial.html

**자동 추출 가능한 features**:

| 카테고리 | Features | 설명 |
|----------|----------|------|
| **Word-level** | Age of Acquisition | 단어 습득 연령 |
| | Valence/Arousal/Dominance | Warriner et al. norms |
| **Audio** | Pitch, Loudness | 음성 특성 |
| | Speech rate | 말하기 속도 |
| **Video** | Luminance | 밝기 |
| | Motion energy | 움직임 정도 |
| | Face detection | 얼굴 탐지 |

**NBB 활용**:
- Low-level perceptual feature prediction
- Multimodal feature alignment

---

## 7. NBB Task Mapping (종합)

### 7.1 가능한 Tasks - 업데이트

| Task | Output Type | Target Complexity | Annotation 출처 | 데이터 가용성 | 난이도 |
|------|-------------|-------------------|-----------------|--------------|--------|
| **Arousal Tracking** | Timeseries | Affective | Ke et al. (2025) | ✅ GitHub | 중 |
| **Valence Tracking** | Timeseries | Affective | Ke et al. (2025) | ✅ GitHub | 상 |
| **Engagement Prediction** | Timeseries | Affective | Song et al. (2021) | ✅ GitHub | 중 |
| **Event Boundary Detection** | Event | Narrative | Baldassano et al. (2017) | ✅ BrainIAK | 상 |
| **Scene Classification** | Scalar | Narrative | Chen et al. (2017) | ✅ OpenNeuro | 중 |
| **Fine-grained Scene** | Scalar | Narrative | 1000 segments | ✅ naturalistic-data.org | 상 |
| **Recall Prediction** | Timeseries | Memory | Chen et al. (2017) | ✅ OpenNeuro | 상 |
| **Social Feature Prediction** | Timeseries | Social | 최근 연구 | ⚠️ 확인 필요 | 상 |
| **Perceptual Feature Prediction** | Timeseries | Perceptual | Pliers 자동 추출 | ✅ 자동 생성 | 하 |

### 7.2 NBB에서의 활용 우선순위 (수정)

#### Tier 1: 바로 사용 가능 (검증된 baseline 있음)

1. **Arousal Tracking** (Timeseries × Affective)
   - Ke et al. (2025) annotation
   - CPM baseline: r ≈ 0.27-0.58
   - **추천 이유**: 검증된 baseline, 높은 ISC (r=0.502)

2. **Engagement Prediction** (Timeseries × Affective)
   - Song et al. (2021) annotation
   - CPM baseline 있음
   - Arousal과 double dissociation으로 흥미로운 비교 가능

#### Tier 2: 사용 가능 (baseline 구축 필요)

3. **Event Boundary Detection** (Event × Narrative)
   - Baldassano et al. (2017) ground truth
   - HMM baseline 방법론 있음
   - **추천 이유**: Narrative understanding의 핵심 task

4. **Scene Classification** (Scalar × Narrative)
   - 50 scenes → classification
   - Run-level보다 세분화

#### Tier 3: 추가 조사 필요

5. **Social Feature Prediction**
   - Annotation 접근성 확인 필요
   - 흥미로운 task이지만 데이터 확보 우선

6. **Recall Prediction**
   - 복잡한 task (encoding-retrieval alignment)
   - 고급 task로 적합

### 7.3 주의사항

**Cropping 필수!**
```python
# 예시: Subject 01 Movie Part 1
# Crop from beginning: 20 TRs
# Crop from end: 7 TRs
# 결과: 946 TRs

fmri_data = fmri_data[20:-7]  # 또는 fmri_data[20:966]
```

**Recall 데이터 특수성**:
- 피험자마다 길이 다름
- Scene alignment 필요
- naturalistic-data.org 버전 사용 권장

---

## 8. 코드 및 리소스

### 8.1 분석 튜토리얼

**Naturalistic Data Analysis Course**:
- URL: http://naturalistic-data.org/
- Sherlock dataset 활용한 ISC, RSA 튜토리얼 포함
- Python 기반 (BrainIAK, NiLearn)

### 8.2 관련 GitHub

| Repo | 내용 |
|------|------|
| [snastase/narratives](https://github.com/snastase/narratives) | Narratives fMRI dataset |
| [jinke828/AffectPrediction](https://github.com/jinke828/AffectPrediction) | Emotion ratings + CPM code |
| [brainiak/brainiak](https://github.com/brainiak/brainiak) | ISC, HTFA 분석 도구 |

### 8.3 다운로드

**DataLad 사용**:
```bash
datalad clone https://github.com/OpenNeuroDatasets/ds001132.git
cd ds001132
datalad get sub-01/func/*  # 필요한 파일만 다운로드
```

**전처리된 버전**:
```bash
datalad install https://gin.g-node.org/ljchang/Sherlock
```

---

## 9. 관련 문서

- [[task-taxonomy]] - NBB Task 체계
- [[dataset-mapping]] - 데이터셋 매핑
- [[narratives-paper]] - Narratives 논문 노트

---

## 10. TODO (향후 추가)

- [ ] 파생 논문 상세 정리 (별도 문서)
- [ ] Event boundary detection 방법론 조사
- [ ] Sherlock loader 구현 시 주의점 정리

---

#nbb #dataset #sherlock #naturalistic #memory #emotion
