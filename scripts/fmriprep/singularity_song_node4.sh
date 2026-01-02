#!/bin/bash
#SBATCH --job-name=fmriprep_song
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=24:00:00
#SBATCH --nodelist=node1
#SBATCH --output=/storage/connectome/kimbo/ds004592/logs/fmriprep_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds004592/logs/fmriprep_%A_%a.err
#SBATCH --array=1-27%4

# ============================================================
# fMRIPrep Singularity - Array Job for SONG Dataset
# Dataset: SONG (ds004592) - 27 subjects, 7 runs each
# Node: node4 (GPU available)
# Parallelization: 4 concurrent jobs (32 cores, 120GB each)
#
# Settings:
#   --use-syn-sdc: Fieldmap-less distortion correction (PhaseEncodingDirection available!)
#   --fs-no-reconall: Skip FreeSurfer (saves ~3 hours per subject)
#
# Run structure per subject:
#   ses-01: T1w, sitcomep1, documentary
#   ses-02: sitcomep2, gradCPTface, gradCPTscene, rest1, rest2
#
# Expected time: ~4-5 hours per subject (7 runs, TR=1.0s)
# Total: 27 subjects / 4 concurrent = ~28-35 hours
# ============================================================

set -e

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds004592"
OUTPUT_DIR="/storage/connectome/kimbo/ds004592/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_song"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/connectome/kimbo/ds004592/logs/timing.csv"

# Get subject ID (001-027, zero-padded)
SUBJECT_ID=$(printf "%03d" ${SLURM_ARRAY_TASK_ID})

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
echo "fMRIPrep - SONG Dataset (ds004592)"
echo "Subject: sub-${SUBJECT_ID}"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo "Settings: --use-syn-sdc --fs-no-reconall"
echo "=============================================="

START_TIME=$(date +%s)
START_DATE=$(date -Iseconds)

# Run fMRIPrep with SYN-SDC (PhaseEncodingDirection available in this dataset)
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
    --fs-no-reconall \
    --nprocs 32 \
    --omp-nthreads 8 \
    --mem-mb 115000 \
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
