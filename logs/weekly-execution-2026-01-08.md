# Weekly Execution Plan: 1-Epoch Test Matrix (Jan 8-10, 2026)

## Goal
5 datasets × all tasks × 4 models (pca_ridge, brain_jepa, swift, neuromamba)에 대해 1-epoch 테스트를 실행하여:
1. 실행 시간 측정
2. Memory/GPU 사용량 측정 (sacct + 코드 profiling)
3. 코드 정상 동작 확인

## Execution Strategy (2단계 접근)
**1단계**: 각 데이터셋별 핵심 task (sex, age, timeseries 1개)만 1-epoch 테스트
**2단계**: 나머지 annotation 코드 구현 + 추가 task 테스트

### 핵심 Task Matrix (1단계)

| Dataset | Scalar Tasks | Timeseries Task | Status |
|---------|--------------|-----------------|--------|
| **LePetitPrince** | sex, age | f0 | ✅ 구현됨 |
| **Narratives** | sex, age | - | ⚠️ 확인 필요 |
| **Sherlock** | - (no demographics) | arousal | ⚠️ 외부 annotation |
| **Mr. Bean** | content, ordering | - | ✅ behavioral score |
| **SONG** | sex, age, context-7 | engagement | ✅ 구현됨 |

---

## Phase 0: Infrastructure Setup (Day 1 Morning)

### 0.1 Planning 파일 통합
**기존 파일 정리:**
- `execution-plan.md` → 전체 프로젝트 로드맵 (유지)
- `logs/00-STATUS-*.md` → 삭제 또는 archive
- `logs/2025-12-27-PM-Review.md` → archive

**새 파일 생성:**
- `logs/weekly-execution-2026-01-08.md` - 주간 실행 문서 (matrix 포함)

### 0.2 코드 수정 (3개 파일)

#### A. `scripts/run_benchmark.py` - Scalar task에 --epochs 추가
```python
# argparse에 추가
parser.add_argument("--epochs", type=int, default=50)

# Foundation model config에 전달
if args.model in ["swift", "neuromamba", "brain_jepa"]:
    model_kwargs["num_epochs"] = args.epochs
```

#### B. `scripts/run_benchmark.py` - GPU profiling 추가
```python
import torch

def log_gpu_memory(stage: str):
    if torch.cuda.is_available():
        allocated = torch.cuda.memory_allocated() / 1e9
        reserved = torch.cuda.memory_reserved() / 1e9
        print(f"[GPU] {stage}: {allocated:.2f}GB allocated, {reserved:.2f}GB reserved")

# 호출 위치: data load 후, forward 후, backward 후
```

#### C. `scripts/run_benchmark_timeseries_fm.py` - 동일한 profiling 추가

### 0.3 미구현 Task annotation 구현 (필요시)
TASKS.md에 있지만 아직 load_annotation이 없는 task:
- **LePetitPrince**: logfreq, syntax, wordrate, semantic-bert
- **Narratives**: semantic-bert, semantic-encode, wordrate
- **Sherlock**: arousal, valence (external annotation 필요)
- **Mr. Bean**: event-boundary
- **SONG**: state-ts, wm

→ Day 1에 필수 annotation만 우선 구현 (sex, age, f0, context는 이미 있음)

---

## Phase 1: PCA-Ridge Baseline + 핵심 Task (Day 1 Afternoon)

CPU 기반, node2에서 실행. 빠르므로 전체 5-fold CV도 가능.

### 1단계 핵심 Task만 실행

| Dataset | Tasks | Node | Est. Time |
|---------|-------|------|-----------|
| lepetitprince | sex, age | node2 | 20min |
| narratives | sex, age | node2 | 40min |
| mrbean | content, ordering | node2 | 20min |
| song | sex, age, context-7 | node2 | 20min |

**Sherlock**: 스킵 (scalar task 없음, timeseries는 Day 3에)

**Commands:**
```bash
# 병렬로 제출 가능 (node2)
./scripts/submit_benchmark.sh --model pca_ridge --dataset lepetitprince --tasks "sex age"
./scripts/submit_benchmark.sh --model pca_ridge --dataset narratives --tasks "sex age"
./scripts/submit_benchmark.sh --model pca_ridge --dataset mrbean --tasks "content ordering"
./scripts/submit_benchmark.sh --model pca_ridge --dataset song --tasks "sex age context"
```

---

## Phase 2: Foundation Models - 핵심 Scalar Tasks (Day 2)

### GPU Node 활용 전략
| Node | GPU | 동시 Job 수 | 용도 |
|------|-----|------------|------|
| **node1** | 8x RTX A5000 (24GB) | 2-4 | SwiFT, NeuroMamba |
| **node3** | 8x RTX A5000 (24GB) | 2-4 | Brain-JEPA, 병렬 처리 |

**병렬 실행**: node1 + node3 동시 활용으로 처리량 2배

### Batch Size 최적화 프로세스

**Step 1: 기본 batch size로 시작**
```bash
# 기본값: batch_size=4 (안전)
./scripts/submit_benchmark.sh --model swift --dataset lepetitprince --tasks "sex" --test-time --batch-size 4
```

**Step 2: 실시간 모니터링 (별도 터미널)**
```bash
# GPU 모니터링 (5초마다)
watch -n 5 "nvidia-smi --query-gpu=index,utilization.gpu,utilization.memory,memory.used,memory.total --format=csv"

# Job 상태 확인
watch -n 10 "squeue -u kimbo"

# 로그 실시간 확인
tail -f /scratch/connectome/kimbo/beacon-benchmark/logs/slurm_*.out
```

**Step 3: GPU 사용률 기반 batch size 조정**
| GPU Memory 사용률 | GPU Util % | 조치 |
|------------------|-----------|------|
| < 50% | < 60% | batch_size × 2 |
| 50-80% | 60-90% | ✅ 최적 |
| > 85% | any | batch_size ÷ 2 |
| OOM Error | - | batch_size ÷ 2, 재시도 |

**Step 4: 최적 설정 기록**
```markdown
## Optimal Settings (discovered)

| Model | Dataset | Batch Size | GPU Mem | GPU Util | 1-Epoch Time |
|-------|---------|------------|---------|----------|--------------|
| swift | lepetitprince | 8 | 18GB | 85% | 45s |
| neuromamba | lepetitprince | 4 | 12GB | 70% | 30s |
...
```

### 병렬 실행 계획 (Day 2)

**Morning 9:00-12:00** (node1 + node3 병렬)
```bash
# node1: SwiFT
./scripts/submit_benchmark.sh --model swift --dataset lepetitprince --tasks "sex age" --test-time --node node1

# node3: Brain-JEPA (동시)
./scripts/submit_benchmark.sh --model brain_jepa --dataset lepetitprince --tasks "sex age" --test-time --node node3
```

**Afternoon 13:00-17:00** (node1 + node3 병렬)
```bash
# node1: NeuroMamba
./scripts/submit_benchmark.sh --model neuromamba --dataset lepetitprince --tasks "sex age" --test-time --node node1

# node3: SwiFT (추가 datasets)
./scripts/submit_benchmark.sh --model swift --dataset song --tasks "sex age context" --test-time --node node3
```

**Evening 17:00-21:00** (remaining jobs)
```bash
# 남은 조합들 병렬 처리
# + batch size 최적화 결과 반영하여 재실행
```

### 모니터링 체크포인트

| 시간 | 확인 항목 |
|------|----------|
| Job 시작 5분 후 | GPU 메모리 사용량, batch size 적절한지 |
| Job 시작 15분 후 | 1 epoch 완료 시간 확인, 예상 full run 계산 |
| Job 완료 후 | sacct로 리소스 사용량 기록, 최적 설정 업데이트 |

**Narratives**: 대용량이라 최적 batch size 확정 후 실행

---

## Phase 3: Foundation Models - 핵심 Timeseries (Day 3 Morning)

### LePetitPrince f0 + SONG engagement (구현된 task)
```bash
# SwiFT
./scripts/submit_benchmark.sh --model swift --dataset lepetitprince --tasks "f0" --test-time
./scripts/submit_benchmark.sh --model swift --dataset song --tasks "engagement" --test-time

# NeuroMamba
./scripts/submit_benchmark.sh --model neuromamba --dataset lepetitprince --tasks "f0" --test-time
./scripts/submit_benchmark.sh --model neuromamba --dataset song --tasks "engagement" --test-time

# Brain-JEPA
./scripts/submit_benchmark.sh --model brain_jepa --dataset lepetitprince --tasks "f0" --test-time
./scripts/submit_benchmark.sh --model brain_jepa --dataset song --tasks "engagement" --test-time
```

---

## Phase 4: 추가 Annotation 구현 + 테스트 (Day 3 Afternoon)

### 구현 필요 Annotation 목록

| Dataset | Task | 구현 내용 | 난이도 |
|---------|------|----------|--------|
| LePetitPrince | intensity | prosody annotation 확장 | Easy |
| LePetitPrince | logfreq, syntax | word-level annotation | Medium |
| Narratives | f0, wordrate | audio annotation | Medium |
| Sherlock | arousal, valence | 외부 GitHub 연동 | Hard |
| SONG | state-ts, wm | HMM/trait annotation | Medium |

### 우선순위 (Day 3에 가능한 것)
1. **LePetitPrince intensity** - f0와 동일 파일에서 로드
2. **SONG state-ts** - HMM state annotation
3. **Sherlock arousal** - 외부 repo clone 후 연동

### Analysis (Day 3 Evening)
1. 모든 1-epoch 결과 수집하여 matrix 완성
2. 각 조합별 예상 full run 시간 계산: `full_time = 1_epoch × 50 × 1.2`
3. 실패한 조합 원인 분석
4. 다음 주 실험 우선순위 결정

---

## Result Tracking Matrix

### 1단계 Matrix (핵심 task)

**총 조합 수**: 4 models × 4 datasets × ~2-3 tasks = ~40개 job

| Model | LePetitPrince | SONG | Mr.Bean | Sherlock |
|-------|---------------|------|---------|----------|
| pca_ridge | sex,age | sex,age,ctx | cont,ord | - |
| swift | sex,age,f0 | sex,age,ctx,eng | cont,ord | - |
| neuromamba | sex,age,f0 | sex,age,ctx,eng | cont,ord | - |
| brain_jepa | sex,age,f0 | sex,age,ctx,eng | cont,ord | - |

**Narratives**: 대용량이라 여유 있을 때 추가

---

## 1-Epoch Test Results Matrix

### Legend
- Status: ⏳ PENDING | 🏃 RUNNING | ✅ DONE | ❌ FAILED | 🚫 BLOCKED
- 1-Epoch: 1 epoch 시간 (초)
- Est.Full: 예상 전체 시간 (50 epochs × 1.2)
- GPU: Peak GPU memory (GB)

### PCA-Ridge Baseline (Day 1) - node2/node4 분산

| Dataset | Tasks | Job ID | Node | Status | CV Time | Memory | Notes |
|---------|-------|--------|------|--------|---------|--------|-------|
| lepetitprince | sex, age | 70944 | node2 | ✅ | ~20min | | sex ba=0.58, age mae=2.7 |
| song | sex, age, context | 70959 | node4 | ✅ | ~5min/fold | | sex ba=0.67 |
| mrbean | content, ordering | 70967 | node4 | ❌ | - | | **shape 버그** (수정 필요) |
| narratives | sex, age | 70964 | node2 | ✅ | ~2min/fold | | sex ba=0.84, age mae=4.35 |

### Foundation Models (Day 2-3) - node1 GPU

#### SwiFT

| Dataset | Task | Job ID | Status | 1-Epoch | Est.Full | GPU | Notes |
|---------|------|--------|--------|---------|----------|-----|-------|
| lepetitprince | sex | 70953 | ✅ | 11.5s | ~10min | 10.2GB | ba=0.50, swiftio env |
| lepetitprince | age | 70957 | ✅ | 11.0s | ~9min | 10.2GB | mae=3.64, r2=-0.90 |
| lepetitprince | f0 | | ⏳ | | | | |
| song | sex | 71021 | 🏃 | | | | batch=4, 데이터 로딩 중 |
| song | age | 71022 | 🏃 | | | | batch=4 |
| song | context | 71023 | 🏃 | | | | batch=4 |
| song | engagement | | ⏳ | | | | |
| mrbean | content | | ⏳ | | | | |
| mrbean | ordering | | ⏳ | | | | |

#### NeuroMamba

| Dataset | Task | Job ID | Status | 1-Epoch | Est.Full | GPU | Notes |
|---------|------|--------|--------|---------|----------|-----|-------|
| lepetitprince | sex | 70949 | ✅ | 51.2s | ~43min | 23.6GB | ba=0.50, 5-fold CV 완료 |
| lepetitprince | age | 70963 | ✅ | 41.5s | ~35min | 23.9GB | mae=14.9, 5-fold CV 완료 |
| lepetitprince | f0 | | ⏳ | | | | |
| song | sex | 71024 | 🏃 | | | | batch=4, 데이터 로딩 중 |
| song | age | 71025 | 🏃 | | | | batch=4 |
| song | context | 71026 | 🏃 | | | | batch=4 |
| song | engagement | | ⏳ | | | | |
| mrbean | content | | ⏳ | | | | |
| mrbean | ordering | | ⏳ | | | | |

#### Brain-JEPA

| Dataset | Task | Job ID | Status | 1-Epoch | Est.Full | GPU | Notes |
|---------|------|--------|--------|---------|----------|-----|-------|
| lepetitprince | sex | 70950 | ✅ | 6.4s | ~5min | ~2GB | ba=0.50 (expected for 1-epoch) |
| lepetitprince | age | 70958 | ✅ | 6.1s | ~5min | ~2GB | mae=22.0, r2=-33.0 (1-epoch) |
| lepetitprince | f0 | | ⏳ | | | | |
| song | sex | 71027 | 🏃 | | | | batch=8 |
| song | age | 71028 | ⏳ | | | | batch=8, pending |
| song | context | 71029 | ⏳ | | | | batch=8, pending |
| song | engagement | | ⏳ | | | | |
| mrbean | content | | ⏳ | | | | |
| mrbean | ordering | | ⏳ | | | | |

#### PCA-Ridge (MrBean 재제출)

| Dataset | Task | Job ID | Status | Notes |
|---------|------|--------|--------|-------|
| mrbean | content, ordering | 71020 | ⏳ | shape 버그 수정 완료, 재제출 |

---

## Optimal Settings (discovered)

| Model | Dataset | Batch Size | GPU Mem | 1-Epoch Time | Notes |
|-------|---------|------------|---------|--------------|-------|
| brain_jepa | lepetitprince | 4 | ~2GB | 6.1-6.4s | 가장 빠름, 가장 적은 메모리 |
| swift | lepetitprince | 2 | 10.2GB | 11.0-11.5s | swiftio env 필수 (monai) |
| neuromamba | lepetitprince | 4 | 23.6GB | 51.2s | GPU 거의 full (24GB) |
| swift | song | 2 | TBD | TBD | |
| neuromamba | song | 4 | TBD | TBD | |
| brain_jepa | song | 4 | TBD | TBD | |

---

## Critical Files to Modify

| File | Change | Priority |
|------|--------|----------|
| `scripts/run_benchmark.py` | Add --epochs, --batch-size, GPU profiling | P0 |
| `scripts/run_benchmark_timeseries_fm.py` | Add --batch-size, GPU profiling | P0 |
| `scripts/submit_benchmark.sh` | Pass --epochs, --batch-size, --node to scripts | P0 |
| `logs/weekly-execution-2026-01-08.md` | Create new tracking doc with optimal settings | P0 |
| `beacon/datasets/*.py` | Add missing load_annotation methods | P1 |

### 코드 수정 상세

#### A. submit_benchmark.sh 추가 옵션
```bash
# 새 옵션 추가
--batch-size)  BATCH_SIZE="$2"; shift 2 ;;
--node)        TARGET_NODE="$2"; shift 2 ;;

# sbatch 명령에 노드 지정
#SBATCH --nodelist=${TARGET_NODE:-node1}

# 스크립트에 batch size 전달
CMD="$CMD --batch-size $BATCH_SIZE"
```

#### B. run_benchmark.py batch size 지원
```python
parser.add_argument("--batch-size", type=int, default=4,
                    help="Batch size for training")

# Foundation model config에 전달
model_kwargs["batch_size"] = args.batch_size
```

---

## Risk Mitigation

1. **구현 안 된 task**: 먼저 구현된 task(sex, age, f0, context)로 진행, 나머지는 annotation 구현 후 추가
2. **Memory 문제**: 작은 데이터셋(Sherlock 16명)부터 시작
3. **Node 충돌**: pca_ridge는 node2, Foundation은 node1 분리
4. **실패 시**: 로그 확인 후 즉시 원인 파악, 필요시 --mem 증가

---

## Success Criteria

- [ ] 모든 (dataset × model × task) 조합에 대해 1-epoch 테스트 완료
- [ ] 각 조합의 실행 시간, GPU memory 기록
- [ ] 코드 문제 없이 동작하는 조합 리스트 확정
- [ ] 다음 주 full run을 위한 시간 추정치 확보

---

## Execution Log (실행 중 발견/수정 사항)

### 2026-01-07 (Day 1)

#### 계획 대비 변경사항

| 시간 | 변경 내용 | 이유 |
|------|----------|------|
| 17:00 | Foundation Models 조기 시작 (Day 2 → Day 1) | GPU node1 여유, 병렬 활용 |
| 18:00 | Narratives PCA-Ridge 추가 제출 | 초기 제출에서 누락됨 |
| 18:20 | `--test-time` 15분 → 6시간 변경 | SONG 데이터 로딩만 30분 소요 |
| 18:25 | mrbean job 취소 후 재제출 (6h limit) | 30분 timeout으로 부족 |

#### 발견된 이슈 및 해결

| 이슈 | 원인 | 해결 |
|------|------|------|
| SwiFT OOM (1708GB 할당 시도) | neuromamba env에 monai 없음 → fallback encoder 버그 | swiftio env 사용 (monai 포함) |
| SONG job timeout | 26명 × 7 runs = 182개 NIfTI 로딩 ~30분 | --time 2h로 재제출 |
| Mr.Bean sex/age 없음 | participants.tsv 파일 없음 | content, ordering만 테스트 |

#### 코드 수정 (submit_benchmark.sh)

```bash
# 1. SwiFT 환경 변경
swift)
    PYTHON="/home/connectome/kimbo/.conda/envs/swiftio/bin/python"  # monai 필수
    NODE="node1"  # swiftio는 /home에 있어 node1만 접근 가능
    ;;

# 2. --test-time timeout 변경
TIME="06:00:00"  # 기존 00:15:00 → 06:00:00
```

#### 데이터셋별 특이사항

| Dataset | 특이사항 |
|---------|----------|
| **LePetitPrince** | 49명 × 1 run, 로딩 빠름 (~2분) |
| **SONG** | 26명 × 7 runs, 로딩 느림 (~30분) |
| **Mr.Bean** | 53명, 인구통계 없음 (sex/age 불가) |
| **Narratives** | 345 scans, 대용량 (로딩 시간 미확인) |

#### 모델별 1-epoch 성능 (LePetitPrince)

| Model | 1-Epoch Time | GPU Memory | Notes |
|-------|--------------|------------|-------|
| Brain-JEPA | 6.1-6.4s | ~2GB | 가장 빠름/가벼움 |
| SwiFT | 11.0-11.5s | 10.2GB | swiftio env 필수 |
| NeuroMamba | 41-51s | 23.6GB | GPU 거의 full |
| PCA-Ridge | ~20min (5-fold CV) | CPU only | 전체 CV 포함 |
