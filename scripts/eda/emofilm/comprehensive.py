#!/usr/bin/env python3
"""
Emo-FilM Emotion Annotation Comprehensive EDA
==============================================

CPM(Component Process Model) 기반 50개 emotion 변수에 대한 심층 EDA

Author: Claude (with Bogyeom)
Date: 2026-01-12
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
from sklearn.decomposition import PCA
from sklearn.cross_decomposition import CCA
from sklearn.preprocessing import StandardScaler
import networkx as nx
import json
import gzip
from pathlib import Path
from itertools import combinations
import warnings
warnings.filterwarnings('ignore')

# ============================================================
# Configuration
# ============================================================

# 데이터 경로
DATA_DIR = Path("/storage/bigdata/Emo-FilM/annotations/derivatives")
OUTPUT_DIR = Path("/scratch/connectome/kimbo/beacon-benchmark/docs/datasets/emofilm/eda_results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 변수 이름 매핑
VARIABLE_NAMES = [
    'Standards', 'PleasantSelf', 'SocialNorms', 'PleasantOther', 'GoalsOther',
    'Controlled', 'Predictable', 'Suddenly', 'Agent', 'Urgency',  # Appraisal (10)
    'Lips', 'Tears', 'Eyebrows', 'Smile', 'Frown',  # Motor Expression (5)
    'Stop', 'Undo', 'Repeat', 'Oppose', 'Attention',
    'Tackle', 'Command', 'Support', 'Move', 'Care',  # Motivation (10)
    'Bad', 'Good', 'Calm', 'Strong', 'IntenseEmotion',  # Feeling (5)
    'Alert', 'AtEase', 'Muscle', 'Heartrate', 'Throat', 'Stomach', 'Warm',  # Physiological (7)
    'Anger', 'Guilt', 'WarmHeartedness', 'Disgust', 'Happiness', 'Fear',
    'Regard', 'Anxiety', 'Satisfaction', 'Pride', 'Surprise', 'Love', 'Sad'  # Discrete Emotion (13)
]

# 도메인 매핑 (0-indexed)
DOMAIN_MAPPING = {
    'Appraisal': list(range(0, 10)),           # 0-9
    'Motor Expression': list(range(10, 15)),   # 10-14
    'Motivation': list(range(15, 25)),         # 15-24
    'Feeling': list(range(25, 30)),            # 25-29
    'Physiological': list(range(30, 37)),      # 30-36
    'Discrete Emotion': list(range(37, 50))    # 37-49
}

DOMAIN_COLORS = {
    'Appraisal': '#E74C3C',
    'Motor Expression': '#3498DB',
    'Motivation': '#2ECC71',
    'Feeling': '#9B59B6',
    'Physiological': '#F39C12',
    'Discrete Emotion': '#1ABC9C'
}

# 영화 정보 (장르 포함)
FILM_INFO = {
    'AfterTheRain': {'genre': 'Drama', 'primary_emotion': 'Sad'},
    'BetweenViewings': {'genre': 'Drama/Experimental', 'primary_emotion': 'Mixed'},
    'BigBuckBunny': {'genre': 'Comedy', 'primary_emotion': 'Happiness'},
    'Chatter': {'genre': 'Thriller', 'primary_emotion': 'Anxiety'},
    'FirstBite': {'genre': 'Comedy', 'primary_emotion': 'Happiness'},
    'LessonLearned': {'genre': 'Drama', 'primary_emotion': 'WarmHeartedness'},
    'Payload': {'genre': 'Thriller', 'primary_emotion': 'Fear'},
    'Sintel': {'genre': 'Drama', 'primary_emotion': 'Sad'},
    'Spaceman': {'genre': 'Sci-Fi', 'primary_emotion': 'Mixed'},
    'Superhero': {'genre': 'Comedy', 'primary_emotion': 'Happiness'},
    'TearsOfSteel': {'genre': 'Sci-Fi', 'primary_emotion': 'Mixed'},
    'TheSecretNumber': {'genre': 'Thriller', 'primary_emotion': 'Anxiety'},
    'ToClaireFromSonny': {'genre': 'Drama', 'primary_emotion': 'Sad'},
    'YouAgain': {'genre': 'Drama', 'primary_emotion': 'Mixed'}
}

# 장르 그룹
GENRE_GROUPS = {
    'Comedy': ['BigBuckBunny', 'FirstBite', 'Superhero'],
    'Drama': ['AfterTheRain', 'BetweenViewings', 'LessonLearned', 'Sintel', 'ToClaireFromSonny', 'YouAgain'],
    'Thriller': ['Chatter', 'Payload', 'TheSecretNumber'],
    'Sci-Fi': ['Spaceman', 'TearsOfSteel']
}

# 시각화 설정
plt.rcParams['figure.dpi'] = 150
plt.rcParams['savefig.dpi'] = 150
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10

# ============================================================
# Data Loading Functions
# ============================================================

def load_combined_data():
    """통합 annotation 데이터 로드"""
    filepath = DATA_DIR / "C_Annot_FILMS_stim.tsv.gz"
    with gzip.open(filepath, 'rt') as f:
        data = pd.read_csv(f, sep='\t', header=None)
    data.columns = VARIABLE_NAMES
    return data

def load_film_data():
    """개별 영화별 데이터 로드"""
    film_data = {}
    for film in FILM_INFO.keys():
        filepath = DATA_DIR / f"Annot_{film}_stim.tsv.gz"
        if filepath.exists():
            with gzip.open(filepath, 'rt') as f:
                data = pd.read_csv(f, sep='\t', header=None)
            data.columns = VARIABLE_NAMES
            film_data[film] = data
    return film_data

# ============================================================
# Analysis Functions
# ============================================================

def compute_domain_stats(data):
    """도메인별 통계 계산"""
    stats_list = []
    for domain, indices in DOMAIN_MAPPING.items():
        domain_data = data.iloc[:, indices]
        for i, idx in enumerate(indices):
            var_name = VARIABLE_NAMES[idx]
            col_data = data.iloc[:, idx]
            stats_list.append({
                'domain': domain,
                'variable': var_name,
                'mean': col_data.mean(),
                'std': col_data.std(),
                'min': col_data.min(),
                'max': col_data.max(),
                'skewness': stats.skew(col_data),
                'kurtosis': stats.kurtosis(col_data)
            })
    return pd.DataFrame(stats_list)

def compute_within_domain_corr(data):
    """도메인 내 상관관계 계산"""
    within_corr = {}
    for domain, indices in DOMAIN_MAPPING.items():
        domain_data = data.iloc[:, indices]
        corr_matrix = domain_data.corr()
        # 대각선 제외 평균 상관계수
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
        within_corr[domain] = {
            'matrix': corr_matrix,
            'mean_corr': corr_matrix.values[mask].mean(),
            'variables': [VARIABLE_NAMES[i] for i in indices]
        }
    return within_corr

def compute_between_domain_corr(data):
    """도메인 간 상관관계 계산"""
    domains = list(DOMAIN_MAPPING.keys())
    n_domains = len(domains)
    between_corr = np.zeros((n_domains, n_domains))

    for i, domain1 in enumerate(domains):
        for j, domain2 in enumerate(domains):
            if i == j:
                # 도메인 내 평균 상관계수
                indices = DOMAIN_MAPPING[domain1]
                domain_data = data.iloc[:, indices]
                corr_matrix = domain_data.corr().values
                mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
                between_corr[i, j] = corr_matrix[mask].mean() if mask.sum() > 0 else 1.0
            else:
                # 도메인 간 상관계수
                indices1 = DOMAIN_MAPPING[domain1]
                indices2 = DOMAIN_MAPPING[domain2]
                corr_vals = []
                for idx1 in indices1:
                    for idx2 in indices2:
                        corr_vals.append(np.corrcoef(data.iloc[:, idx1], data.iloc[:, idx2])[0, 1])
                between_corr[i, j] = np.mean(corr_vals)

    return pd.DataFrame(between_corr, index=domains, columns=domains)

def perform_cca_analysis(data, domain1, domain2, n_components=3):
    """두 도메인 간 CCA 분석"""
    indices1 = DOMAIN_MAPPING[domain1]
    indices2 = DOMAIN_MAPPING[domain2]

    X = data.iloc[:, indices1].values
    Y = data.iloc[:, indices2].values

    # n_components는 두 도메인 중 작은 변수 수로 제한
    n_comp = min(n_components, len(indices1), len(indices2))

    cca = CCA(n_components=n_comp)
    X_c, Y_c = cca.fit_transform(X, Y)

    # Canonical correlations
    canonical_corrs = []
    for i in range(n_comp):
        r = np.corrcoef(X_c[:, i], Y_c[:, i])[0, 1]
        canonical_corrs.append(r)

    return {
        'canonical_correlations': canonical_corrs,
        'x_loadings': cca.x_loadings_,
        'y_loadings': cca.y_loadings_,
        'x_variables': [VARIABLE_NAMES[i] for i in indices1],
        'y_variables': [VARIABLE_NAMES[i] for i in indices2]
    }

def perform_pca_analysis(data, n_components=10):
    """PCA 분석"""
    scaler = StandardScaler()
    data_scaled = scaler.fit_transform(data)

    pca = PCA(n_components=n_components)
    pca_result = pca.fit_transform(data_scaled)

    return {
        'explained_variance_ratio': pca.explained_variance_ratio_,
        'cumulative_variance': np.cumsum(pca.explained_variance_ratio_),
        'loadings': pca.components_,
        'transformed': pca_result
    }

def compute_genre_profiles(film_data):
    """장르별 emotion profile 계산"""
    genre_profiles = {}

    for genre, films in GENRE_GROUPS.items():
        genre_data = []
        for film in films:
            if film in film_data:
                genre_data.append(film_data[film].mean())

        if genre_data:
            genre_profiles[genre] = pd.DataFrame(genre_data).mean()

    return pd.DataFrame(genre_profiles)

# ============================================================
# Visualization Functions
# ============================================================

def plot_domain_distributions(data, output_path):
    """도메인별 분포 violin plot"""
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.flatten()

    for idx, (domain, indices) in enumerate(DOMAIN_MAPPING.items()):
        ax = axes[idx]
        domain_data = data.iloc[:, indices]

        # Melt for violin plot
        melted = domain_data.melt(var_name='Variable', value_name='Value')

        sns.violinplot(data=melted, x='Variable', y='Value', ax=ax,
                       color=DOMAIN_COLORS[domain], alpha=0.7, inner='box')
        ax.set_title(f'{domain} (n={len(indices)})', fontweight='bold')
        ax.set_xlabel('')
        ax.tick_params(axis='x', rotation=45)
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)

    plt.suptitle('Emotion Variable Distributions by Domain', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_correlation_heatmap_clustered(data, output_path):
    """Hierarchical clustered correlation heatmap"""
    corr_matrix = data.corr()

    # Clustermap (compatible with older seaborn versions)
    g = sns.clustermap(corr_matrix, method='ward', cmap='RdBu_r', center=0,
                       figsize=(16, 14),
                       xticklabels=True, yticklabels=True,
                       vmin=-1, vmax=1)

    g.ax_heatmap.set_xticklabels(g.ax_heatmap.get_xticklabels(), rotation=45, ha='right', fontsize=7)
    g.ax_heatmap.set_yticklabels(g.ax_heatmap.get_yticklabels(), fontsize=7)

    plt.suptitle('Hierarchical Clustered Correlation Matrix (50 Emotion Variables)',
                 fontsize=14, fontweight='bold', y=1.02)

    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_within_domain_correlations(within_corr, output_path):
    """도메인 내 상관관계 히트맵 (6 subplots)"""
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    axes = axes.flatten()

    for idx, (domain, data) in enumerate(within_corr.items()):
        ax = axes[idx]
        corr_matrix = data['matrix']

        mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=0)

        sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f',
                    cmap='RdBu_r', center=0, ax=ax, vmin=-1, vmax=1,
                    annot_kws={'size': 8}, square=True)
        ax.set_title(f'{domain}\n(Mean r = {data["mean_corr"]:.3f})', fontweight='bold')
        ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right', fontsize=8)
        ax.set_yticklabels(ax.get_yticklabels(), fontsize=8)

    plt.suptitle('Within-Domain Correlations', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_between_domain_correlations(between_corr, output_path):
    """도메인 간 평균 상관관계 히트맵"""
    fig, ax = plt.subplots(figsize=(10, 8))

    sns.heatmap(between_corr, annot=True, fmt='.3f', cmap='RdBu_r',
                center=0, ax=ax, vmin=-0.6, vmax=0.6, square=True,
                annot_kws={'size': 11})

    ax.set_title('Between-Domain Mean Correlations', fontsize=14, fontweight='bold')
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_cca_results(cca_results, output_path):
    """CCA 핵심 5쌍 결과 시각화"""
    fig, axes = plt.subplots(1, 5, figsize=(18, 4))

    for idx, (pair_name, result) in enumerate(cca_results.items()):
        ax = axes[idx]
        canonical_corrs = result['canonical_correlations']

        bars = ax.bar(range(1, len(canonical_corrs) + 1), canonical_corrs,
                      color=sns.color_palette('viridis', len(canonical_corrs)))
        ax.set_xlabel('Canonical Variate')
        ax.set_ylabel('Correlation')
        ax.set_title(pair_name, fontsize=9, fontweight='bold')
        ax.set_ylim(0, 1)
        ax.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5)

        # 값 표시
        for bar, val in zip(bars, canonical_corrs):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                    f'{val:.2f}', ha='center', va='bottom', fontsize=8)

    plt.suptitle('CCA: Canonical Correlations by Domain Pair', fontsize=12, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_cca_all_pairs_matrix(data, output_path):
    """전체 15쌍 CCA 매트릭스"""
    domains = list(DOMAIN_MAPPING.keys())
    n_domains = len(domains)
    cca_matrix = np.zeros((n_domains, n_domains))

    for i, domain1 in enumerate(domains):
        for j, domain2 in enumerate(domains):
            if i == j:
                cca_matrix[i, j] = 1.0
            elif i < j:
                result = perform_cca_analysis(data, domain1, domain2, n_components=1)
                cca_matrix[i, j] = result['canonical_correlations'][0]
                cca_matrix[j, i] = result['canonical_correlations'][0]

    fig, ax = plt.subplots(figsize=(10, 8))

    sns.heatmap(cca_matrix, annot=True, fmt='.3f', cmap='YlOrRd',
                ax=ax, vmin=0.5, vmax=1, square=True,
                xticklabels=domains, yticklabels=domains,
                annot_kws={'size': 11})

    ax.set_title('CCA: First Canonical Correlation (All 15 Domain Pairs)',
                 fontsize=14, fontweight='bold')
    ax.set_xticklabels(ax.get_xticklabels(), rotation=45, ha='right')

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

    return cca_matrix

def plot_cca_loadings(cca_result, pair_name, output_path):
    """CCA variable loadings 시각화"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # X loadings
    ax1 = axes[0]
    x_loadings = cca_result['x_loadings'][:, 0]  # First canonical variate
    y_pos = np.arange(len(cca_result['x_variables']))
    colors = ['#E74C3C' if v > 0 else '#3498DB' for v in x_loadings]
    ax1.barh(y_pos, x_loadings, color=colors)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(cca_result['x_variables'])
    ax1.set_xlabel('Loading on CV1')
    ax1.set_title(f'{pair_name.split(" ↔ ")[0]} Loadings')
    ax1.axvline(x=0, color='gray', linestyle='--', alpha=0.5)

    # Y loadings
    ax2 = axes[1]
    y_loadings = cca_result['y_loadings'][:, 0]
    y_pos = np.arange(len(cca_result['y_variables']))
    colors = ['#E74C3C' if v > 0 else '#3498DB' for v in y_loadings]
    ax2.barh(y_pos, y_loadings, color=colors)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(cca_result['y_variables'])
    ax2.set_xlabel('Loading on CV1')
    ax2.set_title(f'{pair_name.split(" ↔ ")[1]} Loadings')
    ax2.axvline(x=0, color='gray', linestyle='--', alpha=0.5)

    plt.suptitle(f'CCA Loadings: {pair_name}', fontsize=12, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_pca_results(pca_result, output_path_variance, output_path_biplot):
    """PCA 결과 시각화"""
    # Scree plot
    fig, ax = plt.subplots(figsize=(10, 6))

    n_components = len(pca_result['explained_variance_ratio'])
    x = range(1, n_components + 1)

    ax.bar(x, pca_result['explained_variance_ratio'], alpha=0.7, label='Individual')
    ax.plot(x, pca_result['cumulative_variance'], 'ro-', label='Cumulative')
    ax.axhline(y=0.8, color='gray', linestyle='--', alpha=0.5, label='80% threshold')

    ax.set_xlabel('Principal Component')
    ax.set_ylabel('Explained Variance Ratio')
    ax.set_title('PCA: Explained Variance', fontsize=14, fontweight='bold')
    ax.legend()
    ax.set_xticks(x)

    plt.tight_layout()
    plt.savefig(output_path_variance, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path_variance}")

    # Biplot (PC1 vs PC2)
    fig, ax = plt.subplots(figsize=(12, 10))

    loadings = pca_result['loadings']

    # Plot loadings as arrows
    for i, var_name in enumerate(VARIABLE_NAMES):
        # Find domain for color
        domain = None
        for d, indices in DOMAIN_MAPPING.items():
            if i in indices:
                domain = d
                break

        color = DOMAIN_COLORS.get(domain, 'gray')
        ax.arrow(0, 0, loadings[0, i] * 3, loadings[1, i] * 3,
                 head_width=0.05, head_length=0.02, fc=color, ec=color, alpha=0.7)
        ax.text(loadings[0, i] * 3.2, loadings[1, i] * 3.2, var_name,
                fontsize=7, color=color, ha='center')

    ax.set_xlabel(f'PC1 ({pca_result["explained_variance_ratio"][0]:.1%})')
    ax.set_ylabel(f'PC2 ({pca_result["explained_variance_ratio"][1]:.1%})')
    ax.set_title('PCA Biplot: Variable Loadings on PC1 vs PC2', fontsize=14, fontweight='bold')
    ax.axhline(y=0, color='gray', linestyle='--', alpha=0.3)
    ax.axvline(x=0, color='gray', linestyle='--', alpha=0.3)

    # Legend
    legend_elements = [plt.Line2D([0], [0], marker='o', color='w',
                                   markerfacecolor=color, markersize=10, label=domain)
                       for domain, color in DOMAIN_COLORS.items()]
    ax.legend(handles=legend_elements, loc='upper right', title='Domain')

    plt.tight_layout()
    plt.savefig(output_path_biplot, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path_biplot}")

def plot_temporal_dynamics(film_data, output_path):
    """영화별 emotion timeseries"""
    # 선택된 주요 변수만 표시
    key_vars = ['Good', 'Bad', 'Fear', 'Happiness', 'Sad', 'Anxiety']

    n_films = len(film_data)
    fig, axes = plt.subplots(4, 4, figsize=(20, 16))
    axes = axes.flatten()

    for idx, (film, data) in enumerate(film_data.items()):
        if idx >= 14:
            break
        ax = axes[idx]

        for var in key_vars:
            if var in data.columns:
                # Smooth with rolling mean
                smoothed = data[var].rolling(window=30, min_periods=1).mean()
                ax.plot(smoothed, label=var, alpha=0.8, linewidth=1)

        ax.set_title(f'{film}\n({FILM_INFO[film]["genre"]})', fontsize=9)
        ax.set_xlabel('Time (seconds)')
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.3)

        if idx == 0:
            ax.legend(fontsize=7, loc='upper right')

    # 빈 subplot 숨기기
    for idx in range(len(film_data), 16):
        axes[idx].axis('off')

    plt.suptitle('Temporal Dynamics of Key Emotions by Film', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_autocorrelation(data, output_path):
    """Temporal autocorrelation 분석"""
    key_vars = ['Good', 'Bad', 'Fear', 'Happiness', 'Sad', 'IntenseEmotion']
    max_lag = 60  # 60초까지

    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.flatten()

    for idx, var in enumerate(key_vars):
        ax = axes[idx]

        # Autocorrelation 계산
        autocorrs = []
        for lag in range(max_lag + 1):
            if lag == 0:
                autocorrs.append(1.0)
            else:
                r = np.corrcoef(data[var].iloc[:-lag], data[var].iloc[lag:])[0, 1]
                autocorrs.append(r)

        ax.bar(range(max_lag + 1), autocorrs, alpha=0.7, color=sns.color_palette('viridis', 6)[idx])
        ax.axhline(y=0, color='gray', linestyle='--', alpha=0.5)
        ax.axhline(y=0.2, color='red', linestyle='--', alpha=0.3)
        ax.axhline(y=-0.2, color='red', linestyle='--', alpha=0.3)

        ax.set_xlabel('Lag (seconds)')
        ax.set_ylabel('Autocorrelation')
        ax.set_title(f'{var}', fontweight='bold')
        ax.set_ylim(-0.5, 1.1)

    plt.suptitle('Temporal Autocorrelation (up to 60s lag)', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_genre_emotion_radar(genre_profiles, output_path):
    """장르별 emotion radar chart"""
    # 주요 감정만 선택 (Discrete Emotions)
    key_emotions = ['Happiness', 'Sad', 'Fear', 'Anger', 'Anxiety', 'Love',
                    'WarmHeartedness', 'Surprise', 'Disgust']

    available_emotions = [e for e in key_emotions if e in genre_profiles.index]

    angles = np.linspace(0, 2 * np.pi, len(available_emotions), endpoint=False).tolist()
    angles += angles[:1]  # Close the circle

    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True))

    colors = {'Comedy': '#2ECC71', 'Drama': '#3498DB', 'Thriller': '#E74C3C', 'Sci-Fi': '#9B59B6'}

    for genre in genre_profiles.columns:
        values = genre_profiles.loc[available_emotions, genre].values.tolist()
        values += values[:1]  # Close

        ax.plot(angles, values, 'o-', linewidth=2, label=genre, color=colors.get(genre, 'gray'))
        ax.fill(angles, values, alpha=0.25, color=colors.get(genre, 'gray'))

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(available_emotions, size=10)
    ax.set_title('Emotion Profile by Genre', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1))

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_genre_domain_heatmap(genre_profiles, output_path):
    """장르별 도메인 activation heatmap"""
    # 도메인별 평균 계산
    genre_domain_means = {}

    for genre in genre_profiles.columns:
        domain_means = {}
        for domain, indices in DOMAIN_MAPPING.items():
            var_names = [VARIABLE_NAMES[i] for i in indices]
            available = [v for v in var_names if v in genre_profiles.index]
            if available:
                domain_means[domain] = genre_profiles.loc[available, genre].mean()
        genre_domain_means[genre] = domain_means

    df = pd.DataFrame(genre_domain_means)

    fig, ax = plt.subplots(figsize=(10, 8))

    sns.heatmap(df, annot=True, fmt='.3f', cmap='RdBu_r', center=0,
                ax=ax, annot_kws={'size': 11})

    ax.set_title('Domain Activation by Genre', fontsize=14, fontweight='bold')
    ax.set_xlabel('Genre')
    ax.set_ylabel('CPM Domain')

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_hierarchical_dendrogram(data, output_path):
    """Hierarchical clustering dendrogram"""
    corr_matrix = data.corr()

    # Distance matrix from correlation
    distance_matrix = 1 - np.abs(corr_matrix.values)

    # Linkage
    linkage_matrix = linkage(distance_matrix, method='ward')

    fig, ax = plt.subplots(figsize=(18, 8))

    # Color by domain
    domain_labels = []
    for i, var in enumerate(VARIABLE_NAMES):
        for domain, indices in DOMAIN_MAPPING.items():
            if i in indices:
                domain_labels.append(domain)
                break

    dendrogram(linkage_matrix, labels=VARIABLE_NAMES, ax=ax, leaf_rotation=90,
               leaf_font_size=8)

    ax.set_title('Hierarchical Clustering of Emotion Variables', fontsize=14, fontweight='bold')
    ax.set_xlabel('Variable')
    ax.set_ylabel('Distance')

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

def plot_emotion_network(data, output_path, threshold=0.5):
    """Emotion network graph"""
    corr_matrix = data.corr()

    # Create graph
    G = nx.Graph()

    # Add nodes with domain info
    for i, var in enumerate(VARIABLE_NAMES):
        domain = None
        for d, indices in DOMAIN_MAPPING.items():
            if i in indices:
                domain = d
                break
        G.add_node(var, domain=domain)

    # Add edges for correlations > threshold
    for i, var1 in enumerate(VARIABLE_NAMES):
        for j, var2 in enumerate(VARIABLE_NAMES):
            if i < j:
                corr = corr_matrix.iloc[i, j]
                if abs(corr) > threshold:
                    G.add_edge(var1, var2, weight=abs(corr),
                               color='#E74C3C' if corr > 0 else '#3498DB')

    fig, ax = plt.subplots(figsize=(16, 14))

    # Layout
    pos = nx.spring_layout(G, k=2, iterations=50, seed=42)

    # Node colors by domain
    node_colors = [DOMAIN_COLORS.get(G.nodes[node]['domain'], 'gray') for node in G.nodes()]

    # Edge colors and widths
    edges = G.edges()
    edge_colors = [G[u][v]['color'] for u, v in edges]
    edge_widths = [G[u][v]['weight'] * 3 for u, v in edges]

    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=300, alpha=0.8, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=7, ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=edge_widths, alpha=0.5, ax=ax)

    ax.set_title(f'Emotion Network (|r| > {threshold})', fontsize=14, fontweight='bold')

    # Legend
    legend_elements = [plt.Line2D([0], [0], marker='o', color='w',
                                   markerfacecolor=color, markersize=10, label=domain)
                       for domain, color in DOMAIN_COLORS.items()]
    ax.legend(handles=legend_elements, loc='upper left', title='Domain')

    ax.axis('off')
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")

# ============================================================
# Main Execution
# ============================================================

def main():
    print("=" * 60)
    print("Emo-FilM Emotion Annotation Comprehensive EDA")
    print("=" * 60)

    # 1. Load data
    print("\n[1/10] Loading data...")
    data = load_combined_data()
    film_data = load_film_data()
    print(f"  - Combined data shape: {data.shape}")
    print(f"  - Films loaded: {len(film_data)}")

    # 2. Domain statistics
    print("\n[2/10] Computing domain statistics...")
    domain_stats = compute_domain_stats(data)
    domain_stats.to_csv(OUTPUT_DIR / "domain_statistics.csv", index=False)
    print(f"  - Saved: domain_statistics.csv")

    # 3. Plot domain distributions
    print("\n[3/10] Plotting domain distributions...")
    plot_domain_distributions(data, OUTPUT_DIR / "01_domain_distributions.png")

    # 4. Correlation analysis
    print("\n[4/10] Computing correlation analysis...")
    plot_correlation_heatmap_clustered(data, OUTPUT_DIR / "02_correlation_heatmap_clustered.png")

    within_corr = compute_within_domain_corr(data)
    plot_within_domain_correlations(within_corr, OUTPUT_DIR / "03_within_domain_correlations.png")

    between_corr = compute_between_domain_corr(data)
    plot_between_domain_correlations(between_corr, OUTPUT_DIR / "04_between_domain_correlations.png")

    # Top correlations
    corr_matrix = data.corr()
    top_corrs = []
    for i in range(len(VARIABLE_NAMES)):
        for j in range(i + 1, len(VARIABLE_NAMES)):
            r = corr_matrix.iloc[i, j]
            if abs(r) > 0.7:
                top_corrs.append({
                    'var1': VARIABLE_NAMES[i],
                    'var2': VARIABLE_NAMES[j],
                    'correlation': r
                })
    pd.DataFrame(top_corrs).to_csv(OUTPUT_DIR / "top_correlations.csv", index=False)
    print(f"  - Found {len(top_corrs)} pairs with |r| > 0.7")

    # 5. CCA analysis
    print("\n[5/10] Performing CCA analysis...")
    cca_pairs = [
        ('Appraisal', 'Feeling'),
        ('Appraisal', 'Discrete Emotion'),
        ('Physiological', 'Discrete Emotion'),
        ('Motivation', 'Motor Expression'),
        ('Feeling', 'Discrete Emotion')
    ]

    cca_results = {}
    for domain1, domain2 in cca_pairs:
        pair_name = f"{domain1} ↔ {domain2}"
        cca_results[pair_name] = perform_cca_analysis(data, domain1, domain2)

    plot_cca_results(cca_results, OUTPUT_DIR / "05_cca_canonical_correlations.png")
    cca_matrix = plot_cca_all_pairs_matrix(data, OUTPUT_DIR / "06_cca_all_pairs_matrix.png")

    # CCA loadings for top pair
    top_pair = 'Appraisal ↔ Feeling'
    plot_cca_loadings(cca_results[top_pair], top_pair, OUTPUT_DIR / "07_cca_loadings.png")

    # Save CCA results
    cca_json = {
        pair: {
            'canonical_correlations': result['canonical_correlations'],
            'x_variables': result['x_variables'],
            'y_variables': result['y_variables']
        }
        for pair, result in cca_results.items()
    }
    with open(OUTPUT_DIR / "cca_results.json", 'w') as f:
        json.dump(cca_json, f, indent=2)

    # 6. PCA analysis
    print("\n[6/10] Performing PCA analysis...")
    pca_result = perform_pca_analysis(data)
    plot_pca_results(pca_result,
                     OUTPUT_DIR / "08_pca_explained_variance.png",
                     OUTPUT_DIR / "09_pca_loadings_biplot.png")

    # Save PCA results
    pca_json = {
        'explained_variance_ratio': pca_result['explained_variance_ratio'].tolist(),
        'cumulative_variance': pca_result['cumulative_variance'].tolist()
    }
    with open(OUTPUT_DIR / "pca_results.json", 'w') as f:
        json.dump(pca_json, f, indent=2)

    # 7. Temporal dynamics
    print("\n[7/10] Analyzing temporal dynamics...")
    plot_temporal_dynamics(film_data, OUTPUT_DIR / "10_temporal_dynamics_by_film.png")
    plot_autocorrelation(data, OUTPUT_DIR / "11_autocorrelation.png")

    # 8. Genre analysis
    print("\n[8/10] Analyzing genre profiles...")
    genre_profiles = compute_genre_profiles(film_data)
    plot_genre_emotion_radar(genre_profiles, OUTPUT_DIR / "12_genre_emotion_radar.png")
    plot_genre_domain_heatmap(genre_profiles, OUTPUT_DIR / "13_genre_domain_heatmap.png")

    # 9. Hierarchical clustering
    print("\n[9/10] Performing hierarchical clustering...")
    plot_hierarchical_dendrogram(data, OUTPUT_DIR / "14_hierarchical_dendrogram.png")

    # 10. Network visualization
    print("\n[10/10] Creating network visualization...")
    plot_emotion_network(data, OUTPUT_DIR / "15_emotion_network.png", threshold=0.5)

    print("\n" + "=" * 60)
    print("EDA Complete!")
    print(f"Results saved to: {OUTPUT_DIR}")
    print("=" * 60)

if __name__ == "__main__":
    main()
