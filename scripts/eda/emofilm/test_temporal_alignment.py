#!/usr/bin/env python3
"""
Test Temporal Alignment: BEFORE vs AFTER comparison
====================================================

This script validates that the new alignment functions correctly
extract the film portion of fMRI to match annotation timing.

The Problem (BEFORE):
- Raw fMRI includes pre-rest (~90s) + film + post-rest (~90s)
- Annotation only covers the film portion
- Result: ~40% temporal mismatch (unusable for analysis!)

The Solution (AFTER):
- Use events.tsv to identify film onset and duration
- Extract only the film portion of fMRI
- Result: <3% temporal mismatch (excellent alignment!)
"""
import sys
sys.path.insert(0, '/scratch/connectome/kimbo/beacon-benchmark/scripts/eda/emofilm')

from fmri_connect import (
    get_subjects, validate_all_films_temporal_match,
    load_aligned_fmri, load_annotation, FILM_INFO, TR
)

print("=" * 80)
print("Emo-FilM Temporal Alignment Validation: BEFORE vs AFTER")
print("=" * 80)

# Run validation for all films
print("\nValidating all 14 films for sub-S01...")
print("-" * 80)

df = validate_all_films_temporal_match('sub-S01')

# Print results
print("\n" + "=" * 100)
print("TEMPORAL ALIGNMENT RESULTS: BEFORE vs AFTER")
print("=" * 100)
print(f"\n{'Film':<20} {'Annot(s)':<10} {'Raw fMRI(s)':<12} {'Film fMRI(s)':<12} {'Raw Err%':<10} {'Aligned%':<10} {'Status':<8}")
print("-" * 100)

for _, row in df.iterrows():
    print(f"{row['Film']:<20} {row['Annotation (s)']:<10} {row['fMRI Raw (s)']:<12} {row['fMRI Film (s)']:<12} {row['Raw Mismatch (%)']:<10} {row['Aligned Mismatch (%)']:<10} {row['Status']:<8}")

print("-" * 100)

# Summary statistics
n_fixed = (df['Status'] == 'FIXED').sum()
n_ok = (df['Status'] == 'OK').sum()
avg_raw_mismatch = df['Raw Mismatch (%)'].mean()
avg_aligned_mismatch = df['Aligned Mismatch (%)'].mean()

print(f"\n{'SUMMARY':^100}")
print("=" * 100)
print(f"  Total films:           {len(df)}")
print(f"  Status FIXED:          {n_fixed} (alignment solved the mismatch)")
print(f"  Status OK:             {n_ok}")
print(f"")
print(f"  BEFORE (raw fMRI):     {avg_raw_mismatch:.1f}% average mismatch")
print(f"  AFTER  (film portion): {avg_aligned_mismatch:.1f}% average mismatch")
print(f"")
print(f"  Improvement:           {avg_raw_mismatch - avg_aligned_mismatch:.1f} percentage points reduction")
print("=" * 100)

# Quick test of load_aligned_fmri
print("\n\nQuick Test: load_aligned_fmri() for BigBuckBunny")
print("-" * 60)

film = 'BigBuckBunny'
session = FILM_INFO[film]['session']

fmri_film, events_info = load_aligned_fmri('sub-S01', session, film)
annotation = load_annotation(film)

print(f"  Film: {film}")
print(f"  Annotation: {len(annotation)} seconds")
print(f"  fMRI (aligned): {fmri_film.shape[0]} TRs = {fmri_film.shape[0] * TR:.1f} seconds")
print(f"  Events info:")
print(f"    - Film onset: {events_info['film_onset_sec']:.1f}s (TR {events_info['film_onset_tr']})")
print(f"    - Film duration: {events_info['film_duration_sec']:.1f}s")
print(f"    - Pre-rest: {events_info['pre_rest_duration']:.1f}s")
print(f"    - Post-rest: {events_info['post_rest_duration']:.1f}s")

mismatch = abs(fmri_film.shape[0] * TR - len(annotation))
mismatch_pct = mismatch / len(annotation) * 100
print(f"  Final mismatch: {mismatch:.1f}s ({mismatch_pct:.1f}%)")
print(f"  Status: {'ALIGNED!' if mismatch_pct < 5 else 'CHECK NEEDED'}")

print("\n" + "=" * 80)
print("Temporal Alignment Validation Complete!")
print("=" * 80)
