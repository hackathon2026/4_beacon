# Narrative Puzzle Dataset Report & Task Proposal for BEACON

> 작성일: 2025-12-29
> 작성자: Claude (with Bogyeom)
> 목적: BEACON 벤치마크용 Narrative Puzzle 데이터셋 분석, 전처리 전략, Task 제안

---

## 1. 개괄 설명

| 항목 | 내용 |
|------|------|
| **Dataset Name** | Narrative Puzzle (Film Recall Study) |
| **OpenNeuro ID** | [ds005215](https://openneuro.org/datasets/ds005215) |
| **License** | CC0 (추정) |
| **Publication** | Communications Biology 2025 |
| **Paper DOI** | [10.1038/s42003-025-08377-1](https://doi.org/10.1038/s42003-025-08377-1) |
| **Preprint** | [Research Square rs-4569104](https://www.researchsquare.com/article/rs-4569104/v1) |

### 데이터 및 코드 위치

| 구분 | 경로/URL |
|------|----------|
| **Raw fMRI Data** | [OpenNeuro ds005215](https://openneuro.org/datasets/ds005215) |
| **Behavioral Data & Code** | [GitHub: jwparks/NarrativePuzzle](https://github.com/jwparks/NarrativePuzzle) |
| **Preprocessed Data** | Google Drive (GitHub에서 링크) |

### 관련 선행 연구

이 데이터셋은 동일 연구팀의 2021년 연구를 확장한 것:

| 논문 | 저널 | DOI |
|------|------|-----|
| Song et al. (2021) "Cognitive and Neural State Dynamics of Narrative Comprehension" | Journal of Neuroscience | [10.1523/JNEUROSCI.0541-21.2021](https://doi.org/10.1523/JNEUROSCI.0541-21.2021) |
| Park, Song & Shim (2025) "Hippocampal systems for event encoding and sequencing" | Communications Biology | [10.1038/s42003-025-08377-1](https://doi.org/10.1038/s42003-025-08377-1) |

---

## 2. 연구팀 및 기관

| 저자 | 역할 | 소속 |
|------|------|------|
| **Jiwoong Park** | 제1저자 | SKKU, IBS CNIR |
| **Hayoung Song** | 공동저자 | Washington University in St. Louis |
| **Won Mok Shim** | 교신저자 | SKKU, IBS CNIR |

**소속 기관**:
- Department of Intelligent Precision Healthcare Convergence, Sungkyunkwan University (SKKU)
- Center for Neuroscience Imaging Research (CNIR), Institute for Basic Science (IBS), Suwon, Korea
- Center for Theoretical and Computational Neuroscience, Washington University in St. Louis

**연락처**: wonmokshim@skku.edu

---

## 3. 연구 질문 및 핵심 발견

### 연구 질문

> "해마가 내러티브 이해 과정에서 개별 이벤트 인코딩(event encoding)과 이벤트 순서화(sequencing)에 어떻게 기여하는가?"

### 실험 패러다임: "Narrative Puzzle"

```
┌─────────────────────────────────────────────────────────────────┐
│                    Narrative Puzzle Paradigm                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  1. Scrambled Movie Viewing (시간 순서 섞인 영화 시청)              │
│     ├── 영화가 scene 단위로 무작위 셔플됨                          │
│     ├── 참가자가 원래 순서를 추론하며 시청                          │
│     └── fMRI 동시 촬영                                            │
│                                                                   │
│  2. Narrative Recall (내러티브 회상)                               │
│     ├── 추론한 원래 이야기를 자유롭게 회상                          │
│     ├── fMRI 동시 촬영                                            │
│     └── 음성 녹음 → transcript                                    │
│                                                                   │
│  3. Behavioral Scoring (행동 점수화)                               │
│     ├── Content Score: 의미적 유사도 (무엇을 기억했는가)            │
│     └── Ordering Score: 시간 순서 정확도 (순서를 맞게 기억했는가)    │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### 핵심 발견: 두 개의 해마 시스템

| 시스템 | 연결 | 기능 | 예측 타겟 |
|--------|------|------|-----------|
| **Hippocampus-PMC** | 해마 ↔ Posterior Medial Cortex | **Event Encoding** | Content Score |
| **Hippocampus-vmPFC** | 해마 ↔ Ventromedial PFC | **Event Sequencing** | Ordering Score |

**주요 발견**:
1. **Event Boundary 이후**: HC-PMC 연결성이 content encoding 능력 예측
2. **정보 통합 순간**: HC-vmPFC 연결성이 sequencing 능력 예측
3. **LLM 기반 분석**: BERT로 "순서화 순간" (sequencing moments) 식별 가능
4. **과정 특이적 조율**: 두 시스템이 서로 다른 시점에 활성화

---

## 4. 피험자 정보

### 2025년 논문 (ds005215) - 추정

| 항목 | 값 |
|------|-----|
| **N** | ~20-30명 (논문 원문 확인 필요) |
| **연령** | 20대 초중반 (SKKU 학생) |
| **언어** | 한국어 모국어 화자 |
| **Handedness** | 대부분 오른손잡이 |

### 관련 2021년 논문 (Song et al.) 참고

| 실험 | N | 성별 | 평균 연령 |
|------|---|------|-----------|
| Behavioral Exp 1 | 27 (20/movie) | 5F | 22.6 ± 2.1 |
| Behavioral Exp 2 | 29 (12/movie) | 10F | 21.6 ± 2.2 |
| **fMRI Exp** | **30** | **10F** | **24 ± 2.1** |

**IRB**: 성균관대학교 IRB 승인

---

## 5. 자극 정보: Scrambled Movie

### 사용된 영화 (2021년 연구 기반)

| 영화 | 연도 | 장르 | Scenes | 특징 |
|------|------|------|--------|------|
| **Cops** | 1922 | Silent Comedy | 17 | Keaton & Cline |
| **The Kid** | 1921 | Silent Drama | 16 | Chaplin |
| **Mr. Bean: Art Thief** | 2003 | Animation | 17 | Animated Series |

### 자극 특징

| 항목 | 값 |
|------|-----|
| **각 영화 길이** | 정확히 10분 |
| **Scene 수** | 16-17개 |
| **Scene 길이** | 32-40초 |
| **Scrambling** | 준무작위 (pseudorandom) 순서 셔플 |
| **언어** | 무성 영화 (대사 없음) |
| **음악** | 배경음악 포함 |
| **자막** | Cops, The Kid는 한국어 번역 자막 포함 |

### 왜 무성 영화인가?

1. **언어 독립적**: 대사 없이 시각적 내러티브만으로 이해 가능
2. **풍부한 내러티브**: 짧은 시간 내 완결된 스토리
3. **Cross-cultural**: 문화/언어 배경과 무관하게 이해 가능
4. **Event Segmentation**: Scene 전환이 명확

### Narrative Puzzle 특성

| 특성 | 설명 | 뇌과학적 의의 |
|------|------|---------------|
| **Temporal Scrambling** | 시간 순서 섞임 | 참가자가 능동적으로 순서 추론 필요 |
| **Inference Demand** | 과거-현재 정보 통합 | 해마-vmPFC 상호작용 유발 |
| **Event Boundaries** | Scene 전환점 | 해마-PMC 상호작용 유발 |
| **Recall Task** | 자유 회상 | 기억 인출 패턴 분석 가능 |

---

## 6. fMRI 촬영 파라미터

### 스캐너 정보 (2021년 연구 기반, 동일 기관)

| 항목 | 값 |
|------|-----|
| **Scanner** | Siemens Magnetom Prisma 3T |
| **Coil** | 64-channel Head Coil |
| **Institution** | SKKU CNIR (IBS) |

### 기능적 영상 (BOLD)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | T2*-weighted EPI |
| **TR** | **1000 ms** (1초) |
| **TE** | 30 ms |
| **Flip Angle** | 추정 ~90° |
| **Voxel Size** | 3 mm isotropic |
| **Slices** | 48 (whole brain coverage) |
| **Multiband Factor** | 3 |
| **FOV** | 240 × 240 mm |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE |
| **TR** | 2200 ms |
| **TE** | 2.44 ms |
| **Resolution** | 1 mm isotropic |

### Task 구조

```
fMRI Run Structure (추정):
├── Scrambled Movie Viewing (~10분)
│   ├── 16-17 scenes (셔플됨)
│   └── 참가자가 원래 순서 추론
├── Rest period (30초)
└── Narrative Recall (가변, ~10-20분)
    └── 추론한 이야기를 자유롭게 회상
```

---

## 7. 행동 데이터: Content Score & Ordering Score

### 7.1 Content Score (내용 기억 점수)

| 항목 | 설명 |
|------|------|
| **정의** | 회상 transcript와 영화 annotation 간 의미적 유사도 |
| **계산 방법** | Sentence embedding (BERT) 기반 cosine similarity |
| **의미** | "참가자가 영화 내용을 얼마나 정확히 기억했는가" |
| **범위** | 0-1 (높을수록 좋음) |

### 7.2 Ordering Score (순서 기억 점수)

| 항목 | 설명 |
|------|------|
| **정의** | 회상된 이벤트 순서와 원래 영화 순서 간 일치도 |
| **계산 방법** | Temporal order correlation / alignment |
| **의미** | "참가자가 이벤트 순서를 얼마나 정확히 재구성했는가" |
| **범위** | 0-1 (높을수록 좋음) |

### 점수 계산 과정

```python
# Pseudocode for behavioral scoring
def compute_content_score(recall_transcript, movie_annotation):
    """의미적 유사도 계산"""
    recall_embedding = bert_encode(recall_transcript)
    movie_embedding = bert_encode(movie_annotation)
    return cosine_similarity(recall_embedding, movie_embedding)

def compute_ordering_score(recall_events, original_order):
    """순서 정확도 계산"""
    recalled_order = extract_event_order(recall_events)
    return temporal_order_correlation(recalled_order, original_order)
```

### 두 점수의 분리

| 측면 | Content Score | Ordering Score |
|------|---------------|----------------|
| **측정 대상** | What (무엇) | When (언제) |
| **인지 과정** | Event encoding | Event sequencing |
| **관련 뇌 영역** | HC-PMC | HC-vmPFC |
| **예측 시점** | Event boundary 이후 | 정보 통합 순간 |

---

## 8. 데이터 구조 (BIDS Format)

### OpenNeuro ds005215 구조 (추정)

```
ds005215/
├── dataset_description.json
├── participants.tsv
├── README
├── sub-{01..N}/
│   ├── anat/
│   │   ├── sub-XX_T1w.nii.gz
│   │   └── sub-XX_T1w.json
│   └── func/
│       ├── sub-XX_task-filmrecall_bold.nii.gz   # 영화 시청 + 회상
│       ├── sub-XX_task-filmrecall_bold.json
│       └── sub-XX_task-filmrecall_events.tsv    # Event timing
└── derivatives/                                  # (있는 경우)
```

### GitHub 데이터 구조

```
NarrativePuzzle/
├── Figure_2.ipynb          # Content/Ordering score 분석
├── Figure_3.ipynb          # FC 기반 예측 모델
├── Figure_4.ipynb          # LLM 기반 sequencing moment 식별
├── Figure_5.ipynb          # HC-cortical 모델 예측 성능
├── Supplementary_*.ipynb   # 추가 분석
├── requirements.txt        # Python 3.10 dependencies
├── utils/
│   ├── behavioral_data/    # 한국어 행동 데이터
│   ├── movie_annotations/  # 영화 annotation
│   └── brain_atlases/      # ROI masks
└── _DATA/                  # (Google Drive에서 다운로드)
    ├── behavioral_scores/  # Content/Ordering scores
    ├── roi_timeseries/     # ROI time series
    └── connectivity/       # FC matrices
```

---

## 9. Naturalistic fMRI에서의 중요성

### 다른 데이터셋과의 비교

| 측면 | Sherlock | Love Playlist | **Narrative Puzzle** |
|------|----------|---------------|----------------------|
| **N** | 16 | 24 | ~20-30 |
| **언어** | English | Korean | **Silent** (무성) |
| **TR** | 1.5s | 1.0s | **1.0s** |
| **자극 길이** | 50분 | 43분 | **10분** (×3 영화) |
| **Scrambling** | 없음 | 없음 | **있음** (핵심 조작) |
| **Recall Task** | 있음 | 있음 | **있음** |
| **Memory Focus** | Event recall | Social memory | **Event sequencing** |
| **행동 점수** | Scene recall | Memorability | **Content + Ordering** |

### 독특한 가치

1. **Temporal Scrambling**: 능동적 순서 추론 요구 → 해마 기능 극대화
2. **Dual Behavioral Measures**: Content vs Ordering 분리 평가
3. **LLM 통합 분석**: BERT로 "sequencing moments" 식별
4. **두 개의 해마 시스템**: HC-PMC (encoding) vs HC-vmPFC (sequencing)
5. **무성 영화**: 언어 독립적, cross-cultural 가능

### Brain Foundation Model 평가 적합성

| 평가 측면 | 장점 | 한계점 |
|----------|------|--------|
| **Memory Systems** | 두 가지 기억 과정 분리 평가 | Event boundary 정보 필요 |
| **Temporal Dynamics** | TR 1.0s로 세밀한 분석 | 영화가 짧음 (10분) |
| **Connectivity Prediction** | HC-cortical FC 예측 가능 | Connectivity 계산 복잡 |
| **LLM Integration** | BERT 기반 분석과 비교 가능 | 추가 NLP 파이프라인 필요 |

---

## 10. BEACON Task Proposals

### Task 1: **Content Score Prediction** (Scalar - Memory Encoding)

```
Output Type: Scalar
Target Complexity: Memory (Encoding)
```

| 항목 | 설명 |
|------|------|
| **Target** | Subject별 Content Score |
| **Input** | Scrambled movie viewing fMRI |
| **Metric** | Correlation, R² |
| **뇌과학적 의의** | BFM이 내용 기억 능력을 예측할 수 있는가 |

**핵심 가설**: "영화 시청 중 뇌 활동 패턴이 나중에 내용을 얼마나 잘 기억할지 예측할 수 있는가?"

---

### Task 2: **Ordering Score Prediction** (Scalar - Memory Sequencing)

```
Output Type: Scalar
Target Complexity: Memory (Sequencing)
```

| 항목 | 설명 |
|------|------|
| **Target** | Subject별 Ordering Score |
| **Input** | Scrambled movie viewing fMRI |
| **Metric** | Correlation, R² |
| **뇌과학적 의의** | BFM이 순서 기억 능력을 예측할 수 있는가 |

**핵심 가설**: "영화 시청 중 뇌 활동 패턴이 이벤트 순서 재구성 능력을 예측할 수 있는가?"

**혁신성**: 기존 BFM 벤치마크에 없는 **temporal ordering** 평가

---

### Task 3: **Event Boundary Detection** (Event - Narrative)

```
Output Type: Event
Target Complexity: Narrative
```

| 항목 | 설명 |
|------|------|
| **Target** | Scene 전환 시점 (event boundaries) |
| **Input** | Movie viewing fMRI |
| **Metric** | F1 (temporal tolerance), Precision, Recall |
| **관련 연구** | Baldassano et al. (2017), Hasson Lab |

**의의**: Event segmentation 능력 평가, Sherlock/LovePlaylist와 비교 가능

---

### Task 4: **Sequencing Moment Detection** (Event - Cognitive)

```
Output Type: Event
Target Complexity: Cognitive Integration
```

| 항목 | 설명 |
|------|------|
| **Target** | LLM (BERT)으로 식별된 "sequencing moments" |
| **Input** | Movie viewing fMRI |
| **Metric** | F1, AUC |
| **뇌과학적 의의** | 과거-현재 정보 통합 순간을 뇌가 언제 표상하는가 |

**혁신성**: LLM annotation과 뇌 활동 비교 → **NeuroAI 융합**

---

### Task 5: **HC-PMC Connectivity Prediction** (Timeseries - Neural Dynamics)

```
Output Type: Timeseries
Target Complexity: Neural Connectivity
```

| 항목 | 설명 |
|------|------|
| **Target** | Time-resolved HC-PMC functional connectivity |
| **Input** | Whole-brain fMRI |
| **Metric** | Correlation |
| **뇌과학적 의의** | BFM이 hippocampal connectivity dynamics를 포착하는가 |

---

### Task 6: **HC-vmPFC Connectivity Prediction** (Timeseries - Neural Dynamics)

```
Output Type: Timeseries
Target Complexity: Neural Connectivity
```

| 항목 | 설명 |
|------|------|
| **Target** | Time-resolved HC-vmPFC functional connectivity |
| **Input** | Whole-brain fMRI |
| **Metric** | Correlation |
| **뇌과학적 의의** | Sequencing-related connectivity 예측 |

---

### Task 7: **Recall Pattern Prediction** (Timeseries - Memory Retrieval)

```
Output Type: Timeseries
Target Complexity: Memory Retrieval
```

| 항목 | 설명 |
|------|------|
| **Target** | Recall 시 fMRI pattern (movie event 매핑) |
| **Input** | Movie viewing fMRI |
| **Metric** | Pattern correlation |
| **뇌과학적 의의** | Memory reinstatement 예측 |

---

### Task 8: **Scene Content Classification** (Scalar - Perceptual)

```
Output Type: Scalar (Multi-class)
Target Complexity: Perceptual
```

| 항목 | 설명 |
|------|------|
| **Target** | 어떤 scene을 보고 있는지 분류 (16-17 classes) |
| **Input** | 해당 scene의 fMRI |
| **Metric** | Accuracy, F1 |
| **의의** | 기본적인 scene representation 평가 |

---

## 11. BEACON 2-Axis 확장 제안

Narrative Puzzle은 기존 taxonomy에 새 차원 추가:

```
기존:
Target: Demographic → Perceptual → Semantic → Affective → Narrative

확장 제안:
Target: Demographic → Perceptual → Semantic → **Temporal** → Affective → Memory → Narrative
                                                   ↑
                                          (Event Sequencing)
```

### 새 카테고리: Temporal Cognition

| 카테고리 | 정의 | Task 예시 |
|----------|------|-----------|
| **Temporal** | 시간 순서, 순차적 정보 처리 | Ordering Score, Sequencing Moments |

---

## 12. 전처리 전략

### fMRIPrep 설정 (권장)

```bash
singularity run fmriprep-23.2.1.sif \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 8 \
    --omp-nthreads 4 \
    --mem-mb 30000 \
    --skip_bids_validation
```

### PhaseEncodingDirection 확인 필요

| 옵션 | 조건 |
|------|------|
| `--use-syn-sdc` | PhaseEncodingDirection 있으면 사용 |
| `--ignore fieldmaps` | 없으면 사용 |

**참고**: 같은 기관 (SKKU CNIR)의 LovePlaylist는 PhaseEncodingDirection 있음 → ds005215도 있을 가능성 높음

### SLURM 설정 (추정)

```bash
#SBATCH --nodelist=node2
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=4:00:00
#SBATCH --array=1-N%4
```

### 예상 시간

| 항목 | 값 |
|------|-----|
| **Subject당 예상 시간** | 1-1.5시간 (영화 10분 + recall) |
| **동시 실행** | 4개 |
| **Node** | node2 (CPU-only) |

---

## 13. 추가 전처리 제안

### 13.1 Event-aligned Analysis

```python
# Event boundary 기준 epoch 추출
1. Scene onset/offset에서 ±10초 window 추출
2. Event boundary 전후 HC-PMC connectivity 계산
3. Sequencing moment에서 HC-vmPFC connectivity 계산
```

### 13.2 LLM-based Annotation

```python
# BERT 기반 sequencing moment 식별
from transformers import BertTokenizer, BertModel

def identify_sequencing_moments(movie_transcript, recall_transcript):
    """과거-현재 정보 통합 순간 식별"""
    # Sentence embedding
    movie_emb = bert_encode(movie_sentences)

    # Coherence 변화 감지
    coherence = compute_narrative_coherence(movie_emb)
    sequencing_moments = detect_integration_points(coherence)

    return sequencing_moments
```

### 13.3 Hippocampal Subfield Analysis

```python
# 해마 하위 영역 분석 (optional)
1. FreeSurfer 또는 ASHS로 해마 분할
2. CA1, CA3, DG, Subiculum 별 시계열 추출
3. Subfield별 connectivity 계산
```

---

## 14. 한계점 및 주의사항

### 14.1 데이터셋 접근성

```
⚠️ 확인 필요 사항:

1. OpenNeuro ds005215 실제 파일 구조
2. 정확한 피험자 수 (N)
3. Task 구조 (movie + recall 분리 여부)
4. Event timing 파일 형식
5. 영화 종류 (2021년 3개 영화 중 어떤 것 사용?)
```

### 14.2 영화 길이

| 문제 | 영향 | 완화 |
|-----|------|------|
| **10분으로 짧음** | Temporal dynamics 분석 제한 | 3개 영화 결합 분석 |
| **Scene 수 적음** | Event-level 분석 power 낮음 | Cross-subject pooling |

### 14.3 Scrambling 특수성

| 문제 | 설명 |
|-----|------|
| **비표준 자극** | 다른 naturalistic 데이터셋과 직접 비교 어려움 |
| **Order 효과** | Scrambled order가 subject마다 다를 수 있음 |
| **인지 부하** | 일반 영화 시청보다 더 어려운 task |

### 14.4 Behavioral Score 분포

| 문제 | 설명 |
|-----|------|
| **개인차 범위** | Content/Ordering score 분포 확인 필요 |
| **Floor/Ceiling 효과** | 너무 쉽거나 어려우면 예측 어려움 |

---

## 15. 다른 데이터셋과의 통합 가능성

### Memory-focused 데이터셋 비교

| 데이터셋 | Task | Memory Type | 행동 측정 |
|----------|------|-------------|-----------|
| **Sherlock** | Watch + Recall | Event recall | Scene coverage |
| **Love Playlist** | Watch + Recall | Social memory | Memorability |
| **Narrative Puzzle** | Scrambled + Recall | **Sequencing** | **Content + Ordering** |
| Emo-FilM | Watch | Affect | Emotion ratings |

### BEACON 통합 우선순위

| 우선순위 | Task | 이유 |
|----------|------|------|
| 1 | **Content Score** | 논문 핵심, 비교 용이 |
| 2 | **Ordering Score** | 혁신적, unique to this dataset |
| 3 | Event Boundary Detection | 표준 task, 다른 데이터셋과 비교 가능 |
| 4 | Sequencing Moment Detection | LLM 통합, NeuroAI 융합 |

---

## 16. 실행 계획

### Phase 1: 데이터 확보

1. [ ] OpenNeuro ds005215 다운로드
2. [ ] GitHub에서 behavioral data 다운로드
3. [ ] 실제 파일 구조 확인
4. [ ] fMRI 파라미터 (JSON sidecar) 확인

### Phase 2: 전처리

1. [ ] fMRIPrep SLURM script 작성
2. [ ] PhaseEncodingDirection 확인 후 SDC 옵션 결정
3. [ ] node2에서 전처리 실행

### Phase 3: BEACON 통합

1. [ ] `beacon/datasets/narrativepuzzle.py` 구현
2. [ ] Content/Ordering Score Task 구현
3. [ ] Event Boundary Detection Task 구현
4. [ ] Baseline 모델 실행

### Phase 4: Advanced Analysis

1. [ ] LLM (BERT) 기반 sequencing moment 분석
2. [ ] HC-cortical connectivity prediction
3. [ ] BrainJEPA, SwiFT 평가

---

## 17. 결론 및 권장사항

### Narrative Puzzle의 BEACON 가치

1. **Unique Paradigm**: Temporal scrambling으로 sequencing 능력 평가
2. **Dual Measures**: Content vs Ordering 분리 → 두 가지 기억 과정 평가
3. **LLM Integration**: BERT 기반 분석과 뇌 활동 비교 가능
4. **Same Institution**: Love Playlist와 동일 기관 → 파라미터 일관성

### 권장 사용 방식

| 목적 | 권장 Task |
|------|-----------|
| **표준 Baseline** | Content Score, Event Boundary |
| **Memory 평가** | Ordering Score (unique!) |
| **NeuroAI 융합** | Sequencing Moment Detection |
| **Advanced** | HC-cortical Connectivity |

### Love Playlist와의 비교 가치

| 측면 | Love Playlist | Narrative Puzzle |
|------|---------------|------------------|
| **초점** | Social memory | **Temporal sequencing** |
| **자극** | Romance drama | Silent film (scrambled) |
| **행동 측정** | Memorability | **Content + Ordering** |
| **해마 시스템** | Encoding only | **Encoding + Sequencing** |

두 데이터셋 함께 사용하면 해마의 다양한 기억 기능을 포괄적으로 평가 가능!

---

## Sources

- [Communications Biology Paper](https://www.nature.com/articles/s42003-025-08377-1)
- [Research Square Preprint](https://www.researchsquare.com/article/rs-4569104/v1)
- [OpenNeuro ds005215](https://openneuro.org/datasets/ds005215)
- [GitHub: NarrativePuzzle](https://github.com/jwparks/NarrativePuzzle)
- [DOAJ Article](https://doaj.org/article/c96a5f7ba6c94ba2afeab94136866f04)
- [Song et al. 2021 - J Neurosci (Related Work)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8549535/)
- [Zenodo Data (2021 Study)](https://zenodo.org/record/5108941)

---

#beacon #narrativepuzzle #fmriprep #dataset #naturalistic #memory #sequencing #hippocampus #2025-12-29
