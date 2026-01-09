#!/bin/bash
#SBATCH --job-name=fmriprep_utaustin
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=150G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node4
#SBATCH --array=0-6
#SBATCH --output=/storage/connectome/kimbo/ds003020/logs/fmriprep_node4_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds003020/logs/fmriprep_node4_%A_%a.err

# ============================================================
# fMRIPrep for UT Austin NL - Remaining subjects (node4)
#
# Subjects: UTS03-UTS09 (7 subjects)
# Memory settings adjusted to prevent OOM on node4:
#   --mem=150G (SLURM)
#   --mem-mb=140000 (fmriprep)
#   --nprocs=12
#   --omp-nthreads=4
# ============================================================

set -e

# Subject mapping (array index -> subject ID)
# Skip UTS01 (damaged file), UTS02 (already submitted)
SUBJECTS=("UTS03" "UTS04" "UTS05" "UTS06" "UTS07" "UTS08" "UTS09")
SUBJECT_ID=${SUBJECTS[$SLURM_ARRAY_TASK_ID]}

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds003020"
OUTPUT_DIR="/storage/connectome/kimbo/ds003020/derivatives/fmriprep"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_utaustin/sub-${SUBJECT_ID}"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
LOG_DIR="/storage/connectome/kimbo/ds003020/logs"

# Create directories
mkdir -p ${OUTPUT_DIR}
mkdir -p ${WORK_DIR}
mkdir -p ${LOG_DIR}

echo "=============================================="
echo "fMRIPrep for UT Austin NL (ds003020) - node4"
echo "Subject: sub-${SUBJECT_ID}"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo "Settings: nprocs=12, omp-nthreads=4, mem=140GB"
echo "=============================================="

# Count BOLD files for this subject
BOLD_COUNT=$(ls ${BIDS_DIR}/sub-${SUBJECT_ID}/ses-*/func/*.nii.gz 2>/dev/null | wc -l)
echo "BOLD files to process: ${BOLD_COUNT}"

START_TIME=$(date +%s)

singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW_DIR}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --fs-no-reconall \
    --nprocs 12 \
    --omp-nthreads 4 \
    --mem-mb 140000 \
    -w /work \
    --skip_bids_validation

END_TIME=$(date +%s)
ELAPSED=$((END_TIME - START_TIME))
ELAPSED_HOURS=$(echo "scale=2; ${ELAPSED}/3600" | bc)

echo "=============================================="
echo "Completed: sub-${SUBJECT_ID}"
echo "Elapsed: ${ELAPSED} seconds (${ELAPSED_HOURS} hours)"
echo "End time: $(date)"
echo "=============================================="

# Clean up work directory to save space
rm -rf ${WORK_DIR}
echo "Work directory cleaned up."
