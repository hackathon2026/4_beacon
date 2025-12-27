# Sherlock Dataset Report

> 작성일: 2025-12-27
> 목적: BEACON 벤치마크용 fMRIPrep 전처리 준비

---

## 1. 개괄 설명

| 항목 | 내용 |
|------|------|
| **Dataset Name** | Sherlock Movie Watching Dataset |
| **OpenNeuro ID** | ds001132 |
| **DOI** | 10.18112/openneuro.ds001132.v1.0.0 |
| **License** | CC0 (Public Domain) |
| **Source** | `/storage/bigdata/Sherlock/` → `/storage/connectome/kimbo/Sherlock/` |
| **Data Size** | 6.2 GB |

---

## 2. N수 및 기술적 특성

| 항목 | 값 |
|------|-----|
| **Subjects** | 16명 (논문에서는 17명, 1명 제외) |
| **Scanner** | Siemens Skyra 3T |
| **TR** | 1.5s |
| **TE** | 28ms |
| **Flip Angle** | 64° |

### Tasks (3개)

| Task | 설명 | TRs (cropped) |
|------|------|---------------|
| `sherlockPart1` | 영화 전반부 (~25분) | 946 TRs |
| `sherlockPart2` | 영화 후반부 (~25분) | 1030 TRs |
| `freerecall` | 자유 회상 (verbal) | 가변 (subject별 상이) |

### 영화 정보

- **자극**: BBC Sherlock Episode 1 (첫 50분)
- **Scene**: 총 50개 scene으로 분할
- **언어**: 영어 (British English)

---

## 3. Naturalistic fMRI에서의 중요성

### 왜 Sherlock인가?

1. **Memory + Narrative 연구의 Gold Standard**
   - 시청 → 회상 패러다임으로 encoding/retrieval 비교 가능
   - 개인 간 공유된 기억 표상 연구의 선구적 데이터셋

2. **Scene 단위 Annotation 제공**
   - 50개 scene의 onset/offset 정보
   - Recall scene과 Movie scene 매핑

3. **Hasson Lab의 대표 데이터셋**
   - ISC (Inter-Subject Correlation) 연구의 핵심 자료
   - 60+ 후속 연구에서 활용

### Brain Foundation Model 평가 적합성

| 평가 측면 | Sherlock 장점 |
|----------|---------------|
| **Temporal Dynamics** | 긴 영상 (50분) + scene segmentation |
| **Memory Task** | 시청 vs 회상 비교 가능 |
| **Event Understanding** | Scene boundary detection 가능 |
| **Cross-modal** | 시각 + 청각 + 언어 통합 |

---

## 4. 데이터 특징

### 제공 데이터

```
Sherlock/
├── sub-{01..16}/
│   ├── anat/
│   │   └── sub-XX_T1w.nii.gz           # T1 해부 영상
│   └── func/
│       ├── sub-XX_task-sherlockPart1_bold.nii.gz
│       ├── sub-XX_task-sherlockPart2_bold.nii.gz
│       ├── sub-XX_task-freerecall_bold.nii.gz
│       └── *_events.tsv                # onset/duration
├── derivatives/
│   └── PCC_481vox_3mm.nii              # PCC ROI mask
├── task-sherlockPart1_bold.json        # 촬영 파라미터
├── task-sherlockPart2_bold.json
├── task-freerecall_bold.json
└── README                              # Scene annotation 포함
```

### Scene Annotation

- Movie: 50개 scene (onset/offset in TRs)
- Recall: Subject별 다른 scene coverage
- Cropping 정보 제공 (subject별 시작/끝 TR)

### PCC ROI

- 481 voxels, 3mm resolution
- Posterior Cingulate Cortex (memory-related)
- Shirer et al. (2012) resting-state atlas 기반

---

## 5. 주요 출판 논문

### Primary Paper

**Chen, J., Leong, Y.C., Honey, C.J., Yong, C.H., Norman, K.A., & Hasson, U. (2017)**
*Shared memories reveal shared structure in neural activity across individuals*
Nature Neuroscience, 20, 115-125.
- DOI: [10.1038/nn.4450](https://doi.org/10.1038/nn.4450)
- PMC: [PMC5191958](https://pmc.ncbi.nlm.nih.gov/articles/PMC5191958/)

### Key Findings

1. 영화 시청 후 자유 회상 시 event-specific 패턴이 재활성화
2. 개인 간 recall 패턴이 유사 (shared memory representation)
3. Recall 패턴이 perception 패턴과 다름 (memory reshaping)
4. Default network, MTL, high-level visual areas에서 관찰

### Related Publications

- [Baldassano et al. (2017)](https://doi.org/10.1016/j.neuron.2017.06.041) - Event segmentation
- [Zadbood et al. (2017)](https://doi.org/10.1093/cercor/bhw327) - Memory transfer

---

## 6. fMRIPrep 전처리 세팅

### 권장 설정 (node2, CPU-only)

```bash
fmriprep \
    /storage/connectome/kimbo/Sherlock \
    /storage/connectome/kimbo/Sherlock/derivatives \
    participant \
    --participant-label {01..16} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --skip-bids-validation \
    --fs-no-reconall \
    --nthreads 8 \
    --omp-nthreads 4 \
    --mem-mb 32000 \
    --stop-on-first-crash \
    -w /scratch/connectome/kimbo/work_sherlock
```

### 시간 추정

| 항목 | 값 |
|------|-----|
| **Subjects** | 16명 |
| **Runs per subject** | 3 (Part1 + Part2 + Recall) |
| **예상 시간/subject** | ~2-3시간 (no-reconall) |
| **총 예상 시간** | ~32-48시간 |
| **병렬 처리** | 4-6 subjects 동시 (node2 RAM 고려) |

### SLURM Array Job 설정

```bash
#!/bin/bash
#SBATCH --job-name=fmriprep_sherlock
#SBATCH --nodelist=node2
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=6:00:00
#SBATCH --array=1-16%4
#SBATCH --output=logs/slurm_%A_%a_sherlock.out
#SBATCH --error=logs/slurm_%A_%a_sherlock.err

SUBJECT=$(printf "%02d" $SLURM_ARRAY_TASK_ID)

fmriprep \
    /storage/connectome/kimbo/Sherlock \
    /storage/connectome/kimbo/Sherlock/derivatives \
    participant \
    --participant-label ${SUBJECT} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --skip-bids-validation \
    --fs-no-reconall \
    --nthreads 8 \
    --omp-nthreads 4 \
    --mem-mb 32000 \
    -w /scratch/connectome/kimbo/work_sherlock/sub-${SUBJECT}
```

### 효율성 고려사항

1. **node2 사용 이유**: CPU-only, idle 상태, GPU job과 분리
2. **`%4` 제한**: 메모리 경합 방지 (32GB × 4 = 128GB < node2 RAM)
3. **`--fs-no-reconall`**: FreeSurfer surface reconstruction 생략 (~3시간 절약/subject)
4. **Work dir 분리**: Subject별 work directory로 충돌 방지

---

## 7. 다음 단계

1. [ ] 데이터 복사: `/storage/bigdata/Sherlock/` → `/storage/connectome/kimbo/Sherlock/`
2. [ ] BIDS validation 확인
3. [ ] fMRIPrep SLURM job 제출
4. [ ] 전처리 완료 후 SherlockDataset 클래스 구현

---

## Sources

- [OpenNeuro ds001132](https://openneuro.org/datasets/ds001132/versions/00003)
- [Nature Neuroscience Paper](https://www.nature.com/articles/nn.4450)
- [PubMed](https://pubmed.ncbi.nlm.nih.gov/27918531/)
- [PMC Full Text](https://pmc.ncbi.nlm.nih.gov/articles/PMC5191958/)
- [Princeton DataSpace](https://dataspace.princeton.edu/handle/88435/dsp01nz8062179)

---

#beacon #sherlock #fmriprep #dataset #2025-12-27
