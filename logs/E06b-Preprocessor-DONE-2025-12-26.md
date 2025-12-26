# E06b. Preprocessor 인터페이스 정의

> Status: ✅ DONE
> 완료일: 2025-12-26
> 소요시간: ~20분

---

## Done 기준

- [x] CLI `--smoothing` 옵션 동작
- [x] Task에서 preprocessor 적용 가능

---

## 산출물

```
beacon/preprocessing/
├── __init__.py
├── base.py          # BasePreprocessor, IdentityPreprocessor
└── spatial.py       # SpatialSmoother (Gaussian FWHM)
```

---

## 검증

```bash
$ beacon run --task sex --model pca_ridge --dataset lepetitprince \
    --data-dir /storage/connectome/kimbo/ds003643 \
    --language EN --smoothing 6.0

[2/5] Creating preprocessor: smooth_6.0mm
[3/5] Creating task: sex
  Preprocessor: smooth_6.0mm
...
balanced_accuracy: 0.6659 +/- 0.0718
```

---

## 결과 비교

| Smoothing | balanced_acc | 비고 |
|-----------|-------------|------|
| None | 0.8651 | 기본값 |
| 6mm FWHM | 0.6659 | 성능 하락 |

→ Ridge + high-dim에서는 smoothing 불필요 (regularization 충분)

---

## 코드 사용법

```python
from beacon.preprocessing import SpatialSmoother
from beacon.tasks import ScalarTask

smoother = SpatialSmoother(fwhm=6.0)
task = ScalarTask(dataset=ds, target='sex', preprocessor=smoother)
```

---

## 추후 확장 (Beta)

| Preprocessor | Target Model | Status |
|--------------|--------------|--------|
| ROIExtractor | Brain-JEPA | ⬜ |
| VoxelNormalizer | SwiFT-IO | ⬜ |
| PatchExtractor | NeuroMamba | ⬜ |
