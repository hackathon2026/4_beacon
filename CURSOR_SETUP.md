# Cursor 최적 활용 가이드 - BEACON 프로젝트

> Cursor를 BEACON 프로젝트에서 최대한 효율적으로 사용하는 방법

---

## 📁 파일 구조

```
beacon-benchmark/
├── .cursorrules          # ✅ 메인 규칙 파일 (이미 생성됨)
├── .cursorignore         # ✅ 컨텍스트에서 제외할 파일들
└── CURSOR_SETUP.md       # ✅ 이 가이드 (현재 파일)
```

---

## 🎯 1. 기본 설정 완료 항목

### ✅ 완료된 항목
- [x] `.cursorrules` 파일 생성 (프로젝트별 코딩 규칙)
- [x] `.cursorignore` 파일 생성 (대용량 파일 제외)

### 📝 추가 권장 사항

#### A. Cursor Settings에서 확인할 것들

1. **Context Rules**
   - `Cmd/Ctrl + ,` → Settings → Rules
   - `.cursorrules` 파일이 자동 인식되는지 확인

2. **Chat Context**
   - Settings → Features → "Use Codebase Index"
   - 활성화 시 전체 코드베이스 검색 가능

3. **Composer Mode**
   - `Cmd/Ctrl + I` 단축키 확인
   - 여러 파일 동시 편집에 유용

---

## 🔥 2. Cursor 핵심 기능 활용법

### A. Chat (Cmd/Ctrl + L)

**프로젝트 전체 컨텍스트 질문:**
```
"BEACON에서 새로운 Dataset을 추가하려면 어떻게 해야 하나요?"
"ROIExtractor는 어떻게 작동하나요?"
"Brain-JEPA 모델의 input_type은 무엇인가요?"
```

**코드 분석:**
```
"이 함수의 타입 힌트가 올바른지 확인해줘"
"에러 메시지 개선 방안을 제시해줘"
```

**디버깅:**
```
"Registry에 등록되지 않은 이유를 찾아줘"
"이 Task가 BaseTask의 모든 abstract method를 구현했는지 확인해줘"
```

### B. Composer (Cmd/Ctrl + I)

**여러 파일 동시 수정:**
```
"새로운 Dataset 클래스를 만들어줘: NarrativesDataset, 
 BaseDataset 상속, Registry 등록, Path 사용"
```

**리팩토링:**
```
"모든 Dataset 클래스에서 Path 사용하도록 변경해줘"
```

**새 기능 추가:**
```
"TimeseriesTask에 새로운 타겟 'surprisal' 추가해줘"
```

### C. Codebase Index (자동)

- Cursor가 코드베이스를 자동 인덱싱
- Chat에서 전체 프로젝트 참조 가능
- 설정: Settings → Features → "Use Codebase Index" ✅

---

## 📚 3. Notepads 활용 (선택적)

> Notepads: 프로젝트 전체에서 재사용 가능한 컨텍스트

### A. Notepad 생성 방법

1. `Cmd/Ctrl + Shift + P` → "Create Notepad"
2. 또는 사이드바에서 Notepads 아이콘 클릭

### B. BEACON 프로젝트에 유용한 Notepad 예시

#### Notepad 1: "아키텍처 개요"
```
BEACON 데이터 흐름:
Dataset → Preprocessor → Task → Model → Metrics → eval.yaml

Registry 패턴:
- 모든 컴포넌트는 @Registry.register_* 데코레이터 필수
- Base 클래스 상속 필수
- input_type 명시 (Models)

주요 Base 클래스:
- BaseDataset: __len__, __getitem__, get_subjects, modality, paradigm
- BaseTask: prepare_data, evaluate, output_type, target_complexity
- BaseModel: fit, predict, model_name, input_type
- BasePreprocessor: transform, name
```

#### Notepad 2: "프로젝트 경로 구조"
```
데이터 경로:
- Le Petit Prince: /storage/connectome/kimbo/ds003643/
- Narratives: /storage/connectome/kimbo/ds002345/
- Foundation Models: /scratch/connectome/kimbo/Brain-JEPA/, /scratch/connectome/kimbo/SwiFT_v2/

결과 저장:
- eval.yaml: results/ 디렉토리
- QC 리포트: results/qc/{dataset_name}/
```

#### Notepad 3: "코딩 스타일 체크리스트"
```
새 컴포넌트 추가 시:
1. Base 클래스 상속
2. Registry 데코레이터
3. 타입 힌트 모두 추가
4. Path 사용 (문자열 금지)
5. Docstring (Google style + Example)
6. 에러 메시지에 경로 포함
7. random_state=42 (평가 시)
```

---

## 🎨 4. 실전 사용 패턴

### 패턴 1: 새 Dataset 추가

**Chat에 질문:**
```
"LePetitPrinceDataset를 참고해서 NarrativesDataset를 만들어줘.
 BaseDataset 상속, Registry 등록, Path 사용 필수"
```

**Composer 사용:**
```
Cmd/Ctrl + I
"beacon/datasets/narratives.py 파일 생성:
 - BaseDataset 상속
 - @Registry.register_dataset('narratives')
 - Path 사용
 - 에러 메시지 명확히"
```

### 패턴 2: 버그 수정

**Chat으로 원인 파악:**
```
"이 에러가 왜 발생했나요? [에러 메시지 붙여넣기]"
"Registry에 등록되지 않은 이유를 찾아줘"
```

**Composer로 수정:**
```
Cmd/Ctrl + I
"이 파일에서 Registry 데코레이터 추가해줘"
```

### 패턴 3: 코드 리뷰

**Chat으로 검증:**
```
"이 코드가 .cursorrules를 준수하는지 확인해줘"
"타입 힌트가 모두 올바른지 확인해줘"
"에러 메시지를 개선해줘"
```

---

## 🚀 5. 고급 팁

### A. Keyboard Shortcuts

| 단축키 | 기능 | 사용 시기 |
|--------|------|-----------|
| `Cmd/Ctrl + L` | Chat 열기 | 코드 질문, 분석 |
| `Cmd/Ctrl + I` | Composer 열기 | 여러 파일 수정 |
| `Cmd/Ctrl + K` | Inline 편집 | 현재 위치 코드 수정 |
| `Cmd/Ctrl + Shift + P` | Command Palette | 모든 명령어 |
| `Tab` | 제안 수락 | 코드 자동완성 |

### B. Context 활용

1. **파일 선택 시 자동 컨텍스트**
   - 파일을 열면 Cursor가 자동으로 인식
   - Chat에서 "이 파일에서..."로 질문 가능

2. **여러 파일 선택**
   - `Cmd/Ctrl + Click`으로 여러 파일 선택
   - Composer에서 함께 편집 가능

3. **디렉토리 컨텍스트**
   - 디렉토리 우클릭 → "Add to Chat Context"
   - 해당 디렉토리 전체를 컨텍스트로 사용

### C. Codebase Search

**Chat에서 사용:**
```
"BEACON에서 ROI 추출 관련 코드를 모두 찾아줘"
"random_state를 사용하는 모든 위치를 찾아줘"
"BaseModel을 상속하는 모든 클래스를 찾아줘"
```

---

## 🐛 6. 문제 해결

### 문제: Cursor가 .cursorrules를 인식하지 않음

**해결:**
1. Cursor 재시작
2. Settings → Rules에서 `.cursorrules` 경로 확인
3. 파일이 프로젝트 루트에 있는지 확인

### 문제: 너무 많은 컨텍스트로 응답이 느림

**해결:**
1. `.cursorignore`에 불필요한 파일 추가
2. Chat에서 특정 파일/디렉토리만 선택
3. Settings → Context에서 "Max context size" 조정

### 문제: 타입 힌트가 제대로 제안되지 않음

**해결:**
1. Python extension 설치 확인
2. 프로젝트 루트에 `py.typed` 파일 확인
3. `mypy` 설정 확인 (pyproject.toml)

---

## 📖 7. BEACON 프로젝트별 최적화

### A. 자주 사용하는 Chat 프롬프트

```
# 새 컴포넌트 추가
"BEACON 아키텍처를 따라서 [컴포넌트명]을 만들어줘"

# 코드 검증
"이 코드가 BEACON 규칙을 준수하는지 확인해줘"

# 에러 디버깅
"[에러 메시지] - 이 에러의 원인과 해결 방법을 알려줘"

# 문서화
"이 함수에 Google style docstring 추가해줘, 예시 포함"
```

### B. 자주 사용하는 Composer 프롬프트

```
# 리팩토링
"모든 파일 경로를 pathlib.Path로 변경해줘"

# 타입 추가
"이 파일의 모든 함수에 타입 힌트 추가해줘"

# Registry 추가
"이 클래스에 Registry 데코레이터 추가해줘"
```

---

## ✅ 체크리스트

### 초기 설정
- [x] `.cursorrules` 파일 생성
- [x] `.cursorignore` 파일 생성
- [ ] Cursor Settings에서 "Use Codebase Index" 확인
- [ ] Notepads 설정 (선택적)

### 사용 습관
- [ ] Chat (`Cmd/Ctrl + L`) 자주 사용
- [ ] Composer (`Cmd/Ctrl + I`)로 여러 파일 편집
- [ ] `.cursorrules` 규칙 준수 확인
- [ ] 타입 힌트 항상 확인

---

## 🔗 참고 자료

- [Cursor 공식 문서](https://docs.cursor.com)
- [Cursor Rules 가이드](https://docs.cursor.com/context/rules)
- [BEACON README.md](README.md)
- [BEACON PRD](prd.md)

---

**마지막 업데이트**: 2026-01-05

