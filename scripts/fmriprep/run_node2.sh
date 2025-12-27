#!/bin/bash
#SBATCH --job-name=fmriprep_node2
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=160G
#SBATCH --time=96:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/connectome/kimbo/ds002345/logs/fmriprep_node2_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds002345/logs/fmriprep_node2_%A_%a.err
#SBATCH --array=1-172%3

# ============================================================
# fMRIPrep SLURM Array Job - Node2
# Dataset: ds002345 (Narratives)
# Subjects: sub-001 ~ sub-172 (172 subjects)
# Concurrent jobs: 3 (via %3)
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

# Get subject list (first 172 subjects for node2)
SUBJECTS=($(ls -d ${BIDS_DIR}/sub-* | xargs -n1 basename | sed 's/sub-//' | sort | head -172))
SUBJECT_ID=${SUBJECTS[$SLURM_ARRAY_TASK_ID-1]}

echo "=============================================="
echo "fMRIPrep - Node2 Array Job"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Subject: sub-${SUBJECT_ID}"
echo "Start time: $(date)"
echo "=============================================="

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
    --mem 150000 \
    -w ${WORK_DIR}/${SUBJECT_ID}

END_TIME=$(date +%s)
ELAPSED=$((END_TIME - START_TIME))

echo "=============================================="
echo "Finished sub-${SUBJECT_ID}"
echo "Elapsed time: ${ELAPSED} seconds ($(echo "scale=2; ${ELAPSED}/3600" | bc) hours)"
echo "End time: $(date)"
echo "=============================================="
