#!/bin/bash
#SBATCH --job-name=fmriprep_mrbean_rerun
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=24:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/connectome/kimbo/Mr_Bean/logs/fmriprep_rerun_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/Mr_Bean/logs/fmriprep_rerun_%A_%a.err
#SBATCH --array=1-24%8

# ============================================================
# fMRIPrep Rerun - Mr. Bean Failed Subjects
# 24 subjects that have no fMRIPrep output (from QC check)
# Time: 24 hours (extended from 4 hours)
# ============================================================

set -e

# Configuration
BIDS_DIR="/storage/bigdata/Mr_Bean/brain_data"
OUTPUT_DIR="/storage/connectome/kimbo/Mr_Bean/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_mrbean"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
SUBJECTS_FILE="/storage/connectome/kimbo/Mr_Bean/subjects_failed.txt"
TIMING_LOG="/storage/connectome/kimbo/Mr_Bean/logs/timing_rerun.csv"

# Get subject ID from failed subjects file
SUBJECT_LINE=$(sed -n "${SLURM_ARRAY_TASK_ID}p" ${SUBJECTS_FILE})
SUBJECT_ID=${SUBJECT_LINE#sub-}

# Create directories
mkdir -p ${WORK_DIR}/sub-${SUBJECT_ID}
mkdir -p ${TEMPLATEFLOW_DIR}
mkdir -p ${OUTPUT_DIR}
mkdir -p $(dirname ${TIMING_LOG})

# Initialize timing log
if [ ! -f ${TIMING_LOG} ]; then
    echo "subject,node,start_time,end_time,elapsed_seconds,elapsed_hours,status" > ${TIMING_LOG}
fi

echo "=============================================="
echo "fMRIPrep RERUN - Mr. Bean Dataset"
echo "Subject: sub-${SUBJECT_ID}"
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

if [ ${EXIT_CODE} -eq 0 ]; then
    STATUS="success"
else
    STATUS="failed"
fi

flock -x ${TIMING_LOG} -c "echo \"sub-${SUBJECT_ID},$(hostname),${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},${STATUS}\" >> ${TIMING_LOG}"

rm -rf ${WORK_DIR}/sub-${SUBJECT_ID}

echo "=============================================="
echo "Finished sub-${SUBJECT_ID}"
echo "Status: ${STATUS}"
echo "Elapsed: ${ELAPSED} seconds (${ELAPSED_HOURS} hours)"
echo "End time: $(date)"
echo "=============================================="
