#!/usr/bin/env python3
"""
Phase 1.5: Preprocessing Comparison Test
=========================================

Compares prepro (before nuisance regression) vs ppres (after regression)
to understand the impact on:
1. Signal Quality (tSNR)
2. Variance (information preserved vs removed)
3. Annotation Correlation (which is better for emotion prediction?)

This is CRITICAL for BEACON benchmark design:
- Should we use minimally processed data?
- Or fully denoised data?
- What's the trade-off?
"""
import sys
sys.path.insert(0, '/scratch/connectome/kimbo/beacon-benchmark/scripts/eda/emofilm')

from pathlib import Path
from fmri_connect import (
    run_phase1_5_preprocessing_comparison,
    plot_preprocessing_comparison,
    OUTPUT_DIR,
    RESULTS_DIR
)
import json

print("=" * 80)
print("Phase 1.5: Preprocessing Comparison (prepro vs ppres)")
print("=" * 80)

# Run comparison for 3 films, 3 subjects (quick test)
test_films = ['BigBuckBunny', 'Sintel', 'Payload']
n_subjects = 3

print(f"\nTest Configuration:")
print(f"  Films: {test_films}")
print(f"  Subjects: first {n_subjects}")
print("-" * 80)

# Run Phase 1.5
results_df = run_phase1_5_preprocessing_comparison(
    films=test_films,
    n_subjects=n_subjects
)

# Save results
results_path = RESULTS_DIR / "phase1_5_preprocessing_comparison.csv"
results_df.to_csv(results_path, index=False)
print(f"\nResults saved to: {results_path}")

# Plot results
plot_path = OUTPUT_DIR / "phase1_5_preprocessing_comparison.png"
plot_preprocessing_comparison(results_df, plot_path)

# Summary
print("\n" + "=" * 80)
print("INTERPRETATION GUIDE")
print("=" * 80)
print("""
tSNR Change:
  - Positive = ppres has BETTER signal quality
  - Negative = regression REMOVED useful signal

Variance Reduction:
  - High (>50%) = regression removes a lot of signal (aggressive)
  - Low (<20%) = regression is conservative

Annotation Correlation:
  - prepro > ppres = regression HURTS emotion prediction
  - ppres > prepro = regression HELPS emotion prediction

For BEACON Benchmark:
  - If ppres shows better correlation → use ppres (current choice is good)
  - If prepro shows better correlation → reconsider preprocessing strategy
""")
print("=" * 80)
