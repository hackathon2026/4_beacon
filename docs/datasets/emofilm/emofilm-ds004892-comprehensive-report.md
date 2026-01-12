# Emo-FilM Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds004892 (fMRI), ds004872 (Annotations)
> **DOI**: doi:10.18112/openneuro.ds004892.v1.0.0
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
| **Dataset Name** | Emo-FilM (Emotion research using Films and fMRI) |
| **OpenNeuro ID (fMRI)** | [ds004892](https://openneuro.org/datasets/ds004892) |
| **OpenNeuro ID (Annotations)** | [ds004872](https://openneuro.org/datasets/ds004872) |
| **DOI (fMRI)** | [doi:10.18112/openneuro.ds004892.v1.0.0](https://doi.org/10.18112/openneuro.ds004892.v1.0.0) |
| **DOI (Annotations)** | [doi:10.18112/openneuro.ds004872.v1.0.0](https://doi.org/10.18112/openneuro.ds004872.v1.0.0) |
| **License** | CC0 |
| **N (fMRI Subjects)** | 30 |
| **N (Annotation Raters)** | 44 |
| **Age Range** | 18-34세 (Mean: 25.33 ± 3.53) |
| **Language** | English/French (영화별 상이) |
| **Scanner** | 3T Siemens Magnetom TIM Trio |
| **TR** | 1.3초 |
| **Short Films** | 14개 (총 ~2.5시간) |
| **Annotation Items** | 50개 정서 항목 (감정, 평가, 동기, 표현 등) |
| **Physiological Data** | ✅ 심박수, 호흡, 피부전도도 (EDA) |
| **Resting-state** | ✅ 포함 |
| **Preprocessing** | ✅ 완료 (preprocessing + mriqc + physioqc) |
| **Storage** | `/storage/bigdata/Emo-FilM/` (729G) |
| **BIDS Version** | 1.x |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **OpenNeuro (fMRI)** | https://openneuro.org/datasets/ds004892 |
| **OpenNeuro (Annotations)** | https://openneuro.org/datasets/ds004872 |
| **Local (fMRI)** | `/storage/bigdata/Emo-FilM/brain_data/` ✅ |
| **Local (Annotations)** | `/storage/bigdata/Emo-FilM/annotations/` ✅ |
| **Total Size** | 729G |

### 주요 폴더

| 폴더 | 설명 |
|------|------|
| `brain_data/sub-S01 ~ sub-S30/` | 30명 피험자 fMRI 데이터 (ses-1~4) |
| `brain_data/derivatives/preprocessing/` | fMRIPrep 전처리 결과 ✅ |
| `brain_data/derivatives/mriqc/` | fMRI 품질 관리 ✅ |
| `brain_data/derivatives/physioqc/` | 생리학적 데이터 QC ✅ |
| `annotations/sub-*` | 44명 rater annotation 데이터 |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | Emo-FilM | 다른 데이터셋 |
|------|----------|--------------|
| **Emotion Annotation** | 50개 정서 항목 (Component Process Model) | 1-5개 (valence/arousal 위주) |
| **Inter-rater Agreement** | Mean 0.38 (44 raters) | 제한적 |
| **Physiological Data** | HR, Respiration, EDA | 대부분 없음 |
| **Short Films** | 14개 다양한 영화 | 1-2개 |
| **Theoretical Framework** | Component Process Model (CPM) | 없음/단순 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

Emo-FilM은 **정서 경험의 동적 신경 과정**을 연구하기 위해 설계된 멀티모달 데이터셋입니다.

### Component Process Model (CPM)

Emo-FilM은 Klaus Scherer의 **Component Process Model**에 기반하여 정서를 5개 도메인으로 측정합니다:

1. **Appraisal (평가)**: 사건에 대한 인지적 평가
2. **Motivation (동기)**: 행동 경향성
3. **Motor Expression (운동 표현)**: 얼굴, 목소리, 몸 표현
4. **Physiological Response (생리적 반응)**: 자율신경계 반응
5. **Feeling (느낌)**: 주관적 정서 경험

### 연구 목표

1. **다차원 정서 측정**: 단순 valence-arousal을 넘어선 포괄적 정서 annotation
2. **Naturalistic Stimulation**: 실험적 자극 대신 실제 영화 사용
3. **Multimodal Integration**: fMRI + 생리학적 데이터 + 행동 annotation 통합
4. **Open Science**: 완전 공개 데이터셋

**BEACON 활용 가치**:
- **정서 신경과학**: 정서 처리의 신경 기반 연구
- **Multimodal Fusion**: fMRI + 생리학적 데이터 통합 모델
- **Affective Computing**: 정서 인식 알고리즘 훈련/평가
- **Component-level Prediction**: 정서 구성요소별 예측 task

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Elenor Morgenroth | University of Geneva, EPFL |
| **공동저자** | Stefano Moia | EPFL, University of Maastricht |
| **공동저자** | Laura Vilaclara | University of Geneva |
| **공동저자** | Raphael Fournier | University of Geneva |
| **공동저자** | Michal Muszynski | University of Geneva |
| **공동저자** | Maria Ploumitsakou | University of Geneva |
| **공동저자** | Marina Almató-Bellavista | University of Geneva |
| **교신저자** | Patrik Vuilleumier | University of Geneva |
| **교신저자** | Dimitri Van De Ville | EPFL, University of Geneva |

### 연구 기관

- **University of Geneva**: 스위스 제네바, 정서 신경과학
- **EPFL (Swiss Federal Institute of Technology)**: 스위스 로잔, 신호 처리
- **University of Maastricht**: 네덜란드, 인지 신경과학

### 윤리 승인

| 승인 기관 | 내용 |
|----------|------|
| University of Geneva Ethics Committee | 실험 프로토콜 승인 |
| 모든 참가자 | 서면 동의 |

---

## 2.3 실험 설계

### Two-Part Study Design

Emo-FilM은 두 개의 독립적인 연구로 구성됩니다:

#### Part 1: Annotation Study (44 raters)

```
참가자: 44명 (온라인)
자극: 14개 단편 영화 (총 ~2.5시간)
과제: 50개 정서 항목 실시간 평정
출력: 연속적 시계열 annotation
```

#### Part 2: Neuroimaging Study (30 subjects)

```
참가자: 30명 (in-scanner)
자극: Part 1에서 신뢰할 수 있는 annotation을 가진 14개 영화
데이터:
├─ T1w 구조 영상
├─ Resting-state fMRI
├─ Task fMRI (영화 시청)
└─ 생리학적 기록 (HR, Resp, EDA)
```

### Run 구성

| Run | 내용 | Duration |
|-----|------|----------|
| Resting-state | 눈 뜨고 휴식 | ~5-10분 |
| Movie runs | 14개 단편 영화 | 총 ~2.5시간 |

### 실험 절차

```
1. T1w 구조 영상 촬영
2. Resting-state fMRI
3. 영화 시청 fMRI (14 films)
   └─ 생리학적 기록 동시 수집
4. Post-scan 설문
```

---

## 2.4 자극 정보: 14개 단편 영화

### 영화 선택 기준

1. **다양한 정서 유발**: 기쁨, 슬픔, 공포, 분노, 놀람 등
2. **짧은 길이**: 각 5-15분 (집중력 유지)
3. **높은 inter-rater agreement**: Annotation Study에서 신뢰도 확인
4. **저작권**: 연구 사용 가능한 영화

### 영화 목록

| # | 영화 | 장르 | Duration | 주요 정서 |
|---|------|------|----------|----------|
| 1 | AfterTheRain | 드라마 | ~11min | 감동, 슬픔 |
| 2 | BetweenViewings | 드라마/실험적 | ~11min | 복합 정서 |
| 3 | BigBuckBunny | 애니메이션 | ~10min | 기쁨, 즐거움 |
| 4 | Chatter | 드라마 | ~11min | 긴장, 서스펜스 |
| 5 | FirstBite | 코미디 | ~11min | 기쁨, 즐거움 |
| 6 | LessonLearned | 드라마 | ~11min | 감동, 교훈 |
| 7 | Payload | 액션/스릴러 | ~11min | 긴장, 공포 |
| 8 | Sintel | 판타지/드라마 | ~15min | 감동, 슬픔 |
| 9 | Spaceman | SF/드라마 | ~11min | 복합 정서 |
| 10 | Superhero | 코미디 | ~11min | 기쁨, 즐거움 |
| 11 | TearsOfSteel | SF/액션 | ~12min | 복합 정서 |
| 12 | TheSecretNumber | 드라마/미스터리 | ~11min | 서스펜스, 긴장 |
| 13 | ToClaireFromSonny | 드라마 | ~11min | 감동, 슬픔 |
| 14 | YouAgain | 드라마 | ~11min | 복합 정서 |

**참고**: 영화별 정확한 장르와 주요 정서는 annotation 데이터 분석 후 보완 필요

**총 자극 시간**: ~2.5시간 (150분)

### 정서 유발 특성

14개 영화는 다양한 정서 범주를 커버하도록 선정:
- **긍정 정서**: 기쁨, 즐거움, 감동
- **부정 정서**: 슬픔, 공포, 분노, 혐오
- **혼합/복합 정서**: 서스펜스, 노스탤지어

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | 3T Siemens Magnetom TIM Trio |
| **Coil** | 32-channel head coil |
| **Institution** | University of Geneva / EPFL (Brain and Behaviour Laboratory) |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Multiband EPI (CMRR sequence) |
| **TR** | 1.3초 |
| **TE** | 30ms |
| **Flip Angle** | 64° |
| **Voxel Size** | 2.5 × 2.5 × 2.5 mm³ |
| **Matrix** | 84 × 84 |
| **FoV** | 210 mm |
| **Slices** | 54 axial |
| **Multiband Factor** | 3 |
| **가속** | Multiband (CMRR sequence) |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE |
| **TR/TE** | 1900/2.27 ms |
| **TI** | 900 ms |
| **Flip Angle** | 9° |
| **Voxel Size** | 1 × 1 × 1 mm³ |
| **Slices** | 192 sagittal |
| **GRAPPA** | 2 |
| **Duration** | ~5분 |

### 품질 관리

| 도구 | 버전 | 목적 |
|------|------|------|
| **MRIQC** | v0.16.1 | 구조/기능 영상 QC |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

### Annotation Study (Part 1)

| 항목 | 값 |
|------|-----|
| **N** | 44명 |
| **모집 방식** | 온라인 |
| **과제** | 50개 정서 항목 실시간 평정 |

### Neuroimaging Study (Part 2)

| 항목 | 값 |
|------|-----|
| **최종 N** | 30명 |
| **성별** | Female: 18명 (60%), Male: 12명 (40%) |
| **연령** | Mean: 25.33세 ± 3.53 (Range: 18-34세) |
| **언어** | English/French (영화별 상이) |
| **손잡이** | 모두 오른손잡이 (Edinburgh Inventory) |

---

## 3.2 성별 분포 분석

### 성별 분포

| Sex | N | % |
|-----|---|--|
| **Female** | 18 | 60.0% |
| **Male** | 12 | 40.0% |
| **Total** | 30 | 100% |

**특징**:
- **Female 우세**: Female 60%, Male 40% (약간 불균형)
- **Class imbalance**: Sex classification task 시 주의 필요

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | ⚠️ Female 60% / Male 40% (약간 불균형) |
| N | ⚠️ N=30 (경계선) |
| **최종 평가** | 가능하나 class imbalance 고려 필요 |

---

## 3.3 연령 분포 분석

### 연령 분포

| 통계량 | 값 |
|--------|-----|
| **Mean ± SD** | 25.33 ± 3.53세 |
| **Range** | 18-34세 |
| **Min** | 18세 |
| **Max** | 34세 |
| **Median** | 25세 (추정) |

**특징**:
- **젊은 성인 집단**: 대부분 20대 (18-34세)
- **범위**: 16세 범위 (상대적으로 좁음)
- **분포**: 정규분포에 가까울 것으로 추정

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | ⚠️ 18-34세 (16세 범위, 상대적으로 좁음) |
| N | ⚠️ N=30 (경계선) |
| **최종 평가** | 가능하나 범위가 좁아 성능 제한적일 수 있음 |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

### ds004892 (fMRI)

```
ds004892/
├── sub-01/ ~ sub-30/
│   ├── anat/
│   │   └── sub-*_T1w.nii.gz
│   ├── func/
│   │   ├── sub-*_task-rest_bold.nii.gz
│   │   └── sub-*_task-movie*_bold.nii.gz
│   └── physio/
│       └── sub-*_task-*_physio.tsv.gz
├── derivatives/ (있는 경우)
├── participants.tsv
└── dataset_description.json
```

### ds004872 (Annotations)

```
ds004872/
├── annotations/
│   ├── emotion_ratings_*.tsv
│   └── consensus_ratings_*.tsv
├── stimuli/
│   └── movie_metadata.json
└── README
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Status |
|------|----------|--------|
| fMRI Subjects | 30 | ✅ 다운로드 완료 (sub-S01 ~ sub-S30) |
| Annotation Raters | 44 | ✅ 다운로드 완료 (44 raters) |
| T1w per subject | 1 | ✅ 완료 |
| Rest runs per subject | 1 | ✅ 완료 |
| Movie runs per subject | ~14 | ✅ 완료 (4 sessions) |
| Physio per subject | Yes | ✅ 완료 |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Preprocessing** | `/storage/bigdata/Emo-FilM/brain_data/derivatives/preprocessing/` | ✅ 완료 |
| **MRIQC** | `/storage/bigdata/Emo-FilM/brain_data/derivatives/mriqc/` | ✅ 완료 |
| **PhysioQC** | `/storage/bigdata/Emo-FilM/brain_data/derivatives/physioqc/` | ✅ 완료 |
| **Subjects** | 30/30 | ✅ |

---

## 4.4 Annotation 파일 상태

### 50개 정서 항목 (Component Process Model)

| Domain | Items | Description |
|--------|-------|-------------|
| **Discrete Emotions** | ~10 | 기쁨, 슬픔, 공포, 분노, 놀람, 혐오 등 |
| **Appraisal** | ~10 | 새로움, 목표 관련성, 대처 가능성 등 |
| **Motivation** | ~10 | 접근, 회피, 몰입 등 |
| **Motor Expression** | ~10 | 얼굴, 목소리, 자세 등 |
| **Physiological Response** | ~5 | 심박, 땀, 호흡 등 (주관적 인식) |
| **Feeling** | ~5 | 긍정/부정 느낌, 각성 등 |

### Inter-rater Agreement

- **Mean agreement**: 0.38 (중간 수준)
- **44 raters**의 평가를 집계하여 consensus rating 생성

---

## 4.5 생리학적 데이터 상태

| 데이터 | Format | Sampling Rate | Status |
|--------|--------|---------------|--------|
| **Heart Rate (HR)** | BIDS physio | 1000 Hz (BIOPAC TSD200_MRI) | ✅ 완료 |
| **Respiration** | BIDS physio | 1000 Hz (BIOPAC TSD221-MRI) | ✅ 완료 |
| **EDA (Skin Conductance)** | BIDS physio | 1000 Hz (Cleartrace electrodes) | ✅ 완료 |

**전처리**:
- phys2bids: BIDS 변환
- peakdet: 피크 검출 (40Hz downsampling)
- phys2denoise: HBI, RV regressors 생성

---

## 4.6 저장 용량 요약 (추정)

| 구분 | 용량 |
|------|------|
| Raw fMRI (ds004892) | ~50-100 GB (추정) |
| Annotations (ds004872) | ~1 GB (추정) |
| fMRIPrep derivatives (예상) | ~50 GB |
| **Total (예상)** | **~100-150 GB** |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 Discrete Emotions

### 측정 항목

| Emotion | Korean | Description |
|---------|--------|-------------|
| **Joy** | 기쁨 | 즐거움, 행복 |
| **Sadness** | 슬픔 | 우울, 상실감 |
| **Fear** | 공포 | 두려움, 불안 |
| **Anger** | 분노 | 화남, 짜증 |
| **Surprise** | 놀람 | 예상치 못한 반응 |
| **Disgust** | 혐오 | 역겨움, 불쾌 |
| **Contempt** | 경멸 | 무시, 비웃음 |

### 과학적 의미

- **Basic Emotions Theory** (Ekman)와 연결
- 얼굴 표정, 자율신경 반응과 연관
- 범문화적 보편성 vs 문화 특수성 연구

### BEACON Task 변환

```python
# BM-DISCRETE-EMOTION: 6-way 정서 분류
from beacon.tasks import DiscreteEmotionTask

task = DiscreteEmotionTask(
    dataset=EmoFilMDataset(),
    target_emotions=['joy', 'sadness', 'fear', 'anger', 'surprise', 'disgust']
)

# TR-level fMRI → 6-way emotion classification
```

---

## 5.2 Appraisal Components

### 측정 항목

| Component | Korean | Description |
|-----------|--------|-------------|
| **Novelty** | 새로움 | 예상치 못함 정도 |
| **Pleasantness** | 쾌감 | 긍정/부정 평가 |
| **Goal Relevance** | 목표 관련성 | 개인 목표와의 연관 |
| **Coping Potential** | 대처 가능성 | 상황 통제 가능성 |
| **Norm Compatibility** | 규범 적합성 | 사회적 규범 일치 |

### 과학적 의미

- **Appraisal Theory** (Scherer, Lazarus)의 핵심 구성요소
- 정서 분화의 인지적 기반 설명
- 전전두엽 피질 (PFC)의 정서 조절 역할

### BEACON Task 변환

```python
# BM-APPRAISAL-NOVELTY: 새로움 평가 예측
from beacon.tasks import AppraisalRegressionTask

task = AppraisalRegressionTask(
    dataset=EmoFilMDataset(),
    target_component='novelty'  # 또는 'pleasantness', 'goal_relevance' 등
)
```

---

## 5.3 Physiological Response (주관적 인식)

### 측정 항목

| Component | Korean | Description |
|-----------|--------|-------------|
| **Heart pounding** | 심장 두근거림 | 심박 증가 인식 |
| **Sweating** | 땀 | 피부전도 증가 인식 |
| **Breathing change** | 호흡 변화 | 호흡 깊이/속도 변화 인식 |
| **Muscle tension** | 근육 긴장 | 신체 긴장 인식 |

### Objective vs Subjective

| 데이터 유형 | 측정 |
|------------|------|
| **주관적 (Annotation)** | 참가자가 인식하는 생리 반응 |
| **객관적 (Physio data)** | 실제 측정된 HR, Resp, EDA |

### BEACON Task 변환

```python
# BM-PHYSIO-SUBJECTIVE: 주관적 생리 반응 예측
# BM-PHYSIO-OBJECTIVE: 객관적 생리 신호 예측

# 둘의 불일치 연구 가능 (Interoception)
```

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 Component Process Model 기반 50개 정서 항목

### 설명

Emo-FilM은 **BEACON 내 유일하게 Component Process Model (CPM)**을 적용한 데이터셋입니다.

기존 데이터셋의 정서 annotation:
- Valence (긍정/부정) + Arousal (각성) = 2차원
- 또는 단일 discrete emotion

Emo-FilM의 정서 annotation:
- **50개 항목** across 5 domains
- **다차원** 정서 표현
- **이론 기반** 체계적 측정

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Fine-grained Prediction** | 단순 valence/arousal을 넘어선 세밀한 정서 예측 |
| **Component Decomposition** | 정서의 구성요소별 신경 기반 연구 |
| **Theoretical Integration** | 정서 이론과 신경과학의 연결 |

---

## 6.2 생리학적 데이터 포함 (HR, Respiration, EDA)

### 설명

Emo-FilM은 **fMRI + 생리학적 데이터**를 동시에 수집한 데이터셋입니다.

| 생리 신호 | 관련 정서 | 뇌 영역 |
|----------|----------|---------|
| **Heart Rate (HR)** | Arousal, Fear, Anger | Insula, Amygdala, ACC |
| **Respiration** | Anxiety, Relaxation | Insula, Brainstem |
| **EDA (Skin Conductance)** | Arousal, Surprise | Amygdala, vmPFC |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Multimodal Fusion** | fMRI + Physio 통합 모델 개발 |
| **Interoception** | 내부 신체 신호 인식 연구 |
| **Emotion Regulation** | 자율신경 조절과 정서 조절의 관계 |

---

## 6.3 44명 Rater의 합의 기반 Annotation

### 설명

Emo-FilM의 annotation은 **44명의 독립적인 평정자**가 같은 영화를 보고 평정한 결과입니다.

### Inter-rater Agreement

- **Mean agreement**: 0.38 (중간 수준)
- **Consensus rating**: 44명 평정의 평균/중앙값

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Reliability** | 개인 편향 제거, 신뢰할 수 있는 ground truth |
| **Inter-individual Variability** | 정서 인식의 개인차 연구 가능 |
| **Noise Ceiling** | 예측 가능한 최대 성능 추정 |

---

## 6.4 14개 다양한 단편 영화

### 설명

Emo-FilM은 **14개 다양한 단편 영화**를 자극으로 사용합니다.

| 특성 | 값 |
|------|-----|
| 영화 수 | 14개 |
| 총 시간 | ~2.5시간 |
| 장르 | 다양 (코미디, 드라마, 공포 등) |
| 정서 범위 | 광범위 (기쁨~공포) |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Stimulus Diversity** | 다양한 정서 유발 상황 |
| **Generalization** | 자극 일반화 평가 |
| **Ecological Validity** | 실제 영화 시청 경험 반영 |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ⚠️, BM-AGE ⚠️ | - |
| **Discrete Emotion** | BM-EMOTION-SCENE | **BM-DISCRETE-EMOTION ⭐** |
| **Dimensional Emotion** | BM-VALENCE, BM-AROUSAL | **BM-VALENCE-TS ⭐**, **BM-AROUSAL-TS ⭐** |
| **Appraisal** | - | **BM-APPRAISAL-* ⭐** |
| **Physiological** | - | **BM-PHYSIO-HR ⭐**, BM-PHYSIO-EDA |

---

## 7.2 Discrete Emotion Tasks

### BM-DISCRETE-EMOTION: 6-way Discrete Emotion Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | 6 discrete emotions (joy, sadness, fear, anger, surprise, disgust) |
| **Input** | TR-level fMRI patterns |
| **Metric** | Balanced Accuracy, Macro F1 |
| **난이도** | Medium-Hard |
| **과학적 가치** | ⭐⭐⭐ (Basic emotion 신경 기반) |

```python
# Implementation
from beacon.tasks import DiscreteEmotionTask

task = DiscreteEmotionTask(
    dataset=EmoFilMDataset(),
    emotions=['joy', 'sadness', 'fear', 'anger', 'surprise', 'disgust']
)

# TR-level classification
X = fmri_data  # (n_trs, n_voxels)
y = emotion_labels  # (n_trs,) - 6 classes
```

---

## 7.3 Dimensional Emotion Tasks

### BM-VALENCE-TS: Valence Timeseries Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Valence (긍정-부정) 연속 시계열 |
| **Input** | TR-level fMRI |
| **Metric** | Pearson r, R², MSE |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐⭐ (핵심 정서 차원) |

### BM-AROUSAL-TS: Arousal Timeseries Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Arousal (각성 수준) 연속 시계열 |
| **Input** | TR-level fMRI |
| **Metric** | Pearson r, R², MSE |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐⭐ (핵심 정서 차원) |

---

## 7.4 Appraisal Tasks

### BM-APPRAISAL-NOVELTY: Novelty Appraisal Prediction

| 항목 | 내용 |
|------|------|
| **Target** | Novelty (새로움) 평가 시계열 |
| **Input** | TR-level fMRI |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium-Hard |
| **과학적 가치** | 인지-정서 인터페이스 연구 |

---

## 7.5 Physiological Tasks

### BM-PHYSIO-HR: Heart Rate Prediction from fMRI ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Heart Rate (객관적 측정) |
| **Input** | TR-level fMRI |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐ (Brain-Body interface) |

### BM-PHYSIO-EDA: Skin Conductance Prediction from fMRI

| 항목 | 내용 |
|------|------|
| **Target** | EDA (객관적 측정) |
| **Input** | TR-level fMRI |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium-Hard |
| **과학적 가치** | Arousal 관련 자율신경 활동 |

---

## 7.6 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-VALENCE-TS** | 핵심 정서 차원, 검증된 신경 상관 | Medium |
| 2 | **BM-AROUSAL-TS** | 핵심 정서 차원 | Medium |
| 3 | **BM-DISCRETE-EMOTION** | 6-way classification, 이론적 중요성 | Medium-Hard |
| 4 | **BM-PHYSIO-HR** | Multimodal, Brain-Body interface | Medium |
| 5 | BM-APPRAISAL-NOVELTY | CPM 기반, 인지-정서 연결 | Medium-Hard |
| 6 | BM-PHYSIO-EDA | Arousal 연관 | Medium-Hard |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 전처리 현황 (✅ 완료)

| 항목 | 값 |
|------|-----|
| **Pipeline** | 이미 전처리 완료 (원 연구팀 제공) |
| **위치** | `/storage/bigdata/Emo-FilM/brain_data/derivatives/` |
| **Preprocessing** | `preprocessing/` - fMRI 전처리 완료 |
| **MRIQC** | `mriqc/` - 품질 관리 완료 |
| **PhysioQC** | `physioqc/` - 생리학적 데이터 QC 완료 |
| **Subjects** | 30/30 완료 |

### 전처리 상세

| 폴더 | 내용 | Status |
|------|------|--------|
| `preprocessing/sub-S01 ~ sub-S30/` | 각 피험자 전처리 결과 | ✅ |
| `mriqc/sub-S01 ~ sub-S30/` | 각 피험자 QC 보고서 | ✅ |
| `physioqc/sub-S01 ~ sub-S30/` | 각 피험자 생리학적 QC | ✅ |

---

## 8.2 생리학적 데이터 전처리

### Physiological Signal Processing

```python
def process_physio(physio_file, tr_ms):
    """
    생리학적 신호 전처리 및 TR 정렬

    Args:
        physio_file: BIDS physio.tsv.gz 파일
        tr_ms: fMRI TR (밀리초)

    Returns:
        hr_per_tr: TR당 평균 심박수
        resp_per_tr: TR당 평균 호흡률
        eda_per_tr: TR당 평균 피부전도도
    """
    # 1. Load physio data
    physio = load_physio(physio_file)

    # 2. Bandpass filtering
    hr = bandpass_filter(physio['cardiac'], [0.5, 3.0])  # 30-180 BPM
    resp = bandpass_filter(physio['respiratory'], [0.1, 0.5])  # 6-30 BPM
    eda = lowpass_filter(physio['eda'], 5)  # Slow changes

    # 3. Feature extraction
    hr_rate = extract_heart_rate(hr, sampling_rate)
    resp_rate = extract_resp_rate(resp, sampling_rate)
    eda_level = extract_eda_level(eda, sampling_rate)

    # 4. Downsample to TR
    hr_per_tr = downsample_to_tr(hr_rate, tr_ms)
    resp_per_tr = downsample_to_tr(resp_rate, tr_ms)
    eda_per_tr = downsample_to_tr(eda_level, tr_ms)

    return hr_per_tr, resp_per_tr, eda_per_tr
```

---

## 8.3 Emotion Annotation 정렬

### Consensus Rating to TR

```python
def align_emotion_to_tr(emotion_df, n_trs, tr_ms, emotion_sampling_rate):
    """
    연속 정서 annotation을 fMRI TR에 정렬

    Args:
        emotion_df: 정서 annotation DataFrame
        n_trs: fMRI volume 수
        tr_ms: TR (밀리초)
        emotion_sampling_rate: Annotation sampling rate (Hz)

    Returns:
        emotion_per_tr: (n_trs, n_emotions) TR당 평균 정서 값
    """
    # 1. Resample to TR
    samples_per_tr = int((tr_ms / 1000) * emotion_sampling_rate)

    emotion_per_tr = []
    for tr_idx in range(n_trs):
        start_sample = tr_idx * samples_per_tr
        end_sample = (tr_idx + 1) * samples_per_tr

        tr_emotions = emotion_df.iloc[start_sample:end_sample].mean()
        emotion_per_tr.append(tr_emotions)

    return np.array(emotion_per_tr)
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Emotion Domain 비교

| 항목 | Emo-FilM | Stanford Emotional | ParanoiaStory |
|------|----------|-------------------|---------------|
| **N** | 30 | 100 | 22 |
| **Scanner** | 3T Siemens Magnetom TIM Trio | 3T GE Discovery MR750 | 3T |
| **TR** | 1.3s | 2.0s | 1.0s |
| **Voxel Size** | 2.5 × 2.5 × 2.5 mm³ | 2.9mm isotropic | (확인 필요) |
| **Emotion Annotation** | 50 items (CPM) | Intent/Inference | Paranoia trait |
| **Physiological Data** | ✅ HR, Resp, EDA | ❌ | ❌ |
| **Stimuli** | 14 short films | 24 videos | 1 audio story |
| **Annotation Raters** | 44 | (확인 필요) | - |

---

## 9.2 BEACON 내 고유 기여

| 측면 | Emo-FilM의 고유 가치 |
|------|---------------------|
| **Emotion Dimensions** | 50개 항목 (BEACON 내 최다) |
| **Theoretical Framework** | Component Process Model (유일) |
| **Physiological Data** | HR + Resp + EDA (가장 포괄적) |
| **Inter-rater Agreement** | 44 raters (가장 많음) |
| **Multimodal** | fMRI + Physio + Behavior (가장 통합적) |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 0: 데이터 다운로드 ✅ 완료

- [x] ds004892 (fMRI) 다운로드 → `/storage/bigdata/Emo-FilM/brain_data/`
- [x] ds004872 (Annotations) 다운로드 → `/storage/bigdata/Emo-FilM/annotations/`
- [x] 파일 구조 확인 (30 subjects, 44 raters)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/emofilm.py` 생성
- [ ] `EmoFilMDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("emofilm")`
- [ ] 메서드 구현:
  - [ ] `load_participants()` - 참가자 정보
  - [ ] `load_fmri()` - fMRI 데이터
  - [ ] `load_physio()` - 생리학적 데이터
  - [ ] `load_emotion_annotations()` - 정서 annotation
  - [ ] `get_consensus_ratings()` - 합의 평정

## Phase 2: Preprocessing ✅ 완료

- [x] 촬영 파라미터 확인 (TR 등)
- [x] fMRIPrep 전처리 완료 (`derivatives/preprocessing/`)
- [x] MRIQC 완료 (`derivatives/mriqc/`)
- [x] PhysioQC 완료 (`derivatives/physioqc/`)

## Phase 3: Timeseries Tasks

- [ ] Emotion annotation 정렬 함수
- [ ] Physio signal processing 함수
- [ ] **BM-VALENCE-TS** 구현
- [ ] **BM-AROUSAL-TS** 구현
- [ ] **BM-DISCRETE-EMOTION** 구현
- [ ] **BM-PHYSIO-HR** 구현

## Phase 4: Validation

- [ ] DATASETS.md 업데이트
- [ ] TASKS.md 업데이트
- [ ] Baseline 측정
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Morgenroth, E., Moia, S., Vilaclara, L., Fournier, R., Muszynski, M., Ploumitsakou, M., Almató-Bellavista, M., Vuilleumier, P., & Van De Ville, D. (2025). Emo-FilM: A multimodal dataset for affective neuroscience using naturalistic stimuli. *Scientific Data*. https://doi.org/10.1038/s41597-025-04803-5

## 관련 이론

> Scherer, K. R. (2009). The dynamic architecture of emotion: Evidence for the component process model. *Cognition & Emotion*, 23(7), 1307-1351.

> Scherer, K. R. (2001). Appraisal considered as a process of multilevel sequential checking. In K. R. Scherer, A. Schorr, & T. Johnstone (Eds.), *Appraisal processes in emotion* (pp. 92-120). Oxford University Press.

## OpenNeuro 링크

- **ds004892 (fMRI)**: https://openneuro.org/datasets/ds004892
- **ds004872 (Annotations)**: https://openneuro.org/datasets/ds004872

## GitHub

- **OpenNeuroDatasets/ds004872**: https://github.com/OpenNeuroDatasets/ds004872

## 인용 형식

```bibtex
@article{morgenroth2025emofilm,
  title={Emo-FilM: A multimodal dataset for affective neuroscience using naturalistic stimuli},
  author={Morgenroth, Elenor and Moia, Stefano and Vilaclara, Laura and Fournier, Raphael and Muszynski, Michal and Ploumitsakou, Maria and Almato-Bellavista, Marina and Vuilleumier, Patrik and Van De Ville, Dimitri},
  journal={Scientific Data},
  year={2025},
  publisher={Nature Publishing Group},
  doi={10.1038/s41597-025-04803-5}
}
```

---

> **문서 버전**: v1.1
> **작성일**: 2026-01-11 (updated)
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 Emo-FilM (ds004892/ds004872) 통합 문서화
> **현재 상태**: ✅ 데이터 다운로드 및 전처리 완료
> **저장 위치**: `/storage/bigdata/Emo-FilM/` (729G)
> **다음 단계**:
>   1. ~~데이터 다운로드~~ ✅ 완료
>   2. ~~fMRIPrep 실행~~ ✅ 완료 (preprocessing + mriqc + physioqc)
>   3. `EmoFilMDataset` 클래스 구현
>   4. BM-VALENCE-TS, BM-AROUSAL-TS task 구현 (핵심)
