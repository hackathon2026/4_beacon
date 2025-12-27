# E20. SwiFT 모델 테스트 (Sex, Age, Timeseries)

> Status: ✅ COMPLETED
> 작성일: 2025-12-27
> 완료일: 2025-12-27
> 목적: SwiFT 모델로 LePetitPrince 데이터셋에서 Sex/Age/Timeseries 3가지 태스크 테스트

---

## 1. 목표

Brain-JEPA처럼 SwiFT도 세 가지 태스크에서 테스트:
1. **Sex Classification** (binary)
2. **Age Regression** (continuous)
3. **Timeseries Prediction** (prosody f0)

---

## 2. SwiFT 구현 현황 분석

### 2.1 파일 위치

```
beacon/models/foundation/swift.py
```

### 2.2 주요 특징

| 항목 | 값 |
|------|-----|
| input_type | "voxel" |
| Input shape | (N, 1, 96, 96, 96, T) |
| Preprocessor | VoxelResampler |
| task_type 지원 | classification, regression, timeseries |
| Seq2Seq Wrapper | cross_attention (기본), interpolation |

### 2.3 Model Config (swin4d_small)

```python
SWIFT_CONFIG = {
    "swin4d_small": {
        "embed_dim": 24,
        "depths": [2, 2, 6, 2],
        "num_heads": [3, 6, 12, 24],
        "c_multiplier": 2,
        "patch_size": (4, 4, 4, 1),
        "window_size": (4, 4, 4, 4),
    }
}
```

---

## 3. 테스트 스크립트 작성

### 3.1 Python 스크립트

**파일**: `scripts/test_swift_task.py`

```bash
# 사용법
python scripts/test_swift_task.py --task sex
python scripts/test_swift_task.py --task age
python scripts/test_swift_task.py --task timeseries
```

**설정값:**
```python
DATA_DIR = "/storage/connectome/kimbo/ds003643"
N_SUBJECTS = 10
N_EPOCHS = 10
SEQUENCE_LENGTH = 20
BATCH_SIZE = 2
```

### 3.2 SLURM 스크립트

```
scripts/slurm_swift_sex.sh        # Sex classification
scripts/slurm_swift_age.sh        # Age regression
scripts/slurm_swift_timeseries.sh # Timeseries (prosody f0)
```

**SLURM 설정:**
```bash
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00
```

---

## 4. 발생한 에러와 해결

### 4.1 에러 1: Target size mismatch (batch_size=1)

**에러 메시지:**
```
ValueError: Target size (torch.Size([1])) must be the same as input size (torch.Size([]))
```

**원인:**
- `batch_size=1`일 때 `outputs.squeeze()`가 모든 차원을 제거하여 scalar가 됨
- Train: 7 샘플, batch_size=2 → 마지막 배치가 1개

**해결 1: DataLoader에 drop_last=True 추가**

```python
# beacon/models/foundation/swift.py line 543
loader = DataLoader(
    dataset,
    batch_size=self.batch_size,
    shuffle=True,
    num_workers=0,
    drop_last=True,  # Avoid batch_size=1 issues
)
```

**해결 2: predict()에서 squeeze() → view(-1)**

```python
# 수정 전
probs = torch.sigmoid(outputs.squeeze())
preds = outputs.squeeze()

# 수정 후
probs = torch.sigmoid(outputs.view(-1))
preds = outputs.view(-1)
```

> `view(-1)`는 batch_size=1일 때도 1D 텐서를 보장

### 4.2 에러 2: Concatenation dimension mismatch

**에러 메시지:**
```
ValueError: all the input arrays must have same number of dimensions
```

**원인:**
- predict()에서 batch마다 다른 shape의 array가 생성됨
- batch_size=2 → shape (2,), batch_size=1 → shape () (scalar)

**해결:**
- 위의 `view(-1)` 수정으로 함께 해결됨

### 4.3 Timeseries에서 Synthetic 데이터 사용 문제

**문제:**
- 처음에 랜덤 데이터(`np.random.randn`)를 사용함
- 실제 prosody annotation을 사용해야 함

**해결:**
- `TimeseriesTask`의 `_load_annotation()`, `_align_to_trs()` 활용
- 실제 f0 (pitch) 데이터 로드

```python
def load_prosody_targets(dataset, n_trs):
    from beacon.tasks import TimeseriesTask

    task = TimeseriesTask(dataset, target='f0', hrf_method='shift')
    annotation = task._load_annotation()

    y_list = []
    for i in range(N_SUBJECTS):
        _, meta = dataset[i]
        section = meta.get('section', 1)
        aligned = task._align_to_trs(annotation, section, n_trs, tr=2.0)
        y_list.append(aligned)

    return np.stack(y_list)[:, :, np.newaxis]  # (N, T, 1)
```

---

## 5. 테스트 결과

### 5.1 실행 환경

| 항목 | 값 |
|------|-----|
| Node | node1 |
| GPU | NVIDIA RTX A5000 (24GB) |
| Conda 환경 | swiftio |
| Python 경로 | `/home/connectome/kimbo/.conda/envs/swiftio/bin/python` |

### 5.2 결과 요약

| Task | Job ID | Metric | Result | Time |
|------|--------|--------|--------|------|
| Sex | 69018 | bal_acc | 0.50 | 16.8s |
| Age | 69019 | MAE / R2 | 2.61 / -30.5 | 23.7s |
| Timeseries | 69024 | corr | -0.19 | 16.5s |

### 5.3 상세 결과

**Sex Classification (Job 69018):**
```
Train: 7, Test: 3
Predictions: [1 1 1]
Ground truth: [0 0 1]
Accuracy: 0.3333
Balanced Accuracy: 0.5000
```

**Age Regression (Job 69019):**
```
Train: 7, Test: 3
Predictions: [24.27, 24.27, 24.27]
Ground truth: [21.0, 22.0, 22.0]
MSE: 7.0107
MAE: 2.6059
R2: -30.5481
```

**Timeseries - Prosody f0 (Job 69024):**
```
Prosody targets: (10, 20, 1), range: [161.29, 234.31] Hz
Train: 7, Test: 3
MSE: 33443.0898
Correlation: -0.1854
```

### 5.4 결과 해석

- **모든 결과가 random 수준**: 정상 (10 subjects, 10 epochs, random init)
- **파이프라인 정상 작동 확인**: 핵심 목표 달성
- **실제 prosody (f0) 데이터 사용**: synthetic → real data

---

## 6. 생성된 파일들

```
scripts/
├── test_swift_task.py          # Main test script (--task sex/age/timeseries)
├── slurm_swift_sex.sh          # SLURM job for sex classification
├── slurm_swift_age.sh          # SLURM job for age regression
└── slurm_swift_timeseries.sh   # SLURM job for timeseries (prosody)

logs/
├── slurm_69018_swift_sex.out   # Sex job output
├── slurm_69019_swift_age.out   # Age job output
└── slurm_69024_swift_ts.out    # Timeseries job output
```

---

## 7. 코드 변경 요약

### 7.1 beacon/models/foundation/swift.py

| Line | 변경 내용 |
|------|----------|
| 548 | DataLoader에 `drop_last=True` 추가 |
| 666 | `outputs.squeeze()` → `outputs.view(-1)` |
| 671 | `outputs.squeeze()` → `outputs.view(-1)` |
| 706 | `outputs.squeeze()` → `outputs.view(-1)` (predict_proba) |

### 7.2 scripts/test_swift_task.py

- `load_voxel_data()`: dataset도 함께 반환
- `load_prosody_targets()`: 실제 f0 annotation 로드
- `test_timeseries()`: TimeseriesTask 활용

---

## 8. 다음 단계

1. **Full 실험**: N_SUBJECTS=49, N_EPOCHS=100
2. **NeuroMamba 테스트**: 같은 방식으로 3개 태스크 테스트
3. **Brain-JEPA와 비교**: 동일 조건에서 성능 비교 테이블
4. **Pretrained checkpoint**: 실제 학습된 가중치로 테스트

---

## 9. 참고: Conda 환경별 모델

| Model | Conda 환경 | Python 경로 |
|-------|-----------|-------------|
| SwiFT | swiftio | `/home/connectome/kimbo/.conda/envs/swiftio/bin/python` |
| NeuroMamba | swiftio | 동일 |
| Brain-JEPA | brainjepa | `/home/connectome/kimbo/.conda/envs/brainjepa/bin/python` |
| Baselines | beacon | `/home/connectome/kimbo/.conda/envs/beacon/bin/python` |
