# [DATASET_NAME] Comprehensive Report for BEACON Benchmark

> **작성일**: [DATE]
> **Dataset ID**: [ds00XXXX]
> **DOI**: [doi:10.18112/openneuro.ds00XXXX.vX.X.X]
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
| **Dataset Name** | [FULL_NAME] |
| **OpenNeuro ID** | [ds00XXXX](https://openneuro.org/datasets/ds00XXXX) |
| **DOI** | [DOI_LINK] |
| **License** | [CC0 / CC-BY-4.0 / etc.] |
| **N (Subjects)** | [NUMBER] |
| **Age Range** | [MIN-MAX세 (mean: X.XX ± X.XX)] |
| **Language** | [English / Mandarin / Korean / etc.] |
| **Scanner** | [3T / 7T] [Manufacturer] [Model] |
| **TR** | [Xms or Xs] |
| **Voxel Size** | [Xmm isotropic] |
| **Runs** | [X task + X rest] |
| **Duration** | [~Xmin] |
| **Preprocessing** | [✅ Ready / 📦 Raw / ⏸️ Blocked] |
| **Storage** | [~X GB] |
| **BIDS Version** | [1.X.X] |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/[DATASET_ID]/` |
| **Raw fMRI** | `/storage/connectome/kimbo/[DATASET_ID]/sub-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/[DATASET_ID]/sub-*/anat/` |
| **Derivatives** | `/storage/connectome/kimbo/[DATASET_ID]/derivatives/` |
| **Annotation** | `/storage/connectome/kimbo/[DATASET_ID]/annotation/` |

### Annotation 파일 목록

| 파일 | 크기 | 행 수 | 설명 |
|------|------|-------|------|
| `[FILE_NAME].csv` | X MB | X,XXX | [설명] |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | 이 데이터셋 | 다른 데이터셋 |
|------|------------|--------------|
| [특성1] | [값] | [비교값] |
| [특성2] | [값] | [비교값] |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

[연구의 과학적 배경과 동기 설명]

**BEACON 활용 가치**:
- [가치1]
- [가치2]

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | [Name] | [Institution] |
| **교신저자** | [Name] | [Institution] |

### 윤리 승인

| 승인 번호 | 내용 |
|----------|------|
| [NUMBER] | [내용] |

---

## 2.3 실험 설계

### Run 구성

| Run | Condition | 자극 | Duration |
|-----|-----------|------|----------|
| run-1 | [condition] | [자극] | ~Xmin |

### 실험 절차

```
1. [단계1]
2. [단계2]
...
```

---

## 2.4 자극 정보

| 항목 | 내용 |
|------|------|
| **콘텐츠** | [설명] |
| **언어** | [언어] |
| **Duration** | [시간] |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | [Manufacturer Model XT] |
| **Coil** | [X-channel Head Coil] |
| **Institution** | [기관명] |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **TR** | [Xms] |
| **TE** | [Xms] |
| **Flip Angle** | [X°] |
| **Voxel Size** | [X × X × X mm] |
| **Slices** | [X] |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | [MP-RAGE / etc.] |
| **Voxel Size** | [X × X × X mm] |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | [X명] |
| **성별** | Female X명 (X%), Male X명 (X%) |
| **연령** | X-X세 (mean: X.XX, std: X.XX) |
| **언어** | [언어] 모국어 화자 |
| **손잡이** | 전원 오른손잡이 / X명 왼손잡이 |

---

## 3.2 성별 분포 분석

```
Female (F): X명 (X%)
Male (M):   X명 (X%)
──────────────────────────
Ratio:      X:1
```

### BM-SEX Task 적합성

| 항목 | 평가 |
|------|------|
| 균형 | [✅ 우수 / ⚠️ 불균형 / ❌ 심각] |
| N | [✅ 충분 / ⚠️ 소규모 / ❌ 부족] |

---

## 3.3 연령 분포 분석

```
Min:  X세
Max:  X세
Mean: X.XX세
Std:  X.XX세
Range: X년
```

### BM-AGE Task 적합성

| 항목 | 평가 |
|------|------|
| Range | [✅ 넓음 / ⚠️ 보통 / ❌ 좁음] |
| 난이도 | [Easy / Medium / Hard] |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/[DATASET_ID]/
├── sub-01/ ~ sub-XX/
│   ├── anat/
│   ├── func/
│   └── [기타]/
├── derivatives/
├── annotation/
├── participants.tsv
├── dataset_description.json
└── README
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | X | X | [✅/⚠️/❌] |
| T1w per subject | 1 | 1 | [✅/⚠️/❌] |
| Task runs per subject | X | X | [✅/⚠️/❌] |
| **Total BOLD files** | X | X | [✅/⚠️/❌] |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | [fMRIPrep X.X.X / N/A] | [✅/❌] |
| **Output Space** | [MNI152NLin2009cAsym:res-2 / N/A] | [✅/❌] |
| **Subjects** | X/X 완료 | [✅/⚠️/❌] |

---

## 4.4 Annotation 파일 상태

| 파일 | 행 수 | 컬럼 | 시간 해상도 | Status |
|------|-------|------|------------|--------|
| `[FILE].csv` | X,XXX | [columns] | [Xms] | [✅/❌] |

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data | ~X GB |
| Derivatives | ~X GB |
| **Total** | **~X GB** |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 [Annotation Type 1]

### 데이터 구조

```csv
[컬럼1],[컬럼2],[컬럼3]
[예시1],[예시2],[예시3]
```

### 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `[column]` | [type] | [unit] | [description] |

### 기술 통계

| 통계량 | 값 |
|--------|-----|
| Count | X,XXX |
| Mean | X.XX |
| Std | X.XX |
| Min | X.XX |
| Max | X.XX |

### 과학적 의미

[이 annotation이 뇌과학적으로 어떤 의미를 가지는지 설명]

### BEACON Task 변환

[이 annotation을 BEACON task로 어떻게 변환할 수 있는지]

---

## 5.2 [Annotation Type 2]

[동일 구조 반복]

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 [고유 특성 1]

### 설명

[특성에 대한 상세 설명]

### BEACON 가치

[BEACON 벤치마크에서 이 특성이 갖는 가치]

---

## 6.2 [고유 특성 2]

[동일 구조 반복]

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | [tasks] | - |
| **Behavioral** | [tasks] | - |
| **Perceptual** | - | [tasks] |
| **Lexical** | - | [tasks] |
| **Syntactic** | - | [tasks] |

---

## 7.2 [Task Category 1]

### BM-[TASK_NAME]

| 항목 | 내용 |
|------|------|
| **Target** | [target 변수] |
| **Input** | [입력 데이터] |
| **Metric** | [평가 지표] |
| **난이도** | [Easy/Medium/Hard] |
| **과학적 가치** | [가치 설명] |

```python
# Implementation hint
[코드 예시]
```

---

## 7.3 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | [task] | [이유] | [Easy/Medium/Hard] |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 상태

| 항목 | 값 |
|------|-----|
| **Pipeline** | [fMRIPrep X.X.X / 필요] |
| **Output Space** | [MNI152NLin2009cAsym:res-2] |
| **Status** | [✅ 완료 / 📦 필요] |

---

## 8.2 Time Alignment

### TR 특성

| 데이터 | 해상도 | TR당 샘플 수 |
|--------|--------|-------------|
| [Annotation] | [Xms] | [X samples] |
| fMRI | [Xms] | 1 volume |

### Alignment 코드

```python
def align_[feature]_to_tr(df, n_trs, tr_ms=[X]):
    """
    [설명]
    """
    # 구현
    pass
```

---

## 8.3 HRF Convolution

### SPM Canonical HRF

```python
def spm_hrf(tr=[X]):
    """HRF for TR=[X]s"""
    # 구현
    pass
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

| 항목 | [이 데이터셋] | [비교1] | [비교2] |
|------|--------------|---------|---------|
| N | X | X | X |
| Scanner | XT | XT | XT |
| TR | Xs | Xs | Xs |
| [특성] | [값] | [값] | [값] |

### 고유 기여

| 측면 | 고유 가치 |
|------|----------|
| [측면1] | [가치] |
| [측면2] | [가치] |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/[dataset_name].py` 생성
- [ ] `[DatasetName]Dataset` 클래스 구현
- [ ] Registry 등록
- [ ] 기본 메서드 구현

## Phase 2: Preprocessing (필요 시)

- [ ] fMRIPrep 스크립트 작성
- [ ] 전처리 실행
- [ ] QC 확인

## Phase 3: Scalar Tasks

- [ ] BM-SEX task 구현
- [ ] BM-AGE task 구현
- [ ] [추가 tasks]

## Phase 4: Timeseries Tasks

- [ ] Time alignment 함수 구현
- [ ] HRF convolution 적용
- [ ] [Task] 구현

## Phase 5: Validation

- [ ] DATASETS.md 상태 업데이트
- [ ] Baseline 측정
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> [Authors] ([Year]). [Title]. *[Journal]*. [DOI]

## 관련 논문

> [Citation 1]
> [Citation 2]

## OpenNeuro 링크

- **[Dataset ID]**: https://openneuro.org/datasets/[ds00XXXX]

## 인용 형식

```bibtex
@article{[key],
  title={[title]},
  author={[authors]},
  journal={[journal]},
  year={[year]},
  doi={[doi]}
}
```

---

> **문서 버전**: v1.0
> **작성일**: [DATE]
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 [DATASET_ID] 통합 문서화
