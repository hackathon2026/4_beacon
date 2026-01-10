# Le Petit Prince Task 전처리 방법론 (탑저널 근거)

> 작성일: 2026-01-03
> 목적: BEACON 벤치마크의 고급 task 전처리 파이프라인 근거 문서화

---

## 1. 핵심 근거 논문

### 1.1 Caucheteux & King (2022) - Communications Biology

**제목**: "Brains and algorithms partially converge in natural language processing"

**DOI**: https://doi.org/10.1038/s42003-022-03036-1

**핵심 기여**:
- 102명 대규모 fMRI/MEG 분석
- BERT, GPT-2 등 언어 모델과 뇌 활동 비교
- Linear encoding model로 brain-algorithm alignment 측정

**방법론 인용**:
> "To compute the similarity between a deep language model and the brain, we (1) fit a linear regression W from the model's activations X to predict brain responses Y and (2) evaluate this mapping with a correlation between the predicted and true brain responses to held-out sentences."

**전처리 도구**:
- scikit-learn, MNE-Python, nilearn, freesurfer
- Brodmann's Area atlas

---

### 1.2 Schrimpf et al. (2021) - PNAS

**제목**: "The neural architecture of language: Integrative modeling converges on predictive processing"

**DOI**: https://doi.org/10.1073/pnas.2105646118

**핵심 기여**:
- 43개 언어 모델 비교 (GPT-2가 최고 성능)
- fMRI, ECoG 데이터로 검증
- "Predictive processing" 원리 발견

**Embedding 추출 방법 (핵심!)**:
> "We extracted representations for all sentences used in human fMRI experiments from each model, selecting the representation of the **last word** in each sentence. For **multi-token words, we averaged** the representations across the composite tokens."

**fMRI 예측 방법**:
> "They then applied regression to generate predictions for blood-oxygen-level-dependent (BOLD) responses in each voxel and compared these predictions against the observed BOLD responses using Pearson correlation."

---

### 1.3 Li et al. (2022) - Scientific Data

**제목**: "Le Petit Prince multilingual naturalistic fMRI corpus"

**DOI**: https://doi.org/10.1038/s41597-022-01625-7

**핵심 기여**:
- Le Petit Prince 데이터셋 원본 논문
- 112명 (EN 49, CN 35, FR 28)
- BERT/GloVe embedding 제공

**Embedding 추출 방법**:
> "Static GloVe embeddings and contextualized BERT embeddings for each word (given its sentential context) in The Little Prince in the three languages were extracted using the **SpaCy package**."

> "Words that are divided into subwords by BERT used the **average embedding of the subwords**."

**제공 파일**:
- `lppEN_word_embeddings_GloVe.csv` (15,376 words × 300 dim)
- `lppEN_word_embeddings_BERT.csv` (15,376 words × 768 dim)

---

### 1.4 Brennan et al. (2016) - Cognition

**제목**: "Abstract linguistic structure correlates with temporal activity during naturalistic comprehension"

**핵심 기여**:
- 구문 복잡도 (node count, top-down, bottom-up) 정의
- HRF convolution 방법론
- Le Petit Prince 영어 데이터 사용

**HRF 방법**:
> "Complexity metrics were calculated at each word and then convolved with a canonical hemodynamic response function (HRF) to generate predicted BOLD time courses."

> "We used the standard SPM double-gamma function with a peak at 6 seconds."

---

## 2. Phase 3a: GloVe Embedding 전처리

### 2.1 파이프라인 개요

```
lppEN_word_embeddings_GloVe.csv (15,376 words × 300 dim)
    ↓ Step 1: CSV 파싱 (문자열 → numpy array)
(15,376, 300)
    ↓ Step 2: 단어 onset → TR 매핑
(n_TRs, 300) per section
    ↓ Step 3: TR당 평균 (여러 단어가 같은 TR)
(n_TRs, 300)
    ↓ Step 4: PCA 차원 축소
(n_TRs, 50)  # 또는 100
    ↓ Step 5: HRF convolution
(n_TRs, 50)
    ↓ Ready for training
```

### 2.2 Step 1: CSV 파싱

**파일 형식** (예상):
```csv
word,embedding
once,"[0.123, -0.456, 0.789, ...]"
upon,"[0.234, -0.567, 0.891, ...]"
...
```

**코드**:
```python
import pandas as pd
import numpy as np
import ast

def load_glove_embeddings(filepath):
    """GloVe embedding CSV 로드."""
    df = pd.read_csv(filepath)

    # embedding 컬럼이 문자열이면 파싱
    if isinstance(df['embedding'].iloc[0], str):
        embeddings = np.array([
            ast.literal_eval(emb) for emb in df['embedding']
        ])
    else:
        embeddings = df['embedding'].values

    return df['word'].values, embeddings  # (n_words,), (n_words, 300)
```

### 2.3 Step 2: 단어 → TR 매핑

**원리** (Li et al. 2022):
- 각 단어의 onset 시간을 해당 TR에 매핑
- word_information.csv의 onset 컬럼 사용

**코드**:
```python
def align_embeddings_to_trs(word_onsets, embeddings, section, n_trs, tr=2.0):
    """단어 embedding을 TR 단위로 정렬."""
    # 각 TR에 해당하는 단어들의 embedding 수집
    tr_embeddings = [[] for _ in range(n_trs)]

    for onset, emb in zip(word_onsets, embeddings):
        tr_idx = int(onset // tr)
        if 0 <= tr_idx < n_trs:
            tr_embeddings[tr_idx].append(emb)

    # TR당 평균 (Schrimpf et al. 2021 방식)
    aligned = np.zeros((n_trs, embeddings.shape[1]))
    for t in range(n_trs):
        if len(tr_embeddings[t]) > 0:
            aligned[t] = np.mean(tr_embeddings[t], axis=0)
        elif t > 0:
            aligned[t] = aligned[t-1]  # 이전 값 유지

    return aligned
```

### 2.4 Step 3: PCA 차원 축소

**근거** (Caucheteux & King 2022):
- 고차원 embedding은 overfitting 위험
- PCA로 50-100차원 축소 권장

**코드**:
```python
from sklearn.decomposition import PCA

def reduce_dimensions(embeddings, n_components=50):
    """PCA로 차원 축소."""
    pca = PCA(n_components=n_components)
    reduced = pca.fit_transform(embeddings)

    explained_var = pca.explained_variance_ratio_.sum()
    print(f"Explained variance: {explained_var:.2%}")

    return reduced, pca
```

### 2.5 Step 4: HRF Convolution

**근거** (Brennan et al. 2016):
- SPM canonical double-gamma HRF
- Peak at 6 seconds

**코드**:
```python
from scipy.stats import gamma as gamma_dist
from scipy.ndimage import convolve1d

def spm_hrf(tr, oversampling=16, time_length=32):
    """SPM canonical HRF."""
    dt = tr / oversampling
    t = np.arange(0, time_length, dt)

    # Double-gamma parameters (SPM defaults)
    peak = gamma_dist.pdf(t, 6.0, scale=1.0)
    undershoot = gamma_dist.pdf(t, 16.0, scale=1.0)
    hrf = peak - undershoot / 6.0

    # Normalize
    hrf = hrf / np.abs(hrf).sum()

    return hrf

def convolve_with_hrf(signal, tr=2.0):
    """각 차원에 HRF convolution 적용."""
    hrf = spm_hrf(tr)

    if signal.ndim == 1:
        return np.convolve(signal, hrf, mode='same')
    else:
        # 각 차원별로 convolution
        convolved = np.zeros_like(signal)
        for d in range(signal.shape[1]):
            convolved[:, d] = np.convolve(signal[:, d], hrf, mode='same')
        return convolved
```

---

## 3. Phase 3b: BERT Embedding 전처리

### 3.1 GloVe와의 차이점

| 항목 | GloVe | BERT |
|------|-------|------|
| 차원 | 300 | 768 |
| 문맥 | Static (동일 단어 = 동일 벡터) | Contextual (문맥에 따라 다름) |
| PCA 권장 | 50 | 50-100 |
| Subword | 없음 | 있음 (평균 필요) |

### 3.2 Subword 처리 (Li et al. 2022)

> "Words that are divided into subwords by BERT used the **average embedding of the subwords**."

**예시**:
```
"magnificent" → ["magni", "##fic", "##ent"]
embedding = mean([emb("magni"), emb("##fic"), emb("##ent")])
```

**참고**: Le Petit Prince 데이터셋에서는 이미 단어 단위로 평균된 embedding이 제공됨.

---

## 4. Phase 3c: POS Classification 전처리

### 4.1 데이터 구조

`lppEN_word_information.csv`에 `pos` 컬럼 존재:
- NOUN, VERB, ADJ, ADV, PRON, DET, ADP, AUX, CCONJ, PART, ...

### 4.2 TR당 처리 방법

**Option A: Majority Vote**
```python
from collections import Counter

def get_majority_pos_per_tr(word_df, n_trs, tr=2.0):
    """TR당 가장 많은 품사 선택."""
    tr_pos = []
    for t in range(n_trs):
        tr_start = t * tr
        tr_end = (t + 1) * tr
        mask = (word_df['onset'] >= tr_start) & (word_df['onset'] < tr_end)
        pos_in_tr = word_df.loc[mask, 'pos'].tolist()

        if pos_in_tr:
            majority = Counter(pos_in_tr).most_common(1)[0][0]
            tr_pos.append(majority)
        else:
            tr_pos.append('NONE')  # 또는 이전 값

    return tr_pos
```

**Option B: Multi-hot Encoding**
```python
def get_pos_multihot_per_tr(word_df, n_trs, pos_classes, tr=2.0):
    """TR당 출현한 모든 품사를 multi-hot으로."""
    multihot = np.zeros((n_trs, len(pos_classes)))
    pos_to_idx = {pos: i for i, pos in enumerate(pos_classes)}

    for t in range(n_trs):
        tr_start = t * tr
        tr_end = (t + 1) * tr
        mask = (word_df['onset'] >= tr_start) & (word_df['onset'] < tr_end)

        for pos in word_df.loc[mask, 'pos']:
            if pos in pos_to_idx:
                multihot[t, pos_to_idx[pos]] = 1

    return multihot
```

---

## 5. Phase 4a: Dependency Distance 전처리

### 5.1 데이터 구조

`lppEN_dependency.csv` 형식:
```
relation(head-idx, dependent-idx)
nsubj(saw-2, I-1)
dobj(saw-2, picture-5)
```

### 5.2 거리 계산

**의존 거리** = |head_idx - dependent_idx|

```python
import re

def parse_dependency(dep_str):
    """의존 관계 파싱."""
    # 예: "nsubj(saw-2, I-1)" → (relation, head_idx, dep_idx)
    match = re.match(r'(\w+)\((\w+)-(\d+),\s*(\w+)-(\d+)\)', dep_str)
    if match:
        relation = match.group(1)
        head_idx = int(match.group(3))
        dep_idx = int(match.group(5))
        return relation, head_idx, dep_idx
    return None

def compute_dependency_distance(dep_df):
    """각 의존 관계의 거리 계산."""
    distances = []
    for dep in dep_df['relation']:
        parsed = parse_dependency(dep)
        if parsed:
            _, head_idx, dep_idx = parsed
            distances.append(abs(head_idx - dep_idx))
    return distances
```

### 5.3 TR당 평균 거리

```python
def get_avg_dep_distance_per_tr(dep_df, word_df, n_trs, tr=2.0):
    """TR당 평균 의존 거리."""
    # 각 단어의 onset을 기준으로 TR 매핑
    # 해당 TR의 모든 의존 관계 거리 평균
    ...
```

---

## 6. Phase 4b: Coreference Distance 전처리

### 6.1 데이터 구조

`lppEN_coreference.csv` 형식:
```
T1  Mention 10 11  i
T4  Mention 30 31  i
R1  Coref Arg1:T1 Arg2:T4
```

### 6.2 파싱 방법

```python
def parse_coreference(coref_df):
    """대명사-선행사 쌍 추출."""
    mentions = {}
    coref_pairs = []

    for _, row in coref_df.iterrows():
        parts = row['annotation'].split()

        if parts[1] == 'Mention':
            # T1 Mention 10 11 text
            tid = parts[0]
            start = int(parts[2])
            end = int(parts[3])
            text = ' '.join(parts[4:])
            mentions[tid] = {'start': start, 'end': end, 'text': text}

        elif parts[1] == 'Coref':
            # R1 Coref Arg1:T1 Arg2:T4
            arg1 = parts[2].split(':')[1]
            arg2 = parts[3].split(':')[1]
            coref_pairs.append((arg1, arg2))

    return mentions, coref_pairs

def compute_coref_distance(mentions, coref_pairs):
    """참조 거리 (단어 수) 계산."""
    distances = []
    for arg1, arg2 in coref_pairs:
        if arg1 in mentions and arg2 in mentions:
            dist = abs(mentions[arg2]['start'] - mentions[arg1]['start'])
            distances.append(dist)
    return distances
```

---

## 7. 구현 체크리스트

### Phase 3a: GloVe (진행 중)
- [ ] CSV 파싱 함수 구현
- [ ] 단어→TR 정렬 함수 구현
- [ ] PCA 적용
- [ ] HRF convolution
- [ ] TimeseriesTask에 통합
- [ ] 벤치마크 실행

### Phase 3b: BERT
- [ ] CSV 파싱 (768-dim)
- [ ] PCA 50-100 적용
- [ ] TimeseriesTask에 통합
- [ ] 벤치마크 실행

### Phase 3c: POS
- [ ] Majority vote / Multi-hot 선택
- [ ] Classification task 구현
- [ ] 벤치마크 실행

### Phase 4a: Dependency
- [ ] CSV 파싱
- [ ] 거리 계산
- [ ] TR 정렬
- [ ] 벤치마크 실행

### Phase 4b: Coreference
- [ ] CSV 파싱
- [ ] 쌍 추출
- [ ] 거리 계산
- [ ] 벤치마크 실행

---

## 8. 참고 문헌

1. **Caucheteux & King (2022)**. Brains and algorithms partially converge in natural language processing. *Communications Biology*, 5, 134. https://doi.org/10.1038/s42003-022-03036-1

2. **Schrimpf et al. (2021)**. The neural architecture of language: Integrative modeling converges on predictive processing. *PNAS*, 118(45), e2105646118. https://doi.org/10.1073/pnas.2105646118

3. **Li et al. (2022)**. Le Petit Prince multilingual naturalistic fMRI corpus. *Scientific Data*, 9, 530. https://doi.org/10.1038/s41597-022-01625-7

4. **Brennan et al. (2016)**. Abstract linguistic structure correlates with temporal activity during naturalistic comprehension. *Cognition*, 157, 81-94.

---

#beacon #preprocessing #bert #glove #semantic #coreference #dependency #2026-01-03
