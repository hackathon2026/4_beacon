# BEACON Dataset Report Checklist

> **목적**: 새 데이터셋 문서화 시 누락 방지를 위한 체크리스트
> **사용법**: 각 Phase별로 체크하며 문서 작성 진행

---

## Pre-flight Check

- [ ] OpenNeuro에서 데이터셋 페이지 확인
- [ ] 데이터 경로 확인 (`/storage/connectome/kimbo/[ds00XXXX]/`)
- [ ] 기존 유사 데이터셋 보고서 참조 준비

---

## Phase 1: 데이터 탐색

### 1.1 기본 정보 수집

- [ ] `dataset_description.json` 읽기
  - [ ] Name 확인
  - [ ] BIDSVersion 확인
  - [ ] License 확인
  - [ ] Authors 확인
  - [ ] DOI 확인

- [ ] `participants.tsv` 읽기
  - [ ] N (피험자 수) 확인
  - [ ] sex 컬럼 유무 및 분포
  - [ ] age 컬럼 유무 및 분포
  - [ ] 기타 컬럼 확인

- [ ] `README` 읽기 (있는 경우)
  - [ ] 연구 목적 파악
  - [ ] 실험 절차 파악
  - [ ] 자극 정보 파악

### 1.2 파일 구조 확인

- [ ] Raw 데이터 존재 확인
  ```bash
  ls /storage/connectome/kimbo/[ds00XXXX]/sub-*/
  ```

- [ ] T1w 파일 확인
  ```bash
  ls /storage/connectome/kimbo/[ds00XXXX]/sub-*/anat/*T1w.nii.gz | wc -l
  ```

- [ ] BOLD 파일 확인
  ```bash
  ls /storage/connectome/kimbo/[ds00XXXX]/sub-*/func/*bold.nii.gz | wc -l
  ```

- [ ] Annotation 폴더 확인
  ```bash
  ls /storage/connectome/kimbo/[ds00XXXX]/annotation/
  ```

---

## Phase 2: 전처리 상태 확인

### 2.1 Derivatives 확인

- [ ] derivatives/ 폴더 존재 여부
  ```bash
  ls -la /storage/connectome/kimbo/[ds00XXXX]/derivatives/
  ```

- [ ] fMRIPrep 버전 확인 (있는 경우)
  ```bash
  cat /storage/connectome/kimbo/[ds00XXXX]/derivatives/dataset_description.json
  ```

- [ ] 전처리된 BOLD 파일 확인
  ```bash
  ls /storage/connectome/kimbo/[ds00XXXX]/derivatives/sub-*/func/*preproc_bold.nii.gz | wc -l
  ```

### 2.2 전처리 필요 시

- [ ] fMRIPrep 스크립트 필요 여부 결정
- [ ] PhaseEncodingDirection 확인 (SDC 결정용)
  ```bash
  cat /storage/connectome/kimbo/[ds00XXXX]/sub-01/func/*json | grep PhaseEncoding
  ```
- [ ] 노드 선택 (node1 GPU / node2 CPU)
- [ ] 예상 처리 시간 계산

---

## Phase 3: Annotation 분석

### 3.1 각 Annotation 파일에 대해

- [ ] 파일 구조 확인 (head -5)
- [ ] 행 수 확인 (wc -l)
- [ ] 컬럼 구조 파악

### 3.2 시간 해상도 확인 (중요!)

- [ ] 시간 컬럼 단위 확인 (초 vs 밀리초)
  - ds005345: onset이 **밀리초** 단위
  - ds003643, ds002345: onset이 **초** 단위

- [ ] fMRI TR 확인 (JSON 파일에서)
  ```bash
  cat /storage/connectome/kimbo/[ds00XXXX]/sub-01/func/*json | grep RepetitionTime
  ```

### 3.3 기술 통계 계산

```python
import pandas as pd

df = pd.read_csv('annotation/[FILE].csv')
print(df.describe())
print(df.columns.tolist())
print(df.dtypes)
```

---

## Phase 4: Task 제안

### 4.1 Scalar Tasks 가능 여부

- [ ] BM-SEX 가능? (participants.tsv에 sex 컬럼)
- [ ] BM-AGE 가능? (participants.tsv에 age 컬럼)
- [ ] 기타 행동 데이터 기반 task?

### 4.2 Timeseries Tasks 가능 여부

- [ ] Acoustic (f0, intensity) annotation?
- [ ] Word-level (onset, duration, logfreq) annotation?
- [ ] Syntactic (surprisal, complexity) annotation?
- [ ] Other (engagement, valence, arousal) annotation?

### 4.3 고유 Task 아이디어

- [ ] 이 데이터셋만의 특별한 조건/자극?
- [ ] 새로운 cognitive dimension?
- [ ] 기존 BEACON에 없는 task?

---

## Phase 5: 비교 분석

### 5.1 유사 데이터셋 비교

- [ ] N (피험자 수) 비교
- [ ] TR 비교
- [ ] Voxel size 비교
- [ ] 언어 비교
- [ ] Annotation 풍부함 비교

### 5.2 BEACON 내 위치 정리

- [ ] Domain 분류 (Language, Memory, Emotion, etc.)
- [ ] 기존 데이터셋과 차별점
- [ ] 고유 기여점

---

## Phase 6: 문서 작성

### 6.1 템플릿 복사

```bash
cp /scratch/connectome/kimbo/beacon-notes/03-Literature/_DATASET-REPORT-TEMPLATE.md \
   /scratch/connectome/kimbo/beacon-notes/03-Literature/[dataset-name]-comprehensive-report.md
```

### 6.2 섹션별 작성

- [ ] Part I: Quick Reference
- [ ] Part II: Dataset Description
- [ ] Part III: Participant Analysis
- [ ] Part IV: Data Availability
- [ ] Part V: Annotation Deep Dive
- [ ] Part VI: Unique Aspects
- [ ] Part VII: BEACON Task Proposals
- [ ] Part VIII: Preprocessing Methodology
- [ ] Part IX: Comparison
- [ ] Part X: Implementation Checklist
- [ ] Part XI: References

### 6.3 검토

- [ ] 목차 anchor link 작동 확인
- [ ] 테이블 형식 정렬 확인
- [ ] 코드 블록 문법 확인
- [ ] ✅/❌/⚠️ 상태 아이콘 정확성

---

## Phase 7: DATASETS.md 업데이트

- [ ] Master Table 상태 업데이트 (📦 → ✅)
- [ ] Storage Paths 섹션 이동/추가
- [ ] Dataset Details 섹션 업데이트
- [ ] Preprocessing Notes 추가
- [ ] Changelog 업데이트

---

## 자주 사용하는 명령어

### 파일 구조 확인
```bash
tree -L 2 /storage/connectome/kimbo/[ds00XXXX]/
```

### 용량 확인
```bash
du -sh /storage/connectome/kimbo/[ds00XXXX]/
du -sh /storage/connectome/kimbo/[ds00XXXX]/derivatives/
```

### Annotation 분석
```bash
head -5 /storage/connectome/kimbo/[ds00XXXX]/annotation/*.csv
wc -l /storage/connectome/kimbo/[ds00XXXX]/annotation/*.csv
```

### JSON 메타데이터
```bash
cat /storage/connectome/kimbo/[ds00XXXX]/dataset_description.json
cat /storage/connectome/kimbo/[ds00XXXX]/sub-01/func/*bold.json | head -50
```

---

## 주의사항

### 시간 단위 차이 (가장 중요!)

| 데이터셋 | onset 단위 | TR |
|---------|-----------|-----|
| ds005345 (LPP 7T) | **밀리초 (ms)** | 1000ms |
| ds003643 (LPP) | 초 (s) | 2000ms |
| ds002345 (Narratives) | 초 (s) | 1500ms |
| ds004592 (SONG) | 초 (s) | 1000ms |
| ds000113 (Forrest Gump) | 초 (s) | 2000ms |
| ds003020 (UT Austin) | 초 (s) | 2000ms |

### intensity 특이값

- ds005345: `-300` = 무음 마커 (필터링 필요)
- 다른 데이터셋: 확인 필요

### 품사(POS) 태그셋

- 언어별로 다름 (Universal POS vs 언어 특화)
- 중국어: 특수 태그 존재

### Coverage 특이사항

- ds000113 (Forrest Gump 7T): **Partial brain coverage** (청각 피질 중심, 상부 뇌 없음)
- ds005345 (LPP 7T): Whole brain coverage

### 연령 형식 차이

- ds000113: **범위로 기록** (예: "20-25", "30-35") → 정확한 regression 불가, classification으로 변환 필요
- 대부분 데이터셋: 정수/실수로 기록

### Datalad 다운로드 상태 확인

일부 데이터셋은 datalad로 관리되어 부분 다운로드 가능:
```bash
# 다운로드 상태 확인
cd /storage/connectome/kimbo/[ds00XXXX]
datalad status

# 나머지 데이터 다운로드
datalad get sub-*/ses-*/func/*bold.nii.gz
```

**현재 부분 다운로드 상태:**
- ds000113: 6/20 subjects (ses-forrestgump만 필요시 나머지 다운로드)

---

## 완료 후

- [ ] 보고서 최종 검토
- [ ] DATASETS.md 커밋
- [ ] beacon-notes 커밋
- [ ] Dataset Class 구현 시작 (별도 작업)

---

## 작성 완료된 종합 보고서

| 데이터셋 | 파일명 | 작성일 |
|---------|--------|--------|
| ds005345 (LPP Multi-talker 7T) | `lpp-multitalker-7t-comprehensive-report.md` | 2026-01-06 |
| ds000113 (Forrest Gump 7T) | `forrest-gump-7t-comprehensive-report.md` | 2026-01-06 |
| ds003020 (UT Austin NL) | `utaustin-nl-ds003020-comprehensive-report.md` | 2026-01-06 |

---

> **작성일**: 2026-01-06
> **최종 수정**: 2026-01-06
> **목적**: BEACON 데이터셋 문서화 표준화
