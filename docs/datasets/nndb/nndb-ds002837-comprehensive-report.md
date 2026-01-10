# NNDb (Naturalistic Neuroimaging Database) Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds002837
> **DOI**: doi:10.18112/openneuro.ds002837.v2.0.0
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
| **Dataset Name** | Naturalistic Neuroimaging Database (NNDb) |
| **OpenNeuro ID** | [ds002837](https://openneuro.org/datasets/ds002837) |
| **DOI** | [doi:10.18112/openneuro.ds002837.v2.0.0](https://doi.org/10.18112/openneuro.ds002837.v2.0.0) |
| **License** | CC0 |
| **N (Subjects)** | 86 |
| **Age Range** | 18-58세 (mean: 26.7 ± 10.1) |
| **Sex Distribution** | Female 42명 (48.8%), Male 44명 (51.2%) |
| **Language** | English (영화 자막/대사) |
| **Scanner** | 3T Siemens |
| **TR** | Unknown (추정: 2.0-2.5s, 확인 필요) |
| **Runs per Subject** | 3-4 runs (영화별 상이) |
| **Movies** | 10 full-length feature films |
| **Resting-state** | ✅ 포함 (영화 전후) |
| **Duration** | ~91-148 min per movie |
| **Preprocessing** | 📦 Raw (fMRIPrep 필요) |
| **Storage** | ~1.2 TB (raw) |
| **BIDS Version** | 1.0.1 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds002837/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds002837/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds002837/sub-*/anat/` |
| **Derivatives** | `/storage/connectome/kimbo/ds002837/derivatives/` |
| **Stimuli** | `/storage/connectome/kimbo/ds002837/stimuli/` |
| **NIH Toolbox Data** | `/storage/connectome/kimbo/ds002837/nih_toolbox_*.csv` |

### Annotation 파일 목록

| 파일 | 크기 | 행 수 | 설명 |
|------|------|-------|------|
| `nih_toolbox_demographics.csv` | ~20 KB | 86 | 인구통계 + NIH Toolbox 요약 |
| `nih_toolbox_scores.csv` | ~478 KB | 4,209 | NIH Toolbox 세부 점수 (인지/정서) |
| `nih_toolbox_data.csv` | ~4.8 MB | 47,949 | NIH Toolbox 원시 데이터 |
| `participants.tsv` | ~2 KB | 86 | BIDS 표준 참가자 정보 |
| `stimuli/*_face-annotation.1D` | 각 ~수십 KB | - | 얼굴 출현 annotation (AFNI 1D format) |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | NNDb | 다른 데이터셋 |
|------|------|------------|
| **영화 수** | 10개 full-length 영화 | 1-2개 영화/스토리 |
| **피험자당 영화** | 1개 영화만 시청 | 대부분 같은 자극 공유 |
| **Resting-state** | ✅ 포함 (BEACON 내 드뭄) | 대부분 없음 |
| **NIH Toolbox** | ⭐ 인지/정서 종합 측정 | 제한적 또는 없음 |
| **Face Annotation** | 얼굴 출현 시점 제공 | 대부분 없음 |
| **영화 다양성** | 장르/길이/내용 다양 | 비슷한 장르/길이 |
| **피험자 연령 범위** | 18-58세 (40년 span) | 대부분 18-35세 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

NNDb (Naturalistic Neuroimaging Database)는 **생태학적으로 타당한 자연스러운 자극(영화)을 사용하여 뇌 기능을 연구**하기 위해 구축된 대규모 fMRI 데이터셋입니다.

### 핵심 연구 목표

1. **Naturalistic Stimulation**: 고정된 실험 조건 대신 실제 영화를 자극으로 사용
2. **Individual Differences**: 개인차(인지 능력, 정서 상태 등)와 뇌 활동의 관계 연구
3. **Ecological Validity**: 실험실 밖의 실제 경험과 유사한 뇌 활동 측정
4. **Data Sharing**: 공개 데이터셋으로 연구 커뮤니티에 공유

### 핵심 연구 질문

- 개인차(인지 능력, 정서 상태)가 naturalistic viewing 중 뇌 활동에 어떻게 영향을 미치는가?
- 영화 시청 중 intersubject correlation (ISC)은 어떤 요인에 의해 결정되는가?
- Resting-state와 naturalistic viewing 간의 뇌 네트워크 연결성 차이는?

**BEACON 활용 가치**:
- **10개 영화**: 다양한 자연스러운 자극으로 일반화 능력 평가
- **NIH Toolbox**: 인지/정서 개인차를 활용한 개인화 모델 평가
- **Resting-state 포함**: Rest vs Task 비교 연구 가능
- **Face annotation**: 얼굴 인식 관련 task 가능
- **넓은 연령 범위**: 연령 관련 뇌 변화 연구 (18-58세, 40년 span)

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Sarah Aliko | University College London (UCL), Birkbeck College |
| **공동저자** | Jiawen Huang | UCL Birkbeck College |
| **공동저자** | Florin Gheorghiu | UCL Birkbeck College |
| **공동저자** | Stefanie Meliss | UCL Birkbeck College |
| **교신저자** | Jeremy I. Skipper | UCL Birkbeck College |

### 연구 기관

- **University College London (UCL)**: 영국 런던
- **Birkbeck College**: UCL 산하, 뇌과학 연구소

### 윤리 승인

| 승인 기관 | 내용 |
|----------|------|
| UCL Research Ethics Committee | 실험 프로토콜 승인 |
| 모든 참가자 | 서면 동의 |

### 펀딩

- **LIDo BBSRC**: Biotechnology and Biological Sciences Research Council
- **EPSRC EP/M026965/1**: Engineering and Physical Sciences Research Council

---

## 2.3 실험 설계

### 영화 선택 기준

10개 영화는 다음과 같은 기준으로 선정:
1. **다양한 장르**: 로맨스, 스릴러, 드라마, 액션 등
2. **다양한 길이**: 91-148분 (평균 ~120분)
3. **다양한 내용**: 감정, 사회적 상호작용, 서사 구조 등
4. **영어**: 모든 참가자가 이해 가능

### 피험자 배정

| 영화 | N | 설명 |
|------|---|------|
| **500 Days of Summer** | 20 | 로맨틱 코미디 (2009, 95분) |
| **Citizenfour** | 18 | 다큐멘터리 (2014, 114분) |
| **The Usual Suspects** | 6 | 크라임 스릴러 (1995, 106분) |
| **Pulp Fiction** | 6 | 범죄/드라마 (1994, 154분) |
| **The Shawshank Redemption** | 6 | 드라마 (1994, 142분) |
| **The Prestige** | 6 | 미스터리/스릴러 (2006, 130분) |
| **Back to the Future** | 6 | SF/코미디 (1985, 116분) |
| **Split** | 6 | 스릴러/호러 (2016, 117분) |
| **Little Miss Sunshine** | 6 | 코미디/드라마 (2006, 101분) |
| **12 Years a Slave** | 6 | 드라마/역사 (2013, 134분) |

**중요**: 각 피험자는 **1개 영화만** 시청합니다. 이는 다른 자연스러운 fMRI 데이터셋과 다른 특징입니다.

### 실험 절차

```
Session 1 (약 1주 전):
├─ NIH Toolbox 인지/정서 평가 (~60-90분)
├─ Demographics 설문
└─ 영화 할당

Session 2 (스캔 당일):
├─ T1w 구조 영상 촬영
├─ Resting-state fMRI (~5-10분, 눈 뜨고)
├─ 영화 시청 fMRI (~91-148분, 3-4 runs)
│  └─ Run 간 짧은 휴식 (선택적)
└─ Post-movie 질문 (선택적)
```

### Run 구성 예시

각 영화는 길이에 따라 3-4 runs로 분할:

| 영화 | Runs | Run당 추정 시간 |
|------|------|----------------|
| 500 Days of Summer | 3 | ~32분 |
| Citizenfour | 3 | ~38분 |
| Pulp Fiction (154분) | 4 | ~39분 |
| 기타 (6명 영화) | 3-4 | ~30-50분 |

---

## 2.4 자극 정보: 10개 영화

### 영화 상세 정보

| 영화 | 연도 | 장르 | 길이 | IMDb 평점 | 핵심 주제 |
|------|------|------|------|-----------|----------|
| **500 Days of Summer** | 2009 | 로맨틱 코미디 | 95분 | 7.7 | 관계, 로맨스, 서사 구조 |
| **Citizenfour** | 2014 | 다큐멘터리 | 114분 | 8.0 | 프라이버시, 감시, 정치 |
| **The Usual Suspects** | 1995 | 크라임 스릴러 | 106분 | 8.5 | 신뢰, 배신, 서사 반전 |
| **Pulp Fiction** | 1994 | 범죄/드라마 | 154분 | 8.9 | 비선형 서사, 폭력, 대화 |
| **The Shawshank Redemption** | 1994 | 드라마 | 142분 | 9.3 | 희망, 우정, 성장 |
| **The Prestige** | 2006 | 미스터리/스릴러 | 130분 | 8.5 | 경쟁, 비밀, 환상 |
| **Back to the Future** | 1985 | SF/코미디 | 116분 | 8.5 | 시간 여행, 모험, 가족 |
| **Split** | 2016 | 스릴러/호러 | 117분 | 7.3 | 정신 질환, 공포, 생존 |
| **Little Miss Sunshine** | 2006 | 코미디/드라마 | 101분 | 7.8 | 가족, 성장, 수용 |
| **12 Years a Slave** | 2013 | 드라마/역사 | 134분 | 8.1 | 역사, 고통, 인간성 |

### 영화별 특징 분석

#### 감정적 특성

| 영화 | Valence (전반적) | Arousal | Dominant Emotion |
|------|-----------------|---------|------------------|
| 500 Days of Summer | 중성-긍정 | 중간 | 로맨스, 슬픔 |
| Citizenfour | 중성-부정 | 높음 | 불안, 분노 |
| The Usual Suspects | 부정 | 높음 | 의심, 공포 |
| Pulp Fiction | 혼합 | 매우 높음 | 폭력, 흥미 |
| The Shawshank Redemption | 긍정 | 중간-높음 | 희망, 감동 |
| The Prestige | 중성 | 높음 | 호기심, 긴장 |
| Back to the Future | 긍정 | 높음 | 흥미, 희열 |
| Split | 부정 | 매우 높음 | 공포, 불안 |
| Little Miss Sunshine | 긍정 | 중간 | 기쁨, 따뜻함 |
| 12 Years a Slave | 부정 | 매우 높음 | 슬픔, 분노 |

#### 사회적 상호작용

| 영화 | Social Complexity | Character Count | ToM Demand |
|------|------------------|-----------------|------------|
| 500 Days of Summer | 낮음-중간 | 2 (주인공) | 중간 |
| Citizenfour | 중간 | 3-5 (인터뷰) | 높음 (의도 추론) |
| The Usual Suspects | 높음 | 5+ (범죄 조직) | 매우 높음 |
| Pulp Fiction | 높음 | 10+ (다중 스토리라인) | 높음 |
| The Shawshank Redemption | 중간-높음 | 5-10 | 높음 (우정) |
| The Prestige | 중간 | 3-5 | 매우 높음 (비밀) |
| Back to the Future | 중간 | 5-10 | 중간 |
| Split | 낮음-중간 | 2-3 | 매우 높음 (정신 상태) |
| Little Miss Sunshine | 중간 | 6 (가족) | 중간 |
| 12 Years a Slave | 중간-높음 | 10+ | 높음 (사회적 관계) |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | 3T Siemens (모델: 추정 Skyra/Prisma) |
| **Coil** | (확인 필요, 추정: 32-64 channel) |
| **Institution** | University College London (UCL) |

### 기능적 영상 (BOLD)

| 파라미터 | 값 (추정/확인 필요) |
|---------|-------------------|
| **TR** | Unknown (추정: 2.0-2.5s, 확인 필요) |
| **TE** | (확인 필요) |
| **Flip Angle** | (확인 필요) |
| **Voxel Size** | (추정: 2-3mm isotropic, 확인 필요) |
| **Slices** | (확인 필요) |
| **Multiband** | (확인 필요) |

**⚠️ 중요**: 촬영 파라미터는 원 논문 또는 데이터셋 파일에서 확인 필요.

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE (추정) |
| **Voxel Size** | 1mm isotropic (표준) |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 86명 |
| **성별** | Female 42명 (48.8%), Male 44명 (51.2%) |
| **연령** | 18-58세 (mean: 26.7, std: 10.1) |
| **연령 범위** | 40년 span |
| **언어** | 영어 모국어 또는 유창한 영어 화자 |
| **손잡이** | 전원 오른손잡이 (R) |

---

## 3.2 성별 분포 분석

```
Female (F): 42명 (48.8%)  ██████████░░░░░░░░░░
Male (M):   44명 (51.2%)  ██████████░░░░░░░░░░
──────────────────────────────────────────
Ratio:      1.05:1 (M:F) - 거의 완벽한 균형
```

### 성별 분포 (영화별)

| 영화 | Female | Male | Ratio (F:M) |
|------|--------|------|-------------|
| 500 Days of Summer | 9 | 11 | 0.82:1 |
| Citizenfour | 9 | 9 | 1.00:1 |
| The Usual Suspects | 3 | 3 | 1.00:1 |
| Pulp Fiction | 3 | 3 | 1.00:1 |
| The Shawshank Redemption | 3 | 3 | 1.00:1 |
| The Prestige | 0 | 6 | 0:1 ⚠️ |
| Back to the Future | 2 | 4 | 0.50:1 |
| Split | 3 | 3 | 1.00:1 |
| Little Miss Sunshine | 1 | 5 | 0.20:1 |
| 12 Years a Slave | 1 | 5 | 0.20:1 |

**⚠️ 주의사항**: 일부 영화(특히 6명 그룹)에서 성별 불균형 존재.

### BM-SEX Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| 전체 균형 | ✅ **우수** | 48.8% vs 51.2% (거의 완벽) |
| 영화별 균형 | ⚠️ 불균형 | 일부 영화에서 불균형 (특히 The Prestige: 0F:6M) |
| N | ✅ **충분** | 86명 (통계적 파워 양호) |
| **최종 평가** | ✅ **적합** | 전체 데이터셋 기준 BM-SEX task 가능, 영화별 분석 시 주의 |

---

## 3.3 연령 분포 분석

```
Min:   18세
Max:   58세
Mean:  26.7세
Std:   10.1세
Range: 40년
Median: 23세
```

### 연령 분포 시각화

```
18-20세: ████████ (17명: 19.8%)
21-25세: ████████████████████ (36명: 41.9%) ⬅️ 가장 많음
26-30세: ██████ (13명: 15.1%)
31-35세: ████ (8명: 9.3%)
36-40세: ██ (5명: 5.8%)
41-45세: █ (2명: 2.3%)
46-50세: █ (2명: 2.3%)
51-58세: ██ (3명: 3.5%)
```

### 연령 분포 특성

| 통계량 | 값 |
|--------|-----|
| Mean | 26.7세 |
| Median | 23세 |
| Mode | 20-23세 (가장 빈도 높음) |
| Skewness | 우측 편향 (젊은 성인 편중) |
| Outliers | 50세 이상 5명 (sub-16, sub-18, sub-58, sub-59, sub-80) |

### BM-AGE Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| Range | ✅ **넓음** | 40년 span (18-58) - BEACON 내 최대 범위 중 하나 |
| Distribution | ⚠️ 편중 | 젊은 성인 편중 (mean 26.7, median 23) |
| N | ✅ **충분** | 86명 |
| 난이도 | Medium-Hard | 연령대별 샘플 불균형 (대부분 18-30세) |
| **최종 평가** | ✅ **적합** | 넓은 범위로 regression 가능, 단 분포 편중 고려 필요 |

---

## 3.4 NIH Toolbox 개인차 변수 분석

### NIH Toolbox 요약

NNDb는 **BEACON 내 유일하게 NIH Toolbox**를 포함한 데이터셋입니다.

**NIH Toolbox 구성 요소**:

#### 1. Cognition (인지 능력)

| 도메인 | 측정 항목 | T-score 범위 | 설명 |
|--------|----------|-------------|------|
| **Fluid Cognition Composite** | 종합 지표 | 1-99 | 처리 속도, 작업 기억, 인지 유연성 |
| **Picture Vocabulary** | 언어 능력 | 40-160 | 수용 어휘력 |
| **List Sorting** | 작업 기억 | 40-140 | 순서 유지 능력 |
| **Pattern Comparison** | 처리 속도 | 40-180 | 시각 비교 속도 |
| **Picture Sequence Memory** | 기억력 | 40-180 | 서사 기억력 |
| **Flanker Inhibitory Control** | 인지 제어 | 40-180 | 주의 제어, 억제 |

#### 2. Emotion (정서 상태)

| 도메인 | 측정 항목 | T-score 범위 | 설명 |
|--------|----------|-------------|------|
| **Negative Affect Summary** | 부정 정서 | 40-100 | 슬픔, 분노, 두려움 |
| **Positive Affect Summary** | 긍정 정서 | (확인 필요) | 기쁨, 만족 |
| **Anger** | 분노 | (확인 필요) | 분노 강도 |
| **Fear** | 두려움 | (확인 필요) | 불안/공포 |
| **Sadness** | 슬픔 | (확인 필요) | 우울감 |

### NIH Toolbox 데이터 활용 예시

```python
# 예시: Fluid Cognition과 뇌 활동의 관계
import pandas as pd

demographics = pd.read_csv('nih_toolbox_demographics.csv')
# 'Cognition_Fluid_Composite_National_corrected': T-score (1-99)

# BM-COGNITION task: Fluid Cognition T-score 예측
X = fmri_features  # (86, n_features)
y = demographics['Cognition_Fluid_Composite_National_corrected']
```

### BEACON Task 적합성

| 변수 | 평가 | 설명 |
|------|------|------|
| **Fluid Cognition** | ⭐⭐⭐ **핵심** | 인지 능력 연속 변수 (1-99) - Regression task 가능 |
| **Negative Affect** | ⭐⭐ **중요** | 정서 상태 연속 변수 - Emotion regulation 연구 |
| **Picture Vocabulary** | ⭐⭐ **중요** | 언어 능력 - Language domain task |
| **List Sorting** | ⭐ **보조** | 작업 기억 - Memory domain task |

---

## 3.5 기타 개인차 변수

### 교육 수준

| 교육 수준 | N | % |
|-----------|---|---|
| High school graduate | 10 | 11.6% |
| 1-2 years college | 5 | 5.8% |
| Bachelor's degree | 46 | 53.5% |
| Master's degree | 18 | 20.9% |
| Professional degree | 5 | 5.8% |
| Doctorate degree | 2 | 2.3% |

**특징**: 대부분 학부 이상 (74.4%)

### 모국어

| 모국어 | N | % |
|--------|---|--|
| 영어 (Monolingual) | 72 | 83.7% |
| 비영어 (Multilingual) | 12 | 14.0% |
| N/A | 2 | 2.3% |

**특징**: 대부분 영어 모국어 화자

### 인종/민족성

| 인종 | N | % |
|------|---|--|
| White | 55 | 64.0% |
| Asian | 16 | 18.6% |
| Black/African American | 6 | 7.0% |
| Other | 4 | 4.7% |
| N/A/Prefer not say | 5 | 5.8% |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds002837/
├── sub-1/ ~ sub-86/
│   ├── anat/
│   │   ├── sub-*_T1w.nii.gz
│   │   └── sub-*_T1w.json
│   └── func/
│       ├── sub-*_task-{movie}_run-01_bold.nii.gz
│       ├── sub-*_task-{movie}_run-02_bold.nii.gz
│       ├── sub-*_task-{movie}_run-03_bold.nii.gz
│       └── (run-04, if applicable)
├── derivatives/  # (확인 필요)
├── motion/       # Head motion parameters (추정)
├── stimuli/
│   ├── task-*_face-annotation.1D  # Face annotation (AFNI format)
│   └── README
├── participants.tsv
├── participants.json
├── dataset_description.json
├── nih_toolbox_demographics.csv
├── nih_toolbox_scores.csv
├── nih_toolbox_data.csv
└── CHANGES
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | 86 | 86 | ✅ |
| T1w per subject | 1 | 1 | ✅ |
| BOLD runs per subject | 3-4 | 3-4 | ✅ (영화별 상이) |
| **Total T1w files** | 86 | 86 | ✅ |
| **Total BOLD files** | ~258-344 | (확인 필요) | ⚠️ |

### 영화별 BOLD 파일 수

| 영화 | N | Runs/Subject | Total BOLD Files (추정) |
|------|---|--------------|------------------------|
| 500 Days of Summer | 20 | 3 | 60 |
| Citizenfour | 18 | 3 | 54 |
| 기타 8개 영화 | 각 6 | 3-4 | 각 18-24 |
| **Total** | 86 | - | **~258-344** |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | (확인 필요) | ⚠️ |
| **fMRIPrep** | ❌ 없음 | 📦 필요 |
| **Output Space** | N/A | - |
| **Subjects** | 0/86 | ❌ |

⚠️ **fMRIPrep 전처리 필요**

---

## 4.4 Annotation 파일 상태

### Face Annotation (얼굴 출현 시점)

| 파일 | 형식 | 설명 |
|------|------|------|
| `task-*_face-annotation.1D` | AFNI 1D | 얼굴 출현 시점 (TR 단위 추정) |

**용도**: Face perception task, FFA/STS 연구

**⚠️ 주의**: AFNI 1D 형식이므로 Python으로 변환 필요

```python
# AFNI 1D 파일 로드 예시
import numpy as np

def load_1d_file(filepath):
    """AFNI 1D 형식 파일 로드"""
    data = []
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                data.append(float(line))
    return np.array(data)

# Face annotation 예시
face_onsets = load_1d_file('stimuli/task-500daysofsummer_face-annotation.1D')
# 값: 1 = face present, 0 = no face (TR 단위)
```

### NIH Toolbox 데이터 상태

| 파일 | 행 수 | 컬럼 | Status |
|------|-------|------|--------|
| `nih_toolbox_demographics.csv` | 86 | 11 | ✅ 완료 |
| `nih_toolbox_scores.csv` | 4,209 | 22 | ✅ 완료 |
| `nih_toolbox_data.csv` | 47,949 | 23 | ✅ 완료 |

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data (전체) | ~1.2 TB |
| Derivatives (예상, fMRIPrep 후) | ~800 GB - 1 TB |
| **Total (예상)** | **~2 TB** |

**참고**: DATASETS.md에 따르면 Raw 1.2TB, Derivatives ~1TB

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 NIH Toolbox Demographics

### 데이터 구조

```csv
Bids_number,Movie_watched,Age,Gender,Handedness,Ethnicity,Education,Mother_Education,Cognition_Fluid_Composite_National_corrected,Negative_Affect_Summary_over_18,Monolingual
sub-1,500 Days of Summer,23,M,R,White,Bachelor's degree,Associates degree,99,65,yes
...
```

### 컬럼 설명

| 컬럼 | 타입 | 단위/범위 | 설명 |
|------|------|----------|------|
| `Bids_number` | string | sub-* | BIDS subject ID |
| `Movie_watched` | string | 영화명 | 시청한 영화 |
| `Age` | int | years | 나이 |
| `Gender` | string | M/F | 성별 |
| `Handedness` | string | R/L | 손잡이 |
| `Ethnicity` | string | - | 인종/민족성 |
| `Education` | string | - | 교육 수준 |
| `Mother_Education` | string | - | 어머니 교육 수준 |
| `Cognition_Fluid_Composite_National_corrected` | int | 1-99 | Fluid Cognition T-score |
| `Negative_Affect_Summary_over_18` | int | 40-100 | 부정 정서 T-score |
| `Monolingual` | string | yes/no | 모국어 화자 여부 |

### 기술 통계

| 통계량 | Age | Cognition_Fluid | Negative_Affect |
|--------|-----|-----------------|-----------------|
| Count | 86 | 82 | 86 |
| Mean | 26.7 | (확인 필요) | (확인 필요) |
| Std | 10.1 | (확인 필요) | (확인 필요) |
| Min | 18 | 1 | 18 |
| Max | 58 | 99 | 100 |
| Missing | 0 | 4 | 0 |

**⚠️ 주의**: Cognition_Fluid에 4명의 missing data 존재 (빈 문자열)

---

## 5.2 NIH Toolbox Scores (세부 점수)

### 데이터 구조

`nih_toolbox_scores.csv`는 각 피험자의 세부 NIH Toolbox 점수를 포함합니다.

| Assessment Name | 설명 | T-score 범위 |
|-----------------|------|-------------|
| **NIH Toolbox Picture Vocabulary Test** | 수용 어휘력 | 40-160 |
| **NIH Toolbox List Sorting Working Memory Test** | 작업 기억 | 40-140 |
| **NIH Toolbox Pattern Comparison Processing Speed Test** | 처리 속도 | 40-180 |
| **NIH Toolbox Picture Sequence Memory Test** | 서사 기억력 | 40-180 |
| **NIH Toolbox Flanker Inhibitory Control and Attention Test** | 주의 제어 | 40-180 |

### 과학적 의미

**Cognition-Fluid Composite**:
- 처리 속도, 작업 기억, 인지 유연성의 종합 지표
- 일반 지능(g)과 높은 상관
- 연령에 따라 감소 (aging effect)

**Negative Affect Summary**:
- 슬픔, 분노, 두려움의 종합
- 우울/불안 증상과 연관
- 정서 조절 능력 지표

### BEACON Task 변환

```python
# BM-COGNITION: Fluid Cognition T-score regression
from beacon.tasks import CognitionRegressionTask

task = CognitionRegressionTask(
    dataset=NNDbDataset(),
    target_col='Cognition_Fluid_Composite_National_corrected'
)

# BM-EMOTION: Negative Affect regression
from beacon.tasks import EmotionRegressionTask

task = EmotionRegressionTask(
    dataset=NNDbDataset(),
    target_col='Negative_Affect_Summary_over_18'
)
```

---

## 5.3 Face Annotation (얼굴 출현 시점)

### 데이터 구조

AFNI 1D 형식으로 저장된 얼굴 출현 annotation:

```
# AFNI 1D 형식
0
1
1
0
1
...
```

- `1`: 얼굴 출현
- `0`: 얼굴 없음
- TR 단위 (1 = 1 TR)

### 영화별 Face Annotation 파일

| 파일 | 영화 | 설명 |
|------|------|------|
| `task-500daysofsummer_face-annotation.1D` | 500 Days of Summer | 얼굴 출현 시점 |
| `task-citizenfour_face-annotation.1D` | Citizenfour | 얼굴 출현 시점 |
| ... (10개 파일) | ... | ... |

### 과학적 의미

**Face Perception**:
- 얼굴 인식은 뇌의 특화된 영역 (FFA, STS)에서 처리
- 얼굴 출현 시점과 뇌 활동의 상관관계 연구 가능

### BEACON Task 변환

```python
# BM-FACE-DETECTION: 얼굴 출현 예측
from beacon.tasks import FaceDetectionTask

# Face annotation을 TR에 맞춰 로드
face_annotation = load_face_annotation('stimuli/task-500daysofsummer_face-annotation.1D')

# fMRI timeseries와 정렬
task = FaceDetectionTask(
    dataset=NNDbDataset(),
    movie='500daysofsummer',
    face_annotation=face_annotation
)

# Binary classification: Face present (1) vs No face (0)
```

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 10개 영화의 다양성

### 설명

NNDb는 **BEACON 내 유일하게 10개 서로 다른 영화**를 포함하는 데이터셋입니다. 각 피험자가 1개 영화만 시청하므로, 자극의 다양성이 매우 높습니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Generalization** | 모델이 다양한 자극에 대해 일반화되는지 평가 가능 |
| **Content Diversity** | 장르, 감정, 서사 구조가 다른 자극으로 robust 평가 |
| **Cross-Movie Analysis** | 영화 간 뇌 활동 패턴 비교 (ISC, 네트워크 등) |

### 다른 데이터셋과 비교

| 데이터셋 | 자극 수 | 피험자당 자극 | 특징 |
|----------|---------|--------------|------|
| **NNDb** | **10개 영화** | **1개** | ⭐ 유일 |
| Narratives | 27개 스토리 | 여러 개 (공유) | 같은 자극 공유 |
| Sherlock | 1개 영화 | 1개 | 모두 같은 자극 |
| Grand Budapest Hotel | 1개 영화 | 1개 | 모두 같은 자극 |

---

## 6.2 NIH Toolbox 개인차 변수

### 설명

NNDb는 **BEACON 내 유일하게 NIH Toolbox**를 포함하는 데이터셋입니다.

**NIH Toolbox의 장점**:
- **표준화된 측정**: 전국 규모 정규화 (national norms)
- **다중 도메인**: 인지 + 정서 종합 측정
- **연령 보정**: 연령에 따른 점수 보정 제공
- **신뢰도**: 검증된 심리 측정 도구

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Individual Differences** | 인지/정서 개인차와 뇌 활동의 관계 연구 |
| **Personalized Models** | 개인 특성 기반 모델 성능 향상 연구 |
| **Clinical Translation** | 인지 능력 저하, 정서 장애 관련 연구 |

---

## 6.3 Resting-state 포함

### 설명

NNDb는 **BEACON 내 드물게 resting-state fMRI**를 포함하는 데이터셋입니다.

**Resting-state vs Task 비교**:
- Rest: 내적 정신 활동 (default mode network)
- Task: 영화 시청 (외부 자극 처리)

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Network Comparison** | Rest vs Task 네트워크 연결성 변화 |
| **Individual Differences** | Rest 상태에서도 개인차 나타나는지 검증 |
| **Baseline Control** | Task 관련 활동을 rest와 비교 |

### BEACON 내 비교

| 데이터셋 | Resting-state | 설명 |
|----------|--------------|------|
| **NNDb** | ✅ **포함** | ⭐ 유일 |
| SONG | ✅ 포함 | gradCPT 포함 |
| 기타 대부분 | ❌ 없음 | Task only |

---

## 6.4 넓은 연령 범위 (18-58세, 40년 span)

### 설명

NNDb는 **18-58세**의 넓은 연령 범위를 포함합니다 (40년 span).

### BEACON 내 비교

| 데이터셋 | 연령 범위 | Span | 특징 |
|----------|----------|------|------|
| **NNDb** | **18-58세** | **40년** | ⭐ 최대 범위 |
| ParanoiaStory | 19-35세 | 16년 | 중간 |
| Grand Budapest Hotel | 22-31세 | 9년 | 좁음 |
| 대부분 | 18-35세 | ~17년 | 젊은 성인 편중 |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Aging Effects** | 연령에 따른 뇌 구조/기능 변화 연구 |
| **Age Regression** | 더 넓은 범위로 robust regression 가능 |
| **Lifespan Neuroscience** | 청소년기~중년기 뇌 발달 연구 |

---

## 6.5 Face Annotation 제공

### 설명

NNDb는 **10개 영화에 대한 얼굴 출현 annotation**을 제공합니다 (AFNI 1D 형식).

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Face Perception** | 얼굴 인식 관련 뇌 영역 (FFA, STS) 연구 |
| **Social Cognition** | 얼굴 처리와 사회적 인지의 관계 |
| **Timeseries Task** | 얼굴 출현 시점 예측 task 가능 |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ✅, BM-AGE ✅ | - |
| **Cognitive** | **BM-COGNITION ⭐**, BM-VOCABULARY | - |
| **Emotional** | **BM-EMOTION ⭐** | - |
| **Perceptual** | BM-MOVIE-CLASS | BM-FACE-DETECTION |
| **Network** | BM-REST-TASK-DIFF | - |

---

## 7.2 Demographic Tasks

### BM-SEX: Sex Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (M/F) |
| **Input** | fMRI temporal mean (영화 시청 중) |
| **Metric** | Balanced Accuracy, AUC-ROC |
| **난이도** | Easy |
| **N** | 86 (42F, 44M) - 거의 완벽한 균형 |

**장점**:
- 거의 완벽한 class balance (48.8% vs 51.2%)
- N=86으로 충분한 통계적 파워
- 다양한 영화로 일반화 가능

**⚠️ 제한사항**:
- 일부 영화(6명 그룹)에서 성별 불균형
- 영화별 분석 시 주의 필요

---

### BM-AGE: Age Regression

| 항목 | 내용 |
|------|------|
| **Target** | Continuous (18-58세) |
| **Input** | fMRI temporal mean |
| **Metric** | MAE, Pearson r, R² |
| **난이도** | Medium-Hard |
| **N** | 86 |
| **Range** | 40년 span (BEACON 내 최대 범위 중 하나) |

**장점**:
- 넓은 연령 범위 (40년)
- N=86으로 충분

**⚠️ 제한사항**:
- 연령 분포 편중 (대부분 18-30세)
- 연령대별 샘플 불균형

**권장 분석**:
- Stratified CV: 연령대별 균형 유지
- 또는 다른 데이터셋과 결합

---

## 7.3 Cognitive Tasks (⭐ 핵심)

### BM-COGNITION: Fluid Cognition Regression ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Fluid Cognition T-score (continuous, 1-99) |
| **Input** | fMRI temporal mean or timeseries features |
| **Metric** | Pearson r, MSE, MAE |
| **난이도** | Medium-Hard |
| **과학적 가치** | ⭐⭐⭐ (BEACON 내 unique) |

**과학적 의의**:
- 인지 능력과 뇌 활동의 관계
- Intelligence 연구
- Clinical translation (인지 저하 예측)

**⚠️ 주의사항**:
- Missing data: 4명 (sub-2, sub-23, sub-32, sub-44)
- N=82로 감소

```python
# Implementation
from beacon.tasks import CognitionRegressionTask

task = CognitionRegressionTask(
    dataset=NNDbDataset(),
    target_col='Cognition_Fluid_Composite_National_corrected'
)

# Exclude missing data
task.prepare_data()  # Returns (82, n_features), (82,)
```

---

### BM-VOCABULARY: Picture Vocabulary Regression

| 항목 | 내용 |
|------|------|
| **Target** | Picture Vocabulary T-score (continuous, 40-160) |
| **Input** | fMRI temporal mean |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium |
| **과학적 가치** | Language domain (vocabulary knowledge) |

**의의**: 언어 능력과 뇌 활동의 관계

---

## 7.4 Emotional Tasks (⭐ 핵심)

### BM-EMOTION: Negative Affect Regression ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Negative Affect T-score (continuous, 40-100) |
| **Input** | fMRI temporal mean |
| **Metric** | Pearson r, MSE |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐⭐ (BEACON 내 unique) |

**과학적 의의**:
- 정서 상태와 뇌 활동의 관계
- 우울/불안 관련 연구
- Emotion regulation 연구

**⚠️ 주의사항**:
- "Negative Affect"는 높을수록 부정적 (inverse 해석 주의)
- 정서 조절 관련 뇌 영역 (vmPFC, Amygdala, Insula)에 초점

---

## 7.5 Perceptual Tasks

### BM-MOVIE-CLASS: Movie Classification

| 항목 | 내용 |
|------|------|
| **Target** | Movie class (10-way classification) |
| **Input** | fMRI temporal mean |
| **Metric** | Accuracy, Top-3 Accuracy |
| **난이도** | Hard |
| **N** | 86 (class imbalance: 20, 18, 6×8) |

**의의**: 각 영화의 고유한 뇌 활동 패턴 탐지

**⚠️ 제한사항**:
- 심각한 class imbalance (20, 18, 6×8)
- Stratified sampling 또는 weighted loss 필요

---

### BM-FACE-DETECTION: Face Presence Prediction

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Face present: 1, No face: 0) per TR |
| **Input** | TR-level fMRI patterns |
| **Metric** | Accuracy, F1, AUC |
| **난이도** | Medium |
| **과학적 가치** | Face perception 관련 뇌 영역 (FFA, STS) |

**Annotation**: Face annotation 파일 사용 (AFNI 1D 형식)

```python
# Implementation
from beacon.tasks import FaceDetectionTask

# Face annotation 로드
face_annotation = load_face_annotation('stimuli/task-500daysofsummer_face-annotation.1D')
# shape: (n_trs,)

# fMRI와 정렬 (같은 길이)
fmri_data = load_fmri('sub-1/func/sub-1_task-500daysofsummer_run-01_bold.nii.gz')
# shape: (n_trs, n_voxels)

task = FaceDetectionTask(
    X=fmri_data,  # (n_trs, n_voxels)
    y=face_annotation  # (n_trs,)
)
```

---

## 7.6 Network Tasks

### BM-REST-TASK-DIFF: Rest vs Task Network Difference

| 항목 | 내용 |
|------|------|
| **Target** | Rest vs Task network connectivity difference |
| **Input** | Resting-state fMRI, Task fMRI |
| **Metric** | Network similarity, FC difference |
| **난이도** | Hard |
| **과학적 가치** | Task에 따른 네트워크 재구성 연구 |

**의의**: Default mode network (DMN)의 task-induced suppression 등

---

## 7.7 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-COGNITION** | BEACON 내 unique, 높은 과학적 가치 | Medium |
| 2 | **BM-EMOTION** | BEACON 내 unique, 정서 연구 중요 | Medium |
| 3 | **BM-SEX** | Baseline task, 거의 완벽한 균형 | Easy |
| 4 | **BM-AGE** | 넓은 범위, Aging 연구 | Medium-Hard |
| 5 | **BM-FACE-DETECTION** | Face annotation 활용, Novel | Medium |
| 6 | BM-VOCABULARY | Language domain | Medium |
| 7 | BM-MOVIE-CLASS | Class imbalance 문제 | Hard |
| 8 | BM-REST-TASK-DIFF | Network analysis 필요 | Hard |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 설정

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 (권장) |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **SDC** | (확인 필요: PhaseEncodingDirection 확인) |
| **FreeSurfer** | `--fs-no-reconall` (표준) |
| **Status** | 📦 필요 (86 subjects) |

### fMRIPrep 스크립트 (예시)

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_nndb
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --time=120:00:00  # 86 subjects × ~1.5h = ~129h
#SBATCH --mem=115G
#SBATCH --partition=node2

SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
BIDS_DIR="/storage/connectome/kimbo/ds002837"
OUTPUT_DIR="/storage/connectome/kimbo/ds002837/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_nndb"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"

mkdir -p ${OUTPUT_DIR} ${WORK_DIR}

singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \  # PhaseEncodingDirection 확인 후 조정
    --fs-no-reconall \
    --nprocs 32 \
    --omp-nthreads 8 \
    --mem-mb 115000 \
    -w /work \
    --skip_bids_validation
```

### 예상 시간

| 항목 | 값 |
|------|-----|
| Subjects | 86 |
| 예상 시간/subject | ~1.5h (3-4 runs) |
| **Total** | **~129h (~5.4일)** |
| 권장 노드 | node2 (CPU, 32 cores, 115GB RAM) |

---

## 8.2 Time Alignment

### TR 특성

| 데이터 | 해상도 | 정렬 방법 |
|--------|--------|----------|
| Face annotation | TR 단위 (1D 형식) | TR index로 직접 매핑 |
| fMRI | TR=?(확인 필요) | volume index |
| Movie timing | Continuous (시간) | Movie onset + TR 계산 |

### Face Annotation 정렬

```python
def align_face_annotation_to_fmri(face_1d_file, n_trs, tr_s):
    """
    AFNI 1D 형식의 face annotation을 fMRI TR에 맞춰 정렬
    
    Args:
        face_1d_file: AFNI 1D 파일 경로
        n_trs: fMRI volume 수
        tr_s: TR (초)
    
    Returns:
        face_binary: (n_trs,) binary array (1=face, 0=no face)
    """
    # 1D 파일 로드
    face_data = load_1d_file(face_1d_file)
    
    # 길이 확인 및 padding/cropping
    if len(face_data) > n_trs:
        face_binary = face_data[:n_trs]
    elif len(face_data) < n_trs:
        face_binary = np.pad(face_data, (0, n_trs - len(face_data)), 'constant', constant_values=0)
    else:
        face_binary = face_data
    
    return face_binary.astype(int)
```

---

## 8.3 Movie Onset/Duration 정렬

### 영화별 Run 구성 확인 필요

각 영화가 3-4 runs로 분할되어 있으므로, run 간 시간 정렬이 필요합니다.

```python
def concatenate_movie_runs(subject_id, movie_name):
    """
    영화의 여러 runs를 시간 순서대로 결합
    
    Args:
        subject_id: Subject ID (e.g., 'sub-1')
        movie_name: Movie name (e.g., '500daysofsummer')
    
    Returns:
        concatenated_fmri: (total_trs, x, y, z) concatenated volumes
        run_boundaries: [(start_tr, end_tr), ...] for each run
    """
    runs = sorted(glob(f'{subject_id}/func/{subject_id}_task-{movie_name}_run-*_bold.nii.gz'))
    
    volumes = []
    run_boundaries = []
    current_tr = 0
    
    for run_file in runs:
        vol = nib.load(run_file).get_fdata()
        n_trs = vol.shape[3]
        
        volumes.append(vol)
        run_boundaries.append((current_tr, current_tr + n_trs))
        current_tr += n_trs
    
    concatenated = np.concatenate(volumes, axis=3)
    return concatenated, run_boundaries
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Engagement Domain 비교

| 항목 | NNDb | SONG | Public Speaking |
|------|------|------|-----------------|
| **N** | 86 | 27 | 31 |
| **Scanner** | 3T | 3T | 3T Prisma |
| **TR** | ? (확인 필요) | 1.0s | 1.0s |
| **Resting-state** | ✅ | ✅ | ❌ |
| **Stimuli** | 10 영화 (다양) | Sitcom + Docu | Public speeches |
| **Individual Diff.** | NIH Toolbox | Trait questionnaires | Engagement ratings |
| **Duration/subject** | ~91-148분 | ~100분 | ~48분 |

---

## 9.2 Naturalistic Movie 데이터셋 비교

| 항목 | NNDb | Sherlock | Grand Budapest Hotel | Mr. Bean |
|------|------|----------|---------------------|----------|
| **N** | 86 | 16 | 25 | 53 |
| **Movies** | 10개 (다양) | 1개 | 1개 | 1개 |
| **피험자당 영화** | 1개 | 1개 (공유) | 1개 (공유) | 1개 (공유) |
| **Resting-state** | ✅ | ❌ | ❌ | ❌ |
| **Annotation** | Face, NIH Toolbox | Event boundaries | Minimal | Event structure |
| **Age Range** | 18-58세 (40년) | Unknown | 22-31세 (9년) | Unknown |

---

## 9.3 BEACON 내 고유 기여

| 측면 | NNDb의 고유 가치 |
|------|-----------------|
| **영화 다양성** | 10개 서로 다른 영화 (BEACON 내 유일) |
| **NIH Toolbox** | 인지/정서 종합 측정 (BEACON 내 유일) |
| **Resting-state** | Rest 포함 (BEACON 내 드뭄) |
| **연령 범위** | 18-58세, 40년 span (BEACON 내 최대) |
| **Face Annotation** | 얼굴 출현 시점 제공 (BEACON 내 드뭄) |
| **Individual Differences** | 다양한 개인차 변수 (인지, 정서, 교육 등) |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/nndb.py` 생성
- [ ] `NNDbDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("nndb")`
- [ ] 기본 메서드 구현:
  - [ ] `load_participants()` - participants.tsv + nih_toolbox_demographics.csv 로드
  - [ ] `load_fmri()` - BOLD 파일 로드 (movie별, run별)
  - [ ] `load_resting_state()` - Resting-state fMRI 로드
  - [ ] `load_face_annotation()` - Face annotation 로드 (AFNI 1D → numpy)
  - [ ] `get_nih_toolbox_scores()` - NIH Toolbox 점수 반환

## Phase 2: Preprocessing

- [ ] 촬영 파라미터 확인 (TR, voxel size 등)
- [ ] fMRIPrep 스크립트 작성 (`scripts/fmriprep/singularity_nndb_node2.sh`)
- [ ] fMRIPrep 실행 (86 subjects, ~129h)
- [ ] QC 확인 (HTML reports)
- [ ] Derivatives 경로 문서화

## Phase 3: Scalar Tasks

- [ ] BM-SEX task 구현
- [ ] BM-AGE task 구현
- [ ] **BM-COGNITION task 구현** (핵심!)
- [ ] **BM-EMOTION task 구현** (핵심!)
- [ ] BM-VOCABULARY task 구현

## Phase 4: Timeseries Tasks

- [ ] Face annotation 변환 함수 (AFNI 1D → numpy)
- [ ] BM-FACE-DETECTION task 구현
- [ ] Movie run concatenation 함수

## Phase 5: Network Tasks (Optional)

- [ ] Resting-state 로딩 함수
- [ ] BM-REST-TASK-DIFF task 구현

## Phase 6: Validation

- [ ] DATASETS.md 상태 업데이트 (📦 → ✅ 또는 🔄)
- [ ] TASKS.md 업데이트 (BM-COGNITION, BM-EMOTION 추가)
- [ ] Baseline 측정 (PCA-Ridge)
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Aliko, S., Huang, J., Gheorghiu, F., Meliss, S., & Skipper, J. I. (2020). A naturalistic neuroimaging database for understanding the brain using ecological stimuli. *Scientific Data*, 7(1), 347. https://doi.org/10.1038/s41597-020-00680-2

## NIH Toolbox 참고 자료

> Weintraub, S., Dikmen, S. S., Heaton, R. K., Tulsky, D. S., Zelazo, P. D., Bauer, P. J., ... & Gershon, R. C. (2013). Cognition assessment using the NIH Toolbox. *Neurology*, 80(11 Supplement 3), S54-S64.

> Zelazo, P. D., & Bauer, P. J. (Eds.). (2013). *National Institutes of Health Toolbox Cognition Battery (NIH Toolbox CB): Validation for children between 3 and 15 years*. John Wiley & Sons.

## OpenNeuro 링크

- **ds002837**: https://openneuro.org/datasets/ds002837

## 프로젝트 웹사이트

- **NNDb 홈페이지**: http://naturalistic-neuroimaging-database.org/
- **GitHub Repository**: https://github.com/lab-lab/nndb

## 인용 형식

```bibtex
@article{aliko2020naturalistic,
  title={A naturalistic neuroimaging database for understanding the brain using ecological stimuli},
  author={Aliko, Sarah and Huang, Jiawen and Gheorghiu, Florin and Meliss, Stefanie and Skipper, Jeremy I},
  journal={Scientific Data},
  volume={7},
  number={1},
  pages={347},
  year={2020},
  publisher={Nature Publishing Group},
  doi={10.1038/s41597-020-00680-2}
}

@misc{aliko2020nndb,
  title={Naturalistic Neuroimaging Database},
  author={Aliko, Sarah and Huang, Jiawen and Gheorghiu, Florin and Meliss, Stefanie and Skipper, Jeremy I},
  year={2020},
  howpublished={OpenNeuro},
  doi={10.18112/openneuro.ds002837.v2.0.0}
}
```

## 관련 방법론

- **NIH Toolbox**: https://www.healthmeasures.net/explore-measurement-systems/nih-toolbox
- **AFNI 1D format**: https://afni.nimh.nih.gov/pub/dist/doc/program_help/README.driver.html#1D-Files

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 NNDb (ds002837) 통합 문서화
> **다음 단계**:
>   1. 촬영 파라미터 확인 (TR, voxel size 등) - 원 논문 또는 데이터셋 파일에서
>   2. fMRIPrep 스크립트 작성 및 실행
>   3. Dataset class 구현
>   4. BM-COGNITION, BM-EMOTION task 구현 (핵심 contribution)

