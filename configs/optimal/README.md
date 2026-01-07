# Optimal Settings for BEACON Benchmark

이 폴더에는 실험 환경별 최적 설정이 저장됩니다.

## 현재 환경: Transconnectome Lab Server

### 하드웨어 스펙

| Node | Type | CPU | RAM | GPU | 용도 |
|------|------|-----|-----|-----|------|
| **node1** | GPU | 64 cores | 256GB | 8x RTX A5000 (24GB each) | Foundation Models |
| **node3** | GPU | 64 cores | 256GB | 8x RTX A5000 (24GB each) | Foundation Models |
| **node2** | CPU | 64 cores | 256GB | - | fMRIPrep, Baselines |
| **node4** | CPU | 64 cores | 256GB | - | fMRIPrep, Baselines |

### 스토리지
- `/storage/connectome/`: 데이터셋 저장소 (공유)
- `/scratch/connectome/`: 코드, 환경, 임시 파일 (공유)
- `/home/connectome/`: 사용자 홈 (node1만 접근 가능)

### 네트워크
- SLURM 스케줄러 사용
- node2/node4는 `/home` 경로 접근 불가

---

## 파일 설명

| 파일 | 역할 | 형식 |
|------|------|------|
| `settings.cache` | 실제 사용되는 설정 (bash용) | Shell sourceable |
| `settings.yaml` | 설정 원본 (Python용) | YAML |
| `suggestions.yaml` | Batch 최적화 제안 | YAML |

### settings.cache 형식
```bash
# 모델 기본값
DEFAULT__swift__BATCH_SIZE=2
DEFAULT__swift__GPU=true

# 실험별 설정 (model__dataset__task)
BATCH_SIZE__swift__lepetitprince__sex=4
TIME_LIMIT__swift__lepetitprince__sex=00:30:00
GPU_MEMORY__swift__lepetitprince__sex=10.2
```

---

## 다른 서버에서 사용하기

**이 설정은 위 랩서버 환경에 최적화되어 있습니다.**

다른 서버에서 사용 시:

### 1. 새 환경 프로파일 생성
```bash
# 기존 설정 백업
cp configs/optimal/settings.cache configs/optimal/settings.cache.transconnectome

# 새 설정 파일 초기화
cp configs/optimal/settings.cache.template configs/optimal/settings.cache
```

### 2. 서버 스펙 확인
```bash
# GPU 메모리 확인
nvidia-smi --query-gpu=name,memory.total --format=csv

# CPU/RAM 확인
lscpu | grep "CPU(s)"
free -h
```

### 3. 1-epoch 테스트 실행
```bash
# 작은 데이터셋으로 시작
./scripts/submit_benchmark.sh --model swift --dataset lepetitprince --tasks "sex" --test-time

# GPU 메모리 확인 후 batch_size 조정
```

### 4. 설정 자동 업데이트
Job 완료 시 `settings.cache`가 자동으로 업데이트됩니다.
GPU 여유가 있으면 `suggestions.yaml`에 batch 증가 제안이 추가됩니다.

---

## Batch Size 가이드라인

| GPU Memory | 권장 Batch Size |
|------------|----------------|
| 8GB (RTX 2080) | 1-2 |
| 12GB (RTX 3080) | 2-4 |
| 24GB (RTX A5000/3090) | 4-8 |
| 40GB (A100) | 8-16 |
| 80GB (A100 80GB) | 16-32 |

**주의**: 실제 최적값은 모델과 데이터셋에 따라 다릅니다. 1-epoch 테스트로 확인하세요.

---

## 환경 변경 시 체크리스트

- [ ] GPU 메모리 확인 → `GPU_MEMORY_GB` 상수 수정 (optimal_settings.py)
- [ ] Python 환경 경로 확인 → `DEFAULT__*__PYTHON` 수정
- [ ] Node 이름 확인 → `DEFAULT__*__NODE` 수정
- [ ] 1-epoch 테스트 실행 → 실제 메모리/시간 측정
- [ ] settings.cache 업데이트 확인
