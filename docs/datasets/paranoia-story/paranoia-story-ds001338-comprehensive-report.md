# ParanoiaStory Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds001338
> **DOI**: doi:10.18112/openneuro.ds001338.v1.0.0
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
| **Dataset Name** | ParanoiaStory |
| **OpenNeuro ID** | [ds001338](https://openneuro.org/datasets/ds001338) |
| **DOI** | [10.18112/openneuro.ds001338.v1.0.0](https://doi.org/10.18112/openneuro.ds001338.v1.0.0) |
| **License** | CC BY-NC 4.0 (Creative Commons Attribution-NonCommercial) |
| **N (Subjects)** | 22 (11F, 11M) |
| **Age Range** | 19-35세 (mean: 27.0 ± 4.4) |
| **Language** | English |
| **Scanner** | 3T Siemens TimTrio |
| **TR** | 1000ms (1.0s) |
| **TE** | 30ms |
| **Flip Angle** | 60° |
| **Voxel Size** | 2.0mm isotropic |
| **Slices** | 60 (multiband factor 4) |
| **Runs** | 3 story runs (no rest) |
| **Duration** | ~22min (8:46 + 7:32 + 5:32) |
| **Preprocessing** | 📦 Raw (fMRIPrep 필요) |
| **Storage** | ~6.8 GB (raw) |
| **BIDS Version** | 1.0.1 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds001338/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds001338/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds001338/sub-*/anat/` |
| **Derivatives** | ❌ 없음 (fMRIPrep 필요) |
| **Stimuli** | `/storage/connectome/kimbo/ds001338/stimuli/` |
| **Scanner Params** | `/storage/connectome/kimbo/ds001338/other_files/SIEMENS_scan_parameters.pdf` |

### Stimuli 파일 목록

| 파일 | 크기 | 설명 |
|------|------|------|
| `story1_audio.wav` | 44 MB | Part 1 오디오 (8:46) |
| `story2_audio.wav` | 38 MB | Part 2 오디오 (7:32) |
| `story3_audio.wav` | 28 MB | Part 3 오디오 (5:32) |
| `story_fulltext.txt` | 20 KB | 전체 스토리 텍스트 |
| `story_fulltext.docx` | 39 KB | 전체 스토리 (Word) |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | ParanoiaStory | 다른 데이터셋 |
|------|--------------|--------------|
| **Paranoia Trait Score** | ⭐ GPTS-A (16-40) | ❌ 없음 |
| **성별 균형** | 완벽 (11F:11M = 1:1) | 대부분 불균형 |
| **의도적 모호성** | ⭐ 사회적 신뢰/의심 유발 | 일반적 narrative |
| **ISC 연구 설계** | 개인차 → 뇌 동기화 차이 | 일반적 ISC |
| **Fast TR** | 1.0s | LPP 2.0s, Sherlock 1.5s |

### 과학적 독창성

이 데이터셋은 **paranoia의 신경학적 기전**을 연구하기 위해 설계되었습니다:

1. **Ambiguous Social Narrative**: 의도적으로 모호한 사회적 상황(신뢰 vs 의심)을 포함
2. **Individual Differences**: GPTS-A score로 측정된 paranoia 성향과 뇌 활동의 관계 연구
3. **Theory of Mind (ToM)**: 타인의 의도를 추론하는 뇌 영역(TPJ, mPFC)에서 개인차 발견

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

**연구 질문**: "동일한 모호한 사회적 상황에서 사람들은 왜 다르게 해석하는가?"

- **Paranoia**는 타인이 자신에게 해를 끼치려 한다는 불합리한 믿음
- 일반 인구에서도 연속체로 존재 (임상적 paranoia ↔ 정상 범위)
- **핵심 가설**: 높은 trait paranoia를 가진 사람들은 모호한 사회적 정보를 처리할 때 "mentalizing" 뇌 영역에서 다른 활동 패턴을 보일 것

**BEACON 활용 가치**:
- **BM-PARANOIA**: Trait-level 심리 특성 예측 (continuous regression)
- **BM-SEX**: 완벽한 성별 균형 (11:11)으로 baseline task에 이상적
- **Social Cognition**: ToM 관련 뇌 영역 연구의 ground truth

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Emily S. Finn | Yale University → Dartmouth College (현재) |
| **교신저자** | R. Todd Constable | Yale School of Medicine |
| **공동저자** | Philip R. Corlett | Yale School of Medicine |
| **공동저자** | Gang Chen | NIMH |
| **공동저자** | Peter A. Bandettini | NIMH |

### 윤리 승인

| 승인 기관 | 내용 |
|----------|------|
| Yale Human Investigation Committee | IRB 승인 |
| 모든 참가자 | 서면 동의 |

---

## 2.3 실험 설계

### Run 구성

| Run | Task | Volumes | Duration | 내용 |
|-----|------|---------|----------|------|
| run-1 | story1 | 526 | 8:46 | Part 1: 의사 Carmen의 페루 도착 |
| run-2 | story2 | 452 | 7:32 | Part 2: 클리닉 생활, 이상한 열병 |
| run-3 | story3 | 332 | 5:32 | Part 3: Alba의 병, 의심과 결정 |
| **Total** | - | **1,310** | **21:50** | - |

### 실험 절차

```
1주 전: 행동 측정 방문
├─ GPTS (Green Paranoid Thoughts Scale) 설문
├─ 인지 과제 수행
└─ Demographics 수집

스캔 당일:
├─ T1w 구조 영상 촬영
├─ Story Part 1 청취 (8:46)
├─ Story Part 2 청취 (7:32)
├─ Story Part 3 청취 (5:32)
└─ Post-narrative 질문 응답 (free speech + multiple choice)
```

### 설계 의도

- **1주 간격**: Demand characteristics와 priming effect 최소화
- **3 parts**: 휴식 없이 연속적 narrative → 몰입도 유지
- **Post-narrative 평가**: 스토리 해석의 개인차 측정

---

## 2.4 자극 정보: "The Amazon Clinic"

| 항목 | 내용 |
|------|------|
| **장르** | Original fiction (E.S. Finn 작성) |
| **언어** | English |
| **형식** | Pre-recorded audio narration |
| **Duration** | 21분 50초 |
| **라이선스** | CC BY-NC 4.0 |

### 스토리 개요

**주인공**: Dr. Carmen Reed (시카고 의사)

**줄거리**:
1. **Part 1 (8:46)**: Carmen은 동창 Dr. Torreson의 이메일을 받고 페루 아마존 정글의 외딴 클리닉으로 떠남. 낯선 환경에 도착해 Juan을 만남.

2. **Part 2 (7:32)**: 클리닉에서 환자들을 치료하며 Alba라는 소녀와 친해짐. 이상한 열병 환자들이 나타나기 시작. Juan이 Carmen의 휴대폰을 "불법 벌목 신고"를 위해 빌려감.

3. **Part 3 (5:32)**: Alba가 열병에 걸린 것을 발견. Juan이 Alba의 아버지였음이 밝혀짐. Carmen은 고립된 상황에서 머물지 떠날지 고민함.

### 의도된 모호성 (Ambiguity Points)

| 순간 | 선의적 해석 | 편집증적 해석 |
|------|------------|--------------|
| Dr. Torreson 이메일 | 진정한 도움 요청 | 계획된 유인 |
| 의료품 미도착 | 물류 문제 | 의도적 방치 |
| Juan의 휴대폰 요청 | 정당한 필요 | 고립시키려는 의도 |
| Alba의 방문 | 순수한 친절 | 감시/감염 의도 |
| 열병 환자들 | 우연한 발생 | Carmen을 위한 실험 |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens TimTrio 3T |
| **Coil** | (PDF 참조) |
| **Institution** | Yale Magnetic Resonance Research Center |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **TR** | 1000ms |
| **TE** | 30ms |
| **Flip Angle** | 60° |
| **Voxel Size** | 2.0 × 2.0 × 2.0 mm |
| **Matrix** | 110 × 110 |
| **FOV** | 220 × 220 mm |
| **Slices** | 60 |
| **Multiband Factor** | 4 |
| **Bandwidth** | 1976 Hz/pixel |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE |
| **TR** | 2400ms |
| **TE** | 1.9ms |
| **Flip Angle** | 8° |
| **Voxel Size** | 1.0 × 1.0 × 1.0 mm |
| **Slices** | 208 (sagittal) |
| **Matrix** | 256 × 256 |
| **FOV** | 256mm |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 22명 |
| **성별** | Female 11명 (50%), Male 11명 (50%) |
| **연령** | 19-35세 (mean: 27.0, std: 4.4) |
| **언어** | 영어 모국어 화자 |
| **손잡이** | 전원 오른손잡이 |

### 포함 기준

- 오른손잡이
- 영어 모국어 화자
- 신경학적 병력 없음
- 정신작용 약물 복용 없음

### 제외 기준

- 원 연구에서 1명 제외 (과도한 head motion + 마지막 부분에서 수면)
- → OpenNeuro 데이터에는 22명 모두 포함

---

## 3.2 성별 분포 분석

```
Female (F): 11명 (50.0%)
Male (M):   11명 (50.0%)
──────────────────────────
Ratio:      1.00:1 (완벽한 균형)
```

### BM-SEX Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| 균형 | ✅ **완벽** | 11:11 완벽한 1:1 비율 |
| N | ⚠️ 소규모 | 22명 (통계적 파워 제한) |
| **최종 평가** | ✅ 가능 | Baseline task로 적합 |

---

## 3.3 연령 분포 분석

```
Min:  19세
Max:  35세
Mean: 27.0세
Std:  4.4세
Range: 16년
```

### participants.tsv 상세

| participant_id | age | sex | gptsa_score |
|----------------|-----|-----|-------------|
| sub-tb2994 | 27 | M | 22 |
| sub-tb3132 | 28 | F | 16 |
| sub-tb3240 | 25 | M | 18 |
| sub-tb3279 | 20 | M | 20 |
| sub-tb3512 | 34 | M | 18 |
| sub-tb3592 | 25 | F | 18 |
| sub-tb3602 | 23 | F | 19 |
| sub-tb3626 | 32 | M | 38 |
| sub-tb3646 | 24 | M | 17 |
| sub-tb3744 | 27 | F | 23 |
| sub-tb3757 | 29 | F | 24 |
| sub-tb3784 | 30 | F | 40 |
| sub-tb3810 | 29 | M | 17 |
| sub-tb3846 | 22 | M | 20 |
| sub-tb3858 | 23 | F | 17 |
| sub-tb3920 | 23 | M | 21 |
| sub-tb3929 | 34 | F | 16 |
| sub-tb3964 | 27 | M | 19 |
| sub-tb3977 | 19 | F | 18 |
| sub-tb4450 | 35 | F | 16 |
| sub-tb4547 | 28 | M | 19 |
| sub-tb4572 | 29 | F | 18 |

### BM-AGE Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| Range | ⚠️ 보통 | 16년 span (19-35세) |
| Distribution | ⚠️ 젊은 성인 편중 | mean 27세 |
| N | ⚠️ 소규모 | 22명 |
| **최종 평가** | ⚠️ 제한적 | 좁은 연령대로 regression 어려움 |

---

## 3.4 GPTS-A Score 분포 (핵심 변수!)

```
Min:  16
Max:  40
Mean: 20.6
Std:  6.3
```

### Score 분포

```
Low paranoia (≤18):  11명 (50%)
  Scores: 16, 16, 16, 16, 17, 17, 17, 18, 18, 18, 18

High paranoia (≥19): 11명 (50%)
  Scores: 19, 19, 19, 20, 20, 21, 22, 23, 24, 38, 40
```

### GPTS-A Scale 정보

| 항목 | 내용 |
|------|------|
| **Full Name** | Green Paranoid Thoughts Scale - Subscale A |
| **측정 대상** | Social reference (타인이 나를 주목한다는 믿음) |
| **문항 수** | 16문항 |
| **점수 범위** | 16-80 (각 문항 1-5점) |
| **본 연구 범위** | 16-40 (건강한 인구) |

### BM-PARANOIA Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| 변수 유형 | ✅ Continuous | Regression 가능 |
| 분포 | ✅ Balanced | 50% high / 50% low |
| 고유성 | ⭐ **Unique** | BEACON 내 유일한 paranoia 측정 |
| **최종 평가** | ⭐ **핵심 Task** | 이 데이터셋의 주요 contribution |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds001338/
├── sub-tb2994/ ~ sub-tb4572/ (22 subjects)
│   ├── anat/
│   │   └── sub-*_T1w.nii.gz
│   └── func/
│       ├── sub-*_task-story1_bold.nii.gz
│       ├── sub-*_task-story2_bold.nii.gz
│       └── sub-*_task-story3_bold.nii.gz
├── stimuli/
│   ├── story1_audio.wav
│   ├── story2_audio.wav
│   ├── story3_audio.wav
│   ├── story_fulltext.txt
│   └── story_fulltext.docx
├── other_files/
│   └── SIEMENS_scan_parameters.pdf
├── participants.tsv
├── dataset_description.json
├── README
└── CHANGES
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | 22 | 22 | ✅ |
| T1w per subject | 1 | 1 | ✅ |
| BOLD runs per subject | 3 | 3 | ✅ |
| **Total T1w files** | 22 | 22 | ✅ |
| **Total BOLD files** | 66 | 66 | ✅ |

### BOLD 파일 검증

| Run | Volumes | Duration | Status |
|-----|---------|----------|--------|
| story1 | 526 | 8:46 | ✅ |
| story2 | 452 | 7:32 | ✅ |
| story3 | 332 | 5:32 | ✅ |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | N/A | ❌ 없음 |
| **Output Space** | N/A | ❌ |
| **Subjects** | 0/22 | ❌ |

⚠️ **fMRIPrep 전처리 필요**

---

## 4.4 JSON Sidecar 상태

| 항목 | Status | 참고 |
|------|--------|------|
| BOLD JSON | ❌ 없음 | NIfTI 헤더에서 파라미터 추출 가능 |
| T1w JSON | ❌ 없음 | - |
| PhaseEncodingDirection | ❌ 없음 | `--use-syn-sdc` 필요 |

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data (전체) | ~6.8 GB |
| Derivatives (예상) | ~5 GB |
| **Total (예상)** | **~12 GB** |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 GPTS-A Score (participants.tsv)

### 데이터 구조

```csv
participant_id	age	sex	gptsa_score
sub-tb2994	27	M	22
sub-tb3132	28	F	16
...
```

### 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `participant_id` | string | - | BIDS subject ID |
| `age` | int | years | 나이 |
| `sex` | string | M/F | 생물학적 성별 |
| `gptsa_score` | int | 16-80 | GPTS subscale A score |

### 기술 통계

| 통계량 | age | gptsa_score |
|--------|-----|-------------|
| Count | 22 | 22 |
| Mean | 27.0 | 20.6 |
| Std | 4.4 | 6.3 |
| Min | 19 | 16 |
| 25% | 23 | 17 |
| 50% | 27 | 18.5 |
| 75% | 29 | 21 |
| Max | 35 | 40 |

### 과학적 의미

**GPTS-A (Green Paranoid Thoughts Scale - Subscale A)**:
- **Social Reference**: 타인이 자신을 주목/관찰한다는 믿음 측정
- **연속체 접근**: 정상 인구에서도 paranoid thinking의 연속적 분포 가정
- **임상적 가치**: Psychosis prodrome 연구에서 중요한 marker

### BEACON Task 변환

```python
# BM-PARANOIA: GPTS-A score regression
from beacon.tasks import ParanoiaRegressionTask

task = ParanoiaRegressionTask(dataset)
X_train, y_train, X_test, y_test = task.prepare_data()
# y: continuous GPTS-A score (16-40)

# BM-PARANOIA-CLASS: Binary classification (optional)
# Low (≤18) vs High (≥19) - median split
```

---

## 5.2 Stimulus Text (story_fulltext.txt)

### 데이터 구조

- 총 **~4,500 words**
- 3 parts (separated by `---RUN BREAK---`)
- Rich narrative with embedded social ambiguity

### Part 분할

| Part | Word Count (approx) | Ambiguous Moments |
|------|---------------------|-------------------|
| Part 1 | ~1,500 | 1-2 (arrival, unknown contact) |
| Part 2 | ~1,800 | 3-4 (fever, phone request) |
| Part 3 | ~1,200 | 2-3 (Alba's illness, isolation) |

### 잠재적 Annotation 생성

현재 제공되지 않지만 생성 가능한 annotation:

| Annotation | 생성 방법 | 용도 |
|------------|----------|------|
| Word timestamps | Forced alignment (Gentle/MFA) | Semantic encoding |
| Ambiguity ratings | Human annotation | Event-based analysis |
| Character mentions | NLP extraction | Social network analysis |
| Emotional valence | Sentiment analysis | Affective tracking |

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 Paranoia as Individual Difference Variable

### 설명

이 데이터셋은 **trait-level paranoia**를 개인차 변수로 포함한 **유일한** BEACON 데이터셋입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Novel Task** | BM-PARANOIA - 기존 BEACON에 없는 심리 특성 예측 |
| **Clinical Relevance** | Psychosis spectrum 연구의 translational value |
| **Social Cognition** | ToM 관련 개인차 연구의 ground truth |

### 기존 연구 발견 (Finn et al. 2018)

- High paranoia 그룹: TPJ, mPFC, precuneus에서 다른 ISC 패턴
- 모호한 순간에서 "mentalizing" 영역 활동 증가
- 같은 자극에 대해 다른 neural interpretation

---

## 6.2 Purposefully Ambiguous Narrative

### 설명

스토리는 의도적으로 **사회적 신뢰 vs 의심**의 해석이 가능하도록 설계되었습니다.

**예시 - Juan의 휴대폰 요청**:
> "I need to take your cell phone... to report loggers."

- **선의적 해석**: 불법 벌목 신고를 위한 정당한 필요
- **편집증적 해석**: Carmen을 고립시키고 외부 연락을 차단하려는 의도

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Event-level Analysis** | 특정 모호한 순간에서 뇌 반응 분석 가능 |
| **ISC Contrast** | High vs Low paranoia 그룹 간 synchrony 비교 |
| **Ecological Validity** | 실제 사회적 상황에서의 해석 차이 연구 |

---

## 6.3 Perfect Sex Balance

### 설명

22명 중 11F:11M으로 **완벽한 1:1 성별 균형**을 갖춘 희귀한 데이터셋입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **BM-SEX Baseline** | Class imbalance 문제 없음 |
| **Unbiased Training** | 모델이 성별 특정 패턴 학습 가능 |
| **Small N Mitigation** | 균형으로 인해 22명으로도 유의미한 분류 가능 |

---

## 6.4 Fast TR (1.0s) with Multiband

### 설명

Multiband factor 4로 **TR 1.0s**를 달성하여 높은 시간 해상도를 제공합니다.

### BEACON 내 비교

| Dataset | TR | Multiband |
|---------|-----|-----------|
| **ParanoiaStory** | **1.0s** | **4** |
| SONG | 1.0s | ? |
| Mr. Bean | 1.0s | ? |
| Sherlock | 1.5s | - |
| LPP | 2.0s | - |
| UT Austin NL | 2.0s | 2 |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Temporal Resolution** | 빠른 neural dynamics 포착 |
| **HRF Modeling** | 더 정확한 hemodynamic response 추정 |
| **Event Analysis** | 짧은 event도 분석 가능 |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ✅, BM-AGE ⚠️ | - |
| **Psychological** | **BM-PARANOIA ⭐** | - |
| **Social Cognition** | BM-PARANOIA-CLASS | BM-AMBIGUITY* |

*: annotation 생성 필요

---

## 7.2 Demographic Tasks

### BM-SEX: Sex Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (M/F) |
| **Input** | fMRI temporal mean (3 runs concatenated) |
| **Metric** | Balanced Accuracy, AUC |
| **난이도** | Easy |
| **N** | 22 (11F, 11M) |

**장점**:
- 완벽한 class balance
- Fast TR로 풍부한 temporal 정보
- 3 runs 결합 시 충분한 signal

**제한**:
- N=22로 소규모 → leave-one-out CV 권장

```python
# Implementation
from beacon.tasks import SexClassificationTask

task = SexClassificationTask(
    dataset=ParanoiaStoryDataset(),
    run_aggregation='concat'  # or 'mean'
)
```

---

### BM-AGE: Age Regression

| 항목 | 내용 |
|------|------|
| **Target** | Continuous (19-35) |
| **Input** | fMRI temporal mean |
| **Metric** | MAE, Pearson r |
| **난이도** | Hard (for this dataset) |
| **N** | 22 |

**제한**:
- 좁은 연령 범위 (16년)
- 젊은 성인 편중 (mean 27)
- N=22로 소규모

**권장**: 다른 데이터셋과 결합하여 사용

---

## 7.3 Psychological Tasks

### BM-PARANOIA: Paranoia Trait Regression ⭐

| 항목 | 내용 |
|------|------|
| **Target** | GPTS-A score (continuous, 16-40) |
| **Input** | fMRI temporal mean or timeseries features |
| **Metric** | Pearson r, MSE, MAE |
| **난이도** | Medium-Hard |
| **과학적 가치** | ⭐⭐⭐ (unique in BEACON) |

**과학적 의의**:
- Trait-level 심리 특성과 뇌 활동의 관계
- Social cognition의 개인차 연구
- Clinical translation 가능성 (psychosis spectrum)

```python
# Implementation
from beacon.tasks import ParanoiaRegressionTask

task = ParanoiaRegressionTask(
    dataset=ParanoiaStoryDataset(),
    target_col='gptsa_score'
)

# Model training
model.fit(X_train, y_train)
predictions = model.predict(X_test)

# Evaluation
from beacon.evaluation import pearson_r, mse
print(f"r = {pearson_r(predictions, y_test):.3f}")
```

---

### BM-PARANOIA-CLASS: Paranoia Binary Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Low ≤18 vs High ≥19) |
| **Input** | fMRI temporal mean |
| **Metric** | Balanced Accuracy, AUC |
| **난이도** | Medium |

**장점**:
- Median split으로 완벽한 balance (11:11)
- 원 논문의 분석 방식 재현

**단점**:
- Continuous information 손실

---

## 7.4 Future Tasks (Annotation 생성 필요)

### BM-AMBIGUITY: Ambiguity Tracking

| 항목 | 내용 |
|------|------|
| **Target** | Ambiguity level per TR |
| **필요 작업** | Human annotation of story ambiguity |
| **과학적 가치** | ToM regions activation during uncertainty |

### BM-CHARACTER: Character Mention Detection

| 항목 | 내용 |
|------|------|
| **Target** | Character present/mentioned per TR |
| **필요 작업** | NLP extraction + forced alignment |
| **과학적 가치** | Person-specific neural representations |

---

## 7.5 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-PARANOIA** | 데이터셋의 핵심 contribution | Medium |
| 2 | **BM-SEX** | 완벽한 balance, baseline | Easy |
| 3 | BM-PARANOIA-CLASS | 원 논문 재현 | Easy |
| 4 | BM-AGE | 보조적 task | Easy |
| 5 | BM-AMBIGUITY | Annotation 생성 필요 | Hard |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 설정

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **SDC** | `--use-syn-sdc` (JSON sidecar 없음) |
| **FreeSurfer** | `--fs-no-reconall` |
| **Status** | 📦 필요 |

### fMRIPrep 스크립트

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_paranoia
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --time=48:00:00
#SBATCH --mem=115G
#SBATCH --partition=node2

SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
BIDS_DIR="/storage/connectome/kimbo/ds001338"
OUTPUT_DIR="/storage/connectome/kimbo/ds001338/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_paranoia"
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
    --use-syn-sdc \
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
| Subjects | 22 |
| 예상 시간/subject | ~1.5h |
| **Total** | ~33h |
| 권장 노드 | node2 (CPU) |

---

## 8.2 원 논문의 전처리 (AFNI)

원 연구에서 사용한 AFNI 기반 전처리 (참고용):

1. **Despiking**: 스파이크 제거
2. **Motion correction**: Head motion 보정
3. **Affine alignment**: 개인 T1w에 정합
4. **Nonlinear registration**: Talairach template
5. **Smoothing**: 5mm FWHM Gaussian
6. **Nuisance regression**:
   - Ventricle (principal components)
   - White matter (ANATICOR)
   - Motion (6 parameters + derivatives)
7. **Censoring**: FD ≥ 0.3mm or outlier ≥ 10%

---

## 8.3 Time Alignment

### 자극-뇌 정렬

| 데이터 | 해상도 | 정렬 방법 |
|--------|--------|----------|
| Audio stimulus | continuous | onset time |
| fMRI | TR=1.0s | volume index |

### Story onset 계산

```python
# 각 story는 TR=0에서 시작
# Run 간 별도 acquisition

story1_onset = 0  # Volume 0
story2_onset = 0  # Volume 0 (separate run)
story3_onset = 0  # Volume 0 (separate run)
```

### 잠재적 Word-level Alignment

```bash
# Forced alignment으로 word timestamp 생성 가능
# Gentle 또는 Montreal Forced Aligner 사용
mfa align stimuli/story1_audio.wav \
          stimuli/story_fulltext.txt \
          english_us_arpa \
          output/alignments/
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Audio Narrative 데이터셋 비교

| 항목 | ParanoiaStory | Narratives | LPP | UT Austin NL |
|------|--------------|------------|-----|--------------|
| **N** | 22 | 345 | 112 | 8 |
| **TR** | **1.0s** | 1.5s | 2.0s | 2.0s |
| **Duration** | 22min | 3-56min | 90min | 6-9.5h |
| **Language** | English | English | EN/CN/FR | English |
| **Annotation** | Paranoia score | Word timestamps | Prosody, syntax | Semantic features |
| **Unique** | Trait paranoia | Large N, diversity | Cross-lingual | Per-subject depth |

---

## 9.2 Individual Differences 데이터셋 비교

| 항목 | ParanoiaStory | SONG | NNDb |
|------|--------------|------|------|
| **N** | 22 | 27 | 86 |
| **Ind. Diff. Variable** | **GPTS-A (paranoia)** | Trait questionnaires | NIH Toolbox |
| **Variable Type** | Continuous | Continuous | Categorical + Continuous |
| **Unique** | **Paranoia** | Engagement, RTV | Cognition, Emotion |

---

## 9.3 BEACON 내 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| **Paranoia Trait** | BEACON 내 유일한 paranoia 측정 데이터셋 |
| **Social Ambiguity** | 의도적으로 설계된 모호한 사회적 narrative |
| **Perfect Balance** | 11F:11M 완벽한 성별 균형 |
| **ToM Research** | Theory of Mind 개인차 연구의 ground truth |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/paranoiastory.py` 생성
- [ ] `ParanoiaStoryDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("paranoiastory")`
- [ ] 기본 메서드 구현:
  - [ ] `load_participants()` - participants.tsv 로드
  - [ ] `load_fmri()` - BOLD 파일 로드
  - [ ] `get_paranoia_scores()` - GPTS-A 점수 반환

## Phase 2: Preprocessing

- [ ] fMRIPrep 스크립트 작성 (`scripts/fmriprep/singularity_paranoia_node2.sh`)
- [ ] fMRIPrep 실행 (22 subjects, ~33h)
- [ ] QC 확인 (HTML reports)
- [ ] Derivatives 경로 문서화

## Phase 3: Scalar Tasks

- [ ] BM-SEX task 구현
- [ ] BM-AGE task 구현
- [ ] **BM-PARANOIA task 구현** (핵심!)
- [ ] BM-PARANOIA-CLASS task 구현

## Phase 4: Annotation Generation (Optional)

- [ ] Forced alignment 실행 (word timestamps)
- [ ] Ambiguity annotation 생성 (human rating)
- [ ] Character mention extraction (NLP)

## Phase 5: Validation

- [ ] DATASETS.md 상태 업데이트 (📦 → ✅)
- [ ] TASKS.md에 BM-PARANOIA 추가
- [ ] Baseline 측정 (pca_ridge)
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Finn ES, Corlett PR, Chen G, Bandettini PA, Constable RT. (2018). Trait paranoia shapes inter-subject synchrony in brain activity during an ambiguous social narrative. *Nature Communications*, 9: 2043.
> DOI: [10.1038/s41467-018-04387-2](https://doi.org/10.1038/s41467-018-04387-2)

## GPTS Scale 논문

> Green CEL, Freeman D, Kuipers E, et al. (2008). Measuring ideas of persecution and social reference: the Green et al. Paranoid Thought Scales (GPTS). *Psychological Medicine*, 38(1):101-111.

## ISC Methodology

> Chen G, Shin YW, Taylor PA, et al. (2016). Untangling the relatedness among correlations, part I: Nonparametric approaches to inter-subject correlation analysis at the group level. *NeuroImage*, 142:248-259.

## OpenNeuro 링크

- **ds001338**: https://openneuro.org/datasets/ds001338

## 연구팀 링크

- **Emily S. Finn Lab**: https://thefinnlab.github.io/
- **Yale MRRC**: https://medicine.yale.edu/mrrc/

## 인용 형식

```bibtex
@article{finn2018trait,
  title={Trait paranoia shapes inter-subject synchrony in brain activity
         during an ambiguous social narrative},
  author={Finn, Emily S and Corlett, Philip R and Chen, Gang and
          Bandettini, Peter A and Constable, R Todd},
  journal={Nature Communications},
  volume={9},
  pages={2043},
  year={2018},
  publisher={Nature Publishing Group},
  doi={10.1038/s41467-018-04387-2}
}

@misc{finn2018paranoiastory,
  title={ParanoiaStory},
  author={Finn, Emily S and Corlett, Philip R and Chen, Gang and
          Bandettini, Peter A and Constable, R Todd},
  year={2018},
  howpublished={OpenNeuro},
  doi={10.18112/openneuro.ds001338.v1.0.0}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 ds001338 (ParanoiaStory) 통합 문서화
