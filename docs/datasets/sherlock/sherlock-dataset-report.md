# Sherlock Dataset Report

> 작성일: 2025-12-27
> 업데이트: 2025-12-28
> 목적: BEACON 벤치마크용 fMRIPrep 전처리 및 데이터셋 분석

---

## 1. 개괄 설명

| 항목 | 내용 |
|------|------|
| **Dataset Name** | Sherlock Movie Watching Dataset |
| **OpenNeuro ID** | [ds001132](https://openneuro.org/datasets/ds001132) |
| **DOI** | 10.18112/openneuro.ds001132.v1.0.0 |
| **License** | CC0 (Public Domain) |
| **BIDS Version** | 1.0.2 |
| **Data Size** | 6.2 GB (git-annex) → 13 GB (실제) |

### 데이터 출처
- **Original**: `/storage/bigdata/Sherlock/`
- **Working Copy**: `/storage/connectome/kimbo/Sherlock/`

---

## 2. N수 및 기본 정보

| 항목 | 값 |
|------|-----|
| **Subjects** | **16명** (논문: 17명, 1명 데이터 손실로 제외) |
| **Scanner** | Siemens Skyra 3T |
| **TR** | 1.5s |
| **TE** | 28ms |
| **Flip Angle** | 64° |
| **Voxel Size** | 미기재 (원본 확인 필요) |

### Tasks (3개)

| Task | 설명 | Duration | TRs (cropped) |
|------|------|----------|---------------|
| `sherlockPart1` | 영화 전반부 | ~25분 | 946 TRs |
| `sherlockPart2` | 영화 후반부 | ~25분 | 1030 TRs |
| `freerecall` | 자유 회상 (verbal) | 가변 | Subject별 상이 |

### 자극 정보

- **콘텐츠**: BBC Sherlock Episode 1 "A Study in Pink" (첫 50분)
- **언어**: British English
- **Scene 분할**: 총 50개 scene
- **특징**: 대사 많음, 복잡한 narrative, mystery/detective 장르

---

## 3. Naturalistic fMRI에서의 중요성

### 왜 Sherlock인가?

1. **Memory + Narrative 연구의 Gold Standard**
   - 시청(encoding) → 회상(retrieval) 패러다임
   - 개인 간 공유된 기억 표상(shared memory representation) 연구
   - Event segmentation 연구의 핵심 데이터셋

2. **Scene 단위 Annotation**
   - 50개 scene의 onset/offset 정보 (TR 단위)
   - Movie scene ↔ Recall scene 매핑
   - Subject별 recall coverage 다름 (자연스러운 기억 차이)

3. **Hasson Lab의 대표 데이터셋**
   - ISC (Inter-Subject Correlation) 연구
   - 60+ 후속 연구에서 활용
   - Memory, narrative, event cognition 분야 핵심 자료

### Brain Foundation Model 평가 적합성

| 평가 측면 | Sherlock 장점 | 한계점 |
|----------|---------------|--------|
| **Temporal Dynamics** | 긴 영상 (50분) + scene segmentation | N수 적음 (16명) |
| **Memory Task** | 시청 vs 회상 비교 가능 | Recall 길이 가변적 |
| **Event Understanding** | Scene boundary detection 가능 | Ground truth 주관적 |
| **Cross-modal** | 시각 + 청각 + 언어 통합 | Fieldmap 없음 |

### BEACON에서의 활용 계획

| Task Type | Target | Metric |
|-----------|--------|--------|
| Scalar | Scene ID classification | Accuracy |
| Timeseries | Scene boundary detection | F1, IoU |
| Scalar | Recall accuracy prediction | Correlation |

---

## 4. 데이터 특징

### 제공 데이터 구조

```
Sherlock/
├── sub-{01..16}/
│   ├── anat/
│   │   └── sub-XX_T1w.nii.gz           # T1 해부 영상
│   └── func/
│       ├── sub-XX_task-sherlockPart1_bold.nii.gz
│       ├── sub-XX_task-sherlockPart2_bold.nii.gz
│       ├── sub-XX_task-freerecall_bold.nii.gz
│       └── *_events.tsv                # onset/duration (minimal)
├── derivatives/
│   └── PCC_481vox_3mm.nii              # PCC ROI mask (재현용)
├── task-*.json                         # 촬영 파라미터
└── README                              # Scene annotation 상세
```

### JSON 메타데이터 (기술적 한계)

```json
{
  "RepetitionTime": 1.5,
  "TaskName": "part 1 of Sherlock episode",
  "EchoTime": 0.028,
  "FlipAngle": 64,
  "Manufacturer": "Siemens",
  "ManufacturersModelName": "Skyra",
  "MagneticFieldStrength": "3"
}
```

**누락된 정보:**
- ❌ `PhaseEncodingDirection` - SDC 불가
- ❌ `SliceTiming` - Slice timing correction 제한적
- ❌ `TotalReadoutTime` - Fieldmap 기반 SDC 불가

### Scene Annotation (README에서 제공)

**Movie Scenes (50개):**
- Part 1: 27 scenes (onset/offset in TRs)
- Part 2: 23 scenes (onset/offset in TRs)

**Recall Scenes:**
- Subject별 다른 scene coverage
- 각 subject가 기억한 scene만 포함
- Movie scene 번호와 매핑됨

### Cropping 정보

각 subject별로 시작/끝 TR을 crop해야 scene timestamp가 맞음:
- Part 1: 대부분 시작 20 TRs 제거 → 최종 946 TRs
- Part 2: 대부분 시작 20 TRs 제거 → 최종 1030 TRs
- Subject 4는 예외 (시작 6 TRs만 제거)

### PCC ROI (derivatives)

- **목적**: 전처리 검증용 (논문 재현)
- **크기**: 481 voxels, 3mm resolution
- **영역**: Posterior Cingulate Cortex
- **출처**: Shirer et al. (2012) resting-state atlas
- **사용법**: Movie vs Recall correlation으로 전처리 검증

---

## 5. 주요 출판 논문

### Primary Paper

**Chen, J., Leong, Y.C., Honey, C.J., Yong, C.H., Norman, K.A., & Hasson, U. (2017)**
*Shared memories reveal shared structure in neural activity across individuals*
**Nature Neuroscience**, 20, 115-125.

| 링크 | URL |
|------|-----|
| DOI | [10.1038/nn.4450](https://doi.org/10.1038/nn.4450) |
| PubMed | [27918531](https://pubmed.ncbi.nlm.nih.gov/27918531/) |
| PMC | [PMC5191958](https://pmc.ncbi.nlm.nih.gov/articles/PMC5191958/) |

### Key Findings

1. 영화 시청 후 자유 회상 시 **event-specific 패턴이 재활성화**
2. 개인 간 recall 패턴이 유사 (**shared memory representation**)
3. Recall 패턴이 perception 패턴과 다름 (**memory reshaping**)
4. Default network, MTL, high-level visual areas에서 관찰

### Related Publications (Sherlock 데이터 사용)

| 논문 | 주제 | DOI |
|------|------|-----|
| Baldassano et al. (2017) Neuron | Event segmentation | [10.1016/j.neuron.2017.06.041](https://doi.org/10.1016/j.neuron.2017.06.041) |
| Zadbood et al. (2017) Cereb Cortex | Memory transfer | [10.1093/cercor/bhw327](https://doi.org/10.1093/cercor/bhw327) |
| Chen et al. (2016) NeuroImage | Semantic alignment | [10.1016/j.neuroimage.2016.08.008](https://doi.org/10.1016/j.neuroimage.2016.08.008) |

---

## 6. 전처리 세팅 및 효율성

### fMRIPrep 설정 (최종)

```bash
singularity run fmriprep-23.2.1.sif \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --fs-no-reconall \
    --ignore fieldmaps \
    --nprocs 8 \
    --omp-nthreads 4 \
    --mem-mb 30000 \
    --skip_bids_validation
```

### 주요 옵션 설명

| 옵션 | 설정 | 이유 |
|------|------|------|
| `--fs-no-reconall` | 사용 | FreeSurfer surface reconstruction 생략 (~3시간 절약) |
| `--ignore fieldmaps` | 사용 | PhaseEncodingDirection 없어서 SDC 불가 |
| `--use-syn-sdc` | ❌ 사용 안함 | PhaseEncodingDirection 필요하나 없음 |
| `--use-aroma` | ❌ 사용 안함 | 별도 denoising 계획 |
| `--output-spaces` | MNI152NLin2009cAsym:res-2 | 표준 공간, 2mm resolution |

### SLURM 설정

```bash
#SBATCH --nodelist=node2        # CPU-only 노드
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=6:00:00
#SBATCH --array=1-16%4          # 동시 4개
```

### 시간 추정

| 항목 | 값 |
|------|-----|
| **Subject당 예상 시간** | 2-3시간 |
| **동시 실행** | 4개 (메모리 제한) |
| **총 예상 시간** | 8-12시간 |
| **Node** | node2 (CPU-only, idle) |

### 현재 Job 상태

| Job ID | Status | Node | Submitted |
|--------|--------|------|-----------|
| 69147 | Running | node2 | 2025-12-28 06:42 |

### 기술적 한계 및 대응

| 한계 | 영향 | 대응 |
|------|------|------|
| PhaseEncodingDirection 없음 | SDC 불가 | `--ignore fieldmaps` |
| SliceTiming 없음 | STC 제한적 | fMRIPrep 자동 추정 |
| N수 적음 (16명) | 통계적 power 낮음 | Pilot 용도로 활용 |
| Cropping 필요 | 추가 후처리 필요 | README 참고하여 적용 |

---

## 7. BEACON 통합 계획

### 데이터셋 구현

```python
# beacon/datasets/sherlock.py (예정)
@Registry.register_dataset("sherlock")
class SherlockDataset(BaseDataset):
    def __init__(self, data_dir, crop=True):
        # Movie: Part1 + Part2
        # Recall: 별도 처리
        pass

    def get_scene_annotations(self):
        # 50 scenes with onset/offset
        pass
```

### 지원 Tasks

| Task | Output Type | Target |
|------|-------------|--------|
| Scene Classification | Scalar | 50-class |
| Scene Boundary Detection | Event | Binary |
| Recall Prediction | Scalar | Continuous |

---

## Sources

- [OpenNeuro ds001132](https://openneuro.org/datasets/ds001132/versions/00003)
- [Nature Neuroscience Paper](https://www.nature.com/articles/nn.4450)
- [PubMed](https://pubmed.ncbi.nlm.nih.gov/27918531/)
- [PMC Full Text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5191958/)
- [Princeton DataSpace](https://dataspace.princeton.edu/handle/88435/dsp01nz8062179)

---

#beacon #sherlock #fmriprep #dataset #naturalistic #memory #2025-12-28
