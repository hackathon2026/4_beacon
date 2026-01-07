#!/bin/bash
#SBATCH --job-name=fmriprep_gbu_n2
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/connectome/kimbo/ds001545/logs/fmriprep_node2_%j.out
#SBATCH --error=/storage/connectome/kimbo/ds001545/logs/fmriprep_node2_%j.err

# ============================================================
# fMRIPrep Singularity - GBU Temporal Learning (ds001545)
# Node: node2 (Subjects 01-15)
#
# Dataset Info:
#   - 30 subjects total, 3 runs each
#   - TR: 1.5s, ~10min per run
#   - Fieldmaps: phasediff available
#   - NOTE: Discard first 3 volumes post-fMRIPrep (T1 equilibration)
#
# Key settings:
#   --use-syn-sdc: Fieldmap-less SDC (or use fieldmaps if working)
#   --fs-no-reconall: Skip FreeSurfer for speed
# ============================================================

set -e

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds001545"
OUTPUT_DIR="/storage/connectome/kimbo/ds001545/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing/ds001545_node2"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/connectome/kimbo/ds001545/logs/timing_node2.csv"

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
    echo "subject,node,start_time,end_time,elapsed_seconds,elapsed_hours" > ${TIMING_LOG}
fi

# Subjects for node2: 01-15
SUBJECTS=($(seq -w 01 15))

echo "=============================================="
echo "fMRIPrep - GBU Temporal Learning (ds001545)"
echo "Node: node2"
echo "Subjects: ${SUBJECTS[*]}"
echo "Image: ${SINGULARITY_IMG}"
echo "Settings: --use-syn-sdc --fs-no-reconall"
echo "Start time: $(date)"
echo "=============================================="

for SUBJECT_ID in "${SUBJECTS[@]}"; do
    # Skip if already processed
    if [ -f "${OUTPUT_DIR}/sub-${SUBJECT_ID}/func/sub-${SUBJECT_ID}_task-movie_run-01_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz" ]; then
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

    END_TIME=$(date +%s)
    END_DATE=$(date -Iseconds)
    ELAPSED=$((END_TIME - START_TIME))
    ELAPSED_HOURS=$(echo "scale=2; ${ELAPSED}/3600" | bc)

    echo "sub-${SUBJECT_ID},node2,${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS}" >> ${TIMING_LOG}

    echo ">>> Finished sub-${SUBJECT_ID}"
    echo ">>> Elapsed: ${ELAPSED} seconds (${ELAPSED_HOURS} hours)"
    echo ""

    # Clean work dir to save space
    rm -rf ${WORK_DIR}/sub-${SUBJECT_ID}
done

echo "=============================================="
echo "Node2 subjects completed!"
echo "Timing log: ${TIMING_LOG}"
echo "End time: $(date)"
echo "=============================================="
