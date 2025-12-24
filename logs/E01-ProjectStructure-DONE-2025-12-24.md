# E01. 프로젝트 기본 구조 생성

> Status: ✅ DONE
> 완료일: 2025-12-24
> 소요시간: ~15분

---

## Done 기준

- [x] `pip install -e .` 성공

---

## 산출물

```
beacon/
├── __init__.py
├── cli.py
├── core/__init__.py
├── core/config.py
├── core/registry.py
├── datasets/__init__.py
├── datasets/base.py
├── tasks/__init__.py
├── tasks/base.py
├── models/__init__.py
├── models/base.py
├── evaluation/__init__.py
├── evaluation/metrics.py
└── evaluation/results.py

configs/
├── datasets/narratives.yaml
└── benchmarks/BM-SEX.yaml

tests/
├── __init__.py
└── test_imports.py

pyproject.toml
README.md
```

---

## 검증

```bash
$ beacon --version
beacon 0.1.0

$ beacon run --benchmark BM-SEX --model ridge --dataset narratives
[BEACON] Running benchmark: BM-SEX
  Model: ridge
  Dataset: narratives
[INFO] This is Alpha milestone - E01 complete!
```

---

## 비고

- E02, E04, E06도 함께 완료됨 (base 클래스들)
- evaluation/metrics.py에 sparsity-aware metrics 포함 (non_zero_mse, peak_f1)
