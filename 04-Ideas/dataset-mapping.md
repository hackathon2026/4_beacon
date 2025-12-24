# BEACON Dataset-Task Mapping

> ICML 2026 (1/28) 목표
> Last Updated: 2025-12-24
> Status: **5-Category** | Narratives 파생 연구 63편 ✅ | 심원목 교수님 데이터 확정 ✅
> 패키지: `beacon`

---

## Target Complexity별 대표 데이터셋 (5-Category)

> **핵심**: 각 데이터셋이 담당하는 Target이 다름 → 상보적 조합

| Target | Output | 대표 데이터셋 | Key Annotation | 비고 |
|--------|--------|--------------|----------------|------|
| **Demographic** | Scalar | All | age, sex | 거의 모든 데이터셋에 있음 |
| **Perceptual** | Timeseries | Narratives, Emo-FilM | acoustic, Wav2Vec | 저수준 자극 특성 |
| **Semantic** | Scalar | Narratives | story ID, comprehension | 언어 처리 |
| **Semantic** | Timeseries | Narratives | GPT-2 surprisal | 파생 연구에서 추가 |
| **Affective** | Scalar | **Horikawa 2020** | 27 emotion categories | 2181 videos, N=5 |
| **Affective** | Timeseries | **Emo-FilM**, **Sherlock** | 50 items (CPM), arousal/valence | 연속 감정 추적 |
| **Narrative** | Event | **Sherlock**, **심원목 교수님** | event boundary, recall | 서사 이해 |

### Output Type × Target Complexity Matrix

```
             Scalar      Timeseries     Event
             ──────      ──────────     ─────
Demographic  ✓ All       -              -
Perceptual   -           ✓ Narratives   -
Semantic     ✓ Narratives ✓ Narratives  -
Affective    ✓ Horikawa  ✓ Emo-FilM     -
                         ✓ Sherlock
Narrative    -           -              ✓ Sherlock
                                        ✓ 심원목
```

---

## 조사된 데이터셋 (30개+)

### Movie/Video 기반

| 데이터셋 | Subjects | Duration | Annotation | Link |
|---------|----------|----------|------------|------|
| **Sherlock** | 16 (fMRI) | 50min | **다양함** (아래 참조) | [ds001132](https://openneuro.org/datasets/ds001132) |
| HCP 7T Movie | 184 | 4 clips | - | [HCP](https://www.humanconnectome.org/) |
| **Emo-FilM** | 30 | 14 films, ~2.5h | **50 emotion items (CPM)**, 1Hz | [ds004892](https://openneuro.org/datasets/ds004892) |
| **Horikawa 2020** | **5** | 2181 videos (5-10s each) | **27 emotion categories**, video-level | [ds002425](https://openneuro.org/datasets/ds002425) |
| Spacetop | ? | ? | ? | 조사 필요 |
| BOLD Moments | ? | ? | ? | 조사 필요 |
| Friday Night Lights | ? | ? | emotion ratings | GitHub |
| Grand Budapest Hotel | ? | ? | ? | 조사 필요 |
| Game of Thrones | ? | ? | ? | 조사 필요 |
| Good Bad Ugly | ? | ? | ? | 조사 필요 |
| FilmFestival | ? | ? | ? | 조사 필요 |
| Pippi | ? | ? | ? | 조사 필요 |

### 심원목 교수님 데이터

| 데이터셋 | Subjects | Duration | Annotation | 비고 |
|---------|----------|----------|------------|------|
| Love Playlist | ? | ? | recall? | 협업 가능? |
| Mr. Bean | ? | ? | recall? | 협업 가능? |
| SitcOm | ? | ? | recall? | 협업 가능? |

> 면담에서 어떤 것 사용할지 결정 필요

### Audio/Narrative 기반

| 데이터셋 | Subjects | Stories | Duration | Annotation | Link |
|---------|----------|---------|----------|------------|------|
| **Narratives** | 345 | 27 | ~4.6h | transcript, acoustic | [OpenNeuro](https://openneuro.org/datasets/ds002345) |
| UT Austin NL fMRI | ? | ? | ? | word embedding | 조사 필요 |
| Forrest Gump Audio | 20 | 1 | 2h | audio description | [OpenNeuro](https://openneuro.org/datasets/ds000113) |
| Le Petit Prince | 112 | 1 | ~2h | surprisal, syntax | [OpenNeuro](https://openneuro.org/datasets/ds003643) |
| ParanoiaStory | ? | ? | ? | ? | 조사 필요 |

### Emotion Annotation 있는 것 (핵심!)

| 데이터셋 | Annotation Type | Quality | 비고 |
|---------|-----------------|---------|------|
| **Emo-FilM** | **50 items (CPM + discrete)**, 1Hz | **높음 (r=0.38)** | 14 films, 30 subjects, TR=1.3s, [[emofilm-paper]] |
| **Horikawa 2020** | **27 emotion categories**, video-level | 높음 (81.9% video ID) | 2181 videos, **5 subjects**, TR=2s, [[horikawa-2020-emotion-video]] |
| **Sherlock** | **다양함** (아래 참조) | **높음** | 16 subjects, [[sherlock-chen-2017]] |
| REELMO | 1060시간 affective reports | 높음 | 규모 큼 |
| HBN (Despicable Me) | 7 emotions, 1.2Hz | 중간 | 62.6% zeros (sparse) |

### ⭐ Sherlock 상세 Annotations (상세 조사 완료)

> 원본: Chen et al. (2017) Nature Neuroscience
> 상세 문서: [[../03-Literature/sherlock-chen-2017]]

| Annotation | 출처 | 참가자 | Temporal Resolution | 데이터 접근 |
|------------|------|--------|---------------------|-------------|
| **Arousal** | Ke et al. (2025) | 120명 (별도) | TR-level (연속) | ✅ [GitHub](https://github.com/jinke828/AffectPrediction) |
| **Valence** | Ke et al. (2025) | 120명 (별도) | TR-level (연속) | ✅ GitHub |
| **Engagement** | Song et al. (2021) | 17명 (별도) | TR-level (연속) | ✅ GitHub |
| **Event Boundary** | Baldassano et al. (2017) | 독립 집단 | ~20 events | ✅ BrainIAK |
| **Scene Emotion** | Chen et al. (2017) | 4명 raters | Scene-level (50점) | ✅ OpenNeuro |
| **1000 Segments** | naturalistic-data.org | - | 세분화된 scene | ✅ GIN repo |
| **Recall Onsets** | Chen et al. (2017) | 16명 fMRI | Scene별 recall 시점 | ✅ naturalistic-data.org |
| **Social Features** | 최근 연구 (2024) | - | Segment-level | ⚠️ 확인 필요 |
| **Perceptual (자동)** | Pliers | - | TR-level | ✅ 자동 생성 가능 |

**핵심 포인트**:
- fMRI 참가자 (16명) ≠ 행동 평정 참가자 (17~120명 별도)
- Group-average annotation을 fMRI 분석에 적용하는 방식
- **가장 annotation이 풍부한 naturalistic fMRI 데이터셋 중 하나!**

**Sherlock에서 가능한 BEACON Tasks**:

| Task | Output Type | Target | Baseline 유무 | 우선순위 |
|------|-------------|--------|--------------|---------|
| Arousal Tracking | Timeseries | Affective | ✅ CPM r≈0.27-0.58 | ⭐ Tier 1 |
| Engagement Prediction | Timeseries | Affective | ✅ CPM | ⭐ Tier 1 |
| Event Boundary Detection | Event | Narrative | ✅ HMM | Tier 2 |
| Scene Classification | Scalar | Narrative | - | Tier 2 |
| Recall Prediction | Timeseries | Memory | - | Tier 3 |
| Social Feature Prediction | Timeseries | Social | - | Tier 3 |

> **Emo-FilM vs Horikawa 2020 상보성**:
> - **Emo-FilM**: Timeseries task (1Hz), 이론 기반 (CPM), N=30, 서사적 맥락
> - **Horikawa**: Scalar task (video-level), 27 categories, 2181 videos, 자극 다양성
> - ⚠️ Horikawa는 **Timeseries task 불가** (비디오별 평균 annotation만 있음)

---

## ICML 추천 조합 (5개)

> **확정**: 심원목 교수님 = 코워커, 반드시 포함

| # | 데이터셋 | Modality | Target | Output | 핵심 Task | 선정 이유 |
|---|---------|----------|--------|--------|-----------|----------|
| 1 | **Narratives** | Audio | Semantic | Scalar + Timeseries | Story ID, Surprisal tracking | Baseline, 60+ 파생 연구 |
| 2 | **Sherlock** | Movie | Affective + Narrative | Timeseries + Event | Arousal tracking, Event boundary | 가장 풍부한 annotations |
| 3 | **Emo-FilM** | Movie | Affective | Timeseries | Emotion tracking (50 items) | 이론 기반 (CPM), N=30 |
| 4 | **Horikawa 2020** | Video | Affective | Scalar | Emotion classification (27 cat) | 자극 다양성 (2181 videos) |
| 5 | **심원목 교수님** | Movie | Narrative | Event / Timeseries | Recall, Narrative comprehension | **코워커**, 한국 데이터 |

### Coverage 분석

| Dataset | Demographic | Perceptual | Semantic | Affective | Narrative |
|---------|-------------|------------|----------|-----------|-----------|
| **Narratives** | ✓ | ✓ | **★** | - | - |
| **Sherlock** | - | - | - | **★** (TS) | **★** (Evt) |
| **Emo-FilM** | ✓ | - | - | **★** (TS) | - |
| **Horikawa** | - | - | - | **★** (Scalar) | - |
| **심원목** | ? | - | - | - | **★** (Evt) |

> TS = Timeseries, Evt = Event, ★ = Primary task

### 별도 섹션: 임상군 (Clinical Utility)

| 데이터셋 | Population | Task | 비고 |
|---------|------------|------|------|
| Feng et al. (2025) | Depression | Naturalistic fMRI | Clinical utility demonstration |

---

## Output Type × Dataset 매핑

| Output Type | 가능한 데이터셋 | 예시 Task | Baseline |
|-------------|----------------|----------|----------|
| **Scalar** | 대부분, **Horikawa 2020** | Age, Sex, Story ID, 27-category emotion classification | Ridge |
| **Timeseries** | Narratives, **Emo-FilM**, Sherlock | Surprisal, Emotion tracking | CPM, Ridge |
| **Event** | Sherlock, **심원목 교수님** | Event boundary, Recall | HMM |

### 핵심 Task × Dataset × Baseline 매핑

| Task | Output | Target | Dataset | Baseline | 기존 성능 |
|------|--------|--------|---------|----------|----------|
| Age/Sex prediction | Scalar | Demographic | All | Ridge | - |
| Story ID | Scalar | Semantic | Narratives | Ridge | - |
| Surprisal tracking | Timeseries | Semantic | Narratives | GPT-2 + Ridge | r≈0.4~0.5 |
| Emotion tracking | Timeseries | Affective | Emo-FilM | CPM-based | r≈0.38 |
| Arousal tracking | Timeseries | Affective | Sherlock | CPM | r≈0.27-0.58 |
| Emotion classification | Scalar | Affective | Horikawa | Ridge | 81.9% video ID |
| Event boundary detection | Event | Narrative | Sherlock | HMM | ~20 events |
| Recall prediction | Event | Narrative | 심원목 교수님 | - | 면담 후 확인 |

> **Affective Tasks 분담**:
> - **Timeseries** (Emotion Tracking): Emo-FilM (Primary), Sherlock (Secondary)
> - **Scalar** (Emotion Classification): Horikawa 2020 (27 categories)

---

## TODO (조사 필요)

- [x] **Emo-FilM 상세 확인** → [[emofilm-paper]] 완료 (30 subjects, TR=1.3s, 14 films, 50 items)
- [x] **Horikawa 2020 상세 확인** → [[horikawa-2020-emotion-video]] 완료 (5 subjects, TR=2s, 2181 videos, 27 categories)
- [x] **Sherlock 상세 확인** → [[sherlock-chen-2017]] 완료 (16 subjects, 9개 annotation types!)
- [x] **Narratives 파생 연구 조사** → [[narratives-derivative-studies]] 완료 (63개 논문, 6개 Available Variables 카테고리)
- [ ] **심원목 교수님 데이터 상세 확인** ← 내일 면담에서! (어떤 데이터셋? annotation?)
- [ ] 각 데이터셋 전처리 상태 확인
- [ ] Sherlock Social Features annotation 접근성 확인

---

## 관련 문서

- [[task-taxonomy]] - 2축 Task 체계
- [[icml-plan]] - ICML 2026 계획
- [[../03-Literature/narratives-paper]] - Narratives 원본 논문 노트
- [[../03-Literature/narratives-derivative-studies]] - **Narratives 파생 연구 63편 (NEW)**
- [[../03-Literature/emofilm-paper]] - **Emo-FilM 논문 노트**
- [[../03-Literature/sherlock-chen-2017]] - **Sherlock 논문 노트 (상세)**
- [[../03-Literature/horikawa-2020-emotion-video]] - **Horikawa 2020 논문 노트**

---

#beacon #dataset #mapping #icml
