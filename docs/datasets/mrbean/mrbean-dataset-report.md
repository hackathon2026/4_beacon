# Mr. Bean (Narrative Puzzle) Dataset Report & Task Proposal for BEACON

> 작성일: 2025-12-29
> 작성자: Claude (with Bogyeom)
> 목적: BEACON 벤치마크용 Mr. Bean 데이터셋 분석, 전처리 전략, Task 제안

---

## 1. 개괄 설명

| 항목 | 내용 |
|------|------|
| **Dataset Name** | Mr. Bean (Narrative Puzzle / NarrativePuzzle) |
| **OpenNeuro ID** | [ds005215](https://openneuro.org/datasets/ds005215) |
| **DOI** | 10.18112/openneuro.ds005215.v1.0.2 |
| **License** | CC0 (Public Domain) |
| **Publication** | Communications Biology 2025 |
| **Paper DOI** | [10.1038/s42003-025-08377-1](https://doi.org/10.1038/s42003-025-08377-1) |

### 데이터 위치

| 구분 | 경로 |
|------|------|
| **Raw fMRI** | `/storage/bigdata/Mr_Bean/brain_data/` |
| **Preprocessed (ROI only)** | `/storage/bigdata/Mr_Bean/NarrativePuzzle/_DATA/` |
| **Analysis Code** | `/storage/bigdata/Mr_Bean/NarrativePuzzle/` |
| **GitHub** | [jwparks/NarrativePuzzle](https://github.com/jwparks/NarrativePuzzle) |

---

## 2. 연구팀 및 기관

| 저자 | 역할 |
|------|------|
| **Jiwoong Park** | 제1저자 |
| **Hayoung Song** | 공동저자 |
| **Won Mok Shim** | 교신저자, 성균관대 부교수 |

**소속**:
- Center for Neuroscience Imaging Research (CNIR), Institute for Basic Science (IBS)
- Department of Biomedical Engineering, Sungkyunkwan University (SKKU)

---

## 3. 피험자 정보

| 항목 | 값 |
|------|-----|
| **최종 N** | **65명** |
| **언어** | 한국어 모국어 화자 |
| **Subject ID 형식** | 5자리 영숫자 (예: sub-0A4MV, sub-EZ9NM) |

### Subject ID 목록 (65명)

```
sub-0A4MV, sub-27IXQ, sub-28E84, sub-28OBV, sub-3L109, sub-3UYSS, sub-4G9A5,
sub-4T7NM, sub-6HW3V, sub-6PEOF, sub-8PIML, sub-8WJAP, sub-98UT7, sub-9ADGJ,
sub-9HMVR, sub-AVQEZ, sub-AYDLR, sub-BBN4K, sub-BG4CW, sub-D1FKN, sub-DBQ8H,
sub-EDOP8, sub-ENN9N, sub-EZ9NM, sub-F61IR, sub-FG8PD, sub-G6RPG, sub-GPMCX,
sub-H8QL5, sub-IC2KG, sub-JASQ6, sub-JVPPA, sub-JVSIQ, sub-JVT46, sub-KH33B,
sub-L05R3, sub-M1ZRL, sub-NAD3W, sub-NDX5S, sub-NOVID, sub-NZJZN, sub-OE7EZ,
sub-OWWAF, sub-PQ8JD, sub-R3JA3, sub-RTFX9, sub-RUQON, sub-S3I4J, sub-SPHBN,
sub-T6FHZ, sub-TIJD1, sub-TPNCU, sub-TV7EF, sub-UKF5L, sub-WF939, sub-WLC4O,
sub-WP8SX, sub-X5RE0, sub-XAKBX, sub-XFQA1, sub-XZ9SS, sub-YJBI8, sub-YLWD1,
sub-Z0MJJ, sub-ZOVPY
```

---

## 4. 자극 정보: Mr. Bean

### 영화 개요

| 항목 | 내용 |
|------|------|
| **원작** | Mr. Bean (영국 코미디) |
| **사용 장면** | 미술관 방문 에피소드 |
| **언어** | 대사 없음 (비언어적, 슬랩스틱 코미디) |
| **총 길이** | **610 TRs = ~10.2분** |

### Scrambled Narrative Paradigm

이 연구의 핵심 패러다임은 **temporally scrambled movie**입니다:

```
원래 순서:   1 → 2 → 3 → 4 → ... → 17
Scrambled:  14 → 5 → 11 → 15 → 2 → 9 → 3 → 13 → 4 → 8 → 12 → 17 → 10 → 7 → 1 → 16 → 6
```

**왜 이렇게 설계했는가?**

1. **Event Sequencing 능력 측정**: 뒤섞인 영상을 보고 원래 순서를 추론하는 능력
2. **Content vs. Ordering 분리**: 내용 기억과 순서 기억을 독립적으로 평가
3. **해마의 역할 규명**: 순서 재구성 시 해마-vmPFC 연결성이 중요함을 발견

### Event 구조 (46개 sub-events)

```
Event 1:  0-8초    미스터빈이 영국 미술관에 도착하여 차를 주차함
Event 2:  8-20초   미스터빈이 주차 단속 경찰을 발견하고 어떻게 피할지 궁리함
Event 3: 20-42초   미스터빈이 다리 모형과 스패너를 이용해서 자동차 수리하는 척 함
Event 4: 42-52초   미스터빈이 미술관 들어감, 미술관 사진 찍음
... (총 46개 sub-events)
```

---

## 5. fMRI 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Prisma 3T |
| **Coil** | 64-channel Head/Neck |
| **Institution** | SKKU (성균관대) |
| **Software** | syngo MR E11 |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **TR** | **1.0s** |
| **TE** | 30ms |
| **Flip Angle** | 90° |
| **Voxel Size** | **3mm isotropic** |
| **Slices** | 48 |
| **Matrix** | 80 × 80 |
| **Multiband Factor** | 3 |
| **GRAPPA** | 2 |
| **Total TRs** | 610 |

### 위상 부호화 정보 (SDC에 중요!)

```json
{
  "PhaseEncodingDirection": "j-",
  "EffectiveEchoSpacing": 0.000274997,
  "TotalReadoutTime": 0.0217248
}
```

**중요**: `PhaseEncodingDirection`이 있어서 **SYN-SDC 사용 가능**합니다!

---

## 6. 논문 핵심 분석

### 연구 질문

> "내러티브 이해 중 해마는 어떻게 개별 이벤트를 인코딩하고, 이를 일관된 이야기로 재구성하는가?"

### 핵심 발견: 두 가지 해마 시스템

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Two Hippocampal Systems                           │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  1. Hippocampus-PMC System (Event Encoding)                         │
│     ├── 역할: 개별 이벤트의 내용 인코딩                               │
│     ├── 활성 시점: Event boundary 직후                               │
│     └── 예측: Content Score (내용 기억 정확도)                        │
│                                                                      │
│  2. Hippocampus-vmPFC System (Sequence Integration)                 │
│     ├── 역할: 이벤트들을 시간 순서로 통합                             │
│     ├── 활성 시점: 과거-현재 정보 통합 시점 (LLM으로 식별)            │
│     └── 예측: Ordering Score (순서 기억 정확도)                       │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 분석 방법론

1. **Behavioral Measures**
   - **Content Score**: recall과 영화 annotation의 semantic similarity (LDA topic model)
   - **Ordering Score**: recall 순서와 원래 순서의 temporal correlation

2. **Functional Connectivity**
   - Hippocampus seed regions
   - Cortical ROIs: Schaefer atlas (100-1000 parcels)
   - Subcortical ROIs: 36 regions

3. **LLM 기반 시점 식별**
   - BERT NSP (Next Sentence Prediction)로 narrative coherence 측정
   - "순서 재구성 시점" (sequencing moments)을 데이터 기반으로 식별

### 뇌과학적 함의

| 발견 | 의미 |
|------|------|
| **Hippocampus-PMC** | 해마가 후내측피질과 협력하여 에피소드 기억 형성 |
| **Hippocampus-vmPFC** | 해마가 복내측전전두엽과 협력하여 스키마 통합 |
| **LLM-brain 일치** | 언어모델이 예측하는 "통합 시점"과 뇌 활동 일치 |

---

## 7. 랩서버 데이터 분석 결과

### 현재 데이터 상태

```
/storage/bigdata/Mr_Bean/
├── brain_data/                    # Raw fMRI (BIDS format)
│   ├── sub-*/anat/T1w.nii.gz     # ✅ 65명 모두 다운로드됨
│   ├── sub-*/func/*_bold.nii.gz  # ✅ 65명 모두 다운로드됨
│   └── derivatives/               # ❌ 없음 (fMRIPrep 안됨)
│
└── NarrativePuzzle/               # Analysis code & preprocessed data
    ├── _DATA/                     # ⚠️ ROI timeseries만 있음
    │   ├── cortical_timeseries.npy     # (65, 10) - 10개 parcellation
    │   ├── hippocampal_timeseries.npy  # (65, 610)
    │   ├── subcortical_timeseries.npy  # (65, 610, 36)
    │   ├── content_score.npy           # (65,) - 행동 데이터
    │   └── ordering_score.npy          # (65,) - 행동 데이터
    └── utils/
        ├── behavioral_data/       # 65명의 recall transcript (한국어)
        └── brain_atlas/           # Schaefer atlas (100-1000 parcels)
```

### 전처리 상태 분석

| 데이터 유형 | 상태 | 파일 |
|------------|------|------|
| Raw T1w | ✅ 다운로드됨 | `sub-*/anat/sub-*_T1w.nii.gz` |
| Raw BOLD | ✅ 다운로드됨 | `sub-*/func/sub-*_task-filmrecall_run-01_bold.nii.gz` |
| fMRIPrep 결과 | ❌ **없음** | derivatives/ 폴더 없음 |
| MNI 공간 4D | ❌ **없음** | voxel-level 분석 불가 |
| ROI timeseries | ✅ 있음 | `cortical_timeseries.npy` 등 |

### 결론: fMRIPrep 전처리 필요

**저자들이 공개한 것**:
- Raw fMRI 데이터 (OpenNeuro)
- 최종 ROI timeseries (GitHub)

**저자들이 공개하지 않은 것**:
- fMRIPrep 중간 결과물 (MNI 공간 4D .nii.gz)
- 전처리 파이프라인 상세 설정

**BEACON에서 필요한 것**:
- SwiFT/NeuroMamba: 96³ voxel 입력 → fMRIPrep MNI 공간 데이터 필요
- Brain-JEPA: 450 ROI → Schaefer400 사용 가능하지만, 우리 파이프라인 일관성 위해 재전처리 권장

---

## 8. fMRIPrep 전처리 전략

### 권장 fMRIPrep 설정

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_mrbean
#SBATCH --nodelist=node2          # CPU-only node
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=4:00:00
#SBATCH --output=logs/fmriprep_%a.out
#SBATCH --error=logs/fmriprep_%a.err
#SBATCH --array=1-65%8            # 65명, 동시 8개

# Subject 리스트에서 현재 subject 가져오기
SUBJECTS=($(ls -d /storage/bigdata/Mr_Bean/brain_data/sub-* | xargs -n1 basename))
SUBJECT=${SUBJECTS[$SLURM_ARRAY_TASK_ID-1]}

singularity run --cleanenv \
    -B /storage/bigdata/Mr_Bean/brain_data:/data:ro \
    -B /storage/connectome/kimbo/Mr_Bean/derivatives:/out \
    -B /storage/connectome/kimbo/work/fmriprep_mrbean:/work \
    -B /storage/connectome/kimbo/freesurfer_license.txt:/opt/freesurfer/license.txt \
    /storage/connectome/singularity_images/fmriprep-24.0.1.sif \
    /data /out participant \
    --participant-label ${SUBJECT#sub-} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 8 \
    --omp-nthreads 4 \
    --mem-mb 28000 \
    --skip_bids_validation \
    --work-dir /work/${SUBJECT}
```

### 주요 옵션 설명

| 옵션 | 설정 | 이유 |
|------|------|------|
| `--use-syn-sdc` | **사용** | PhaseEncodingDirection 있어서 fieldmap-less SDC 가능! |
| `--fs-no-reconall` | 사용 | FreeSurfer 생략으로 시간 대폭 절약 |
| `--output-spaces` | MNI152NLin2009cAsym:res-2 | SwiFT/Brain-JEPA 표준 공간 |
| `res-2` | 2mm | 96³ voxel로 리샘플링 효율적 |
| `--nprocs 8` | 8개 | node2 CPU 최적화 |
| `--mem-mb 28000` | 28GB | 32GB 중 여유분 확보 |

### 왜 SYN-SDC가 가능한가?

```
Mr. Bean 데이터:
  - PhaseEncodingDirection: "j-" ✅
  - EffectiveEchoSpacing: 0.000274997 ✅
  - TotalReadoutTime: 0.0217248 ✅

→ Fieldmap 없어도 SYN-SDC로 distortion correction 가능!
→ Sherlock보다 정밀한 전처리 가능
```

### 예상 소요 시간

| 항목 | 값 |
|------|-----|
| **Subject당 예상 시간** | ~30분 (1 run, 610 TRs, fs-no-reconall) |
| **동시 실행** | 8개 (node2 기준) |
| **총 소요 시간** | ~4-5시간 |
| **필요 디스크** | ~50GB (derivatives + work) |

### 다른 데이터셋과의 비교

| 항목 | Mr. Bean | Sherlock | Love Playlist |
|------|----------|----------|---------------|
| **N** | 65 | 16 | 24 |
| **TR** | 1.0s | 1.5s | 1.0s |
| **TRs** | 610 | ~1,000 | ~2,700 |
| **SDC** | SYN-SDC ✅ | 불가 ❌ | SYN-SDC ✅ |
| **예상 시간/subj** | ~30분 | ~1시간 | ~1.5시간 |

---

## 9. BEACON Task 제안

### Task 1: **Content Score Prediction** (Scalar - Memory)

```
Output Type: Scalar
Target Complexity: Memory
```

| 항목 | 설명 |
|------|------|
| **Target** | content_score.npy (65명, 연속값) |
| **Input** | Movie watching fMRI (전체 평균 또는 temporal) |
| **Metric** | Pearson correlation, MSE |
| **뇌과학적 의의** | 영화 시청 중 뇌 활동이 내용 기억 정확도를 예측하는가? |

**강점**: 논문의 핵심 발견 재현 가능

---

### Task 2: **Ordering Score Prediction** (Scalar - Memory/Executive)

```
Output Type: Scalar
Target Complexity: Memory + Executive Function
```

| 항목 | 설명 |
|------|------|
| **Target** | ordering_score.npy (65명, 연속값) |
| **Input** | Movie watching fMRI |
| **Metric** | Pearson correlation, MSE |
| **뇌과학적 의의** | 뇌 활동이 시간 순서 재구성 능력을 예측하는가? |

**강점**: Content와 Ordering의 이중 분리가 가능한 유일한 데이터셋

---

### Task 3: **Event Boundary Detection** (Event/Timeseries)

```
Output Type: Event (binary) or Timeseries (continuous)
Target Complexity: Narrative
```

| 항목 | 설명 |
|------|------|
| **Target** | event_structure.csv의 on/off times |
| **Input** | Movie watching fMRI |
| **Metric** | F1 (temporal tolerance), AUC |
| **관련 연구** | Baldassano et al. (2017) Neuron |

**강점**: 46개 sub-events로 세밀한 segmentation 가능

---

### Task 4: **Narrative Coherence Prediction** (Timeseries)

```
Output Type: Timeseries
Target Complexity: Language/Narrative
```

| 항목 | 설명 |
|------|------|
| **Target** | BERT_NSP_values.npy (BERT Next Sentence Prediction) |
| **Input** | Movie watching fMRI |
| **Metric** | Correlation |
| **뇌과학적 의의** | 뇌가 언어 모델처럼 "narrative coherence"를 추적하는가? |

**혁신성**: LLM-Brain alignment 평가의 새로운 축

---

### Task 5: **Hippocampal FC Pattern Prediction** (Advanced)

```
Output Type: Connectivity Matrix
Target Complexity: Neural Dynamics
```

| 항목 | 설명 |
|------|------|
| **Target** | hippocampo_cortical_FC.pkl |
| **Input** | Cortical fMRI |
| **Metric** | Matrix correlation |
| **의의** | 피질 활동으로 해마 연결성 패턴 예측 가능한가? |

---

### Task 우선순위 (BEACON 적합성)

| 우선순위 | Task | 이유 |
|----------|------|------|
| **1** | Content Score | 행동 데이터 있음, 논문 핵심, 해석 용이 |
| **2** | Ordering Score | Content와 쌍으로 사용, 독특한 패러다임 |
| **3** | Event Boundary | Sherlock/LovePlaylist와 비교 가능 |
| **4** | Narrative Coherence | LLM-Brain alignment 연구 확장 |

---

## 10. BEACON 2-Axis 확장 제안

Mr. Bean 데이터셋이 가져오는 새로운 차원:

```
기존 Taxonomy:
  Target: Demographic → Perceptual → Semantic → Affective → Narrative

확장 제안:
  Target: Demographic → Perceptual → Semantic → Affective → Memory → Narrative
                                                              ↑
                                                    (Content, Ordering)
```

### Memory 카테고리 정의

| Sub-category | 정의 | 예시 |
|--------------|------|------|
| **Content Memory** | 경험한 내용을 얼마나 기억하는가 | Content Score |
| **Temporal Memory** | 경험의 시간 순서를 얼마나 기억하는가 | Ordering Score |
| **Source Memory** | 경험의 맥락(언제, 어디서)을 기억하는가 | (미래 확장) |

---

## 11. 다른 데이터셋과의 시너지

### Memory-focused 데이터셋 비교

| 데이터셋 | N | Task | 언어 | 특징 |
|----------|---|------|------|------|
| **Mr. Bean** | 65 | Watch + Recall | 비언어 | Scrambled narrative |
| **Sherlock** | 16 | Watch + Recall | EN | 표준 narrative |
| **Love Playlist** | 24 | Watch + Recall | KO | Social memory |
| **Le Petit Prince** | 345 | Listen | EN/CN/FR | 다국어 |

### 통합 연구 가능성

```
Mr. Bean (Scrambled) + Sherlock (Linear) 비교
→ 시간 순서 재구성의 신경 기전 규명

Mr. Bean (비언어) + Love Playlist (언어) 비교
→ 언어 vs 비언어 자극의 기억 차이
```

---

## 12. 한계점 및 주의사항

### 12.1 Sample Size

| 장점 | 단점 |
|------|------|
| N=65로 naturalistic fMRI 중 큰 편 | 개인차 분석에는 여전히 제한적 |
| Sherlock (N=16)보다 4배 큼 | Deep learning에는 부족 |

### 12.2 언어 특수성

| 항목 | 내용 |
|------|------|
| **자극** | 비언어 (Mr. Bean = 대사 없음) |
| **Recall** | 한국어 (피험자 모국어) |
| **분석** | KoNLPy 필요 (한국어 NLP) |

### 12.3 전처리 재현성

```
⚠️ 저자들의 전처리 파이프라인 미공개

우리가 알 수 있는 것:
- Schaefer atlas 사용 (100-1000 parcels)
- fMRIPrep 사용 추정 (BN_fmriprep.nii 파일 존재)

재현 권장:
- 동일한 fMRIPrep 버전 사용
- 동일한 atlas로 ROI 추출
- 결과와 제공된 timeseries 비교 검증
```

---

## 13. 실행 계획

### Phase 1: fMRIPrep 전처리 (우선)

- [ ] fMRIPrep SLURM script 작성
- [ ] `/storage/connectome/kimbo/Mr_Bean/derivatives/` 생성
- [ ] node2에서 전처리 실행 (예상 4-5시간)
- [ ] QC 확인 (motion, registration)

### Phase 2: BEACON Dataset 구현

- [ ] `beacon/datasets/mrbean.py` 작성
- [ ] Content/Ordering score 로딩 구현
- [ ] Event annotation 파싱

### Phase 3: Task 구현 및 평가

- [ ] `ContentScorePredictionTask` 구현
- [ ] `OrderingScorePredictionTask` 구현
- [ ] Baseline (PCA-Ridge) 실행
- [ ] Foundation models (Brain-JEPA, SwiFT) 평가

---

## 14. 결론 및 권장사항

### Mr. Bean 데이터셋의 BEACON 가치

1. **독특한 패러다임**: Scrambled narrative로 Content vs. Ordering 분리
2. **큰 샘플**: N=65로 naturalistic fMRI 중 대규모
3. **행동 데이터**: 두 가지 기억 점수 (content, ordering) 제공
4. **전처리 용이**: 1 run, 610 TRs로 빠른 전처리
5. **SYN-SDC 가능**: PhaseEncodingDirection 제공

### 권장 사용 방식

| 목적 | 권장 Task |
|------|-----------|
| **Memory 평가** | Content Score, Ordering Score |
| **Temporal 평가** | Event Boundary Detection |
| **LLM Alignment** | Narrative Coherence (BERT NSP) |

### 전처리 권장

```bash
# 핵심 옵션
--use-syn-sdc              # Distortion correction
--fs-no-reconall           # 시간 절약
--output-spaces MNI152NLin2009cAsym:res-2
```

### 다음 단계

1. **fMRIPrep 전처리 실행** (가장 우선)
2. **ROI timeseries 추출** (Schaefer400 + Tian50)
3. **BEACON Dataset 클래스 구현**
4. **Content/Ordering Score Task 구현**

---

## Sources

- [Nature Communications Biology Paper](https://www.nature.com/articles/s42003-025-08377-1)
- [OpenNeuro ds005215](https://openneuro.org/datasets/ds005215)
- [GitHub - NarrativePuzzle](https://github.com/jwparks/NarrativePuzzle)
- [Research Square Preprint](https://www.researchsquare.com/article/rs-4569104/v1)

---

#beacon #mrbean #narrativepuzzle #fmriprep #dataset #naturalistic #memory #2025-12-29
