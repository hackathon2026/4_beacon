#!/bin/bash
#SBATCH --job-name=fmriprep_node2
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=150G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node2
#SBATCH --array=0-3
#SBATCH --output=/storage/connectome/kimbo/ds003020/logs/fmriprep_node2_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds003020/logs/fmriprep_node2_%A_%a.err

# ============================================================
# fMRIPrep for UT Austin NL - node2 batch
# Subjects: UTS03, UTS04, UTS05, UTS06
# ============================================================

set -e

SUBJECTS=("UTS03" "UTS04" "UTS05" "UTS06")
SUBJECT_ID=${SUBJECTS[$SLURM_ARRAY_TASK_ID]}

BIDS_DIR="/storage/connectome/kimbo/ds003020"
OUTPUT_DIR="/storage/connectome/kimbo/ds003020/derivatives/fmriprep"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_utaustin/sub-${SUBJECT_ID}"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"

mkdir -p ${OUTPUT_DIR} ${WORK_DIR}

echo "=============================================="
echo "fMRIPrep - UT Austin NL (node2)"
echo "Subject: sub-${SUBJECT_ID}"
echo "Node: $(hostname)"
echo "Start: $(date)"
echo "=============================================="

BOLD_COUNT=$(ls ${BIDS_DIR}/sub-${SUBJECT_ID}/ses-*/func/*.nii.gz 2>/dev/null | wc -l)
echo "BOLD files: ${BOLD_COUNT}"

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
echo "Completed: sub-${SUBJECT_ID} in $((END_TIME - START_TIME))s"
rm -rf ${WORK_DIR}
