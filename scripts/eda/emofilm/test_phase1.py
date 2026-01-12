#!/usr/bin/env python3
"""Quick Phase 1 test"""
import sys
sys.path.insert(0, '/scratch/connectome/kimbo/beacon-benchmark/scripts/eda/emofilm')

from fmri_connect import (
    get_subjects, load_annotation, FILM_INFO, get_fmri_path,
    validate_temporal_match, load_fmri
)

print('Testing Phase 1: Data Validation')
print('=' * 50)

# Get subjects
subjects = get_subjects()
print(f'Found {len(subjects)} subjects: {subjects[:5]}...')

# Test annotation loading
film = 'BigBuckBunny'
annotation = load_annotation(film)
print(f'\nAnnotation for {film}:')
print(f'  Duration: {len(annotation)} seconds')
print(f'  Variables: {len(annotation.columns)}')

# Test fMRI loading
session = FILM_INFO[film]['session']
fpath = get_fmri_path(subjects[0], session, film)
print(f'\nfMRI file: {fpath}')

fmri_data, affine = load_fmri(fpath)
print(f'  Shape: {fmri_data.shape}')
print(f'  TRs: {fmri_data.shape[0]}, Voxels: {fmri_data.shape[1]}')

# Validate temporal match
result = validate_temporal_match(annotation, fmri_data.shape[0], film)
print(f'\nTemporal Validation:')
print(f'  Annotation duration: {result["annotation_duration_sec"]}s')
print(f'  fMRI duration: {result["fmri_duration_sec"]:.1f}s')
print(f'  Mismatch: {result["mismatch_sec"]:.1f}s ({result["mismatch_pct"]:.1f}%)')
print(f'  Valid: {result["valid"]}')

print('\nPhase 1 test completed!')
