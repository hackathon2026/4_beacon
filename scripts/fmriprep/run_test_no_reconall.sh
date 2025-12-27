#!/bin/bash
#SBATCH --job-name=fmriprep_test_norecon
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=96:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/connectome/kimbo/ds002345/logs/fmriprep_norecon_%j.out
#SBATCH --error=/storage/connectome/kimbo/ds002345/logs/fmriprep_norecon_%j.err

# ============================================================
# fMRIPrep Test Script - Group B (without FreeSurfer reconall)
# Dataset: ds002345 (Narratives)
# Subjects: sub-004, sub-005, sub-006
# Expected time: 1-2 hours per subject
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

# Test subjects (Group B - without reconall)
SUBJECTS=("004" "005" "006")

echo "=============================================="
echo "fMRIPrep Test - Group B (NO FreeSurfer)"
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
        --fs-no-reconall \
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
echo "All Group B subjects completed!"
echo "End time: $(date)"
echo "=============================================="
