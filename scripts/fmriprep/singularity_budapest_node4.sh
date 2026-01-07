#!/bin/bash
#SBATCH --job-name=fmriprep_budapest
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=80G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node4
#SBATCH --output=/storage/connectome/kimbo/ds003017/logs/fmriprep_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds003017/logs/fmriprep_%A_%a.err
#SBATCH --array=0-24%6

# ============================================================
# fMRIPrep Singularity - Array Job for Grand Budapest Hotel
# Dataset: ds003017 - 25 subjects
# Node: node4 (96 cores, 514GB)
# Parallelization: 6 concurrent jobs (16 cores, 80GB each)
#
# Settings:
#   - Fieldmaps: Uses dual-echo GRE (no --use-syn-sdc needed)
#   - --fs-no-reconall: Skip FreeSurfer (saves ~6 hours)
#   - --use-aroma: ICA-AROMA for naturalistic movie watching
#
# Expected time: ~1.5-2 hours per subject
# Total: 25 subjects / 6 concurrent = ~5 batches = ~8-10 hours
# ============================================================

set -e

# Subject ID mapping (non-sequential IDs)
SUBJECTS=(
    "sid000005"
    "sid000007"
    "sid000009"
    "sid000010"
    "sid000013"
    "sid000020"
    "sid000021"
    "sid000024"
    "sid000025"
    "sid000029"
    "sid000030"
    "sid000034"
    "sid000050"
    "sid000052"
    "sid000055"
    "sid000114"
    "sid000120"
    "sid000134"
    "sid000142"
    "sid000278"
    "sid000416"
    "sid000499"
    "sid000522"
    "sid000535"
    "sid000560"
)

# Get subject ID from array index
SUBJECT_ID=${SUBJECTS[$SLURM_ARRAY_TASK_ID]}

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds003017"
OUTPUT_DIR="/storage/connectome/kimbo/ds003017/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_budapest"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/connectome/kimbo/ds003017/logs/timing_budapest.csv"

# Create directories
mkdir -p ${WORK_DIR}/sub-${SUBJECT_ID}
mkdir -p ${OUTPUT_DIR}
mkdir -p ${TEMPLATEFLOW_DIR}
mkdir -p $(dirname ${TIMING_LOG})

# Initialize timing log (only once)
if [ ! -f ${TIMING_LOG} ]; then
    echo "subject,node,start_time,end_time,elapsed_seconds,elapsed_hours,status" > ${TIMING_LOG}
fi

echo "=============================================="
echo "fMRIPrep Array Job - Grand Budapest Hotel"
echo "Subject: sub-${SUBJECT_ID}"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo "=============================================="

START_TIME=$(date +%s)
START_DATE=$(date -Iseconds)

# Run fMRIPrep
# Note: Fieldmaps are available, fMRIPrep will auto-detect them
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
