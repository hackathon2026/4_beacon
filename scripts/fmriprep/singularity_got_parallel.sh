#!/bin/bash
#SBATCH --job-name=fmriprep_got
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=24
#SBATCH --mem=80G
#SBATCH --time=02:00:00
#SBATCH --exclude=node1,node3
#SBATCH --array=0-72%6
#SBATCH --output=/storage/connectome/kimbo/ds004848/logs/fmriprep_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds004848/logs/fmriprep_%A_%a.err

# ============================================================
# fMRIPrep - Game of Thrones (ds004848) - PARALLEL ARRAY
# N = 73 (DP: 28, Control: 45)
#
# Optimization:
#   - 24 CPU, 80GB per subject (reduced for parallelism)
#   - %6: 6 concurrent jobs (3 per node × 2 nodes)
#   - ~40min/subject → 73/6 × 40min ≈ 8-9 hours total
# ============================================================

set -e

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds004848"
OUTPUT_DIR="/storage/connectome/kimbo/ds004848/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing/got"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/connectome/kimbo/ds004848/logs/timing_fmriprep.csv"

# Create directories
mkdir -p ${OUTPUT_DIR}
mkdir -p ${WORK_DIR}
mkdir -p $(dirname ${TIMING_LOG})

# Get subject list
SUBJECTS=($(ls ${BIDS_DIR} | grep "^sub-" | sed 's/sub-//' | sort))
SUBJECT_ID=${SUBJECTS[$SLURM_ARRAY_TASK_ID]}

echo "=============================================="
echo "fMRIPrep - Game of Thrones (ds004848)"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID} / ${#SUBJECTS[@]}"
echo "Subject: sub-${SUBJECT_ID}"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo "=============================================="

# Skip if already processed
if [ -d "${OUTPUT_DIR}/sub-${SUBJECT_ID}/func" ]; then
    echo ">>> sub-${SUBJECT_ID} already processed, skipping..."
    exit 0
fi

START_TIME=$(date +%s)
START_DATE=$(date -Iseconds)

# Create unique work dir for this subject
SUBJ_WORK_DIR="${WORK_DIR}/sub-${SUBJECT_ID}_${SLURM_ARRAY_TASK_ID}"
rm -rf ${SUBJ_WORK_DIR}
mkdir -p ${SUBJ_WORK_DIR}

# Run fMRIPrep with reduced resources
singularity run --cleanenv \
    -B ${BIDS_DIR}:/data:ro \
    -B ${OUTPUT_DIR}:/out \
    -B ${SUBJ_WORK_DIR}:/work \
    -B ${FS_LICENSE}:/opt/freesurfer/license.txt:ro \
    -B ${TEMPLATEFLOW_DIR}:/opt/templateflow \
    ${SINGULARITY_IMG} \
    /data /out participant \
    --participant-label ${SUBJECT_ID} \
    --output-spaces MNI152NLin2009cAsym:res-2 \
    --fs-no-reconall \
    --nprocs 24 \
    --omp-nthreads 6 \
    --mem-mb 75000 \
    -w /work \
    --skip_bids_validation

STATUS=$?
END_TIME=$(date +%s)
END_DATE=$(date -Iseconds)
ELAPSED=$((END_TIME - START_TIME))
ELAPSED_HOURS=$(echo "scale=2; ${ELAPSED}/3600" | bc)

# Clean up work dir
rm -rf ${SUBJ_WORK_DIR}

# Thread-safe logging (use flock)
{
    flock -x 200
    if [ $STATUS -eq 0 ]; then
        echo "sub-${SUBJECT_ID},${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},success" >> ${TIMING_LOG}
    else
        echo "sub-${SUBJECT_ID},${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},failed" >> ${TIMING_LOG}
    fi
} 200>/tmp/fmriprep_got_log.lock

if [ $STATUS -eq 0 ]; then
    echo ">>> Finished sub-${SUBJECT_ID} - SUCCESS (${ELAPSED_HOURS}h)"
else
    echo ">>> Finished sub-${SUBJECT_ID} - FAILED"
    exit 1
fi
