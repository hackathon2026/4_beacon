#!/usr/bin/env python3
"""
Emo-FilM Emotion Annotation EDA (Exploratory Data Analysis)

50개 emotion 변수에 대한 체계적인 탐색적 데이터 분석:
1. 데이터 파일 위치 및 구조 확인
2. 50개 emotion 변수의 distribution 분석
3. Scale 확인 (z-scored, raw 등)
4. 영화별/시간별 패턴 분석
5. Timeseries prediction을 위한 전처리 요구사항 파악

Usage:
    python scripts/eda/emofilm/emotions.py
    python scripts/eda/emofilm/emotions.py --output-dir docs/datasets/emofilm/eda_results
"""

import argparse
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from scipy.stats import normaltest, shapiro
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Suppress warnings for cleaner output
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.dpi'] = 100
plt.rcParams['savefig.dpi'] = 300
plt.rcParams['font.size'] = 10


# ============================================================================
# Data Loading Functions
# ============================================================================

def get_annotation_files(annotations_dir: Path) -> Dict[str, Path]:
    """Get all annotation files from derivatives folder.
    
    Returns:
        Dictionary mapping film names to annotation file paths
    """
    derivatives_dir = annotations_dir / "derivatives"
    
    # Get all individual film annotation files
    annotation_files = {}
    for file in derivatives_dir.glob("Annot_*_stim.tsv.gz"):
        # Extract film name: Annot_AfterTheRain_stim.tsv.gz -> AfterTheRain
        film_name = file.stem.replace("Annot_", "").replace("_stim", "")
        annotation_files[film_name] = file
    
    # Also get combined file
    combined_file = derivatives_dir / "C_Annot_FILMS_stim.tsv.gz"
    if combined_file.exists():
        annotation_files["ALL_FILMS"] = combined_file
    
    return annotation_files


def load_annotation_file(file_path: Path) -> pd.DataFrame:
    """Load annotation TSV file (gzipped).
    
    Args:
        file_path: Path to annotation file
        
    Returns:
        DataFrame with columns for each emotion variable
    """
    # Read gzipped TSV (no header, tab-separated)
    df = pd.read_csv(
        file_path,
        sep='\t',
        header=None,
        compression='gzip'
    )
    
    # Try to load column names from JSON metadata
    # JSON file has same name but .json extension
    json_path = file_path.with_suffix('.json')
    if not json_path.exists():
        # Try alternative path (replace .tsv.gz with .json)
        json_path = file_path.parent / file_path.name.replace('.tsv.gz', '.json')
    
    if json_path.exists():
        try:
            with open(json_path, 'r') as f:
                metadata = json.load(f)
                if 'Columns' in metadata:
                    emotion_names = metadata['Columns']
                    if len(emotion_names) == df.shape[1]:
                        df.columns = emotion_names
                    else:
                        # Fallback to generic names
                        df.columns = [f"emotion_{i+1:02d}" for i in range(df.shape[1])]
                else:
                    df.columns = [f"emotion_{i+1:02d}" for i in range(df.shape[1])]
        except Exception as e:
            # Silent fallback - JSON might not exist for all files
            df.columns = [f"emotion_{i+1:02d}" for i in range(df.shape[1])]
    else:
        # Fallback to generic names
        df.columns = [f"emotion_{i+1:02d}" for i in range(df.shape[1])]
    
    # Add time index (1Hz sampling rate)
    df.index = df.index / 1.0  # seconds (1Hz = 1 sample per second)
    df.index.name = "time_sec"
    
    return df


def get_emotion_variable_names() -> List[str]:
    """Get the 50 emotion variable names from Component Process Model.
    
    Returns:
        List of 50 emotion variable names
    """
    # Based on comprehensive report, 50 items across 5 domains
    # This is a placeholder - should be loaded from actual metadata
    emotion_names = []
    
    # Discrete Emotions (~10)
    emotion_names.extend([
        "joy", "sadness", "fear", "anger", "surprise", "disgust", 
        "contempt", "shame", "guilt", "pride"
    ])
    
    # Appraisal (~10)
    emotion_names.extend([
        "novelty", "pleasantness", "goal_relevance", "coping_potential",
        "norm_compatibility", "certainty", "control", "agency", 
        "fairness", "legitimacy"
    ])
    
    # Motivation (~10)
    emotion_names.extend([
        "approach", "avoidance", "immobilization", "engagement",
        "interest", "boredom", "curiosity", "attention", 
        "focus", "distraction"
    ])
    
    # Motor Expression (~10)
    emotion_names.extend([
        "facial_expression", "vocal_expression", "postural_expression",
        "gesture", "eye_contact", "smile", "frown", "gaze",
        "head_movement", "body_movement"
    ])
    
    # Physiological Response (~5)
    emotion_names.extend([
        "heart_pounding", "sweating", "breathing_change", 
        "muscle_tension", "trembling"
    ])
    
    # Feeling (~5)
    emotion_names.extend([
        "valence", "arousal", "dominance", "intensity", "authenticity"
    ])
    
    # Pad to 50 if needed
    while len(emotion_names) < 50:
        emotion_names.append(f"emotion_{len(emotion_names)+1:02d}")
    
    return emotion_names[:50]


def load_all_annotations(annotations_dir: Path) -> Dict[str, pd.DataFrame]:
    """Load all annotation files.
    
    Returns:
        Dictionary mapping film names to DataFrames
    """
    annotation_files = get_annotation_files(annotations_dir)
    annotations = {}
    
    print(f"Loading {len(annotation_files)} annotation files...")
    for film_name, file_path in annotation_files.items():
        print(f"  Loading {film_name}...")
        try:
            df = load_annotation_file(file_path)
            annotations[film_name] = df
            print(f"    Shape: {df.shape}, Duration: {len(df)/1.0:.1f}s")
        except Exception as e:
            print(f"    ERROR loading {film_name}: {e}")
    
    return annotations


# ============================================================================
# Distribution Analysis
# ============================================================================

def analyze_distributions(df: pd.DataFrame, output_dir: Path) -> pd.DataFrame:
    """Analyze distribution of each emotion variable.
    
    Returns:
        DataFrame with statistics for each variable
    """
    print("\n" + "="*80)
    print("Distribution Analysis")
    print("="*80)
    
    stats_list = []
    
    for col in df.columns:
        values = df[col].values
        
        # Basic statistics
        stats_dict = {
            'variable': col,
            'n_samples': len(values),
            'mean': np.mean(values),
            'std': np.std(values),
            'min': np.min(values),
            'max': np.max(values),
            'median': np.median(values),
            'q25': np.percentile(values, 25),
            'q75': np.percentile(values, 75),
            'skewness': stats.skew(values),
            'kurtosis': stats.kurtosis(values),
        }
        
        # Normality tests
        try:
            # D'Agostino-Pearson test (works for n > 8)
            if len(values) > 8:
                stat, p_value = normaltest(values)
                stats_dict['normality_stat'] = stat
                stats_dict['normality_p'] = p_value
                stats_dict['is_normal'] = p_value > 0.05
            else:
                stats_dict['normality_stat'] = np.nan
                stats_dict['normality_p'] = np.nan
                stats_dict['is_normal'] = np.nan
        except:
            stats_dict['normality_stat'] = np.nan
            stats_dict['normality_p'] = np.nan
            stats_dict['is_normal'] = np.nan
        
        # Check if z-scored (mean ~0, std ~1)
        mean_abs = abs(stats_dict['mean'])
        std_val = stats_dict['std']
        stats_dict['likely_zscored'] = mean_abs < 0.1 and 0.8 < std_val < 1.2
        
        stats_list.append(stats_dict)
    
    stats_df = pd.DataFrame(stats_list)
    
    # Save statistics
    stats_path = output_dir / "emotion_distribution_stats.csv"
    stats_df.to_csv(stats_path, index=False)
    print(f"\nSaved distribution statistics to: {stats_path}")
    
    # Print summary
    print(f"\nSummary Statistics:")
    print(f"  Variables: {len(stats_df)}")
    print(f"  Mean range: [{stats_df['mean'].min():.3f}, {stats_df['mean'].max():.3f}]")
    print(f"  Std range: [{stats_df['std'].min():.3f}, {stats_df['std'].max():.3f}]")
    print(f"  Likely z-scored: {stats_df['likely_zscored'].sum()}/{len(stats_df)}")
    print(f"  Normal distributions: {stats_df['is_normal'].sum()}/{stats_df['is_normal'].notna().sum()}")
    
    return stats_df


def plot_distributions(df: pd.DataFrame, output_dir: Path, max_vars: int = 20):
    """Plot distribution histograms for emotion variables.
    
    Args:
        df: DataFrame with emotion variables
        output_dir: Output directory for plots
        max_vars: Maximum number of variables to plot (to avoid too many plots)
    """
    print(f"\nPlotting distributions for {min(len(df.columns), max_vars)} variables...")
    
    n_vars = min(len(df.columns), max_vars)
    n_cols = 4
    n_rows = (n_vars + n_cols - 1) // n_cols
    
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(16, 4*n_rows))
    axes = axes.flatten() if n_vars > 1 else [axes]
    
    for idx, col in enumerate(df.columns[:max_vars]):
        ax = axes[idx]
        values = df[col].values
        
        # Histogram
        ax.hist(values, bins=50, alpha=0.7, edgecolor='black', density=True)
        
        # Overlay normal distribution if z-scored
        mean_val = np.mean(values)
        std_val = np.std(values)
        if abs(mean_val) < 0.1 and 0.8 < std_val < 1.2:
            x = np.linspace(values.min(), values.max(), 100)
            ax.plot(x, stats.norm.pdf(x, mean_val, std_val), 'r-', 
                   label='Normal(0,1)', linewidth=2)
        
        ax.set_title(f"{col}\n(μ={mean_val:.2f}, σ={std_val:.2f})", 
                    fontsize=9, wrap=True)
        ax.set_xlabel("Value")
        ax.set_ylabel("Density")
        ax.legend(fontsize=7)
        ax.grid(True, alpha=0.3)
    
    # Hide unused subplots
    for idx in range(n_vars, len(axes)):
        axes[idx].set_visible(False)
    
    plt.tight_layout()
    plot_path = output_dir / "emotion_distributions.png"
    plt.savefig(plot_path, bbox_inches='tight')
    print(f"  Saved: {plot_path}")
    plt.close()


def plot_correlation_matrix(df: pd.DataFrame, output_dir: Path):
    """Plot correlation matrix for emotion variables.
    
    Args:
        df: DataFrame with emotion variables
        output_dir: Output directory for plots
    """
    print("\nComputing correlation matrix...")
    
    # Compute correlation
    corr = df.corr()
    
    # Plot
    fig, ax = plt.subplots(figsize=(20, 18))
    sns.heatmap(
        corr,
        cmap='coolwarm',
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        fmt='.2f',
        cbar_kws={'label': 'Correlation'},
        ax=ax
    )
    ax.set_title("Emotion Variables Correlation Matrix (50×50)", fontsize=14, pad=20)
    ax.set_xlabel("Emotion Variable", fontsize=12)
    ax.set_ylabel("Emotion Variable", fontsize=12)
    
    # Rotate labels
    plt.setp(ax.get_xticklabels(), rotation=90, ha='right')
    plt.setp(ax.get_yticklabels(), rotation=0)
    
    plt.tight_layout()
    plot_path = output_dir / "emotion_correlation_matrix.png"
    plt.savefig(plot_path, bbox_inches='tight', dpi=150)
    print(f"  Saved: {plot_path}")
    plt.close()
    
    # Save correlation matrix
    corr_path = output_dir / "emotion_correlation_matrix.csv"
    corr.to_csv(corr_path)
    print(f"  Saved correlation values: {corr_path}")


# ============================================================================
# Scale Analysis
# ============================================================================

def analyze_scales(df: pd.DataFrame, output_dir: Path) -> Dict:
    """Analyze the scale of emotion variables.
    
    Returns:
        Dictionary with scale analysis results
    """
    print("\n" + "="*80)
    print("Scale Analysis")
    print("="*80)
    
    scale_info = {
        'likely_zscored': [],
        'likely_raw': [],
        'likely_normalized': [],
        'scale_ranges': {}
    }
    
    for col in df.columns:
        values = df[col].values
        mean_val = np.mean(values)
        std_val = np.std(values)
        min_val = np.min(values)
        max_val = np.max(values)
        
        # Check for z-scored (mean ~0, std ~1)
        if abs(mean_val) < 0.1 and 0.8 < std_val < 1.2:
            scale_info['likely_zscored'].append(col)
            scale_type = "z-scored"
        # Check for normalized [0, 1]
        elif 0 <= min_val <= 0.1 and 0.9 <= max_val <= 1.0:
            scale_info['likely_normalized'].append(col)
            scale_type = "normalized [0,1]"
        # Check for raw [0, 100] (typical rating scale)
        elif 0 <= min_val <= 5 and 95 <= max_val <= 100:
            scale_info['likely_raw'].append(col)
            scale_type = "raw [0,100]"
        else:
            scale_type = f"unknown (range: [{min_val:.2f}, {max_val:.2f}])"
        
        scale_info['scale_ranges'][col] = {
            'type': scale_type,
            'min': float(min_val),
            'max': float(max_val),
            'mean': float(mean_val),
            'std': float(std_val)
        }
    
    # Print summary
    print(f"\nScale Summary:")
    print(f"  Z-scored: {len(scale_info['likely_zscored'])} variables")
    print(f"  Normalized [0,1]: {len(scale_info['likely_normalized'])} variables")
    print(f"  Raw [0,100]: {len(scale_info['likely_raw'])} variables")
    print(f"  Unknown: {len(df.columns) - len(scale_info['likely_zscored']) - len(scale_info['likely_normalized']) - len(scale_info['likely_raw'])} variables")
    
    # Save scale info
    scale_path = output_dir / "emotion_scale_analysis.json"
    with open(scale_path, 'w') as f:
        json.dump(scale_info, f, indent=2)
    print(f"\nSaved scale analysis to: {scale_path}")
    
    return scale_info


# ============================================================================
# Temporal Analysis
# ============================================================================

def analyze_temporal_patterns(annotations: Dict[str, pd.DataFrame], 
                               output_dir: Path):
    """Analyze temporal patterns across films.
    
    Args:
        annotations: Dictionary mapping film names to DataFrames
        output_dir: Output directory for plots
    """
    print("\n" + "="*80)
    print("Temporal Pattern Analysis")
    print("="*80)
    
    # Select key emotion variables for visualization
    key_vars = ['valence', 'arousal', 'joy', 'sadness', 'fear', 'anger']
    # Use first few columns if names not available
    if 'valence' not in list(annotations.values())[0].columns:
        key_vars = list(annotations.values())[0].columns[:6].tolist()
    
    # Plot timeseries for each film
    n_films = len(annotations)
    n_vars = len(key_vars)
    
    fig, axes = plt.subplots(n_films, n_vars, figsize=(4*n_vars, 2*n_films))
    if n_films == 1:
        axes = axes.reshape(1, -1)
    if n_vars == 1:
        axes = axes.reshape(-1, 1)
    
    for film_idx, (film_name, df) in enumerate(annotations.items()):
        if film_name == "ALL_FILMS":
            continue  # Skip combined file for individual plots
        
        for var_idx, var in enumerate(key_vars):
            if var not in df.columns:
                continue
            
            ax = axes[film_idx, var_idx]
            time_sec = df.index.values
            values = df[var].values
            
            ax.plot(time_sec, values, linewidth=1.5, alpha=0.8)
            ax.set_title(f"{film_name}\n{var}", fontsize=8)
            ax.set_xlabel("Time (sec)", fontsize=7)
            ax.set_ylabel("Value", fontsize=7)
            ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plot_path = output_dir / "emotion_timeseries_by_film.png"
    plt.savefig(plot_path, bbox_inches='tight', dpi=150)
    print(f"  Saved: {plot_path}")
    plt.close()


# ============================================================================
# Preprocessing Requirements for Timeseries Prediction
# ============================================================================

def analyze_preprocessing_requirements(annotations: Dict[str, pd.DataFrame],
                                       output_dir: Path) -> Dict:
    """Analyze preprocessing requirements for timeseries prediction.
    
    Returns:
        Dictionary with preprocessing recommendations
    """
    print("\n" + "="*80)
    print("Preprocessing Requirements for Timeseries Prediction")
    print("="*80)
    
    requirements = {
        'annotation_sampling_rate': 1.0,  # Hz (1 sample per second)
        'fmri_tr': 1.3,  # seconds
        'alignment_method': 'resample',
        'hrf_delay_sec': 5.0,
        'hrf_delay_trs': 4,  # ~5.2 seconds / 1.3 TR
        'recommendations': []
    }
    
    # Calculate alignment parameters
    tr = requirements['fmri_tr']
    annotation_rate = requirements['annotation_sampling_rate']
    
    # Samples per TR
    samples_per_tr = tr * annotation_rate  # 1.3 samples per TR
    
    requirements['samples_per_tr'] = samples_per_tr
    requirements['recommendations'].append(
        f"Annotation has {annotation_rate} Hz sampling, fMRI has TR={tr}s"
    )
    requirements['recommendations'].append(
        f"Need to resample annotation: {samples_per_tr:.2f} annotation samples per TR"
    )
    requirements['recommendations'].append(
        f"HRF delay: {requirements['hrf_delay_sec']}s = {requirements['hrf_delay_trs']} TRs"
    )
    requirements['recommendations'].append(
        "Use aggregation method: 'mean' (average annotation values within each TR)"
    )
    
    # Check for missing values
    all_missing = []
    for film_name, df in annotations.items():
        if film_name == "ALL_FILMS":
            continue
        missing = df.isna().sum().sum()
        if missing > 0:
            all_missing.append(f"{film_name}: {missing} missing values")
    
    if all_missing:
        requirements['has_missing'] = True
        requirements['missing_info'] = all_missing
        requirements['recommendations'].append(
            "Handle missing values: interpolate or forward-fill"
        )
    else:
        requirements['has_missing'] = False
        requirements['recommendations'].append("No missing values detected")
    
    # Print recommendations
    print("\nPreprocessing Recommendations:")
    for rec in requirements['recommendations']:
        print(f"  - {rec}")
    
    # Save requirements
    req_path = output_dir / "preprocessing_requirements.json"
    with open(req_path, 'w') as f:
        json.dump(requirements, f, indent=2)
    print(f"\nSaved preprocessing requirements to: {req_path}")
    
    return requirements


# ============================================================================
# Main Analysis Function
# ============================================================================

def run_comprehensive_eda(annotations_dir: Path, output_dir: Path):
    """Run comprehensive EDA on Emo-FilM emotion annotations.
    
    Args:
        annotations_dir: Path to annotations directory
        output_dir: Output directory for results
    """
    print("="*80)
    print("Emo-FilM Emotion Annotation EDA")
    print("="*80)
    print(f"\nAnnotations directory: {annotations_dir}")
    print(f"Output directory: {output_dir}")
    
    # Create output directory
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load all annotations
    annotations = load_all_annotations(annotations_dir)
    
    if not annotations:
        print("ERROR: No annotation files found!")
        return
    
    # Use combined file if available, otherwise use first film
    if "ALL_FILMS" in annotations:
        main_df = annotations["ALL_FILMS"]
        print(f"\nUsing combined file (ALL_FILMS) for main analysis")
    else:
        main_df = list(annotations.values())[0]
        print(f"\nUsing first film for main analysis: {list(annotations.keys())[0]}")
    
    print(f"Main DataFrame shape: {main_df.shape}")
    print(f"Columns: {list(main_df.columns)[:10]}... ({len(main_df.columns)} total)")
    
    # 1. Distribution Analysis
    stats_df = analyze_distributions(main_df, output_dir)
    plot_distributions(main_df, output_dir, max_vars=20)
    
    # 2. Scale Analysis
    scale_info = analyze_scales(main_df, output_dir)
    
    # 3. Correlation Analysis
    plot_correlation_matrix(main_df, output_dir)
    
    # 4. Temporal Pattern Analysis
    analyze_temporal_patterns(annotations, output_dir)
    
    # 5. Preprocessing Requirements
    requirements = analyze_preprocessing_requirements(annotations, output_dir)
    
    # Create summary report
    create_summary_report(
        stats_df, scale_info, requirements, annotations, output_dir
    )
    
    print("\n" + "="*80)
    print("EDA Complete!")
    print("="*80)
    print(f"\nAll results saved to: {output_dir}")


def create_summary_report(stats_df: pd.DataFrame,
                         scale_info: Dict,
                         requirements: Dict,
                         annotations: Dict[str, pd.DataFrame],
                         output_dir: Path):
    """Create a summary markdown report.
    
    Args:
        stats_df: Distribution statistics DataFrame
        scale_info: Scale analysis dictionary
        requirements: Preprocessing requirements dictionary
        annotations: All loaded annotations
        output_dir: Output directory
    """
    report_path = output_dir / "EDA_SUMMARY.md"
    
    with open(report_path, 'w') as f:
        f.write("# Emo-FilM Emotion Annotation EDA Summary\n\n")
        f.write(f"**Generated**: {pd.Timestamp.now()}\n\n")
        
        f.write("## 1. Dataset Overview\n\n")
        f.write(f"- **Total Films**: {len([k for k in annotations.keys() if k != 'ALL_FILMS'])}\n")
        f.write(f"- **Emotion Variables**: {len(stats_df)}\n")
        f.write(f"- **Annotation Sampling Rate**: {requirements['annotation_sampling_rate']} Hz\n")
        f.write(f"- **fMRI TR**: {requirements['fmri_tr']}s\n\n")
        
        f.write("## 2. Distribution Summary\n\n")
        f.write(f"- **Mean Range**: [{stats_df['mean'].min():.3f}, {stats_df['mean'].max():.3f}]\n")
        f.write(f"- **Std Range**: [{stats_df['std'].min():.3f}, {stats_df['std'].max():.3f}]\n")
        f.write(f"- **Z-scored Variables**: {len(scale_info['likely_zscored'])}\n")
        f.write(f"- **Normal Distributions**: {stats_df['is_normal'].sum()}/{stats_df['is_normal'].notna().sum()}\n\n")
        
        f.write("## 3. Scale Analysis\n\n")
        f.write(f"- **Z-scored**: {len(scale_info['likely_zscored'])} variables\n")
        f.write(f"- **Normalized [0,1]**: {len(scale_info['likely_normalized'])} variables\n")
        f.write(f"- **Raw [0,100]**: {len(scale_info['likely_raw'])} variables\n\n")
        
        f.write("## 4. Preprocessing Requirements\n\n")
        for rec in requirements['recommendations']:
            f.write(f"- {rec}\n")
        f.write("\n")
        
        f.write("## 5. Files Generated\n\n")
        f.write("- `emotion_distribution_stats.csv`: Detailed statistics for each variable\n")
        f.write("- `emotion_distribution_stats.png`: Distribution histograms\n")
        f.write("- `emotion_correlation_matrix.csv/png`: Correlation analysis\n")
        f.write("- `emotion_timeseries_by_film.png`: Temporal patterns\n")
        f.write("- `emotion_scale_analysis.json`: Scale information\n")
        f.write("- `preprocessing_requirements.json`: Preprocessing recommendations\n")
    
    print(f"\nSaved summary report: {report_path}")


# ============================================================================
# Main
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Emo-FilM Emotion Annotation EDA"
    )
    parser.add_argument(
        "--annotations-dir",
        type=Path,
        default=Path("/storage/bigdata/Emo-FilM/annotations"),
        help="Path to annotations directory"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("docs/datasets/emofilm/eda_results"),
        help="Output directory for EDA results"
    )
    
    args = parser.parse_args()
    
    # Check if annotations directory exists
    if not args.annotations_dir.exists():
        print(f"ERROR: Annotations directory not found: {args.annotations_dir}")
        sys.exit(1)
    
    # Run EDA
    run_comprehensive_eda(args.annotations_dir, args.output_dir)


if __name__ == "__main__":
    main()
