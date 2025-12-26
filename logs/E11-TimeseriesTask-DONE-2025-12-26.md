# E11 Timeseries Task 구현

**날짜**: 2025-12-26
**상태**: 완료
**단계**: Beta Phase

---

## 목표

fMRI 시계열 데이터로부터 연속적인 신호(prosody, linguistic features)를 예측하는 `TimeseriesTask` 구현. 뇌-자극 정렬(brain-stimulus alignment) 평가의 핵심 태스크.

---

## 핵심 문제: 시간 해상도 불일치와 HRF Delay

### 문제 1: 200배 시간 해상도 차이

```
fMRI:     [====TR1====][====TR2====][====TR3====]...
          |-- 2초 ---|

Prosody:  |.|.|.|.|.|.|.|.|.|.|.|.|.|.|.|.|.|.|.|...
          10ms 간격 (1초에 100개 데이터포인트)
```

- **fMRI**: TR = 2.0초 (0.5 Hz) - 2초마다 한 번 뇌 전체 스캔
- **Prosody**: 10ms 해상도 (100 Hz) - 초당 100개의 피치/강도 값
- **비율**: 200배 차이!

하나의 fMRI TR 동안 prosody 데이터는 200개나 있음. 이걸 어떻게 매칭할 것인가?

### 문제 2: HRF (Hemodynamic Response Function) Delay

뇌가 자극에 반응할 때, BOLD 신호는 **즉시** 나타나지 않음.

```
시간축:        0s    2s    4s    6s    8s    10s
              |     |     |     |     |     |
자극(소리):   ▼ "안녕하세요"
              |
신경 활동:    ████  (즉시 반응)
              |
BOLD 신호:         ░░░░████████████░░░░
                        ↑
                    피크: ~5-6초 후
```

**왜 이런 현상이 생기나?**
1. 신경 활동 → 산소 소비 증가
2. 혈관 확장 → 산소화된 혈액 유입
3. BOLD 신호 상승 (이 과정이 ~5초 걸림)

따라서: **t=0초에 들은 소리** → **t=5초의 fMRI**에 반영됨

---

## 구현된 기능

### 1. HRF 보정 방법 (`hrf_method`)

| 방법 | 설명 | 장점 | 단점 |
|------|------|------|------|
| `shift` | 단순 시간 이동 | 빠름, 직관적 | HRF shape 무시 |
| `convolve` | HRF kernel과 convolution | 정확, GLM 호환 | 느림 |

### 2. HRF 모델 (`hrf_model`)

| 모델 | 설명 | peak 시간 | 사용 시점 |
|------|------|----------|----------|
| `spm` | SPM canonical double-gamma | ~6초 | 일반적 분석 (기본값) |
| `glover` | Glover (1999) | ~5.4초 | 빠른 반응 예상 시 |
| `fir` | Finite Impulse Response | 데이터 기반 | R07에서 구현 예정 |

### 3. TR 구간 집계 방법 (`aggregation`)

| 방법 | 설명 | 적합한 경우 |
|------|------|------------|
| `mean` | 평균 | 연속 신호 (f0, intensity) - 기본값 |
| `max` | 최댓값 | 피크 검출이 중요할 때 |
| `median` | 중앙값 | 이상치에 robust |
| `sum` | 합계 | 이벤트 카운트 |

### 4. Temporal Derivative (`include_derivative`)

```python
# Derivative 없이 (기본)
task = TimeseriesTask(..., include_derivative=False)
y.shape  # (n_trs,)

# Derivative 포함
task = TimeseriesTask(..., include_derivative=True)
y.shape  # (n_trs, 2) - [HRF, derivative]
```

**Derivative가 필요한 이유:**
- 뇌 영역마다 HRF 타이밍이 조금씩 다름
- Derivative가 이 변동을 보정
- 양수: 예상보다 빠른 반응 / 음수: 예상보다 느린 반응

---

## 구현된 파일

### 1. `beacon/tasks/timeseries.py` (신규)

```python
@Registry.register_task("timeseries")
class TimeseriesTask(BaseTask):
    def __init__(
        self,
        dataset: BaseDataset,
        target: str = 'f0',           # 'f0', 'intensity', 'logfreq'
        annotation_dir: Optional[Path] = None,
        # HRF 보정 옵션
        hrf_method: str = 'shift',    # 'shift' or 'convolve'
        hrf_delay: float = 5.0,       # shift 방식에서 delay (초)
        hrf_model: str = 'spm',       # 'spm', 'glover', 'fir'
        include_derivative: bool = False,
        # 집계 옵션
        aggregation: str = 'mean',    # 'mean', 'max', 'median', 'sum'
        **kwargs,
    ):
```

### 2. `beacon/datasets/lepetitprince.py` (수정)

- `_load_fmri()`: run 번호 → section 매핑 추가
- 언어별 다른 run 번호 체계 처리:
  - EN: runs 15-23 → sections 1-9
  - CN: runs 04-12 → sections 1-9
  - FR: runs 01-09 → sections 1-9

---

## 사용 예시

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import TimeseriesTask

# 데이터 로드
dataset = LePetitPrinceDataset(
    data_dir='/path/to/ds003643',
    language='EN',
    run=1  # section 1
)

# 1. 빠른 분석 (기본)
task = TimeseriesTask(
    dataset=dataset,
    target='f0',
    hrf_method='shift',
    hrf_delay=5.0,
    aggregation='mean',
)
X, y = task.prepare_data()
# X: (n_subjects * n_TRs, n_voxels)
# y: (n_subjects * n_TRs,)

# 2. 정확한 분석 (논문용)
task = TimeseriesTask(
    dataset=dataset,
    target='f0',
    hrf_method='convolve',
    hrf_model='spm',
    include_derivative=True,
    aggregation='mean',
)
X, y = task.prepare_data()
# y: (n_subjects * n_TRs, 2) - [HRF, derivative]
```

---

## E2E 테스트 결과

```
데이터셋: Le Petit Prince (EN, section 1)
피험자: 3명 (sub-EN057, sub-EN058, sub-EN059)
모델: PCA(50) + Ridge(100)

=== hrf_method 비교 ===
shift:    y 범위 [98, 261], correlation 0.086
convolve: y 범위 [-1, 192], correlation TBD

=== aggregation 비교 ===
mean: y 평균 = 191.85
max:  y 평균 = 297.94

=== include_derivative ===
False: y.shape = (282,)
True:  y.shape = (282, 2)
       HRF 채널: [-1.06, 191.71]
       Derivative 채널: [-81.88, 95.96]
```

---

## Timeseries 예측이 잘 안될 때 체크리스트

### 1. 시간 정렬 문제

| 증상 | 가능한 원인 | 해결책 |
|------|-------------|--------|
| Correlation이 0에 가까움 | HRF delay가 잘못됨 | `hrf_delay` 조정 (4-6초 범위) |
| Correlation이 음수 | 시간이 반대로 정렬됨 | section/run 매핑 확인 |
| 특정 구간만 예측 안됨 | Section 매핑 오류 | `meta['section']` 값 확인 |

**디버깅 코드:**
```python
# Section 매핑 확인
fmri, meta = dataset[0]
print(f"Section: {meta['section']}, Run: {meta['run']}")

# Annotation 시간 범위 확인
annotation = task._load_annotation()
print(f"Annotation 시간: {annotation['time'].min():.1f} ~ {annotation['time'].max():.1f}초")
print(f"fMRI 시간: 0 ~ {fmri.shape[0] * 2:.1f}초")
```

### 2. 데이터 품질 문제

| 증상 | 가능한 원인 | 해결책 |
|------|-------------|--------|
| 높은 분산, 낮은 상관 | 피험자 수 부족 | 더 많은 피험자 사용 |
| Train은 좋은데 Test 안됨 | 과적합 | PCA 차원 줄이기, regularization 강화 |
| y에 0이 많음 | 무음 구간 포함 | 무음 구간 제외 or `aggregation='max'` |

**디버깅 코드:**
```python
# 타겟 분포 확인
import matplotlib.pyplot as plt
plt.hist(y, bins=50)
plt.title(f'Target distribution (zeros: {(y==0).mean():.1%})')
```

### 3. 모델/특징 문제

| 증상 | 가능한 원인 | 해결책 |
|------|-------------|--------|
| Correlation 낮음 | 전체 뇌 사용 | 청각 피질 ROI만 사용 |
| 예측값 범위가 좁음 | 과도한 regularization | `alpha` 줄이기 |
| 학습이 매우 느림 | 특징 차원이 너무 높음 | PCA 차원 줄이기 |

**디버깅 코드:**
```python
# 특징 차원 확인
print(f"X shape: {X.shape}")
print(f"Features per sample: {X.shape[1]:,}")

# 예측 범위 확인
y_pred = model.predict(X_test)
print(f"True range: [{y_test.min():.1f}, {y_test.max():.1f}]")
print(f"Pred range: [{y_pred.min():.1f}, {y_pred.max():.1f}]")
```

### 4. HRF 관련 문제

| 증상 | 가능한 원인 | 해결책 |
|------|-------------|--------|
| `convolve`가 `shift`보다 나쁨 | HRF 모델이 안 맞음 | `hrf_model='glover'` 시도 |
| Derivative 채널이 이상함 | 영역별 타이밍 차이 큼 | ROI별로 따로 분석 |
| 값이 음수로 나옴 | HRF undershoot | 정상 (convolve 방식 특성) |

**디버깅 코드:**
```python
# HRF kernel 시각화
import numpy as np
import matplotlib.pyplot as plt

t = np.arange(0, 32, 0.04)  # 40ms resolution
hrf = task._spm_hrf(t)
plt.plot(t, hrf)
plt.xlabel('Time (s)')
plt.ylabel('HRF amplitude')
plt.axhline(0, color='gray', linestyle='--')
plt.title('SPM canonical HRF')
```

### 5. 일반적인 기대치

Timeseries 예측은 **어려운 태스크**임. 현실적인 기대치:

| 조건 | 예상 Correlation |
|------|------------------|
| 3명, 전체 뇌 | 0.05 ~ 0.15 |
| 50명, 전체 뇌 | 0.10 ~ 0.25 |
| 50명, 청각 ROI | 0.15 ~ 0.35 |
| 50명, 청각 ROI + convolution | 0.20 ~ 0.40 |

**참고**: ISC (Inter-Subject Correlation)가 noise ceiling 역할을 함.
만약 ISC가 0.3이면, 모델 correlation 0.3이 최대치에 가까움.

---

## 향후 연구 방향

### R07: 시간 해상도 정렬 개선
- ~~단순 shift 대신 HRF kernel과 convolution~~ ✓ 구현됨
- ~~Temporal derivative~~ ✓ 구현됨
- FIR (Finite Impulse Response) 모델 - 데이터 기반 HRF 추정
- Deconvolution으로 신경 활동 추정
- Multi-lag 모델 (여러 시간 지연 동시 고려)

### R08: ROI 기반 예측
- 청각 피질 (Auditory Cortex) ROI 사용
- Tonotopic 영역으로 피치 예측
- 언어 영역으로 linguistic feature 예측

---

## 커밋 정보

| 커밋 | 내용 |
|------|------|
| `4c904ce` | TimeseriesTask 초기 구현 |
| `0b1e43f` | HRF 옵션 추가 (convolve, derivative) |

**Branch**: main
**Push**: GitHub 완료
