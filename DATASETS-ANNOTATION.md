# Annotation Source Summary

각 annotation이 **fMRI 피험자 본인(Individual)**에게서 수집되었는지, **외부 rater(External)**에게서 수집되었는지를 정리합니다.

## Legend

- ✅ **Individual**: fMRI 피험자 본인이 제공
- ⚠️ **External**: 별도의 외부 rater가 제공
- 📊 **Stimulus-level**: 자극 자체 특성 (모든 피험자에 동일 적용)
- 🤖 **Automated**: 자동 추출 (Gentle, FAVE 등)

---

| Dataset | Annotation | Type | Source | Notes |
|---------|------------|------|--------|-------|
| **SONG** | Engagement (sitcom 몰입도, 1-9 연속 척도) | ✅ Individual | POST-SCAN: 영상 재시청하며 연속 평가 | 18/27만 2nd ep, [Song 2023](https://elifesciences.org/articles/85487) |
| SONG | RTV (gradCPT face/scene 판단 반응시간 변동성) | ✅ Individual | IN-SCANNER: 1초 간격 연속 수행 과제 | N=27 |
| SONG | Overall engagement (전반적 몰입도, 1-9) | ✅ Individual | POST-SCAN: 각 영상 후 단일 문항 | N=27 |
| SONG | Free recall (영상 내용 자유 서술) | ✅ Individual | POST-SCAN: 각성 확인용 | 분석 미사용 |
| SONG | HMM states (DMN/DAN/SM/Base 4상태) | 📊 Derived | fMRI에서 Viterbi 알고리즘 추정 | |
| ─── | ─── | ─── | ─── | ─── |
| **Narratives** | Comprehension score (이야기 이해도 퀴즈) | ✅ Individual | POST-SCAN: 스토리별 퀴즈 응답 | 일부 스토리만, [Nastase 2021](https://www.nature.com/articles/s41597-021-01033-3) |
| Narratives | Demographics (age, sex) | ✅ Individual | 피험자 본인 제공 | N=345 |
| Narratives | Word/phoneme timestamps | 🤖 Automated | Gentle forced aligner | |
| ─── | ─── | ─── | ─── | ─── |
| **Le Petit Prince** | Demographics (age, sex, native language) | ✅ Individual | 피험자 본인 제공 | N=112, [Li 2022](https://www.nature.com/articles/s41597-022-01625-7) |
| Le Petit Prince | Prosody: f0 (기본 주파수) | 📊 Stimulus-level | Voicebox로 오디오에서 추출 | 10ms 단위 |
| Le Petit Prince | Prosody: intensity (음성 강도) | 📊 Stimulus-level | Voicebox로 오디오에서 추출 | 10ms 단위 |
| Le Petit Prince | Word frequency (단어 빈도) | 📊 Stimulus-level | Google Books Ngram | log-transformed |
| Le Petit Prince | GloVe/BERT embeddings | 📊 Stimulus-level | SpaCy로 자동 추출 | |
| Le Petit Prince | Word boundaries (단어 경계 시점) | 🤖 Automated | FAVE + native speaker 2명 검수 | |
| ─── | ─── | ─── | ─── | ─── |
| **Sherlock** | Recall transcript (자유 구술 회상) | ✅ Individual | POST-SCAN: 영상 직후 fMRI 중 구술 | N=17, [Chen 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5191958/) |
| Sherlock | Arousal/Valence (정서 강도/긍부정) | ⚠️ External | 별도 rater N=120, group-avg | [Ke 2025](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1012994) |
| Sherlock | Event boundaries (48개 scene 경계) | 📊 Stimulus-level | Independent coder 1명이 정의 | narrative shift 기준 |
| ─── | ─── | ─── | ─── | ─── |
| **Mr. Bean** | Content score (회상-영상 의미적 유사도) | ✅ Individual | POST-SCAN: recall vs movie annotation | N=53, [Park 2025](https://www.nature.com/articles/s42003-025-08377-1) |
| Mr. Bean | Ordering score (회상-영상 시간순서 일치도) | ✅ Individual | POST-SCAN: temporal order 평가 | N=53 |
| Mr. Bean | Event boundaries (46개 sub-events) | 📊 Stimulus-level | Pre-defined narrative + LLM 기반 | |
| Mr. Bean | BERT NSP values (문장간 연결성 점수) | 📊 Stimulus-level | BERT Next Sentence Prediction | 자동 계산 |
| ─── | ─── | ─── | ─── | ─── |
| **LPP Multi-talker 7T** | Comprehension quiz (이해도 퀴즈) | ✅ Individual | POST-RUN: 각 run 후 퀴즈 응답 | N=26, [Ma 2025](https://www.biorxiv.org/content/10.1101/2025.02.26.640265v1) |
| LPP Multi-talker 7T | Attention condition (single/mixed talker) | 📊 Stimulus-level | 실험 설계에 의해 정의 | 4 conditions |
| LPP Multi-talker 7T | Prosody: f0, intensity | 📊 Stimulus-level | 오디오에서 자동 추출 | 1ms 단위 |
| ─── | ─── | ─── | ─── | ─── |
| **UT Austin NL** | Multiple repetitions (반복 측정) | ✅ Individual | IN-SCANNER: 동일 자극 여러 번 청취 | N=8, noise ceiling용 |
| UT Austin NL | Semantic features (의미적 특성) | 📊 Stimulus-level | 자극 텍스트에서 자동 추출 | |
| ─── | ─── | ─── | ─── | ─── |
| **Public Speaking** | Demographics (age, sex) | ✅ Individual | 피험자 본인 제공 | N=31, [Wang 2025](https://www.nature.com/articles/s41597-025-05017-5) |
| Public Speaking | 18D engagement (18개 차원 몰입도) | ⚠️ External | 별도 rater N=17, 자극 준비용 | fMRI 피험자 아님 |
| Public Speaking | Speech effectiveness (High vs Low) | 📊 Stimulus-level | 실험 설계에 의해 정의 | |
| ─── | ─── | ─── | ─── | ─── |
| **NNDb** | NIH Toolbox: Fluid Cognition (유동 지능) | ✅ Individual | SESSION 1: 스캔 2-4주 전 수행 | N=86, [Aliko 2020](https://www.nature.com/articles/s41597-020-00680-2) |
| NNDb | NIH Toolbox: Negative Affect (부정 정서) | ✅ Individual | SESSION 1: 같은 피험자 수행 | N=86 |
| NNDb | Demographics (age, sex) | ✅ Individual | 피험자 본인 제공 | N=86 |
| NNDb | Face annotation (얼굴 출현 시점) | 🤖 Automated | 자동 얼굴 감지 알고리즘 | |
| ─── | ─── | ─── | ─── | ─── |
| **Emo-FiLM** | Physio: HR (심박수) | ✅ Individual | IN-SCANNER: BIOPAC 동시 측정 | 1000Hz, N=30, [Morgenroth 2025](https://www.nature.com/articles/s41597-025-04803-5) |
| Emo-FiLM | Physio: Respiration (호흡) | ✅ Individual | IN-SCANNER: 동시 측정 | 1000Hz, N=30 |
| Emo-FiLM | Physio: EDA (피부전도) | ✅ Individual | IN-SCANNER: 동시 측정 | 1000Hz, N=30 |
| Emo-FiLM | 50 CPM emotion items (정서 50개 차원) | ⚠️ External | 별도 annotator N=44, CARMA 연속 평가 | fMRI 피험자 아님 |
| ─── | ─── | ─── | ─── | ─── |
| **Game of Thrones** | PI20 (20문항 안면인식장애 지수) | ✅ Individual | BEHAVIORAL: 자기보고 | DP group only, [Noad 2024](https://academic.oup.com/cercor) |
| Game of Thrones | CFMT (Cambridge 얼굴 기억 검사) | ✅ Individual | BEHAVIORAL: 수행 검사 | 정확도 %, N=53 |
| Game of Thrones | GoT Quiz: Face (캐릭터 얼굴 인식) | ✅ Individual | BEHAVIORAL: 이름/정보 제공 | 정확도 %, N=73 |
| Game of Thrones | GoT Quiz: Scene (장면/장소 인식) | ✅ Individual | BEHAVIORAL: 장소명/정보 제공 | 정확도 %, N=73 |
| Game of Thrones | GoT Quiz: Narrative (서사 지식) | ✅ Individual | BEHAVIORAL: 4지선다 응답 | 정확도 %, N=73 |
| ─── | ─── | ─── | ─── | ─── |
| **ParanoiaStory** | GPTS-A (Green 편집증 사고 척도-A) | ✅ Individual | VISIT 1: 스캔 1주 전 자기보고 | N=22, [Finn 2018](https://www.nature.com/articles/s41467-018-04387-2) |
| ParanoiaStory | Demographics (age, sex) | ✅ Individual | 피험자 본인 제공 | N=22 |
| ParanoiaStory | Story transcript (전체 음성 전사) | 📊 Stimulus-level | 자극 텍스트 제공 | 21:50 길이 |
| ─── | ─── | ─── | ─── | ─── |
| **Grand Budapest Hotel** | Demographics (age, sex) | ✅ Individual | 피험자 본인 제공 | N=25, [Visconti 2020](https://www.nature.com/articles/s41597-020-00735-4) |
| Grand Budapest Hotel | (Minimal annotation) | - | scene/face timestamps 미제공 | |
| ─── | ─── | ─── | ─── | ─── |
| **GBU Temporal Learning** | Demographics (age, sex) | ✅ Individual | 피험자 본인 제공 | N=30, [Aly 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6211568/) |
| GBU Temporal Learning | Condition (Intact/Scrambled-Fixed/Random) | 📊 Stimulus-level | 실험 설계에 의해 정의 | 3 conditions |
| ─── | ─── | ─── | ─── | ─── |
| **THINGS-fMRI** | Behavioral similarity (triplet odd-one-out) | ⚠️ External | MTurk crowdsourcing N=5,301 | fMRI N=3과 다름, [Hebart 2023](https://elifesciences.org/articles/82580) |
| THINGS-fMRI | 66D interpretable embedding | 📊 Derived | Triplet 데이터에서 모델 추출 | |
| ─── | ─── | ─── | ─── | ─── |
| **FilmFestival** | Recall transcript (자유 구술 회상) | ✅ Individual | POST-SCAN: 영상 직후 fMRI 중 구술 | N=15, [Lee 2022](https://elifesciences.org/articles/73693) |
| FilmFestival | Demographics (age, sex) | ✅ Individual | 피험자 본인 제공 | N=20 |
| FilmFestival | Movie event boundaries (scene 경계) | 📊 Stimulus-level | Human annotator 정의 | 10개 영화 |
| ─── | ─── | ─── | ─── | ─── |
| **REELMO** | Personality: Big Five (성격 5요인) | ✅ Individual | 같은 fMRI 피험자 자기보고 | N=20, [Sampaolo 2025](https://www.nature.com/articles/s41597-025-05159-6) |
| REELMO | Empathy scores (인지적/정서적 공감) | ✅ Individual | 같은 fMRI 피험자 자기보고 | N=20 |
| REELMO | 20D emotion annotation (정서 20차원) | ⚠️ External | 별도 behavioral N=161, 연속 평가 | fMRI N=20과 다름 |
| REELMO | Movie liking (영화 선호도) | ✅ Individual | POST-SCAN: 같은 fMRI 피험자 | N=20 |
| ─── | ─── | ─── | ─── | ─── |
| **Pippi on the Run** | Language dominance (언어 우성 반구) | ✅ Individual | CLINICAL: fMRI/Wada test | N=59, [Berezutskaya 2022](https://www.nature.com/articles/s41597-022-01173-0) |
| Pippi on the Run | Demographics (age, sex, handedness) | ✅ Individual | 피험자 본인 제공 | N=63 |
| Pippi on the Run | Speech/Music blocks (30초 교대) | 📊 Stimulus-level | 연구팀 spectrogram 분석 정의 | |
| ─── | ─── | ─── | ─── | ─── |
| **HCP 7T Movie** | PMAT24 (유동 지능, Progressive Matrices) | ✅ Individual | HCP BEHAVIORAL: 수행 검사 | N=184, [Barch 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC4011498/) |
| HCP 7T Movie | NEO-FFI (Big Five 성격 5요인) | ✅ Individual | HCP BEHAVIORAL: 자기보고 | N=184 |
| HCP 7T Movie | NIH Toolbox (인지/정서/감각/운동) | ✅ Individual | HCP BEHAVIORAL: 수행 검사 | N=184 |
| HCP 7T Movie | Demographics (age, sex) | ✅ Individual | 피험자 본인 제공 | Restricted data |
| ─── | ─── | ─── | ─── | ─── |
| **NSD** | Recognition: old/new (이전 노출 여부 판단) | ✅ Individual | IN-SCANNER: 연속 인식 과제 수행 | N=8, [Allen 2022](https://www.nature.com/articles/s41593-021-00962-x) |
| NSD | Response time (반응 시간) | ✅ Individual | IN-SCANNER: 동시 측정 | N=8 |
| NSD | COCO annotations (80 객체, segmentation) | ⚠️ External | COCO dataset에서 inherit | [Lin 2014](https://cocodataset.org/) |
| ─── | ─── | ─── | ─── | ─── |
| **BOLD Moments** | Action categories (339개 행동) | ⚠️ External | Moments in Time에서 inherit | [Lahner 2024](https://www.nature.com/articles/s41467-024-50310-3) |
| BOLD Moments | Memorability scores (0-1 기억 가능성) | ⚠️ External | 별도 behavioral 연구 (Newman 2020) | memory game |
| BOLD Moments | Object/Scene/Sentence labels | ⚠️ External | Human annotators | 15/5/5개 |
