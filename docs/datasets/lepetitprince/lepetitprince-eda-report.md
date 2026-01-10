# Le Petit Prince Dataset - EDA Report

> 작성일: 2026-01-02
> 목적: BEACON 벤치마크용 데이터셋 이해 및 Task 정의

---

## 1. 데이터셋 개요

| 항목 | 값 |
|------|-----|
| **OpenNeuro ID** | ds003643 |
| **설명** | 다국어 오디오북(어린왕자)을 들으면서 수집한 fMRI |
| **피험자 수** | 112명 (CN: 35, EN: 49, FR: 28) |
| **TR** | 2.0s |
| **자극 길이** | ~92.6분 (9개 section) |
| **언어** | Chinese, English, French |

### 파일 위치

```
Raw fMRI:    /storage/connectome/kimbo/ds003643/
Derivatives: /storage/connectome/kimbo/ds003643/derivatives/
Annotation:  /storage/connectome/kimbo/ds003643/annotation/{CN,EN,FR}/
```

### Annotation 파일 목록 (EN 기준)

```
/storage/connectome/kimbo/ds003643/annotation/EN/
├── lppEN_prosody.csv              # 555,730 rows - f0, intensity
├── lppEN_word_information.csv     # 15,376 words - logfreq, pos, 구문복잡도
├── lppEN_word_embeddings_BERT.csv # 15,376 words × 768 dim
├── lppEN_word_embeddings_GloVe.csv# 15,376 words × 300 dim
├── lppEN_dependency.csv           # 17,364 relations - 의존 구문
├── lppEN_coreference.csv          # 5,360 mentions - 대명사 참조
├── lppEN_tree.csv                 # 1,499 trees - 구문 트리
└── lppEN_section{1-9}.TextGrid    # Praat 음성 정렬 파일
```

---

## 2. Participants 분석

### 2.1 기본 통계

| 항목 | 값 |
|------|-----|
| 총 N | 112 |
| 성별 분포 | F: 60, M: 52 (거의 균형) |
| 연령 범위 | 18-40세 |
| 연령 평균 | 21.6 ± 3.8세 |

### 2.2 언어별 분포

| 언어 | N | 비율 |
|------|---|------|
| Chinese (CN) | 35 | 31% |
| English (EN) | 49 | 44% |
| French (FR) | 28 | 25% |

### 2.3 Comprehension Quiz

- **문항 수**: 36문항
- **측정 대상**: CN과 EN만 (FR은 없음)
- **정답률 통계**:

| 언어 | N | Mean | Std | Min | Max |
|------|---|------|-----|-----|-----|
| CN | 35 | 86.0% | 7.8% | 66.7% | 97.2% |
| EN | 48 | 89.7% | 10.5% | 50.0% | 100% |

---

## 3. Annotation 상세 분석

---

### 3.1 Prosody (lppEN_prosody.csv)

#### 측정 방법
- **도구**: Praat 소프트웨어
- **해상도**: 10ms 간격
- **추출 feature**: f0 (기본주파수), intensity (강도)

#### 데이터 구조

| Column | 설명 | 단위 | 범위 |
|--------|------|------|------|
| time | 오디오 내 시간 | 초 (s) | 0 ~ 727 (section별 리셋) |
| f0 | 기본주파수 (pitch) | Hz | 0 ~ 369.5 |
| intensity | 음성 강도 | 정규화 값 | 0 ~ 0.55 |
| section | 오디오 섹션 번호 | 정수 | 1-9 |

#### EDA 결과

```
총 샘플 수: 555,730 (= 92.6분, 9개 section 합계)
각 section: 8.7분 ~ 12.1분

f0 (기본주파수):
  - 유효값(>0): 100%
  - Mean: 193.3 Hz, Std: 52.2 Hz
  - 해석: 여성 화자 (일반 여성 165-255 Hz)

intensity (강도):
  - 유효값(>0): 75%
  - 무음 구간: 25%
```

---

#### Feature 상세 설명

##### f0 (Fundamental Frequency, 기본주파수)

```
정의:
  성대(vocal cords)가 1초에 몇 번 진동하는지 = 목소리의 "높낮이" (pitch)

단위: Hz (헤르츠)
  - 100 Hz = 초당 100번 진동 = 낮은 목소리
  - 300 Hz = 초당 300번 진동 = 높은 목소리

측정 방법:
  - Praat의 autocorrelation 기반 pitch tracking
  - 10ms 윈도우로 추출

언어학적 의미:
  - 억양(intonation): 문장 끝 올림 → 질문 "정말?" ↗
  - 강세(stress): 중요 단어에서 pitch 상승
  - 감정(emotion): 흥분 → pitch 상승, 슬픔 → pitch 하강

뇌과학적 의미:
  - 청각 피질(auditory cortex)이 pitch 변화를 추적
  - 특히 우반구가 prosody 처리에 중요
  - fMRI로 pitch tracking 영역 식별 가능

예시 (Le Petit Prince 영어 화자):
  Time    f0(Hz)   해석
  0.13    110.3    낮은 시작
  0.14    244.6    갑자기 상승 (강조)
  0.15    239.4    유지
  ...
```

##### intensity (음성 강도)

```
정의:
  음성 신호의 진폭(amplitude) = 목소리의 "크기" (loudness)

단위:
  - 원래: dB (데시벨)
  - 이 데이터: 0-1로 정규화됨

측정 방법:
  - Praat의 RMS (Root Mean Square) energy
  - 10ms 윈도우로 추출

언어학적 의미:
  - 강조(emphasis): 중요 단어 → intensity 증가
  - 휴지(pause): 쉼표/마침표 → intensity = 0
  - 속삭임 vs 외침

뇌과학적 의미:
  - 청각 피질의 gain control 메커니즘 반영
  - 주의(attention)와 관련: 중요한 소리에 더 반응
  - intensity 변화 → 청각 피질 활동 변화

예시:
  Time    intensity   해석
  0.01    0.00        무음 (시작 전)
  0.13    0.01        말 시작 (작은 소리)
  0.16    0.15        본격적인 발화
  ...
```

---

### 3.2 Word Information (lppEN_word_information.csv)

#### 측정 방법
- **Forced Alignment**: Gentle 소프트웨어 (음성-텍스트 시간 정렬)
- **품사 태깅**: spaCy NLP 라이브러리
- **단어 빈도**: SUBTLEX-US corpus 기반

#### 데이터 구조

| Column | 설명 | 예시 |
|--------|------|------|
| word | 원형 단어 | "magnificent" |
| lemma | 기본형 | "magnificent" |
| onset | 단어 시작 시간 (초) | 2.851 |
| offset | 단어 끝 시간 (초) | 3.723 |
| logfreq | 단어 빈도 로그값 | 2.87 |
| pos | 품사 태그 | "ADJ" |
| section | 섹션 번호 | 1 |
| top_down | 구문 복잡도 (Top-Down) | 1-6 |
| bottom_up | 구문 복잡도 (Bottom-Up) | 1-24 |
| left_corner | 구문 복잡도 (Left-Corner) | 1-5 |

#### EDA 결과

```
총 단어 수: 15,376개
평균 단어 길이: 0.36초

logfreq 통계:
  - 범위: -6.90 ~ 11.12
  - Mean: 6.82, Std: 2.71

품사 분포 (상위 5):
  - VERB: 2,341 (15.2%)
  - NOUN: 2,313 (15.0%)
  - PRON: 2,120 (13.8%)
  - DET:  2,081 (13.5%)
  - ADP:  1,294 (8.4%)
```

---

#### Feature 상세 설명

##### logfreq (단어 빈도)

```
정의:
  log10(단어가 대규모 코퍼스에서 등장한 횟수)
  = 단어가 얼마나 "흔한지"의 척도

데이터 소스: SUBTLEX-US
  - 미국 영화 자막 5100만 단어 기반
  - 실제 구어체 빈도 반영

값 해석:
  - 높을수록 → 흔한 단어
  - 낮을수록 → 드문 단어

예시:
  단어           logfreq   해석
  "the"          11.12     가장 흔한 단어
  "is"           10.05     매우 흔함
  "picture"       4.62     보통
  "magnificent"   2.87     드문 편
  "lamplighters" -3.74     매우 드문 (어린왕자 특유)

뇌과학적 의미 (핵심!):
  - 드문 단어 → 어휘 접근(lexical access) 비용 증가
  - 드문 단어 → 뇌 반응 증가 (특히 N400 ERP)
  - 좌측 측두엽(temporal lobe)이 단어 빈도에 민감

BFM 평가 의미:
  - 모델이 logfreq를 예측 → 뇌의 어휘 처리 시스템 포착
  - 언어 모델(GPT 등)의 뇌 정렬 평가에 사용
```

##### pos (Part-of-Speech, 품사)

```
정의:
  단어의 문법적 범주 (명사, 동사, 형용사 등)

태그 체계: Universal POS tags (spaCy)

주요 태그:
  NOUN  - 명사 (book, prince)
  VERB  - 동사 (saw, said)
  ADJ   - 형용사 (beautiful, small)
  ADV   - 부사 (quickly, very)
  PRON  - 대명사 (I, he, it)
  DET   - 관사 (the, a)
  ADP   - 전치사 (in, on, at)
  AUX   - 조동사 (was, have)
  CCONJ - 접속사 (and, but)
  PART  - 불변화사 (to, not)

뇌과학적 의미:
  - 품사별로 다른 뇌 영역 활성화
  - 명사 vs 동사: 각각 다른 처리 경로
  - 문법적 처리 영역 (Broca's area) 관련

BFM 평가 의미:
  - 품사 분류 → 모델이 문법 범주를 구분하는지
  - 다중 클래스 분류 문제 (10+ 클래스)
```

##### 구문 복잡도 (top_down, bottom_up, left_corner)

```
정의:
  문장의 구문 구조를 처리하는 데 필요한 "인지적 부담"
  = 해당 단어 시점에서 얼마나 많은 구문 정보를 유지해야 하는지

세 가지 파싱 전략:

1. top_down (하향식)
   - 문장 전체 구조에서 시작 → 세부로 내려감
   - 높은 값 = 상위 구조 예측이 많이 필요
   - 범위: 1-6

2. bottom_up (상향식)
   - 개별 단어에서 시작 → 상위 구조로 올라감
   - 높은 값 = 많은 구조를 "쌓아야" 함
   - 범위: 1-24 (가장 변동 큼)

3. left_corner (좌측 코너)
   - top_down + bottom_up 혼합 전략
   - 인간의 실제 처리와 가장 유사
   - 범위: 1-5

예시:
  "The boy who the girl saw laughed"
           ↑
  이 시점에서 bottom_up 값 높음 (관계절 처리 중)

뇌과학적 의미:
  - 구문 복잡도 ↑ → 좌측 전두엽(Broca) 활동 ↑
  - Working memory 부하 반영
  - 문장 처리 난이도의 객관적 측정

BFM 평가 의미:
  - 모델이 구문 처리 부담을 예측 → 언어 처리 심층 이해
  - 단순 단어 빈도보다 더 높은 수준의 언어 처리
```

---

### 3.3 Word Embeddings

#### 3.3.1 BERT Embeddings (lppEN_word_embeddings_BERT.csv)

```
정의:
  BERT (Bidirectional Encoder Representations from Transformers)가
  각 단어에 대해 출력하는 768차원 벡터

특징:
  - Contextual: 같은 단어도 문맥에 따라 다른 벡터
  - "bank"(은행) vs "bank"(강둑) → 다른 임베딩

데이터 구조:
  - 15,376 words × 768 dimensions
  - 각 행: [word, BERT_vector_as_string]

측정 방법:
  - BERT-base 모델 (12 layers, 768 hidden)
  - 마지막 레이어 출력 사용 (추정)

뇌과학적 의미 (매우 중요!):
  - BERT 임베딩과 fMRI 활동의 상관 = "semantic alignment"
  - 언어 모델이 뇌의 의미 표상과 얼마나 유사한지
  - 2020년대 핫한 연구 분야:
    * Schrimpf et al. (2021): GPT-2가 언어 영역과 가장 잘 맞음
    * Caucheteux & King (2022): 레이어별로 뇌 영역 다르게 매칭

BFM 평가 의미:
  - BFM이 BERT 임베딩을 예측 → 뇌가 문맥적 의미를 인코딩
  - 768차원 → 차원 축소(PCA) 후 사용 권장
  - 또는 CKA/RSA로 표상 유사도 비교
```

#### 3.3.2 GloVe Embeddings (lppEN_word_embeddings_GloVe.csv)

```
정의:
  GloVe (Global Vectors for Word Representation)
  = 정적(static) 단어 임베딩

특징:
  - Non-contextual: 같은 단어는 항상 같은 벡터
  - 단어 동시출현(co-occurrence) 통계 기반

데이터 구조:
  - 15,376 words × 300 dimensions

BERT vs GloVe 비교:
  | 특성 | BERT | GloVe |
  |------|------|-------|
  | 문맥 반영 | O | X |
  | 차원 | 768 | 300 |
  | 학습 방법 | Transformer | 동시출현 행렬 |
  | 동음이의어 | 구분 가능 | 구분 불가 |

뇌과학적 의미:
  - BERT vs GloVe 비교 → 뇌가 문맥을 얼마나 사용하는지
  - GloVe가 더 잘 맞으면 → 뇌가 정적 의미 사용
  - BERT가 더 잘 맞으면 → 뇌가 문맥적 의미 사용

BFM 평가 의미:
  - BERT보다 단순한 baseline
  - 300차원으로 더 다루기 쉬움
```

---

### 3.4 Dependency Structure (lppEN_dependency.csv)

```
정의:
  문장 내 단어들 간의 문법적 관계
  = "어떤 단어가 어떤 단어에 의존하는가"

데이터 구조:
  - 17,364 dependency relations
  - 형식: relation(head-idx, dependent-idx)

예시:
  "I saw a magnificent picture"

  nsubj(saw-2, I-1)        # I는 saw의 주어
  root(ROOT-0, saw-2)      # saw가 문장의 핵심
  det(picture-5, a-3)      # a는 picture의 관사
  amod(picture-5, magnificent-4)  # magnificent는 picture 수식
  dobj(saw-2, picture-5)   # picture는 saw의 목적어

주요 관계 유형:
  nsubj  - 명사 주어
  dobj   - 직접 목적어
  amod   - 형용사 수식어
  det    - 관사
  prep   - 전치사
  advmod - 부사 수식어

뇌과학적 의미:
  - 의존 거리(dependency distance) ↑ → 처리 부담 ↑
  - 장거리 의존 → working memory 필요
  - Broca 영역이 의존 관계 처리에 관여

BFM 평가 의미:
  - 의존 거리/유형 예측 → 구문 처리 깊이 평가
  - 복잡한 전처리 필요 (relation 파싱)
```

---

### 3.5 Coreference (lppEN_coreference.csv)

```
정의:
  대명사가 어떤 명사를 가리키는지
  = "he"가 "the prince"를 지칭한다는 관계

데이터 구조:
  - 5,360 mentions
  - 형식: T{id} Mention {start} {end} {text}

예시:
  T1  Mention 10 11  i         # 첫 번째 "i"
  T4  Mention 30 31  i         # 두 번째 "i" (같은 화자)
  T10 Mention 119 121 it       # "it" → 앞의 "picture" 지칭

뇌과학적 의미:
  - 대명사 해소(anaphora resolution) = 언어 이해의 핵심
  - 대명사 등장 시점에서 뇌가 선행사를 "재활성화"
  - 특히 precuneus, angular gyrus 관여

BFM 평가 의미:
  - 대명사-선행사 거리 예측
  - 참조 관계 추적 능력 평가
  - 고난이도 언어 처리 task
```

---

### 3.6 Parse Trees (lppEN_tree.csv)

```
정의:
  문장의 계층적 구문 구조
  = 단어들이 어떻게 구(phrase)를 이루고, 구가 어떻게 문장을 이루는지

데이터 구조:
  - 1,499 parse trees (문장 수)
  - 형식: 괄호 표기법 (Penn Treebank style)

예시:
  "I saw a picture"

  (S
    (NP (PRP I))
    (VP (VBD saw)
        (NP (DT a) (NN picture))))

  S = Sentence
  NP = Noun Phrase
  VP = Verb Phrase
  PRP = Personal Pronoun
  VBD = Verb Past Tense
  DT = Determiner
  NN = Noun

뇌과학적 의미:
  - 구문 트리 깊이 → 처리 복잡도
  - 계층적 구조 처리 = 인간 언어의 핵심 특성
  - Broca 영역이 계층 구조에 민감

BFM 평가 의미:
  - 트리 깊이, 분기 수 등을 feature로 추출 가능
  - 복잡한 전처리 필요
```

---

## 4. fMRI 데이터 구조

### 4.1 Derivatives 구조

```
/storage/connectome/kimbo/ds003643/derivatives/
├── sub-CN001/func/
│   ├── sub-CN001_task-lppCN_run-04_space-MNIColin27_desc-preproc_bold.nii.gz
│   └── ... (run-04 ~ run-12)
├── sub-EN057/func/
│   └── sub-EN057_task-lppEN_run-01_space-MNIColin27_desc-preproc_bold.nii.gz
└── ...
```

### 4.2 fMRI 파라미터

| 파라미터 | 값 |
|---------|-----|
| TR | 2.0s |
| 공간 해상도 | MNIColin27 (2mm) |
| 전처리 | 완료 (OpenNeuro 제공) |

### 4.3 시간 정렬 필요사항

```
Prosody (10ms) → fMRI (2000ms) 변환:
  1. TR 단위로 집계 (mean/max)
  2. HRF convolution (5초 지연 보정)

Word features → fMRI 변환:
  1. 단어 onset 시간 → 해당 TR 찾기
  2. TR당 여러 단어 → 집계 (mean)
  3. HRF convolution

Embeddings → fMRI 변환:
  1. 단어별 768/300차원 벡터
  2. TR당 평균
  3. 차원 축소 (PCA → 50-100차원)
  4. HRF convolution
```

---

## 5. 가능한 모든 BEACON Tasks

---

### 5.1 Demographic Tasks (인구통계)

#### BM-SEX (성별 분류)

| 항목 | 내용 |
|------|------|
| **Target** | 성별 (M/F) |
| **Type** | Scalar Classification |
| **Input** | fMRI temporal mean |
| **N** | 112 (F: 60, M: 52) |
| **Metric** | Accuracy, Balanced Accuracy, AUC |
| **난이도** | Easy |

**과학적 의미**: 뇌 구조/기능의 성차를 모델이 포착하는지

---

#### BM-AGE (연령 예측)

| 항목 | 내용 |
|------|------|
| **Target** | 연령 (18-40) |
| **Type** | Scalar Regression |
| **Input** | fMRI temporal mean |
| **N** | 112 |
| **Metric** | MAE, Correlation |
| **난이도** | Medium |

**과학적 의미**: 뇌 노화 지표를 모델이 포착하는지

---

#### BM-COMPREHENSION (이해도 예측)

| 항목 | 내용 |
|------|------|
| **Target** | Quiz 정답률 (50-100%) |
| **Type** | Scalar Regression |
| **Input** | fMRI temporal mean |
| **N** | 83 (FR 제외) |
| **Metric** | Correlation, MAE |
| **난이도** | Hard |

**과학적 의미**: 개인의 언어 이해력 차이가 fMRI에 반영되는지

---

### 5.2 Prosody Tasks (운율)

#### BM-PROSODY-F0 (기본주파수 예측)

| 항목 | 내용 |
|------|------|
| **Target** | f0 (Hz) - TR 단위 평균 |
| **Type** | Timeseries Regression |
| **Input** | fMRI timeseries |
| **HRF** | SPM canonical (shift 5s or convolve) |
| **Metric** | Pearson correlation |
| **난이도** | Medium |

**과학적 의미**:
- 청각 피질이 pitch 변화를 추적하는지
- Low-level auditory processing 평가

**전처리**:
```python
# 10ms → 2s TR
prosody_per_tr = df.groupby(df['time'] // 2.0)['f0'].mean()
```

---

#### BM-PROSODY-INTENSITY (강도 예측)

| 항목 | 내용 |
|------|------|
| **Target** | intensity - TR 단위 평균 |
| **Type** | Timeseries Regression |
| **Input** | fMRI timeseries |
| **HRF** | SPM canonical |
| **Metric** | Pearson correlation |
| **난이도** | Medium |

**과학적 의미**: 주의(attention)와 관련된 청각 처리

---

### 5.3 Lexical Tasks (어휘)

#### BM-LOGFREQ (단어 빈도 예측)

| 항목 | 내용 |
|------|------|
| **Target** | logfreq (-7 ~ 11) - TR 단위 평균 |
| **Type** | Timeseries Regression |
| **Input** | fMRI timeseries |
| **HRF** | SPM canonical |
| **Metric** | Pearson correlation |
| **난이도** | Hard |

**과학적 의미**:
- 뇌가 어휘 빈도를 implicit하게 추적하는지
- 좌측 측두엽의 lexical access 과정

**전처리**:
```python
# 단어 onset → TR 매핑
word_df['tr'] = (word_df['onset'] // 2.0).astype(int)
logfreq_per_tr = word_df.groupby('tr')['logfreq'].mean()
```

---

#### BM-POS (품사 분류)

| 항목 | 내용 |
|------|------|
| **Target** | 품사 태그 (10+ classes) |
| **Type** | Timeseries Classification |
| **Input** | fMRI timeseries |
| **Classes** | NOUN, VERB, ADJ, ADV, PRON, DET, ADP, ... |
| **Metric** | Accuracy, F1-macro |
| **난이도** | Very Hard |

**과학적 의미**: 뇌가 문법 범주를 구분하는지

---

### 5.4 Syntactic Tasks (구문)

#### BM-SYNTAX-TOPDOWN (Top-Down 복잡도)

| 항목 | 내용 |
|------|------|
| **Target** | top_down (1-6) |
| **Type** | Timeseries Regression |
| **Input** | fMRI timeseries |
| **HRF** | SPM canonical |
| **Metric** | Correlation |
| **난이도** | Hard |

**과학적 의미**: 하향식 구문 예측 부담을 뇌가 반영하는지

---

#### BM-SYNTAX-BOTTOMUP (Bottom-Up 복잡도)

| 항목 | 내용 |
|------|------|
| **Target** | bottom_up (1-24) |
| **Type** | Timeseries Regression |
| **Input** | fMRI timeseries |
| **HRF** | SPM canonical |
| **Metric** | Correlation |
| **난이도** | Hard |

**과학적 의미**: 상향식 구문 통합 부담을 뇌가 반영하는지

---

#### BM-SYNTAX-LEFTCORNER (Left-Corner 복잡도)

| 항목 | 내용 |
|------|------|
| **Target** | left_corner (1-5) |
| **Type** | Timeseries Regression |
| **Input** | fMRI timeseries |
| **HRF** | SPM canonical |
| **Metric** | Correlation |
| **난이도** | Hard |

**과학적 의미**: 인간 구문 처리와 가장 유사한 전략

---

### 5.5 Semantic Tasks (의미)

#### BM-SEMANTIC-BERT (BERT 임베딩 예측)

| 항목 | 내용 |
|------|------|
| **Target** | BERT 768-dim → PCA 50-dim |
| **Type** | Timeseries Regression (multivariate) |
| **Input** | fMRI timeseries |
| **HRF** | SPM canonical |
| **Metric** | Correlation, CKA, RSA |
| **난이도** | Very Hard |

**과학적 의미**:
- 뇌가 문맥적 의미를 인코딩하는지
- LLM-Brain alignment 평가의 핵심!

**전처리**:
```python
# 768-dim → 50-dim PCA
from sklearn.decomposition import PCA
pca = PCA(n_components=50)
bert_reduced = pca.fit_transform(bert_embeddings)
```

---

#### BM-SEMANTIC-GLOVE (GloVe 임베딩 예측)

| 항목 | 내용 |
|------|------|
| **Target** | GloVe 300-dim → PCA 50-dim |
| **Type** | Timeseries Regression (multivariate) |
| **Input** | fMRI timeseries |
| **HRF** | SPM canonical |
| **Metric** | Correlation, CKA, RSA |
| **난이도** | Hard |

**과학적 의미**:
- 정적 의미 표상 vs 문맥적 의미 표상 비교
- BERT와 GloVe 중 뇌에 더 가까운 것은?

---

### 5.6 Discourse Tasks (담화)

#### BM-COREFERENCE (대명사 참조 예측)

| 항목 | 내용 |
|------|------|
| **Target** | 참조 거리 (단어 수) |
| **Type** | Timeseries Regression |
| **Input** | fMRI timeseries (대명사 시점) |
| **Metric** | Correlation |
| **난이도** | Very Hard |

**과학적 의미**: 뇌가 대명사 해소를 어떻게 처리하는지

**전처리 필요**:
- coreference 파일에서 대명사-선행사 쌍 추출
- 참조 거리 계산

---

#### BM-DEPENDENCY-DISTANCE (의존 거리 예측)

| 항목 | 내용 |
|------|------|
| **Target** | 의존 관계 거리 (단어 수) |
| **Type** | Timeseries Regression |
| **Input** | fMRI timeseries |
| **Metric** | Correlation |
| **난이도** | Very Hard |

**과학적 의미**: 장거리 의존 관계 처리 시 working memory 부하

**전처리 필요**:
- dependency 파일에서 head-dependent 거리 계산

---

## 6. Task 우선순위 및 범주화

### 6.1 전체 Task 요약표

| 우선순위 | Task ID | Target | Type | 난이도 | 전처리 복잡도 | 과학적 가치 |
|----------|---------|--------|------|--------|--------------|-------------|
| 1 | BM-SEX | 성별 | Scalar | Easy | Low | Medium |
| 2 | BM-PROSODY-F0 | f0 | Timeseries | Medium | Low | High |
| 3 | BM-PROSODY-INTENSITY | intensity | Timeseries | Medium | Low | Medium |
| 4 | BM-LOGFREQ | 단어빈도 | Timeseries | Hard | Medium | High |
| 5 | BM-SEMANTIC-BERT | BERT 임베딩 | Timeseries | Very Hard | High | Very High |
| 6 | BM-SEMANTIC-GLOVE | GloVe 임베딩 | Timeseries | Hard | Medium | High |
| 7 | BM-SYNTAX-BOTTOMUP | 구문복잡도 | Timeseries | Hard | Medium | High |
| 8 | BM-SYNTAX-LEFTCORNER | 구문복잡도 | Timeseries | Hard | Medium | High |
| 9 | BM-SYNTAX-TOPDOWN | 구문복잡도 | Timeseries | Hard | Medium | Medium |
| 10 | BM-COMPREHENSION | 이해도 | Scalar | Hard | Low | High |
| 11 | BM-AGE | 연령 | Scalar | Medium | Low | Low |
| 12 | BM-POS | 품사 | Timeseries | Very Hard | Medium | Medium |
| 13 | BM-COREFERENCE | 참조거리 | Timeseries | Very Hard | Very High | Medium |
| 14 | BM-DEPENDENCY | 의존거리 | Timeseries | Very Hard | Very High | Medium |

### 6.2 범주별 분류

#### By Task Type

| Type | Tasks |
|------|-------|
| **Scalar** | BM-SEX, BM-AGE, BM-COMPREHENSION |
| **Timeseries** | BM-PROSODY-*, BM-LOGFREQ, BM-SYNTAX-*, BM-SEMANTIC-*, BM-POS, BM-COREFERENCE, BM-DEPENDENCY |
| **Event** | (없음 - 이 데이터셋에는 event boundary 없음) |

#### By Cognitive Level

| Level | Tasks | 설명 |
|-------|-------|------|
| **Low-level (Acoustic)** | BM-PROSODY-F0, BM-PROSODY-INTENSITY | 청각 신호 처리 |
| **Lexical** | BM-LOGFREQ, BM-POS | 단어 수준 처리 |
| **Syntactic** | BM-SYNTAX-* | 문장 구조 처리 |
| **Semantic** | BM-SEMANTIC-BERT, BM-SEMANTIC-GLOVE | 의미 표상 |
| **Discourse** | BM-COREFERENCE, BM-DEPENDENCY | 문장 간 관계 |
| **Individual Difference** | BM-SEX, BM-AGE, BM-COMPREHENSION | 개인차 |

#### By 난이도

| 난이도 | Tasks | 특징 |
|--------|-------|------|
| **Easy** | BM-SEX | 바로 사용 가능 |
| **Medium** | BM-AGE, BM-PROSODY-* | 간단한 전처리 |
| **Hard** | BM-LOGFREQ, BM-SYNTAX-*, BM-SEMANTIC-GLOVE, BM-COMPREHENSION | HRF + 시간 정렬 필요 |
| **Very Hard** | BM-SEMANTIC-BERT, BM-POS, BM-COREFERENCE, BM-DEPENDENCY | 복잡한 전처리 + 고차원 |

### 6.3 권장 구현 순서

```
Phase 1 (바로 시작):
  1. BM-SEX (baseline, 1시간)
  2. BM-PROSODY-F0 (핵심, 2시간)
  3. BM-PROSODY-INTENSITY (F0과 함께, 30분)

Phase 2 (전처리 후):
  4. BM-LOGFREQ (언어 처리 기본, 2시간)
  5. BM-SYNTAX-BOTTOMUP (구문 처리, 2시간)

Phase 3 (고급):
  6. BM-SEMANTIC-GLOVE (의미 처리, 3시간)
  7. BM-SEMANTIC-BERT (LLM alignment, 4시간)

Phase 4 (선택):
  8. BM-COMPREHENSION (개인차)
  9. BM-COREFERENCE (담화 처리)
```

---

## 7. 요약

Le Petit Prince는 **다국어 청각 자극**에 대한 **가장 풍부한 annotation**을 가진 데이터셋:

### 강점
- 14개 이상의 Task 정의 가능
- Low-level(prosody) → High-level(semantics) 전 범위 커버
- BERT/GloVe 임베딩으로 LLM-Brain alignment 연구 가능
- 3개 언어로 cross-lingual 연구 가능

### 약점
- TR=2s로 시간 해상도 낮음
- FR은 comprehension 데이터 없음
- Event boundary 정보 없음 (Event task 불가)

### 핵심 Task
```
1위: BM-SEMANTIC-BERT  (과학적 가치 최고)
2위: BM-PROSODY-F0     (구현 용이 + 가치 높음)
3위: BM-LOGFREQ        (언어 처리 핵심)
```

---

#beacon #lepetitprince #eda #prosody #semantics #bert #naturalistic #2026-01-02
