# Cursor 파일들과 기능 완전 정리

> `.cursorrules`, `.cursorignore`, Chat, Agent, Composer가 뭔지 쉽게 설명

---

## 📁 세 가지 파일의 역할

### 1. `.cursorrules` (19KB) - "코딩 규칙서"

#### 🎯 역할
**AI에게 "이 프로젝트는 이렇게 코딩해!"라고 알려주는 규칙서**

#### 🔧 작동 방식
```
당신이 코드 작성 요청
    ↓
Cursor AI가 .cursorrules 파일 읽기
    ↓
규칙에 따라 코드 생성/수정
```

**예시:**
```
당신: "새 Dataset 만들어줘"
AI: [.cursorrules 읽음]
    → "알겠습니다! Registry 데코레이터 필요하고, 
       BaseDataset 상속하고, Path 사용해야 하는군요!"
    → 규칙에 맞는 코드 생성
```

#### ❓ 왜 만들었나?
- **일관성**: 모든 코드가 같은 패턴으로 작성됨
- **실수 방지**: "Registry 데코레이터 깜빡했네요" 같은 실수 예방
- **학습**: 새로 합류한 개발자도 규칙만 보면 이해 가능
- **시간 절약**: 매번 설명 안 해도 됨

**실제 효과:**
```
❌ .cursorrules 없을 때:
당신: "새 Dataset 만들어줘"
AI: [일반적인 Python 코드 생성]
    → Registry 데코레이터 누락
    → 문자열 경로 사용
    → 타입 힌트 없음

✅ .cursorrules 있을 때:
당신: "새 Dataset 만들어줘"
AI: [.cursorrules 참고]
    → Registry 데코레이터 자동 추가
    → pathlib.Path 사용
    → 모든 함수에 타입 힌트
```

---

### 2. `.cursorignore` (826 bytes) - "제외 목록"

#### 🎯 역할
**"이 파일들은 AI에게 보여주지 마!"라고 지정하는 목록**

#### 🔧 작동 방식
```
Cursor AI가 컨텍스트 수집
    ↓
.cursorignore 파일 확인
    ↓
제외 목록에 있는 파일 무시
    ↓
나머지 파일만 AI에게 제공
```

**예시:**
```
.cursorignore에 "results/" 있음
    ↓
당신이 Chat에서 질문
    ↓
AI는 results/ 폴더는 무시하고 다른 파일만 봄
    ↓
대용량 결과 파일 때문에 느려지지 않음!
```

#### ❓ 왜 만들었나?
- **속도**: 대용량 파일(nii.gz, .pt 등) 제외 → 빠른 응답
- **비용**: 불필요한 파일 포함 안 함 → 토큰 절약
- **정확성**: 중요한 코드만 보여줌 → 더 나은 답변

**실제 효과:**
```
❌ .cursorignore 없을 때:
- results/*.yaml (100개 파일, 수백 MB)
- *.nii.gz (GB 단위)
- __pycache__/ (수천 개 파일)
→ 모두 AI 컨텍스트에 포함
→ 느리고, 비용 많이 듦

✅ .cursorignore 있을 때:
- 중요 코드만 포함 (beacon/ 폴더)
- 결과 파일, 캐시, 빌드 파일 제외
→ 빠르고, 저렴하고, 정확함
```

---

### 3. `CURSOR_SETUP.md` - "사용 설명서"

#### 🎯 역할
**"Cursor를 이 프로젝트에서 어떻게 써야 할까?" 가이드**

#### 🔧 작동 방식
**AI가 읽지 않음!** 사람이 읽는 문서입니다.

**사용 시나리오:**
```
당신: "Cursor 처음 써보는데..."
    ↓
CURSOR_SETUP.md 읽음
    ↓
"아! Cmd+L이 Chat이고, Cmd+I가 Composer구나!"
    ↓
실제로 사용해봄
```

#### ❓ 왜 만들었나?
- **학습**: Cursor 기능 빠르게 이해
- **레퍼런스**: 단축키, 사용법 찾아보기
- **모범 사례**: "이렇게 쓰면 좋아요" 예시

---

## 🤖 Cursor 세 가지 모드 비교

### 1. Chat (Cmd/Ctrl + L) - "대화형 조수"

#### 뭐하는 거?
**AI와 채팅하면서 코드 질문하고 답변받기**

#### 언제 쓰나?
- ✅ 코드 이해하고 싶을 때
- ✅ 버그 원인 물어볼 때
- ✅ "이게 뭐하는 코드야?" 질문
- ✅ 간단한 코드 수정/개선

#### 작동 방식:
```
당신: "ROIExtractor는 어떻게 작동하나요?"
    ↓
AI: [코드 읽고 분석]
    → "ROIExtractor는 fMRI 데이터를 ROI로 변환합니다. 
       Schaefer 400 + Tian 50 = 450개 ROI를 추출하고..."
    → 관련 코드 인용해서 설명
```

#### 실제 예시:
```
당신: [Cmd+L] "Registry 데코레이터 왜 필요한가요?"
AI: ".cursorrules를 보니... Registry는 CLI에서 컴포넌트를 
     찾기 위해 필요합니다. 없으면 beacon list 명령에서 
     나타나지 않아요."
```

---

### 2. Agent (Cmd/Ctrl + Shift + A) - "자율 작업자"

#### 뭐하는 거?
**AI가 여러 파일을 자동으로 읽고 수정하는 "작업자"**

#### 언제 쓰나?
- ✅ 여러 파일 동시 수정
- ✅ 복잡한 리팩토링 (예: 모든 파일 경로를 Path로 변경)
- ✅ 새 기능 추가 (여러 파일에 걸친 작업)
- ✅ 구조적 변경

#### 작동 방식:
```
당신: "모든 Dataset 클래스에서 문자열 경로를 Path로 바꿔줘"
    ↓
AI Agent: [자동으로 여러 파일 검색]
    → beacon/datasets/*.py 파일들 찾음
    → 각 파일 읽고 분석
    → 문자열 경로 → Path로 변경
    → 여러 파일 동시에 수정
    → 완료 보고
```

#### Chat vs Agent:
```
Chat (대화형):
당신: "이 파일 경로 바꿔줘"
AI: "네, 어떤 걸로 바꿀까요?"
당신: "Path로"
AI: [한 파일만 수정]

Agent (자율 작업):
당신: "모든 Dataset 파일에서 경로를 Path로 바꿔줘"
Agent: [자동으로 여러 파일 찾고, 읽고, 수정]
       → 5개 파일 한 번에 수정 완료!
```

---

### 3. Composer (Cmd/Ctrl + I) - "작곡가 모드"

#### 뭐하는 거?
**여러 파일을 동시에 편집하면서 코드 작성하는 "작곡가"**

#### 언제 쓰나?
- ✅ 새 컴포넌트 추가 (여러 파일 생성/수정)
- ✅ 기능 구현 (여러 파일에 걸친 작업)
- ✅ 템플릿 기반 생성
- ✅ 체계적인 코드 작성

#### 작동 방식:
```
당신: [Cmd+I]
입력: "NarrativesDataset 만들어줘. 
       LePetitPrinceDataset 참고하고, 
       BaseDataset 상속, Registry 등록 필수"
    ↓
Composer: [관련 파일들 읽음]
    → beacon/datasets/base.py (인터페이스 확인)
    → beacon/datasets/lepetitprince.py (템플릿 참고)
    → beacon/core/registry.py (Registry 확인)
    ↓
새 파일 생성: beacon/datasets/narratives.py
    → 모든 규칙 준수해서 코드 작성
    → 필요한 import 추가
    → 타입 힌트, docstring 모두 포함
```

#### Agent vs Composer:
```
Agent (자율 작업자):
- "이미 있는 코드 수정"에 특화
- 자동으로 파일 찾고 수정
- 복잡한 리팩토링

Composer (작곡가):
- "새 코드 작성"에 특화
- 여러 파일 동시에 보면서 작성
- 템플릿 기반 생성
- 구조적 코딩
```

---

## 🎯 실제 사용 시나리오

### 시나리오 1: 버그 발견

```
1. Chat (Cmd+L) 열기
   "이 에러 왜 나나요? [에러 메시지 붙여넣기]"
   
2. AI: "Registry 데코레이터가 없어서 발생했습니다."
   
3. Composer (Cmd+I) 열기
   "@Registry.register_dataset('my_dataset') 추가해줘"
   
4. 완료!
```

### 시나리오 2: 새 기능 추가

```
1. Chat (Cmd+L)으로 기존 코드 이해
   "ScalarTask는 어떻게 동작하나요?"
   
2. Composer (Cmd+I)로 새 Task 작성
   "TimeseriesTask 만들어줘. ScalarTask 참고하고,
    output_type은 'timeseries'로"
   
3. Agent (Cmd+Shift+A)로 전체 프로젝트 리팩토링
   "모든 Task에 primary_metric property 추가해줘"
```

### 시나리오 3: 코드 리뷰

```
1. Chat (Cmd+L)
   "이 코드가 .cursorrules를 준수하는지 확인해줘"
   
2. AI: "타입 힌트 누락, Path 사용 안 함, Registry 없음"
   
3. Composer (Cmd+I)
   "이 파일 수정해줘. 타입 힌트 추가, Path 사용, Registry 추가"
```

---

## 📊 비교표

| 기능 | 단축키 | 용도 | 특징 |
|------|--------|------|------|
| **Chat** | `Cmd+L` | 질문/답변 | 대화형, 간단한 수정 |
| **Composer** | `Cmd+I` | 새 코드 작성 | 여러 파일 보면서 작성 |
| **Agent** | `Cmd+Shift+A` | 리팩토링 | 자동 작업, 여러 파일 수정 |

---

## 💡 요약

### 파일들:
- **`.cursorrules`**: AI가 규칙대로 코딩하도록 가이드
- **`.cursorignore`**: 불필요한 파일 제외 (속도↑, 비용↓)
- **`CURSOR_SETUP.md`**: 사람이 읽는 사용 설명서

### 모드들:
- **Chat**: "이게 뭐야?" 질문하고 간단히 수정
- **Composer**: 새 코드 체계적으로 작성
- **Agent**: 여러 파일 자동으로 리팩토링

### 사용 흐름:
```
질문 → Chat으로 이해
새 코드 → Composer로 작성
리팩토링 → Agent로 자동화
```

---

**마지막 업데이트**: 2026-01-05

