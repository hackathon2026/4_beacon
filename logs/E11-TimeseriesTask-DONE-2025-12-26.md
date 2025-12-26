# E11 Timeseries Task 구현

**날짜**: 2025-12-26
**상태**: 완료
**단계**: Beta Phase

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

## 기술적 해결 방법

### 1단계: TR 구간 내 Annotation 평균화

각 fMRI TR에 해당하는 시간 구간의 prosody 값들을 평균냄.

```python
def _align_to_trs(self, annotation, section, n_trs, tr):
    """
    10ms 해상도 annotation을 TR 해상도로 변환

    예시 (TR=2초, HRF delay=5초):
    - fMRI TR 0 (0-2초) → 자극 시간 -5 ~ -3초 (없음, 0으로 채움)
    - fMRI TR 1 (2-4초) → 자극 시간 -3 ~ -1초 (없음)
    - fMRI TR 2 (4-6초) → 자극 시간 -1 ~ 1초 (일부만)
    - fMRI TR 3 (6-8초) → 자극 시간 1 ~ 3초 ← 여기서부터 유효
    """
    for t in range(n_trs):
        # HRF delay 보정: fMRI 시점에서 delay만큼 뺀 자극 시점
        stim_time = t * tr - self.hrf_delay  # 예: t=3, tr=2 → 6-5=1초

        tr_start = max(0, stim_time)
        tr_end = stim_time + tr

        # 해당 시간 구간의 annotation 값들 찾기
        mask = (times >= tr_start) & (times < tr_end)

        if mask.sum() > 0:
            # 구간 내 평균 (200개 정도의 값을 1개로)
            aligned[t] = values[mask].mean()
```

### 2단계: HRF Delay Shift

```
원래 매칭 (delay 무시):
  fMRI TR 0 ←→ 자극 0-2초    ❌ 잘못됨!
  fMRI TR 1 ←→ 자극 2-4초

HRF 보정 후 (delay=5초):
  fMRI TR 0 ←→ 자극 -5~-3초  (자극 시작 전이라 값 없음)
  fMRI TR 1 ←→ 자극 -3~-1초  (자극 시작 전)
  fMRI TR 2 ←→ 자극 -1~1초   (일부)
  fMRI TR 3 ←→ 자극 1~3초    ✓ 이제 의미있는 매칭
```

### 3단계: Run-Section 매핑 (Le Petit Prince 특수 문제)

Le Petit Prince 데이터셋은 언어별로 다른 run 번호 체계를 사용:

| 언어 | BIDS Run 번호 | Story Section |
|------|---------------|---------------|
| EN | 15, 16, ..., 23 | 1, 2, ..., 9 |
| CN | 04, 05, ..., 12 | 1, 2, ..., 9 |
| FR | 01, 02, ..., 09 | 1, 2, ..., 9 |

prosody.csv의 `section` 컬럼은 1-9를 사용하므로, run 번호를 section으로 변환해야 함.

```python
# Run → Section 매핑 생성
all_runs_sorted = sorted(all_runs)  # EN: [15,16,17,18,19,20,21,22,23]
run_to_section = {run: idx + 1 for idx, run in enumerate(all_runs_sorted)}
# {15: 1, 16: 2, 17: 3, ...}
```

---

## 구현된 파일

### 1. `beacon/tasks/timeseries.py` (신규)

```python
@Registry.register_task("timeseries")
class TimeseriesTask(BaseTask):
    """
    Timeseries prediction task.

    사용 가능한 타겟:
    - f0: 피치 (Hz) - prosody.csv에서
    - intensity: 강도 (dB) - prosody.csv에서
    - logfreq: 단어 빈도 - word_information.csv에서
    """

    def __init__(
        self,
        dataset: BaseDataset,
        target: str = 'f0',
        annotation_dir: Optional[Path] = None,
        hrf_delay: float = 5.0,  # 초 단위
        **kwargs,
    ):
```

### 2. `beacon/datasets/lepetitprince.py` (수정)

- `_load_fmri()`: run 번호 → section 매핑 추가
- 메타데이터에 `section`, `run`, `tr`, `runs_loaded` 포함

---

## E2E 테스트 결과

```
데이터셋: Le Petit Prince (EN, section 1)
피험자: 3명 (sub-EN057, sub-EN058, sub-EN059)
모델: PCA(50) + Ridge(100)

데이터 shape:
- X: (846, 486180) = 282 TRs × 3명, 73×90×74 복셀
- y: (846,) = TR에 정렬된 f0 값

결과:
- Correlation: 0.0858
- MSE: 72509.59
```

### 왜 correlation이 낮은가?

1. **피험자 수 부족**: 3명으로는 일반화 어려움
2. **전체 뇌 사용**: 청각 피질만 쓰면 더 나을 것
3. **시간 해상도 한계**: TR=2초는 피치 변화를 잡기엔 너무 느림
4. **단순 평균화**: 더 정교한 HRF convolution 필요할 수 있음

---

## 사용 예시

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import TimeseriesTask

# Section 1 데이터 로드
dataset = LePetitPrinceDataset(
    data_dir='/path/to/ds003643',
    language='EN',
    run=1  # section 1
)

# f0 예측 태스크 생성
task = TimeseriesTask(
    dataset=dataset,
    target='f0',
    annotation_dir='/path/to/annotation/EN',
    hrf_delay=5.0,  # 초
)

# 데이터 준비
X, y = task.prepare_data()
# X: (n_subjects * n_TRs, n_voxels)
# y: (n_subjects * n_TRs,)
```

---

## HRF 보정 옵션 (추가 구현)

### hrf_method: HRF 보정 방법

| 방법 | 설명 | 장점 | 단점 |
|------|------|------|------|
| `shift` | 단순 시간 이동 | 빠름, 직관적 | HRF shape 무시 |
| `convolve` | HRF kernel과 convolution | 정확, GLM 호환 | 느림 |

### hrf_model: HRF 모델

| 모델 | 설명 | peak 시간 |
|------|------|----------|
| `spm` | SPM canonical double-gamma | ~6초 |
| `glover` | Glover (1999) | ~5.4초 |
| `fir` | Finite Impulse Response (R07에서 구현 예정) | 데이터 기반 |

### aggregation: TR 구간 집계 방법

| 방법 | 설명 | 적합한 경우 |
|------|------|------------|
| `mean` | 평균 | 연속 신호 (f0, intensity) |
| `max` | 최댓값 | 피크 검출 |
| `median` | 중앙값 | 이상치 robust |
| `sum` | 합계 | 이벤트 카운트 |

### include_derivative: Temporal Derivative

```python
# Derivative 없이 (기본)
task = TimeseriesTask(..., include_derivative=False)
y.shape  # (n_trs,)

# Derivative 포함
task = TimeseriesTask(..., include_derivative=True)
y.shape  # (n_trs, 2) - [HRF, derivative]
```

Derivative 해석:
- **양수**: HRF가 예상보다 빠르게 반응
- **음수**: HRF가 예상보다 느리게 반응

### 사용 예시

```python
# 1. 빠른 분석 (기본)
task = TimeseriesTask(
    dataset=dataset,
    target='f0',
    hrf_method='shift',
    hrf_delay=5.0,
    aggregation='mean',
)

# 2. 정확한 분석 (논문용)
task = TimeseriesTask(
    dataset=dataset,
    target='f0',
    hrf_method='convolve',
    hrf_model='spm',
    include_derivative=True,
    aggregation='mean',
)
```

---

## 향후 연구 방향

### R07: 시간 해상도 정렬 개선
- ~~단순 shift 대신 HRF kernel과 convolution~~ ✓ 구현됨
- ~~Temporal derivative~~ ✓ 구현됨
- FIR (Finite Impulse Response) 모델
- Deconvolution으로 신경 활동 추정

### R08: ROI 기반 예측
- 청각 피질 (Auditory Cortex) ROI 사용
- Tonotopic 영역으로 피치 예측
- 언어 영역으로 linguistic feature 예측

---

## 커밋 정보

- **Hash**: 4c904ce (초기), 추가 커밋 예정
- **Branch**: main
- **Push**: GitHub 완료
