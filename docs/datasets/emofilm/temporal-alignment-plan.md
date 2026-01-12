# Emo-FilM Temporal Alignment Plan (HOLD)

> **Status**: HOLD - fMRI EDA 진행 후 정보 업데이트 필요
> **Date**: 2026-01-12
> **Related Jobs**: 71756 (ts_good), 71757 (sex_pca) - 실행 중

---

## 발견된 문제

### Temporal Mismatch
```
fMRI:       528 TRs × 1.3s = 686.4초
Annotation: 490초 (BigBuckBunny 기준)
Mismatch:   196.4초 (40.1%) - fMRI가 더 김
```

### 원인 (events 파일 분석)
```
# ToClaireFromSonny events.tsv 예시
onset     duration    trial_type
2.9s      90s         rest        <- Pre-rest
94s       402s        film        <- 영화 시작!
497s      90s         rest        <- Post-rest
```

- **Pre-rest**: ~94초 (약 72 TRs)
- **Film**: 가변 (annotation 길이)
- **Post-rest**: ~90초

### 현재 코드의 버그

`get_emotion_annotation()`이 pre-rest offset을 고려하지 않음:
```python
# 기존 (잘못됨)
ann_times = np.arange(len(values))  # 0-489초
tr_times = np.arange(n_trs) * self.TR  # 0-686초
aligned = np.interp(tr_times, ann_times, values)  # 범위 밖 외삽!
```

결과: TR 377-527 (490-686초)가 마지막 annotation 값으로 외삽됨 (~28% 데이터 오염)

---

## 수정 완료된 코드

### 1. `beacon/datasets/emofilm.py`

`get_emotion_annotation()` 업데이트:
- `pre_rest_seconds` 파라미터 추가 (default: 94.0)
- `return_indices` 옵션으로 (start_tr, end_tr) 반환
- Film portion만 정렬하여 반환

### 2. 아직 수정 필요

- `EmotionTimeseriesTask._load_and_align_emotion()` - 새 API 사용하도록 업데이트
- `run_benchmark_emofilm.py` - fMRI truncation 로직 추가

---

## TODO (fMRI EDA 후)

1. **Pre-rest offset 검증**
   - [ ] 모든 영화별 events 파일 확인
   - [ ] Pre-rest duration 분포 확인 (영화마다 다를 수 있음)
   - [ ] 영화별 annotation duration 확인

2. **Alignment 전략 결정**
   - [ ] 고정 offset (94초) vs 영화별 가변 offset
   - [ ] fMRI truncation vs annotation padding

3. **EmotionTimeseriesTask 업데이트**
   - [ ] `_load_and_align_emotion()` 수정
   - [ ] HRF convolution 시 offset 고려

4. **테스트**
   - [ ] 수정된 alignment로 1-epoch 테스트
   - [ ] Temporal correlation 검증

---

## 현재 실행 중인 Job

| Job ID | Task | Model | Status | Note |
|--------|------|-------|--------|------|
| 71756 | emotion_ts_good | BrainJEPA FT | RUNNING | alignment 버그 있음 |
| 71757 | sex | PCA Ridge | RUNNING | scalar task, 영향 없음 |

**참고**: 현재 Job은 버그가 있는 코드로 실행 중. 결과는 참고용으로만 사용.

---

## 참고 파일

- Events 파일 예시: `/storage/bigdata/Emo-FilM/brain_data/sub-S14/ses-1/func/*_events.tsv`
- Annotation JSON: `/storage/bigdata/Emo-FilM/annotations/derivatives/Annot_*_stim.json`
- EDA 리포트: `docs/datasets/emofilm/emofilm-emotion-eda-comprehensive.md`
