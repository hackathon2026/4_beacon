# Natural Dialogue Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds004669
> **DOI**: doi:10.18112/openneuro.ds004669.v2.0.2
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
| **Dataset Name** | Natural Dialogue fMRI Dataset |
| **OpenNeuro ID** | [ds004669](https://openneuro.org/datasets/ds004669) |
| **DOI** | [doi:10.18112/openneuro.ds004669.v2.0.2](https://doi.org/10.18112/openneuro.ds004669.v2.0.2) |
| **License** | CC0 |
| **N (Subjects)** | 8 |
| **Age Range** | 20-23세 (mean: 21.13 ± 1.13) |
| **Sex Distribution** | 3F (37.5%), 5M (62.5%) |
| **Language** | Japanese |
| **Scanner** | 3T Siemens Prisma |
| **Coil** | 64-channel Head/Neck |
| **TR** | 1.0s |
| **TE** | 30ms |
| **Flip Angle** | 60° |
| **Voxel Size** | 2mm isotropic |
| **Slices** | 72 |
| **Multiband** | Factor 6 |
| **Runs per Subject** | 14-27 (mean: 22.5) |
| **Sessions per Subject** | 3-4 |
| **Total BOLD Files** | 180 |
| **Duration per Subject** | ~27 runs × ~7min = ~3h |
| **Preprocessing** | ✅ Ready (author-provided derivatives) |
| **Raw Storage** | ~84 GB |
| **Derivatives Storage** | ~354 GB |
| **Total Storage** | ~438 GB |
| **BIDS Version** | 1.4.0 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds004669/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds004669/sub-*/ses-*/func/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds004669/sub-*/ses-1/anat/` |
| **Preprocessed Data** | `/storage/connectome/kimbo/ds004669/derivative/preprocessed_data/` |
| **FreeSurfer ROI** | `/storage/connectome/kimbo/ds004669/derivative/fsROI/` |
| **Pycortex DB** | `/storage/connectome/kimbo/ds004669/derivative/pycortex_db/` |
| **Results** | `/storage/connectome/kimbo/ds004669/derivative/results/` |

### Derivatives 파일 목록 (per subject)

| 파일 | 크기 | 설명 |
|------|------|------|
| `sub-*_task-dialogue_bold.hdf` | ~3.7 GB | Preprocessed BOLD timeseries |
| `sub-*_chatgptneox_cl-*.hdf` | ~5.5-6 GB | GPT-NeoX embeddings (context length 1,2,4,16,32) |
| `sub-*_chatgptneox_unified_cl-*.hdf` | ~4.8-5 GB | Unified GPT-NeoX embeddings |
| `sub-*_gpt_nprandom.hdf` | ~260 MB | Random baseline embeddings |
| `sub-*_headmotion.hdf` | ~0.6 MB | Head motion parameters |
| `target.nii` | ~2 MB | Target brain mask |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | 이 데이터셋 | 다른 BEACON 데이터셋 |
|------|------------|---------------------|
| **Paradigm** | Interactive dialogue (production + comprehension) | Passive listening/watching |
| **Language** | Japanese | English, Mandarin, Korean, Chinese |
| **Per-subject data** | ~3h (22-27 runs) | ~0.5-1.5h typically |
| **LLM embeddings** | GPT-NeoX pre-computed | Not included |
| **Timescale analysis** | Multi-scale (1-32s) | Single timescale |
| **Speech production** | ✅ Included | ❌ Not available |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

이 연구는 **자연스러운 대화 상황에서 언어 정보가 뇌에서 어떻게 다중 시간 척도로 조직화되는지**를 밝히고자 했습니다. 기존 언어 fMRI 연구들은 대부분 수동적 청취(passive listening)에 초점을 맞추었으나, 실제 언어 사용은 발화와 이해가 동시에 일어나는 상호작용적 과정입니다.

### 핵심 연구 질문

1. 언어 산출(production)과 이해(comprehension)가 같은 뇌 표상을 공유하는가?
2. 대화 내용은 어떤 시간 척도(1초-32초)로 피질에 표상되는가?
3. 언어 정보 처리의 시간적 계층 구조는 어떻게 조직되어 있는가?

### 핵심 발견

- 언어 산출과 이해는 **공통된 신경 표상**을 공유함
- **1-32초** 범위의 다중 시간 척도가 피질에 계층적으로 조직됨
- 짧은 시간 척도(~1s): 청각/운동 피질
- 긴 시간 척도(~32s): 측두-두정 접합부(TPJ), 내측 전두엽(mPFC)

**BEACON 활용 가치**:
- **유일한 대화 데이터셋**: 언어 산출 연구 가능
- **시간 척도 분석**: Foundation model의 temporal integration 능력 평가
- **Dense sampling**: 개인 내 변동성 연구에 적합
- **LLM 임베딩 포함**: Brain-language alignment 연구 가속화

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Masahiro Yamashita | CiNet (NICT), Osaka |
| **공동저자** | Rieko Kubo | CiNet (NICT), Osaka |
| **교신저자** | Shinji Nishimoto | Osaka University / CiNet |

### 연구 기관

- **Center for Information and Neural Networks (CiNet)**: NICT 산하 뇌과학 연구센터
- **Osaka University**: 일본 오사카 대학교

### 윤리 승인

| 승인 기관 | 내용 |
|----------|------|
| NICT 윤리위원회 | 실험 프로토콜 승인, 모든 참가자 서면 동의 |

### 펀딩

- ERATO JPMJER1801
- CREST JPMJCR18A5
- MIRAI JPMJMI19D1
- AIP JPMJCR24U2
- JSPS JP23H05493, JP24H00619

---

## 2.3 실험 설계

### 전체 구조

- **세션**: 3-4 sessions per subject (여러 날에 걸쳐 진행)
- **Run**: 14-27 runs per subject (평균 22.5 runs)
- **Run당 시간**: ~7분 (430 TRs)

### Run 구성

각 run은 다음과 같은 대화 주제 중 하나를 다룸:

| 주제 | 설명 | 언어 특성 |
|------|------|----------|
| 자기소개 | Self-introduction | 개인 정보, 일상 |
| 좋아하는 수업 | Favorite classes | 학문, 관심사 |
| 취미 | Hobbies | 여가, 활동 |
| 여행 경험 | Travel experiences | 서사, 장소 |
| 기타 | Various topics | 다양한 어휘 |

### 실험 절차

```
1. 피험자가 스캐너에 들어감
2. 실험자(Kubo)가 intercom을 통해 대화 시작
3. 양방향 대화 진행 (~7분)
   - 피험자가 말할 때: Production
   - 피험자가 들을 때: Comprehension
4. Run 종료 후 다음 주제로 전환
5. 세션당 6-8 runs 수행
```

### 대화 특성

| 항목 | 값 |
|------|-----|
| 말하기/듣기 비율 | 약 50:50 |
| Turn-taking 빈도 | 자연스러운 대화 패턴 |
| 언어 | 일본어 (모국어) |

---

## 2.4 자극 정보

| 항목 | 내용 |
|------|------|
| **유형** | Interactive dialogue (양방향 대화) |
| **언어** | Japanese (일본어) |
| **대화 상대** | 연구자 (Rieko Kubo) |
| **전송 방식** | MRI-compatible intercom |
| **Duration** | ~7분/run × 22.5 runs = ~2.6h |

### 기존 데이터셋과의 차이

| 항목 | Natural Dialogue | Narratives | Le Petit Prince |
|------|-----------------|------------|-----------------|
| 상호작용 | ✅ 양방향 | ❌ 수동 청취 | ❌ 수동 청취 |
| 발화 | ✅ 참가자 발화 | ❌ 없음 | ❌ 없음 |
| 스크립트 | ❌ 자연스러운 대화 | ✅ 고정 | ✅ 고정 |
| 언어 | 일본어 | 영어 | EN/CN/FR |

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Prisma 3T |
| **Coil** | 64-channel Head/Neck (HeadNeck_64) |
| **Institution** | CiNet (NICT), Osaka |
| **Software** | syngo MR E11 |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | EPI (2D) |
| **TR** | 1000ms |
| **TE** | 30ms |
| **Flip Angle** | 60° |
| **Voxel Size** | 2.0 × 2.0 × 2.0 mm |
| **Slices** | 72 (whole brain) |
| **Slice Thickness** | 2mm |
| **Multiband Factor** | 6 |
| **Base Resolution** | 96 × 96 |
| **Phase Encoding** | AP (anterior-posterior) |
| **Partial Fourier** | 6/8 (0.75) |
| **Volumes per Run** | 430 TRs |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MP-RAGE |
| **Session** | ses-1 only |
| **Voxel Size** | 1mm isotropic (estimated) |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 8명 |
| **성별** | Female 3명 (37.5%), Male 5명 (62.5%) |
| **연령** | 20-23세 (mean: 21.13, std: 1.13) |
| **언어** | 일본어 모국어 화자 |
| **손잡이** | 전원 오른손잡이 (r) |

### 개별 피험자 정보

| Subject | Age | Sex | Sessions | Runs |
|---------|-----|-----|----------|------|
| sub-OSU01 | 22 | M | 4 | 27 |
| sub-OSU02 | 22 | M | 3 | 25 |
| sub-OSU03 | 23 | M | 3 | 27 |
| sub-OSU04 | 22 | F | 4 | 24 |
| sub-OSU05 | 20 | M | 3 | 14 |
| sub-OSU06 | 20 | F | 4 | 16 |
| sub-OSU07 | 20 | F | 4 | 27 |
| sub-OSU08 | 20 | M | 4 | 20 |

---

## 3.2 성별 분포 분석

```
Female (F): 3명 (37.5%)  ███░░░░░░░
Male (M):   5명 (62.5%)  ██████░░░░
──────────────────────────────────
Ratio:      1.67:1 (M:F)
```

### BM-SEX Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| 균형 | ⚠️ 불균형 | 62.5% Male, 37.5% Female |
| N | ❌ 부족 | 8명은 통계적으로 매우 작음 |
| **결론** | ❌ **부적합** | BM-SEX task에 사용하기 어려움 |

---

## 3.3 연령 분포 분석

```
Min:   20세
Max:   23세
Mean:  21.13세
Std:   1.13세
Range: 3년
```

### 연령 분포 시각화

```
20세: ████ (4명: OSU05, OSU06, OSU07, OSU08)
21세:      (0명)
22세: ███  (3명: OSU01, OSU02, OSU04)
23세: █    (1명: OSU03)
```

### BM-AGE Task 적합성

| 항목 | 평가 | 설명 |
|------|------|------|
| Range | ❌ 매우 좁음 | 3년 범위 (20-23) |
| N | ❌ 부족 | 8명 |
| 난이도 | Impossible | Regression 불가능 |
| **결론** | ❌ **부적합** | BM-AGE task에 사용 불가 |

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds004669/
├── sub-OSU01/ ~ sub-OSU08/
│   ├── ses-1/ (all subjects)
│   │   ├── anat/
│   │   │   ├── sub-*_ses-1_T1w.json
│   │   │   └── sub-*_ses-1_T1w.nii.gz
│   │   └── func/
│   │       ├── sub-*_ses-1_task-dialogue_run-*_bold.json
│   │       └── sub-*_ses-1_task-dialogue_run-*_bold.nii.gz
│   ├── ses-2/ ~ ses-4/ (varies by subject)
│   │   └── func/
│   │       └── (same structure)
├── derivative/
│   ├── preprocessed_data/   # Preprocessed BOLD + GPT embeddings
│   ├── fsROI/               # FreeSurfer ROIs
│   ├── pycortex_db/         # Pycortex visualization DB
│   └── results/             # Sample analysis results
├── participants.tsv
├── participants.json
├── dataset_description.json
└── README
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects | 8 | 8 | ✅ |
| T1w per subject | 1 | 1 | ✅ |
| Runs per subject | ~27 | 14-27 | ⚠️ Varies |
| **Total BOLD files** | ~200 | 180 | ✅ |
| Sessions per subject | 3-4 | 3-4 | ✅ |

### Run 분포

| Subject | Sessions | Runs | Notes |
|---------|----------|------|-------|
| sub-OSU01 | 4 | 27 | Complete |
| sub-OSU02 | 3 | 25 | Complete |
| sub-OSU03 | 3 | 27 | Complete |
| sub-OSU04 | 4 | 24 | Complete |
| sub-OSU05 | 3 | **14** | ⚠️ Fewer runs |
| sub-OSU06 | 4 | **16** | ⚠️ Fewer runs |
| sub-OSU07 | 4 | 27 | Complete |
| sub-OSU08 | 4 | 20 | Complete |

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | Author-provided (custom) | ✅ |
| **fMRIPrep** | Not used | N/A |
| **Subjects** | 8/8 완료 | ✅ |
| **GPT Embeddings** | Pre-computed | ✅ |
| **FreeSurfer ROI** | 8/8 완료 | ✅ |

### Derivative 파일 상세

**Preprocessed BOLD (per subject)**:
- `sub-*_task-dialogue_bold.hdf`: ~3.7 GB
- Format: HDF5
- Content: Voxel-wise BOLD timeseries (all runs concatenated)

**GPT-NeoX Embeddings (per subject)**:
- `sub-*_chatgptneox_cl-{1,2,4,16,32}.hdf`: ~5.5-6 GB each
- Context lengths: 1, 2, 4, 16, 32 tokens
- Purpose: Multi-timescale language encoding

**Unified Embeddings (per subject)**:
- `sub-*_chatgptneox_unified_cl-{1,8,32}.hdf`: ~4.8-5 GB each
- Production + Comprehension combined model

---

## 4.4 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw BOLD | ~84 GB |
| Preprocessed data | ~354 GB |
| fsROI + Pycortex | ~4 GB |
| **Total** | **~438 GB** |

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 GPT-NeoX Embeddings

### 데이터 구조

저자가 제공한 GPT-NeoX 임베딩은 HDF5 형식으로 저장되어 있습니다.

| 파일 패턴 | Context Length | 용도 |
|----------|---------------|------|
| `chatgptneox_cl-1.hdf` | 1 token | 단어 수준 임베딩 |
| `chatgptneox_cl-2.hdf` | 2 tokens | Bigram 문맥 |
| `chatgptneox_cl-4.hdf` | 4 tokens | 단문 문맥 |
| `chatgptneox_cl-16.hdf` | 16 tokens | 문장 수준 문맥 |
| `chatgptneox_cl-32.hdf` | 32 tokens | 다중 문장 문맥 |

### 과학적 의미

**Multi-timescale encoding**:
- 짧은 context (cl-1, cl-2): 음소, 단어 수준의 청각/운동 표상
- 중간 context (cl-4, cl-16): 문장 수준의 구문/의미 표상
- 긴 context (cl-32): 담화 수준의 서사/맥락 표상

**Production vs Comprehension**:
- 별도 모델로 분리 가능 (저자 분석 참조)
- 통합 모델(unified)도 제공됨

### BEACON Task 변환

```python
# LLM Alignment Task 예시
def compute_brain_llm_correlation(bold_hdf, gpt_hdf, context_length):
    """
    뇌 활동과 GPT 임베딩 간의 상관 계산

    Returns:
        correlation: voxel-wise correlation with GPT embeddings
    """
    pass
```

---

## 5.2 Head Motion Parameters

### 데이터 구조

| 파일 | 내용 | 크기 |
|------|------|------|
| `sub-*_headmotion.hdf` | 6 motion parameters (3 translation, 3 rotation) | ~0.6 MB |

### BEACON 활용

- Motion QC 지표로 활용 가능
- 고품질 참가자 선별에 사용

---

## 5.3 FreeSurfer ROI

### 데이터 구조

| 파일 | 내용 |
|------|------|
| `fsROI.mat` | 전체 ROI 정의 |
| `vset_*.mat` | 개별 ROI vertex sets (100-375번) |
| `vset_info.mat` | ROI 메타데이터 |

### ROI 분류

- **99-109**: Lateral temporal/frontal (언어 영역)
- **111-129**: Medial temporal/frontal
- **201-275**: Lateral parietal/occipital
- **301-375**: Medial parietal/occipital

### BEACON 활용

저자 제공 ROI를 사용한 region-based 분석 가능

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 유일한 대화형 fMRI 데이터셋

### 설명

Natural Dialogue는 **BEACON 내 유일하게 실제 양방향 대화를 포함**하는 데이터셋입니다. 참가자가 능동적으로 발화하는 동시에 상대방의 말을 이해해야 하는 자연스러운 대화 상황을 연구할 수 있습니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Language Production** | 유일하게 발화 관련 뇌 활동 연구 가능 |
| **Turn-taking** | 대화 교대 타이밍의 신경 기반 |
| **Shared Representation** | 산출-이해 공유 표상 검증 |

---

## 6.2 일본어 유일 데이터셋

### 설명

BEACON 내 일본어를 사용하는 유일한 데이터셋입니다.

### 언어적 특성

| 특성 | 일본어 | 영어 | 중국어 |
|------|--------|------|--------|
| 어순 | SOV | SVO | SVO |
| 굴절 | 교착어 | 굴절어 | 고립어 |
| 문자 | 가나 + 한자 | 알파벳 | 한자 |
| 형태소 | 풍부 | 보통 | 최소 |

### BEACON 가치

- Cross-linguistic 일반화 연구
- 언어 특화 vs 언어 보편적 표상 구분

---

## 6.3 Dense Per-Subject Sampling

### 설명

피험자당 **~3시간 (22-27 runs)**의 데이터가 있어 개인 내 분석에 매우 적합합니다.

### 비교

| 데이터셋 | Per-subject duration |
|---------|---------------------|
| Natural Dialogue | **~3h (22-27 runs)** |
| UT Austin NL | ~6-9.5h |
| Le Petit Prince | ~1.5h |
| Narratives | ~0.5-1h |
| SONG | ~1.7h |

### BEACON 가치

- Individual difference 연구
- Within-subject reliability 평가
- Noise ceiling 추정

---

## 6.4 Pre-computed LLM Embeddings

### 설명

저자가 **GPT-NeoX 임베딩**을 multi-context length로 미리 계산하여 제공합니다.

### 제공 임베딩

| Model | Context Lengths | Total Files/Subject |
|-------|----------------|---------------------|
| GPT-NeoX | 1, 2, 4, 16, 32 | 5 |
| GPT-NeoX Unified | 1, 8, 32 | 3 |
| Random baseline | N/A | 1 |

### BEACON 가치

- Brain-LLM alignment 연구 즉시 가능
- Encoding model 학습에 직접 활용
- 다른 LLM과 비교 연구

---

## 6.5 Multi-Timescale Neural Organization

### 설명

원 논문의 핵심 발견인 **1-32초 시간 척도의 계층적 조직**을 연구할 수 있습니다.

### 시간 척도 계층

| Timescale | Brain Regions | Function |
|-----------|---------------|----------|
| ~1s | Primary auditory, Motor | Phoneme, Articulation |
| ~2-4s | STG, IFG | Word, Morpheme |
| ~8-16s | Angular gyrus, TPJ | Sentence, Clause |
| ~32s | mPFC, Precuneus | Discourse, Context |

### BEACON 가치

- Foundation model의 temporal integration 능력 평가
- Multi-scale representation 학습 검증

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | ❌ (N=8, 부적합) | - |
| **Neural-LLM** | BM-LLM-ALIGN | BM-LLM-PREDICT |
| **Production/Comprehension** | BM-PROD-COMP-CLASSIFY | - |
| **Timescale** | - | BM-TIMESCALE-ENCODE |

---

## 7.2 Proposed Tasks

### BM-LLM-ALIGN: Brain-LLM Alignment Score

| 항목 | 내용 |
|------|------|
| **Target** | GPT-NeoX embedding ~ Brain correlation |
| **Input** | Preprocessed BOLD timeseries |
| **Metric** | Pearson correlation, R² |
| **난이도** | Medium |
| **과학적 가치** | LLM이 뇌의 언어 표상을 얼마나 잘 모델링하는가 |

```python
# Implementation hint
def bm_llm_align(bold_data, gpt_embeddings, roi_mask):
    """
    Compute brain-LLM alignment score for each ROI

    Args:
        bold_data: (n_trs, n_voxels) preprocessed BOLD
        gpt_embeddings: (n_trs, n_features) GPT embeddings
        roi_mask: ROI definition

    Returns:
        alignment_scores: (n_rois,) correlation per ROI
    """
    from himalaya.ridge import RidgeCV
    # Banded ridge regression as in original paper
    pass
```

---

### BM-PROD-COMP-CLASSIFY: Production vs Comprehension Classification

| 항목 | 내용 |
|------|------|
| **Target** | Production (speaking) vs Comprehension (listening) |
| **Input** | TR-level BOLD patterns |
| **Metric** | Accuracy, F1 |
| **난이도** | Medium |
| **과학적 가치** | 언어 산출과 이해의 신경 분리 가능성 |

---

### BM-TIMESCALE-ENCODE: Multi-Timescale Encoding

| 항목 | 내용 |
|------|------|
| **Target** | Context length prediction (1, 2, 4, 16, 32 tokens) |
| **Input** | BOLD patterns from different brain regions |
| **Metric** | Correlation difference between timescales |
| **난이도** | Hard |
| **과학적 가치** | 뇌 영역별 시간 통합 특성 |

---

## 7.3 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | BM-LLM-ALIGN | 저자 제공 임베딩으로 즉시 구현 가능 | Easy |
| 2 | BM-PROD-COMP-CLASSIFY | 대화 데이터의 고유 가치 활용 | Medium |
| 3 | BM-TIMESCALE-ENCODE | 원 논문의 핵심 발견 재현 | Hard |

---

## 7.4 부적합 Tasks

| Task | 이유 |
|------|------|
| BM-SEX | N=8 (부족), 불균형 (3F:5M) |
| BM-AGE | N=8 (부족), Range=3년 (부족) |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 저자 제공 전처리

| 항목 | 값 |
|------|-----|
| **Pipeline** | Custom (저자 자체 파이프라인) |
| **fMRIPrep** | 미사용 |
| **FreeSurfer** | 6.0 사용 |
| **Output Format** | HDF5 |
| **Status** | ✅ 완료 |

### 전처리 단계 (추정)

1. Motion correction
2. Slice timing correction
3. Normalization (MNI space로 추정)
4. Smoothing (optional)
5. Detrending
6. Z-scoring

---

## 8.2 fMRIPrep 필요성 평가

| 고려사항 | 평가 |
|---------|------|
| 저자 전처리 품질 | ✅ Nature Human Behaviour 게재 수준 |
| 표준화 필요성 | ⚠️ BEACON 일관성 위해 고려 가능 |
| 리소스 | 180 BOLD × ~1h = ~180h CPU |

**결론**: 저자 제공 derivatives 우선 사용, 필요시 fMRIPrep 추가

---

## 8.3 Time Alignment

### TR 특성

| 데이터 | 해상도 | TR당 샘플 수 |
|--------|--------|-------------|
| GPT embeddings | TR-aligned | 1 |
| BOLD | 1000ms | 1 |

저자가 이미 GPT 임베딩을 TR에 맞춰 정렬했으므로 추가 정렬 불필요

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Language Domain 비교

| 항목 | Natural Dialogue | Narratives | Le Petit Prince | UT Austin NL |
|------|-----------------|------------|-----------------|--------------|
| **N** | 8 | 345 | 112 | 8 |
| **Scanner** | 3T | 3T | 3T | 3T |
| **TR** | 1.0s | 1.5s | 2.0s | 2.0s |
| **Language** | Japanese | English | EN/CN/FR | English |
| **Paradigm** | Dialogue | Passive | Passive | Passive |
| **Production** | ✅ | ❌ | ❌ | ❌ |
| **LLM Embeddings** | ✅ Pre-computed | ❌ | ✅ Available | ✅ Available |
| **Per-subject data** | ~3h | ~0.5-1h | ~1.5h | ~6-9.5h |

## 9.2 고유 기여

| 측면 | Natural Dialogue의 고유 가치 |
|------|----------------------------|
| **Interactivity** | BEACON 내 유일한 양방향 대화 |
| **Language production** | 발화 관련 뇌 활동 연구 가능 |
| **Japanese** | Cross-linguistic 연구 확장 |
| **LLM-ready** | 즉시 사용 가능한 GPT 임베딩 |
| **Multi-timescale** | 1-32s 시간 척도 분석 가능 |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/natural_dialogue.py` 생성
- [ ] `NaturalDialogueDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("natural_dialogue")`
- [ ] HDF5 로딩 함수 구현

## Phase 2: Preprocessing (선택적)

- [ ] fMRIPrep 스크립트 작성 (필요시)
- [ ] 저자 derivatives와 품질 비교

## Phase 3: LLM Alignment Task

- [ ] GPT embedding 로딩 함수
- [ ] Ridge regression 모델 구현
- [ ] BM-LLM-ALIGN task 구현
- [ ] Baseline 성능 측정

## Phase 4: Novel Tasks

- [ ] BM-PROD-COMP-CLASSIFY 구현
- [ ] BM-TIMESCALE-ENCODE 구현

## Phase 5: Validation

- [ ] DATASETS.md 상태 업데이트
- [ ] 결과 문서화
- [ ] Web UI 통합

---

# Part XI: References and Resources (참고 자료)

## 원 논문

> Yamashita, M., Kubo, R., & Nishimoto, S. (2025). Conversational content is organized across multiple timescales in the brain. *Nature Human Behaviour*. https://doi.org/10.1038/s41562-025-02231-4

## GitHub Repository

> https://github.com/yamashita-lang/dialogue

Analysis code for banded ridge regression, permutation tests, and visualization.

## OpenNeuro 링크

- **ds004669**: https://openneuro.org/datasets/ds004669

## 인용 형식

```bibtex
@article{yamashita2025dialogue,
  title={Conversational content is organized across multiple timescales in the brain},
  author={Yamashita, Masahiro and Kubo, Rieko and Nishimoto, Shinji},
  journal={Nature Human Behaviour},
  year={2025},
  doi={10.1038/s41562-025-02231-4}
}
```

## 관련 방법론

- **Himalaya**: Banded ridge regression library
  - https://github.com/gallantlab/himalaya
- **Pycortex**: Cortical visualization
  - https://github.com/gallantlab/pycortex

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 ds004669 통합 문서화
