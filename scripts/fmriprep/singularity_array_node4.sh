#!/bin/bash
#SBATCH --job-name=fmriprep_array
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=80G
#SBATCH --time=4:00:00
#SBATCH --nodelist=node4
#SBATCH --output=/storage/connectome/kimbo/ds002345/logs/fmriprep_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds002345/logs/fmriprep_%A_%a.err
#SBATCH --array=7-345%6

# ============================================================
# fMRIPrep Singularity - Array Job (NO recon-all)
# Dataset: ds002345 (Narratives) - 339 subjects (sub-007 ~ sub-345)
# Node: node4 (96 cores, 514GB)
# Parallelization: 6 concurrent jobs (16 cores, 80GB each)
#
# Settings:
#   --use-syn-sdc: Fieldmap-less distortion correction
#   --use-aroma: ICA-AROMA denoising
#   --fs-no-reconall: Skip FreeSurfer (saves ~6 hours per subject)
#
# Expected time: ~1.5 hours per subject
# Total: 339 subjects / 6 concurrent = ~85 hours (~3.5 days)
# ============================================================

set -e

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds002345"
OUTPUT_DIR="/storage/connectome/kimbo/ds002345/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_array"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/connectome/kimbo/ds002345/logs/timing_array.csv"

# Get subject ID from array task ID (zero-padded to 3 digits)
SUBJECT_ID=$(printf "%03d" ${SLURM_ARRAY_TASK_ID})

# Create directories
mkdir -p ${WORK_DIR}/sub-${SUBJECT_ID}
mkdir -p ${TEMPLATEFLOW_DIR}
mkdir -p $(dirname ${TIMING_LOG})

# Initialize timing log (only once)
if [ ! -f ${TIMING_LOG} ]; then
    echo "subject,node,start_time,end_time,elapsed_seconds,elapsed_hours,status" > ${TIMING_LOG}
fi

echo "=============================================="
echo "fMRIPrep Array Job - sub-${SUBJECT_ID}"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo "=============================================="

START_TIME=$(date +%s)
START_DATE=$(date -Iseconds)

# Run fMRIPrep
singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${WORK_DIR}/sub-${SUBJECT_ID}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW_DIR}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --use-syn-sdc \
    --use-aroma \
    --fs-no-reconall \
    --nprocs 16 \
    --omp-nthreads 4 \
    --mem-mb 75000 \
    -w /work \
    --skip_bids_validation

EXIT_CODE=$?
END_TIME=$(date +%s)
END_DATE=$(date -Iseconds)
ELAPSED=$((END_TIME - START_TIME))
ELAPSED_HOURS=$(echo "scale=2; ${ELAPSED}/3600" | bc)

# Determine status
if [ ${EXIT_CODE} -eq 0 ]; then
    STATUS="success"
else
    STATUS="failed"
fi

# Log timing (thread-safe append)
flock -x ${TIMING_LOG} -c "echo \"sub-${SUBJECT_ID},$(hostname),${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},${STATUS}\" >> ${TIMING_LOG}"

# Clean up work directory to save space
rm -rf ${WORK_DIR}/sub-${SUBJECT_ID}

echo "=============================================="
echo "Finished sub-${SUBJECT_ID}"
echo "Status: ${STATUS}"
echo "Elapsed: ${ELAPSED} seconds (${ELAPSED_HOURS} hours)"
echo "End time: $(date)"
echo "=============================================="
