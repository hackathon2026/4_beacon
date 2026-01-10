# fMRI-Stimulus 전처리 방법론 정리

> 작성일: 2026-01-03
> 목적: BEACON 벤치마크의 전처리 파이프라인 근거 문서화

---

## 1. 핵심 개념: 왜 전처리가 필요한가?

### 1.1 문제: 시간 해상도 불일치

fMRI와 자극(stimulus) 데이터는 **시간 해상도가 다릅니다**:

| 데이터 | 해상도 | 샘플링 주기 |
|--------|--------|-------------|
| fMRI (BOLD) | 2초 (TR=2s) | 0.5 Hz |
| Prosody (f0, intensity) | 10ms | 100 Hz |
| 단어 정보 (logfreq, pos) | 단어별 | 가변 (~3단어/초) |

**문제**: fMRI 1 프레임 동안 prosody는 200개 샘플, 단어는 ~6개가 발생합니다.

### 1.2 문제: 혈역학적 지연 (Hemodynamic Delay)

fMRI가 측정하는 BOLD 신호는 **신경 활동이 아니라 혈류 변화**입니다.

```
신경 활동 발생 (t=0)
    ↓ 혈관 확장 시작 (~1초)
    ↓ 산소화 혈액 유입 (~4초)
    ↓ BOLD 신호 피크 (~5-6초)
    ↓ 언더슈트 (~16초)
```

**Hemodynamic Response Function (HRF)**:
- 자극 → BOLD 반응까지 약 **5-6초 지연**
- 전체 반응 지속 시간: ~20-30초
- 모양: Double-gamma 함수 (피크 + 언더슈트)

---

## 2. 핵심 논문 분석

### 2.1 Brennan et al. (2016) - 구문 복잡도

**논문**: "Abstract linguistic structure correlates with temporal activity during naturalistic comprehension"

**데이터**: Le Petit Prince (영어 버전)

#### 전처리 방법

```
1. 구문 분석 (Parsing)
   - 각 단어에 대해 구문 분석기 실행
   - Complexity metric 추출: node count, top-down, bottom-up

2. 시간 정렬 (Temporal Alignment)
   - 단어 onset 시간 사용 (forced alignment)
   - 각 TR에 해당하는 단어들의 metric 평균

3. HRF Convolution
   - SPM canonical double-gamma HRF 사용
   - 자극 신호를 HRF와 convolve
   - TR 해상도로 다운샘플링
```

#### 핵심 인용

> "Complexity metrics were calculated at each word and then convolved with a canonical hemodynamic response function (HRF) to generate predicted BOLD time courses."

> "We used the standard SPM double-gamma function with a peak at 6 seconds."

#### BEACON 구현 매핑

| Brennan et al. | BEACON 구현 |
|----------------|-------------|
| Node count, top-down, bottom-up | `SYNTACTIC_TARGETS` in `TimeseriesTask` |
| SPM double-gamma HRF | `_spm_hrf()` method |
| Convolution | `hrf_method='convolve'` |
| Word onset alignment | `_load_word_info()` + `_align_to_trs()` |

---

### 2.2 Caucheteux & King (2022) - BERT-뇌 정렬

**논문**: "Brains and algorithms partially converge in natural language processing"
**저널**: Communications Biology

#### 전처리 방법

```
1. 언어 모델 임베딩 추출
   - GPT-2, BERT 등에서 각 단어의 임베딩 추출
   - 레이어별로 별도 추출

2. 시간 정렬 (Lanczos Method 권장)
   - 단어 onset/offset 시간 사용
   - TR 경계에 걸친 단어: 비율에 따라 분배

3. HRF Convolution
   - 4 TR delay (약 8초) 또는 explicit HRF convolution

4. 차원 축소 (선택)
   - PCA로 768차원 → 50-100차원
```

#### 핵심 인용

> "The activations of each layer were convolved with a standard hemodynamic response function (HRF) and downsampled to match the fMRI repetition time."

> "Word embeddings were extracted and aligned to each TR using linear interpolation."

#### BEACON 구현 매핑

| Caucheteux & King | BEACON 구현 (예정) |
|-------------------|-------------------|
| BERT/GPT-2 embeddings | `lppEN_word_embeddings_BERT.csv` |
| Lanczos/linear interpolation | `_interpolate_to_high_res()` |
| HRF convolution | `hrf_method='convolve'` |
| PCA 차원 축소 | Phase 3에서 구현 |

---

## 3. BEACON 전처리 파이프라인 상세

### 3.1 Scalar Tasks (sex, age, quiz_score)

**간단함**: 시간 정렬 불필요

```python
# 파이프라인
fMRI (T, X, Y, Z)
    ↓ temporal mean (시간 축 평균)
(X, Y, Z)
    ↓ flatten (1D 벡터화)
(X*Y*Z,) ≈ 500K features
    ↓ Model (PCA+Ridge or Foundation Model)
Prediction (single value per subject)
```

**코드 위치**: `beacon/tasks/scalar.py` - `_extract_features()`

---

### 3.2 Prosody Tasks (f0, intensity)

**입력**: `lppEN_prosody.csv` (10ms 해상도)

```python
# 파이프라인
prosody.csv (time, f0, intensity, section)
    ↓ section 필터링 (해당 run만)
    ↓ 방법 선택:

[방법 1: shift (빠름)]
    ↓ fMRI 시점 t에서 hrf_delay(5초) 빼기
    ↓ 해당 구간의 prosody 값 평균
    → aligned (n_TRs,)

[방법 2: convolve (정확)]
    ↓ 고해상도 신호 생성 (10ms)
    ↓ HRF kernel 생성 (SPM double-gamma)
    ↓ np.convolve(signal, hrf)
    ↓ TR 해상도로 다운샘플링
    → aligned (n_TRs,)
```

**코드 위치**: `beacon/tasks/timeseries.py`
- `_load_prosody()`: CSV 로드
- `_align_with_shift()`: 간단 shift
- `_align_with_convolution()`: HRF convolution

**HRF 파라미터** (SPM canonical):
```python
peak_delay = 6.0       # 피크까지 시간
undershoot_delay = 16.0  # 언더슈트까지 시간
ratio = 6.0            # 피크/언더슈트 비율
```

---

### 3.3 Linguistic Tasks (logfreq, syntax)

**입력**: `lppEN_word_information.csv` (단어별)

```python
# 파이프라인
word_information.csv (word, onset, offset, logfreq, top_down, ...)
    ↓ section 필터링
    ↓ 단어 onset → TR 매핑

    # 예: TR=2s
    # 단어 "once" (onset=0.11s) → TR 0
    # 단어 "when" (onset=0.73s) → TR 0
    # 단어 "I" (onset=0.92s) → TR 0
    # 단어 "was" (onset=1.03s) → TR 0
    # 단어 "six" (onset=1.16s) → TR 0
    # → TR 0에 5개 단어, 각각의 logfreq 평균

    ↓ TR당 집계 (mean, max, median)
    ↓ HRF convolution
    → aligned (n_TRs,)
```

**코드 위치**: `beacon/tasks/timeseries.py`
- `_load_word_info()`: CSV 로드
- `_align_to_trs()`: 시간 정렬

**사용 가능한 target들**:
| Target | 컬럼 | 범위 | 의미 |
|--------|------|------|------|
| logfreq | logfreq | -7 ~ 11 | 단어 빈도 (log scale) |
| top_down | top_down | 1-6 | 하향식 파싱 복잡도 |
| bottom_up | bottom_up | 1-24 | 상향식 파싱 복잡도 |
| left_corner | left_corner | 1-5 | 좌측 코너 파싱 복잡도 |

---

## 4. HRF 모델 상세

### 4.1 SPM Double-Gamma (기본값)

```python
def spm_hrf(t):
    """SPM canonical HRF."""
    from scipy.stats import gamma

    # 첫 번째 gamma: positive peak
    a1, b1 = 6.0, 1.0  # peak at 6s
    peak = gamma.pdf(t, a1, scale=b1)

    # 두 번째 gamma: negative undershoot
    a2, b2 = 16.0, 1.0  # undershoot at 16s
    undershoot = gamma.pdf(t, a2, scale=b2)

    # 조합
    return peak - undershoot / 6.0
```

**시각화**:
```
      ▲
      │    ****
      │  **    **
      │ *        *
      │*          *
──────┼────────────*───────▶ t (초)
      │              *
      │               *****
      │
      0    6    12   16   20
           peak      undershoot
```

### 4.2 Glover HRF (대안)

```python
# Glover (1999) 파라미터
peak_delay = 5.4      # SPM보다 빠름
undershoot_delay = 10.8
```

### 4.3 Shift Method (간단)

```python
# HRF를 단순 시간 지연으로 근사
stimulus_time = fmri_time - hrf_delay  # hrf_delay ≈ 5초
```

**장점**: 빠름, 직관적
**단점**: HRF shape 무시, 정확도 낮음

---

## 5. 집계 방법 (Aggregation)

TR 하나에 여러 샘플이 대응할 때:

| 방법 | 사용 시점 | 예시 |
|------|----------|------|
| `mean` (기본) | 연속 신호 | f0, intensity, logfreq |
| `max` | 피크 검출 | 강조 단어 |
| `median` | 이상치 robust | 노이즈 많은 데이터 |
| `sum` | 이벤트 카운트 | 단어 수 |

---

## 6. 전처리 결정 가이드

### 언제 어떤 HRF 방법을 쓸까?

| 상황 | 권장 방법 | 이유 |
|------|----------|------|
| 빠른 실험/탐색 | `shift` | 빠름, 대략적 트렌드 파악 |
| 논문/최종 분석 | `convolve` | 정확, 재현 가능 |
| 짧은 자극 (이벤트) | `convolve` | 이벤트 특성 중요 |
| 긴 자극 (블록) | `shift` 또는 `convolve` | 큰 차이 없음 |

### 언제 어떤 집계 방법을 쓸까?

| Target | 권장 aggregation | 이유 |
|--------|-----------------|------|
| f0, intensity | `mean` | 연속 신호 |
| logfreq | `mean` | 평균 어휘 난이도 |
| top_down, bottom_up | `max` 또는 `mean` | 피크 복잡도 또는 평균 |

---

## 7. 코드 사용 예시

### 7.1 Prosody Task

```python
from beacon.datasets import LePetitPrinceDataset
from beacon.tasks import TimeseriesTask

# 데이터셋 로드
dataset = LePetitPrinceDataset(
    data_dir='/storage/connectome/kimbo/ds003643',
    language='EN',
    run='first'  # 첫 번째 run만
)

# Pitch 예측 태스크 (convolution 방법)
task = TimeseriesTask(
    dataset=dataset,
    target='f0',
    hrf_method='convolve',  # 정확한 방법
    hrf_model='spm',        # SPM canonical
    aggregation='mean',     # 평균
)

# 데이터 준비
X, y = task.prepare_data()
print(f"X shape: {X.shape}")  # (n_subjects * n_TRs, n_voxels)
print(f"y shape: {y.shape}")  # (n_subjects * n_TRs,)
```

### 7.2 Syntactic Complexity Task

```python
# 구문 복잡도 예측 (Brennan et al. 방법론)
task = TimeseriesTask(
    dataset=dataset,
    target='bottom_up',     # 상향식 파싱 복잡도
    hrf_method='convolve',
    hrf_model='spm',
    aggregation='mean',
)
```

---

## 8. 참고 문헌

### 핵심 논문

1. **Brennan et al. (2016)** - 구문 복잡도와 fMRI
   - HAL: https://hal.science/hal-01930201v1
   - Le Petit Prince 데이터 사용
   - bottom-up/top-down parsing metrics

2. **Caucheteux & King (2022)** - BERT-뇌 정렬
   - DOI: https://doi.org/10.1038/s42003-022-03036-1
   - 언어 모델 임베딩과 fMRI 상관
   - 102명 대규모 분석

3. **Li et al. (2022)** - Le Petit Prince 데이터셋
   - DOI: https://doi.org/10.1038/s41597-022-01625-7
   - 데이터셋 원본 논문
   - 112명, 3개 언어

### HRF 관련

4. **Friston et al. (1998)** - SPM HRF
   - SPM의 canonical double-gamma HRF 정의

5. **Glover (1999)** - Glover HRF
   - 대안적 HRF 모델

---

## 9. 체크리스트

- [ ] Task 선택 시 HRF method 확인
- [ ] Prosody vs Word info: 올바른 annotation 파일 사용
- [ ] Section/Run 매핑 확인 (EN: 15-23 → 1-9)
- [ ] Aggregation method가 target에 적합한지
- [ ] 결과 재현성을 위해 random_state=42 사용

---

#beacon #preprocessing #hrf #timeseries #2026-01-03
