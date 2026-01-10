# BOLD Moments Dataset (BMD) Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds005165
> **DOI**: https://doi.org/10.1038/s41467-024-50310-3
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
| **Dataset Name** | BOLD Moments Dataset (BMD) |
| **OpenNeuro ID** | [ds005165](https://openneuro.org/datasets/ds005165) |
| **DOI** | https://doi.org/10.1038/s41467-024-50310-3 |
| **Publication** | Nature Communications, July 2024 |
| **License** | (확인 필요) |
| **N (Subjects)** | 10 |
| **Scanner** | 3T |
| **TR** | (확인 필요) |
| **Videos** | 1,102 unique 3-second videos |
| **Video Source** | Moments in Time, Multi-Moments in Time, Memento10k |
| **Total Duration** | ~55 min of video content |
| **Preprocessing** | 📦 Raw (fMRIPrep 필요) |
| **Storage** | ~896 GB |
| **Path** | `/storage/connectome/kimbo/ds005165/` |

---

## 1.2 핵심 특징

### BEACON 내 위치

| 특성 | BOLD Moments | 다른 Vision 데이터셋 |
|------|-------------|---------------------|
| **Stimuli Type** | **3-second videos** | Images / Long movies |
| **Videos** | 1,102 unique | N/A (대부분 이미지) |
| **Event Duration** | 3초 (짧은 이벤트) | 수초~수분 |
| **Content** | 행동/이벤트 | 객체/장면 |
| **Metadata** | Word/sentence descriptions, memorability | 제한적 |

---

## 1.3 데이터 접근

| 항목 | 값 |
|------|-----|
| **OpenNeuro** | https://openneuro.org/datasets/ds005165 |
| **로컬 경로** | `/storage/connectome/kimbo/ds005165/` |
| **크기** | ~896 GB |
| **Status** | ✅ 다운로드 완료 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

BOLD Moments Dataset (BMD)는 **짧은 자연 동영상에 대한 시각 이벤트 처리**를 연구하기 위한 fMRI 데이터셋입니다.

### 핵심 목표

1. **Short Visual Events**: 3초 짧은 동영상으로 이벤트 처리 연구
2. **Dynamic Vision**: 정적 이미지를 넘어 동적 시각 처리
3. **Semantic Understanding**: 단어/문장 수준 이벤트 기술
4. **Memorability**: 동영상 기억 가능성 연구
5. **DNN Comparison**: 비디오 DNN과 뇌 활동 비교

### 핵심 연구 질문

- 뇌가 짧은 시각 이벤트를 어떻게 표상하는가?
- 행동과 사건의 신경 표상은 무엇인가?
- DNN 비디오 모델이 뇌 활동을 예측할 수 있는가?
- 기억되기 쉬운 동영상의 신경 특성은 무엇인가?

**BEACON 활용 가치**:
- **Video Understanding**: 동영상 처리 연구
- **Action Recognition**: 행동 인식 벤치마크
- **Event Semantics**: 이벤트 의미 이해
- **Memorability**: 기억 가능성 예측

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Benjamin Lahner | MIT |
| **공동저자** | Kshitij Dwivedi | (확인 필요) |
| **공동저자** | Polina Iamshchinina | (확인 필요) |
| **교신저자** | (확인 필요) | (확인 필요) |

### 연구 기관

- **MIT (Massachusetts Institute of Technology)**: Computer Science / Brain and Cognitive Sciences
- **University of Minnesota**: (HCP/vision collaboration)

---

## 2.3 실험 설계

### 자극: 3초 동영상

```
각 동영상:
├─ Duration: 3초
├─ Content: 자연스러운 시각 이벤트
├─ Source: Moments in Time, Multi-Moments, Memento10k
└─ Total: 1,102 unique videos
```

### Trial 구조

```
[Fixation] → [Video: 3s] → [ISI] → Next trial
                ↓
         행동/이벤트 관찰
         (passive viewing)
```

### 세션 구성 (추정)

| 항목 | 값 |
|------|-----|
| **Sessions** | 여러 세션 (확인 필요) |
| **Videos/Session** | (확인 필요) |
| **Total Videos** | 1,102 unique |

---

## 2.4 자극 정보: 3초 동영상

### 동영상 소스

| Source | Description | Count |
|--------|-------------|-------|
| **Moments in Time** | 짧은 행동 동영상 데이터베이스 | (주요 소스) |
| **Multi-Moments in Time** | 다중 레이블 버전 | (추가) |
| **Memento10k** | 기억 가능성 연구용 동영상 | (추가) |

### Moments in Time Dataset

| 항목 | 값 |
|------|-----|
| **Original Size** | 1M+ videos |
| **Duration** | 3초 고정 |
| **Categories** | 339 action categories |
| **Examples** | walking, talking, cooking, jumping, ... |

### 동영상 특성

| 특성 | 값 |
|------|-----|
| **Duration** | 3초 |
| **Resolution** | (확인 필요) |
| **Frame Rate** | (확인 필요) |
| **Audio** | (확인 필요) |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보 (추정)

| 항목 | 값 |
|------|-----|
| **Scanner** | 3T (제조사/모델 확인 필요) |
| **Coil** | (확인 필요) |
| **Institution** | MIT / UMN |

### 기능적 영상 (BOLD)

| 파라미터 | 값 (확인 필요) |
|---------|---------------|
| **TR** | (확인 필요) |
| **TE** | (확인 필요) |
| **Voxel Size** | (확인 필요) |
| **Slices** | (확인 필요) |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **N** | 10명 |
| **성별** | (확인 필요) |
| **연령** | (확인 필요) |
| **시력** | (확인 필요) |

---

## 3.2 BM-SEX / BM-AGE 적합성

### BM-SEX

| 항목 | 평가 |
|------|------|
| **N** | ❌ 부족 (N=10) |
| **결론** | **부적합** |

### BM-AGE

| 항목 | 평가 |
|------|------|
| **N** | ❌ 부족 (N=10) |
| **결론** | **부적합** |

**참고**: BOLD Moments는 **Within-subject** 또는 **Action/Event** 분석에 적합합니다.

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요 (추정)

```
/storage/connectome/kimbo/ds005165/
├── sub-01/ ~ sub-10/
│   ├── anat/
│   │   └── sub-*_T1w.nii.gz
│   └── func/
│       └── sub-*_task-video_run-*_bold.nii.gz
├── stimuli/
│   ├── video_metadata.tsv      # 동영상 정보
│   ├── word_descriptions.tsv   # 단어 수준 기술
│   ├── sentence_descriptions.tsv  # 문장 수준 기술
│   └── memorability_scores.tsv # 기억 가능성 점수
├── derivatives/ (없는 경우)
├── participants.tsv
└── dataset_description.json
```

---

## 4.2 데이터 상태

| 항목 | Expected | Status |
|------|----------|--------|
| Subjects | 10 | ⏳ 확인 필요 |
| Videos | 1,102 | ⏳ 확인 필요 |
| T1w per subject | 1 | ⏳ 확인 필요 |
| BOLD runs | 다수 | ⏳ 확인 필요 |

---

## 4.3 저장 용량

| 구분 | 용량 |
|------|------|
| **Total** | ~896 GB |
| **Path** | `/storage/connectome/kimbo/ds005165/` |
| **Status** | ✅ 다운로드 완료 |

---

## 4.4 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **fMRIPrep** | 없음 | 📦 필요 |
| **TSM ResNet50** | 제공 (논문) | ✅ |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 Video Metadata

### Word-level Descriptions

각 동영상에 대한 단어 수준 기술:

| 항목 | 값 |
|------|-----|
| **Type** | Action verbs, nouns |
| **Examples** | "running", "dog", "park", "jumping" |
| **Purpose** | 행동 분류, 객체 인식 |

### Sentence-level Descriptions

각 동영상에 대한 문장 수준 기술:

| 항목 | 값 |
|------|-----|
| **Type** | Natural language sentences |
| **Examples** | "A dog is running in the park" |
| **Purpose** | 이벤트 이해, 의미 표상 |

---

## 5.2 Memorability Scores

### Memento10k 기반 기억 가능성

| 항목 | 값 |
|------|-----|
| **Source** | Memento10k dataset |
| **Metric** | Memorability score (0-1) |
| **Purpose** | 기억되기 쉬운 동영상의 신경 특성 연구 |

### 연구 발견 (원 논문)

> 기억 가능성 점수와 관련된 뇌 활동이 두정엽 피질까지 확장

---

## 5.3 DNN Features (제공됨)

### TSM ResNet50

| 항목 | 값 |
|------|-----|
| **Model** | Temporal Shift Module (TSM) + ResNet50 |
| **Training** | Moments in Time dataset |
| **Output** | Video feature embeddings |
| **Purpose** | 비디오 인코딩, 뇌-DNN 비교 |

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 3초 짧은 동영상 자극

### 설명

BOLD Moments는 **BEACON 내 유일하게 짧은 (3초) 동영상**을 사용하는 데이터셋입니다.

| Dataset | Stimuli | Duration |
|---------|---------|----------|
| **BOLD Moments** | **3초 videos** | **3s fixed** |
| NSD | Images | Static |
| THINGS-fMRI | Images | Static |
| Sherlock | Movie | ~25min |
| NNDb | Movies | ~90-150min |

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Event Processing** | 짧은 시각 이벤트 처리 연구 |
| **Temporal Dynamics** | 동적 처리 vs 정적 이미지 비교 |
| **Action Recognition** | 행동 인식 벤치마크 |

---

## 6.2 Word/Sentence-level Semantic Annotations

### 설명

BOLD Moments는 **단어와 문장 수준의 의미 기술**을 제공합니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Semantic Encoding** | 의미 표상 연구 |
| **Language-Vision** | 시각-언어 연결 |
| **Event Semantics** | 이벤트 의미 이해 |

---

## 6.3 Memorability 연구

### 설명

BOLD Moments는 **동영상 기억 가능성 점수**를 포함합니다.

### 연구 발견

원 논문에서 발견:
- 기억 가능성 점수와 관련된 뇌 활동이 **두정엽 피질**까지 확장
- 시각 피질을 넘어선 기억 관련 처리

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Memory Research** | 기억 가능성 예측 |
| **Beyond Visual** | 시각 피질 이상의 처리 |

---

## 6.4 Video DNN (TSM) 연결

### 설명

BOLD Moments는 **TSM ResNet50 모델**을 사용한 뇌-DNN 비교를 제공합니다.

### 연구 발견

> 피질 영역과 비디오 DNN 층 사이의 계층적 일치 확인

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Video Understanding** | 비디오 모델 벤치마크 |
| **Hierarchical Processing** | 계층적 처리 비교 |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | ❌ (N=10, 부적합) | - |
| **Action** | **BM-ACTION-339 ⭐** | - |
| **Semantic** | **BM-VIDEO-WORD ⭐**, **BM-VIDEO-SENTENCE ⭐** | - |
| **Memory** | **BM-MEMORABILITY ⭐** | - |
| **Encoding** | **BM-VIDEO-DNN-ENCODING ⭐** | - |

---

## 7.2 Action Recognition Tasks

### BM-ACTION-339: 339-way Action Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | 339 Moments in Time action categories |
| **Input** | Video-evoked brain activity (per video) |
| **Metric** | Top-1 Accuracy, Top-5 Accuracy |
| **난이도** | Hard |
| **과학적 가치** | ⭐⭐⭐ (Action recognition benchmark) |

```python
# Implementation
from beacon.tasks import ActionClassificationTask

task = ActionClassificationTask(
    dataset=BOLDMomentsDataset(),
    n_classes=339  # Moments in Time categories
)

# Per-video classification
X = video_evoked_activity  # (1102, n_voxels)
y = action_labels  # (1102,) - 339 classes
```

---

## 7.3 Semantic Tasks

### BM-VIDEO-WORD: Word-level Semantic Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Word embeddings of video descriptions |
| **Input** | Video-evoked brain activity |
| **Metric** | Cosine similarity, Pearson r |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐ (Visual-semantic link) |

### BM-VIDEO-SENTENCE: Sentence-level Semantic Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Sentence embeddings of video descriptions |
| **Input** | Video-evoked brain activity |
| **Metric** | Cosine similarity, Pearson r |
| **난이도** | Medium-Hard |
| **과학적 가치** | ⭐⭐⭐ (Event understanding) |

---

## 7.4 Memory Tasks

### BM-MEMORABILITY: Video Memorability Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Memorability score (0-1, continuous) |
| **Input** | Video-evoked brain activity |
| **Metric** | Pearson r, R² |
| **난이도** | Medium-Hard |
| **과학적 가치** | ⭐⭐⭐ (Memory prediction) |

```python
# Implementation
from beacon.tasks import MemorabilityRegressionTask

task = MemorabilityRegressionTask(
    dataset=BOLDMomentsDataset(),
    target_col='memorability_score'
)

# Regression
X = video_evoked_activity  # (1102, n_voxels)
y = memorability_scores  # (1102,)
```

---

## 7.5 Encoding Model Tasks

### BM-VIDEO-DNN-ENCODING: Video DNN → Brain Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Voxel-wise brain activity |
| **Input** | TSM ResNet50 video features |
| **Metric** | R², noise-normalized R² |
| **난이도** | Medium |
| **과학적 가치** | ⭐⭐⭐ (Video DNN benchmarking) |

---

## 7.6 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-ACTION-339** | 핵심 benchmark, 행동 인식 | Hard |
| 2 | **BM-MEMORABILITY** | 고유 task, 기억 연구 | Medium-Hard |
| 3 | **BM-VIDEO-DNN-ENCODING** | DNN 비교 | Medium |
| 4 | **BM-VIDEO-SENTENCE** | 이벤트 의미 | Medium-Hard |
| 5 | BM-VIDEO-WORD | 기본 의미 | Medium |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 설정

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 (권장) |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **Status** | 📦 필요 (10 subjects) |

### 예상 시간

| 항목 | 값 |
|------|-----|
| Subjects | 10 |
| 예상 시간/subject | (확인 필요) |

---

## 8.2 비디오 Feature 추출

### TSM ResNet50

```python
# 제공된 모델 사용
from tsm_resnet50 import TSMResNet50

model = TSMResNet50(pretrained='moments_in_time')

# 비디오별 feature 추출
features = model.extract_features(video_frames)
# shape: (1102, feature_dim)
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Vision 데이터셋 비교

| 항목 | BOLD Moments | NSD | THINGS-fMRI |
|------|-------------|-----|-------------|
| **N** | 10 | 8 | 3 |
| **Scanner** | 3T | 7T | 3T |
| **Stimuli** | **1,102 videos** | 73,000 images | 8,740 images |
| **Type** | **3s videos** | Images | Images |
| **Dynamic** | **✅ Yes** | ❌ No | ❌ No |
| **Semantic** | Word + Sentence | COCO | Concepts |
| **Memory** | **Memorability** | (limited) | (limited) |
| **Preprocessing** | Raw | GLMsingle | GLMsingle |

---

## 9.2 BEACON 내 고유 기여

| 측면 | BOLD Moments의 고유 가치 |
|------|-------------------------|
| **Dynamic Stimuli** | 3초 동영상 (BEACON 유일) |
| **Action Categories** | 339 categories (BEACON 최다 행동) |
| **Memorability** | 기억 가능성 점수 (BEACON 유일) |
| **Event Semantics** | Word + Sentence 기술 |
| **Video DNN** | TSM ResNet50 features |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 0: 데이터 확인

- [ ] `/storage/connectome/kimbo/ds005165/` 구조 확인
- [ ] 피험자 수 및 run 확인
- [ ] 동영상 메타데이터 확인
- [ ] 촬영 파라미터 확인

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/bold_moments.py` 생성
- [ ] `BOLDMomentsDataset` 클래스 구현
- [ ] Registry 등록
- [ ] 메서드 구현:
  - [ ] `load_fmri()` - video-evoked fMRI
  - [ ] `load_video_metadata()` - 동영상 정보
  - [ ] `load_word_descriptions()` - 단어 기술
  - [ ] `load_sentence_descriptions()` - 문장 기술
  - [ ] `load_memorability_scores()` - 기억 가능성
  - [ ] `load_tsm_features()` - TSM DNN features

## Phase 2: Preprocessing

- [ ] 촬영 파라미터 확인
- [ ] fMRIPrep 스크립트 작성
- [ ] fMRIPrep 실행 (10 subjects)
- [ ] QC 확인

## Phase 3: Tasks 구현

- [ ] **BM-ACTION-339** 구현
- [ ] **BM-MEMORABILITY** 구현
- [ ] **BM-VIDEO-DNN-ENCODING** 구현

## Phase 4: Validation

- [ ] DATASETS.md 업데이트
- [ ] Baseline 측정
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Lahner, B., Dwivedi, K., Iamshchinina, P., et al. (2024). Modeling short visual events through the BOLD moments video fMRI dataset and metadata. *Nature Communications*, 15, 6241. https://doi.org/10.1038/s41467-024-50310-3

## 관련 논문

> Monfort, M., Andonian, A., Zhou, B., Ramakrishnan, K., Bargal, S. A., Yan, T., ... & Oliva, A. (2019). Moments in time dataset: one million videos for event understanding. *IEEE TPAMI*.

## OpenNeuro

- **ds005165**: https://openneuro.org/datasets/ds005165

## GitHub

- **Starter Code**: https://github.com/blahner/BOLDMomentsDataset
- **OpenNeuro**: https://github.com/OpenNeuroDatasets/ds005165

## 비디오 데이터셋

- **Moments in Time**: http://moments.csail.mit.edu/
- **Multi-Moments in Time**: https://moments.csail.mit.edu/
- **Memento10k**: (논문 참조)

## 인용 형식

```bibtex
@article{lahner2024bold,
  title={Modeling short visual events through the BOLD moments video fMRI dataset and metadata},
  author={Lahner, Benjamin and Dwivedi, Kshitij and Iamshchinina, Polina and others},
  journal={Nature Communications},
  volume={15},
  number={1},
  pages={6241},
  year={2024},
  publisher={Nature Publishing Group}
}
```

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 BOLD Moments (ds005165) 통합 문서화
> **다음 단계**:
>   1. 로컬 데이터 구조 확인 (`/storage/connectome/kimbo/ds005165/`)
>   2. 촬영 파라미터 확인
>   3. fMRIPrep 실행
>   4. BM-ACTION-339 task 구현 (핵심)
>   5. BM-MEMORABILITY task 구현
