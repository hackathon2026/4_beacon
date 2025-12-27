# E16. Foundation Model Wrappers - Brain-JEPA & SwiFT 구현 완료

> Status: ✅ DONE (Phase 1: Brain-JEPA, Phase 2: SwiFT)
> 작성일: 2025-12-26
> 완료일: 2025-12-26
> 목적: Brain-JEPA, SwiFT 입력 형태 비교 및 통합 Wrapper 설계

---

## 0. 구현 완료

### Phase 1: Brain-JEPA (완료)

**산출물:**
```
beacon/
├── models/
│   ├── base.py              # input_type 속성 추가
│   └── foundation/
│       ├── __init__.py
│       └── brain_jepa.py    # BrainJEPAModel wrapper
└── preprocessing/
    ├── __init__.py          # ROIExtractor export
    └── roi.py               # ROIExtractor (Schaefer400 + Tian50)
```

### Phase 2: SwiFT (완료)

**산출물:**
```
beacon/
├── models/
│   └── foundation/
│       ├── __init__.py      # SwiFTModel 추가
│       └── swift.py         # SwiFTModel wrapper
└── preprocessing/
    ├── __init__.py          # VoxelResampler export
    └── voxel.py             # VoxelResampler (96x96x96 resampling)
scripts/
└── test_swift_e2e.py        # SwiFT E2E 테스트
```

**E2E 테스트 결과 (SwiFT):**
```bash
$ python scripts/test_swift_e2e.py

=== Testing VoxelResampler ===
Dataset: 49 subjects
fMRI shape: (282, 73, 90, 74)
Resampled voxel shape: (1, 96, 96, 96, 74)
✓ VoxelResampler test passed

=== Testing SwiFT Sex Classification ===
Train: 4, Test: 2
Loaded SwiFT SwinTransformer4D successfully
Balanced Accuracy: 0.5000
✓ SwiFT Sex Classification test passed
```

**SwiFT 사용법:**
```python
from beacon.datasets import LePetitPrinceDataset
from beacon.preprocessing import VoxelResampler
from beacon.models import SwiFTModel

# 1. Dataset
ds = LePetitPrinceDataset(data_dir='/storage/...', language='EN')

# 2. Voxel Resampling
resampler = VoxelResampler(target_shape=(96, 96, 96))
X = resampler.transform(fmri_data, affine=affine)  # (1, 96, 96, 96, T)

# 3. SwiFT Model (Sex Classification)
model = SwiFTModel(
    task_type="classification",
    num_classes=2,
    img_size=(96, 96, 96, 20),
    sequence_length=20,
)
model.fit(X_train, y_train)
predictions = model.predict(X_test)
```

### Brain-JEPA vs SwiFT 비교

| 항목 | Brain-JEPA | SwiFT |
|------|------------|-------|
| **입력 형태** | `(B, 1, 450, T)` | `(B, 1, 96, 96, 96, T)` |
| **입력 유형** | ROI 시계열 | 4D Voxel |
| **전처리** | `ROIExtractor` | `VoxelResampler` |
| **메모리** | 작음 | 큼 |
| **Wrapper** | `BrainJEPAModel` | `SwiFTModel` |

### E2E 테스트 결과

```bash
$ python scripts/test_brain_jepa_e2e.py

=== Testing ROIExtractor ===
Dataset: 49 subjects
ROI timeseries shape: (1, 434, 74)  # 일부 ROI 제거됨 (resampling)
✓ ROIExtractor test passed

=== Testing Brain-JEPA Sex Classification ===
Train: 7, Test: 3
Balanced Accuracy: 0.5000
✓ Brain-JEPA Sex Classification test passed
```

### 사용법

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.preprocessing import ROIExtractor
from beacon.models import BrainJEPAModel

# 1. Dataset
ds = LePetitPrinceDataset(data_dir='/storage/...', language='EN')

# 2. ROI Extraction
extractor = ROIExtractor(n_cortical_rois=400, n_subcortical_rois=50)
X = extractor.transform(fmri_data, affine=affine)  # (1, 450, T)

# 3. Brain-JEPA Model (Sex Classification)
model = BrainJEPAModel(
    task_type="classification",
    num_classes=2,
    n_rois=434,
    crop_size=(434, 74),
)
model.fit(X_train, y_train)
predictions = model.predict(X_test)

# 4. Age Regression
model = BrainJEPAModel(
    task_type="regression",
    n_rois=434,
    crop_size=(434, 74),
)
```

### 주의사항

1. **flash_attn 미설치 시**: Fallback SimpleViT encoder 사용
2. **ROI 수**: 실제 434개 (일부 ROI가 resampling 후 제거됨)
3. **Atlas 자동 다운로드**: Schaefer400 (nilearn), Tian50 (GitHub)

### ⚠️ ROI Resampling 이슈

LePetitPrince fMRI 데이터의 해상도(73×90×74)와 atlas 해상도가 다르기 때문에,
nilearn이 resampling하면서 일부 작은 ROI들이 사라졌습니다.

| Atlas | 원래 ROI 수 | resampling 후 |
|-------|------------|---------------|
| Schaefer400 | 400 | 384 (16개 제거) |
| Tian50 | 50 | 50 (유지) |
| **합계** | **450** | **434** |

**Brain-JEPA 입력 비교**

| 항목 | 원본 Brain-JEPA | BEACON 구현 |
|------|----------------|-------------|
| 형태 | `(B, 1, 450, 490)` | `(B, 1, 434, 74)` |
| ROI 수 | 450 | 434 (resampling 영향) |
| 시간 | 490 TRs | 74 TRs (LePetitPrince 1 run) |

**해결 방안 (TODO)**:
- 실제 pretrained checkpoint를 사용하려면 정확히 450 ROI가 필요
- Atlas를 fMRI 해상도에 맞게 더 정교하게 처리해야 함
- 또는 누락된 ROI를 0으로 패딩하는 방식 고려

---

## 1. 핵심 요약

| 항목 | Brain-JEPA | SwiFT |
|------|------------|-------|
| **입력 형태** | `(B, 1, 450, T)` | `(B, 1, D, H, W, T)` |
| **입력 유형** | **ROI 시계열** | **4D Voxel** |
| **공간 정보** | 450개 ROI로 압축 | Voxel-level 유지 |
| **전처리** | Parcellation 필요 | 패딩/리샘플링 |
| **메모리** | 작음 | 큼 |

---

## 2. Brain-JEPA 입력 상세

### 2.1 입력 형태

```python
input_shape = (B, 1, 450, T)
#              │  │   │   └── 시간 포인트 (490 또는 160)
#              │  │   └────── ROI 수 (Schaefer400 + Tian50)
#              │  └────────── 채널 (항상 1)
#              └───────────── 배치 크기

# 예시: (16, 1, 450, 160)
#       = 16 subjects × 450 ROIs × 160 TRs
```

### 2.2 ROI Parcellation

| Parcellation | ROI 수 | 영역 |
|--------------|--------|------|
| Schaefer 17 networks | 400 | Cortical |
| Tian Subcortex S3 | 50 | Subcortical |
| **합계** | **450** | |

### 2.3 정규화

```python
# Robust Scaling (IQR 기반)
ts_normalized = (ts - median) / iqr  # ROI별로 적용
```

### 2.4 Patch Embedding

```python
# Conv2d로 시간 축 패치화
Conv2d(in_chans=1, embed_dim=768, kernel_size=(1, 16), stride=(1, 16))

# 예: (B, 1, 450, 480) → (B, 768, 450, 30) → (B, 13500, 768)
#     시간: 480 → 30개 패치 (16배 압축)
```

### 2.5 관련 코드

- 데이터셋: `/scratch/connectome/kimbo/Brain-JEPA/src/datasets/ukbiobank_scale.py`
- 모델: `/scratch/connectome/kimbo/Brain-JEPA/src/models/vision_transformer.py`
- Downstream: `/scratch/connectome/kimbo/Brain-JEPA/downstream_tasks/models_vit.py`

---

## 3. SwiFT 입력 상세

### 3.1 입력 형태

```python
input_shape = (B, 1, D, H, W, T)
#              │  │  │  │  │  └── 시간 (sequence length)
#              │  │  │  │  └───── Width
#              │  │  │  └──────── Height
#              │  │  └─────────── Depth
#              │  └────────────── 채널 (1)
#              └───────────────── 배치

# 예시: (16, 1, 96, 96, 96, 20)
#       = 16 subjects × 96³ voxels × 20 TRs
```

### 3.2 전처리

```python
# 1. 시퀀스 로딩 (frame별 .pt 파일)
y = load_sequence(subject_path, start_frame, sample_duration)

# 2. Permute + Padding
y = y.permute(0, 4, 1, 2, 3)  # (B, T, D, H, W) → (B, C, D, H, W, T)
y = F.pad(y, (7, 8, 0, 1, 7, 8), value=background_value)

# 3. 최종 형태
y = y.permute(0, 2, 3, 4, 1)  # (B, 1, 96, 96, 96, T)
```

### 3.3 관련 코드

- 데이터셋: `/scratch/connectome/kimbo/SwiFT/project/module/utils/data_preprocess_and_load/datasets.py`
- SwiFT-IO: `/scratch/connectome/kimbo/SwiFT-IO-4-v9/SwiFT-IO/src/module/utils/datasets.py`
- 모델: `/scratch/connectome/kimbo/SwiFT/project/module/models/swin_transformer.py`

---

## 4. 데이터 흐름 비교

```
┌─────────────────────────────────────────────────────────────┐
│                    원본 fMRI 데이터                          │
│                  (T, X, Y, Z) voxels                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
          ┌────────────┴────────────┐
          │                         │
          ▼                         ▼
┌──────────────────┐      ┌──────────────────┐
│   Brain-JEPA     │      │      SwiFT       │
├──────────────────┤      ├──────────────────┤
│                  │      │                  │
│  1. ROI 추출     │      │  1. 리샘플링     │
│     (atlas)      │      │     (96³)        │
│         ↓        │      │         ↓        │
│  2. (1,450,T)    │      │  2. 패딩         │
│     형태로 변환   │      │         ↓        │
│         ↓        │      │  3. (1,D,H,W,T)  │
│  3. Robust       │      │     형태로 변환   │
│     Scaling      │      │         ↓        │
│                  │      │  4. Voxel 정규화 │
└──────────────────┘      └──────────────────┘
          │                         │
          ▼                         ▼
    (B, 1, 450, T)          (B, 1, 96, 96, 96, T)
```

---

## 5. 통합 Wrapper 설계

### 5.1 핵심 원칙

**전처리(Preprocessor)와 모델(Wrapper)을 분리**

```python
# 전처리는 별도 모듈로
class ROIExtractor(BasePreprocessor):      # Brain-JEPA용
    def transform(self, fmri): ...

class VoxelResampler(BasePreprocessor):    # SwiFT용
    def transform(self, fmri): ...

# Wrapper는 전처리된 데이터만 받음
class BrainJEPAModel(BaseModel):
    """ROI 데이터 (1, 450, T)를 받음"""
    input_type = "roi"
    ...

class SwiFTModel(BaseModel):
    """Voxel 데이터 (1, D, H, W, T)를 받음"""
    input_type = "voxel"
    ...
```

### 5.2 BaseModel 확장 (제안)

```python
# beacon/models/base.py
class BaseModel(ABC):
    # 모델이 기대하는 입력 형태
    input_type: str = "voxel"  # "voxel", "roi", "flat"

    @abstractmethod
    def fit(self, X, y): ...

    @abstractmethod
    def predict(self, X): ...
```

### 5.3 Pipeline 흐름

```python
# 사용 예시
dataset = LePetitPrinceDataset(...)
model = BrainJEPAModel(checkpoint_path="...")

# 모델의 input_type에 따라 자동 전처리기 선택
if model.input_type == "roi":
    preprocessor = ROIExtractor(parcellation="schaefer400_tian50")
elif model.input_type == "voxel":
    preprocessor = VoxelResampler(target_shape=(96, 96, 96))

task = ScalarTask(dataset=dataset, preprocessor=preprocessor)
X, y = task.prepare_data()
model.fit(X, y)
```

---

## 6. 구현 순서 (권장)

### Phase 1: Brain-JEPA (우선)

```
1. BaseModel에 input_type 속성 추가
2. ROIExtractor 구현
   - Schaefer400 + Tian50 parcellation
   - nilearn 사용
3. BrainJEPAModel Wrapper 구현
   - Pretrained encoder 로드
   - Scalar head (classification/regression)
4. E2E 테스트
   - LePetitPrince → ROI → Brain-JEPA → Sex 예측
```

### Phase 2: SwiFT (나중에)

```
5. VoxelResampler 구현
   - MNI space 리샘플링
   - 96³ 해상도
6. SwiFTModel Wrapper 구현
7. E2E 테스트
```

---

## 7. ROIExtractor 구현 계획

### 7.1 필요 라이브러리

```python
# nilearn으로 parcellation 적용
from nilearn import datasets, image
from nilearn.maskers import NiftiLabelsMasker
```

### 7.2 구현 스케치

```python
class ROIExtractor(BasePreprocessor):
    """Voxel → ROI 변환 전처리기 (Brain-JEPA용)"""

    def __init__(
        self,
        parcellation: str = "schaefer400_tian50",
        method: str = "mean",
    ):
        self.parcellation = parcellation
        self.method = method
        self._load_atlas()

    def _load_atlas(self):
        """Schaefer400 + Tian50 atlas 로드"""
        # Schaefer 400 (7 networks)
        schaefer = datasets.fetch_atlas_schaefer_2018(
            n_rois=400, yeo_networks=7
        )
        # Tian subcortical (Scale III = 50 ROIs)
        # 별도 다운로드 필요
        ...

    def transform(self, fmri_data: np.ndarray) -> np.ndarray:
        """
        Args:
            fmri_data: (T, X, Y, Z) voxel-level fMRI

        Returns:
            (1, 450, T) ROI-level fMRI
        """
        # 1. NiftiLabelsMasker로 ROI 평균 추출
        # 2. (T, 450) → (1, 450, T) 형태 변환
        # 3. Robust Scaling 적용
        pass
```

### 7.3 Tian Subcortical Atlas

- 논문: Tian et al. (2020) Nature Neuroscience
- 다운로드: https://github.com/yetianmed/subcortex
- Scale III (S3) = 50 ROIs

---

## 8. Brain-JEPA Wrapper 구현 계획

### 8.1 구현 스케치

```python
@Registry.register_model("brain_jepa")
class BrainJEPAModel(BaseModel):
    """Brain-JEPA wrapper for BEACON."""

    input_type = "roi"  # ROI 입력 기대

    def __init__(
        self,
        checkpoint_path: str,
        task_type: str = "classification",
        num_classes: int = 2,
        freeze_encoder: bool = True,
    ):
        self.task_type = task_type
        self.freeze_encoder = freeze_encoder

        # 1. Pretrained encoder 로드
        self.encoder = self._load_encoder(checkpoint_path)

        # 2. 새 head 붙이기
        embed_dim = 768  # vit_base
        self.head = nn.Linear(embed_dim, num_classes)

    def _load_encoder(self, path):
        """Brain-JEPA pretrained encoder 로드"""
        from src.models.vision_transformer import VisionTransformer
        # ... checkpoint 로드 로직
        pass

    def fit(self, X, y):
        """
        X: (N, 1, 450, T) ROI fMRI
        y: (N,) labels
        """
        # Linear probe 또는 fine-tuning
        pass

    def predict(self, X):
        """
        X: (N, 1, 450, T)
        Returns: (N,) predictions
        """
        with torch.no_grad():
            features = self.encoder(X)  # (N, num_patches, 768)
            pooled = features.mean(dim=1)  # (N, 768) global average pooling
            logits = self.head(pooled)
        return logits.argmax(dim=1) if self.task_type == "classification" else logits
```

---

## 9. 다음 단계

### 완료된 작업
- [x] Phase 1: Brain-JEPA Wrapper 구현
- [x] Phase 2: SwiFT Wrapper 구현

### 남은 작업
- [ ] Pretrained checkpoint 로딩 테스트 (실제 학습된 모델 필요)
- [ ] NeuroMamba Wrapper 구현 (Phase 3)
- [ ] 전체 벤치마크 실행 및 성능 비교
- [ ] **.pt 파일 캐싱** - 학습 속도 최적화를 위해 전처리된 .pt 파일 저장/로드 지원

### 완료된 추가 작업 (2025-12-26)
- [x] **VoxelResampler 정규화 개선** - SwiFT v2 원본과 동일하게:
  - [x] brain mask 적용 (`_get_brain_mask()`)
  - [x] `swift_znorm`: brain voxels만으로 mean/std 계산
  - [x] `background_mode="minback"`: background를 min(z-value)로 채움
  - [x] `swift_minmax`: minmax 스케일링 옵션 추가

**VoxelResampler 사용법 (SwiFT 호환):**
```python
resampler = VoxelResampler(
    normalization_method="swift_znorm",  # SwiFT default
    background_mode="minback",
)
```

### 테스트 명령어
```bash
# Brain-JEPA E2E 테스트
PYTHONPATH=~/.local/lib/python3.7/site-packages:$PYTHONPATH python scripts/test_brain_jepa_e2e.py

# SwiFT E2E 테스트
PYTHONPATH=~/.local/lib/python3.7/site-packages:$PYTHONPATH python scripts/test_swift_e2e.py
```

---

## Troubleshooting (2025-12-27)

### 1. cuDNN Initialization Error

**에러 메시지:**
```
RuntimeError: cuDNN error: CUDNN_STATUS_NOT_INITIALIZED
```

**발생 위치:** `Conv2d` 연산 (Brain-JEPA의 `patch_embed` 레이어)

**원인:**
- cuDNN은 **lazy initialization** 방식 사용
- 첫 번째 cuDNN 연산(Conv2d 등) 호출 시 초기화 시도
- 멀티 GPU 서버에서 여러 프로세스가 동시에 GPU 접근 시 초기화 충돌 발생 가능

**해결책 (적용됨):**
```python
# beacon/models/foundation/brain_jepa.py
torch.backends.cudnn.enabled = False  # cuDNN 비활성화
```

**영향:**
| 항목 | cuDNN ON | cuDNN OFF |
|------|----------|-----------|
| Conv2d 속도 | 빠름 | 10-30% 느림 |
| 안정성 | 환경 의존적 | 안정적 |
| 정확도 | 동일 | 동일 |

**참고:** Brain-JEPA는 Transformer 기반이라 Conv2d는 `patch_embed` 하나뿐. 성능 영향 미미.

### 2. cuBLAS Initialization Error

**에러 메시지:**
```
RuntimeError: CUDA error: CUBLAS_STATUS_NOT_INITIALIZED when calling `cublasCreate(handle)`
```

**원인:** cuBLAS도 lazy initialization. 멀티 GPU 환경에서 첫 matmul 호출 시 초기화 실패 가능.

**해결책:** matmul 워밍업 추가
```python
torch.cuda.set_device(self.device)
a = torch.randn(2, 2, device=self.device)
b = torch.randn(2, 2, device=self.device)
_ = torch.matmul(a, b)  # Force cuBLAS init
```

### 3. FlashAttention fp16 Error

**에러 메시지:**
```
RuntimeError: FlashAttention only support fp16 and bf16 data type
```

**해결책:** Automatic Mixed Precision (AMP) 적용
```python
with torch.cuda.amp.autocast():
    outputs = model(batch_X)
```

### 3. SwiFT CUDA Out of Memory

**에러:** 96×96×96×T 볼륨 데이터는 메모리 집약적

**해결책:**
- `batch_size=1` 또는 `batch_size=2` 사용
- Gradient checkpointing 고려 (미구현)

---

#beacon #e16 #foundation-models #brain-jepa #swift #research #2025-12-26
