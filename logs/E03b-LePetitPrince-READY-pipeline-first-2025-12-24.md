# E03b. Le Petit Prince Dataset 구현 (파이프라인 우선)

> Status: 🟢 READY
> 데이터: `/storage/connectome/kimbo/ds003643/`
> 목적: 전처리된 데이터로 파이프라인 먼저 구축
> 마지막 업데이트: 2025-12-24

---

## 배경

- E03 (Narratives)가 전처리 안 되어 BLOCKED
- **ds003643 (Le Petit Prince)는 전처리 완료** → 이걸로 먼저 진행
- 파이프라인 완성 후 Narratives에 fMRIPrep 돌리면 재사용 가능

---

## 데이터셋 정보

| 항목 | 값 |
|------|-----|
| OpenNeuro ID | `ds003643` |
| 이름 | Le Petit Prince (다국어 fMRI corpus) |
| 피험자 수 | 112명 (CN 37, EN 49, FR 26) |
| Paradigm | Audio story listening |
| 전처리 | ✅ 완료 (MNIColin27 space) |
| participants.tsv | ✅ age, sex 있음 |

### 데이터 경로

```bash
/storage/connectome/kimbo/ds003643/
├── participants.tsv              # age, sex, quiz score
├── sub-CN001/ ... sub-FR030/     # raw BIDS
└── derivatives/
    └── sub-*/func/
        └── *_desc-preproc_bold.nii.gz  # 전처리된 fMRI
```

### participants.tsv 구조

```
participant_id  age  sex  correct_quiz_questions  total_quiz_questions
sub-CN001       18   F    31                      36
sub-CN002       18   F    34                      36
...
```

---

## Done 기준

- [ ] `beacon/datasets/lepetitprince.py` 작성
- [ ] fMRI 로딩 테스트 (1 subject)
- [ ] 메타데이터 (age, sex) 로딩 확인
- [ ] `configs/datasets/lepetitprince.yaml` 작성

---

## 즉시 실행

```bash
# 1. 환경 활성화
source /usr/anaconda3/etc/profile.d/conda.sh && conda activate beacon

# 2. 데이터 구조 확인
ls /storage/connectome/kimbo/ds003643/derivatives/sub-CN001/func/

# 3. participants.tsv 확인
head /storage/connectome/kimbo/ds003643/participants.tsv

# 4. fMRI 파일 크기 확인
ls -lh /storage/connectome/kimbo/ds003643/derivatives/sub-CN001/func/*.nii.gz
```

---

## 구현 순서

1. **데이터 탐색 스크립트** 작성 (`scripts/explore_lepetitprince.py`)
2. **Dataset 클래스** 구현 (`beacon/datasets/lepetitprince.py`)
3. **Config YAML** 작성 (`configs/datasets/lepetitprince.yaml`)
4. **테스트** 실행

---

## 이후 계획

1. Le Petit Prince로 Scalar Task (Age/Sex) 완성
2. Timeseries Task (Surprisal) 구현
3. Narratives에 fMRIPrep 전처리
4. Narratives Dataset 추가 (동일 인터페이스)

---

#beacon #E03b #lepetitprince #ready
