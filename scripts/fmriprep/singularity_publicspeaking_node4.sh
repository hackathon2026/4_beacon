#!/bin/bash
#SBATCH --job-name=fmriprep_ps_n4
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node4
#SBATCH --output=/storage/connectome/kimbo/ds005920/logs/fmriprep_node4_%j.out
#SBATCH --error=/storage/connectome/kimbo/ds005920/logs/fmriprep_node4_%j.err

# ============================================================
# fMRIPrep Singularity - Node4 (Public Speaking ds005920)
# Subjects: sub-016 ~ sub-031 (16 subjects)
# Purpose: Preprocessing for BEACON benchmark
#
# Key settings:
#   --use-syn-sdc: Fieldmap-less distortion correction
#   --fs-no-reconall: Skip FreeSurfer surface reconstruction
#   --output-spaces MNI152NLin2009cAsym:res-2: Standard space
#
# Dataset info:
#   - TR: 1.0s
#   - 52 slices, 2.5mm isotropic
#   - Multiband factor 4
#   - PhaseEncodingDirection: j (A>>P)
#   - ~24 min × 2 runs per subject
#
# Estimated time: ~1.0-1.5h per subject × 16 = 16-24h total
# ============================================================

set -e

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds005920"
OUTPUT_DIR="/storage/connectome/kimbo/ds005920/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing/ds005920_node4"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/connectome/kimbo/ds005920/logs/timing_node4.csv"

# Create directories
mkdir -p ${OUTPUT_DIR}
mkdir -p ${WORK_DIR}
mkdir -p $(dirname ${TIMING_LOG})

# Pull image if not exists
if [ ! -f ${SINGULARITY_IMG} ]; then
    echo "Pulling fMRIPrep singularity image..."
    singularity pull ${SINGULARITY_IMG} docker://nipreps/fmriprep:23.2.1
fi

# Initialize timing log
if [ ! -f ${TIMING_LOG} ]; then
    echo "subject,start_time,end_time,elapsed_seconds,elapsed_hours,status" > ${TIMING_LOG}
fi

# Node4 subjects: sub-016 to sub-031
SUBJECTS=("016" "017" "018" "019" "020" "021" "022" "023" "024" "025" "026" "027" "028" "029" "030" "031")

echo "=============================================="
echo "fMRIPrep Singularity - Node4 (Public Speaking)"
echo "Dataset: ds005920"
echo "Image: ${SINGULARITY_IMG}"
echo "Settings: --use-syn-sdc --fs-no-reconall"
echo "Subjects: ${SUBJECTS[@]}"
echo "Start time: $(date)"
echo "=============================================="

for SUBJECT_ID in "${SUBJECTS[@]}"; do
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

    if [ $STATUS -eq 0 ]; then
        STATUS_STR="success"
    else
        STATUS_STR="failed"
    fi

    echo "sub-${SUBJECT_ID},${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},${STATUS_STR}" >> ${TIMING_LOG}

    echo ">>> Finished sub-${SUBJECT_ID}"
    echo ">>> Status: ${STATUS_STR}"
    echo ">>> Elapsed: ${ELAPSED} seconds (${ELAPSED_HOURS} hours)"
    echo ""

    # Clean work dir to save space
    rm -rf ${WORK_DIR}/sub-${SUBJECT_ID}
done

echo "=============================================="
echo "Node4 processing completed!"
echo "Subjects processed: ${#SUBJECTS[@]}"
echo "Timing log: ${TIMING_LOG}"
echo "End time: $(date)"
echo "=============================================="
