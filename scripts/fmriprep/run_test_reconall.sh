#!/bin/bash
#SBATCH --job-name=fmriprep_test_reconall
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=96:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/connectome/kimbo/ds002345/logs/fmriprep_reconall_%j.out
#SBATCH --error=/storage/connectome/kimbo/ds002345/logs/fmriprep_reconall_%j.err

# ============================================================
# fMRIPrep Test Script - Group A (with FreeSurfer reconall)
# Dataset: ds002345 (Narratives)
# Subjects: sub-001, sub-002, sub-003
# Expected time: 6-8 hours per subject
# ============================================================

# FreeSurfer environment
export FREESURFER_HOME=/usr/local/freesurfer
source $FREESURFER_HOME/SetUpFreeSurfer.sh

# fMRIPrep environment
FMRIPREP=/scratch/connectome/kimbo/conda_envs/fmriprep/bin/fmriprep

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds002345"
OUTPUT_DIR="/storage/connectome/kimbo/ds002345/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"

# Test subjects (Group A - with reconall)
SUBJECTS=("001" "002" "003")

echo "=============================================="
echo "fMRIPrep Test - Group A (with FreeSurfer)"
echo "Start time: $(date)"
echo "=============================================="

for SUBJECT_ID in "${SUBJECTS[@]}"; do
    echo ""
    echo "Processing sub-${SUBJECT_ID}..."
    echo "Start: $(date)"

    START_TIME=$(date +%s)

    ${FMRIPREP} \
        ${BIDS_DIR} \
        ${OUTPUT_DIR} \
        participant \
        --participant-label ${SUBJECT_ID} \
        --output-spaces MNI152NLin2009cAsym \
        --fs-license-file ${FS_LICENSE} \
        --nprocs 32 \
        --omp-nthreads 8 \
        --mem 120000 \
        -w ${WORK_DIR}/${SUBJECT_ID}

    END_TIME=$(date +%s)
    ELAPSED=$((END_TIME - START_TIME))
    echo "Finished sub-${SUBJECT_ID} in ${ELAPSED} seconds ($(echo "scale=2; ${ELAPSED}/3600" | bc) hours)"
    echo ""
done

echo "=============================================="
echo "All Group A subjects completed!"
echo "End time: $(date)"
echo "=============================================="
