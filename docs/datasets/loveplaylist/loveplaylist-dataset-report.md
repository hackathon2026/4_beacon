# Love Playlist Dataset Report & Task Proposal for BEACON

> 작성일: 2025-12-29 (Updated: 2026-01-01)
> 작성자: Claude (with Bogyeom)
> 목적: BEACON 벤치마크용 Love Playlist 데이터셋 분석, 전처리 전략, Task 제안

---

## ⚠️ CRITICAL ISSUES (2026-01-01 확인)

### 문제 1: T1w 파일 미다운로드 (Broken Symlinks)

```
상태: BOLD 파일 ✅ OK, T1w 파일 ❌ BROKEN SYMLINK

원인: DataLad로 clone만 하고 T1w 파일을 datalad get으로 다운로드하지 않음

확인 결과:
- sub-01/anat/sub-01_T1w.nii.gz → BROKEN SYMLINK
- sub-03/anat/sub-03_T1w.nii.gz → BROKEN SYMLINK
- sub-04/anat/sub-04_T1w.nii.gz → BROKEN SYMLINK
- ... (전체 24명 모두 동일)

해결책:
cd /storage/bigdata/LovePlaylist
datalad get sub-*/anat/*T1w.nii.gz
```

### 문제 2: Annotation 미공개 (저자 요청 필요)

```
OpenNeuro에 공개된 것:
- Raw fMRI data (movie + recall)
- Hippocampal_patterns_during_movie_watching.npy (전처리된 해마 패턴)
- Hippocampal_patterns_during_narrative_recall.npy

GitHub에 공개된 것 (somvid/Hippocampal-subspaces):
- 분석 코드만 (Jupyter notebooks)
- 데이터 자체는 없음

공개되지 않은 것 (BEACON Task에 필수):
- Event boundaries (onset/offset) → Event Boundary Detection
- Co-occurrence matrix (캐릭터 동시 등장) → Social Novelty Prediction
- Valence matrix (감정가) → Affective Timeseries
- Memorability scores (기억 점수) → Memory Prediction
- Recall transcripts (한국어 회상 텍스트) → Content Score 계산

연락처: Dasom Kwon (ektha1810@gmail.com)
README 원문: "For additional inquiries, please contact Dasom Kwon"
```

### 결론

| 문제 | 해결 난이도 | 현재 상태 |
|------|-------------|-----------|
| T1w 다운로드 | 🟢 쉬움 (`datalad get`) | 미해결 |
| Annotation 확보 | 🔴 저자 연락 필요 | 미해결 |

**→ 저자에게 annotation 요청 전까지 다른 데이터셋 우선 진행 권장**

---

## 1. 개괄 설명

| 항목 | 내용 |
|------|------|
| **Dataset Name** | Love Playlist (Hippocampal Subspaces Study) |
| **OpenNeuro ID** | [ds005468](https://openneuro.org/datasets/ds005468) |
| **DOI** | 10.18112/openneuro.ds005468.v1.0.2 |
| **License** | CC0 (Public Domain) |
| **Data Size** | 21 GB |
| **Publication** | Nature Communications 2025 |
| **Paper DOI** | [10.1038/s41467-025-55833-x](https://doi.org/10.1038/s41467-025-55833-x) |

### 데이터 위치

| 구분 | 경로 |
|------|------|
| **Original** | `/storage/bigdata/LovePlaylist/` |
| **Working Copy** | `/storage/connectome/kimbo/LovePlaylist/` (예정) |
| **GitHub (Analysis Code)** | [somvid/Hippocampal-subspaces](https://github.com/somvid/Hippocampal-subspaces) |

---

## 2. 연구팀 및 기관

| 저자 | 역할 |
|------|------|
| **Dasom Kwon** | 제1저자, PhD Candidate |
| **Jungwoo Kim** | 공동저자 |
| **Seng Bum Michael Yoo** | 공동교신저자, 성균관대 조교수 |
| **Won Mok Shim** | 공동교신저자, 성균관대 부교수 |

**소속**:
- Department of Intelligent Precision Healthcare Convergence, Sungkyunkwan University (SKKU)
- Center for Neuroscience Imaging Research (CNIR), Institute for Basic Science (IBS), Suwon, Korea

**IRB**: 성균관대학교 IRB 2018-05-005

---

## 3. 피험자 정보

| 항목 | 값 |
|------|-----|
| **최종 N** | **24명** |
| **원래 모집** | 32명 (8명 제외) |
| **연령 범위** | 19-25세 |
| **평균 연령** | M = 22, SD = 2.18 |
| **성별 분포** | 6 Female, 18 Male |
| **모집처** | 성균관대 커뮤니티 |
| **언어** | 한국어 모국어 화자 |
| **시청각** | 정상 또는 교정 시력/청력 |

### Subject ID 분포 (participants.tsv 기준)

```
sub-01, sub-03, sub-04, sub-05, sub-08, sub-09, sub-10, sub-12,
sub-14, sub-15, sub-16, sub-17, sub-18, sub-20, sub-21, sub-22,
sub-24, sub-25, sub-27, sub-28, sub-29, sub-30, sub-31, sub-32
```

**참고**: sub-02, 06, 07, 11, 13, 19, 23, 26은 데이터 품질 등의 이유로 제외된 것으로 추정

---

## 4. 자극 정보: Love Playlist (연애플레이리스트)

### 드라마 개요

| 항목 | 내용 |
|------|------|
| **제목** | 연애플레이리스트 (Love Playlist) |
| **제작사** | Playlist Studio (플레이리스트) |
| **형식** | 한국 웹드라마 |
| **시즌** | 총 4시즌 (2017-2019) |
| **플랫폼** | YouTube, V Live |
| **장르** | 로맨스, 드라마, 코미디 |

### 실험에 사용된 자극

| 항목 | 내용 |
|------|------|
| **에피소드 수** | **3개 에피소드** |
| **총 러닝타임** | **~43분** |
| **언어** | 한국어 |
| **내용** | 대학생 캐릭터들 간의 사회적 관계 발전 |

### 왜 Love Playlist인가?

1. **풍부한 사회적 상호작용**: 여러 캐릭터 간의 복잡한 관계 변화
2. **감정적 내러티브**: 연애, 우정, 갈등 등 다양한 정서 유발
3. **한국어 자극**: 피험자의 모국어로 자연스러운 언어 처리
4. **Event Segmentation에 적합**: 씬 전환과 관계 변화가 명확
5. **젊은 성인 대상**: 피험자 연령대(19-25세)와 콘텐츠 타겟 일치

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

| 파라미터 | Movie Task | Recall Task |
|---------|------------|-------------|
| **TR** | **1.0s** | **1.0s** |
| **TE** | 30ms | 30ms |
| **Flip Angle** | 90° | 90° |
| **Voxel Size** | 3mm isotropic | 3mm isotropic |
| **Slices** | 48 | 48 |
| **Matrix** | 80 × 80 | 80 × 80 |
| **Multiband Factor** | 3 | 3 |
| **GRAPPA** | 2 | 2 |

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE |
| **Resolution** | 1mm isotropic (추정) |

### 위상 부호화 정보

```json
{
  "PhaseEncodingDirection": "j-",
  "EffectiveEchoSpacing": 0.000274997,
  "TotalReadoutTime": 0.0217248
}
```

**장점**: PhaseEncodingDirection이 있어서 **SYN-SDC 사용 가능**!

---

## 6. 실험 설계

### Task 구조

```
┌─────────────────────────────────────────────────────────────┐
│                    Experimental Design                        │
├─────────────────────────────────────────────────────────────┤
│  Phase 1: Movie Viewing (Encoding)                           │
│  ├── Run 1: Episode 1 (~996 TRs = ~16.6분)                   │
│  ├── Run 2: Episode 2 (~960 TRs = ~16분, 추정)               │
│  └── Run 3: Episode 3 (~720 TRs = ~12분, 추정)               │
│                                                               │
│  Phase 2: Narrative Recall (Retrieval)                       │
│  ├── Run 1: Recall of Episode 1 (~2000 TRs = ~33분)          │
│  ├── Run 2: Recall of Episode 2 (가변)                       │
│  └── Run 3: Recall of Episode 3 (가변)                       │
└─────────────────────────────────────────────────────────────┘
```

### 파일 구조

```
LovePlaylist/
├── dataset_description.json
├── participants.tsv
├── README
├── Hippocampal_response_matrix/
│   ├── Hippocampal_patterns_during_movie_watching.npy    # 전처리된 해마 패턴
│   └── Hippocampal_patterns_during_narrative_recall.npy  # 회상 시 해마 패턴
└── sub-{01..32}/
    ├── anat/
    │   ├── sub-XX_T1w.nii.gz
    │   └── sub-XX_T1w.json
    └── func/
        ├── sub-XX_task-movie_run-01_bold.nii.gz    # Episode 1
        ├── sub-XX_task-movie_run-01_bold.json
        ├── sub-XX_task-movie_run-02_bold.nii.gz    # Episode 2
        ├── sub-XX_task-movie_run-02_bold.json
        ├── sub-XX_task-movie_run-03_bold.nii.gz    # Episode 3
        ├── sub-XX_task-movie_run-03_bold.json
        ├── sub-XX_task-recall_run-01_bold.nii.gz   # Recall 1
        ├── sub-XX_task-recall_run-01_bold.json
        ├── sub-XX_task-recall_run-02_bold.nii.gz   # Recall 2
        ├── sub-XX_task-recall_run-02_bold.json
        ├── sub-XX_task-recall_run-03_bold.nii.gz   # Recall 3
        └── sub-XX_task-recall_run-03_bold.json
```

### 제공되는 Annotation

1. **Event Segmentation**
   - 독립 annotator가 scene 전환 시점 마킹
   - 토픽 변화 또는 캐릭터 관계 변화 기준

2. **Co-occurrence Matrix**
   - 각 이벤트 내 캐릭터 동시 등장 빈도
   - Novelty = 새로운 캐릭터 조합 등장 정도

3. **Valence Matrix**
   - 캐릭터 간 상호작용의 감정가(sentiment)
   - 긍정/부정 관계 변화 정량화

4. **Memorability**
   - 각 이벤트의 회상 정확도
   - 회상 transcript에서 정답 단어 수 / 영화 annotation 단어 수

---

## 7. 원 논문 핵심 발견

### 연구 질문

> "해마가 어떻게 다양한 기억 과정(novelty encoding, memory formation, retrieval)을 조율하는가?"

### 주요 발견

1. **Novelty Subspaces의 부분적 중첩**
   - Co-occurrence novelty와 valence novelty를 인코딩하는 해마 하위공간이 부분적으로 겹침

2. **Novelty-Memorability Alignment**
   - 중첩된 novelty subspace가 memorability subspace와 정렬
   - Event boundary 직후, 이 정렬이 역전되며 회상 성능을 예측

3. **Encoding vs Retrieval 분리**
   - Encoding 동안: novelty와 memorability 정렬됨
   - Retrieval 동안: memory formation과 정렬되지만 novelty와는 정렬 안 됨
   - → 과정별 선택적 조율 (process-specific coordination)

4. **Lower Novelty = Better Memory**
   - 흥미롭게도, novelty가 낮은 장면이 더 잘 기억됨
   - 익숙한 캐릭터 조합이 memory consolidation에 유리

### 분석 방법론

- **Dimensionality Reduction**: 해마 활동 패턴에서 저차원 subspace 추출
- **Subspace Alignment**: 다른 인지 과정의 subspace 간 기하학적 관계 분석
- **±10초 Window**: Event boundary와 recall onset 주변 분석

---

## 8. Naturalistic fMRI에서의 중요성

### Sherlock과의 비교

| 측면 | Sherlock | Love Playlist |
|------|----------|---------------|
| **N** | 16명 | 24명 |
| **언어** | English | **Korean** |
| **TR** | 1.5s | **1.0s** (더 짧음) |
| **총 길이** | 50분 | 43분 |
| **콘텐츠** | Mystery/Detective | **Romance/Social** |
| **Task** | Watch + Recall | Watch + Recall |
| **Fieldmap** | 없음 | **있음** (SYN-SDC 가능) |
| **Memory Focus** | Event segmentation | **Social memory** |
| **Annotation** | Scene boundaries | **Character relationships** |

### 독특한 가치

1. **한국어 자극**: 비영어권 naturalistic fMRI 데이터셋
2. **사회적 관계 초점**: 캐릭터 간 관계 변화 = ToM (Theory of Mind) 연구
3. **높은 시간 해상도**: TR 1.0s로 빠른 neural dynamics 포착
4. **Fieldmap 지원**: Sherlock보다 더 정밀한 distortion correction 가능
5. **Encoding-Retrieval 쌍**: Watch와 Recall 데이터 모두 제공

### Brain Foundation Model 평가 적합성

| 평가 측면 | 장점 | 한계점 |
|----------|------|--------|
| **Social Cognition** | 캐릭터 관계 예측 가능 | Annotation 접근 필요 |
| **Memory** | Encoding vs Retrieval 비교 | Recall 길이 가변적 |
| **Temporal Dynamics** | TR 1.0s로 세밀한 분석 | 총 43분으로 짧음 |
| **Cross-cultural** | 한국 콘텐츠 유일 | 한국인 피험자만 |

---

## 9. BEACON Task Proposals

### Task 1: **Sex Classification** (Scalar - Demographic)

```
Output Type: Scalar
Target Complexity: Demographic
```

| 항목 | 설명 |
|------|------|
| **Target** | Sex (M/F, participants.tsv에서) |
| **Input** | Movie watching fMRI (평균 또는 전체) |
| **Metric** | Accuracy, AUC |
| **N** | 24 (6F, 18M) |

**한계**: 성별 불균형 (F:M = 1:3)으로 baseline 주의 필요

---

### Task 2: **Age Regression** (Scalar - Demographic)

```
Output Type: Scalar
Target Complexity: Demographic
```

| 항목 | 설명 |
|------|------|
| **Target** | Age (19-25, participants.tsv에서) |
| **Input** | Movie watching fMRI |
| **Metric** | MAE, Correlation |
| **N** | 24 |

**한계**: 연령 범위가 좁음 (6년), 예측 어려울 수 있음

---

### Task 3: **Event Memorability Prediction** (Timeseries - Memory)

```
Output Type: Timeseries
Target Complexity: Memory
```

| 항목 | 설명 |
|------|------|
| **Target** | Event별 memorability score (recall 단어 비율) |
| **Input** | Movie watching fMRI의 해당 event 구간 |
| **Metric** | Correlation, MSE |
| **뇌과학적 의의** | 해마-피질 상호작용이 기억 형성을 예측하는지 평가 |

**핵심 가설**: "영화 시청 중 뇌 활동이 나중에 그 장면을 얼마나 잘 기억할지 예측할 수 있는가?"

---

### Task 4: **Event Boundary Detection** (Event - Narrative)

```
Output Type: Event
Target Complexity: Narrative
```

| 항목 | 설명 |
|------|------|
| **Target** | Event boundary onset times |
| **Input** | Movie watching fMRI |
| **Metric** | F1 (temporal tolerance), IoU |
| **관련 연구** | Baldassano et al. (2017) Neuron |

**뇌과학적 의의**: Hasson Lab의 event segmentation 연구 전통 계승

---

### Task 5: **Co-occurrence Novelty Prediction** (Timeseries - Social)

```
Output Type: Timeseries
Target Complexity: Social-Cognitive (새 카테고리)
```

| 항목 | 설명 |
|------|------|
| **Target** | Event별 co-occurrence novelty score |
| **Input** | Movie watching fMRI |
| **Metric** | Correlation |
| **뇌과학적 의의** | 뇌가 캐릭터 조합의 새로움을 어떻게 인코딩하는가 |

**혁신성**: 기존 BFM 벤치마크에 없는 **social cognition** 평가

---

### Task 6: **Valence Novelty Prediction** (Timeseries - Affective-Social)

```
Output Type: Timeseries
Target Complexity: Affective-Social
```

| 항목 | 설명 |
|------|------|
| **Target** | Event별 valence novelty score |
| **Input** | Movie watching fMRI |
| **Metric** | Correlation |
| **뇌과학적 의의** | 캐릭터 관계의 감정 변화 인코딩 |

**관련 영역**: TPJ (ToM), Amygdala, mPFC

---

### Task 7: **Recall vs Movie Pattern Similarity** (Scalar - Memory Retrieval)

```
Output Type: Scalar
Target Complexity: Memory Retrieval
```

| 항목 | 설명 |
|------|------|
| **Target** | Event별 recall-movie pattern correlation |
| **Input** | Movie watching fMRI |
| **Metric** | Correlation 예측 정확도 |
| **뇌과학적 의의** | Memory reinstatement 예측 |

**가설**: "Encoding 시 뇌 패턴이 Retrieval 시 재활성화 정도를 예측하는가?"

---

### Task 8: **Hippocampal Subspace Alignment Prediction** (Advanced)

```
Output Type: Scalar/Timeseries
Target Complexity: Neural Dynamics
```

| 항목 | 설명 |
|------|------|
| **Target** | 해마 subspace alignment score (논문에서 제공) |
| **Input** | Whole-brain fMRI |
| **Metric** | Correlation |
| **의의** | BFM이 해마의 dynamic state를 포착할 수 있는지 평가 |

**고급 task**: 제공된 해마 패턴 matrix 필요

---

## 10. BEACON 2-Axis 확장 제안

Love Playlist는 기존 taxonomy에 없는 새 차원 추가:

```
기존:
Target: Demographic → Perceptual → Semantic → Affective → Narrative

확장 제안:
Target: Demographic → Perceptual → Semantic → **Social** → Affective → **Memory** → Narrative
                                                   ↑                      ↑
                                         (Character relations)   (Memorability, Recall)
```

### 새 카테고리 정의

| 카테고리 | 정의 | 예시 |
|----------|------|------|
| **Social** | 사회적 관계, ToM 관련 | Co-occurrence novelty, Valence |
| **Memory** | 기억 형성/인출 관련 | Memorability, Recall similarity |

---

## 11. 전처리 전략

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

### 주요 옵션 설명

| 옵션 | 설정 | 이유 |
|------|------|------|
| `--use-syn-sdc` | **사용** | PhaseEncodingDirection 있어서 fieldmap-less SDC 가능! |
| `--fs-no-reconall` | 사용 | FreeSurfer 생략으로 시간 절약 |
| `--output-spaces` | MNI152NLin2009cAsym:res-2 | 표준 공간 |
| `--use-aroma` | 선택적 | 추가 denoising 필요시 |

### Sherlock과의 차이점

| 항목 | Sherlock | Love Playlist |
|------|----------|---------------|
| **SDC** | `--ignore fieldmaps` | `--use-syn-sdc` |
| **이유** | PhaseEncodingDirection 없음 | **있음** |

### SLURM 설정

```bash
#SBATCH --nodelist=node2
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=6:00:00
#SBATCH --array=1-24%4
```

### 예상 시간

| 항목 | 값 |
|------|-----|
| **Subject당 예상 시간** | 1.5-2시간 (TR 1.0s로 볼륨 많음) |
| **동시 실행** | 4개 |
| **총 예상 시간** | 12-18시간 |
| **Node** | node2 (CPU-only) |

---

## 12. 추가 전처리 제안

### 12.1 Event-aligned Preprocessing

```python
# fMRIPrep 이후 추가 처리
1. Event boundary 기준 epoch 추출 (±10s)
2. Event별 평균/패턴 추출
3. Recall onset 기준 epoch 추출
```

### 12.2 Hippocampal ROI Extraction

```python
# 원 논문 재현을 위해
1. Hippocampus mask (Harvard-Oxford 또는 FreeSurfer)
2. 해마 subfield segmentation (optional)
3. 제공된 .npy와 비교 검증
```

### 12.3 Korean Text Processing (Recall Transcripts)

```python
# 회상 데이터 분석 시 필요
1. KoNLPy 또는 mecab-ko로 형태소 분석
2. 영화 annotation과 매칭
3. Memorability score 계산
```

---

## 13. 한계점 및 주의사항

### 13.1 Sample Size

| 문제 | 영향 | 완화 |
|-----|------|------|
| N=24 | 개인차 분석 underpowered | CV로 효과 크기 추정 |
| 성별 불균형 (6F:18M) | Sex classification 편향 | Balanced accuracy 사용 |
| 연령 범위 좁음 (19-25) | Age regression 어려움 | 다른 데이터셋과 결합 |

### 13.2 Annotation 접근성

```
⚠️ GitHub에 공개된 annotation 범위 확인 필요

현재 확인된 것:
- Hippocampal_patterns_during_movie_watching.npy
- Hippocampal_patterns_during_narrative_recall.npy

확인 필요:
- Event boundaries (onset/offset)
- Co-occurrence matrix
- Valence matrix
- Memorability scores
- Recall transcripts
```

### 13.3 언어 특수성

| 문제 | 설명 |
|-----|------|
| **한국어 전용** | 영어 데이터셋과 cross-linguistic 비교 어려움 |
| **문화 특수성** | 한국 연애 드라마의 social convention |
| **언어 모델 통합** | 한국어 NLP 필요 (형태소 분석 등) |

### 13.4 Movie vs Recall 정렬

| 문제 | 설명 |
|-----|------|
| **가변적 Recall 길이** | Subject마다 다른 recall duration |
| **Temporal Alignment** | Movie event → Recall event 매핑 필요 |
| **Coverage 차이** | 모든 subject가 모든 event를 recall하지 않음 |

---

## 14. 다른 데이터셋과의 통합 가능성

### 14.1 Memory-focused 데이터셋 비교

| 데이터셋 | Task | N | 언어 | Memory Task |
|----------|------|---|------|-------------|
| **Sherlock** | Watch + Recall | 16 | EN | Event recall |
| **Love Playlist** | Watch + Recall | 24 | **KO** | Event recall |
| **Narratives (ds003643)** | Listen | 345 | EN | 없음 |
| **Emo-FilM** | Watch | 30 | Multi | 없음 |

### 14.2 BEACON 통합 우선순위

| 우선순위 | Task | 이유 |
|----------|------|------|
| 1 | Event Memorability | 논문 핵심, annotation 있음 |
| 2 | Event Boundary Detection | Sherlock과 비교 가능 |
| 3 | Sex/Age Classification | 표준 baseline |
| 4 | Social Novelty Prediction | 혁신적, ToM 연구 확장 |

---

## 15. 실행 계획

### Phase 1: 데이터 준비

1. [x] 데이터셋 구조 분석
2. [ ] `/storage/connectome/kimbo/LovePlaylist`로 복사 및 권한 설정
3. [ ] fMRIPrep SLURM script 작성
4. [ ] node2에서 전처리 실행

### Phase 2: Annotation 확보

1. [ ] GitHub repo에서 annotation 파일 확인
2. [ ] OpenNeuro에서 추가 파일 확인
3. [ ] 필요시 저자 연락 (ektha1810@gmail.com)

### Phase 3: BEACON 통합

1. [ ] `beacon/datasets/loveplaylist.py` 구현
2. [ ] Event Memorability Task 구현
3. [ ] Baseline 모델 실행
4. [ ] BrainJEPA, SwiFT 평가

---

## 16. 결론 및 권장사항

### Love Playlist의 BEACON 가치

1. **Memory 연구의 Gold Standard**: Sherlock과 함께 encoding-retrieval 패러다임 대표
2. **한국어 유일 데이터셋**: 다국어 BFM 평가 가능
3. **Social Cognition 평가**: 기존 벤치마크에 없는 ToM 관련 task
4. **높은 시간 해상도**: TR 1.0s로 neural dynamics 포착

### 권장 사용 방식

| 목적 | 권장 Task |
|------|-----------|
| **표준 Baseline** | Sex/Age Classification |
| **Memory 평가** | Event Memorability, Recall Similarity |
| **Temporal 평가** | Event Boundary Detection |
| **혁신적 평가** | Social Novelty Prediction |

### 전처리 권장

- `--use-syn-sdc` 사용하여 Sherlock보다 정밀한 distortion correction
- `--fs-no-reconall`로 시간 절약
- TR 1.0s 고려하여 충분한 메모리 할당

---

## Sources

- [OpenNeuro ds005468](https://openneuro.org/datasets/ds005468)
- [Nature Communications Paper](https://www.nature.com/articles/s41467-025-55833-x)
- [PubMed](https://pubmed.ncbi.nlm.nih.gov/39809735/)
- [GitHub - Hippocampal-subspaces](https://github.com/somvid/Hippocampal-subspaces)
- [IBS CNIR](https://pr.ibs.re.kr/handle/8788114/16344)
- [ScienceDaily Coverage](https://www.sciencedaily.com/releases/2025/02/250203142523.htm)
- [MedicalXpress Coverage](https://medicalxpress.com/news/2025-02-hippocampus-memory-encoding.html)

---

#beacon #loveplaylist #fmriprep #dataset #naturalistic #memory #social #korean #2025-12-29
