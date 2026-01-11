#!/bin/bash
#SBATCH --job-name=fmriprep_got
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=48:00:00
#SBATCH --nodelist=node4
#SBATCH --output=/storage/connectome/kimbo/ds004848/logs/fmriprep_%j.out
#SBATCH --error=/storage/connectome/kimbo/ds004848/logs/fmriprep_%j.err

# ============================================================
# fMRIPrep Singularity - Game of Thrones (ds004848)
# N = 73 (DP: 28, Control: 45)
# Social Domain - Face perception, Prosopagnosia
#
# Key settings:
#   - Fieldmap-based SDC (magnitude + phasediff available)
#   - --fs-no-reconall: Skip FreeSurfer surface reconstruction
#   - No --use-aroma (deprecated in newer fMRIPrep)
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

# Initialize timing log
if [ ! -f ${TIMING_LOG} ]; then
    echo "subject,start_time,end_time,elapsed_seconds,elapsed_hours,status" > ${TIMING_LOG}
fi

# Get all subjects
SUBJECTS=($(ls ${BIDS_DIR} | grep "^sub-" | sed 's/sub-//' | sort))

echo "=============================================="
echo "fMRIPrep - Game of Thrones (ds004848)"
echo "Image: ${SINGULARITY_IMG}"
echo "Total subjects: ${#SUBJECTS[@]}"
echo "Settings: Fieldmap SDC, --fs-no-reconall"
echo "Start time: $(date)"
echo "=============================================="

for SUBJECT_ID in "${SUBJECTS[@]}"; do
    # Skip if already processed
    if [ -d "${OUTPUT_DIR}/sub-${SUBJECT_ID}/func" ]; then
        echo ">>> sub-${SUBJECT_ID} already processed, skipping..."
        continue
    fi

    echo ""
    echo ">>> Processing sub-${SUBJECT_ID}..."
    echo ">>> Start: $(date)"

    START_TIME=$(date +%s)
    START_DATE=$(date -Iseconds)

    # Clean previous work dir for this subject
    rm -rf ${WORK_DIR}/sub-${SUBJECT_ID}
    mkdir -p ${WORK_DIR}/sub-${SUBJECT_ID}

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

    if [ $STATUS -eq 0 ]; then
        echo "sub-${SUBJECT_ID},${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},success" >> ${TIMING_LOG}
        echo ">>> Finished sub-${SUBJECT_ID} - SUCCESS"
    else
        echo "sub-${SUBJECT_ID},${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},failed" >> ${TIMING_LOG}
        echo ">>> Finished sub-${SUBJECT_ID} - FAILED"
    fi

    echo ">>> Elapsed: ${ELAPSED} seconds (${ELAPSED_HOURS} hours)"
    echo ""
done

echo "=============================================="
echo "Game of Thrones fMRIPrep completed!"
echo "Timing log: ${TIMING_LOG}"
echo "End time: $(date)"
echo "=============================================="
