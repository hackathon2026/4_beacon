#!/bin/bash
#SBATCH --job-name=fmriprep_paranoia_n4
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node4
#SBATCH --output=/storage/connectome/kimbo/ds001338/logs/fmriprep_node4_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds001338/logs/fmriprep_node4_%A_%a.err
#SBATCH --array=0-10%2

# ============================================================
# fMRIPrep Singularity - ParanoiaStory (ds001338)
# Node: node4 (Subjects 12-22 of 22)
#
# Dataset Info:
#   - 22 subjects total (11F, 11M)
#   - 3 story runs: story1 (8:46), story2 (7:32), story3 (5:32)
#   - TR: 1.0s, Multiband 4
#   - Voxel: 2mm isotropic
#   - NO JSON sidecars -> ignore fieldmaps required
#
# Key settings:
#   --ignore fieldmaps: Skip SDC (no PhaseEncodingDirection available)
#   --fs-no-reconall: Skip FreeSurfer for speed
#
# Array: 11 subjects, 2 concurrent jobs
# Time: 72h per subject (conservative)
# ============================================================

set -e

# Subject ID array for node4 (last 11 subjects)
SUBJECTS=(
    tb3784
    tb3810
    tb3846
    tb3858
    tb3920
    tb3929
    tb3964
    tb3977
    tb4450
    tb4547
    tb4572
)

# Get subject ID from array task ID
SUBJECT_ID=${SUBJECTS[${SLURM_ARRAY_TASK_ID}]}

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds001338"
OUTPUT_DIR="/storage/connectome/kimbo/ds001338/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing/ds001338_node4"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/connectome/kimbo/ds001338/logs/timing_node4.csv"

# Create directories
mkdir -p ${OUTPUT_DIR}
mkdir -p ${WORK_DIR}/sub-${SUBJECT_ID}
mkdir -p $(dirname ${TIMING_LOG})

# Pull image if not exists
if [ ! -f ${SINGULARITY_IMG} ]; then
    echo "Pulling fMRIPrep singularity image..."
    singularity pull ${SINGULARITY_IMG} docker://nipreps/fmriprep:23.2.1
fi

# Initialize timing log (only once)
if [ ! -f ${TIMING_LOG} ]; then
    echo "subject,node,start_time,end_time,elapsed_seconds,elapsed_hours,status" > ${TIMING_LOG}
fi

# Skip if already processed
if [ -f "${OUTPUT_DIR}/sub-${SUBJECT_ID}/func/sub-${SUBJECT_ID}_task-story1_space-MNI152NLin2009cAsym_res-2_desc-preproc_bold.nii.gz" ]; then
    echo ">>> sub-${SUBJECT_ID} already processed, skipping..."
    exit 0
fi

echo "=============================================="
echo "fMRIPrep Array Job - ParanoiaStory (ds001338)"
echo "Subject: sub-${SUBJECT_ID}"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Node: $(hostname)"
echo "Settings: --ignore fieldmaps --fs-no-reconall"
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
    --ignore fieldmaps \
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
flock -x ${TIMING_LOG} -c "echo \"sub-${SUBJECT_ID},node4,${START_DATE},${END_DATE},${ELAPSED},${ELAPSED_HOURS},${STATUS}\" >> ${TIMING_LOG}"

# Clean up work directory to save space
rm -rf ${WORK_DIR}/sub-${SUBJECT_ID}

echo "=============================================="
echo "Finished sub-${SUBJECT_ID}"
echo "Status: ${STATUS}"
echo "Elapsed: ${ELAPSED} seconds (${ELAPSED_HOURS} hours)"
echo "End time: $(date)"
echo "=============================================="
