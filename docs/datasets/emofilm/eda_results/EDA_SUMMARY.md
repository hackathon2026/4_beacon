# Emo-FilM Emotion Annotation EDA Summary

**Generated**: 2026-01-12 10:40:54.517177

## 1. Dataset Overview

- **Total Films**: 14
- **Emotion Variables**: 50
- **Annotation Sampling Rate**: 1.0 Hz
- **fMRI TR**: 1.3s

## 2. Distribution Summary

- **Mean Range**: [-0.000, 0.000]
- **Std Range**: [0.643, 0.861]
- **Z-scored Variables**: 7
- **Normal Distributions**: 0/50

## 3. Scale Analysis

- **Z-scored**: 7 variables
- **Normalized [0,1]**: 0 variables
- **Raw [0,100]**: 0 variables

## 4. Preprocessing Requirements

- Annotation has 1.0 Hz sampling, fMRI has TR=1.3s
- Need to resample annotation: 1.30 annotation samples per TR
- HRF delay: 5.0s = 4 TRs
- Use aggregation method: 'mean' (average annotation values within each TR)
- No missing values detected

## 5. Files Generated

- `emotion_distribution_stats.csv`: Detailed statistics for each variable
- `emotion_distribution_stats.png`: Distribution histograms
- `emotion_correlation_matrix.csv/png`: Correlation analysis
- `emotion_timeseries_by_film.png`: Temporal patterns
- `emotion_scale_analysis.json`: Scale information
- `preprocessing_requirements.json`: Preprocessing recommendations
