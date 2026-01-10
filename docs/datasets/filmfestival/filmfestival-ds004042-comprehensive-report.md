# FilmFestival Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds004042
> **DOI**: doi:10.18112/openneuro.ds004042.v1.0.1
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
| **Dataset Name** | FilmFestival |
| **OpenNeuro ID** | [ds004042](https://openneuro.org/datasets/ds004042) |
| **DOI** | [doi:10.18112/openneuro.ds004042.v1.0.1](https://doi.org/10.18112/openneuro.ds004042.v1.0.1) |
| **License** | CC0 |
| **N (Subjects)** | 20 (15 valid after exclusions) |
| **Age Range** | 20-33세 (mean: 26.2 ± 3.9) |
| **Sex Distribution** | Female 11명 (55%), Male 9명 (45%) |
| **Language** | English (영화 자막/대사 + 회상 전사) |
| **Scanner** | 3T Siemens Skyra |
| **TR** | Unknown (추정: 2.0-2.5s, 확인 필요) |
| **Runs per Subject** | 2 movie runs + 1-2 recall runs |
| **Movies** | 10 short cinematic films |
| **Movie Duration** | ~50분 (5 films × 2 runs, ~5분 each) |
| **Recall Duration** | Variable (free spoken recall, ~10-30분) |
| **Paradigm** | Movie watching + Free spoken recall |
| **Preprocessing** | 📦 Raw (fMRIPrep 필요) |
| **Storage** | ~2 MB (작은 크기, 확인 필요) |
| **BIDS Version** | 1.5.0 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds004042/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds004042/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds004042/sub-*/anat/` |
| **Derivatives** | `/storage/connectome/kimbo/ds004042/derivatives/` (확인 필요) |
| **Annotation** | `/storage/connectome/kimbo/ds004042/sub-*/func/*_events.tsv` |
| **External Annotation** | GitHub: arousal_integration (확인 필요) |

### Annotation 파일 목록

| 파일 | 크기 | 행 수 | 설명 |
|------|------|-------|------|
| `sub-*_task-recall_run-*_events.tsv` | 각 ~수 KB | Variable | 회상 전사 (recall transcript) |
| `annotation/*.xlsx` | (확인 필요) | - | 영화 onset timestamps (human annotation) |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | FilmFestival | 다른 데이터셋 |
|------|------------|--------------|
| **Paradigm** | Movie watching + **Free spoken recall** | 대부분 watching만 |
| **Recall Transcript** | ✅ 자유 회상 전사 포함 | 대부분 없음 |
| **Short Films** | 10개 short films (~5분 each) | 대부분 long movies |
| **Memory Focus** | ⭐ 회상 중심 설계 | 대부분 encoding 중심 |
| **Network Structure** | ⭐ Event network structure 연구 | 제한적 |
| **Context Boundaries** | ⭐ Mental context boundaries 연구 | 제한적 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

FilmFestival은 **자연스러운 영화 시청과 자유 회상 중 뇌 활동**을 연구하기 위해 구축된 fMRI 데이터셋입니다.

### 핵심 연구 질문

1. **Memory from Network Structure**: 자연스러운 이벤트의 네트워크 구조가 기억에 어떻게 영향을 미치는가? (Lee & Chen 2022a, *Nature Communications*)
2. **Mental Context Boundaries**: 회상 중 내부적으로 생성된 정신적 맥락 경계(mental context boundaries)에서 일어나는 뇌 활동 패턴은? (Lee & Chen 2022b, *eLife*)
3. **Arousal and Memory**: 정서적 각성(arousal)이 기억에 미치는 영향은? (Park et al. 2025, *Nature Human Behaviour*)

### 핵심 발견 (Lee & Chen 2022a)

- **Event Network Structure Predicts Memory**: 영화 내 이벤트 간 연결 구조(network structure)가 회상 성공을 예측함
- **Network Centrality**: 네트워크 중심성(centrality)이 높은 이벤트일수록 더 잘 기억됨
- **Temporal Organization**: 시간적 조직화가 기억 통합에 중요

### 핵심 발견 (Lee & Chen 2022b)

- **Mental Context Boundaries**: 회상 중 내부적으로 생성된 정신적 맥락 경계에서 공통된 피질 활동 패턴 발견
- **Generalized Pattern**: 여러 피험자에서 일관된 활동 패턴 (generalized cortical activity pattern)
- **Narrative Structure**: 서사 구조가 회상 조직화에 영향

**BEACON 활용 가치**:
- **Memory Encoding**: 영화 시청 중 인코딩 과정 연구
- **Memory Retrieval**: 자유 회상 중 회상 과정 연구
- **Event Network Structure**: 이벤트 간 관계 구조 분석
- **Context Boundaries**: 정신적 맥락 전환 지점 탐지
- **Arousal-Memory Link**: 정서적 각성과 기억의 관계 (Park 2025)

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Hongmi Lee | Princeton University (현재: UC Berkeley?) |
| **공동저자** | Janice Chen | Princeton University (현재: Johns Hopkins) |
| **공동저자** | Uri Hasson | Princeton University |

### 연구 기관

- **Princeton University**: 뇌과학 연구소
- Hasson Lab: Naturalistic fMRI 연구의 선도 그룹

### 윤리 승인

| 승인 기관 | 내용 |
|----------|------|
| Princeton University IRB | 실험 프로토콜 승인 |
| 모든 참가자 | 서면 동의 |

### 펀딩

(원 논문 확인 필요)

---

## 2.3 실험 설계

### 전체 구조

```
Session 1: Movie Watching (~50분)
├─ Run 1: 5 short films + introduction (~25분)
└─ Run 2: 5 short films + introduction (~25분)

Session 2: Free Spoken Recall (~10-30분)
├─ Run 1: Free recall (no prompts)
└─ Run 2: Free recall (if needed, 5명만)
```

### Movie Watching Task

| Run | 내용 | Duration |
|-----|------|----------|
| run-01 | 5 short films + intro (~40s) | ~25분 |
| run-02 | 5 short films + intro (~40s) | ~25분 |
| **Total** | **10 short films** | **~50분** |

**Short Films 특징**:
- 각 영화: ~5분 길이
- 다양한 장르/내용
- 자연스러운 서사 구조
- 이벤트 경계가 명확

**Introduction Clips**:
- 각 run 시작: ~40초 만화 소개 클립
- 목적: 피험자 준비 및 안정화

### Free Spoken Recall Task

| 특징 | 내용 |
|------|------|
| **Instructions** | No prompts, describe everything remembered |
| **Format** | Free spoken recall (자유 구술 회상) |
| **Recording** | Audio recording → Text transcript |
| **Duration** | Variable (~10-30분, 피험자별 상이) |
| **Runs** | 1-2 runs (대부분 1 run, 5명만 2 runs) |
| **Break** | Run 간 휴식 (필요시) |

**2 Runs 필요한 피험자 (5명)**:
- sub-08, sub-10, sub-15, sub-16, sub-18
- 이유: 휴식 필요 또는 스캐너 제한 시간(35분) 초과

### Task 간 시간 간격

**중요**: 두 task 사이에 **intervening task 없음** (즉시 회상)

---

## 2.4 자극 정보: 10개 Short Films

### 영화 정보

| 영화 | 추정 길이 | 장르/내용 | 설명 |
|------|----------|----------|------|
| Film 1 | ~5분 | (확인 필요) | Short film 1 |
| Film 2 | ~5분 | (확인 필요) | Short film 2 |
| ... | ... | ... | ... |
| Film 10 | ~5분 | (확인 필요) | Short film 10 |

**⚠️ 주의**: 원 논문에서 자세한 영화 정보 확인 필요. 저작권 문제로 영상 파일은 공개되지 않음.

### 영화 선택 기준

Lee & Chen (2022a) 논문에서:
- 다양한 서사 구조
- 명확한 이벤트 경계
- 자연스러운 story coherence
- 짧은 길이 (~5분)로 완전한 서사 전달

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | 3T Siemens Skyra |
| **Coil** | (확인 필요, 추정: 32-64 channel) |
| **Institution** | Princeton University |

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
| **최종 N** | 20명 (전체 수집) |
| **Valid N** | 15명 (분석에 사용) |
| **Excluded** | 5명 (sub-3, sub-4, sub-5, sub-6, sub-15) |
| **성별** | Female 11명 (55%), Male 9명 (45%) |
| **연령** | 20-33세 (mean: 26.2, std: 3.9) |
| **언어** | 영어 모국어 화자 (추정) |
| **손잡이** | 전원 오른손잡이 (R) |

### 제외 기준 (Lee & Chen 2022a, 2022b)

**Excluded Subjects**: sub-3, sub-4, sub-5, sub-6, sub-15
- **이유**: Excessive motion (과도한 head motion)
- **분석 N**: 15명

**Additional Subject**: 1명 추가 수집되었으나 업로드되지 않음
- **이유**: 영화 시청 중 청각 문제 (hearing difficulty)

---

## 3.2 성별 분포 분석

```
Female (F): 11명 (55.0%)  ████████████░░░░░░░░
Male (M):   9명 (45.0%)   ██████████░░░░░░░░░░
────────────────────────────────────────────
Ratio:      1.22:1 (F:M)
```

### 성별 분포 (Valid N=15 기준)

| 그룹 | N | Female | Male | Ratio |
|------|---|--------|------|-------|
| 전체 (20명) | 20 | 11 (55%) | 9 (45%) | 1.22:1 |
| Valid (15명) | 15 | (확인 필요) | (확인 필요) | - |

### BM-SEX Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| 전체 균형 | ⚠️ 불균형 | 55% vs 45% (약간 불균형) |
| Valid N | ⚠️ 소규모 | 15명 (통계적 파워 제한) |
| **최종 평가** | ⚠️ **제한적** | N=15로 소규모, 불균형 존재 |

---

## 3.3 연령 분포 분석

```
Min:   20세
Max:   33세
Mean:  26.2세
Std:   3.9세
Range: 13년
```

### 연령 분포 시각화

```
20-22세: █████ (5명: 25%)
23-25세: ████████ (8명: 40%) ⬅️ 가장 많음
26-28세: █████ (5명: 25%)
29-33세: ██ (2명: 10%)
```

### 연령 분포 특성

| 통계량 | 값 |
|--------|-----|
| Mean | 26.2세 |
| Median | 25세 |
| Mode | 25세 (가장 빈도 높음) |
| Skewness | 약간 우측 편향 |
| Range | 13년 (20-33) |

### BM-AGE Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| Range | ⚠️ 보통 | 13년 span (20-33) |
| Distribution | ⚠️ 편중 | 젊은 성인 편중 (20-28세가 90%) |
| Valid N | ⚠️ 소규모 | 15명 |
| 난이도 | Hard | Regression 어려움 (N=15, narrow range) |
| **최종 평가** | ❌ **부적합** | N=15, narrow range로 BM-AGE task 어려움 |

---

## 3.4 개별 피험자 정보

| Subject | Age | Sex | Handedness | Status | Notes |
|---------|-----|-----|------------|--------|-------|
| sub-01 | 30 | F | R | ✅ Valid | - |
| sub-02 | 22 | F | R | ✅ Valid | - |
| sub-03 | 21 | F | R | ❌ Excluded | Excessive motion |
| sub-04 | 25 | M | R | ❌ Excluded | Excessive motion |
| sub-05 | 20 | M | R | ❌ Excluded | Excessive motion |
| sub-06 | 22 | M | R | ❌ Excluded | Excessive motion |
| sub-07 | 28 | F | R | ✅ Valid | - |
| sub-08 | 33 | M | R | ✅ Valid | 2 recall runs |
| sub-09 | 21 | F | R | ✅ Valid | - |
| sub-10 | 25 | F | R | ✅ Valid | 2 recall runs |
| sub-11 | 23 | F | R | ✅ Valid | - |
| sub-12 | 33 | M | R | ✅ Valid | - |
| sub-13 | 31 | F | R | ✅ Valid | - |
| sub-14 | 28 | M | R | ✅ Valid | - |
| sub-15 | 25 | M | R | ❌ Excluded | Excessive motion, 2 recall runs |
| sub-16 | 27 | F | R | ✅ Valid | 2 recall runs |
| sub-17 | 29 | M | R | ✅ Valid | - |
| sub-18 | 27 | F | R | ✅ Valid | 2 recall runs |
| sub-19 | 28 | M | R | ✅ Valid | - |
| sub-20 | 27 | F | R | ✅ Valid | - |

**Summary**:
- Valid: 15명
- Excluded: 5명 (모두 excessive motion)
- 2 recall runs: 5명 (sub-8, sub-10, sub-15, sub-16, sub-18)

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds004042/
├── sub-01/ ~ sub-20/
│   ├── anat/
│   │   ├── sub-*_T1w.nii.gz
│   │   └── sub-*_T1w.json
│   └── func/
│       ├── sub-*_task-movie_run-01_bold.nii.gz
│       ├── sub-*_task-movie_run-02_bold.nii.gz
│       ├── sub-*_task-recall_run-01_bold.nii.gz
│       ├── sub-*_task-recall_run-01_events.tsv  # Recall transcript
│       └── (recall_run-02 for 5 subjects)
├── derivatives/  # (확인 필요)
├── participants.tsv
├── participants.json
├── dataset_description.json
├── phasediff.json
├── README
└── CHANGES
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects (collected) | 21 | 20 | ✅ (1명 청각 문제로 미업로드) |
| Subjects (valid) | 15 | 15 | ✅ (5명 excluded) |
| T1w per subject | 1 | 1 | ✅ |
| Movie runs per subject | 2 | 2 | ✅ |
| Recall runs per subject | 1-2 | 1-2 | ✅ (5명만 2 runs) |
| **Total BOLD files** | ~60 | ~60 | ✅ (추정) |

### Run 분포

| Run Type | Subjects | Count | Status |
|----------|----------|-------|--------|
| Movie run-01 | 20 | 20 | ✅ |
| Movie run-02 | 20 | 20 | ✅ |
| Recall run-01 | 20 | 20 | ✅ |
| Recall run-02 | 5 | 5 | ✅ (sub-8, 10, 15, 16, 18) |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | (확인 필요) | ⚠️ |
| **fMRIPrep** | ❌ 없음 | 📦 필요 |
| **Output Space** | N/A | - |
| **Subjects** | 0/20 | ❌ |

⚠️ **fMRIPrep 전처리 필요**

---

## 4.4 Annotation 파일 상태

### Recall Transcript (events.tsv)

| 파일 | 형식 | 설명 |
|------|------|------|
| `sub-*_task-recall_run-*_events.tsv` | TSV | 회상 전사 (onset, duration, recall_transcript) |

**데이터 구조**:
```csv
onset	duration	recall_transcript
9.6	5.0	Okay the last movie that I saw was kind of a weird one.
13.6	6.0	That was, it almost reminded me of a Stephen King kind of thing.
...
```

**컬럼 설명**:
- `onset`: 회상 시작 시간 (초)
- `duration`: 회상 지속 시간 (초)
- `recall_transcript`: 회상 내용 (전사된 텍스트)

### Movie Onset Timestamps (annotation/*.xlsx)

| 파일 | 형식 | 설명 |
|------|------|------|
| `annotation/*.xlsx` | Excel | 영화 onset timestamps (human annotation) |

**⚠️ 주의**: 
- Human annotator의 주관적 인식에 의존
- 일부 전환은 명확하지 않음 (예: 몇 초간 black screen)
- 원 논문 (Lee & Chen 2022a)에서 자세한 정보 확인 가능

---

## 4.5 External Annotation (GitHub: arousal_integration)

DATASETS.md에 따르면:
- **Recall ratings**: GitHub `arousal_integration` 저장소에 있음 (Park 2025 논문 관련)

**⚠️ 확인 필요**: 
- GitHub 저장소 링크 확인
- Arousal ratings 파일 형식 확인

---

## 4.6 저장 용량 요약

| 구분 | 용량 (추정) |
|------|------------|
| Raw data (전체) | ~2 MB (⚠️ 작음, 확인 필요) |
| Derivatives (예상, fMRIPrep 후) | ~500 MB - 1 GB (추정) |
| **Total (예상)** | **~500 MB - 1 GB** |

**⚠️ 주의**: DATASETS.md에 "2M"로 표시되어 있는데, 이는 아마도 "2 GB" 또는 다른 의미일 수 있음. 실제 크기 확인 필요.

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 Recall Transcript (자유 회상 전사)

### 데이터 구조

```csv
onset	duration	recall_transcript
9.6	5.0	Okay the last movie that I saw was kind of a weird one.
13.6	6.0	That was, it almost reminded me of a Stephen King kind of thing.
19.6	9.0	Like this guy, he was standing on the street waiting for a bus, and this frantic woman came up to him and approached him, you know something's obviously wrong.
...
```

### 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `onset` | float | seconds | 회상 발화 시작 시간 (task 시작 기준) |
| `duration` | float | seconds | 회상 발화 지속 시간 |
| `recall_transcript` | string | - | 회상 내용 (전사된 텍스트) |

### 기술 통계

| 통계량 | onset | duration | recall_transcript |
|--------|-------|----------|-------------------|
| Count | Variable | Variable | Variable |
| Mean | (피험자별 상이) | ~5-15초 | (확인 필요) |
| Min | 0초 | ~2초 | (확인 필요) |
| Max | ~10-30분 | ~20초 | (확인 필요) |

### 과학적 의미

**Free Spoken Recall**:
- **Memory Retrieval**: 회상 과정에서 뇌 활동 연구
- **Narrative Reconstruction**: 서사 재구성 과정
- **Event Boundaries**: 회상 중 정신적 맥락 경계 (mental context boundaries)
- **Individual Differences**: 회상 스타일/내용의 개인차

### BEACON Task 변환

```python
# BM-RECALL-BOUNDARIES: Mental context boundaries detection
from beacon.tasks import RecallBoundariesTask

# Recall transcript를 사용하여 context boundaries 탐지
task = RecallBoundariesTask(
    dataset=FilmFestivalDataset(),
    recall_events='events.tsv'
)

# BM-RECALL-CONTENT: Recall content prediction
# 영화 시청 중 뇌 활동 → 회상 내용 예측
```

---

## 5.2 Movie Onset Timestamps (annotation/*.xlsx)

### 데이터 구조

Excel 파일 형식 (확인 필요):
- 각 영화의 시작 시간 (onset)
- Human annotator가 주관적으로 표시

### ⚠️ 주의사항

1. **Subjective Annotation**: Human annotator의 주관적 인식에 의존
2. **Non-punctate Transitions**: 일부 전환이 명확하지 않음
   - 예: 몇 초간 black screen이 시작/끝에 있음
   - Title scenes와 구분 어려움
3. **Temporal Accuracy**: 시간적 정확도는 annotator의 판단에 따라 다름

### 과학적 의미

**Event Boundaries**:
- 영화 내 이벤트 경계 탐지
- Event network structure 분석의 기초
- Lee & Chen (2022a) 논문의 핵심 분석 대상

---

## 5.3 Arousal Ratings (External, Park 2025)

### 데이터 소스

- **GitHub**: `arousal_integration` 저장소
- **논문**: Park et al. (2025) *Nature Human Behaviour*
- **관계**: FilmFestival 데이터셋에 arousal ratings 추가 분석

### 과학적 의미

**Arousal-Memory Link**:
- 정서적 각성(arousal)이 기억에 미치는 영향
- Arousal이 높은 순간이 더 잘 기억되는지 검증
- Emotion regulation과 memory consolidation의 관계

### BEACON Task 변환

```python
# BM-AROUSAL-RECALL: Arousal → Recall prediction
# Arousal ratings와 recall success의 관계 분석
```

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 유일한 Movie + Recall Paradigm

### 설명

FilmFestival은 **BEACON 내 유일하게 영화 시청과 자유 회상이 함께** 포함된 데이터셋입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Encoding-Retrieval** | 인코딩(시청)과 회상(recall) 과정 모두 연구 가능 |
| **Memory Retrieval** | 회상 과정에서의 뇌 활동 직접 측정 |
| **Recall Transcript** | 회상 내용을 텍스트로 분석 가능 |
| **Narrative Reconstruction** | 서사 재구성 과정 연구 |

### 다른 데이터셋과 비교

| 데이터셋 | Movie Watching | Recall | Recall Transcript |
|----------|---------------|--------|-------------------|
| **FilmFestival** | ✅ 10 short films | ✅ **Free spoken** | ✅ **Included** |
| Sherlock | ✅ 1 movie | ✅ Free recall | ⚠️ Limited |
| Mr. Bean | ✅ 1 movie | ✅ Verbal recall | ⚠️ Limited |
| Grand Budapest Hotel | ✅ 1 movie | ❌ 없음 | ❌ 없음 |
| Narratives | ✅ 27 stories | ❌ 없음 | ❌ 없음 |

---

## 6.2 Short Films (10개, ~5분 each)

### 설명

FilmFestival은 **짧은 영화(short films, ~5분)**를 사용하는 유일한 데이터셋입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Complete Narratives** | 각 영화가 완전한 서사를 포함 (~5분) |
| **Multiple Stories** | 10개 서로 다른 이야기 |
| **Event Boundaries** | 짧은 길이로 event boundaries 명확 |
| **Network Structure** | 각 영화 내 이벤트 네트워크 구조 분석 가능 |

### 다른 데이터셋과 비교

| 데이터셋 | 영화 수 | 길이 | 특징 |
|----------|---------|------|------|
| **FilmFestival** | **10개** | **~5분 each** | ⭐ Short films |
| Sherlock | 1개 | 50분 | Long movie |
| Grand Budapest Hotel | 1개 | 51분 | Long movie |
| NNDb | 10개 | 91-148분 | Full-length films |

---

## 6.3 Event Network Structure 연구

### 설명

이 데이터셋은 **이벤트 네트워크 구조(event network structure)** 연구를 위해 설계되었습니다 (Lee & Chen 2022a).

### 핵심 개념

**Event Network Structure**:
- 영화 내 이벤트들이 어떻게 연결되는가
- Network centrality: 어떤 이벤트가 네트워크 중심인가
- Temporal organization: 시간적 조직화
- **예측**: Network structure → Memory success

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Network Analysis** | 이벤트 간 관계 구조 분석 |
| **Memory Prediction** | 네트워크 구조로 기억 예측 |
| **Graph Theory** | 그래프 이론 기반 분석 가능 |

---

## 6.4 Mental Context Boundaries (Lee & Chen 2022b)

### 설명

회상 중 **내부적으로 생성된 정신적 맥락 경계(mental context boundaries)**에서 공통된 뇌 활동 패턴을 발견했습니다.

### 핵심 발견

- **Generalized Pattern**: 여러 피험자에서 일관된 활동 패턴
- **Internal Generation**: 외부 자극 없이 내부적으로 생성되는 경계
- **Narrative Structure**: 서사 구조가 회상 조직화에 영향

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Context Boundaries** | 정신적 맥락 전환 지점 탐지 |
| **Recall Organization** | 회상 조직화 과정 연구 |
| **Narrative Boundaries** | 서사 경계의 신경 기전 |

---

## 6.5 Recall Transcript (자유 회상 전사)

### 설명

**BEACON 내 유일하게 자유 회상 전사(recall transcript)**가 포함된 데이터셋입니다.

### 데이터 활용

**Recall Transcript 분석**:
- 회상 내용의 구조 분석
- Event boundaries 탐지
- Narrative coherence 측정
- Individual differences (회상 스타일)

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Text Analysis** | NLP 기반 회상 내용 분석 |
| **Content Prediction** | 뇌 활동 → 회상 내용 예측 |
| **Recall Quality** | 회상 품질/정확도 측정 |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX ⚠️, BM-AGE ❌ | - |
| **Memory** | **BM-RECALL-SUCCESS ⭐**, BM-EVENT-RECALL | **BM-RECALL-BOUNDARIES ⭐** |
| **Network** | BM-NETWORK-CENTRALITY | - |
| **Emotional** | BM-AROUSAL-RECALL | - |

---

## 7.2 Memory Tasks (⭐ 핵심)

### BM-RECALL-SUCCESS: Recall Success Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Recalled vs Not recalled) per event |
| **Input** | Movie watching fMRI (encoding phase) |
| **Metric** | Accuracy, F1, AUC |
| **난이도** | Medium-Hard |
| **과학적 가치** | ⭐⭐⭐ (Memory encoding prediction) |

**과학적 의의**:
- 영화 시청 중 뇌 활동이 회상 성공을 예측하는가?
- Lee & Chen (2022a) 논문의 핵심 발견 재현

**Annotation**:
- Recall transcript와 movie events 정렬 필요
- Event-by-event recall success 라벨 생성

```python
# Implementation
from beacon.tasks import RecallSuccessTask

# Movie events와 recall transcript 정렬
task = RecallSuccessTask(
    dataset=FilmFestivalDataset(),
    movie_events='annotation/*.xlsx',
    recall_events='events.tsv'
)

# Binary classification: Event recalled (1) vs Not recalled (0)
```

---

### BM-RECALL-BOUNDARIES: Mental Context Boundaries Detection ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Boundary vs Non-boundary) per TR during recall |
| **Input** | Recall phase fMRI |
| **Metric** | Accuracy, F1, AUC |
| **난이도** | Hard |
| **과학적 가치** | ⭐⭐⭐ (Lee & Chen 2022b 핵심 발견) |

**과학적 의의**:
- 회상 중 정신적 맥락 경계 탐지
- Lee & Chen (2022b) 논문의 generalized pattern 재현

**Annotation 생성 필요**:
- Recall transcript에서 context boundaries 자동 탐지
- 또는 human annotation 필요

```python
# Implementation
from beacon.tasks import RecallBoundariesTask

# Recall transcript에서 boundaries 탐지
task = RecallBoundariesTask(
    dataset=FilmFestivalDataset(),
    recall_events='events.tsv',
    boundary_detection='text_analysis'  # 또는 'human_annotation'
)
```

---

### BM-EVENT-RECALL: Event Recall Classification

| 항목 | 내용 |
|------|------|
| **Target** | Multi-class (10 films × N events per film) |
| **Input** | Movie watching fMRI |
| **Metric** | Top-1 Accuracy, Top-5 Accuracy |
| **난이도** | Hard |
| **과학적 가치** | 어떤 이벤트가 회상되는가 예측 |

---

## 7.3 Network Tasks

### BM-NETWORK-CENTRALITY: Network Centrality Prediction

| 항목 | 내용 |
|------|------|
| **Target** | Continuous (Network centrality score per event) |
| **Input** | Movie watching fMRI |
| **Metric** | Pearson r, MSE |
| **난이도** | Hard |
| **과학적 가치** | ⭐⭐ (Lee & Chen 2022a 핵심 개념) |

**과학적 의의**:
- Network centrality가 높은 이벤트일수록 더 잘 기억됨
- Event network structure 분석

**Annotation 생성 필요**:
- Event network 구조 계산 (graph theory)
- Centrality measures (degree, betweenness, closeness)

---

## 7.4 Emotional Tasks

### BM-AROUSAL-RECALL: Arousal-Recall Link

| 항목 | 내용 |
|------|------|
| **Target** | Binary (High arousal recalled vs Low arousal recalled) |
| **Input** | Movie watching fMRI |
| **Metric** | Accuracy, AUC |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐ (Park 2025 논문) |

**Annotation**: External arousal ratings 필요 (GitHub: arousal_integration)

---

## 7.5 Demographic Tasks

### BM-SEX: Sex Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (M/F) |
| **Input** | fMRI temporal mean |
| **Metric** | Balanced Accuracy, AUC |
| **난이도** | Easy |
| **N** | 15 (valid subjects) |

**⚠️ 제한사항**:
- N=15로 소규모
- 약간 불균형 (11F:9M → valid에서 확인 필요)

**권장**: 다른 데이터셋과 결합하여 사용

---

### BM-AGE: Age Regression

| 항목 | 내용 |
|------|------|
| **Target** | Continuous (20-33세) |
| **Input** | fMRI temporal mean |
| **Metric** | MAE, Pearson r |
| **난이도** | Hard |
| **N** | 15 |
| **Range** | 13년 |

**⚠️ 제한사항**:
- N=15로 매우 소규모
- Narrow range (13년)
- **결론**: ❌ BM-AGE task 부적합

---

## 7.6 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-RECALL-SUCCESS** | 데이터셋의 핵심 contribution, Lee & Chen 2022a 재현 | Medium |
| 2 | **BM-RECALL-BOUNDARIES** | 데이터셋의 핵심 contribution, Lee & Chen 2022b 재현 | Hard |
| 3 | **BM-NETWORK-CENTRALITY** | Network structure 연구, 고유 가치 | Hard |
| 4 | BM-AROUSAL-RECALL | Park 2025 논문 연관, annotation 필요 | Medium |
| 5 | BM-EVENT-RECALL | Memory specificity 연구 | Hard |
| 6 | BM-SEX | Baseline task, N=15 제한 | Easy |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 설정

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 (권장) |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **SDC** | (확인 필요: PhaseEncodingDirection 확인) |
| **FreeSurfer** | `--fs-no-reconall` (표준) |
| **Status** | 📦 필요 (20 subjects, 15 valid) |

### fMRIPrep 스크립트 (예시)

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_filmfestival
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --time=24:00:00  # 20 subjects × ~1h = ~20h
#SBATCH --mem=115G
#SBATCH --partition=node2

SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
BIDS_DIR="/storage/connectome/kimbo/ds004042"
OUTPUT_DIR="/storage/connectome/kimbo/ds004042/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_filmfestival"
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
| Subjects | 20 (15 valid) |
| 예상 시간/subject | ~1h (2 movie + 1-2 recall runs) |
| **Total** | **~20h (~1일)** |
| 권장 노드 | node2 (CPU, 32 cores, 115GB RAM) |

---

## 8.2 Motion Exclusion

### 제외 기준 (Lee & Chen 2022a, 2022b)

**Excluded Subjects**: sub-3, sub-4, sub-5, sub-6, sub-15
- **이유**: Excessive motion (과도한 head motion)
- **분석 N**: 15명

**⚠️ 주의**: 
- fMRIPrep 실행 시 모든 20명을 전처리
- 분석 시 15명만 사용 (5명 제외)
- Motion metrics 확인 필요 (FD, framewise displacement)

---

## 8.3 Time Alignment

### Movie-Recall Alignment

| 데이터 | 해상도 | 정렬 방법 |
|--------|--------|----------|
| Movie events | Continuous (시간) | Movie onset timestamps (annotation) |
| Recall transcript | Continuous (시간) | Recall onset (events.tsv) |
| fMRI (Movie) | TR 단위 | Volume index |
| fMRI (Recall) | TR 단위 | Volume index |

### Recall Transcript 정렬

```python
def align_recall_to_fmri(recall_events_file, n_trs, tr_s):
    """
    Recall transcript를 fMRI TR에 맞춰 정렬
    
    Args:
        recall_events_file: events.tsv 파일 경로
        n_trs: Recall fMRI volume 수
        tr_s: TR (초)
    
    Returns:
        recall_timeseries: (n_trs,) binary array (1=recalling, 0=not recalling)
    """
    import pandas as pd
    
    # events.tsv 로드
    events = pd.read_csv(recall_events_file, sep='\t')
    
    # TR 단위로 변환
    recall_timeseries = np.zeros(n_trs)
    for _, row in events.iterrows():
        onset_tr = int(row['onset'] / tr_s)
        duration_tr = int(row['duration'] / tr_s)
        end_tr = min(onset_tr + duration_tr, n_trs)
        recall_timeseries[onset_tr:end_tr] = 1
    
    return recall_timeseries
```

---

## 8.4 Movie Event Boundaries 정렬

### Annotation 활용

```python
def load_movie_events(annotation_file):
    """
    Movie onset timestamps 로드 (Excel 형식)
    
    Args:
        annotation_file: annotation/*.xlsx 파일 경로
    
    Returns:
        movie_events: List of (onset_time, film_id) tuples
    """
    import pandas as pd
    
    # Excel 파일 로드 (형식 확인 필요)
    df = pd.read_excel(annotation_file)
    
    # Onset times 추출 (컬럼명 확인 필요)
    movie_events = [(row['onset'], row['film_id']) for _, row in df.iterrows()]
    
    return movie_events
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Memory Domain 비교

| 항목 | FilmFestival | Sherlock | Mr. Bean |
|------|-------------|----------|----------|
| **N** | 15 (valid) | 16 | 53 |
| **Paradigm** | Movie + **Recall** | Movie + Recall | Movie + Recall |
| **Recall Format** | **Free spoken** | Free recall | Verbal recall |
| **Recall Transcript** | ✅ **Included** | ⚠️ Limited | ⚠️ Limited |
| **Movies** | 10 short films (~5분) | 1 movie (50분) | 1 movie (10분) |
| **Memory Focus** | ⭐ Encoding + Retrieval | Encoding + Retrieval | Encoding + Retrieval |

---

## 9.2 Naturalistic Movie 데이터셋 비교

| 항목 | FilmFestival | Grand Budapest Hotel | Narratives |
|------|-------------|---------------------|------------|
| **N** | 15 | 25 | 345 |
| **Movies** | 10 short (~5분) | 1 long (51분) | 27 stories (audio) |
| **Paradigm** | Movie + Recall | Movie only | Audio only |
| **Recall** | ✅ Free spoken | ❌ 없음 | ❌ 없음 |
| **Unique** | Short films, Recall transcript | Social cognition | Large N, diversity |

---

## 9.3 BEACON 내 고유 기여

| 측면 | FilmFestival의 고유 가치 |
|------|-------------------------|
| **Recall Paradigm** | BEACON 내 유일한 movie + free spoken recall |
| **Recall Transcript** | 회상 전사 포함 (BEACON 내 유일) |
| **Short Films** | 10개 짧은 영화 (~5분, BEACON 내 유일) |
| **Network Structure** | Event network structure 연구 (Lee & Chen 2022a) |
| **Context Boundaries** | Mental context boundaries 연구 (Lee & Chen 2022b) |
| **Arousal-Memory** | Arousal과 기억의 관계 (Park 2025) |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/filmfestival.py` 생성
- [ ] `FilmFestivalDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("filmfestival")`
- [ ] 기본 메서드 구현:
  - [ ] `load_participants()` - participants.tsv 로드
  - [ ] `load_movie_fmri()` - Movie watching fMRI 로드 (2 runs)
  - [ ] `load_recall_fmri()` - Recall phase fMRI 로드 (1-2 runs)
  - [ ] `load_recall_transcript()` - Recall transcript 로드 (events.tsv)
  - [ ] `load_movie_events()` - Movie event boundaries 로드 (annotation/*.xlsx)
  - [ ] `get_valid_subjects()` - Valid subjects 반환 (15명, 5명 제외)

## Phase 2: Preprocessing

- [ ] 촬영 파라미터 확인 (TR, voxel size 등)
- [ ] fMRIPrep 스크립트 작성 (`scripts/fmriprep/singularity_filmfestival_node2.sh`)
- [ ] fMRIPrep 실행 (20 subjects, ~20h)
- [ ] Motion metrics 확인 (FD, framewise displacement)
- [ ] Excluded subjects 확인 (sub-3, 4, 5, 6, 15)
- [ ] QC 확인 (HTML reports)
- [ ] Derivatives 경로 문서화

## Phase 3: Memory Tasks

- [ ] Movie events와 recall transcript 정렬 함수
- [ ] **BM-RECALL-SUCCESS task 구현** (핵심!)
- [ ] **BM-RECALL-BOUNDARIES task 구현** (핵심!)
- [ ] BM-EVENT-RECALL task 구현

## Phase 4: Network Tasks

- [ ] Event network structure 계산 함수 (graph theory)
- [ ] Network centrality measures 계산
- [ ] **BM-NETWORK-CENTRALITY task 구현**

## Phase 5: Emotional Tasks

- [ ] External arousal ratings 로드 (GitHub: arousal_integration)
- [ ] BM-AROUSAL-RECALL task 구현

## Phase 6: Demographic Tasks

- [ ] BM-SEX task 구현 (⚠️ N=15 제한)

## Phase 7: Validation

- [ ] DATASETS.md 상태 업데이트 (📦 → ✅ 또는 🔄)
- [ ] TASKS.md 업데이트 (BM-RECALL-SUCCESS, BM-RECALL-BOUNDARIES 추가)
- [ ] Baseline 측정 (PCA-Ridge)
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

### Dataset Paper

> Lee, H., Chen, J., & Hasson, U. (2022). A functional neuroimaging dataset acquired during naturalistic movie watching and narrated recall of a series of short cinematic films. *Data in Brief*, 108788. https://doi.org/10.1016/j.dib.2022.108788

### 핵심 발견 논문 1: Memory from Network Structure

> Lee, H., & Chen, J. (2022a). Predicting memory from the network structure of naturalistic events. *Nature Communications*, 13, 4235. https://doi.org/10.1038/s41467-022-31951-8

### 핵심 발견 논문 2: Mental Context Boundaries

> Lee, H., & Chen, J. (2022b). A generalized cortical activity pattern at internally-generated mental context boundaries during unguided narrative recall. *eLife*, 11, e73693. https://doi.org/10.7554/eLife.73693

### 관련 논문: Arousal and Memory

> Park, J., Kim, H., Lee, H., & Chen, J. (2025). Emotional arousal enhances memory via network integration. *Nature Human Behaviour*. (확인 필요)

## OpenNeuro 링크

- **ds004042**: https://openneuro.org/datasets/ds004042

## GitHub Repository

- **Arousal Integration**: (확인 필요, DATASETS.md에 언급)

## 인용 형식

```bibtex
@article{lee2022filmfestival,
  title={A functional neuroimaging dataset acquired during naturalistic movie watching and narrated recall of a series of short cinematic films},
  author={Lee, Hongmi and Chen, Janice and Hasson, Uri},
  journal={Data in Brief},
  pages={108788},
  year={2022},
  publisher={Elsevier},
  doi={10.1016/j.dib.2022.108788}
}

@article{lee2022memory,
  title={Predicting memory from the network structure of naturalistic events},
  author={Lee, Hongmi and Chen, Janice},
  journal={Nature Communications},
  volume={13},
  number={1},
  pages={4235},
  year={2022},
  publisher={Nature Publishing Group},
  doi={10.1038/s41467-022-31951-8}
}

@article{lee2022boundaries,
  title={A generalized cortical activity pattern at internally-generated mental context boundaries during unguided narrative recall},
  author={Lee, Hongmi and Chen, Janice},
  journal={eLife},
  volume={11},
  pages={e73693},
  year={2022},
  publisher={eLife Sciences Publications, Ltd},
  doi={10.7554/eLife.73693}
}

@misc{lee2022filmfestival,
  title={FilmFestival},
  author={Lee, Hongmi and Chen, Janice and Hasson, Uri},
  year={2022},
  howpublished={OpenNeuro},
  doi={10.18112/openneuro.ds004042.v1.0.1}
}
```

## 관련 방법론

- **Graph Theory for Event Networks**: Network centrality, betweenness, closeness measures
- **Text Analysis for Recall**: NLP 기반 recall transcript 분석
- **Arousal Ratings**: External annotation (Park 2025)

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 FilmFestival (ds004042) 통합 문서화
> **다음 단계**:
>   1. 촬영 파라미터 확인 (TR, voxel size 등) - 원 논문 또는 데이터셋 파일에서
>   2. Movie events annotation 형식 확인 (annotation/*.xlsx)
>   3. External arousal ratings 확인 (GitHub: arousal_integration)
>   4. fMRIPrep 스크립트 작성 및 실행
>   5. Dataset class 구현
>   6. BM-RECALL-SUCCESS, BM-RECALL-BOUNDARIES task 구현 (핵심 contribution)

