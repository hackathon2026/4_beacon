#!/bin/bash
#SBATCH --job-name=emofilm_n2
#SBATCH --array=0-14
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/bigdata/Emo-FilM/brain_data/logs/fmriprep_node2_%A_%a.out
#SBATCH --error=/storage/bigdata/Emo-FilM/brain_data/logs/fmriprep_node2_%A_%a.err

# ============================================================
# fMRIPrep Singularity Array Job - Node2 (Emo-FiLM)
# Dataset: Emo-FiLM (ds004892)
# Purpose: fMRIPrep 전처리 vs 저자 FSL 전처리 비교
#
# Array: 0-14 (15 subjects: S01-S11, S13-S16)
# Time limit: 72h per subject (4 sessions per subject)
# ============================================================

set -e

# Subject list (first 15 of 30)
SUBJECTS=("S01" "S02" "S03" "S04" "S05" "S06" "S07" "S08" "S09" "S10" "S11" "S13" "S14" "S15" "S16")
SUBJECT_ID=${SUBJECTS[$SLURM_ARRAY_TASK_ID]}

# Configuration
BIDS_DIR="/storage/bigdata/Emo-FilM/brain_data"
OUTPUT_DIR="/storage/bigdata/Emo-FilM/brain_data/derivatives/fmriprep"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing/emofilm_${SUBJECT_ID}"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/bigdata/Emo-FilM/brain_data/logs/timing_fmriprep.csv"

# Create directories
mkdir -p ${OUTPUT_DIR}
mkdir -p ${WORK_DIR}
mkdir -p $(dirname ${TIMING_LOG})

echo "=============================================="
echo "fMRIPrep - Emo-FiLM (ds004892)"
echo "Node: node2"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Subject: sub-${SUBJECT_ID}"
echo "Start time: $(date)"
echo "=============================================="

# Skip if already processed
if [ -d "${OUTPUT_DIR}/sub-${SUBJECT_ID}/ses-1/func" ]; then
    echo ">>> sub-${SUBJECT_ID} already processed, skipping..."
    exit 0
fi

START_TIME=$(date +%s)
START_DATE=$(date -Iseconds)

# Clean previous work dir for this subject
rm -rf ${WORK_DIR}
mkdir -p ${WORK_DIR}

# Run fMRIPrep
# Note: PhaseEncodingDirection exists (j-), so --use-syn-sdc is appropriate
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
    --nprocs 32 \
    --omp-nthreads 8 \
    --mem-mb 115000 \
    -w /work \
    --skip_bids_validation

STATUS=$?
END_TIME=$(date +%s)
END_DATE=$(date -Iseconds)
ELAPSED=$((END_TIME - START_TIME))
ELAPSED_HOURS=$(echo "scale=2; ${ELAPSED}/3600" | bc)

# Thread-safe logging
if [ $STATUS -eq 0 ]; then
    echo "sub-${SUBJECT_ID},node2,${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},success" >> ${TIMING_LOG}
    echo ">>> Finished sub-${SUBJECT_ID} - SUCCESS (${ELAPSED_HOURS}h)"
else
    echo "sub-${SUBJECT_ID},node2,${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},failed" >> ${TIMING_LOG}
    echo ">>> Finished sub-${SUBJECT_ID} - FAILED"
    exit 1
fi

# Clean work dir
rm -rf ${WORK_DIR}

echo "=============================================="
echo "Finished sub-${SUBJECT_ID}"
echo "End time: $(date)"
echo "=============================================="
