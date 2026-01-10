#!/bin/bash
#SBATCH --job-name=ps_n2
#SBATCH --array=1-15
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node2
#SBATCH --output=/storage/connectome/kimbo/ds005920/logs/fmriprep_node2_%A_%a.out
#SBATCH --error=/storage/connectome/kimbo/ds005920/logs/fmriprep_node2_%A_%a.err

# ============================================================
# fMRIPrep Singularity Array Job - Node2 (Public Speaking ds005920)
# Array: 1-15 (sub-001 ~ sub-015)
# Time limit: 72h per subject
# ============================================================

set -e

# Map array index to subject ID
SUBJECTS=("001" "002" "003" "004" "005" "006" "007" "008" "009" "010" "011" "012" "013" "014" "015")
SUBJECT_ID=${SUBJECTS[$((SLURM_ARRAY_TASK_ID - 1))]}

# Configuration
BIDS_DIR="/storage/connectome/kimbo/ds005920"
OUTPUT_DIR="/storage/connectome/kimbo/ds005920/derivatives"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing/ds005920_${SUBJECT_ID}"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"

# Create directories
mkdir -p ${OUTPUT_DIR}
mkdir -p ${WORK_DIR}

echo "=============================================="
echo "fMRIPrep Array Job - Node2"
echo "Array Task ID: ${SLURM_ARRAY_TASK_ID}"
echo "Subject: sub-${SUBJECT_ID}"
echo "Start time: $(date)"
echo "=============================================="

# Run fMRIPrep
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

echo "=============================================="
echo "Finished sub-${SUBJECT_ID}"
echo "End time: $(date)"
echo "=============================================="

# Clean work dir
rm -rf ${WORK_DIR}
