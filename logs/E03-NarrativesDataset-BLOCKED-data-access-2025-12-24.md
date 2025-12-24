# E03. NarrativesDataset 구현

> Status: 🔴 BLOCKED → ⏸️ DEFERRED
> 블로커: 전처리 안됨 (fMRIPrep 필요)
> 대안: **Le Petit Prince (ds003643)로 먼저 진행**
> 마지막 업데이트: 2025-12-24

---

## Done 기준

- [ ] fMRI 데이터 로딩 성공
- [ ] 메타데이터 (age, sex) 로딩 성공
- [ ] BaseDataset 인터페이스 구현

---

## 우리가 아는 것

| 항목 | 값 | 확실도 |
|------|-----|--------|
| OpenNeuro ID | `ds002345` | ✅ 확실 |
| 피험자 수 | 345명 | ✅ 확실 |
| 스토리 수 | 27개 | ✅ 확실 |
| TR | 1.5초 | ✅ 확실 |
| 전처리 버전 | `afni-smooth/`, `afni-nosmooth/` | ✅ 확실 |
| 출력 공간 | MNI152NLin2009cAsym | ✅ 확실 |
| 메타데이터 컬럼 | age, sex, participant_id | ⚠️ 추정 (확인 필요) |

---

## 우리가 모르는 것 (확인 필요)

### 1. 실제 파일 구조

```
ds002345/
├── participants.tsv          # ← 컬럼 확인 필요
├── sub-*/
│   └── func/
│       └── *.nii.gz          # ← 정확한 경로 패턴 필요
└── derivatives/
    └── afni-smooth/          # ← 구조 확인 필요
```

### 2. 확인해야 할 질문

| 질문 | 왜 중요한가 |
|------|-------------|
| participants.tsv에 어떤 컬럼이 있나? | Sex/Age task 정의 |
| fMRI 파일 경로 패턴은? | 로딩 코드 작성 |
| 한 subject 데이터 크기는? | 메모리 요구량 |
| Surprisal 사전 계산되어 있나? | Timeseries task 준비 |

---

## 데이터 경로

**랩서버 (예상)**:
```
/storage/connectome/kimbo/ds002345/
```

**로컬 없음** - 다운로드 필요하거나 서버 접근 필요

---

## 블로커 해결 방법

### Option A: 랩서버 접근
```bash
ssh labserver
ls /storage/connectome/kimbo/ds002345/
head participants.tsv
ls derivatives/afni-smooth/sub-001/
```

### Option B: OpenNeuro에서 구조 확인
- https://openneuro.org/datasets/ds002345
- 파일 브라우저로 구조 파악
- 샘플 1-2명만 다운로드

### Option C: datalad로 메타데이터만
```bash
datalad clone https://github.com/OpenNeuroDatasets/ds002345.git
cd ds002345
cat participants.tsv
```

---

## 조사 결과 (2025-12-24)

**랩서버 데이터 전처리 현황**:

| Dataset | 설명 | Subjects | Derivatives |
|---------|------|----------|-------------|
| ds002345 | Narratives | 345명 | ❌ 없음 |
| **ds003643** | Le Petit Prince | 112명 | ✅ 있음 |
| ds002837 | NNDB | 86명 | ✅ 있음 |
| ds003020 | - | - | ❌ 없음 |
| ds004592 | - | - | ❌ 없음 |

**결정**: ds003643 (Le Petit Prince)로 먼저 파이프라인 구축
- 전처리 완료 (`*_desc-preproc_bold.nii.gz`)
- participants.tsv에 age, sex 있음
- Narratives와 동일한 Audio Story paradigm
- 나중에 Narratives에 fMRIPrep 돌리면 동일 코드 재사용

---

## 블로커 해결 후 할 일 (Narratives용)

1. Narratives 데이터에 fMRIPrep 전처리 실행
2. `beacon/datasets/narratives.py` 작성
3. 테스트: 1 subject 로딩
4. E05 (Scalar Task) 진행

---

## 임시 해결책 (데이터 없이 진행하려면)

```python
# Dummy dataset으로 E05-E10 먼저 진행 가능
class DummyNarrativesDataset(BaseDataset):
    def __getitem__(self, idx):
        return np.random.randn(100, 400), {"sex": idx % 2, "age": 25 + idx}
```

이렇게 하면 파이프라인 전체 테스트 가능, 나중에 실제 데이터로 교체

---

#beacon #E03 #blocked #narratives
