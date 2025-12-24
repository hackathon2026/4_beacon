# The Neural Representation of Visually Evoked Emotion Is High-Dimensional, Categorical, and Distributed across Transmodal Brain Regions

> Horikawa, T., Cowen, A.S., Keltner, D., & Kamitani, Y. (2020)
> iScience (Cell Press)
> https://doi.org/10.1016/j.isci.2020.101060

---

## 기본 정보

| 항목 | 내용 |
|------|------|
| OpenNeuro | ds002425 |
| 피험자 수 | **5명** |
| 비디오 수 (fMRI) | 2,181개 |
| 비디오 수 (behavioral) | 2,185개 |
| Emotion Categories | **27개** (Cowen & Keltner 2017) |
| TR | 2000 ms (2초) |
| TE | 43 ms |
| Voxel size | 2 × 2 × 2 mm |
| Slices | 76 |
| Multiband factor | 4 |
| Scanner | 3T Siemens |
| 시설 | Kokoro Research Center, Kyoto University |
| 출판일 | 2020년 4월 |

**Links:**
- [Paper (iScience)](https://www.cell.com/iscience/fulltext/S2589-0042(20)30245-5)
- [PubMed](https://pubmed.ncbi.nlm.nih.gov/32353765/)
- [OpenNeuro](https://openneuro.org/datasets/ds002425)
- [GitHub](https://github.com/KamitaniLab/EmotionVideoNeuralRepresentation)
- [GitHub (Python)](https://github.com/KamitaniLab/EmotionVideoNeuralRepresentationPython)

---

## Abstract 요약

**핵심 연구 질문**: 다양한 감정 경험의 신경 기반은 무엇인가? 감정은 카테고리로 표상되는가, 차원으로 표상되는가?

**방법**: 5명의 피험자가 2,181개의 감정 유발 비디오를 시청하는 동안 fMRI 측정

**주요 발견**:
1. **27개 감정 카테고리**가 fMRI 패턴에서 정확하게 예측됨 (neural decoding)
2. **카테고리 > 차원**: 감정 카테고리가 valence-arousal 차원보다 뇌 반응을 더 잘 설명
3. **Transmodal 영역에 분포**: 감정 표상은 감각 영역이 아닌 고차 영역에 분포
4. **감정별 Regional Configuration**: 각 감정은 고유한 뇌 영역 패턴을 가짐

**NBB 관점에서 핵심:**

| 항목 | 내용 | NBB 의미 |
|------|------|----------|
| 27 emotion categories | 가장 풍부한 감정 분류 체계 | 다양한 감정 분류 task 정의 가능 |
| 2,181 videos | 대규모 자극 다양성 | 일반화 가능성 |
| Video-level annotation | 비디오별 평균 score | **Timeseries task 불가** |
| 5명 피험자 | 매우 적은 표본 | Cross-subject 분석 제한 |

---

## Part A: Background & Motivation

### 1. 왜 이 연구를 했나?

#### 감정 표상의 핵심 논쟁: Categorical vs Dimensional

**두 가지 대립하는 관점:**

```
Dimensional View (차원 관점)          Categorical View (카테고리 관점)
────────────────────                  ────────────────────────────
감정 = Valence × Arousal              감정 = 구분되는 카테고리들

   High Arousal                        [Joy] [Fear] [Anger] [Sadness]
        ↑
  [───┼───]→ Positive                  [Surprise] [Disgust] [Contempt]
        │     Valence
   Low Arousal                         → Ekman's Basic Emotions (6개)
                                       → Cowen & Keltner (27개)
```

**Dimensional View (Russell, 1980):**
- 모든 감정은 2개 축으로 설명 가능
- **Valence**: 좋음 ↔ 나쁨
- **Arousal**: 각성 ↔ 이완
- 장점: 간결함, 측정 용이
- 한계: "행복"과 "흥분"이 같은 사분면

**Categorical View (Ekman, 1992):**
- 기본 감정들이 생물학적으로 구분됨
- 각 감정은 고유한 신경/행동/생리 패턴
- 장점: 직관적, 질적 차이 포착
- 한계: 카테고리 수에 대한 합의 부재 (6개? 27개?)

#### Cowen & Keltner (2017): 27개 감정 발견

**PNAS 논문의 핵심 발견:**

> "Self-report captures 27 distinct categories of emotion bridged by continuous gradients"

- 2,185개 비디오에 대한 853명의 감정 보고 분석
- 통계적 방법으로 **27개 구분되는 감정 카테고리** 발견
- 카테고리들은 **연속적 gradient로 연결됨**
- Categorical + Dimensional의 통합적 관점

**Horikawa et al. (2020)의 질문:**
> "이 27개 감정이 뇌에서도 구분되는가?"
> "카테고리가 차원보다 뇌 표상을 더 잘 설명하는가?"

#### 기존 신경과학 연구의 한계

**기존 연구들의 문제:**
1. **제한된 감정 범위**: 보통 4-6개 기본 감정만 연구
2. **통제된 자극**: 얼굴 표정, 단순 이미지 (생태학적 타당성 부족)
3. **차원 모델 의존**: Valence-Arousal에만 초점
4. **개인 경험 무시**: 표현된 감정 vs 경험된 감정 혼동

**이 연구의 해결 방안:**
- 27개 감정 전체 연구
- 2,181개 자연스러운 비디오 사용
- 카테고리 vs 차원 직접 비교
- Naturalistic paradigm

---

### 2. 27 Emotion Categories 상세

#### 전체 목록

| # | 카테고리 | 한국어 | 설명 |
|---|----------|--------|------|
| 1 | **Admiration** | 존경 | 누군가의 능력/성취에 대한 경외감 |
| 2 | **Adoration** | 동경 | 깊은 사랑과 존경 |
| 3 | **Aesthetic Appreciation** | 미적 감상 | 아름다움에 대한 감탄 |
| 4 | **Amusement** | 즐거움 | 재미있거나 우스운 것에 대한 반응 |
| 5 | **Anger** | 분노 | 불의나 방해에 대한 반응 |
| 6 | **Anxiety** | 불안 | 불확실한 위협에 대한 우려 |
| 7 | **Awe** | 경외 | 위대함이나 숭고함에 대한 경험 |
| 8 | **Awkwardness** | 어색함 | 사회적으로 불편한 상황 |
| 9 | **Boredom** | 지루함 | 흥미나 관여 부족 |
| 10 | **Calmness** | 평온 | 평화롭고 이완된 상태 |
| 11 | **Confusion** | 혼란 | 이해의 어려움 |
| 12 | **Craving** | 갈망 | 강한 욕구 |
| 13 | **Disgust** | 혐오 | 역겨운 것에 대한 반응 |
| 14 | **Empathic Pain** | 공감적 고통 | 타인의 고통에 대한 공감 |
| 15 | **Entrancement** | 황홀 | 완전히 매료된 상태 |
| 16 | **Excitement** | 흥분 | 높은 에너지와 기대 |
| 17 | **Fear** | 공포 | 임박한 위협에 대한 반응 |
| 18 | **Horror** | 공포(극도의) | 극단적인 공포와 충격 |
| 19 | **Interest** | 관심 | 호기심과 참여 |
| 20 | **Joy** | 기쁨 | 행복과 만족감 |
| 21 | **Nostalgia** | 향수 | 과거에 대한 그리움 |
| 22 | **Relief** | 안도 | 위협 제거 후의 이완 |
| 23 | **Romance** | 로맨스 | 낭만적 사랑과 친밀감 |
| 24 | **Sadness** | 슬픔 | 상실이나 실망에 대한 반응 |
| 25 | **Satisfaction** | 만족 | 성취나 충족감 |
| 26 | **Sexual Desire** | 성적 욕구 | 성적 끌림 |
| 27 | **Surprise** | 놀라움 | 예상치 못한 것에 대한 반응 |

#### 카테고리 간 관계

**핵심 발견**: 27개 카테고리는 discrete하지만 **continuous gradients로 연결됨**

```
Valence 차원에서의 분포:

Positive                                           Negative
←─────────────────────────────────────────────────→
Joy    Amusement    Calmness    Sadness    Anger    Disgust
  \      /            |            |          \      /
   \    /             |            |           \    /
 Excitement     Boredom       Anxiety      Fear  Horror

Arousal 차원에서의 분포:

High Arousal
    ↑
Excitement  Fear  Horror  Anger  Surprise
    |
Amusement  Anxiety  Disgust
    |
Interest  Sadness  Confusion
    |
Calmness  Boredom  Nostalgia
    ↓
Low Arousal
```

**Gradient 연결 예시:**
- Joy ↔ Amusement ↔ Excitement (positive high arousal cluster)
- Fear ↔ Horror ↔ Anxiety (negative anticipation cluster)
- Admiration ↔ Awe ↔ Aesthetic Appreciation (transcendent cluster)

---

### 3. 원본 자극: Cowen & Keltner (2017) 비디오

#### 비디오 수집 과정

| 항목 | 내용 |
|------|------|
| 출처 | YouTube, Vimeo 등 인터넷 |
| 수집 기준 | 특정 감정을 유발할 것으로 예상 |
| 초기 수집 | 2,185개 비디오 |
| fMRI 사용 | 2,181개 (4개 제외) |
| 평균 길이 | 약 5-10초 (short clips) |
| 내용 | 동물, 자연, 사고, 스포츠, 음악 등 |

#### 비디오 예시

| 감정 | 비디오 예시 |
|------|------------|
| **Awe** | 우주 영상, 거대한 자연 풍경 |
| **Amusement** | 귀여운 동물, 코미디 장면 |
| **Horror** | 공포 영화 클립, 사고 장면 |
| **Sadness** | 감동적인 이별 장면, 슬픈 음악 |
| **Disgust** | 혐오스러운 장면 (음식, 곤충 등) |
| **Romance** | 로맨틱 장면, 키스 |

#### Behavioral Annotation 방법

**Cowen & Keltner (2017)에서의 수집:**

| 방법 | Study 1 | Study 2 | Study 3 |
|------|---------|---------|---------|
| 참가자 | 853명 (Amazon MTurk) | 비슷한 규모 | 비슷한 규모 |
| 방식 | Free labeling | Forced choice (34 categories) | Dimensional rating |
| 분석 | Semantic clustering | Category classification | Factor analysis |

**결과:**
- 27개 카테고리가 재현 가능하게 발견됨
- 각 비디오에 27개 감정 score 할당 (연속값)
- Inter-rater agreement 확인

---

## Part B: Experimental Design

### 4. fMRI 실험

#### 참가자

| 항목 | 내용 |
|------|------|
| 인원 | **5명** |
| 성별 | 정보 없음 |
| 연령 | 정보 없음 (성인으로 추정) |
| 손잡이 | 정보 없음 (오른손잡이로 추정) |
| 시력 | 정상 또는 교정 |
| 배제 기준 | 정신과/신경학적 질환 없음 |

**중요 한계:**
> ⚠️ 5명은 fMRI 연구로서는 **매우 적은 표본 크기**
> Cross-subject generalization에 심각한 제한

#### fMRI 획득 파라미터

| 파라미터 | 값 |
|----------|-----|
| 스캐너 | 3T Siemens |
| 시퀀스 | Multiband Gradient Echo-Planar Imaging (EPI) |
| TR | **2000 ms** (2초) |
| TE | 43 ms |
| Flip angle | 80° |
| FOV | 192 × 192 mm |
| Voxel size | **2 × 2 × 2 mm** |
| Slices | 76 |
| MB factor | 4 |
| 시설 | Kokoro Research Center, Kyoto University |

**시간 해상도 비교:**

| 데이터셋 | TR | 비고 |
|---------|-----|------|
| Horikawa (2020) | **2.0초** | 느림 |
| Emo-FilM | 1.3초 | 중간 |
| Narratives | 1.5초 | 중간 |
| Sherlock | 1.5초 | 중간 |

#### 실험 절차

```
[Session 구조]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
각 피험자: 여러 세션에 걸쳐 2,181개 비디오 시청

세션 1: Videos 1-500
세션 2: Videos 501-1000
...
세션 N: Videos 2001-2181

[각 비디오 Trial 구조]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
┌──────────────────────────────────────────────┐
│ [Fixation] → [Video] → [Fixation/ITI]        │
│    ~1초       5-10초      변동                │
└──────────────────────────────────────────────┘

Video 시청:
- 피험자는 수동적으로 시청
- 특별한 과제 없음
- 자연스러운 감정 반응 유도
```

#### fMRI 데이터 처리

**HRF 고려:**
```
비디오 제시 (t=0)
       │
       ▼ (~4초)
BOLD 반응 시작
       │
       ▼ (~6초)
BOLD 피크
       │
       ▼
저자들: fMRI 볼륨을 **4초 shift** 후 평균
```

**비디오별 평균 fMRI 계산:**
```python
# 각 비디오에 대해
for video in videos:
    # 해당 비디오 제시 중 볼륨들 (4초 shift 후)
    shifted_volumes = fmri_data[video_onset + 4s : video_offset + 4s]
    # 평균 계산
    video_fmri[video] = np.mean(shifted_volumes, axis=0)

# 결과: 2,181개 비디오 × 뇌 복셀 matrix
```

**핵심 포인트:**
> **비디오별로 평균된 fMRI 사용**
> → 시계열 정보 손실
> → Emotion Tracking (Timeseries) task 불가능

---

### 5. Emotion Annotation

#### 사용된 Annotation

**출처:** Cowen & Keltner (2017) behavioral study

| 항목 | 내용 |
|------|------|
| 평가자 수 | 853명 (Amazon MTurk) |
| 평가 방식 | 각 비디오에 대해 27개 감정 score |
| Score 범위 | 0-1 (연속) |
| 할당 방법 | 각 비디오는 여러 평가자가 평가 → 평균 |

#### 비디오별 Emotion Score

```
비디오 1: [Joy=0.8, Fear=0.1, Anger=0.0, Sadness=0.2, ...]
비디오 2: [Joy=0.2, Fear=0.7, Anger=0.1, Sadness=0.3, ...]
...
비디오 2181: [Joy=0.5, Fear=0.0, Anger=0.0, Sadness=0.1, ...]
```

**핵심 한계:**
> 각 비디오마다 **하나의 emotion score vector**
> 비디오 내 시간에 따른 감정 변화 정보 **없음**

#### Emo-FilM과의 비교

| 항목 | Horikawa (2020) | Emo-FilM |
|------|-----------------|----------|
| Annotation 방식 | **비디오별 평균** | **연속 1Hz** |
| 시간 해상도 | 없음 (비디오 단위) | 1초마다 |
| 감정 dynamics | 포착 불가 | 포착 가능 |
| 적합한 task | Classification | **Tracking** |

---

## Part C: Analysis Methods

### 6. Neural Decoding (Brain → Emotion)

#### 목표
fMRI 패턴에서 27개 감정 score 예측

#### 방법

**Decoder 구조:**
```
Input: 뇌 복셀 패턴 (각 비디오별 평균 fMRI)
       ↓
Feature Selection (상위 8000 복셀)
       ↓
Regularized Linear Regression (L2)
       ↓
Output: 27개 감정 score 예측
```

**Cross-validation:**
```
6-fold CV:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Fold 1: [Test] [Train] [Train] [Train] [Train] [Train]
Fold 2: [Train] [Test] [Train] [Train] [Train] [Train]
...
Fold 6: [Train] [Train] [Train] [Train] [Train] [Test]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
→ 모든 비디오가 한 번씩 test set에 포함
```

#### 결과

**개별 감정 decoding 정확도:**

| 감정 | Mean r | 비고 |
|------|--------|------|
| Horror | ~0.6 | 최고 성능 |
| Fear | ~0.55 | 높음 |
| Amusement | ~0.5 | 높음 |
| Sadness | ~0.45 | 중간 |
| ... | ... | ... |
| 평균 | **~0.3-0.4** | |

**Video Identification Accuracy:**
- 카테고리 기반: **81.9%**
- 차원 기반: 68.7%
- → **카테고리가 더 효과적**

---

### 7. Encoding Models (Emotion → Brain)

#### 목표
각 뇌 복셀의 활동을 감정 score로 예측

#### 방법

**모델:**
```
Input: 27개 감정 score (또는 2개 차원)
       ↓
Linear Regression
       ↓
Output: 복셀 활동 예측
```

**비교 모델들:**
1. **Category Model**: 27개 감정 score 사용
2. **Dimension Model**: Valence + Arousal 사용
3. **Visual Model**: 객체/장면 특징 (AlexNet)
4. **Semantic Model**: Word2Vec 기반

#### 결과

**카테고리 vs 차원 비교:**

| 뇌 영역 | Category > Dimension | 비고 |
|---------|----------------------|------|
| Transmodal 영역 | **73%** 복셀 | 카테고리 우세 |
| Unimodal 영역 | 50% | 비슷함 |
| 감각 영역 | <50% | 차원이 약간 우세 |

**해석:**
- 고차 영역에서 감정은 **카테고리로 표상**
- 저차 영역에서는 차원적 표상도 존재

---

### 8. Representational Similarity Analysis (RSA)

#### 방법
비디오 간 neural similarity vs emotion similarity 비교

```
Neural RDM (2181 × 2181)     Emotion RDM (2181 × 2181)
         ↓                              ↓
      상관 분석
         ↓
   뇌가 감정 구조를 반영하는가?
```

#### 결과

**뇌 영역별 RSA:**
- **Transmodal 영역**: 높은 상관 (감정 구조 반영)
- **Sensory 영역**: 낮은 상관 (시각적 특징 반영)

---

### 9. Clustering & Dimensionality Reduction

#### UMAP 분석

**방법:**
```
2181개 비디오의 neural pattern
         ↓
      UMAP
         ↓
2D 공간에 투영
         ↓
Emotion category별로 색칠
```

**발견:**
- 같은 감정 카테고리의 비디오들이 **cluster 형성**
- 관련된 감정들이 **인접한 위치**에 배치
- → 뇌에서 감정의 categorical 구조 확인

#### K-means Clustering

**방법:**
- Neural pattern에 k-means 적용
- 최적 cluster 수 탐색

**발견:**
- **k = 8** 전후에서 최적
- 8개 cluster가 주요 감정 그룹에 대응
- → High-dimensional but **clustered** 구조

---

## Part D: Key Findings

### 10. 주요 발견 요약

#### Finding 1: 27개 감정이 뇌에서 구분됨

**증거:**
1. Neural decoding: 대부분의 감정이 chance 이상으로 예측됨
2. Video identification: 81.9% 정확도
3. RSA: 감정별 neural pattern이 구분됨
4. Clustering: 8개 주요 cluster 형성

**의미:**
> 감정은 뇌에서 **고차원적이고 categorical하게** 표상됨

#### Finding 2: 카테고리 > 차원

**정량적 비교:**

| 지표 | Category | Dimension | 우승 |
|------|----------|-----------|------|
| Video ID 정확도 | **81.9%** | 68.7% | Category |
| Encoding 설명력 | **73%** 복셀 | 27% 복셀 | Category |
| RSA 상관 | 더 높음 | 더 낮음 | Category |

**의미:**
> Valence-Arousal 2차원보다 **27개 카테고리**가 뇌 표상을 더 잘 설명

#### Finding 3: Transmodal 영역에서 감정 표상

**핵심 뇌 영역:**

| 영역 | 약어 | 역할 |
|------|------|------|
| **Inferior Parietal Lobule** | IPL | 다감각 통합, 사회 인지 |
| **Temporal Areas** | TE | 고차 시각, 의미 처리 |
| **Dorsolateral PFC** | DLPFC | 인지 조절, 작업 기억 |
| **Dorsomedial PFC** | DMPFC | 자기 참조, 사회 인지 |
| **Ventromedial PFC** | VMPFC | 가치 판단, 감정 조절 |
| **Orbitofrontal Cortex** | OFC | 보상, 감정 |
| **Amygdala** | - | 위협 탐지, 감정 처리 |
| **Cerebellum** | - | 감정 조절 (예상 외) |

**Sensory vs Transmodal 비교:**

```
감각 영역 (V1, A1)              Transmodal 영역 (PFC, IPL)
─────────────────              ──────────────────────────
시각/청각 특징 처리              감정의 categorical 표상
차원 모델과 비슷                 카테고리 모델이 우세
감정 특이성 낮음                 감정 특이성 높음
```

#### Finding 4: 감정별 Regional Configuration

**각 감정마다 다른 뇌 영역 패턴:**

| 감정 | 주요 관여 영역 |
|------|---------------|
| **Fear/Horror** | Amygdala, Insula, DMPFC |
| **Joy/Amusement** | VMPFC, OFC, Ventral Striatum |
| **Sadness** | Subgenual ACC, VMPFC |
| **Disgust** | Insula, Basal Ganglia |
| **Awe** | mPFC, Posterior Cingulate |

**의미:**
> 감정은 **단일 영역이 아닌 분산된 패턴**으로 표상됨

---

## Part E: Critical Discussion

### 11. 핵심 쟁점 및 한계

#### 쟁점 1: 피험자 수 한계 (N=5)

**문제:**
```
일반적 fMRI 연구: 20-30명
이 연구: 5명
→ 통계적 검정력 부족
→ 개인차 분석 불가능
→ Cross-subject generalization 위험
```

**저자들의 대응:**
- 모든 분석을 피험자별로 수행
- 일관된 결과 확인
- **하지만**: 5명에서 일관되어도 population 대표성 의문

**NBB 시사점:**
> 이 데이터셋으로 cross-subject prediction 모델 훈련은 **비권장**
> Within-subject 분석만 가능

#### 쟁점 2: 비디오별 평균의 한계

**문제:**
```
비디오 시청 중:
t=0s: 무서운 장면 시작 → Fear 상승
t=5s: 반전 → Surprise
t=8s: 해결 → Relief

하지만 데이터:
비디오 전체 평균 → [Fear=0.4, Surprise=0.3, Relief=0.3]
→ 시간에 따른 dynamics 정보 손실
```

**결과:**
- Emotion **Tracking** (Timeseries) task 불가능
- 감정의 temporal dynamics 연구 불가능
- 순간적 감정 반응 vs 전체 인상 구분 불가

**Emo-FilM과의 비교:**

| 측면 | Horikawa (2020) | Emo-FilM |
|------|-----------------|----------|
| Temporal 정보 | ❌ 없음 | ✅ 1Hz |
| Emotion dynamics | ❌ 불가 | ✅ 가능 |
| Event detection | ❌ 불가 | ✅ 가능 |
| Peak analysis | ❌ 불가 | ✅ 가능 |

#### 쟁점 3: Annotation과 fMRI 피험자 불일치

**문제:**
```
Emotion annotation: 853명 (MTurk)
fMRI 피험자: 5명

→ fMRI 피험자의 실제 감정 경험 ≠ 853명 평균
→ 개인차가 큰 감정에서 mismatch 발생 가능
```

**비교:**

| 데이터셋 | Annotators = Subjects? |
|---------|------------------------|
| Horikawa (2020) | ❌ 다름 (853명 vs 5명) |
| **Emo-FilM** | ❌ 다름 (44명 vs 30명) |
| HBN | ✅ 같음 |
| Sherlock ratings | ✅ 같음 |

**의미:**
> 두 데이터셋 모두 "평균적 감정 반응"을 target으로 사용
> 개인의 실제 경험과 괴리 가능성

#### 쟁점 4: 짧은 비디오 자극

**특징:**
- 평균 5-10초 비디오
- 매우 짧은 감정 유발
- 자연스러운 서사적 맥락 부족

**Naturalistic paradigm과의 비교:**

| 데이터셋 | 자극 길이 | 서사적 맥락 |
|---------|----------|------------|
| Horikawa (2020) | 5-10초 | 없음 |
| Emo-FilM | 6-17분 | 있음 |
| Sherlock | 50분 | 풍부함 |
| Narratives | 3-56분 | 풍부함 |

**의미:**
> 이 연구는 "naturalistic"이지만 서사적 맥락은 제한적
> 복잡한 감정 dynamics 연구에는 한계

#### 쟁점 5: Categorical vs Dimensional 해석

**저자들의 주장:**
> "Categories better predict brain responses than dimensions"

**주의점:**
1. 27개 카테고리 (27 features) vs 2개 차원 (2 features)
   - Feature 수 차이로 인한 이점?
   - 공정한 비교인가?

2. Categories가 Dimensions를 포함할 수 있음
   - Joy = high valence, moderate arousal
   - 카테고리가 차원 정보 + α

3. "Either/Or" 아닌 "Both/And"일 수 있음
   - 뇌가 둘 다 사용할 가능성

---

### 12. NBB 관점 종합 평가

#### 장점

| 항목 | 설명 |
|------|------|
| **27 emotion categories** | 가장 풍부한 감정 분류 체계 |
| **높은 공간 해상도** | 2mm isotropic |
| **대규모 자극** | 2,181개 비디오 |
| **재현 가능** | 코드 & 데이터 공개 |
| **이론적 기반** | Cowen-Keltner 27 emotion |

#### 단점

| 항목 | 설명 | 심각도 |
|------|------|--------|
| **피험자 5명** | Cross-subject 분석 제한 | 높음 |
| **비디오별 평균** | Timeseries task 불가 | **치명적** |
| **TR 2초** | 시간 해상도 낮음 | 중간 |
| **짧은 비디오** | 서사적 맥락 부족 | 중간 |

#### NBB Task 적합성

| Task | Output Type | Target | 적합성 | 이유 |
|------|-------------|--------|--------|------|
| Emotion Classification | Scalar | Affective | ✅ | 27 categories 분류 |
| Video Identification | Scalar | Semantic | ✅ | Video-level 예측 |
| **Emotion Tracking** | **Timeseries** | **Affective** | **❌** | **annotation 없음** |
| Emotion Peak Detection | Event | Affective | ❌ | temporal 정보 없음 |

---

## Part F: NBB Application

### 13. NBB에서의 활용 방안

#### 역할 분담: Emo-FilM vs Horikawa (2020)

```
NBB Emotion Tasks 구조:

┌─────────────────────────────────────────────────────────┐
│                    Affective Tasks                       │
├───────────────────────────┬─────────────────────────────┤
│   Timeseries Task         │     Scalar Task             │
│   (Emotion Tracking)      │     (Emotion Classification)│
├───────────────────────────┼─────────────────────────────┤
│   **Emo-FilM** (Primary)  │   **Horikawa (2020)**       │
│   - 50 items (CPM)        │   - 27 categories           │
│   - 1Hz annotation        │   - 2,181 videos            │
│   - 30 subjects           │   - 5 subjects              │
│   - 14 films              │   - High diversity          │
└───────────────────────────┴─────────────────────────────┘
```

#### 구체적 Task 정의

**1. 27-Category Emotion Classification**
```
Task: Video 시청 후 27개 감정 카테고리 예측
Input: 비디오별 평균 fMRI 패턴
Output: 27-dim emotion score vector
Metric: Correlation per category, Video ID accuracy
Baseline: Ridge regression (논문 방법 그대로)
```

**2. Emotion Category Identification**
```
Task: 주어진 fMRI 패턴이 어떤 비디오의 것인지
Input: fMRI 패턴
Output: Video ID
Metric: Top-1, Top-5 accuracy
Baseline: 81.9% (논문 결과)
```

**3. Categorical vs Dimensional Comparison**
```
Task: 27 categories vs Valence-Arousal 비교
Input: 동일한 fMRI 데이터
Output: 두 모델의 예측 성능 비교
Metric: R², encoding performance
연구 질문: Brain Foundation Models도 categorical 표상을 학습하는가?
```

#### Cross-Dataset 활용

**Emotion Taxonomy 통합:**

| 카테고리 | Horikawa (27) | Emo-FilM (50) | 공통 |
|----------|---------------|---------------|------|
| Joy | ✅ | ✅ (as Good) | ✅ |
| Fear | ✅ | ✅ | ✅ |
| Anger | ✅ | ✅ | ✅ |
| Sadness | ✅ | ✅ | ✅ |
| Surprise | ✅ | ✅ (SuddenEvent) | ✅ |
| ... | ... | ... | ... |

**가능한 분석:**
1. 두 데이터셋에서 공통 감정의 neural pattern 비교
2. 모델이 한 데이터셋에서 학습하고 다른 곳에서 일반화되는지

---

### 14. 핵심 파일 구조

#### OpenNeuro ds002425

```
ds002425/
├── participants.tsv           # 5 subjects 정보
├── sub-01/ ~ sub-05/
│   ├── anat/
│   │   └── sub-XX_T1w.nii.gz
│   └── func/
│       ├── sub-XX_task-video_run-01_bold.nii.gz
│       ├── sub-XX_task-video_run-02_bold.nii.gz
│       └── ... (여러 run)
└── stimuli/
    └── (비디오 정보?)
```

#### GitHub Repository

```
EmotionVideoNeuralRepresentation/
├── code/
│   ├── emotion2020_analysis_BATCH.m  # Main analysis script
│   └── ... (분석 코드)
├── data/
│   └── fmri/
│       └── misc/
│           └── (ROI masks, etc.)
└── README.md
```

#### 핵심 파일

| 파일 | 내용 | 용도 |
|------|------|------|
| `*_bold.nii.gz` | fMRI 시계열 | 입력 데이터 |
| Emotion scores | 27개 카테고리 점수 | Target |
| ROI masks | 뇌 영역 마스크 | 분석용 |

---

### 15. 제한점 & 주의사항

#### 사용 시 주의

| 항목 | 주의사항 |
|------|----------|
| **피험자 수** | 5명 → cross-subject 분석 비권장 |
| **Timeseries 불가** | 비디오별 평균만 있음 |
| **비디오 접근성** | 저작권 문제로 원본 비디오 미제공 가능 |
| **전처리** | 논문 방법대로 해야 재현 가능 |

#### 권장 사용 방식

```
권장:
✅ Within-subject decoding 재현
✅ 27 category classification task
✅ Categorical vs Dimensional 비교 연구
✅ Emo-FilM과의 보완적 사용

비권장:
❌ Cross-subject prediction 모델 훈련
❌ Emotion Tracking (Timeseries) task
❌ Event-based 분석
```

---

## Part G: Summary & Checklist

### 16. Quick Reference Card

| 항목 | 값 |
|------|-----|
| **Primary Task** | Emotion Category Classification (Scalar) |
| **Target** | 27 emotion categories |
| **Input** | 비디오별 평균 fMRI (5 subjects × 2,181 videos) |
| **TR** | 2초 |
| **Annotation** | 비디오별 27-dim score |
| **Quality** | Decoding accuracy ~0.3-0.4 per category |
| **Noise ceiling** | Video ID 81.9% |

### 17. NBB 구현 우선순위

| 순위 | Task | 산출물 |
|------|------|--------|
| P2 | Data loader | `nbb/datasets/horikawa2020.py` |
| P2 | 27-category classification task | `nbb/tasks/emotion_classification.py` |
| P3 | Categorical vs Dimensional comparison | `nbb/analysis/cat_vs_dim.py` |

### 18. 핵심 메시지

> **Horikawa et al. (2020)**은 감정의 **categorical neural representation**을 보여준 중요한 연구다.
> 27개 감정 카테고리와 2,181개 비디오라는 풍부한 자원을 제공한다.
>
> **그러나** 5명의 피험자와 비디오별 평균 annotation으로 인해
> NBB의 핵심 task인 **Emotion Tracking (Timeseries)**에는 사용할 수 없다.
>
> **Emo-FilM과 상호 보완적으로** 사용하여:
> - Emo-FilM: Emotion Tracking (Timeseries)
> - Horikawa: Emotion Classification (Scalar)
>
> 두 task를 통해 모델의 affective processing 능력을 평가할 수 있다.

---

### 19. 체크리스트

#### 논문 읽기
- [x] Abstract
- [x] Introduction / Background
- [x] Methods (subjects, stimuli, fMRI)
- [x] Analysis methods
- [x] Results
- [ ] Supplementary Materials (상세 수치)
- [ ] Data availability 확인

#### NBB 구현
- [ ] OpenNeuro 데이터 다운로드 테스트
- [ ] fMRI 파일 구조 확인
- [ ] Emotion annotation 파일 확인
- [ ] Baseline 모델 재현 테스트

#### 비교 분석
- [ ] Emo-FilM과의 상세 비교
- [ ] 공통 emotion category 매핑
- [ ] Cross-dataset 일반화 가능성 검토

---

## References

1. Horikawa, T., Cowen, A. S., Keltner, D., & Kamitani, Y. (2020). The neural representation of visually evoked emotion is high-dimensional, categorical, and distributed across transmodal brain regions. *iScience*, 23(5), 101060.

2. Cowen, A. S., & Keltner, D. (2017). Self-report captures 27 distinct categories of emotion bridged by continuous gradients. *Proceedings of the National Academy of Sciences*, 114(38), E7900-E7909.

3. Russell, J. A. (1980). A circumplex model of affect. *Journal of Personality and Social Psychology*, 39(6), 1161-1178.

4. Ekman, P. (1992). An argument for basic emotions. *Cognition & Emotion*, 6(3-4), 169-200.

5. Morgenroth, E., Moia, S., Vilaclara, L. et al. (2025). Emo-FilM: A multimodal dataset for affective neuroscience using naturalistic stimuli. *Scientific Data*, 12, 684.

---

#nbb #horikawa #emotion #categorical #27emotions #affective #literature
