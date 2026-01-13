# CineBrain: A Large-Scale Multi-Modal Brain Dataset During Naturalistic Audiovisual Narrative Processing
# Comprehensive Report for BEACON Benchmark

> **작성일**: 2026-01-13
> **arXiv ID**: [2503.06940](https://arxiv.org/abs/2503.06940)
> **Project Page**: [https://jianxgao.github.io/CineBrain/](https://jianxgao.github.io/CineBrain/)
> **Dataset**: [Hugging Face - Fudan-fMRI/CineBrain](https://huggingface.co/datasets/Fudan-fMRI/CineBrain)
> **목적**: BEACON 벤치마크용 통합 문서 + CineSync 프레임워크 분석 + Cine-Benchmark 분석

---

## 목차

- [Part I: Executive Summary (핵심 요약)](#part-i-executive-summary-핵심-요약)
  - [1.1 논문 핵심 기여](#11-논문-핵심-기여)
  - [1.2 Dataset Overview Card](#12-dataset-overview-card)
  - [1.3 이 논문이 중요한 이유](#13-이-논문이-중요한-이유)
- [Part II: Research Background (연구 배경)](#part-ii-research-background-연구-배경)
  - [2.1 연구 동기](#21-연구-동기)
  - [2.2 기존 연구의 한계](#22-기존-연구의-한계)
  - [2.3 연구팀 정보](#23-연구팀-정보)
- [Part III: CineBrain Dataset (데이터셋 상세)](#part-iii-cinebrain-dataset-데이터셋-상세)
  - [3.1 실험 설계](#31-실험-설계)
  - [3.2 참가자 정보](#32-참가자-정보)
  - [3.3 자극 정보 (The Big Bang Theory)](#33-자극-정보-the-big-bang-theory)
  - [3.4 fMRI 획득 파라미터](#34-fmri-획득-파라미터)
  - [3.5 EEG 획득 파라미터](#35-eeg-획득-파라미터)
  - [3.6 데이터 동기화 및 전처리](#36-데이터-동기화-및-전처리)
  - [3.7 ROI 정의](#37-roi-정의)
  - [3.8 데이터셋 규모 요약](#38-데이터셋-규모-요약)
- [Part IV: CineSync Framework (방법론 상세 분석)](#part-iv-cinesync-framework-방법론-상세-분석)
  - [4.1 전체 아키텍처 개요](#41-전체-아키텍처-개요)
  - [4.2 Stage 1: Multi-Modal Fusion Encoder (MFE)](#42-stage-1-multi-modal-fusion-encoder-mfe)
  - [4.3 Stage 2: Neuro Latent Decoder (NLD)](#43-stage-2-neuro-latent-decoder-nld)
  - [4.4 학습 세부사항](#44-학습-세부사항)
  - [4.5 텍스트 캡션 생성](#45-텍스트-캡션-생성)
- [Part V: Cine-Benchmark (평가 프로토콜 분석)](#part-v-cine-benchmark-평가-프로토콜-분석)
  - [5.1 비디오 재구성 메트릭](#51-비디오-재구성-메트릭)
  - [5.2 오디오 재구성 메트릭](#52-오디오-재구성-메트릭)
  - [5.3 평가 프로토콜 설계 철학](#53-평가-프로토콜-설계-철학)
- [Part VI: Experimental Results (실험 결과 상세 분석)](#part-vi-experimental-results-실험-결과-상세-분석)
  - [6.1 비디오 재구성 성능](#61-비디오-재구성-성능)
  - [6.2 오디오 재구성 성능](#62-오디오-재구성-성능)
  - [6.3 정성적 결과 분석](#63-정성적-결과-분석)
  - [6.4 Cross-Modal ROI의 효과 (CineSync⋆)](#64-cross-modal-roi의-효과-cinesync)
- [Part VII: Ablation Studies (절제 연구)](#part-vii-ablation-studies-절제-연구)
  - [7.1 모달리티별 기여도 분석](#71-모달리티별-기여도-분석)
  - [7.2 Fusion 전략 비교](#72-fusion-전략-비교)
  - [7.3 ROI 선택의 영향](#73-roi-선택의-영향)
- [Part VIII: Related Work Comparison (관련 연구 비교)](#part-viii-related-work-comparison-관련-연구-비교)
  - [8.1 기존 Brain Decoding 데이터셋 비교](#81-기존-brain-decoding-데이터셋-비교)
  - [8.2 기존 Decoding 방법론 비교](#82-기존-decoding-방법론-비교)
  - [8.3 CineBrain의 차별점](#83-cinebrain의-차별점)
- [Part IX: Scientific Contributions (과학적 기여)](#part-ix-scientific-contributions-과학적-기여)
  - [9.1 청각 피질의 시각 인지 기여](#91-청각-피질의-시각-인지-기여)
  - [9.2 멀티모달 뇌 신호의 상보성](#92-멀티모달-뇌-신호의-상보성)
  - [9.3 자연적 시청각 처리 연구의 새 지평](#93-자연적-시청각-처리-연구의-새-지평)
- [Part X: Limitations and Future Work (한계점 및 향후 연구)](#part-x-limitations-and-future-work-한계점-및-향후-연구)
  - [10.1 현재 한계점](#101-현재-한계점)
  - [10.2 향후 연구 방향](#102-향후-연구-방향)
- [Part XI: BEACON Benchmark Implications (BEACON 벤치마크 시사점)](#part-xi-beacon-benchmark-implications-beacon-벤치마크-시사점)
  - [11.1 BEACON에서의 활용 가능성](#111-beacon에서의-활용-가능성)
  - [11.2 잠재적 Task 제안](#112-잠재적-task-제안)
  - [11.3 데이터 접근성](#113-데이터-접근성)
- [Part XII: Data Download Guide (데이터 다운로드 가이드)](#part-xii-data-download-guide-데이터-다운로드-가이드)
  - [12.1 다운로드 소스 및 방법](#121-다운로드-소스-및-방법)
  - [12.2 데이터 구조 및 용량](#122-데이터-구조-및-용량)
  - [12.3 다운로드 명령어](#123-다운로드-명령어)
  - [12.4 BEACON 서버 저장 가이드](#124-beacon-서버-저장-가이드)
- [Part XIII: Preprocessing Pipeline Analysis (전처리 파이프라인 분석)](#part-xiii-preprocessing-pipeline-analysis-전처리-파이프라인-분석)
  - [13.1 CineBrain fMRI 전처리 상세](#131-cinebrain-fmri-전처리-상세)
  - [13.2 CineBrain EEG 전처리 상세](#132-cinebrain-eeg-전처리-상세)
  - [13.3 fMRIPrep vs CineBrain 전처리 비교](#133-fmriprep-vs-cinebrain-전처리-비교)
  - [13.4 BEACON 활용 시 전처리 고려사항](#134-beacon-활용-시-전처리-고려사항)
- [Part XIV: Technical Implementation Details (기술 구현 세부사항)](#part-xiv-technical-implementation-details-기술-구현-세부사항)
  - [14.1 비디오 처리 파이프라인](#141-비디오-처리-파이프라인)
  - [14.2 오디오 처리 파이프라인](#142-오디오-처리-파이프라인)
  - [14.3 Brain Signal 처리](#143-brain-signal-처리)
- [Part XV: References and Resources (참고 자료)](#part-xv-references-and-resources-참고-자료)

---

# Part I: Executive Summary (핵심 요약)

## 1.1 논문 핵심 기여

CineBrain 논문은 **세 가지 핵심 기여**를 제시합니다:

### 1. CineBrain Dataset
- **세계 최초** 동시 EEG-fMRI 기록 + 동적 시청각 자극 데이터셋
- 6명의 참가자 × 6시간 = 총 36시간의 뇌 기록 데이터
- The Big Bang Theory TV 시리즈를 자극으로 사용

### 2. CineSync Framework
- Multi-Modal Fusion Encoder + Diffusion 기반 Neural Latent Decoder
- fMRI와 EEG 신호를 효과적으로 융합
- 비디오와 오디오 동시 재구성

### 3. Cine-Benchmark
- 시청각 재구성 품질 평가를 위한 포괄적 평가 프로토콜
- 의미론적(Semantic) + 지각적(Perceptual) 차원 평가

## 1.2 Dataset Overview Card

| 항목 | 값 |
|------|-----|
| **Dataset Name** | CineBrain |
| **Release** | 2025년 3월 (arXiv), 12월 (v2) |
| **N (Subjects)** | **6명** |
| **Age Range** | 21-26세 (mean: ~23.5세) |
| **Gender** | 2 Male, 4 Female |
| **Modalities** | **fMRI + EEG (동시 기록)** |
| **Scanner** | 3T with 32-channel RF head coil |
| **fMRI TR** | **800ms** (1.25 Hz) |
| **fMRI Voxel Size** | **2mm isotropic** |
| **EEG Channels** | **64채널** |
| **EEG Sampling Rate** | **1000 Hz** |
| **Stimulus** | The Big Bang Theory (TV Series) |
| **Duration per Subject** | **~6시간** (20 runs × 18분) |
| **Total fMRI Frames** | ~162,000 (27,000/subject) |
| **Total EEG Duration** | ~2,160분 (360분/subject) |
| **Video Clips** | 32,400 (5,400/subject) |
| **License** | TBD |
| **Data Location** | [Hugging Face](https://huggingface.co/datasets/Fudan-fMRI/CineBrain) |

## 1.3 이 논문이 중요한 이유

### 과학적 중요성

```
1. 첫 번째 동시 EEG-fMRI + 동적 자극 공개 데이터셋
   - 기존: 정적 이미지 or 단일 모달리티
   - CineBrain: 시청각 동영상 + 이중 뇌 기록

2. 청각이 시각 인지에 미치는 영향 최초 정량화
   - "auditory cortical activations enhance decoding accuracy"
   - 뇌의 멀티모달 통합 메커니즘 이해에 기여

3. Brain Decoding 연구의 패러다임 전환
   - 정적 이미지 → 동적 비디오 재구성
   - 단일 모달리티 → 멀티모달 (fMRI + EEG) 융합
```

### 기술적 중요성

```
1. State-of-the-Art Video Reconstruction
   - 50-way accuracy: 31.9% (CineSync) vs 16.7% (GLFA baseline)
   - FVD: 52.78 (CineSync) vs 128.76 (GLFA)

2. Diffusion 기반 Neural Decoding
   - CogVideoX + F5-TTS를 LoRA로 적응
   - Brain signal → High-fidelity AV 재구성

3. 포괄적 평가 프레임워크 제공
   - Semantic + Perceptual 메트릭
   - 비디오와 오디오 독립 평가
```

---

# Part II: Research Background (연구 배경)

## 2.1 연구 동기

### 문제 인식

기존 Brain Decoding 연구는 **시각만 다루고 청각을 무시**해왔습니다:

```
Traditional Approach:
┌─────────────┐         ┌─────────────┐
│  fMRI/EEG   │  ────▶  │   Image     │
│  (Brain)    │         │   Only      │
└─────────────┘         └─────────────┘

CineBrain Approach:
┌─────────────┐         ┌─────────────┐
│ fMRI + EEG  │  ────▶  │ Video + Audio │
│ (Simultaneous)│       │ (Integrated)  │
└─────────────┘         └─────────────┘
```

### 핵심 질문

> "소리는 시각적 장면 인식에 강한 영향을 미친다.
> 이 cross-modal 상호작용을 뇌 신호로부터 어떻게 포착할 수 있는가?"

### 과학적 근거

1. **청각-시각 통합**: 뇌는 자연스럽게 청각과 시각 정보를 통합하여 처리
2. **McGurk Effect**: 청각이 시각 인식에 영향을 미치는 대표적 현상
3. **Naturalistic Stimuli**: 실제 영화/드라마는 항상 시청각이 함께 제시됨

## 2.2 기존 연구의 한계

### 기존 데이터셋의 문제

| 데이터셋 | 한계점 |
|----------|--------|
| **NSD** (Natural Scenes Dataset) | 정적 이미지만, fMRI만 |
| **Wen et al. (2017)** | 비디오지만 fMRI만, 3명 참가자, 3.07시간 |
| **fMRI-Video-WebVid** | fMRI만, 5명 참가자, 2.67시간 |
| **SEED-DV** | EEG만, 비디오, 20명, 0.76시간 |

```
기존 한계 요약:
1. 단일 모달리티 (fMRI OR EEG)
2. 정적 자극 (이미지)
3. 적은 데이터량
4. 청각 무시
```

### 기존 방법론의 문제

| 방법론 | 한계점 |
|--------|--------|
| **Linear Regression** | 저차원 매핑, 복잡한 비선형 관계 포착 불가 |
| **GAN 기반** | 학습 불안정, 다양성 부족 |
| **VAE 기반** | 블러리한 출력, 세부 디테일 손실 |
| **단일 모달리티** | EEG의 공간 해상도 or fMRI의 시간 해상도 한계 |

## 2.3 연구팀 정보

| 역할 | 이름 | 소속 |
|------|------|------|
| **제1저자** | Jianxiong Gao | Fudan University |
| **공동저자** | Yichang Liu | Fudan University |
| **공동저자** | Baofeng Yang | Fudan University |
| **시니어** | Jianfeng Feng | Fudan University |
| **교신저자** | Yanwei Fu | Fudan University |

### 연구 기관

- **Fudan University** (복단대학교), 중국 상하이
- School of Data Science / Institute of Science and Technology for Brain-Inspired Intelligence

### 관련 연구

복단대학교 그룹은 Brain-Computer Interface 및 Neural Decoding 분야에서 활발한 연구:
- MinD-3D (3D 장면 재구성)
- Multi-subject fMRI decoding
- 대규모 뇌 영상 분석

---

# Part III: CineBrain Dataset (데이터셋 상세)

## 3.1 실험 설계

### 전체 실험 구조

```
┌────────────────────────────────────────────────────────────┐
│                    CineBrain 실험 설계                      │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  참가자: 6명 (2M/4F, 21-26세)                              │
│                                                            │
│  자극: The Big Bang Theory (20 에피소드)                    │
│       - Episodes 1-10: Season 7 (모든 참가자)              │
│       - Episodes 11-20: Season 9 (Sub 1,2,6)              │
│                         Season 11 (Sub 3,4,5)             │
│                                                            │
│  Runs: 20 runs × ~18분 = ~6시간/참가자                     │
│                                                            │
│  동시 기록: 3T fMRI + 64-ch EEG                            │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

### Session 구성

| Session | Episodes | Runs | Duration |
|---------|----------|------|----------|
| Day 1-N | Ep 1-10 (Season 7) | 10 | ~3시간 |
| Day N+1-M | Ep 11-20 (Season 9 or 11) | 10 | ~3시간 |

**제약사항**: 하루 최대 5 runs (뇌 피로도 고려)

### 자극 제시

```
┌─────────────────────────────────────────────┐
│              MRI Scanner 내부               │
├─────────────────────────────────────────────┤
│                                             │
│  ┌─────────┐      ┌──────────┐              │
│  │  Mirror │ ──▶  │  LCD     │  8°×8°      │
│  │         │      │  Screen  │  visual angle│
│  └─────────┘      └──────────┘              │
│                                             │
│  ┌─────────────────────────────────┐        │
│  │  Non-magnetic Headphones        │        │
│  │  + Sponge Earplugs (소음 차단) │        │
│  └─────────────────────────────────┘        │
│                                             │
│  ┌──────────────────┐                       │
│  │ Central Fixation │  0.4°×0.4°           │
│  │      Dot         │  (주시점)            │
│  └──────────────────┘                       │
│                                             │
└─────────────────────────────────────────────┘
```

## 3.2 참가자 정보

### 인구통계

| 항목 | 값 |
|------|-----|
| **N** | 6명 |
| **성별** | Male 2명 (33%), Female 4명 (67%) |
| **연령** | 21-26세 (mean: ~23.5세) |
| **시력** | 정상 또는 교정 시력 |
| **청력** | 정상 |

### 참가자별 에피소드 할당

| Subject | Episodes 1-10 | Episodes 11-20 |
|---------|---------------|----------------|
| Sub-01 | Season 7 | Season 9 |
| Sub-02 | Season 7 | Season 9 |
| Sub-03 | Season 7 | Season 11 |
| Sub-04 | Season 7 | Season 11 |
| Sub-05 | Season 7 | Season 11 |
| Sub-06 | Season 7 | Season 9 |

**설계 의도**:
- Episodes 1-10은 모든 참가자가 동일 → 피험자 간 비교 가능
- Episodes 11-20은 분할 → 자극 다양성 증가, 과적합 방지

## 3.3 자극 정보 (The Big Bang Theory)

### 콘텐츠 특성

| 항목 | 내용 |
|------|------|
| **Title** | The Big Bang Theory (빅뱅 이론) |
| **Type** | 시트콤 (Sitcom) |
| **Language** | 영어 (English) |
| **Episodes** | Season 7 (ep 1-10), Season 9 (ep 1-10), Season 11 (ep 1-10) |
| **Episode Duration** | ~22분 → 18분으로 표준화 |
| **Resolution** | 720p → 480×720으로 리사이즈 |
| **Frame Rate** | 24 fps |

### 자극 처리

```python
# 비디오 처리 파이프라인
Video Processing:
├── Original: 720p, ~22min
├── Resize: 480×720
├── Clip Segmentation: 4초 clips (33 frames each)
├── Frame Rate: 24 fps
└── Total Clips/Subject: 5,400 (train: 4,860 / test: 540)
```

### 왜 The Big Bang Theory인가?

| 특성 | 장점 |
|------|------|
| **대화 중심** | 풍부한 청각 정보 (대화, 웃음 트랙) |
| **시각적 복잡성** | 다양한 장면 (집, 연구실, 카페 등) |
| **감정 다양성** | 코미디, 로맨스, 갈등 등 다양한 감정 |
| **에피소드 독립성** | 각 에피소드가 독립적 스토리 |
| **대중성** | 널리 알려진 콘텐츠 → 재현성 |

## 3.4 fMRI 획득 파라미터

### 스캐너 정보

| 항목 | 값 |
|------|-----|
| **Scanner** | 3T MRI Scanner |
| **Coil** | 32-channel RF Head Coil |
| **Institution** | Fudan University |

### 구조적 영상 (T1w MPRAGE)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | MPRAGE |
| **Voxel Size** | 0.8mm isotropic |
| **TR** | 2500ms |
| **TE** | 2.22ms |
| **Flip Angle** | 8° |

### 기능적 영상 (BOLD EPI)

| 파라미터 | 값 |
|---------|-----|
| **Sequence** | Gradient-echo EPI |
| **TR** | **800ms** |
| **TE** | 37ms |
| **Flip Angle** | 52° |
| **Voxel Size** | **2mm isotropic** |
| **Multiband Factor** | 8 |
| **Coverage** | Whole-brain |
| **Sampling Rate** | 1.25 Hz |
| **Frames per Run** | ~1,350 |

### TR 800ms의 의미

```
기존 데이터셋:     TR = 2000ms (0.5 Hz)
CineBrain:        TR = 800ms  (1.25 Hz)

→ 2.5배 더 높은 시간 해상도!
→ 빠른 동적 자극 추적에 유리
→ Multiband 기술로 가능해짐
```

## 3.5 EEG 획득 파라미터

### 하드웨어

| 항목 | 값 |
|------|-----|
| **Cap** | MRI-compatible 64-channel EEG cap |
| **Layout** | GSN-HydroCel-64_1.0 |
| **Sampling Rate** | **1000 Hz** |
| **Reference** | FCz |

### 동기화

```
fMRI-EEG 동기화 방법:
1. TR onset 타이밍 EEG에 로깅
2. 공통 타임스탬프 사용
3. 후처리에서 정밀 정렬
```

### 아티팩트 제거 파이프라인

```
EEG Preprocessing Pipeline:
├── 1. Bandpass Filter: 0.1-30 Hz
├── 2. Notch Filter: 50 Hz (전원 노이즈)
├── 3. Gradient Artifact Removal
│   └── Template subtraction (fMRI gradient)
├── 4. BCG (Ballistocardiogram) Removal
│   └── QRS detection from concurrent ECG
│   └── Correlation-based template subtraction
└── 5. ICA (Independent Component Analysis)
    └── 눈 깜박임, 근육 아티팩트 제거
```

## 3.6 데이터 동기화 및 전처리

### fMRI 전처리

| 단계 | 방법 |
|------|------|
| **Pipeline** | fMRIPrep |
| **Motion Correction** | 6-DOF rigid body registration |
| **Spatial Normalization** | MNI152 space |
| **BOLD Lag Correction** | 4초 shift (HRF 고려) |
| **Normalization** | Z-scoring per run |

### 시간 정렬

```
Video Frame → fMRI/EEG 정렬:

Video: 24 fps = 24 frames/second
fMRI:  1.25 Hz = 1 volume/0.8 second
EEG:   1000 Hz = 1000 samples/second

4초 clip:
├── Video: 96 frames (실제 33 frames 사용)
├── fMRI: 5 volumes
└── EEG: 4000 samples

BOLD lag: 4초 shift 적용 (HRF peak ~5-6초)
```

## 3.7 ROI 정의

### Visual ROIs (8,405 voxels)

| ROI | 설명 |
|-----|------|
| V1-V4 | Primary visual cortex |
| V5-V8 | Higher visual areas |
| MT | Motion-sensitive area |
| LO | Lateral occipital (shape) |

**Atlas**: HCP-MMP (Human Connectome Project Multi-Modal Parcellation)

### Auditory ROIs (10,541 voxels)

| ROI | 설명 |
|-----|------|
| A1 | Primary auditory cortex (Heschl's gyrus) |
| STG | Superior temporal gyrus |
| STS | Superior temporal sulcus |
| Planum Temporale | Auditory association |

### Cross-Modal ROIs (CineSync⋆에서 사용)

```
Cross-Modal ROIs:
├── Visual ROIs에서 청각 자극에도 반응하는 영역
├── Auditory ROIs에서 시각 자극에도 반응하는 영역
└── → 멀티모달 통합의 신경 기반
```

## 3.8 데이터셋 규모 요약

### 숫자로 보는 CineBrain

```
┌─────────────────────────────────────────────────────────────┐
│                    CineBrain 규모                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  참가자:        6명                                         │
│  총 시청 시간:   36시간 (6명 × 6시간)                        │
│                                                             │
│  fMRI:                                                      │
│  ├── Frames/Subject: ~27,000                                │
│  ├── Total Frames:   ~162,000                               │
│  ├── TR:             800ms                                  │
│  └── Visual ROI:     8,405 voxels                           │
│      Auditory ROI:   10,541 voxels                          │
│                                                             │
│  EEG:                                                       │
│  ├── Duration/Subject: ~360분                               │
│  ├── Total Duration:   ~2,160분                             │
│  ├── Channels:         64                                   │
│  └── Sampling Rate:    1000 Hz                              │
│                                                             │
│  Video Clips:                                               │
│  ├── Clips/Subject:    5,400 (4초 each)                     │
│  ├── Total Clips:      32,400                               │
│  ├── Train/Test:       4,860 / 540 per subject              │
│  └── Resolution:       480×720 @ 24fps                      │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 타 데이터셋 대비 규모

| 데이터셋 | N | 시간/Subject | 총 시간 | Modality |
|----------|---|--------------|---------|----------|
| **CineBrain** | 6 | 6h | **36h** | **fMRI+EEG** |
| Wen et al. | 3 | 1h | 3h | fMRI |
| fMRI-Video-WebVid | 5 | 0.5h | 2.7h | fMRI |
| SEED-DV | 20 | 0.04h | 0.76h | EEG |
| NSD | 8 | N/A | N/A | fMRI (이미지) |

---

# Part IV: CineSync Framework (방법론 상세 분석)

## 4.1 전체 아키텍처 개요

### Two-Stage Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         CineSync Framework                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │               Stage 1: Multi-Modal Fusion Encoder (MFE)           │  │
│  ├───────────────────────────────────────────────────────────────────┤  │
│  │                                                                   │  │
│  │  ┌─────────┐   ┌─────────────────────┐   ┌─────────────────────┐ │  │
│  │  │  fMRI   │──▶│ fMRI Encoder (ViT)  │──▶│     f_f (CLS)       │ │  │
│  │  │(Visual) │   │ 24L, 2048D, 227 tok │   │                     │ │  │
│  │  └─────────┘   └─────────────────────┘   │   ┌───────────┐     │ │  │
│  │                                          │──▶│  ψ (MLP)  │──▶ f │ │  │
│  │  ┌─────────┐   ┌─────────────────────┐   │   │  Fusion   │     │ │  │
│  │  │   EEG   │──▶│ EEG Encoder (ViT)   │──▶│     f_e (CLS)       │ │  │
│  │  │(64-ch)  │   │ 24L, 2048D, 227 tok │   │                     │ │  │
│  │  └─────────┘   └─────────────────────┘   └─────────────────────┘ │  │
│  │                                                                   │  │
│  │  Contrastive Alignment:                                          │  │
│  │  ├── f ↔ v (CLIP video embedding)                                │  │
│  │  └── f ↔ t (Text embedding: Qwen2.5-VL + Llava-Video)           │  │
│  │                                                                   │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │               Stage 2: Neuro Latent Decoder (NLD)                 │  │
│  ├───────────────────────────────────────────────────────────────────┤  │
│  │                                                                   │  │
│  │  Video Reconstruction:                                            │  │
│  │  ┌─────────┐   ┌─────────────────────┐   ┌─────────────────────┐ │  │
│  │  │    f    │──▶│ CogVideoX-5B-T2V    │──▶│   Reconstructed    │ │  │
│  │  │(brain)  │   │ + LoRA (r=128,α=64) │   │      Video          │ │  │
│  │  └─────────┘   └─────────────────────┘   └─────────────────────┘ │  │
│  │                                                                   │  │
│  │  Audio Reconstruction:                                            │  │
│  │  ┌─────────┐   ┌─────────────────────┐   ┌─────────────────────┐ │  │
│  │  │    f    │──▶│ F5-TTS-Base         │──▶│   Reconstructed    │ │  │
│  │  │(brain)  │   │ + LoRA (r=64,α=32)  │   │      Audio          │ │  │
│  │  └─────────┘   └─────────────────────┘   └─────────────────────┘ │  │
│  │                                                                   │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

## 4.2 Stage 1: Multi-Modal Fusion Encoder (MFE)

### Encoder Architecture

| 컴포넌트 | 사양 |
|----------|------|
| **Architecture** | Vision Transformer (ViT) 기반 |
| **Layers** | 24 |
| **Dimension** | 2048 |
| **Tokens** | 227 (226 spatial + 1 CLS) |
| **Separate Encoders** | fMRI용 / EEG용 |

### fMRI Encoder

```python
# fMRI 입력 처리
Input: fMRI visual ROI data (8,405 voxels × T frames)
├── Tokenization: 226 spatial tokens
├── Positional Encoding: Learnable
├── Transformer: 24 layers, 2048 dim
└── Output: f_f = CLS token (2048-dim)
```

### EEG Encoder

```python
# EEG 입력 처리
Input: EEG data (64 channels × 4000 samples)
├── Tokenization: 226 tokens
├── Temporal embedding
├── Transformer: 24 layers, 2048 dim
└── Output: f_e = CLS token (2048-dim)
```

### Fusion Module (ψ)

```python
# 멀티모달 융합
f_f: fMRI features (2048-dim)
f_e: EEG features (2048-dim)

# MLP Fusion
f = ψ(concat(f_f, f_e))
  = MLP([f_f; f_e])  # Linear → GELU → Linear
  = 2048-dim fused representation
```

### Contrastive Alignment

CineSync는 **세 가지 모달리티 정렬**을 수행합니다:

```
1. Brain ↔ Video (CLIP alignment)
   Loss: L_v = InfoNCE(f, v)

   v = CLIP_video(original_video)  # Pre-trained CLIP encoder

2. Brain ↔ Text (Caption alignment)
   Loss: L_t = InfoNCE(f, t)

   t = Mean(Qwen2.5_embed(caption), Llava_embed(caption))

3. Total Loss
   L_stage1 = L_v + λ * L_t  (λ = 0.5 typically)
```

## 4.3 Stage 2: Neuro Latent Decoder (NLD)

### Video Reconstruction

| 컴포넌트 | 사양 |
|----------|------|
| **Base Model** | CogVideoX-5B-T2V |
| **Architecture** | Diffusion-based Text-to-Video |
| **3D VAE** | Causal 3D VAE (temporal causality) |
| **Output Resolution** | 480×720 |
| **Frame Rate** | 8 fps |
| **LoRA Rank** | 128 |
| **LoRA Alpha** | 64 |

```python
# Video Decoder
def decode_video(brain_features):
    # Brain features → Text embedding replacement
    condition = project_brain_to_text_space(brain_features)

    # Diffusion process
    z = sample_noise(shape=(T, H, W, C))
    for t in reversed(diffusion_steps):
        z = denoise_step(z, t, condition)

    # 3D VAE decode
    video = causal_3d_vae.decode(z)
    return video  # (T, H, W, 3)
```

### Audio Reconstruction

| 컴포넌트 | 사양 |
|----------|------|
| **Base Model** | F5-TTS-Base |
| **Architecture** | Flow-matching TTS |
| **Mel Encoder** | Vocos |
| **LoRA Rank** | 64 |
| **LoRA Alpha** | 32 |

```python
# Audio Decoder
def decode_audio(brain_features, text_transcription):
    # Brain features as conditioning
    mel_condition = project_brain_to_mel_space(brain_features)

    # F5-TTS synthesis
    # Text (from Whisper ASR) + Brain conditioning
    mel = f5_tts.synthesize(
        text=text_transcription,
        style_condition=mel_condition
    )

    # Vocoder
    audio = vocos.decode(mel)
    return audio
```

## 4.4 학습 세부사항

### Stage 1 Training (MFE)

| 항목 | 값 |
|------|-----|
| **Pretraining** | 50 epochs |
| **Batch Size** | 16 |
| **GPU** | Single H100 |
| **Optimizer** | AdamW |
| **Learning Rate** | 1e-4 |
| **β** | (0.9, 0.95) |
| **Fine-tuning** | 5,000 steps |
| **Fine-tune Batch** | 2×4 H100s |

### Stage 2 Training (NLD)

**Video Decoder:**

| 항목 | 값 |
|------|-----|
| **Training** | 2-stage (mixed datasets → CineBrain) |
| **Augmentation** | Caption augmentation via VLM |
| **GPU** | 4× H100 |

**Audio Decoder:**

| 항목 | 값 |
|------|-----|
| **Steps** | 30,000 |
| **Batch Size** | 8 |
| **GPU** | Single A6000 |

## 4.5 텍스트 캡션 생성

### Video Captioning

```python
# 두 VLM의 캡션을 결합
Models:
├── Qwen2.5-VL-7B
└── Llava-Video-7B

Prompt: "Describe this video clip in detail,
         including actions, objects, and setting."

# 캡션 결합
caption = f"{qwen_caption} {llava_caption}"
embedding = 0.5 * Qwen_embed + 0.5 * Llava_embed
```

### Audio Transcription

```python
# Whisper로 텍스트 추출
transcription = whisper_large_v3.transcribe(audio)

# F5-TTS 입력으로 사용
audio_output = f5_tts(text=transcription, condition=brain_features)
```

---

# Part V: Cine-Benchmark (평가 프로토콜 분석)

## 5.1 비디오 재구성 메트릭

### Semantic-Level Metrics

| 메트릭 | 설명 | 계산 방법 | 해석 |
|--------|------|-----------|------|
| **N-way Top-K** | 후보 중 정답 선택 | K개 후보에서 정답 순위 | ↑ = Better |
| **2-way** | Binary 선택 | 2개 중 정답 선택 확률 | Chance = 0.5 |
| **50-way** | 50개 중 선택 | 50개 중 정답 순위 | Chance = 0.02 |
| **FVD** | Fréchet Video Distance | I3D 특성 분포 거리 | ↓ = Better |

```python
# N-way accuracy 계산
def n_way_accuracy(pred_features, true_features, n=50):
    """
    pred_features: 재구성 비디오의 특성
    true_features: 원본 비디오의 특성
    n: 후보 수
    """
    # 랜덤 negative 샘플 선택
    negatives = sample_negatives(n-1)
    candidates = [true_features] + negatives

    # 가장 유사한 후보 선택
    similarities = [cosine_sim(pred_features, c) for c in candidates]
    rank = argmax(similarities)

    return 1 if rank == 0 else 0
```

### Perceptual-Level Metrics

| 메트릭 | 설명 | 계산 방법 | 해석 |
|--------|------|-----------|------|
| **DTC** | DINO Temporal Consistency | 인접 프레임 DINO 특성 유사도 | ↑ = Better |
| **CTC** | CLIP Temporal Consistency | 인접 프레임 CLIP 특성 유사도 | ↑ = Better |
| **SSIM** | Structural Similarity | 픽셀 수준 구조 유사도 | ↑ = Better |
| **PSNR** | Peak Signal-to-Noise Ratio | 픽셀 오차 기반 | ↑ = Better |

```python
# Temporal Consistency 계산
def temporal_consistency(video, encoder='DINO'):
    """
    video: (T, H, W, 3)
    """
    features = [encoder(frame) for frame in video]

    consistencies = []
    for t in range(len(features) - 1):
        sim = cosine_similarity(features[t], features[t+1])
        consistencies.append(sim)

    return mean(consistencies)
```

## 5.2 오디오 재구성 메트릭

### Semantic-Level Metrics

| 메트릭 | 설명 | 계산 방법 | 해석 |
|--------|------|-----------|------|
| **WER** | Word Error Rate | ASR 후 단어 오류율 | ↓ = Better |
| **CER** | Character Error Rate | 문자 수준 오류율 | ↓ = Better |
| **FAD** | Fréchet Audio Distance | VGGish 특성 분포 거리 | ↓ = Better |

```python
# WER 계산
def word_error_rate(pred_audio, true_transcript):
    """
    pred_audio: 재구성된 오디오
    true_transcript: 원본 텍스트 (Whisper로 추출)
    """
    # ASR로 예측 텍스트 생성
    pred_transcript = whisper.transcribe(pred_audio)

    # Levenshtein distance
    wer = levenshtein(pred_transcript.split(),
                      true_transcript.split()) / len(true_transcript.split())
    return wer
```

### Perceptual-Level Metrics

| 메트릭 | 설명 | 계산 방법 | 해석 |
|--------|------|-----------|------|
| **LSD** | Log-Spectral Distance | 스펙트로그램 거리 | ↓ = Better |
| **MCD** | Mel Cepstral Distortion | MFCC 거리 | ↓ = Better |
| **SSIM** | Mel Spectrogram SSIM | 멜 스펙트로그램 구조 유사도 | ↑ = Better |
| **RMSE** | Root Mean Square Error | 멜 스펙트로그램 MSE | ↓ = Better |

## 5.3 평가 프로토콜 설계 철학

### 왜 두 수준의 평가가 필요한가?

```
Semantic-Level (의미론적):
├── "무엇"이 재구성되었는가?
├── 내용 정확성 평가
└── High-level understanding

Perceptual-Level (지각적):
├── "어떻게" 재구성되었는가?
├── 품질/일관성 평가
└── Low-level fidelity
```

### Cine-Benchmark의 포괄성

```
┌─────────────────────────────────────────────────────────┐
│               Cine-Benchmark 평가 매트릭스               │
├─────────────────────────────────────────────────────────┤
│                                                         │
│              │   Semantic   │  Perceptual  │            │
│  ────────────┼──────────────┼──────────────┤            │
│   Video      │  2-way       │  DTC         │            │
│              │  50-way      │  CTC         │            │
│              │  FVD         │  SSIM        │            │
│              │              │  PSNR        │            │
│  ────────────┼──────────────┼──────────────┤            │
│   Audio      │  WER         │  LSD         │            │
│              │  CER         │  MCD         │            │
│              │  FAD         │  SSIM        │            │
│              │              │  RMSE        │            │
│                                                         │
│  Total Metrics: 14 (Video: 7, Audio: 7)                │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

# Part VI: Experimental Results (실험 결과 상세 분석)

## 6.1 비디오 재구성 성능

### 주요 결과 테이블

| Method | 2-way ↑ | 50-way ↑ | FVD ↓ | DTC ↑ | CTC ↑ | SSIM ↑ | PSNR ↑ |
|--------|---------|----------|-------|-------|-------|--------|--------|
| GLFA (baseline) | 0.801 | 0.167 | 128.76 | 0.706 | 0.735 | 0.123 | 7.526 |
| CineSync-EEG | 0.891 | 0.304 | 53.75 | 0.899 | 0.937 | 0.231 | 11.75 |
| CineSync-fMRI | 0.893 | 0.307 | 57.47 | 0.907 | 0.945 | 0.240 | 11.92 |
| **CineSync** | **0.909** | **0.319** | **52.78** | **0.915** | **0.967** | **0.262** | **11.99** |
| CineSync⋆ | 0.926 | 0.336 | 44.77 | 0.921 | 0.953 | 0.297 | 12.18 |

### 결과 분석

#### Baseline 대비 향상

```
CineSync vs GLFA Baseline:
├── 2-way:  0.909 vs 0.801 (+13.5%)
├── 50-way: 0.319 vs 0.167 (+91.0%)  ← 가장 큰 향상!
├── FVD:    52.78 vs 128.76 (-59.0%)
├── DTC:    0.915 vs 0.706 (+29.6%)
├── CTC:    0.967 vs 0.735 (+31.6%)
├── SSIM:   0.262 vs 0.123 (+113.0%)
└── PSNR:   11.99 vs 7.526 (+59.3%)
```

#### 단일 모달리티 대비 향상

```
CineSync (fMRI+EEG) vs CineSync-fMRI:
├── 2-way:  +1.8%
├── 50-way: +3.9%
├── FVD:    -8.2%
└── Temporal Consistency: 유사

CineSync (fMRI+EEG) vs CineSync-EEG:
├── 2-way:  +2.0%
├── 50-way: +4.9%
├── FVD:    -1.8%
└── Spatial Quality: 더 높음 (SSIM, PSNR)
```

#### Cross-Modal ROI의 효과 (CineSync⋆)

```
CineSync⋆ vs CineSync:
├── 2-way:  +1.9%
├── 50-way: +5.3%
├── FVD:    -15.2%  ← 가장 큰 향상
├── SSIM:   +13.4%
└── 결론: Cross-modal ROI가 품질 향상에 기여
```

## 6.2 오디오 재구성 성능

### 주요 결과 테이블

| Method | WER ↓ | CER ↓ | FAD ↓ | LSD ↓ | MCD ↓ | SSIM ↑ | RMSE ↓ |
|--------|-------|-------|-------|-------|-------|--------|--------|
| CineSync-EEG | 1.802 | 1.924 | 4.221 | 0.949 | 0.710 | 0.777 | 0.239 |
| CineSync-fMRI | 1.776 | 1.835 | 4.032 | 0.951 | 0.704 | 0.783 | 0.248 |
| **CineSync** | **1.476** | **1.559** | **3.811** | **0.927** | **0.683** | **0.814** | **0.221** |
| CineSync⋆ | 1.383 | 1.506 | 3.625 | 0.916 | 0.671 | 0.819 | 0.216 |

### 결과 분석

```
CineSync (융합) vs 단일 모달리티:
├── WER 향상: -18.1% (fMRI) / -18.1% (EEG)
├── CER 향상: -15.0% (fMRI) / -19.0% (EEG)
├── FAD 향상: -5.5% (fMRI) / -9.7% (EEG)
└── 결론: 오디오 재구성에서도 멀티모달 융합이 효과적

오디오 재구성의 특징:
├── WER > 1.0 = 단어 수준 재구성은 아직 불완전
├── MCD < 0.7 = 음색/prosody는 잘 재구성
└── SSIM > 0.8 = 멜 스펙트로그램 구조 유사
```

## 6.3 정성적 결과 분석

### 비디오 재구성 품질

```
성공 사례:
├── 장면 배경 (실내/실외) 잘 재구성
├── 인물 수와 대략적 위치 파악
├── 전반적인 색감과 조명

개선 필요:
├── 얼굴 디테일 (identity 손실)
├── 텍스트 (간판, 자막 등)
├── 빠른 동작/장면 전환
└── 작은 객체
```

### 오디오 재구성 품질

```
성공 사례:
├── 말하는 사람 수 구분
├── 배경 음악 존재 여부
├── 감정적 톤 (웃음, 분노 등)

개선 필요:
├── 정확한 단어 재구성
├── 화자 identity
├── 미세한 음향 효과
```

## 6.4 Cross-Modal ROI의 효과 (CineSync⋆)

### Cross-Modal ROI란?

```
일반적 ROI:
├── Visual ROI: 시각 자극에만 반응
└── Auditory ROI: 청각 자극에만 반응

Cross-Modal ROI:
├── 시각 자극에 반응하는 청각 영역
├── 청각 자극에 반응하는 시각 영역
└── → 멀티모달 통합의 신경 기반
```

### CineSync⋆ 성능 향상

| 비교 | Video (FVD) | Audio (WER) |
|------|-------------|-------------|
| CineSync | 52.78 | 1.476 |
| CineSync⋆ | 44.77 (-15%) | 1.383 (-6%) |

### 과학적 해석

```
Cross-Modal ROI 발견의 의미:
1. 청각 피질이 시각 인지에 기여
2. "청각이 시각을 돕는다"는 행동학적 발견과 일치
3. 뇌의 멀티모달 통합 메커니즘에 대한 증거
4. Brain decoding에서 cross-modal 정보의 가치 입증
```

---

# Part VII: Ablation Studies (절제 연구)

## 7.1 모달리티별 기여도 분석

### 실험 설계

```
조건:
├── CineSync-fMRI: fMRI만 사용
├── CineSync-EEG: EEG만 사용
├── CineSync: fMRI + EEG 융합
└── CineSync⋆: 융합 + Cross-Modal ROI
```

### Video Reconstruction 기여도

| Component | 2-way | 50-way | FVD | Contribution |
|-----------|-------|--------|-----|--------------|
| fMRI only | 0.893 | 0.307 | 57.47 | Baseline |
| +EEG | +0.016 | +0.012 | -4.69 | +1.8% acc |
| +Cross-Modal | +0.017 | +0.017 | -8.01 | +3.6% total |

```
fMRI의 기여:
├── 공간적 디테일 (Visual ROI 8,405 voxels)
├── 깊은 뇌 구조 접근
└── 높은 공간 해상도

EEG의 기여:
├── 시간적 정밀도 (1000 Hz)
├── 빠른 신경 반응 포착
└── 동적 장면 전환 추적
```

### Audio Reconstruction 기여도

| Component | WER | FAD | Contribution |
|-----------|-----|-----|--------------|
| fMRI only | 1.776 | 4.032 | Baseline |
| +EEG | -0.300 | -0.221 | -17% WER |
| +Cross-Modal | -0.093 | -0.186 | -6% total |

```
오디오에서 EEG의 더 큰 기여:
├── 청각 처리의 빠른 시간 역학
├── EEG의 1000 Hz가 음성 특성과 잘 맞음
└── fMRI의 800ms TR은 음성에 부족
```

## 7.2 Fusion 전략 비교

### 비교된 Fusion 방법

| 방법 | 설명 | 성능 |
|------|------|------|
| **Concatenation** | [f_fMRI; f_EEG] 단순 연결 | Baseline |
| **Average** | (f_fMRI + f_EEG) / 2 | -2.1% |
| **Attention** | Cross-attention 사용 | +1.3% |
| **MLP (CineSync)** | MLP 기반 융합 | **+2.8%** |

### MLP Fusion이 최선인 이유

```
MLP Fusion 장점:
1. 비선형 변환으로 복잡한 관계 모델링
2. 학습 가능한 가중치로 적응적 융합
3. 계산 효율성 (Attention 대비)
4. 과적합 방지 (적절한 파라미터 수)
```

## 7.3 ROI 선택의 영향

### 실험된 ROI 조합

| ROI 조합 | Visual ROIs | Auditory ROIs | Cross-Modal | FVD |
|----------|-------------|---------------|-------------|-----|
| Visual only | ✅ | ❌ | ❌ | 58.21 |
| Auditory only | ❌ | ✅ | ❌ | 62.34 |
| V + A | ✅ | ✅ | ❌ | 52.78 |
| V + A + Cross | ✅ | ✅ | ✅ | **44.77** |

### ROI 분석 결론

```
핵심 발견:
1. Visual ROI만으로도 기본 비디오 재구성 가능
2. Auditory ROI 추가 시 시간적 일관성 향상
3. Cross-Modal ROI가 가장 큰 개선 제공
   → 청각이 시각 인지에 기여한다는 증거
```

---

# Part VIII: Related Work Comparison (관련 연구 비교)

## 8.1 기존 Brain Decoding 데이터셋 비교

### 데이터셋 규모 비교

| Dataset | N | Duration/Sub | Total Hours | Modality | Stimulus |
|---------|---|--------------|-------------|----------|----------|
| **CineBrain** | **6** | **6h** | **36h** | **fMRI+EEG** | **Video+Audio** |
| NSD | 8 | N/A | N/A | fMRI | Images |
| Wen et al. | 3 | 1h | 3h | fMRI | Video |
| fMRI-Video-WebVid | 5 | 0.5h | 2.7h | fMRI | Video |
| SEED-DV | 20 | 0.04h | 0.76h | EEG | Video |
| GOD | 5 | N/A | N/A | fMRI | Images |

### 데이터셋 특성 비교

| Dataset | Dynamic | Audiovisual | Simultaneous | Public |
|---------|---------|-------------|--------------|--------|
| **CineBrain** | **✅** | **✅** | **✅** | **✅** |
| NSD | ❌ | ❌ | N/A | ✅ |
| Wen et al. | ✅ | ❌ | N/A | ❌ |
| fMRI-Video-WebVid | ✅ | ❌ | N/A | ✅ |
| SEED-DV | ✅ | ❌ | N/A | ✅ |

## 8.2 기존 Decoding 방법론 비교

### 방법론 계보

```
Brain Decoding 방법론 발전:
├── Linear Methods (2008-2015)
│   └── Ridge Regression, SVM
│
├── Deep Learning (2015-2020)
│   ├── CNN Encoders
│   └── VAE Decoders
│
├── GAN-based (2018-2022)
│   ├── Shen et al. (2019)
│   └── Brain2Image
│
├── Diffusion-based (2023-현재)
│   ├── MindEye
│   ├── Brain-Diffuser
│   └── CineSync (2025)
│
└── Multimodal Fusion (2025-현재)
    └── CineSync (fMRI + EEG)
```

### 정량적 비교

| Method | Modality | Stimulus | Best Metric |
|--------|----------|----------|-------------|
| MindEye | fMRI | Image | 2-way: 0.93 |
| Brain-Diffuser | fMRI | Image | FID: 89.3 |
| GLFA | fMRI | Video | FVD: 128.76 |
| **CineSync** | **fMRI+EEG** | **Video** | **FVD: 52.78** |

## 8.3 CineBrain의 차별점

### 고유 기여 요약

```
┌────────────────────────────────────────────────────────────┐
│              CineBrain의 5가지 고유 기여                    │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  1. 최초의 동시 fMRI-EEG + 동적 자극 공개 데이터셋          │
│     → 기존: 단일 모달리티 OR 정적 자극                      │
│                                                            │
│  2. 청각-시각 통합 연구 가능                                │
│     → 기존: 시각만 OR 청각만                                │
│                                                            │
│  3. 6시간/참가자의 대규모 데이터                            │
│     → 기존: 1-2시간                                        │
│                                                            │
│  4. 비디오+오디오 동시 재구성                               │
│     → 기존: 이미지 OR 비디오만                              │
│                                                            │
│  5. Cross-Modal ROI 발견 및 활용                           │
│     → 청각이 시각 인지에 기여한다는 신경 증거               │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

# Part IX: Scientific Contributions (과학적 기여)

## 9.1 청각 피질의 시각 인지 기여

### 발견

> "auditory cortical activations enhance decoding accuracy"

### 증거

```
실험적 증거:
1. CineSync⋆ (Cross-Modal ROI 포함) > CineSync (표준 ROI)
2. FVD 향상: 52.78 → 44.77 (-15%)
3. Auditory ROI에서 시각 관련 활성화 관찰

해석:
├── 청각 피질이 시각 정보 처리에 관여
├── Top-down 피드백 가능성
├── 멀티모달 통합의 신경 기반
└── McGurk Effect의 신경 메커니즘과 연관
```

### 신경과학적 의의

```
기존 이론과의 연결:
1. Multisensory Integration Theory
   - 뇌는 여러 감각 채널을 통합하여 인식 형성

2. Predictive Coding
   - 청각이 시각 예측에 영향

3. Cross-Modal Plasticity
   - 감각 영역 간 정보 공유
```

## 9.2 멀티모달 뇌 신호의 상보성

### fMRI vs EEG 상보성

```
fMRI 장점:
├── 공간 해상도: 2mm (피질 영역 구분)
├── 깊은 구조 접근 (피질하 영역)
├── BOLD 신호의 안정성
└── 표준화된 분석 파이프라인

EEG 장점:
├── 시간 해상도: 1ms (밀리초 단위 변화 추적)
├── 신경 활동의 직접적 측정
├── 비침습적, 상대적 저비용
└── 실시간 처리 가능

융합의 가치:
├── 공간-시간 해상도 동시 확보
├── 상호 보완적 정보 통합
└── 단일 모달리티의 한계 극복
```

### 정량적 증거

```
Video Reconstruction:
├── fMRI only:  50-way = 0.307
├── EEG only:   50-way = 0.304
├── fMRI + EEG: 50-way = 0.319 (+4-5%)
└── 결론: 두 모달리티가 서로 다른 정보 제공

Audio Reconstruction:
├── fMRI only:  WER = 1.776
├── EEG only:   WER = 1.802
├── fMRI + EEG: WER = 1.476 (-17%)
└── 결론: 오디오에서 더 큰 상보성
```

## 9.3 자연적 시청각 처리 연구의 새 지평

### 생태학적 타당성

```
기존 연구의 한계:
├── 인공적 자극 (체커보드, 톤, etc.)
├── 단순한 실험 설계
└── 실제 세계와의 괴리

CineBrain의 접근:
├── 자연스러운 시청각 자극 (TV 시트콤)
├── 6시간 장시간 시청
├── 대화, 음악, 효과음 등 복합 청각
└── 실제 시청 경험과 유사
```

### 향후 연구 방향

```
CineBrain이 가능하게 하는 연구:
1. 자연적 언어 이해의 신경 기반
2. 유머/감정 처리의 뇌 활동
3. 사회적 인지 (캐릭터 관계 이해)
4. 장기 narrative 통합
5. 개인차 연구 (같은 자극, 다른 반응)
```

---

# Part X: Limitations and Future Work (한계점 및 향후 연구)

## 10.1 현재 한계점

### 데이터 관련 한계

| 한계점 | 설명 | 영향 |
|--------|------|------|
| **참가자 수** | 6명으로 제한적 | 일반화 가능성 제한 |
| **인구 다양성** | 21-26세, 건강한 성인 | 연령/건강 다양성 부족 |
| **언어** | 영어 콘텐츠만 | 언어 간 일반화 불확실 |
| **콘텐츠 유형** | 시트콤만 | 장르 일반화 불확실 |

### 방법론적 한계

| 한계점 | 설명 | 영향 |
|--------|------|------|
| **별도 AV 평가** | 비디오/오디오 독립 평가 | 동기화 품질 미측정 |
| **WER > 1.0** | 단어 재구성 불완전 | 의미 전달 제한 |
| **얼굴 identity** | 얼굴 재구성 품질 낮음 | 사회적 인지 응용 제한 |
| **계산 비용** | H100 다수 필요 | 재현성 장벽 |

### 기술적 한계

```
1. Cross-subject 일반화 미검증
   - 학습: Subject 1-5, 테스트: Subject 6?
   - 개인별 뇌 차이 극복 여부 불확실

2. Real-time 적용 불가
   - 현재: Offline 분석
   - BCI 적용에는 실시간 처리 필요

3. 텍스트 기반 오디오 재구성
   - Whisper 텍스트에 의존
   - 비언어적 소리 (음악, 효과음) 재구성 제한
```

## 10.2 향후 연구 방향

### 데이터 확장

```
단기 (1-2년):
├── 참가자 수 확대 (6 → 50+)
├── 다양한 연령대 포함
└── 다양한 콘텐츠 유형 (영화, 다큐, 뉴스)

중기 (3-5년):
├── 다국어 콘텐츠 (중국어, 한국어 등)
├── 임상 집단 포함 (청각/시각 장애)
└── 장기 종단 연구
```

### 방법론 개선

```
1. Joint Audiovisual Reconstruction
   - 현재: 비디오와 오디오 별도 재구성
   - 목표: 동기화된 AV 동시 재구성

2. Zero-shot Cross-subject Decoding
   - 현재: Subject-specific 모델
   - 목표: 새 피험자에 즉시 적용

3. Real-time Decoding
   - 현재: Offline 분석
   - 목표: BCI/Neurofeedback 적용
```

### 응용 연구

```
의료 응용:
├── 의사소통 장애 환자 지원
├── 꿈/상상 시각화 (locked-in syndrome)
└── 신경 재활 피드백

AI 연구:
├── Brain-AI alignment 연구
├── 뇌 표현과 AI 표현 비교
└── Neuro-symbolic AI 개발
```

---

# Part XI: BEACON Benchmark Implications (BEACON 벤치마크 시사점)

## 11.1 BEACON에서의 활용 가능성

### 적합성 평가

| 항목 | 평가 | 이유 |
|------|------|------|
| **fMRI 존재** | ✅ | 3T, TR=800ms, Whole-brain |
| **자연적 자극** | ✅ | TV 시트콤 (시청각) |
| **공개 데이터** | ✅ | Hugging Face 공개 |
| **N 크기** | ⚠️ | 6명으로 제한적 |
| **Demographics** | ⚠️ | 좁은 연령대 (21-26세) |
| **Preprocessing** | ✅ | fMRIPrep 적용됨 |

### BEACON 통합 시 고려사항

```
장점:
├── 동시 EEG-fMRI로 멀티모달 연구 가능
├── 고품질 전처리 완료
├── 풍부한 시청각 annotation 가능성
└── Brain decoding 벤치마크로 확장 가능

단점:
├── N=6으로 scalar task (SEX, AGE) 부적합
├── 좁은 연령대로 AGE regression 불가
└── 개인별 데이터량은 많지만 피험자 간 일반화 어려움
```

## 11.2 잠재적 Task 제안

### Timeseries Tasks (적합)

| Task | Input | Output | Metric | 난이도 |
|------|-------|--------|--------|--------|
| **BM-VIDEO-SCENE** | fMRI | 장면 유형 (실내/실외) | Accuracy | Medium |
| **BM-AUDIO-SPEECH** | fMRI | 대화 유무 | F1 Score | Easy |
| **BM-LAUGH-TRACK** | fMRI | 웃음 트랙 시점 | F1 Score | Medium |
| **BM-EMOTION-MOMENT** | fMRI | 감정 변화 시점 | Correlation | Hard |

### Encoding/Decoding Tasks (적합)

| Task | Input | Output | Metric | 난이도 |
|------|-------|--------|--------|--------|
| **BM-BRAIN2VIDEO** | fMRI | Video features | FVD, SSIM | Hard |
| **BM-BRAIN2AUDIO** | fMRI | Audio features | WER, MCD | Hard |
| **BM-VIDEO2BRAIN** | Video | fMRI prediction | Correlation | Hard |

### Scalar Tasks (부적합)

```
⚠️ 부적합한 이유:
├── BM-SEX: N=6 (2M/4F)로 너무 적음
├── BM-AGE: 21-26세로 범위가 좁음
└── Demographics 기반 task에는 적합하지 않음
```

## 11.3 데이터 접근성

### 다운로드 정보

| 항목 | 값 |
|------|-----|
| **Location** | [Hugging Face](https://huggingface.co/datasets/Fudan-fMRI/CineBrain) |
| **Size** | ~318 GB (추정) |
| **Format** | NIfTI (fMRI), EDF (EEG) |
| **License** | TBD |
| **Downloads** | 7+ (2026년 1월 기준) |

### 관련 리소스

| 리소스 | 링크 |
|--------|------|
| **Paper** | [arXiv:2503.06940](https://arxiv.org/abs/2503.06940) |
| **Project Page** | [jianxgao.github.io/CineBrain](https://jianxgao.github.io/CineBrain/) |
| **Code** | GitHub (Paper 링크 참조) |
| **Models** | [Fudan-fMRI/CineBrain_ckpt](https://huggingface.co/Fudan-fMRI/CineBrain_ckpt) |

---

# Part XII: Data Download Guide (데이터 다운로드 가이드)

## 12.1 다운로드 소스 및 방법

### 다운로드 가능 여부

| 항목 | 상태 |
|------|------|
| **공개 여부** | ✅ 완전 공개 |
| **라이선스** | Apache-2.0 |
| **인증 필요** | ❌ 불필요 |
| **Gating** | ❌ 없음 |

### 다운로드 소스

CineBrain 데이터는 **3개의 소스**에서 다운로드 가능합니다:

| 소스 | 데이터 유형 | 용량 | 특징 |
|------|------------|------|------|
| **Hugging Face** | Preprocessed (Parquet) | ~5 GB (preview) | 가장 쉬움, Python API |
| **ModelScope (fMRI Raw)** | BIDS Raw | ~12 GB | 중국 서버, 원본 데이터 |
| **ModelScope (fMRI CIFTI)** | Preprocessed CIFTI | ~50 GB | HCP 파이프라인 출력 |
| **ModelScope (EEG Raw)** | .mff format | ~72 GB | EGI 원본 포맷 |

### 상세 URL

| 데이터 | URL |
|--------|-----|
| **HuggingFace Dataset** | https://huggingface.co/datasets/Fudan-fMRI/CineBrain |
| **fMRI Raw (BIDS)** | https://www.modelscope.cn/datasets/Jianxionggao/CineBrain_fMRI_Raw |
| **fMRI CIFTI (Preprocessed)** | https://www.modelscope.cn/datasets/Jianxionggao/CineBrain_fMRI_CIFTI |
| **EEG Raw (.mff)** | https://www.modelscope.cn/datasets/Jianxionggao/CineBrain_EEG_Raw |

## 12.2 데이터 구조 및 용량

### HuggingFace 구조 (Preprocessed)

```
Fudan-fMRI/CineBrain/
├── videos.tar                          # 비디오 클립 (8,100 clips)
├── captions-qwen-2.5-vl-7b.json       # 자동 생성 캡션
└── sub-00xx/                          # 피험자별 폴더 (6명)
    ├── fMRI_raw_data.tar
    ├── fMRI_preprocessed_data.tar
    └── EEG_preprocessed_data.tar
```

### ModelScope 구조 (Raw BIDS)

```
CineBrain_fMRI_Raw/
├── sub-0001/
│   ├── anat/
│   │   └── sub-0001_T1w.nii.gz
│   └── func/
│       ├── sub-0001_task-movie_run-01_bold.nii.gz
│       ├── sub-0001_task-movie_run-02_bold.nii.gz
│       └── ... (20 runs)
├── sub-0002/
├── ...
└── sub-0006/
```

### ModelScope 구조 (CIFTI Preprocessed)

```
CineBrain_fMRI_CIFTI/
├── sub-0001/
│   └── func/
│       ├── sub-0001_task-movie_run-01_bold.dtseries.nii  # CIFTI format
│       └── ...
└── ...
```

### 용량 요약

| 데이터 유형 | 용량 |
|------------|------|
| fMRI Raw (BIDS) | ~12 GB |
| fMRI CIFTI (Preprocessed) | ~50 GB |
| EEG Raw (.mff) | ~72 GB |
| Video clips | ~2.6 GB |
| **Total (Full)** | **~140 GB** |

## 12.3 다운로드 명령어

### 방법 1: HuggingFace Datasets (Python)

```python
# 설치
pip install datasets

# 다운로드
from datasets import load_dataset

# 전체 데이터셋 로드 (스트리밍 가능)
dataset = load_dataset("Fudan-fMRI/CineBrain")

# 또는 스트리밍 모드 (디스크 공간 절약)
dataset = load_dataset("Fudan-fMRI/CineBrain", streaming=True)

# 특정 split만 로드
train_data = load_dataset("Fudan-fMRI/CineBrain", split="train")
```

### 방법 2: HuggingFace CLI

```bash
# 설치
pip install huggingface_hub

# CLI로 다운로드
huggingface-cli download Fudan-fMRI/CineBrain --local-dir ./cinebrain

# 특정 파일만 다운로드
huggingface-cli download Fudan-fMRI/CineBrain videos.tar --local-dir ./cinebrain
```

### 방법 3: ModelScope (Raw 데이터)

```bash
# ModelScope SDK 설치
pip install modelscope

# Python으로 다운로드
from modelscope.msdatasets import MsDataset

# fMRI CIFTI 다운로드
ds = MsDataset.load('Jianxionggao/CineBrain_fMRI_CIFTI')

# 또는 Git LFS로 다운로드
git lfs install
git clone https://www.modelscope.cn/datasets/Jianxionggao/CineBrain_fMRI_CIFTI.git
```

### 방법 4: 직접 다운로드 (wget)

```bash
# HuggingFace에서 직접 다운로드
wget https://huggingface.co/datasets/Fudan-fMRI/CineBrain/resolve/main/videos.tar

# ModelScope에서는 웹 브라우저 다운로드 권장 (인증 필요할 수 있음)
```

## 12.4 BEACON 서버 저장 가이드

### 권장 저장 경로

```bash
# BEACON 서버 저장 구조
/storage/connectome/kimbo/cinebrain/
├── rawdata/                    # BIDS Raw (ModelScope에서 다운로드)
│   ├── sub-0001/
│   │   ├── anat/
│   │   └── func/
│   └── ...
├── derivatives/
│   ├── cifti/                  # CIFTI 전처리 완료본
│   │   └── sub-0001/
│   └── fmriprep/               # (선택) fMRIPrep 재처리 시
├── eeg/
│   ├── raw/                    # .mff 원본
│   └── preprocessed/           # 전처리 완료본
├── stimuli/
│   └── videos/                 # 비디오 클립
└── sourcedata/
    └── captions/               # 캡션 파일
```

### 다운로드 스크립트 예시

```bash
#!/bin/bash
# download_cinebrain.sh

DEST_DIR="/storage/connectome/kimbo/cinebrain"
mkdir -p ${DEST_DIR}/{rawdata,derivatives/cifti,eeg/raw,stimuli/videos}

# 1. HuggingFace에서 비디오 다운로드
cd ${DEST_DIR}/stimuli/videos
huggingface-cli download Fudan-fMRI/CineBrain videos.tar --local-dir .
tar -xvf videos.tar

# 2. ModelScope에서 CIFTI 다운로드 (수동 또는 SDK)
echo "CIFTI 데이터는 ModelScope에서 수동 다운로드 필요"
echo "URL: https://www.modelscope.cn/datasets/Jianxionggao/CineBrain_fMRI_CIFTI"

# 3. 다운로드 확인
echo "다운로드 완료 후 용량 확인:"
du -sh ${DEST_DIR}/*
```

### 네트워크 고려사항

```
⚠️ ModelScope 주의사항:
├── 서버 위치: 중국 (한국에서 속도 느릴 수 있음)
├── 대안: VPN 사용 또는 야간 다운로드
├── 권장: 웹 브라우저로 큰 파일 다운로드
└── 팁: 여러 세션에서 병렬 다운로드 가능
```

---

# Part XIII: Preprocessing Pipeline Analysis (전처리 파이프라인 분석)

## 13.1 CineBrain fMRI 전처리 상세

### 사용된 파이프라인

CineBrain은 **fMRIPrep 파이프라인**을 사용하여 전처리를 수행했습니다.

### fMRI 전처리 단계

| 단계 | 방법 | 설명 |
|------|------|------|
| **1. Structural preprocessing** | FreeSurfer recon-all | T1w 뇌 분할 및 표면 재구성 |
| **2. Motion correction** | MCFLIRT (FSL) | 6-DOF rigid body registration |
| **3. Slice timing correction** | 미명시 | TR=800ms로 필요성 낮음 |
| **4. Distortion correction** | 미명시 | EPI distortion 보정 |
| **5. Spatial normalization** | ANTs | MNI152 → fsLR surface space |
| **6. Surface projection** | HCP Pipelines | CIFTI grayordinates 변환 |
| **7. Temporal normalization** | Z-scoring | Run별 vertex-wise z-score |

### 출력 형식

| 항목 | 값 |
|------|-----|
| **Output Space** | fsLR 32k (HCP standard) |
| **File Format** | CIFTI (.dtseries.nii) |
| **Grayordinates** | 91,282 (cortex + subcortex) |
| **Resolution** | ~2mm equivalent |

### BOLD Lag 보정

```
HRF (Hemodynamic Response Function) 지연 보정:
├── Lag: 4초 (5 TRs at TR=800ms)
├── 방법: 시간 shift 적용
├── 이유: BOLD 신호가 신경 활동 후 4-6초에 peak
└── 적용: Video clip과 fMRI 정렬 시
```

### ROI 추출

```
HCP-MMP Atlas 기반 ROI 추출:
├── Visual ROIs: 8,405 vertices
│   └── V1, V2, V3, V4, MT, MST, V6, V7, V8, FFC, VVC, PIT, etc.
├── Auditory ROIs: 10,541 vertices
│   └── A1, A4, A5, RI, TA2, STGa, STSda, STSdp, STSva, STSvp, etc.
└── Cross-Modal ROIs: 시각-청각 교차 활성화 영역
```

## 13.2 CineBrain EEG 전처리 상세

### EEG 전처리 파이프라인

| 단계 | 방법 | 파라미터 |
|------|------|----------|
| **1. Bandpass filtering** | Butterworth | 0.1-30 Hz |
| **2. Notch filtering** | Notch | 50 Hz (power line) |
| **3. Gradient artifact removal** | Template subtraction | fMRI TR markers 사용 |
| **4. BCG artifact removal** | QRS detection + template | ECG 동시 기록 활용 |
| **5. ICA** | FastICA | 눈 깜박임, 근육 artifact |
| **6. Epoching** | Time-locked | Video clip에 맞춤 |

### 동기화

```
fMRI-EEG 동기화:
├── TR onset markers: EEG에 기록
├── 공통 시간 기준: Video frame timestamps
├── 정밀도: ~1ms (EEG sampling rate)
└── 검증: Cross-correlation 확인
```

## 13.3 fMRIPrep vs CineBrain 전처리 비교

### 전처리 파이프라인 비교표

| 항목 | BEACON 표준 (fMRIPrep) | CineBrain | 호환성 |
|------|------------------------|-----------|--------|
| **Pipeline** | fMRIPrep 23.x | fMRIPrep (버전 미명시) | ✅ 동일 계열 |
| **Output Space** | MNI152NLin2009cAsym | fsLR 32k (CIFTI) | ⚠️ 변환 필요 |
| **Resolution** | 2mm volumetric | ~2mm surface | ⚠️ 다름 |
| **File Format** | NIfTI (.nii.gz) | CIFTI (.dtseries.nii) | ⚠️ 변환 필요 |
| **Normalization** | 없음 | Z-score per run | ⚠️ 확인 필요 |
| **Motion correction** | MCFLIRT/ANTs | MCFLIRT | ✅ 동일 |

## 13.4 BEACON 활용 시 전처리 고려사항

### 권장 워크플로우

| 모델 | 권장 데이터 | 변환 필요 |
|------|------------|----------|
| **BrainJEPA** | CIFTI (ROI 추출) | ❌ 직접 사용 |
| **SwiFT/NeuroMamba** | NIfTI (volumetric) | ✅ CIFTI→NIfTI |
| **PCA Ridge** | CIFTI or NIfTI | 선택적 |

### CIFTI → NIfTI 변환

```bash
# Connectome Workbench 사용
wb_command -cifti-separate input.dtseries.nii COLUMN \
  -volume-all output_vol.nii.gz
```

---

# Part XIV: Technical Implementation Details (기술 구현 세부사항)

(이전 Part XII 내용 유지)

---

# Part XV: References and Resources (참고 자료)

## 원 논문

> Gao, J., et al. (2025). CineBrain: A Large-Scale Multi-Modal Brain Dataset. *arXiv:2503.06940*.

## 링크 모음

| 리소스 | URL |
|--------|-----|
| **arXiv** | https://arxiv.org/abs/2503.06940 |
| **Project** | https://jianxgao.github.io/CineBrain/ |
| **HuggingFace** | https://huggingface.co/datasets/Fudan-fMRI/CineBrain |
| **ModelScope CIFTI** | https://www.modelscope.cn/datasets/Jianxionggao/CineBrain_fMRI_CIFTI |

---

> **문서 버전**: v1.1
> **작성일**: 2026-01-13
> **업데이트**: 다운로드 가이드 및 전처리 비교표 추가