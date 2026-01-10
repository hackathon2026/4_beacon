# External Model Dependencies Management

> **Version**: 1.0
> **Last Updated**: 2026-01-09
> **Author**: BEACON Benchmark Team

이 문서는 BEACON Benchmark에서 외부 Brain Foundation Model (BFM) 의존성을 관리하는 전략을 정의한다.

---

## 1. 문제 정의

### 1.1 현재 상황

BEACON Benchmark는 다음 외부 Brain Foundation Model들을 평가한다:

| Model | Source Path | Original Repo |
|-------|-------------|---------------|
| SwiFT | `/scratch/connectome/kimbo/SwiFT/project` | [Transconnectome/SwiFT](https://github.com/Transconnectome/SwiFT) |
| NeuroMamba | `/scratch/connectome/kimbo/SwiFT_v2/project` | TBD |
| Brain-JEPA | `/scratch/connectome/kimbo/Brain-JEPA` | TBD |

현재 wrapper 코드 (`beacon/models/foundation/*.py`)가 이 경로들에서 직접 import한다:

```python
# beacon/models/foundation/swift.py
sys.path.insert(0, "/scratch/connectome/kimbo/SwiFT/project")
from module.models.swin4d_transformer_ver7 import SwinTransformer4D
```

### 1.2 왜 문제인가?

**재현성 위기 (Reproducibility Crisis)**

| 시나리오 | 결과 |
|----------|------|
| 모델 저자가 버그 수정으로 성능 향상 | 같은 코드, 다른 결과 |
| 모델 저자가 API 변경 | BEACON wrapper 깨짐 |
| 논문에서 "SwiFT로 85% accuracy" 주장 | 어떤 버전인지 증명 불가 |
| 다른 연구자가 재현 시도 | "works on my machine" 문제 |
| 6개월 후 벤치마크 재실행 | 동일 결과 보장 불가 |

**공정성 문제 (Fairness)**

- Model A는 v1.0으로 평가, Model B는 v2.0으로 평가 → 불공정 비교
- 최적화된 최신 버전 vs 초기 버전의 차이가 모델 자체 성능 차이로 오인

**법적/윤리적 문제**

- 라이선스 미확인 상태로 벤치마크에 포함
- 원 저자 크레딧 누락

---

## 2. 리스크 분석

### 2.1 기술적 리스크

| 리스크 | 발생 확률 | 영향도 | 완화 방안 |
|--------|-----------|--------|-----------|
| **Breaking API changes** | 높음 | 치명적 | 버전 고정 + 호환성 테스트 |
| **Silent behavior changes** | 중간 | 높음 | 회귀 테스트 + 버전 기록 |
| **Dependency conflicts** | 중간 | 중간 | 환경 격리 (conda/docker) |
| **Pretrained weights 변경** | 낮음 | 높음 | Checkpoint hash 기록 |

### 2.2 운영 리스크

| 리스크 | 발생 확률 | 영향도 | 완화 방안 |
|--------|-----------|--------|-----------|
| **원본 repo 삭제/비공개** | 낮음 | 치명적 | Fork 유지 |
| **유지보수 부담** | 높음 | 중간 | 자동화 + 명확한 정책 |
| **Upstream sync 어려움** | 중간 | 낮음 | 정기적 sync 일정 |

### 2.3 법적 리스크

| 모델 | 라이선스 | 상태 | 조치 필요 |
|------|----------|------|----------|
| SwiFT | Apache 2.0 | ✅ 확인됨 | 없음 |
| NeuroMamba | TBD | ⚠️ 미확인 | 확인 필요 |
| Brain-JEPA | TBD | ⚠️ 미확인 | 확인 필요 |

---

## 3. 버전 관리 전략 비교

### Option A: 결과 파일에 버전 기록 (Passive Tracking)

```yaml
# results/swift_lepetitprince_sex_20260109.yaml
model_source:
  name: swift
  path: /scratch/connectome/kimbo/SwiFT/project
  git_commit: a1b2c3d4e5f6
  git_dirty: false
  checkpoint: /path/to/pretrained.ckpt
  checkpoint_md5: abc123...
```

| 장점 | 단점 |
|------|------|
| 구현 간단 (1일) | 소극적 추적 (사후 기록만) |
| 기존 워크플로우 변경 없음 | 재현은 수동으로 해야 함 |
| 즉시 적용 가능 | 버전 고정 강제 불가 |

**적합한 상황**: 초기 단계, 빠른 실험 반복

---

### Option B: VERSION.yaml 중앙 관리

```yaml
# configs/model_versions.yaml
models:
  swift:
    source_path: /scratch/connectome/kimbo/SwiFT/project
    git_repo: https://github.com/Transconnectome/SwiFT
    pinned_commit: a1b2c3d4e5f6
    pinned_date: 2026-01-05
    checkpoint:
      path: /path/to/pretrained.ckpt
      md5: abc123...
      source_url: https://...  # 다운로드 가능한 경우
    license: Apache-2.0
    tested_python: "3.10"
    tested_torch: "2.3.0"
```

| 장점 | 단점 |
|------|------|
| 중앙 집중 관리 | 수동 업데이트 필요 |
| 버전 정책 명시적 | 실제 버전과 불일치 가능 |
| 런타임 검증 가능 | |

**적합한 상황**: 공식 벤치마크, 논문 제출

---

### Option C: Git Submodule

```
beacon-benchmark/
├── .gitmodules
└── external/
    ├── SwiFT/          # git submodule @ pinned commit
    ├── NeuroMamba/     # git submodule @ pinned commit
    └── Brain-JEPA/     # git submodule @ pinned commit
```

```ini
# .gitmodules
[submodule "external/SwiFT"]
    path = external/SwiFT
    url = https://github.com/Transconnectome/SwiFT.git
    branch = beacon-v1.0  # 또는 특정 commit
```

| 장점 | 단점 |
|------|------|
| 정확한 버전 고정 | Submodule 관리 복잡 |
| `git clone --recursive`로 완전한 환경 | 원 repo 권한 필요 (fork) |
| 명시적 업데이트 (`git submodule update`) | 용량 증가 |
| CI에서 자동 검증 가능 | |

**적합한 상황**: 장기 유지보수, 팀 협업

---

### Option D: Fork + Tag 전략

```
github.com/Transconnectome/SwiFT-beacon @ beacon-v1.0
github.com/Transconnectome/Brain-JEPA-beacon @ beacon-v1.0
```

| 장점 | 단점 |
|------|------|
| 완전한 통제권 | Upstream sync 수동 |
| 벤치마크 전용 패치 가능 | Fork 관리 부담 |
| 영구적 접근 보장 | |

**적합한 상황**: 원본 API 변경이 잦은 경우

---

### Option E: Docker Container

```dockerfile
# Dockerfile.benchmark
FROM nvidia/cuda:12.1-runtime-ubuntu22.04

# 특정 버전의 모델들
RUN git clone --depth 1 --branch beacon-v1.0 \
    https://github.com/Transconnectome/SwiFT /opt/SwiFT

# 환경 완전 고정
COPY requirements.lock.txt .
RUN pip install -r requirements.lock.txt
```

| 장점 | 단점 |
|------|------|
| 완전한 재현성 | 이미지 크기 (수십GB) |
| 환경 포함 (CUDA, Python) | GPU 설정 복잡 |
| "실행만 하면 됨" | 빌드 시간 |

**적합한 상황**: 논문 공개, 외부 연구자 재현

---

### 전략 비교 요약

| 전략 | 구현 난이도 | 재현성 | 유지보수 | 권장 시점 |
|------|-------------|--------|----------|-----------|
| A. 결과에 기록 | ⭐ | 중 | 낮음 | **Phase 1 (즉시)** |
| B. VERSION.yaml | ⭐ | 중 | 중간 | **Phase 1 (즉시)** |
| C. Git Submodule | ⭐⭐⭐ | 높음 | 중간 | Phase 2 |
| D. Fork + Tag | ⭐⭐ | 높음 | 높음 | Phase 2 |
| E. Docker | ⭐⭐⭐⭐ | 최고 | 높음 | Phase 3 |

---

## 4. 권장 구현 로드맵

### Phase 1: 즉시 추적 (1-2일)

**목표**: 최소한의 노력으로 버전 추적 시작

1. **`configs/model_versions.yaml` 생성**
   - 각 모델의 현재 버전, 경로, 라이선스 기록
   - 테스트된 환경 정보 포함

2. **`beacon/utils/version.py` 구현**
   - 외부 모델 소스의 git 정보 읽기
   - Checkpoint 파일 해시 계산

3. **결과 저장 시 버전 자동 포함**
   - `EvalResult.model_source` 필드 추가
   - 런타임에 자동으로 버전 정보 수집

4. **런타임 버전 검증 (선택)**
   - 실행 시 pinned 버전과 실제 버전 비교
   - 불일치 시 경고 출력

**결과물**:
```yaml
# results/swift_song_sex_20260109.yaml
model_source:
  name: swift
  path: /scratch/connectome/kimbo/SwiFT/project
  git_commit: a1b2c3d4
  git_dirty: false
  checkpoint_md5: abc123...
  pinned_commit: a1b2c3d4  # from model_versions.yaml
  version_match: true
```

---

### Phase 2: 버전 고정 (1주)

**목표**: 재현 가능한 환경 구축

1. **Git Submodule 도입**
   ```bash
   git submodule add https://github.com/Transconnectome/SwiFT external/SwiFT
   cd external/SwiFT && git checkout beacon-v1.0
   ```

2. **Wrapper 경로 수정**
   ```python
   # 변경 전
   sys.path.insert(0, "/scratch/connectome/kimbo/SwiFT/project")

   # 변경 후
   BEACON_ROOT = Path(__file__).parent.parent.parent.parent
   sys.path.insert(0, str(BEACON_ROOT / "external/SwiFT/project"))
   ```

3. **CI 버전 검증**
   - GitHub Actions에서 submodule checkout 자동화
   - 버전 불일치 시 테스트 실패

4. **CONTRIBUTING.md 업데이트**
   - 외부 모델 버전 업데이트 프로세스 문서화
   - 회귀 테스트 요구사항

---

### Phase 3: 완전한 재현성 (논문 제출 전)

**목표**: 외부 연구자도 완전히 재현 가능

1. **Docker Image 생성**
   - CUDA, Python, 모든 의존성 포함
   - GitHub Container Registry 배포

2. **Frozen Snapshot 생성**
   - 논문 제출 시점의 코드 + 모델 + 데이터 고정
   - Zenodo DOI 발급

3. **재현 가이드 작성**
   ```bash
   # README.md
   docker pull ghcr.io/transconnectome/beacon-benchmark:v1.0
   docker run --gpus all beacon-benchmark:v1.0 \
       beacon run --benchmark BM-SEX --model swift
   ```

---

## 5. 추가 고려사항

### 5.1 Pretrained Checkpoint 관리

체크포인트 파일도 버전 관리가 필요하다:

```yaml
checkpoints:
  swift_pretrained:
    path: /path/to/swin4d_ver7.ckpt
    md5: 9f86d081884c7d659a2feaa0c55ad015
    size_bytes: 123456789
    source_url: https://huggingface.co/.../resolve/main/swin4d.ckpt
    trained_on: "UKBiobank + HCP"
    notes: "Official SwiFT pretrained weights"
```

**검증 방법**:
```python
def verify_checkpoint(path: str, expected_md5: str) -> bool:
    import hashlib
    with open(path, 'rb') as f:
        actual_md5 = hashlib.md5(f.read()).hexdigest()
    return actual_md5 == expected_md5
```

### 5.2 Breaking Changes 대응

외부 모델 API가 변경될 때:

1. **Adapter Pattern 사용**
   ```python
   # beacon/models/foundation/adapters/swift_v1.py
   # beacon/models/foundation/adapters/swift_v2.py

   def get_swift_adapter(version: str):
       if version.startswith("1."):
           return SwiFTAdapterV1()
       elif version.startswith("2."):
           return SwiFTAdapterV2()
   ```

2. **버전별 wrapper 분리**
   - 호환되지 않는 변경 시 새 wrapper 생성
   - 이전 버전 wrapper는 deprecated로 유지

### 5.3 환경 의존성

모델별 Python 환경도 기록해야 한다:

```yaml
environments:
  swift:
    python: "3.10"
    torch: "2.3.0"
    cuda: "12.1"
    key_packages:
      - monai==1.3.0
      - einops==0.7.0
    conda_env: /scratch/connectome/kimbo/conda_envs/swiftio
```

### 5.4 데이터 전처리 버전

fMRI 데이터 전처리도 버전 관리 대상:

```yaml
preprocessing:
  fmriprep_version: "23.2.1"
  templateflow_version: "23.0.0"
  output_space: "MNI152NLin2009cAsym:res-2"

  # BEACON preprocessing
  beacon_preprocessing_commit: "abc123"
  spatial_smoothing_fwhm: 6.0
  roi_atlas: "Schaefer2018_400Parcels + Tian_Subcortex_S4"
```

---

## 6. 체크리스트

### Phase 1 체크리스트

- [ ] `configs/model_versions.yaml` 생성
- [ ] 각 모델의 현재 git commit 확인 및 기록
- [ ] 각 모델의 라이선스 확인
- [ ] `beacon/utils/version.py` 구현
- [ ] `EvalResult`에 `model_source` 필드 추가
- [ ] 결과 저장 시 버전 정보 자동 포함
- [ ] 런타임 버전 검증 경고 구현

### Phase 2 체크리스트

- [ ] 각 모델 Fork 생성 (필요시)
- [ ] Git submodule 설정
- [ ] Wrapper 경로 submodule로 변경
- [ ] CI 버전 검증 추가
- [ ] CONTRIBUTING.md 업데이트

### Phase 3 체크리스트

- [ ] Dockerfile 작성
- [ ] Docker image 빌드 및 테스트
- [ ] GitHub Container Registry 배포
- [ ] 재현 가이드 작성
- [ ] Zenodo DOI 발급

---

## 7. 참고 자료

- [Git Submodules Documentation](https://git-scm.com/book/en/v2/Git-Tools-Submodules)
- [Docker for ML Reproducibility](https://docs.docker.com/guides/use-case/ml/)
- [Papers With Code - Reproducibility Checklist](https://paperswithcode.com/rc2020)
- [ML Reproducibility Challenge](https://paperswithcode.com/rc2022)

---

## 변경 이력

| 날짜 | 버전 | 변경 내용 |
|------|------|----------|
| 2026-01-09 | 1.0 | 초안 작성 |
