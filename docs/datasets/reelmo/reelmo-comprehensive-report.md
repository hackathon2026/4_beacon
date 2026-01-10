# REELMO Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset Name**: REELMO (REal-time EmotionaL responses to MOvies)
> **목적**: BEACON 벤치마크용 통합 문서 (Dataset Report + EDA + Preprocessing)

---

## 목차

- [Part I: Quick Reference (빠른 참조)](#part-i-quick-reference-빠른-참조)
- [Part II: Dataset Description (데이터셋 상세)](#part-ii-dataset-description-데이터셋-상세)
- [Part III: Participant Analysis (피험자 분석)](#part-iii-participant-analysis-피험자-분석)
- [Part IV: Data Availability Check (데이터 가용성)](#part-iv-data-availability-check-데이터-가용성)
- [Part V: Annotation Deep Dive (Annotation 상세 분석)](#part-v-annotation-deep-dive-annotation-상세-분석)
- [Part VI: Unique Aspects Analysis (고유 특성 분석)](#part-vi-unique-aspects-analysis-고유-특성-분석)
- [Part VII: BEACON Task Proposals (BEACON Task 제안)](#part-vii-beacon-task-proposals-beacon-task-제안)
- [Part VIII: Preprocessing Methodology (전처리 방법론)](#part-viii-preprocessing-methodology-전처리-방법론)
- [Part IX: Comparison with Other Datasets (타 데이터셋 비교)](#part-ix-comparison-with-other-datasets-타-데이터셋-비교)
- [Part X: Implementation Checklist (구현 체크리스트)](#part-x-implementation-checklist-구현-체크리스트)
- [Part XI: References and Resources (참고 자료)](#part-xi-references-and-resources-참고-자료)

---

# Part I: Quick Reference (빠른 참조)

## 1.1 Dataset Overview Card

| 항목 | 값 |
|------|-----|
| **Dataset Name** | REELMO (REal-time EmotionaL responses to MOvies) |
| **Publication** | Scientific Data, May 2025 |
| **DOI** | https://doi.org/10.1038/s41597-025-05159-6 |
| **License** | (확인 필요) |
| **N (Behavioral)** | 161명 (behavioral annotation) |
| **N (fMRI)** | 20명 (Jojo Rabbit viewing) |
| **Movies** | 60 full-length movies |
| **fMRI Movie** | "Jojo Rabbit" (Waititi, 2019) |
| **fMRI Sessions** | 2 sessions × 1h = 2h per subject |
| **Total fMRI Hours** | 40h (20 subjects × 2h) |
| **Annotation Hours** | 1,060 hours |
| **Emotion Dimensions** | 20 affective states |
| **Scanner** | 3T (추정) |
| **TR** | (확인 필요) |
| **Storage** | ~51 GB (behavioral + fMRI) |
| **Path** | `/storage/connectome/kimbo/REELMO/` |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/REELMO/` |
| **fMRI Data** | (확인 필요) |
| **Behavioral Data** | (확인 필요) |
| **Stimuli Features** | Visual + Acoustic + Semantic (DNN-derived) |

### 주요 파일 (추정)

| 파일/폴더 | 설명 |
|----------|------|
| `behavioral/` | 161명의 moment-by-moment 정서 보고 |
| `fmri/` | 20명의 Jojo Rabbit viewing fMRI |
| `stimuli/` | 영화 메타데이터, DNN features |
| `personality/` | 성격 특성, 공감 측정 |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | REELMO | 다른 데이터셋 |
|------|--------|--------------|
| **Behavioral N** | 161명 | 20-86명 (일반적) |
| **영화 수** | 60개 full-length | 1-14개 |
| **Annotation 시간** | 1,060 hours | 수십 시간 |
| **정서 차원** | 20개 affective states | 2-6개 |
| **DNN Features** | Visual + Acoustic + Semantic | 없음/제한적 |
| **Personality Link** | ✅ 성격, 공감 | 제한적 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

REELMO는 **실시간 정서 보고**와 **자연스러운 영화 시청**을 결합한 대규모 정서 데이터셋입니다.

### 핵심 목표

1. **Ecological Validity**: 실험실 자극 대신 실제 영화 사용
2. **Temporal Resolution**: Moment-by-moment 연속 정서 보고
3. **Multi-dimensional Emotion**: 20개 정서 상태 동시 측정
4. **Individual Differences**: 성격, 공감과 정서 반응의 관계
5. **Machine Learning**: Affective computing 응용

### 두 가지 구성요소

#### 1. Behavioral Study (161명, 60개 영화)

```
참가자: 161명
영화: 60개 full-length 영화
과제: 20개 정서 상태 실시간 평정
총 시간: 1,060 hours of annotations
추가: 성격 특성, 공감, 영화 호감도
```

#### 2. fMRI Validation Study (20명, 1개 영화)

```
참가자: 20명
영화: "Jojo Rabbit" (Waititi, 2019)
세션: 2 sessions × 1h = 2h per subject
총 시간: 40 hours of fMRI data
검증: ISC, Affective encoding analysis
```

**BEACON 활용 가치**:
- **Large-scale Annotation**: 1,060시간의 정서 annotation
- **fMRI Validation**: Jojo Rabbit 영화의 뇌 활동 데이터
- **Affective Computing**: DNN 기반 정서 예측 모델 훈련
- **Individual Differences**: 성격-뇌-정서 삼각 관계 연구

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Erika Sampaolo | IMT School for Advanced Studies Lucca, Italy |
| **연구팀** | SANe (Social and Affective Neuroscience) Group | MoMiLab, IMT Lucca |
| **공동저자** | (확인 필요) | IMT Lucca |

### 연구 기관

- **IMT School for Advanced Studies Lucca**: 이탈리아 루카, 인지 신경과학
- **MoMiLab**: Molecular Mind Laboratory
- **SANe Group**: Social and Affective Neuroscience 연구 그룹

---

## 2.3 실험 설계

### Behavioral Study Design

```
영화 시청 중 연속 정서 평정:
├─ 20개 정서 상태
├─ Moment-by-moment (연속)
├─ 각 영화 전체 길이 (~90-150분)
└─ 추가 설문: 성격, 공감, 호감도

60개 영화 × ~2시간 평균 × 다수 참가자 = 1,060시간
```

### fMRI Validation Design

```
Jojo Rabbit (2019) 시청:
├─ 영화 길이: ~108분
├─ 2 sessions: 각 ~54분 (휴식 포함)
├─ 20명 × 2h = 40h fMRI 데이터
└─ 분석: ISC, Affective encoding
```

### 영화: Jojo Rabbit (2019)

| 항목 | 값 |
|------|-----|
| **제목** | Jojo Rabbit |
| **감독** | Taika Waititi |
| **연도** | 2019 |
| **장르** | Comedy-Drama, War, Satire |
| **길이** | 108분 |
| **언어** | English (일부 German) |
| **정서 범위** | 광범위 (코미디, 공포, 슬픔, 희망) |

**선정 이유**:
- 다양한 정서 유발 (코미디 ↔ 비극)
- 사회적 상호작용 풍부 (ToM 연구 적합)
- 높은 engagement (수상작)

---

## 2.4 스캐너 및 촬영 파라미터

### 스캐너 정보 (추정)

| 항목 | 값 |
|------|-----|
| **Scanner** | 3T (제조사/모델 확인 필요) |
| **Institution** | IMT Lucca, Italy |

### 기능적 영상 (BOLD)

| 파라미터 | 값 (확인 필요) |
|---------|---------------|
| **TR** | (확인 필요) |
| **TE** | (확인 필요) |
| **Voxel Size** | (확인 필요) |
| **Sessions** | 2 |
| **Duration/Session** | ~1h |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

### Behavioral Study (161명)

| 항목 | 값 |
|------|-----|
| **N** | 161명 |
| **성별** | (확인 필요) |
| **연령** | (확인 필요) |
| **모집** | 온라인 |

### fMRI Study (20명)

| 항목 | 값 |
|------|-----|
| **N** | 20명 |
| **성별** | (확인 필요) |
| **연령** | (확인 필요) |
| **손잡이** | (확인 필요) |

---

## 3.2 개인차 변수

### 성격 특성

REELMO는 성격 특성(Big Five 등)을 측정하여 정서 반응 동기화와의 관계를 연구합니다.

| Domain | Description |
|--------|-------------|
| **Openness** | 새로운 경험에 대한 개방성 |
| **Conscientiousness** | 성실성, 계획성 |
| **Extraversion** | 외향성, 사교성 |
| **Agreeableness** | 친화성, 협조성 |
| **Neuroticism** | 신경증, 정서적 불안정성 |

### 공감 (Empathy)

| Component | Description |
|-----------|-------------|
| **Cognitive Empathy** | 타인 관점 이해 |
| **Affective Empathy** | 타인 정서 공유 |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요 (추정)

```
/storage/connectome/kimbo/REELMO/
├── behavioral/
│   ├── emotion_ratings/          # 1,060시간 정서 보고
│   ├── personality_traits/       # 성격 특성
│   ├── empathy_scores/           # 공감 측정
│   └── movie_liking/             # 영화 호감도
├── fmri/
│   ├── sub-01/ ~ sub-20/         # 20명 피험자
│   │   ├── anat/                 # T1w
│   │   └── func/                 # Jojo Rabbit viewing
│   └── derivatives/              # 전처리 결과 (있는 경우)
├── stimuli/
│   ├── visual_features/          # DNN visual features
│   ├── acoustic_features/        # Audio features
│   └── semantic_features/        # Semantic embeddings
└── README
```

---

## 4.2 데이터 상태

| 항목 | Expected | Status |
|------|----------|--------|
| Behavioral Annotation | 1,060h | ⏳ 확인 필요 |
| fMRI Subjects | 20 | ⏳ 확인 필요 |
| Personality Data | Yes | ⏳ 확인 필요 |
| DNN Features | Yes | ⏳ 확인 필요 |

---

## 4.3 저장 용량

| 구분 | 용량 |
|------|------|
| **Total** | ~51 GB |
| **Path** | `/storage/connectome/kimbo/REELMO/` |
| **Status** | ✅ 다운로드 완료 |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 20개 정서 상태 (Affective States)

REELMO는 20개의 정서 상태를 moment-by-moment로 측정합니다.

### 예상 항목 (확인 필요)

| Category | Emotions |
|----------|----------|
| **Positive** | Joy, Amusement, Hope, Pride, Love |
| **Negative** | Sadness, Fear, Anger, Disgust, Shame |
| **Complex** | Surprise, Nostalgia, Suspense, Empathy |
| **Dimensional** | Valence, Arousal, Dominance |

### 과학적 의미

- **High-dimensional Emotion**: 2D (valence-arousal)를 넘어선 다차원 정서 표현
- **Continuous Tracking**: 정서 역학 (dynamics) 연구 가능
- **Inter-individual Variability**: 같은 영화에 대한 다른 반응 패턴

---

## 5.2 DNN-derived Stimulus Features

### 시각적 특징 (Visual Features)

| Feature Type | Description |
|--------------|-------------|
| **Low-level** | Color, luminance, motion energy |
| **Mid-level** | Edges, textures, object parts |
| **High-level** | Object categories, scene types |
| **Semantic** | Action, character, narrative |

### 청각적 특징 (Acoustic Features)

| Feature Type | Description |
|--------------|-------------|
| **Prosodic** | Pitch, intensity, speech rate |
| **Spectral** | Frequency content, timbre |
| **Music** | Tempo, key, instrumentation |
| **Speech** | Voice quality, emotional tone |

### 의미적 특징 (Semantic Features)

| Feature Type | Description |
|--------------|-------------|
| **Language Models** | GPT, BERT embeddings |
| **Scene Understanding** | Place recognition, social context |
| **Narrative** | Story arc, character relationships |

---

## 5.3 영화 메타데이터

### 60개 영화 정보

| 항목 | 값 |
|------|-----|
| **영화 수** | 60개 full-length |
| **총 시간** | (확인 필요, 추정: 100-120시간) |
| **장르** | 다양 (코미디, 드라마, 액션, 공포 등) |
| **Synopses** | 각 영화 줄거리 포함 |
| **Liking Ratings** | 참가자별 호감도 |

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 1,060시간의 Moment-by-Moment 정서 Annotation

### 설명

REELMO는 **BEACON 내 가장 대규모의 정서 annotation**을 보유한 데이터셋입니다.

| 비교 | REELMO | 다른 데이터셋 |
|------|--------|--------------|
| Annotation 시간 | **1,060시간** | 수십 시간 |
| 영화 수 | **60개** | 1-14개 |
| 참가자 수 | **161명** | 20-44명 |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Machine Learning** | 대규모 훈련 데이터 |
| **Generalization** | 다양한 영화로 일반화 평가 |
| **Individual Differences** | 개인차 연구에 충분한 N |

---

## 6.2 DNN-derived Multimodal Features

### 설명

REELMO는 **딥러닝 모델에서 추출한 시청각 특징**을 제공합니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Encoding Models** | DNN features → Brain activity 예측 |
| **Affective Computing** | Features → Emotion 예측 |
| **Cross-modal** | Visual + Audio + Semantic 통합 |

---

## 6.3 성격-공감과 정서 동기화

### 설명

REELMO는 **성격 특성과 공감**이 정서 반응 동기화에 미치는 영향을 연구할 수 있습니다.

### 연구 질문

- 유사한 성격의 사람들이 유사한 정서 반응을 보이는가?
- 공감 능력이 높은 사람들이 더 강한 ISC를 보이는가?

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Personalization** | 개인 특성 기반 모델 개발 |
| **Social Neuroscience** | 공감의 신경 기반 연구 |

---

## 6.4 fMRI Validation: ISC와 Affective Encoding

### 연구 결과 (원 논문)

#### Intersubject Correlation (ISC)

Jojo Rabbit 시청 중 ISC 분석 결과:
- **청각 영역**: 강한 동기화
- **시각 영역**: 강한 동기화
- **Transmodal 영역**: Precuneus, Parietal lobules, mPFC

#### Affective Encoding

정서 관련 뇌 영역에서 유의미한 encoding:
- **vmPFC (Ventromedial PFC)**: R² = 0.093
- **Amygdala**: R² = 0.050
- **sgACC (Subgenual ACC)**: R² = 0.071

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Validation** | Behavioral annotation이 뇌 활동과 연관 확인 |
| **Benchmarking** | 정서 encoding 모델 평가 기준 |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ⚠️, BM-AGE ⚠️ | - |
| **Emotion** | BM-MOVIE-EMOTION | **BM-EMOTION-20 ⭐** |
| **Dimensional** | - | **BM-VALENCE-TS ⭐**, **BM-AROUSAL-TS ⭐** |
| **Personality** | BM-PERSONALITY | - |
| **Empathy** | BM-EMPATHY | - |

---

## 7.2 Core Emotion Tasks

### BM-EMOTION-20: 20-dimensional Emotion Timeseries Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | 20개 정서 상태 연속 시계열 |
| **Input** | TR-level fMRI (Jojo Rabbit) |
| **Metric** | Mean Pearson r across 20 emotions |
| **난이도** | Hard |
| **과학적 가치** | ⭐⭐⭐ (다차원 정서 encoding) |

```python
# Implementation
from beacon.tasks import MultiEmotionTimeseriesTask

task = MultiEmotionTimeseriesTask(
    dataset=REELMODataset(),
    n_emotions=20
)

# TR-level regression
X = fmri_data  # (n_trs, n_voxels)
y = emotion_ratings  # (n_trs, 20)
```

### BM-VALENCE-TS: Valence Timeseries Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Valence 연속 시계열 |
| **Input** | TR-level fMRI |
| **Metric** | Pearson r, R² |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐⭐ (핵심 정서 차원) |

---

## 7.3 Individual Difference Tasks

### BM-PERSONALITY: Personality Trait Prediction from Movie-viewing fMRI

| 항목 | 내용 |
|------|------|
| **Target** | Big Five personality traits |
| **Input** | fMRI temporal mean (Jojo Rabbit) |
| **Metric** | Pearson r (per trait) |
| **난이도** | Hard |
| **과학적 가치** | ⭐⭐ (개인차 연구) |

### BM-EMPATHY: Empathy Score Prediction

| 항목 | 내용 |
|------|------|
| **Target** | Empathy score (cognitive/affective) |
| **Input** | fMRI patterns during social scenes |
| **Metric** | Pearson r |
| **난이도** | Hard |
| **과학적 가치** | ⭐⭐ (사회 신경과학) |

---

## 7.4 DNN-based Encoding Tasks

### BM-DNN-EMOTION-ENCODING: DNN Features → Emotion Prediction

| 항목 | 내용 |
|------|------|
| **Target** | Emotion annotation |
| **Input** | DNN visual/acoustic/semantic features |
| **Metric** | Pearson r, R² |
| **난이도** | Medium |
| **과학적 가치** | Affective computing |

---

## 7.5 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-EMOTION-20** | 핵심 task, 20차원 정서 | Hard |
| 2 | **BM-VALENCE-TS** | 검증된 지표 | Medium |
| 3 | **BM-AROUSAL-TS** | 검증된 지표 | Medium |
| 4 | BM-EMPATHY | 개인차 연구 | Hard |
| 5 | BM-PERSONALITY | 개인차 연구 | Hard |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 설정 (필요 시)

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 (권장) |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **Subjects** | 20 |
| **Status** | 확인 필요 (전처리 포함 여부) |

---

## 8.2 Emotion Annotation 정렬

### 20개 정서 상태 → TR 정렬

```python
def align_emotion_to_tr(emotion_df, n_trs, tr_ms):
    """
    연속 정서 annotation을 fMRI TR에 정렬

    Args:
        emotion_df: (n_timepoints, 20) 정서 annotation
        n_trs: fMRI volume 수
        tr_ms: TR (밀리초)

    Returns:
        emotion_per_tr: (n_trs, 20) TR당 평균 정서 값
    """
    # Resample to TR resolution
    pass
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Emotion Domain 비교

| 항목 | REELMO | Emo-FilM | NNDb |
|------|--------|----------|------|
| **fMRI N** | 20 | 30 | 86 |
| **Behavioral N** | 161 | 44 | - |
| **영화 수** | 60 | 14 | 10 |
| **정서 차원** | 20 | 50 (CPM) | 2 (NIH) |
| **Annotation 시간** | 1,060h | ~10h | - |
| **DNN Features** | ✅ | ❌ | ❌ |
| **Personality** | ✅ | ❌ | ❌ (NIH Toolbox) |

---

## 9.2 BEACON 내 고유 기여

| 측면 | REELMO의 고유 가치 |
|------|-------------------|
| **Annotation Scale** | 1,060시간 (BEACON 최대) |
| **Movie Diversity** | 60개 영화 (BEACON 최다) |
| **DNN Features** | Visual + Acoustic + Semantic (유일) |
| **Personality Link** | 성격-공감-정서 삼각 관계 (유일) |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 0: 데이터 확인

- [ ] `/storage/connectome/kimbo/REELMO/` 구조 확인
- [ ] fMRI 데이터 존재 여부 확인
- [ ] Behavioral annotation 형식 확인
- [ ] DNN features 형식 확인

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/reelmo.py` 생성
- [ ] `REELMODataset` 클래스 구현
- [ ] Registry 등록
- [ ] 메서드 구현:
  - [ ] `load_fmri()` - Jojo Rabbit viewing fMRI
  - [ ] `load_emotion_annotations()` - 20D 정서 annotation
  - [ ] `load_personality()` - 성격 특성
  - [ ] `load_dnn_features()` - Visual/Acoustic/Semantic

## Phase 2: Preprocessing

- [ ] fMRI 전처리 상태 확인
- [ ] 필요 시 fMRIPrep 실행

## Phase 3: Timeseries Tasks

- [ ] **BM-EMOTION-20** 구현
- [ ] **BM-VALENCE-TS** 구현
- [ ] **BM-AROUSAL-TS** 구현

## Phase 4: Validation

- [ ] DATASETS.md 업데이트
- [ ] Baseline 측정
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Sampaolo, E. et al. (2025). Lights, Camera, Emotion: REELMO's 1060 Hours of Affective Reports to Explore Emotions in Naturalistic Contexts. *Scientific Data*. https://doi.org/10.1038/s41597-025-05159-6

## PubMed

- **PubMed**: https://pubmed.ncbi.nlm.nih.gov/40374710/
- **PMC**: https://pmc.ncbi.nlm.nih.gov/articles/PMC12081935/

## 인용 형식

```bibtex
@article{sampaolo2025reelmo,
  title={Lights, Camera, Emotion: REELMO's 1060 Hours of Affective Reports to Explore Emotions in Naturalistic Contexts},
  author={Sampaolo, Erika and others},
  journal={Scientific Data},
  year={2025},
  publisher={Nature Publishing Group},
  doi={10.1038/s41597-025-05159-6}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 REELMO 통합 문서화
> **다음 단계**:
>   1. 로컬 데이터 구조 확인 (`/storage/connectome/kimbo/REELMO/`)
>   2. fMRI 데이터 존재 여부 확인
>   3. Dataset class 구현
>   4. BM-EMOTION-20 task 구현 (핵심)
