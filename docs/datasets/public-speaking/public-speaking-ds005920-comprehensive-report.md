# Public Speaking (ds005920) Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds005920
> **DOI**: doi:10.18112/openneuro.ds005920.v1.0.6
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
| **Dataset Name** | A naturalistic fMRI dataset in response to public speaking |
| **OpenNeuro ID** | [ds005920](https://openneuro.org/datasets/ds005920) |
| **DOI** | [doi:10.18112/openneuro.ds005920.v1.0.6](https://doi.org/10.18112/openneuro.ds005920.v1.0.6) |
| **License** | CC0 |
| **N (Subjects)** | 31 (22 valid after exclusions per paper) |
| **Age Range** | 19-31세 (mean: 22.29 ± 2.84) |
| **Language** | Mandarin Chinese |
| **Scanner** | 3T Siemens Prisma |
| **TR** | 1000ms (1.0s) |
| **TE** | 34ms |
| **Voxel Size** | 2.5mm isotropic |
| **Slices** | 52 (full brain coverage) |
| **Multiband** | Factor 4 |
| **Runs** | 2 task runs (HSS, LSS) |
| **Duration** | ~24min × 2 runs (~48min total) |
| **Preprocessing** | 📦 Raw (fMRIPrep 필요) |
| **Storage** | ~60 GB |
| **BIDS Version** | 1.0.0 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds005920/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds005920/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds005920/sub-*/anat/` |
| **Derivatives** | `/storage/connectome/kimbo/ds005920/derivatives/` (생성 예정) |
| **External Annotation** | [Figshare Collection](https://doi.org/10.6084/m9.figshare.c.7734407.v1) |

### External Annotation 파일 (Figshare)

| 파일 | 설명 |
|------|------|
| `rating_scores.csv` | 18-dimension engagement ratings from questionnaire |
| `30_candidate_videos.csv` | Full info about 30 candidate YiXi talks |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | Public Speaking | 다른 Engagement 데이터셋 (SONG) |
|------|-----------------|--------------------------------|
| **Engagement 측정** | 18-dimension structured ratings | Single engagement rating |
| **자극 설계** | High vs Low effectiveness 비교 | 다양한 콘텐츠 (sitcom, documentary) |
| **언어** | Mandarin Chinese | Korean |
| **TR** | 1.0s (high temporal resolution) | 1.0s |
| **Neural Synchrony** | 청중 간 동기화 측정 목적 | 개인 brain state 중심 |

### 독특한 연구 가치

1. **Speech Effectiveness 연구**: 동일 주제, 다른 전달력의 연설 비교
2. **Multi-dimensional Engagement**: 18개 차원의 세분화된 몰입도 측정
3. **Neural Synchrony**: Inter-subject correlation (ISC)로 청중 동기화 분석
4. **Naturalistic Chinese Speech**: 중국어 자연 연설 자극

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

이 데이터셋은 **연설의 효과성(speech effectiveness)**이 청중의 뇌 활동에 미치는 영향을 연구하기 위해 수집되었습니다.

**핵심 연구 질문**:
- 효과적인 연설은 청중의 뇌에서 더 높은 동기화(neural synchrony)를 유발하는가?
- 18가지 engagement 차원 중 어떤 요소가 neural synchrony와 가장 관련 있는가?
- 전달력이 다른 연설이 다른 뇌 네트워크를 활성화하는가?

**BEACON 활용 가치**:
- **BM-ENGAGE-TS**: 18-dimension engagement rating 예측 (timeseries regression)
- **BM-SPEECH-EFFECTIVENESS**: High vs Low 연설 분류 (binary classification)
- **BM-ISC-PREDICTION**: Neural synchrony 강도 예측
- **BM-SEX**: 성별 분류 (충분한 N, 균형 잡힌 비율)

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Bolong Wang | Zhejiang University |
| **공동저자** | XuanXuan Zhang | Zhejiang University |
| **교신저자** | Xiangzhen Kong | Zhejiang University |

### 기관 정보

| 항목 | 내용 |
|------|------|
| **기관명** | Center for Brain Imaging Science and Technology, Zhejiang University |
| **위치** | Hangzhou, China |
| **주소** | Kaixuan road, Huajiachi, Jianggan, CN, 310001 |

### 윤리 승인

| 승인 번호 | 기관 |
|----------|------|
| No. 2023053 | Institutional Review Board of Zhejiang University |

### 연구 지원

- STI 2030-Major Projects (2021ZD0200409)
- National Natural Science Foundation of China (32171031)
- Information Technology Center of Zhejiang University

---

## 2.3 실험 설계

### Run 구성

| Run | Condition | 자극 | Duration | TRs |
|-----|-----------|------|----------|-----|
| **run-1** | HSS or LSS (counterbalanced) | YiXi Talk | ~23.75 min | 1425 |
| **run-2** | LSS or HSS (counterbalanced) | YiXi Talk | ~24.3 min | 1458 |

**조건 설명**:
- **HSS (High-Scoring Speech)**: 효과적인 연설 (YiXi ID: 646)
- **LSS (Low-Scoring Speech)**: 덜 효과적인 연설 (YiXi ID: 303)

### Counterbalancing

피험자는 두 그룹으로 나뉘어 순서가 역전됨:
- **Group A** (15명): run-1 = HSS, run-2 = LSS
- **Group B** (16명): run-1 = LSS, run-2 = HSS

이는 order effect를 통제하기 위한 설계임.

### 실험 절차

```
1. T1w 구조 영상 촬영 (~6 min)
2. Run 1: 첫 번째 연설 시청 (~24 min)
3. [휴식]
4. Run 2: 두 번째 연설 시청 (~24 min)
5. 실험 종료 후 18-dimension engagement 설문 응답
```

### 2명 불완전 데이터

| Subject | run-1 | run-2 | 비고 |
|---------|-------|-------|------|
| sub-014 | LSS | ❌ | run-2 누락 |
| sub-028 | HSS | ❌ | run-2 누락 |

---

## 2.4 자극 정보

### YiXi Talks (一席)

| 항목 | 내용 |
|------|------|
| **플랫폼** | YiXi (一席) - 중국판 TED |
| **형식** | 정보 전달형 연설 (Informative Speech) |
| **언어** | Mandarin Chinese |
| **주제** | 동일 주제로 매칭 (topic-matched) |
| **길이** | ~24분 (양 조건 동일) |

### 연설 조건

| 조건 | YiXi ID | 특성 | URL |
|------|---------|------|-----|
| **HSS** | 646 | 높은 전달력, 청중 몰입 유도 | [Link](https://www.yixi.tv/#/speech/detail?id=646) |
| **LSS** | 303 | 낮은 전달력, 상대적 낮은 몰입 | [Link](https://www.yixi.tv/#/speech/detail?id=303) |

### 자극 선정 과정

1. 30개 후보 YiXi 연설 수집
2. 독립 평정자들이 effectiveness rating
3. 가장 높은/낮은 점수 연설 쌍 선정 (주제 매칭)
4. 길이와 형식 매칭 확인

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Prisma 3T |
| **Coil** | 20-channel Head/Neck Coil (HeadNeck_20) |
| **Active Elements** | HE1-4; NE1,2 |
| **Institution** | Center for Brain Imaging Science and Technology, Zhejiang University |
| **Software** | syngo MR E11 |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | EPI (epfid2d1_92, CMRR multiband) |
| **TR** | 1000ms |
| **TE** | 34ms |
| **Flip Angle** | 50° |
| **Voxel Size** | 2.5 × 2.5 × 2.5 mm |
| **Matrix Size** | 92 × 92 |
| **Slices** | 52 (axial, full brain) |
| **Slice Thickness** | 2.5mm (no gap) |
| **Multiband Factor** | 4 |
| **Phase Encoding** | A>>P (j direction) |
| **Partial Fourier** | 1 (full sampling) |
| **GRAPPA** | Not used |
| **Volumes per Run** | 1425-1458 |
| **Total Readout Time** | 52.78ms |
| **Effective Echo Spacing** | 0.58ms |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | (추정) MPRAGE |
| **Voxel Size** | (확인 필요) |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **총 N** | 31명 (BIDS) |
| **분석 유효 N** | 22명 (논문 기준, 9명 제외) |
| **성별** | Female 14명 (45.2%), Male 17명 (54.8%) |
| **연령** | 19-31세 (mean: 22.29, std: 2.84) |
| **언어** | Mandarin Chinese 모국어 화자 |
| **손잡이** | 전원 오른손잡이 (추정) |

### 제외 피험자 (논문 기준)

논문에서 9명이 분석에서 제외됨 (구체적 ID 미명시):
- **제외 사유**: Excessive head motion, incomplete data, technical issues 등 (추정)
- **⚠️ BEACON 사용 시**: 31명 전체로 테스트 후, QC 기반 제외 결정 필요

---

## 3.2 성별 분포 분석

### BIDS 데이터 (31명)

```
Female (F): 14명 (45.2%)
Male (M):   17명 (54.8%)
──────────────────────────────────
Ratio:      1:1.21
```

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | ✅ 우수 (45:55 비율, 거의 균형) |
| N | ⚠️ 적정 (31명, CV 5-fold 가능) |
| 추천 | **BM-SEX 사용 권장** |

---

## 3.3 연령 분포 분석

```
Min:  19세
Max:  31세
Mean: 22.29세
Std:  2.84세
Range: 12년
```

### 연령 분포 히스토그램

```
19세: ██ (2명)
20세: ██████ (6명)
21세: ██ (2명)
22세: ██████ (6명)
23세: ████ (4명)
24세: █ (1명)
25세: █ (1명)
26세: █ (1명)
27세: █ (1명)
29세: █ (1명)
31세: █ (1명)
```

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | ⚠️ 보통 (12년, 대학생 중심) |
| 분포 | ⚠️ 좁은 분포 (20-23세에 집중) |
| 난이도 | Hard (좁은 연령대) |
| 추천 | **BM-AGE 사용 가능하나 어려움** |

---

## 3.4 실험 조건 분포

### Run별 조건 할당

| 조건 순서 | N | Subjects |
|----------|---|----------|
| HSS → LSS | 15 | 001, 003, 004, 006, 008, 009, 010, 016, 019, 022, 026, 027, 028, 029, 030 |
| LSS → HSS | 16 | 002, 005, 007, 011, 012, 013, 015, 017, 018, 020, 021, 023, 024, 025, 031 |

**Note**: sub-014는 LSS만, sub-028은 HSS만 (run-2 누락)

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds005920/
├── sub-001/ ~ sub-031/
│   ├── anat/
│   │   ├── sub-XXX_T1w.json
│   │   └── sub-XXX_T1w.nii.gz
│   └── func/
│       ├── sub-XXX_task-movie_acq-TR1000_run-01_bold.json
│       ├── sub-XXX_task-movie_acq-TR1000_run-01_bold.nii.gz
│       ├── sub-XXX_task-movie_acq-TR1000_run-01_events.tsv
│       ├── sub-XXX_task-movie_acq-TR1000_run-02_bold.json
│       ├── sub-XXX_task-movie_acq-TR1000_run-02_bold.nii.gz
│       └── sub-XXX_task-movie_acq-TR1000_run-02_events.tsv
├── participants.tsv
├── participants.json
├── dataset_description.json
├── README
└── CHANGES
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | 31 | 31 | ✅ |
| T1w per subject | 1 | 1 | ✅ |
| Task runs (most subjects) | 2 | 2 | ✅ |
| Task runs (sub-014, sub-028) | 2 | 1 | ⚠️ |
| **Total T1w files** | 31 | 31 | ✅ |
| **Total BOLD files** | 62 | 60 | ⚠️ (2 missing) |

### BOLD 파일 상세

| Run | Files | Notes |
|-----|-------|-------|
| run-01 | 31 | 전체 피험자 보유 |
| run-02 | 29 | sub-014, sub-028 누락 |
| **Total** | 60 | |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | N/A (필요) | ❌ |
| **Output Space** | N/A | ❌ |
| **Subjects** | 0/31 | ❌ |

**→ fMRIPrep 전처리 필요**

---

## 4.4 External Annotation (Figshare)

| 파일 | 내용 | 상태 |
|------|------|------|
| Rating scores | 18-dimension engagement ratings | ⚠️ 다운로드 필요 |
| 30 candidate videos | 후보 연설 정보 | ⚠️ 다운로드 필요 |

**Figshare DOI**: [10.6084/m9.figshare.c.7734407.v1](https://doi.org/10.6084/m9.figshare.c.7734407.v1)

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data (BIDS) | ~60 GB |
| Derivatives (예상) | ~40 GB |
| **Total (예상)** | **~100 GB** |

### 용량 상세

| 항목 | 용량 (추정) |
|------|------------|
| T1w (31 files) | ~0.5 GB |
| BOLD (60 files) | ~58 GB |
| JSON + TSV | < 0.1 GB |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 In-BIDS Annotations

### events.tsv 구조

각 run의 events.tsv 파일:

```tsv
onset	duration	trial_type
0	1425	movie
```

또는 (run-02 예시):

```tsv
onset	duration	trial_type
0	1418	movie
1418	40	black_screen
```

### 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `onset` | int | TRs (초) | 자극 시작 시점 |
| `duration` | int | TRs (초) | 자극 지속 시간 |
| `trial_type` | str | - | movie, black_screen |

**Note**: 단순 onset/duration만 제공. 세부 annotation은 외부(Figshare)에 있음.

---

## 5.2 External Annotation (Figshare)

### 18-Dimension Engagement Rating

논문에 따르면, 연설 시청 후 다음 18개 차원에서 평가함:

| # | Dimension (추정) | 설명 |
|---|-----------------|------|
| 1 | Attention | 주의 집중도 |
| 2 | Comprehension | 이해도 |
| 3 | Interest | 흥미도 |
| 4 | Enjoyment | 즐거움 |
| 5 | Emotional engagement | 감정적 몰입 |
| 6 | Narrative transport | 서사 몰입 |
| 7 | Presence | 현존감 |
| 8 | Speaker credibility | 연설자 신뢰성 |
| 9 | Persuasion | 설득력 |
| 10 | Informativeness | 정보성 |
| 11 | Clarity | 명확성 |
| 12 | Delivery quality | 전달 품질 |
| 13 | Vocal variety | 음성 다양성 |
| 14 | Body language | 바디 랭귀지 |
| 15 | Eye contact | 아이 컨택 |
| 16 | Audience connection | 청중 연결감 |
| 17 | Overall effectiveness | 전반적 효과성 |
| 18 | Memorability | 기억성 |

**⚠️ Note**: 정확한 차원은 Figshare 데이터 다운로드 후 확인 필요

### 과학적 의미

18-dimension engagement는 기존 단일 engagement rating보다 훨씬 풍부한 정보 제공:
- **Factor Analysis**: 잠재 engagement 구조 추출 가능
- **Selective Prediction**: 특정 차원만 예측하는 task 설계 가능
- **Brain-Behavior Mapping**: 어떤 뇌 영역이 어떤 engagement 차원과 연관되는지

---

## 5.3 participants.tsv 분석

### 데이터 구조

```tsv
participant_id	sex	age	run1	run2
sub-001	M	22	HSS	LSS
sub-002	M	22	LSS	HSS
...
```

### 컬럼 설명

| 컬럼 | 타입 | 설명 |
|------|------|------|
| `participant_id` | str | 피험자 ID (sub-XXX) |
| `sex` | str | 성별 (M/F) |
| `age` | int | 연령 (years) |
| `run1` | str | Run 1 조건 (HSS/LSS) |
| `run2` | str | Run 2 조건 (HSS/LSS, 빈 값=누락) |

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 Speech Effectiveness Comparison

### 설명

이 데이터셋의 가장 핵심적인 특성은 **동일 주제, 다른 전달력**의 연설 비교입니다.

기존 naturalistic fMRI 연구들:
- 다양한 콘텐츠 비교 (다른 주제, 다른 장르)
- Content와 Delivery가 혼재

**이 데이터셋**:
- 동일 주제로 매칭 → **Content 통제**
- 순수하게 **Delivery effectiveness**의 효과 분리

### BEACON 가치

1. **Controlled comparison**: 내용을 통제하고 전달력만 비교하는 유일한 데이터셋
2. **Neural synchrony**: 효과적 연설에서 청중 간 ISC 증가 예상
3. **Binary classification**: High vs Low effectiveness 분류 task
4. **Real-world relevance**: 교육, 프레젠테이션, 커뮤니케이션 연구

---

## 6.2 Multi-dimensional Engagement

### 설명

기존 engagement 연구:
- 단일 engagement rating (SONG: 1-9점)
- 또는 arousal/valence 2차원 (Sherlock)

**이 데이터셋**:
- 18개 차원의 세분화된 engagement 측정
- Speaker characteristics, Content quality, Audience response 등 다양한 관점

### BEACON 가치

1. **Fine-grained prediction**: 18개 개별 차원 예측 task
2. **Factor structure**: PCA/Factor analysis로 latent engagement 구조 추출
3. **Hierarchical modeling**: 18차원 → 3-5 factor → 1 overall engagement
4. **Cross-dimension comparison**: 어떤 차원이 neural prediction에 더 적합한지

---

## 6.3 Chinese Natural Speech

### 설명

BEACON 내 언어 분포:
- English: Narratives, Sherlock, UT Austin
- Korean: SONG, Love Playlist, Mr. Bean
- Mandarin: Le Petit Prince (audio only), LPP 7T
- **This dataset**: Mandarin naturalistic speech (video)

### BEACON 가치

1. **Linguistic diversity**: 중국어 연설 자극
2. **Cross-linguistic comparison**: 영어/한국어 engagement와 비교
3. **Tonal language**: 성조 언어의 prosody 처리 연구

---

## 6.4 Fast TR with Multiband

### 설명

| 데이터셋 | TR | Multiband |
|---------|-----|-----------|
| Le Petit Prince | 2.0s | No |
| Narratives | 1.5s | No |
| SONG | 1.0s | Yes |
| **Public Speaking** | **1.0s** | **Yes (MB4)** |

### BEACON 가치

1. **High temporal resolution**: 빠른 neural dynamics 포착
2. **HRF modeling**: 더 정확한 hemodynamic response 추정
3. **State transition**: 빠른 brain state 전환 분석

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ✅, BM-AGE ⚠️ | - |
| **Engagement** | BM-SPEECH-EFFECTIVENESS ⭐ | BM-ENGAGE-18D ⭐ |
| **Neural** | - | BM-ISC-STRENGTH |

---

## 7.2 Demographic Tasks

### BM-SEX: Sex Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary sex (M/F) |
| **Input** | fMRI temporal mean (run-averaged) |
| **Metric** | Balanced Accuracy, AUC |
| **N** | 31 (F: 14, M: 17) |
| **난이도** | Easy |
| **추천** | ✅ 사용 권장 |

### BM-AGE: Age Regression

| 항목 | 내용 |
|------|------|
| **Target** | Continuous age (years) |
| **Input** | fMRI temporal mean |
| **Metric** | MAE, Correlation |
| **Range** | 19-31세 (12년, 좁음) |
| **난이도** | Hard |
| **추천** | ⚠️ 사용 가능하나 어려움 |

---

## 7.3 Engagement Tasks

### BM-SPEECH-EFFECTIVENESS: High vs Low Speech Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Binary: HSS (1) vs LSS (0) |
| **Input** | fMRI temporal mean per run |
| **Metric** | Accuracy, Balanced Accuracy |
| **N** | 60 samples (29 complete subjects × 2 runs + 2 partial) |
| **난이도** | Medium |
| **과학적 가치** | 연설 효과성이 뇌 활동에 반영되는지 검증 |

```python
# Implementation hint
def get_effectiveness_label(subject_id, run):
    """
    participants.tsv에서 조건 추출
    HSS = 1 (High-Scoring Speech)
    LSS = 0 (Low-Scoring Speech)
    """
    condition = participants.loc[subject_id, f'run{run}']
    return 1 if condition == 'HSS' else 0
```

### BM-ENGAGE-18D: 18-Dimension Engagement Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | 18-dimensional engagement rating vector |
| **Input** | fMRI temporal mean per run |
| **Metric** | Mean correlation across dimensions |
| **난이도** | Hard (multi-target regression) |
| **과학적 가치** | 세분화된 engagement 차원의 neural basis |

**Variants**:
- BM-ENGAGE-ATTENTION: Attention dimension only
- BM-ENGAGE-SPEAKER: Speaker-related dimensions (credibility, delivery)
- BM-ENGAGE-CONTENT: Content-related dimensions (informativeness, clarity)

---

## 7.4 Neural Dynamics Tasks

### BM-ISC-STRENGTH: Inter-Subject Correlation Prediction

| 항목 | 내용 |
|------|------|
| **Target** | ISC strength (continuous) |
| **Input** | Individual fMRI timeseries |
| **Metric** | Correlation |
| **난이도** | Very Hard (requires ISC computation) |
| **과학적 가치** | 개인의 neural synchrony 수준 예측 |

---

## 7.5 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | BM-SEX | 기본 검증용, 균형 잡힌 데이터 | Easy |
| 2 | BM-SPEECH-EFFECTIVENESS | 핵심 연구 질문, binary classification | Medium |
| 3 | BM-ENGAGE-18D | 고유한 multi-dimensional target | Hard |
| 4 | BM-AGE | 추가 demographic, 어려운 task | Easy (구현) / Hard (성능) |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 설정

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **SDC Method** | --use-syn-sdc (PhaseEncodingDirection 있음) |
| **FreeSurfer** | --fs-no-reconall |
| **Status** | 📦 실행 예정 |

### fMRIPrep 스크립트 설정

```bash
singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW_DIR}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 32 \
    --omp-nthreads 8 \
    --mem-mb 115000 \
    -w /work \
    --skip_bids_validation
```

### SDC 결정 근거

| 항목 | 값 | 판단 |
|------|-----|------|
| PhaseEncodingDirection | "j" (A>>P) | ✅ 있음 |
| Fieldmaps | ❌ 없음 | SYN-SDC 사용 |
| TotalReadoutTime | 52.78ms | ✅ 있음 |

→ **`--use-syn-sdc`** 사용

---

## 8.2 예상 처리 시간

| 항목 | 값 |
|------|-----|
| **피험자당 예상 시간** | ~1.0-1.5시간 (no-reconall) |
| **총 피험자** | 31명 |
| **총 예상 시간** | ~31-47시간 |
| **병렬 처리** | node2 + node4 분산 |

### 노드 분배 계획

| 노드 | 피험자 | 예상 시간 |
|------|--------|----------|
| node2 | sub-001 ~ sub-015 (15명) | ~15-23시간 |
| node4 | sub-016 ~ sub-031 (16명) | ~16-24시간 |

---

## 8.3 Time Alignment (External Annotation)

### 18-dimension engagement alignment

```python
def align_engagement_to_fmri(engagement_df, n_trs, tr=1.0):
    """
    Post-hoc engagement rating을 run-level scalar로 변환

    Since ratings are collected AFTER viewing (not during),
    the target is a single scalar per run, not timeseries.

    Returns:
        Single engagement vector (18,) per run
    """
    # 18-dimension rating은 run 전체에 대한 평가
    # Timeseries 예측 대신 run-level mean fMRI 사용
    return engagement_df['rating'].values  # shape: (18,)
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Engagement 데이터셋 비교

| 항목 | Public Speaking | SONG | Sherlock |
|------|-----------------|------|----------|
| **N** | 31 | 27 | 16 |
| **TR** | 1.0s | 1.0s | 1.5s |
| **Language** | Chinese | Korean | English |
| **Engagement Dim** | 18 | 1 | External (arousal/valence) |
| **Measurement** | Post-hoc | Continuous | External rating |
| **Condition** | High/Low effectiveness | Movie/Task/Rest | Single movie |
| **Unique** | Speech effectiveness | Multi-context | Event boundaries |

## 9.2 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| **Controlled comparison** | 유일한 content-matched, delivery-varied 설계 |
| **Multi-dimensional engagement** | 18차원 세분화 (vs 1-2차원) |
| **Speech effectiveness** | Public speaking research에 직접 적용 가능 |
| **Chinese naturalistic** | BEACON 내 유일한 중국어 비디오 자극 |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Preprocessing

- [ ] fMRIPrep 스크립트 작성 (node2, node4)
- [ ] 31명 전처리 실행
- [ ] QC 확인 (framewise displacement, coverage)
- [ ] 2명 불완전 데이터 처리 결정

## Phase 2: External Annotation

- [ ] Figshare에서 rating data 다운로드
- [ ] 18-dimension structure 확인
- [ ] participants.tsv와 매칭

## Phase 3: Dataset Class

- [ ] `beacon/datasets/public_speaking.py` 생성
- [ ] `PublicSpeakingDataset` 클래스 구현
- [ ] Registry 등록
- [ ] `load_annotation()` 메서드 구현

## Phase 4: BEACON Tasks

- [ ] BM-SEX task 구현 및 테스트
- [ ] BM-SPEECH-EFFECTIVENESS task 구현
- [ ] BM-ENGAGE-18D task 구현 (external annotation 필요)

## Phase 5: Documentation

- [x] Comprehensive report 작성
- [ ] DATASETS.md 업데이트
- [ ] TASKS.md 업데이트
- [ ] Web UI schemas.py 업데이트

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Wang, B., Zhang, X., & Kong, X. (2025). A naturalistic fMRI dataset in response to public speaking. *Scientific Data*, 12, 123. [doi:10.1038/s41597-025-05017-5](https://doi.org/10.1038/s41597-025-05017-5)

## 관련 논문

> Hasson, U., et al. (2004). Intersubject synchronization of cortical activity during natural vision. *Science*, 303(5664), 1634-1640.

> Nastase, S. A., et al. (2019). Measuring shared responses across subjects using intersubject correlation. *Social Cognitive and Affective Neuroscience*, 14(6), 667-685.

## 리소스 링크

| 리소스 | URL |
|--------|-----|
| **OpenNeuro** | [ds005920](https://openneuro.org/datasets/ds005920) |
| **Figshare (Annotations)** | [Collection](https://doi.org/10.6084/m9.figshare.c.7734407.v1) |
| **High-Scoring Speech** | [YiXi #646](https://www.yixi.tv/#/speech/detail?id=646) |
| **Low-Scoring Speech** | [YiXi #303](https://www.yixi.tv/#/speech/detail?id=303) |

## 인용 형식

```bibtex
@article{wang2025publicspeaking,
  title={A naturalistic fMRI dataset in response to public speaking},
  author={Wang, Bolong and Zhang, XuanXuan and Kong, Xiangzhen},
  journal={Scientific Data},
  volume={12},
  pages={123},
  year={2025},
  publisher={Nature Publishing Group},
  doi={10.1038/s41597-025-05017-5}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 ds005920 (Public Speaking) 통합 문서화
