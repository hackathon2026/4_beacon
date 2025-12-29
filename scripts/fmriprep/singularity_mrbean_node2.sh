#!/bin/bash
#SBATCH --job-name=fmriprep_mrbean
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=4:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/connectome/kimbo/Mr_Bean/logs/fmriprep_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/Mr_Bean/logs/fmriprep_%A_%a.err
#SBATCH --array=1-65%8

# ============================================================
# fMRIPrep Singularity - Array Job (NO recon-all)
# Dataset: Mr. Bean / NarrativePuzzle (ds005215) - 65 subjects
# Node: node2 (CPU-only)
# Parallelization: 8 concurrent jobs (8 cores, 32GB each)
#
# Key differences from Sherlock:
#   --use-syn-sdc: PhaseEncodingDirection available! (j-)
#   (Sherlock uses --ignore fieldmaps due to missing PE direction)
#
# Expected time: ~30 min per subject (1 run, 610 TRs)
# Total: 65 subjects / 8 concurrent = ~4-5 hours
# ============================================================

set -e

# Configuration
BIDS_DIR="/storage/bigdata/Mr_Bean/brain_data"
OUTPUT_DIR="/storage/connectome/kimbo/Mr_Bean/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_mrbean"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
SUBJECTS_FILE="/storage/connectome/kimbo/Mr_Bean/subjects.txt"
TIMING_LOG="/storage/connectome/kimbo/Mr_Bean/logs/timing.csv"

# Get subject ID from subjects file using array task ID
SUBJECT_LINE=$(sed -n "${SLURM_ARRAY_TASK_ID}p" ${SUBJECTS_FILE})
SUBJECT_ID=${SUBJECT_LINE#sub-}  # Remove 'sub-' prefix

# Create directories
mkdir -p ${WORK_DIR}/sub-${SUBJECT_ID}
mkdir -p ${TEMPLATEFLOW_DIR}
mkdir -p ${OUTPUT_DIR}
mkdir -p $(dirname ${TIMING_LOG})

# Initialize timing log (only once)
if [ ! -f ${TIMING_LOG} ]; then
    echo "subject,node,start_time,end_time,elapsed_seconds,elapsed_hours,status" > ${TIMING_LOG}
fi

echo "=============================================="
echo "fMRIPrep - Mr. Bean (NarrativePuzzle) Dataset"
echo "Subject: sub-${SUBJECT_ID}"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo "=============================================="

START_TIME=$(date +%s)
START_DATE=$(date -Iseconds)

# Run fMRIPrep
# Note: --use-syn-sdc instead of --ignore fieldmaps
#       because Mr. Bean has PhaseEncodingDirection in JSON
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
    --fs-no-reconall \
    --use-syn-sdc \
    --nprocs 8 \
    --omp-nthreads 4 \
    --mem-mb 30000 \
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
