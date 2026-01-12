# Pippi on the Run Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-10
> **Dataset ID**: ds003688
> **DOI**: doi:10.18112/openneuro.ds003688.v1.0.7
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
| **Dataset Name** | Open multimodal iEEG-fMRI dataset from naturalistic stimulation with a short audiovisual film |
| **OpenNeuro ID** | [ds003688](https://openneuro.org/datasets/ds003688) |
| **DOI** | [doi:10.18112/openneuro.ds003688.v1.0.7](https://doi.org/10.18112/openneuro.ds003688.v1.0.7) |
| **License** | CC0 |
| **N (Subjects)** | 63 (fMRI: 30, iEEG: 51, Both: 18) |
| **Age Range** | 5-55세 (mean: 23.7 ± 14.2) |
| **Sex Distribution** | Female 37명 (58.7%), Male 26명 (41.3%) |
| **Language** | Swedish (영화: "Pippi på de sju haven" / "Pippi on the Run") |
| **Scanner** | 3T Philips Ingenia CX |
| **Sequence** | PRESTO (3D) |
| **TR** | 0.608s (매우 빠름!) |
| **TE** | 31.221ms |
| **Flip Angle** | 10° |
| **Voxel Size** | 3mm isotropic (추정) |
| **Acquisition** | 3D PRESTO, SENSE factor 1.8 |
| **Runs per Subject** | 1 (film task) + rest (선택적) |
| **Movie Duration** | ~6.5분 ("Pippi on the Run") |
| **Stimuli** | Audiovisual film (speech/music alternating blocks) |
| **Preprocessing** | 📦 Raw (fMRIPrep 필요, PRESTO sequence 특수 처리 필요) |
| **Storage** | ~16 GB (다운로드 중, 8개 파일 남음) |
| **BIDS Version** | 1.2.1 |

---

## 1.2 데이터 위치 및 경로

| 구분 | 경로 |
|------|------|
| **Root** | `/storage/connectome/kimbo/ds003688/` |
| **Raw fMRI** | `/storage/connectome/kimbo/ds003688/sub-*/ses-mri3t/func/` |
| **Raw iEEG** | `/storage/connectome/kimbo/ds003688/sub-*/ses-iemu/ieeg/` |
| **Raw T1w** | `/storage/connectome/kimbo/ds003688/sub-*/ses-mri3t/anat/` (확인 필요) |
| **Stimuli** | `/storage/connectome/kimbo/ds003688/stimuli/` |
| **Annotations** | `/storage/connectome/kimbo/ds003688/stimuli/annotations/` (확인 필요) |

### Annotation 파일 목록

| 파일 | 크기 | 행 수 | 설명 |
|------|------|-------|------|
| `participants.tsv` | ~수 KB | 63 | Demographics, iEEG/fMRI status, language dominance |
| `sub-*_ses-mri3t_task-film_run-1_events.tsv` | 각 ~수 KB | - | Film task events (speech/music blocks) |
| `stimuli/annotations/*` | (확인 필요) | - | Movie annotations (확인 필요) |

---

## 1.3 핵심 고유 특성

### BEACON 내 고유 가치

| 특성 | Pippi on the Run | 다른 데이터셋 |
|------|-----------------|--------------|
| **Multimodal** | ⭐ fMRI + iEEG | 대부분 fMRI only |
| **Clinical Population** | ⭐ Epilepsy patients (language mapping) | 대부분 정상 인구 |
| **Ultra-fast TR** | ⭐ 0.608s (PRESTO) | 대부분 1.5-2.0s |
| **Age Range** | ⭐ 5-55세 (50년 span, 매우 넓음!) | 대부분 18-35세 |
| **Language Dominance** | ✅ Left/Right/bilateral 측정 | 대부분 측정 안 함 |
| **iEEG Hemisphere** | ✅ L/R/LR 추적 | 없음 |
| **High-density Grid** | ✅ HD grid 포함 피험자 | 없음 |
| **Simultaneous Recording** | ⭐ 일부 피험자에서 동시 기록 (fMRI+iEEG) | 없음 |

---

# Part II: Dataset Description (데이터셋 상세)

## 2.1 연구 배경 및 동기

Pippi on the Run 데이터셋은 **언어 맵핑(language mapping)을 위한 임상 연구**에서 수집된 multimodal (fMRI + iEEG) 데이터셋입니다. Epilepsy 수술 전 평가를 받는 환자들을 대상으로 자연스러운 오디오비주얼 영상("Pippi on the Run")을 시청하는 동안 fMRI와 iEEG를 기록했습니다.

### 핵심 연구 질문

1. **Language Mapping**: 언어 기능 관련 뇌 영역 탐지
2. **Multimodal Integration**: fMRI와 iEEG의 상호 보완적 정보
3. **Naturalistic Stimulation**: 자연스러운 자극을 사용한 언어 맵핑
4. **Individual Differences**: 언어 우성 반구(language dominance)와 뇌 활동의 관계

### 핵심 발견 (Berezutskaya et al. 2022)

- **Naturalistic stimulation for clinical use**: 자연스러운 자극이 언어 맵핑에 효과적
- **Multimodal advantages**: fMRI와 iEEG의 상호 보완적 정보
- **Individual variability**: 언어 우성 반구와 뇌 활동의 개인차

**BEACON 활용 가치**:
- **Multimodal Data**: fMRI + iEEG 동시 기록 (BEACON 내 유일)
- **Clinical Population**: Epilepsy 환자 (BEACON 내 드뭄)
- **Ultra-fast TR**: 0.608s PRESTO sequence (temporal resolution 극대화)
- **Language Dominance**: Left/Right/bilateral 측정 (BEACON 내 드뭄)
- **Age Diversity**: 5-55세 (BEACON 내 가장 넓은 범위)

---

## 2.2 연구팀 및 기관

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Julia Berezutskaya | UMC Utrecht |
| **공동저자** | Mariska J. Vansteensel | UMC Utrecht |
| **공동저자** | Erik J. Aarnoutse | UMC Utrecht |
| **공동저자** | Zachary V. Freudenburg | UMC Utrecht |
| **공동저자** | Giovanni Piantoni | UMC Utrecht |
| **공동저자** | Mariana P. Branco | UMC Utrecht |
| **교신저자** | Nick F. Ramsey | UMC Utrecht |

### 연구 기관

- **University Medical Center Utrecht (UMC Utrecht)**: 네덜란드 위트레흐트 대학교 의료센터
- **Department of Neurology and Neurosurgery**: 신경과 및 신경외과
- **ECoG Research Team**: ECoG 연구팀

### 윤리 승인

| 승인 기관 | 내용 |
|----------|------|
| Medical Ethical Committee of UMC Utrecht | 헬싱키 선언에 따른 승인 (2013) |

### 자금 지원

| 기관 | 프로젝트 |
|------|---------|
| Advanced iConnect Project Grant | ADV 320708 |
| Netherlands Organisation for Scientific Research | Language in Interaction Project Gravitation Grant 024.001.006 |

---

## 2.3 실험 설계

### 전체 구조

```
Session (2 sessions):
├─ Session 1: iEEG (ses-iemu)
│   ├─ Task: film (Pippi on the Run)
│   └─ Task: rest (resting-state)
└─ Session 2: fMRI (ses-mri3t)
    ├─ T1w 구조 영상 촬영
    └─ Task: film (Pippi on the Run)
    └─ Task: rest (resting-state, 선택적)
```

### Task: Film Watching

| 특징 | 내용 |
|------|------|
| **Stimuli** | "Pippi på de sju haven" / "Pippi on the Run" |
| **Format** | Audiovisual film (시청각) |
| **Duration** | ~6.5분 |
| **Language** | Swedish (스웨덴어) |
| **Structure** | Speech and music alternating blocks |
| **Condition** | Passive viewing (수동 시청) |

### Task: Resting-state

| 특징 | 내용 |
|------|------|
| **Purpose** | Baseline for language mapping |
| **Duration** | (확인 필요) |
| **Availability** | 선택적 (모든 피험자 아님) |

---

## 2.4 자극 정보: "Pippi on the Run"

### 영화 정보

| 항목 | 내용 |
|------|------|
| **Title (Swedish)** | "Pippi på de sju haven" |
| **Title (English)** | "Pippi on the Run" |
| **Genre** | Children's film / Adventure |
| **Language** | Swedish |
| **Duration** | ~6.5분 (short film version) |
| **Content** | Speech and music alternating blocks |

### Structure

**Alternating Blocks**:
- **Speech blocks**: 대화/스토리텔링 (언어 처리)
- **Music blocks**: 음악 (비언어 청각 처리)

**과학적 의의**:
- **Language vs Non-language contrast**: Speech vs Music 구분
- **Naturalistic language**: 자연스러운 대화 (임상 언어 맵핑에 적합)

---

## 2.5 스캐너 및 촬영 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | Philips Ingenia CX 3T |
| **Manufacturer** | Philips Medical Systems |
| **Coil** | MULTI COIL |
| **Institution** | University Medical Center Utrecht |
| **Software** | (확인 필요) |

### 기능적 영상 (BOLD) - PRESTO Sequence

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | 3T PRESTO (3D) |
| **TR** | 608ms (0.608s) ⭐ 매우 빠름! |
| **TE** | 31.221ms |
| **Flip Angle** | 10° |
| **Voxel Size** | 3mm isotropic (추정) |
| **Acquisition** | 3D PRESTO |
| **Parallel Reduction** | SENSE factor 1.8 |
| **Phase Encoding Direction** | j (anterior-posterior) |
| **Slice Encoding Direction** | i |
| **Partial Fourier** | NO |

### PRESTO Sequence 특징

**PRESTO (Principles of Echo-Shifting with a Train of Observations)**:
- **Ultra-fast TR**: 기존 EPI보다 훨씬 빠른 TR (0.608s)
- **3D acquisition**: 전체 뇌 volume을 한 번에 촬영
- **High temporal resolution**: 시간적 해상도 극대화
- **Signal-to-noise trade-off**: SNR은 약간 낮을 수 있음

### 왜 PRESTO를 선택했는가? (원 논문 인용)

원 논문 (Berezutskaya et al. 2022)에서 PRESTO 선택 이유를 직접 설명:

> *"PRESTO scans have superior temporal resolution compared to the standard echo-planar imaging (EPI) sequence. Importantly, PRESTO is a 3D sequence and therefore no slice timing correction is required when processing these data."*
>
> *"Given the 3D nature of the PRESTO fMRI scans, effects of motion differ from those observed in 2D EPI. Since most movements are corrected during acquisition with PRESTO, correction for motion artifacts by using motion parameters may have no beneficial effect on the data."*

| PRESTO 장점 | 임상적 의미 |
|------------|-----------|
| **높은 시간 해상도** | Speech/Music 블록 전환(30초 간격)을 정확히 포착 |
| **STC 불필요** | 3D acquisition이므로 slice timing correction 필요 없음 |
| **Motion에 강함** | 3D 취득 특성상 움직임이 acquisition 중 자동 보정 → 임상 환자에게 유리 |

**임상 맥락**: 이 데이터는 **간질 수술 전 언어 영역 맵핑**을 위해 촬영됨. 환자들(특히 소아)은 움직임이 많을 수 있으므로, motion에 강건한 PRESTO가 임상 환경에 적합.

### 왜 Pippi 영화인가?

원 논문에서 설명:

> *"A 6.5-minute short movie, made of fragments from 'Pippi on the Run' (1970) was edited together to form a coherent plot with limited task duration. As a clinical task designed for language mapping, the movie consisted of 13 interleaved blocks of speech and music, 30 seconds each."*

| 설계 요소 | 임상적 의도 |
|----------|-----------|
| **6.5분** | 임상 환경에서 환자가 견딜 수 있는 짧은 시간 |
| **13 blocks** | Speech 7개 + Music 6개 (각 30초) → Language contrast |
| **아동 영화** | 5세부터 55세까지 모든 환자가 이해 가능 |
| **Speech vs Music** | 언어 영역 탐지를 위한 핵심 contrast |

**핵심**: 이 데이터셋은 연구 목적으로 따로 촬영한 것이 아니라, **실제 임상 현장에서 간질 수술 계획을 위해 촬영한 데이터를 공개**한 것임.

**BEACON 가치**:
- **Temporal precision**: 매우 높은 시간적 해상도
- **Event timing**: Speech/music block transition 정확한 탐지 가능
- **Clinical translation**: 임상 데이터의 벤치마크 활용

### 구조적 영상 (T1w)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | (확인 필요, 표준 T1w MPRAGE 추정) |
| **Voxel Size** | 1mm isotropic (표준) |

---

## 2.6 iEEG 기록 정보

### iEEG 세션 정보

| 항목 | 값 |
|------|-----|
| **Session** | ses-iemu (iEEG recording session) |
| **Acquisition** | clinical (clinical acquisition) 또는 HDgrid (high-density grid) |
| **Format** | BrainVision (.vhdr, .vmrk, .eeg) 또는 EDF |
| **Tasks** | film, rest |
| **Runs** | 여러 runs (acquisition에 따라 상이) |

### iEEG Hemisphere 정보

| Hemisphere | N | 설명 |
|-----------|---|------|
| **L (Left)** | 대부분 | 왼쪽 반구에만 전극 |
| **R (Right)** | 일부 | 오른쪽 반구에만 전극 |
| **LR (Bilateral)** | 소수 | 양쪽 반구 전극 |

### High-Density Grid

| 항목 | 값 |
|------|-----|
| **Availability** | 일부 피험자만 (high_density_grid='yes') |
| **Advantage** | 더 높은 공간적 해상도 |

---

# Part III: Participant Analysis (피험자 분석)

## 3.1 인구통계 요약

| 항목 | 값 |
|------|-----|
| **최종 N** | 63명 |
| **Age Range** | 5-55세 |
| **Age Mean ± SD** | 23.7 ± 14.2세 |
| **Age Median** | (확인 필요) |
| **Sex Distribution** | Female 37명 (58.7%), Male 26명 (41.3%) |
| **Handedness** | (다양, R/L/unknown) |
| **Language Dominance** | (다양, L/R/possibly L/bilateral/inconclusive) |

---

## 3.2 Modality 분포 분석

### fMRI vs iEEG 분포

```
iEEG only:     33명 (52.4%)  ████████████████████████████░░░░░░░░
fMRI only:     12명 (19.0%)  ████████░░░░░░░░░░░░░░░░░░░░░░░░░░░░
Both (iEEG+fMRI): 18명 (28.6%)  ██████████████░░░░░░░░░░░░░░░░░░░░░░
────────────────────────────────────────────────────────────
Total:         63명
```

### Modality별 통계

| Modality | N | % |
|----------|---|--|
| **iEEG only** | 33 | 52.4% |
| **fMRI only** | 12 | 19.0% |
| **Both (iEEG+fMRI)** | 18 | 28.6% |
| **Total** | 63 | 100% |

**특징**:
- **iEEG 중심**: 대부분 iEEG 기록 (51명, 81.0%)
- **fMRI 포함**: fMRI 기록은 30명 (47.6%)
- **Multimodal**: 18명이 둘 다 기록 (28.6%)

**BEACON 활용**:
- **fMRI subset**: fMRI만 사용하는 경우 (30명, fMRI only 12 + Both 18)
- **iEEG subset**: iEEG만 사용하는 경우 (51명, iEEG only 33 + Both 18)
- **Multimodal subset**: 둘 다 사용하는 경우 (18명)

---

## 3.3 Age 분포 분석

### Age Statistics

| 통계량 | 값 |
|--------|-----|
| **Mean** | 23.7세 |
| **Std** | 14.2세 |
| **Min** | 5세 |
| **Max** | 55세 |
| **Range** | 50년 span |

### Age Distribution

```
Age groups (예상):
0-10세:    ███ (어린이, 일부)
11-18세:   █████ (청소년, 일부)
19-30세:   ███████ (젊은 성인, 많은 수)
31-55세:   ████ (중년 성인, 일부)
────────────────────────────────
Mean: 23.7세 (young adult 중심이지만 매우 넓은 범위)
```

**특징**:
- **매우 넓은 연령 범위**: 5-55세 (50년 span, BEACON 내 가장 넓음!)
- **Young adult 중심**: Mean 23.7세 (젊은 성인 중심)
- **어린이 포함**: 5세부터 포함 (BEACON 내 유일)
- **임상 특성**: Epilepsy 수술 전 평가 환자 (연령 제한 없음)

**BEACON 가치**:
- **Developmental perspective**: 연령에 따른 뇌 발달 연구
- **Age regression task**: 연령 예측 task (5-55세 범위)
- **Pediatric data**: 어린이 데이터 포함 (BEACON 내 드뭄)

---

## 3.4 Sex 분포 분석

| Sex | N | % |
|-----|---|--|
| **Female** | 37 | 58.7% |
| **Male** | 26 | 41.3% |
| **Total** | 63 | 100% |

**특징**:
- **Female 우세**: Female 58.7%, Male 41.3% (약간 불균형)
- **Class imbalance**: Sex classification task 시 주의 필요

---

## 3.5 Language Dominance 분석

### Language Dominance Distribution

| Dominance | N | % |
|-----------|---|--|
| **L (Left)** | 대부분 | (~70-80%, 추정) |
| **R (Right)** | 소수 | (~10-15%, 추정) |
| **possibly L** | 일부 | (~5-10%, 추정) |
| **possibly bilateral** | 소수 | (~1-2%, 추정) |
| **inconclusive** | 소수 | (~1-2%, 추정) |

### Language Dominance Techniques

| Technique | 설명 |
|-----------|------|
| **Wada** | Wada test (intracarotid amobarbital procedure) |
| **fMRI** | fMRI language task |
| **fTCD** | Functional transcranial Doppler |
| **ECS** | Electrical cortical stimulation |
| **fTCD + fMRI** | Combined techniques |

**과학적 의의**:
- **Language dominance measurement**: 다양한 방법으로 측정
- **Individual differences**: 언어 우성 반구 개인차
- **Clinical relevance**: 수술 계획에 중요

**BEACON 활용**:
- **Language dominance classification**: Left vs Right vs Bilateral
- **Language dominance regression**: Dominance score 예측
- **Correlation with fMRI/iEEG**: 언어 우성과 뇌 활동의 관계

---

## 3.6 Handedness 분석

| Handedness | N | 설명 |
|-----------|---|------|
| **R (Right-handed)** | 대부분 | (~80-90%, 추정) |
| **L (Left-handed)** | 소수 | (~10-15%, 추정) |
| **Unknown/n/a** | 소수 | (~5%, 추정) |
| **originally R, but switched to L** | 1명 | 특수 케이스 |

**특징**:
- **Right-handed majority**: 대부분 오른손잡이 (일반 인구와 유사)
- **Left-handed minority**: 왼손잡이 소수

---

## 3.7 iEEG Hemisphere 분석

| Hemisphere | N | 설명 |
|-----------|---|------|
| **L (Left)** | 대부분 | 왼쪽 반구 전극 |
| **R (Right)** | 소수 | 오른쪽 반구 전극 |
| **LR (Bilateral)** | 소수 | 양쪽 반구 전극 |

**과학적 의의**:
- **Hemispheric specialization**: 반구별 언어 처리 연구
- **Clinical relevance**: 수술 계획 (전극 위치에 따라)

---

## 3.8 High-Density Grid 분석

| High-Density Grid | N | 설명 |
|------------------|---|------|
| **yes** | 일부 | High-density grid 포함 |
| **no** | 대부분 | Standard grid |

**특징**:
- **HD grid advantage**: 더 높은 공간적 해상도
- **Limited availability**: 일부 피험자만 HD grid

---

# Part IV: Data Availability Check (데이터 가용성)

## 4.1 파일 구조 개요

```
/storage/connectome/kimbo/ds003688/
├── sub-01/ ~ sub-63/ (63 subjects)
│   ├── ses-iemu/ (iEEG session, 일부 피험자)
│   │   └── ieeg/
│   │       ├── sub-*_ses-iemu_task-film_acq-clinical_run-*_ieeg.vhdr
│   │       ├── sub-*_ses-iemu_task-film_acq-clinical_run-*_ieeg.vmrk
│   │       ├── sub-*_ses-iemu_task-film_acq-clinical_run-*_ieeg.eeg
│   │       ├── sub-*_ses-iemu_task-film_acq-HDgrid_run-*_ieeg.vhdr (일부)
│   │       ├── sub-*_ses-iemu_task-rest_acq-clinical_run-*_ieeg.vhdr
│   │       └── ...
│   ├── ses-mri3t/ (fMRI session, 일부 피험자)
│   │   ├── anat/
│   │   │   ├── sub-*_ses-mri3t_T1w.nii.gz (확인 필요)
│   │   │   └── sub-*_ses-mri3t_T1w.json
│   │   └── func/
│   │       ├── sub-*_ses-mri3t_task-film_run-1_bold.nii.gz
│   │       ├── sub-*_ses-mri3t_task-film_run-1_bold.json
│   │       ├── sub-*_ses-mri3t_task-film_run-1_events.tsv
│   │       ├── sub-*_ses-mri3t_task-rest_run-1_bold.nii.gz (선택적)
│   │       └── ...
├── participants.tsv
├── participants.json
├── dataset_description.json
├── README
├── CHANGES
└── stimuli/
    └── annotations/ (확인 필요)
```

---

## 4.2 Raw 데이터 상태

| 항목 | Expected | Actual | Status |
|------|----------|--------|--------|
| Subjects (Total) | 63 | 63 | ✅ |
| iEEG subjects | 51 | 51 | ✅ |
| fMRI subjects | 30 | 30 | ✅ |
| Both (iEEG+fMRI) | 18 | 18 | ✅ |
| T1w per fMRI subject | 1 | (확인 필요) | ⚠️ |
| Film run per subject | 1 | 1 | ✅ |
| Rest run per subject | 0-1 | (선택적) | ⚠️ |
| **Total iEEG files** | 51+ | (확인 필요) | ⚠️ |
| **Total fMRI files** | 30 | (확인 필요) | ⚠️ |

### 다운로드 상태

| 구분 | 상태 |
|------|------|
| **Raw data** | 🔄 다운로드 중 (16G, 8개 파일 남음) |
| **Derivatives** | ❌ 없음 |

**⚠️ 주의**: 데이터가 완전히 다운로드되지 않았을 수 있음

---

## 4.3 Derivatives 상태

| 항목 | 값 | Status |
|------|-----|--------|
| **Pipeline** | (확인 필요) | ⚠️ |
| **fMRIPrep** | ❌ 없음 | 📦 필요 |
| **PRESTO Support** | ⚠️ PRESTO sequence 특수 처리 필요 | - |
| **Output Space** | N/A | - |
| **Subjects** | 0/30 | ❌ |

⚠️ **fMRIPrep 전처리 필요 (PRESTO sequence 주의)**

---

## 4.4 Annotation 파일 상태

### Events Files

| 파일 | 형식 | 설명 |
|------|------|------|
| `sub-*_ses-mri3t_task-film_run-1_events.tsv` | TSV | Film task events (speech/music blocks) |

**데이터 구조** (예상):
```csv
onset	duration	trial_type
0	30	speech
30	30	music
60	30	speech
...
```

### Stimuli Annotations

| 파일 | 상태 | 설명 |
|------|------|------|
| `stimuli/annotations/*` | ⚠️ 확인 필요 | Movie annotations (확인 필요) |

---

## 4.5 저장 용량 요약

| 구분 | 용량 |
|------|------|
| Raw data (전체, 예상) | ~16 GB |
| Derivatives (예상, fMRIPrep 후) | ~12-15 GB |
| **Total (예상)** | **~28-31 GB** |

**참고**: DATASETS.md에 따르면 Raw 16GB, 8개 파일 남음 (다운로드 중)

---

# Part V: Annotation Deep Dive (Annotation 상세 분석)

## 5.1 Events: Speech vs Music Blocks

### 데이터 구조

```csv
onset	duration	trial_type
0	30	speech
30	30	music
60	30	speech
...
```

### 컬럼 설명

| 컬럼 | 타입 | 단위 | 설명 |
|------|------|------|------|
| `onset` | float | seconds | Block 시작 시간 (task 시작 기준) |
| `duration` | float | seconds | Block 지속 시간 (약 30초, 추정) |
| `trial_type` | string | - | Condition (speech/music) |

### Trial Types

| Type | 설명 | 목적 |
|------|------|------|
| `speech` | 대화/스토리텔링 블록 | Language processing (언어 처리) |
| `music` | 음악 블록 | Non-language auditory processing (비언어 청각 처리) |

### 과학적 의미

**Speech vs Music Contrast**:
- **Language-specific activation**: Speech block에서 언어 영역 활성화
- **Auditory baseline**: Music block은 청각 처리 baseline
- **Clinical language mapping**: 수술 계획에 중요한 contrast

**BEACON 활용**:
- **Language ROI identification**: Speech > Music contrast로 언어 영역 탐지
- **Block-based analysis**: Speech/music block transition 분석

---

## 5.2 Participants Metadata

### 데이터 구조

```csv
participant_id	sex	age	handedness	language_dominance	language_dominance_technique	iEEG	fMRI	iEEG_hemisphere	high_density_grid
sub-01	M	55	R	n/a	n/a	yes	no	LR	no
sub-07	F	42	R	L	fMRI	yes	yes	L	no
...
```

### 컬럼 설명

| 컬럼 | 타입 | 범위 | 설명 |
|------|------|------|------|
| `participant_id` | string | - | Subject ID |
| `sex` | string | M/F | 성별 |
| `age` | int | 5-55 | 나이 (세) |
| `handedness` | string | R/L/n/a | 손잡이 |
| `language_dominance` | string | L/R/possibly L/bilateral/inconclusive/n/a | 언어 우성 반구 |
| `language_dominance_technique` | string | Wada/fMRI/fTCD/ECS/combined/n/a | 언어 우성 측정 방법 |
| `iEEG` | string | yes/no | iEEG 기록 여부 |
| `fMRI` | string | yes/no | fMRI 기록 여부 |
| `iEEG_hemisphere` | string | L/R/LR | iEEG 전극 반구 |
| `high_density_grid` | string | yes/no | High-density grid 여부 |

### BEACON Task 변환

```python
# BM-LANGUAGE-DOMINANCE: Language dominance classification
from beacon.tasks import LanguageDominanceClassificationTask

task = LanguageDominanceClassificationTask(
    dataset=PippiOnTheRunDataset(),
    target_col='language_dominance'  # L vs R vs bilateral
)
```

---

# Part VI: Unique Aspects Analysis (고유 특성 분석)

## 6.1 Multimodal Data (fMRI + iEEG) ⭐

### 설명

Pippi on the Run은 **BEACON 내 유일하게 fMRI와 iEEG를 동시에 기록한 데이터셋**입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Multimodal Integration** | fMRI와 iEEG의 상호 보완적 정보 (BEACON 내 유일) |
| **High Temporal Resolution** | iEEG의 높은 시간적 해상도 + fMRI의 공간적 해상도 |
| **Cross-modal Validation** | fMRI와 iEEG 결과 상호 검증 |
| **Clinical Translation** | 임상 언어 맵핑 연구 |

### 다른 데이터셋과 비교

| 데이터셋 | Modality | 설명 |
|----------|----------|------|
| **Pippi on the Run** | ✅ **fMRI + iEEG** | ⭐ 유일 |
| 대부분 | fMRI only | - |
| 일부 | MEG + fMRI | (확인 필요) |

---

## 6.2 Clinical Population (Epilepsy Patients) ⭐

### 설명

Pippi on the Run은 **임상 환자(Epilepsy)를 대상으로 한 데이터셋**입니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Clinical Translation** | 임상 언어 맵핑 연구의 translational value |
| **Patient Population** | Epilepsy 환자 (BEACON 내 드뭄) |
| **Language Mapping** | 수술 계획을 위한 언어 영역 탐지 |

### 다른 데이터셋과 비교

| 데이터셋 | Population | 설명 |
|----------|-----------|------|
| **Pippi on the Run** | ✅ **Epilepsy patients** | ⭐ 임상 환자 |
| Game of Thrones | Developmental Prosopagnosia | Patient population |
| 대부분 | Healthy controls | 정상 인구 |

---

## 6.3 Ultra-fast TR (0.608s, PRESTO) ⭐

### 설명

Pippi on the Run은 **매우 빠른 TR (0.608s)을 사용하는 PRESTO sequence**를 사용합니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Temporal Resolution** | 매우 높은 시간적 해상도 (BEACON 내 최고) |
| **Event Timing** | Speech/music block transition 정확한 탐지 |
| **Temporal Dynamics** | 빠른 시간적 변화 추적 |

### 다른 데이터셋과 비교

| 데이터셋 | TR | 설명 |
|----------|-----|------|
| **Pippi on the Run** | ✅ **0.608s** | ⭐ PRESTO, 가장 빠름 |
| 대부분 | 1.5-2.0s | 표준 EPI |
| 일부 | 1.0s | 빠른 EPI |

---

## 6.4 Age Diversity (5-55세, 50년 span) ⭐

### 설명

Pippi on the Run은 **BEACON 내 가장 넓은 연령 범위(5-55세, 50년 span)**를 포함합니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Developmental Perspective** | 연령에 따른 뇌 발달 연구 |
| **Pediatric Data** | 어린이 데이터 포함 (BEACON 내 드뭄) |
| **Age Regression** | 넓은 연령 범위로 연령 예측 task |

### 다른 데이터셋과 비교

| 데이터셋 | Age Range | Span |
|----------|-----------|------|
| **Pippi on the Run** | ✅ **5-55세** | ⭐ **50년** (가장 넓음) |
| NNDb | 18-58세 | 40년 |
| 대부분 | 18-35세 | ~17년 |

---

## 6.5 Language Dominance Measurement ⭐

### 설명

Pippi on the Run은 **언어 우성 반구(language dominance)를 다양한 방법으로 측정**합니다.

### BEACON 가치

| 측면 | 가치 |
|------|------|
| **Language Dominance Data** | Left/Right/bilateral 측정 (BEACON 내 드뭄) |
| **Multiple Techniques** | Wada, fMRI, fTCD, ECS 등 다양한 측정 방법 |
| **Individual Differences** | 언어 우성 반구 개인차 연구 |

### 다른 데이터셋과 비교

| 데이터셋 | Language Dominance | 측정 방법 |
|----------|-------------------|----------|
| **Pippi on the Run** | ✅ **Left/Right/bilateral** | ⭐ **다양한 방법** |
| 대부분 | ❌ 없음 | - |

---

# Part VII: BEACON Task Proposals (BEACON Task 제안)

## 7.1 Task Taxonomy

### 2-Axis 분류 (Output × Target)

|  | **Scalar** | **Timeseries** |
|--|------------|----------------|
| **Demographic** | BM-SEX, BM-AGE ⭐ | - |
| **Clinical** | BM-LANGUAGE-DOMINANCE ⭐, BM-MODALITY | - |
| **Perceptual** | BM-SPEECH-MUSIC ⭐ | BM-SPEECH-MUSIC-TIMESERIES ⭐ |

---

## 7.2 Demographic Tasks

### BM-SEX: Sex Classification

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Female vs Male) |
| **Input** | fMRI temporal mean (film task) |
| **Metric** | Balanced Accuracy, AUC-ROC |
| **난이도** | Easy |
| **N** | 30 (fMRI subjects, Female 58.7%, Male 41.3%) |
| **과학적 가치** | 표준 demographic task |

**⚠️ 주의사항**:
- Class imbalance (Female 58.7%, Male 41.3%)
- Stratified sampling 또는 weighted loss 필요

---

### BM-AGE: Age Regression ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Age (continuous, 5-55세) |
| **Input** | fMRI temporal mean (film task) |
| **Metric** | Pearson r, MSE, MAE |
| **난이도** | Medium |
| **N** | 30 (fMRI subjects) |
| **과학적 가치** | ⭐⭐⭐ (BEACON 내 가장 넓은 연령 범위) |

**과학적 의의**:
- 연령에 따른 뇌 발달 연구
- Developmental perspective
- Pediatric data 포함

**장점**:
- 매우 넓은 연령 범위 (5-55세, 50년 span)
- 어린이부터 중년까지 포함

```python
# Implementation
from beacon.tasks import AgeRegressionTask

task = AgeRegressionTask(
    dataset=PippiOnTheRunDataset(),
    target_col='age',  # 5-55세
    modality='fMRI'  # fMRI subset만 사용
)
```

---

## 7.3 Clinical Tasks

### BM-LANGUAGE-DOMINANCE: Language Dominance Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | 3-way (Left vs Right vs Bilateral) 또는 2-way (Left vs Right) |
| **Input** | fMRI temporal mean (film task) |
| **Metric** | Accuracy, F1 (macro) |
| **난이도** | Medium |
| **N** | 30 (fMRI subjects, language_dominance 있는 경우) |
| **과학적 가치** | ⭐⭐⭐ (BEACON 내 유일) |

**과학적 의의**:
- 언어 우성 반구 예측
- Clinical language mapping support
- Individual differences 연구

**⚠️ 주의사항**:
- Class imbalance 가능 (Left majority)
- Possibly L, bilateral, inconclusive 처리 필요

```python
# Implementation
from beacon.tasks import LanguageDominanceClassificationTask

task = LanguageDominanceClassificationTask(
    dataset=PippiOnTheRunDataset(),
    target_col='language_dominance',  # L vs R vs bilateral
    modality='fMRI'
)
```

---

### BM-MODALITY: Modality Prediction

| 항목 | 내용 |
|------|------|
| **Target** | Binary (iEEG vs fMRI) 또는 3-way (iEEG only vs fMRI only vs Both) |
| **Input** | Demographic features (age, sex, language_dominance) |
| **Metric** | Accuracy |
| **난이도** | Easy |
| **N** | 63 |
| **과학적 가치** | 낮음 (demographic 기반 예측) |

**⚠️ 주의**: 이 task는 clinical decision 기반이므로 fMRI/iEEG 데이터를 직접 사용하는 것은 의미 없음.

---

## 7.4 Perceptual Tasks

### BM-SPEECH-MUSIC: Speech vs Music Classification ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Binary (Speech vs Music block) |
| **Input** | fMRI block-wise average (film task) |
| **Metric** | Accuracy, F1 |
| **난이도** | Medium |
| **N** | 30 (fMRI subjects) × 여러 blocks |
| **과학적 가치** | ⭐⭐⭐ (Language mapping 핵심) |

**과학적 의의**:
- Language-specific activation 탐지
- Clinical language mapping support
- Speech > Music contrast로 언어 영역 탐지

**Implementation**:
```python
# Block-wise analysis
from beacon.tasks import SpeechMusicClassificationTask

task = SpeechMusicClassificationTask(
    dataset=PippiOnTheRunDataset(),
    block_duration=30,  # 30초 blocks (추정)
    modality='fMRI'
)
```

---

### BM-SPEECH-MUSIC-TIMESERIES: Speech vs Music Timeseries Prediction ⭐

| 항목 | 내용 |
|------|------|
| **Target** | Binary timeseries (Speech vs Music at each TR) |
| **Input** | fMRI timeseries (film task, TR=0.608s) |
| **Metric** | Accuracy, F1 |
| **난이도** | Hard |
| **N** | 30 (fMRI subjects) × ~640 TRs (6.5분 / 0.608s) |
| **과학적 가치** | ⭐⭐⭐ (Ultra-fast TR 활용) |

**과학적 의의**:
- Speech/music block transition 정확한 탐지
- Temporal dynamics 추적
- Ultra-fast TR의 장점 활용

**장점**:
- 매우 빠른 TR (0.608s)로 정확한 event timing
- Speech/music transition 정확한 탐지

```python
# Timeseries prediction
from beacon.tasks import SpeechMusicTimeseriesTask

task = SpeechMusicTimeseriesTask(
    dataset=PippiOnTheRunDataset(),
    tr=0.608,  # Ultra-fast TR
    modality='fMRI'
)
```

---

## 7.5 Task 우선순위

| 순위 | Task | 이유 | 구현 난이도 |
|------|------|------|------------|
| 1 | **BM-SPEECH-MUSIC** | 데이터셋의 핵심 contribution, Language mapping | Medium |
| 2 | **BM-AGE** | 가장 넓은 연령 범위 (5-55세, BEACON 내 unique) | Medium |
| 3 | **BM-LANGUAGE-DOMINANCE** | Language dominance 측정 (BEACON 내 드뭄) | Medium |
| 4 | **BM-SPEECH-MUSIC-TIMESERIES** | Ultra-fast TR 활용, temporal dynamics | Hard |
| 5 | BM-SEX | 표준 demographic task | Easy |
| 6 | BM-MODALITY | 낮은 과학적 가치 | Easy |

---

# Part VIII: Preprocessing Methodology (전처리 방법론)

## 8.1 fMRIPrep 설정

| 항목 | 값 |
|------|-----|
| **Pipeline** | fMRIPrep 23.2.1 (권장) |
| **Output Space** | MNI152NLin2009cAsym:res-2 |
| **SDC** | ⚠️ PhaseEncodingDirection 확인 필요 (j, AP) |
| **FreeSurfer** | `--fs-no-reconall` (표준) |
| **Status** | 📦 필요 (30 fMRI subjects) |
| **⚠️ PRESTO Support** | ⚠️ **PRESTO sequence 특수 처리 필요** |

### PRESTO Sequence 전처리 가이드 (원 논문 기반)

원 논문 (Berezutskaya et al. 2022)에서 PRESTO 전처리에 대해 직접 언급:

> *"PRESTO is a 3D sequence and therefore **no slice timing correction is required** when processing these data."*
>
> *"Since most movements are corrected during acquisition with PRESTO, **correction for motion artifacts by using motion parameters may have no beneficial effect** on the data."*

**PRESTO 전처리 핵심 포인트**:

| 단계 | 2D EPI (일반) | 3D PRESTO (Pippi) |
|------|--------------|-------------------|
| **Slice Timing Correction** | ✅ 필요 | ❌ **불필요** (3D라서) |
| **Motion Correction** | ✅ 필요 | ⚠️ 효과 제한적 (acquisition 중 보정됨) |
| **SDC (Distortion Correction)** | ✅ 필요 | ✅ 필요 (PhaseEncodingDirection: j) |
| **Registration** | ✅ 필요 | ✅ 필요 |

**fMRIPrep 권장 옵션**:
```bash
--ignore slicetiming  # 3D acquisition이므로 STC 스킵
--use-syn-sdc         # PhaseEncodingDirection 있음 (j, AP)
```

**⚠️ 주의사항**:
- fMRIPrep은 주로 2D EPI에 최적화되어 있음
- 3D PRESTO에 대한 공식 문서는 제한적
- **1명 테스트 후** 전체 실행 권장

### fMRIPrep 스크립트 (예시)

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_pippi
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=32
#SBATCH --time=24:00:00  # 30 subjects × ~0.5h = ~15h
#SBATCH --mem=115G
#SBATCH --partition=node2

SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
BIDS_DIR="/storage/connectome/kimbo/ds003688"
OUTPUT_DIR="/storage/connectome/kimbo/ds003688/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_pippi"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"

mkdir -p ${OUTPUT_DIR} ${WORK_DIR}

# PRESTO 3D sequence용 설정
# --ignore slicetiming: 3D acquisition이므로 STC 불필요 (원 논문 권장)
# --use-syn-sdc: PhaseEncodingDirection j (AP) 있음
singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --ignore slicetiming \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 32 \
    --omp-nthreads 8 \
    --mem-mb 115000 \
    -w /work \
    --skip_bids_validation
```

**✅ PRESTO 전용 옵션 설명**:
- `--ignore slicetiming`: 3D acquisition은 모든 voxel이 동시에 취득되므로 STC 불필요
- `--use-syn-sdc`: Fieldmap-less SDC (PhaseEncodingDirection: j 확인됨)
- Motion correction은 fMRIPrep이 수행하지만, 원 논문에 따르면 PRESTO 특성상 효과가 제한적일 수 있음

### 예상 시간

| 항목 | 값 |
|------|-----|
| Subjects | 30 (fMRI subjects) |
| 예상 시간/subject | ~0.5h (1 run, PRESTO 특수 처리) |
| **Total** | **~15h (~0.6일)** |
| 권장 노드 | node2 (CPU, 32 cores, 115GB RAM) |

---

## 8.2 iEEG 전처리

### iEEG 데이터 형식

| 형식 | 확장자 | 설명 |
|------|--------|------|
| **BrainVision** | .vhdr, .vmrk, .eeg | BrainVision format |
| **EDF** | .edf | European Data Format |

### iEEG 전처리 Pipeline

**표준 전처리**:
1. **Notch filter**: 50Hz (EU) 또는 60Hz (US) powerline noise 제거
2. **Bandpass filter**: 0.1-200Hz (standard)
3. **Bad channel detection**: 이상 채널 탐지 및 제거
4. **Artifact removal**: 눈깜빡임, 근육 artifact 제거
5. **Re-referencing**: Common average reference 또는 bipolar reference

**⚠️ 주의**: 
- iEEG 전처리는 MNE-Python 또는 FieldTrip 사용
- Clinical data이므로 전처리 파라미터 조정 필요

---

## 8.3 Block-based Analysis

### Speech vs Music Block 구분

```python
def extract_speech_music_blocks(events_file, tr=0.608):
    """
    Speech/music blocks 추출
    
    Args:
        events_file: events.tsv 파일 경로
        tr: TR (초, 0.608s)
    
    Returns:
        speech_trs: Speech block TR indices
        music_trs: Music block TR indices
    """
    events = pd.read_csv(events_file, sep='\t')
    
    speech_trs = []
    music_trs = []
    
    for _, row in events.iterrows():
        onset_tr = int(row['onset'] / tr)
        duration_tr = int(row['duration'] / tr)
        end_tr = onset_tr + duration_tr
        
        tr_indices = list(range(onset_tr, end_tr))
        
        if row['trial_type'] == 'speech':
            speech_trs.extend(tr_indices)
        elif row['trial_type'] == 'music':
            music_trs.extend(tr_indices)
    
    return speech_trs, music_trs
```

---

# Part IX: Comparison with Other Datasets (타 데이터셋 비교)

## 9.1 Multimodal 데이터셋 비교

| 항목 | Pippi on the Run | 다른 BEACON 데이터셋 |
|------|-----------------|---------------------|
| **Modality** | **fMRI + iEEG** | fMRI only (대부분) |
| **Simultaneous Recording** | ✅ 일부 피험자 (18명) | ❌ 없음 |
| **Clinical Population** | ✅ Epilepsy patients | 대부분 healthy controls |

---

## 9.2 TR 비교

| 데이터셋 | TR | Sequence |
|----------|-----|----------|
| **Pippi on the Run** | ✅ **0.608s** | ⭐ **PRESTO** (가장 빠름) |
| 대부분 | 1.5-2.0s | Standard EPI |
| 일부 | 1.0s | Fast EPI |
| ParanoiaStory | 1.0s | Standard EPI |

---

## 9.3 Age Range 비교

| 데이터셋 | Age Range | Span |
|----------|-----------|------|
| **Pippi on the Run** | ✅ **5-55세** | ⭐ **50년** (가장 넓음) |
| NNDb | 18-58세 | 40년 |
| 대부분 | 18-35세 | ~17년 |

---

## 9.4 BEACON 내 고유 기여

| 측면 | Pippi on the Run의 고유 가치 |
|------|---------------------------|
| **Multimodal** | BEACON 내 유일한 fMRI+iEEG 동시 기록 |
| **Clinical Population** | Epilepsy 환자 (BEACON 내 드뭄) |
| **Ultra-fast TR** | 0.608s PRESTO (BEACON 내 가장 빠름) |
| **Age Diversity** | 5-55세 (BEACON 내 가장 넓은 범위) |
| **Language Dominance** | 언어 우성 반구 측정 (BEACON 내 드뭄) |
| **Language Mapping** | 임상 언어 맵핑 목적 (BEACON 내 유일) |

---

# Part X: Implementation Checklist (구현 체크리스트)

## Phase 1: Dataset Class 구현

- [ ] `beacon/datasets/pippi_on_the_run.py` 생성
- [ ] `PippiOnTheRunDataset` 클래스 구현
- [ ] Registry 등록: `@Registry.register_dataset("pippi_on_the_run")`
- [ ] 기본 메서드 구현:
  - [ ] `load_participants()` - participants.tsv 로드
  - [ ] `load_fmri_film()` - fMRI film task 로드
  - [ ] `load_fmri_rest()` - fMRI rest task 로드 (선택적)
  - [ ] `load_ieeg_film()` - iEEG film task 로드 (선택적)
  - [ ] `load_ieeg_rest()` - iEEG rest task 로드 (선택적)
  - [ ] `load_events()` - events.tsv 로드 (speech/music blocks)
  - [ ] `get_modality()` - Modality (iEEG/fMRI/Both) 반환
  - [ ] `get_language_dominance()` - Language dominance 반환
  - [ ] `extract_speech_music_blocks()` - Speech/music blocks 추출

## Phase 2: Preprocessing

- [ ] PRESTO sequence 호환성 확인 (fMRIPrep)
- [ ] 촬영 파라미터 확인 (TR=0.608s, PRESTO sequence 확인됨)
- [ ] fMRIPrep 스크립트 작성 (`scripts/fmriprep/singularity_pippi_node2.sh`)
- [ ] PRESTO sequence 특수 처리 (필요 시)
- [ ] Fieldmaps 확인 (확인 필요)
- [ ] fMRIPrep 실행 (30 fMRI subjects, ~15h)
- [ ] Motion metrics 확인 (FD, framewise displacement)
- [ ] QC 확인 (HTML reports)
- [ ] Derivatives 경로 문서화

## Phase 3: iEEG Preprocessing (선택적)

- [ ] iEEG 데이터 형식 확인 (.vhdr, .vmrk, .eeg 또는 .edf)
- [ ] MNE-Python 또는 FieldTrip 설치
- [ ] iEEG 전처리 pipeline 구현
- [ ] Notch filter, bandpass filter 적용
- [ ] Bad channel detection 및 제거
- [ ] Artifact removal
- [ ] Re-referencing

## Phase 4: Speech vs Music Tasks

- [ ] **BM-SPEECH-MUSIC task 구현** (핵심! Block-wise classification)
- [ ] **BM-SPEECH-MUSIC-TIMESERIES task 구현** (핵심! Timeseries prediction, ultra-fast TR 활용)

## Phase 5: Demographic Tasks

- [ ] **BM-AGE task 구현** (핵심! 5-55세, BEACON 내 가장 넓은 범위)
- [ ] BM-SEX task 구현

## Phase 6: Clinical Tasks

- [ ] **BM-LANGUAGE-DOMINANCE task 구현** (핵심! Language dominance classification)

## Phase 7: Validation

- [ ] DATASETS.md 상태 업데이트 (📦 → ✅ 또는 🔄)
- [ ] TASKS.md 업데이트 (BM-SPEECH-MUSIC, BM-AGE, BM-LANGUAGE-DOMINANCE 추가)
- [ ] Baseline 측정 (PCA-Ridge)
- [ ] 결과 문서화

---

# Part XI: References and Resources (참고 자료)

## 원 논문

### Dataset/핵심 발견 논문

> Berezutskaya, J., Vansteensel, M. J., Aarnoutse, E. J., Freudenburg, Z. V., Piantoni, G., Branco, M. P., & Ramsey, N. F. (2022). Open multimodal iEEG-fMRI dataset from naturalistic stimulation with a short audiovisual film. *Scientific Data*, 9(1), 91. https://doi.org/10.1038/s41597-022-01173-0

### Preprint

> Berezutskaya, J., Vansteensel, M. J., Aarnoutse, E. J., Freudenburg, Z. V., Piantoni, G., Branco, M. P., & Ramsey, N. F. (2021). Open multimodal iEEG-fMRI dataset from naturalistic stimulation with a short audiovisual film. *bioRxiv*. https://www.biorxiv.org/content/10.1101/2021.06.09.447733

## OpenNeuro 링크

- **ds003688**: https://openneuro.org/datasets/ds003688

## 비디오 설명

- **Dataset Video**: https://www.youtube.com/watch?v=C14cWM1CvrE&t=13s

## 연구팀 링크

- **UMC Utrecht ECoG Research Team**: https://www.nick-ramsey.eu/

## 인용 형식

```bibtex
@article{berezutskaya2022open,
  title={Open multimodal iEEG-fMRI dataset from naturalistic stimulation with a short audiovisual film},
  author={Berezutskaya, Julia and Vansteensel, Mariska J and Aarnoutse, Erik J and Freudenburg, Zachary V and Piantoni, Giovanni and Branco, Mariana P and Ramsey, Nick F},
  journal={Scientific Data},
  volume={9},
  number={1},
  pages={91},
  year={2022},
  publisher={Nature Publishing Group UK London},
  doi={10.1038/s41597-022-01173-0}
}

@misc{berezutskaya2022pippiontherun,
  title={Open multimodal iEEG-fMRI dataset from naturalistic stimulation with a short audiovisual film},
  author={Berezutskaya, Julia and Vansteensel, Mariska J and Aarnoutse, Erik J and Freudenburg, Zachary V and Piantoni, Giovanni and Branco, Mariana P and Ramsey, Nick F},
  year={2022},
  howpublished={OpenNeuro},
  doi={10.18112/openneuro.ds003688.v1.0.7}
}
```

## 관련 방법론

- **PRESTO Sequence**: Principles of Echo-Shifting with a Train of Observations
- **iEEG Preprocessing**: MNE-Python, FieldTrip
- **Language Mapping**: Electrical cortical stimulation (ECS), Wada test, fMRI language tasks

---

> **문서 버전**: v1.0
> **작성일**: 2026-01-10
> **작성자**: Claude (with Bogyeom)
> **목적**: BEACON Benchmark용 Pippi on the Run (ds003688) 통합 문서화
> **다음 단계**:
>   1. 데이터 다운로드 완료 확인 (8개 파일 남음)
>   2. Events.tsv 파일 확인 (speech/music block timing)
>   3. Stimuli annotations 확인 (movie annotations)
>   4. PRESTO sequence fMRIPrep 호환성 확인 (⚠️ 중요!)
>   5. fMRIPrep 스크립트 작성 및 실행 (30 fMRI subjects, PRESTO 특수 처리)
>   6. Dataset class 구현
>   7. BM-SPEECH-MUSIC, BM-AGE, BM-LANGUAGE-DOMINANCE task 구현 (핵심 contribution)

