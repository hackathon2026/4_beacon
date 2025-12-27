#!/bin/bash
#SBATCH --job-name=fmriprep_sing_recon
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=48:00:00
#SBATCH --nodelist=node1
#SBATCH --output=/storage/connectome/kimbo/ds002345/logs/sing_reconall_%j.out
#SBATCH --error=/storage/connectome/kimbo/ds002345/logs/sing_reconall_%j.err

# ============================================================
# fMRIPrep Singularity - Node2 (WITH FreeSurfer recon-all)
# Subjects: sub-001, sub-002, sub-003
# Purpose: Benchmark reconall time
#
# Key settings:
#   --use-syn-sdc: Fieldmap-less distortion correction (no fmap data)
#   --use-aroma: ICA-AROMA denoising for naturalistic paradigm
#   --output-spaces: MNI152NLin2009cAsym 2mm (standard for group analysis)
# ============================================================

set -e

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds002345"
OUTPUT_DIR="/storage/connectome/kimbo/ds002345/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/connectome/kimbo/ds002345/logs/timing_reconall.csv"

# Create directories
mkdir -p ${WORK_DIR}
mkdir -p ${TEMPLATEFLOW_DIR}
mkdir -p $(dirname ${SINGULARITY_IMG})
mkdir -p $(dirname ${TIMING_LOG})

# Pull image if not exists
if [ ! -f ${SINGULARITY_IMG} ]; then
    echo "Pulling fMRIPrep singularity image..."
    singularity pull ${SINGULARITY_IMG} docker://nipreps/fmriprep:23.2.1
fi

# Initialize timing log
if [ ! -f ${TIMING_LOG} ]; then
    echo "subject,reconall,start_time,end_time,elapsed_seconds,elapsed_hours" > ${TIMING_LOG}
fi

# Test subjects
SUBJECTS=("001" "002" "003")

echo "=============================================="
echo "fMRIPrep Singularity - Node2 (WITH recon-all)"
echo "Image: ${SINGULARITY_IMG}"
echo "Settings: --use-syn-sdc --use-aroma"
echo "Start time: $(date)"
echo "=============================================="

for SUBJECT_ID in "${SUBJECTS[@]}"; do
    echo ""
    echo ">>> Processing sub-${SUBJECT_ID} (with recon-all)..."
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
        --use-aroma \
        --nprocs 32 \
        --omp-nthreads 8 \
        --mem-mb 115000 \
        -w /work \
        --skip_bids_validation

    END_TIME=$(date +%s)
    END_DATE=$(date -Iseconds)
    ELAPSED=$((END_TIME - START_TIME))
    ELAPSED_HOURS=$(echo "scale=2; ${ELAPSED}/3600" | bc)

    echo "sub-${SUBJECT_ID},yes,${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS}" >> ${TIMING_LOG}

    echo ">>> Finished sub-${SUBJECT_ID}"
    echo ">>> Elapsed: ${ELAPSED} seconds (${ELAPSED_HOURS} hours)"
    echo ""
done

echo "=============================================="
echo "All subjects (with recon-all) completed!"
echo "Timing log: ${TIMING_LOG}"
echo "End time: $(date)"
echo "=============================================="
