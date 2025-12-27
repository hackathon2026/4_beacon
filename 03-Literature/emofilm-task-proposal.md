# Emo-FilM Task Proposal for BEACON

> 작성일: 2025-12-27
> 목적: Emo-FilM 데이터셋의 BEACON 벤치마크 활용 방안 및 한계점 분석

---

## 1. 데이터 구조 요약

| 구분 | 상세 |
|-----|------|
| **OpenNeuro** | ds004892 |
| **fMRI 피험자** | 30명, 4 sessions, 15개 영화 클립 |
| **Annotation 평가자** | 44명 (crowdsourced, fMRI 피험자와 **다른 사람들**) |
| **Annotation 차원** | **55개** (감정, 신체감각, 표정, 사회적 감정 등) |
| **Sampling** | 1Hz (1초마다 0-100 연속 평점) |
| **영화 총 길이** | ~2시간 (클립당 5-12분) |
| **Scanner** | Siemens TrioTim 3T |
| **TR** | 1.3s |
| **Resolution** | 2.5mm isotropic |
| **전처리 상태** | ✅ 완료 (MNI space, confound regression) |

### 55개 Annotation 차원 분류

| 카테고리 | 차원 | 뇌과학적 의미 |
|---------|------|--------------|
| **Basic Emotions** | Anger, Fear, Happiness, Sad, Disgust, Surprise | Amygdala, Insula, mPFC |
| **Valence/Arousal** | Pleasant, Calm, AtEase, Anxiety, Alert, Urgency | Limbic system, LC-NE |
| **Interoception** | **Stomach, Throat, Breathing, Heartrate, Muscle, Warm** | **Anterior Insula** (핵심!) |
| **Facial Expression** | Frown, Smile, Eyebrows, EyesOpen, Jaw, Lips, Tears | Mirror neuron, STS |
| **Social/Moral** | Care, Love, Guilt, Pride, Support, SocialNorms | TPJ, dmPFC, precuneus |
| **Action Tendency** | Move, Stop, Undo, Tackle, Oppose | Premotor, SMA |

---

## 2. 제안 Task: BEACON 2-Axis 체계 연계

### Task 1: **Interoceptive Prediction** (핵심 추천)

```
Output Type: Timeseries
Target Complexity: Affective (Interoception)
```

| 항목 | 설명 |
|-----|------|
| **Target** | Stomach, Throat, Breathing, Heartrate (44명 평균) |
| **Input** | fMRI 30명의 MNI-normalized BOLD |
| **뇌과학적 의의** | Anterior Insula는 "interoceptive cortex"로 신체 상태를 의식화. BFM이 이 영역의 temporal dynamics를 포착하는지 평가 |
| **왜 중요한가** | 1) **Embodied Cognition** 관점: 감정은 신체에서 시작. 2) **Clinical relevance**: 불안장애, 공황장애는 interoceptive 과민. 3) **기존 BFM 벤치마크에 없는 완전히 새로운 task** |
| **Metric** | Correlation, non_zero_mse (sparse signal) |

**가설**: "영화 시청 중 뇌 활동이 집단적 신체 감각 반응을 예측할 수 있는가?"

---

### Task 2: **Emotion Dynamics Prediction**

```
Output Type: Timeseries
Target Complexity: Affective
```

| 항목 | 설명 |
|-----|------|
| **Target** | Anxiety, Calm, Surprise, Sadness (6개 기본 감정, 44명 평균) |
| **Input** | fMRI BOLD timeseries |
| **뇌과학적 의의** | Affective processing의 temporal unfolding. Narratives의 prosody보다 **고차원 감정**에 초점 |
| **차별점** | Narratives = perceptual (prosody), Emo-FilM = **affective** (felt emotion) |
| **Metric** | Correlation per emotion, Multi-output R² |

---

### Task 3: **Surprise Peak Detection** (Event-level)

```
Output Type: Event
Target Complexity: Affective
```

| 항목 | 설명 |
|-----|------|
| **Target** | Surprise annotation에서 급격한 증가 시점 (derivative > threshold) |
| **Input** | fMRI BOLD |
| **뇌과학적 의의** | Prediction error, Narrative event boundaries와 연결. Hasson의 "event segmentation" 연구와 호환 |
| **Metric** | peak_f1 (temporal tolerance 허용) |

---

### Task 4: **Social Emotion Tracking**

```
Output Type: Timeseries
Target Complexity: Social-Affective (새 카테고리 제안)
```

| 항목 | 설명 |
|-----|------|
| **Target** | Care, Love, Guilt, Pride, Support (44명 평균) |
| **Input** | fMRI BOLD |
| **뇌과학적 의의** | **Theory of Mind (ToM)** 영역 (TPJ, dmPFC, precuneus). 영화 캐릭터에 대한 공감, 도덕 판단 |
| **혁신성** | 기존 BFM은 ToM 영역 거의 평가 안 함. 이건 진정한 "social brain" 테스트 |

---

### Task 5: **Facial Mimicry Prediction**

```
Output Type: Timeseries
Target Complexity: Perceptual-Motor
```

| 항목 | 설명 |
|-----|------|
| **Target** | Smile, Frown, Eyebrows, Tears (표정 annotation) |
| **Input** | fMRI BOLD |
| **뇌과학적 의의** | **Mirror Neuron System**, STS (Superior Temporal Sulcus). 관찰된 표정 → 자기 표정 모방 |
| **Metric** | Correlation |

---

### Task 6: **Individual Trait Prediction** (Scalar)

```
Output Type: Scalar
Target Complexity: Demographic/Clinical
```

| 항목 | 설명 |
|-----|------|
| **Target** | DASS (Depression, Anxiety, Stress), BIG5 (성격), ERQ (감정조절) |
| **Input** | 영화 시청 중 전체 fMRI 평균/분산 features |
| **뇌과학적 의의** | **Trait vs State** 분리. 영화라는 통제된 자극에서 개인 특질 추론 |
| **Clinical Relevance** | 우울증, 불안장애 바이오마커 개발 |

---

### Task 7: **Engagement/Immersion Prediction** (Scalar)

```
Output Type: Scalar
Target Complexity: Perceptual-Metacognitive
```

| 항목 | 설명 |
|-----|------|
| **Target** | participants.tsv의 Absorbed, Enjoyed, Interested 점수 (영화별) |
| **Input** | 해당 영화 시청 중 fMRI |
| **뇌과학적 의의** | **Narrative Transportation**, Flow state. DMN-TPN 균형 |
| **실용성** | 콘텐츠 추천, 광고 효과 측정 |

---

## 3. BEACON 2-Axis 확장 제안

Emo-FilM은 기존 taxonomy에 없는 차원을 추가할 기회:

```
기존:
Output Type: Scalar → Timeseries → Event
Target: Demographic → Perceptual → Semantic → Affective → Narrative

확장 제안:
Target: Demographic → Perceptual → Semantic → Affective → Social-Affective → Interoceptive → Narrative
                                                    ↑            ↑
                                               (Care, Love)  (Stomach, Throat)
```

---

## 4. Emo-FilM의 전략적 가치

| Narratives vs Emo-FilM | Narratives | Emo-FilM |
|------------------------|-----------|----------|
| **Modality** | Audio (speech) | Video (movie) |
| **Primary Target** | Perceptual (prosody) | **Affective** (emotion) |
| **Annotation Depth** | 단일 차원 | **55개 차원** |
| **Interoception** | 없음 | **있음** (핵심 차별점) |
| **Social Emotion** | 제한적 | **풍부** |
| **Clinical Variables** | 없음 | **DASS, BIG5, ERQ** |

---

## 5. 추천 우선순위

1. **Task 1: Interoceptive Prediction** - 완전히 새로운 task, 논문 임팩트 높음
2. **Task 2: Emotion Dynamics** - 가장 직관적, 비교 용이
3. **Task 4: Social Emotion** - ToM 영역 평가는 BFM에서 최초

이 3개를 ICML 논문에 포함하면 **Narratives (Perceptual) + Emo-FilM (Affective + Interoceptive + Social)** 조합으로 포괄적 벤치마크 완성 가능.

---

## 6. 한계점 및 주의사항 (Critical Limitations)

### 6.1 Sample Size 한계

| 문제 | 영향 | 완화 방안 |
|-----|------|----------|
| **fMRI N=30** | 개인차 분석에 underpowered. Task 6 (Trait prediction)은 통계적 검정력 부족 | Cross-validation으로 효과 크기 추정, 해석에 주의 |
| **Annotation N=44** | 일부 차원은 평가자 수가 더 적을 수 있음 | Aggregation 전 각 차원의 실제 N 확인 필요 |

### 6.2 Annotation-fMRI 분리 문제 (핵심 한계)

```
⚠️ Critical Issue:
Annotator ≠ fMRI 피험자

이 디자인은 "집단 평균 감정 반응"을 예측하는 것이지,
"이 피험자가 실제로 느낀 감정"을 예측하는 것이 아님.
```

| 의미 | 영향 |
|-----|------|
| **해석의 제한** | "뇌가 개인의 감정을 encode한다"고 주장 불가. "뇌가 집단적으로 공유되는 감정 반응을 encode한다"만 가능 |
| **개인차 연구 불가** | fMRI 피험자 A가 특정 장면에서 다르게 반응해도, annotation은 같음 |
| **ISC와의 관계** | 사실상 annotation은 "stimulus feature"에 가까움. 뇌-감정 mapping이 아니라 뇌-자극특성 mapping |

**대안**: 이 한계를 인정하고, "normative emotion response"를 예측한다고 프레이밍. ISC 분석과 결합하여 해석.

### 6.3 Annotation의 Retrospective 특성

| 문제 | 설명 |
|-----|------|
| **Memory bias** | Crowdsourced 평가자가 영화를 처음 볼 때 평가했는지, 이미 본 영화를 다시 보며 평가했는지 불명확 |
| **Reconstructive emotion** | 실시간 느낌 vs "그때 이런 감정이었을 것이다"는 추론의 차이 |
| **특히 Interoception** | "Stomach discomfort"를 보고할 때, 실제로 그 순간 느꼈는지 vs 그런 장면이니 그랬을 것이라고 추론한 것인지 구분 불가 |

### 6.4 Annotation 구조의 비균일성

```
⚠️ 각 평가자가 다른 차원을 평가함

예:
- sub-area: Anxiety, Calm, Frown, Stomach, Surprise, Throat
- sub-army: Attention, Good, Lips, Move, Movement, PleasantOther
- sub-bath: Bad, Satisfaction, Support
```

| 영향 | 완화 |
|-----|------|
| 차원별 평가자 수 불균일 | 각 차원의 실제 N 확인 후 진행 |
| 평가자 간 비교 불가 | 동일 차원을 평가한 사람들끼리만 inter-rater reliability 계산 가능 |
| Aggregation 복잡성 | 단순 평균이 아닌 mixed-effects model 고려 |

### 6.5 전처리 파이프라인 불일치

| 항목 | Emo-FilM | Narratives (ds002345) | BEACON 표준 |
|-----|----------|----------------------|-------------|
| **Pipeline** | Custom (FAST + confound regression) | fMRIPrep 20.0.5 | fMRIPrep 권장 |
| **Output space** | MNI (custom) | MNI152NLin2009cAsym | MNI152NLin2009cAsym |
| **Confounds** | WM, CSF, 6 motion | Extensive (36+ regressors) | Configurable |

**문제**: Cross-dataset 비교 시 전처리 차이가 결과에 영향. Emo-FilM의 custom pipeline은 상세 문서화 부족.

**완화**: 원본 데이터로 fMRIPrep 재전처리 고려 (시간/자원 소모 큼)

### 6.6 Temporal Alignment 문제

| 항목 | 값 |
|-----|---|
| Annotation sampling | 1 Hz (1초) |
| fMRI TR | 1.3초 |
| HRF delay | ~4-6초 |

**필요 작업**:
1. Annotation을 TR에 맞게 resampling
2. HRF convolution 또는 lag 적용
3. 시작점 정확히 맞추기 (영화 시작 = fMRI 어느 volume?)

### 6.7 자극의 복잡성과 해석 모호성

```
영화 = Audio + Visual + Narrative + Social + Music + ...

감정 반응의 원인을 분리하기 어려움:
- 슬픈 음악 때문인가?
- 캐릭터 표정 때문인가?
- 스토리 전개 때문인가?
```

**한계**: "뇌의 어떤 영역이 어떤 감정을 처리한다"는 fine-grained 해석 어려움.

**완화**: BEACON 목적은 "BFM이 temporal dynamics를 얼마나 잘 포착하는가"이므로, mechanistic 해석보다 predictive performance에 초점.

### 6.8 문화적 일반화 한계

| 항목 | 내용 |
|-----|------|
| **수집 장소** | 스위스 제네바 |
| **피험자** | 유럽인 중심 |
| **영화** | 서양 단편영화 (Big Buck Bunny, Sintel 등) |

**문제**: 감정 표현과 인식의 문화적 차이. 한국인 피험자에게 같은 영화가 다른 감정 반응 유발 가능.

### 6.9 영화별 데이터 불균형

| Session | 영화 수 | 특성 |
|---------|--------|------|
| ses-1 | 4 (+ Rest) | BigBuckBunny (코미디), FirstBite, YouAgain |
| ses-2 | 4 | AfterTheRain, LessonLearned, Payload, TheSecretNumber |
| ses-3 | 4 | BetweenViewings, Chatter, Spaceman, ToClaireFromSonny |
| ses-4 | 3 | Sintel (SF/판타지), Superhero, TearsOfSteel |

**문제**: 장르별 감정 분포 다름. 모든 감정 차원이 모든 영화에서 충분히 evoke되지 않음.

### 6.10 Sparsity 문제

```python
# 예: Stomach annotation
# 대부분의 시간: 50 (neutral)
# 특정 순간만: 0 또는 100

→ Zero-inflated distribution
→ 일반 MSE로는 성능 평가 부적절
```

**완화**: `non_zero_mse`, `peak_f1` 등 sparsity-aware metric 사용 (BEACON에 이미 구현됨)

---

## 7. 종합 권장사항

### 사용 권장 Task

| Task | 권장도 | 이유 |
|------|-------|------|
| Emotion Dynamics (Task 2) | ✅ 강력 권장 | 가장 직관적, 비교 용이, 선행연구 많음 |
| Interoception (Task 1) | ✅ 권장 (주의 필요) | 혁신적이나 annotation validity 주의 |
| Social Emotion (Task 4) | ⚠️ 조건부 권장 | 평가자 수 확인 후 진행 |

### 사용 주의 Task

| Task | 권장도 | 이유 |
|------|-------|------|
| Trait Prediction (Task 6) | ⚠️ 탐색적으로만 | N=30으로 underpowered |
| Engagement (Task 7) | ⚠️ 보조적 사용 | 자기보고 1회, 신뢰도 낮음 |

### 논문 작성 시 필수 언급사항

1. "Annotation은 별도의 crowdsourced 평가자로부터 수집되어, 본 연구는 normative emotion response를 예측함"
2. "전처리 파이프라인이 다른 데이터셋과 상이하여 직접 비교 시 주의 필요"
3. "Interoception annotation의 ecological validity는 추가 검증 필요"

---

## 8. 다음 단계

1. [ ] 각 annotation 차원별 실제 평가자 수 확인
2. [ ] Inter-rater reliability 계산 (같은 차원 평가자들 간)
3. [ ] Temporal alignment 구현 (annotation → fMRI TR)
4. [ ] 전처리 상세 확인 (원 논문 참조)
5. [ ] Pilot 실험: 1개 영화, 1개 감정으로 baseline 확립

---

## References

- Morgenroth, E., et al. (in prep). Emo-FilM: A multimodal neuroimaging dataset for studying emotion processes during film watching.
- OpenNeuro: https://openneuro.org/datasets/ds004892
