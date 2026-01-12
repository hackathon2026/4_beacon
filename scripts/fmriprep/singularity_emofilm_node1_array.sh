#!/bin/bash
#SBATCH --job-name=emofilm_n1
#SBATCH --array=0-6
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=120G
#SBATCH --time=72:00:00
#SBATCH --nodelist=node1
#SBATCH --output=/storage/bigdata/Emo-FilM/brain_data/logs/fmriprep_node1_%A_%a.out
#SBATCH --error=/storage/bigdata/Emo-FilM/brain_data/logs/fmriprep_node1_%A_%a.err

# Emo-FiLM fMRIPrep - Node1 (S03-S09, 7명)
set -e

SUBJECTS=("S03" "S04" "S05" "S06" "S07" "S08" "S09")
SUBJECT_ID=${SUBJECTS[$SLURM_ARRAY_TASK_ID]}

BIDS_DIR="/storage/bigdata/Emo-FilM/brain_data"
OUTPUT_DIR="/storage/bigdata/Emo-FilM/brain_data/derivatives/fmriprep"
WORK_DIR="/scratch/connectome/kimbo/fmriprep_work_sing/emofilm_${SUBJECT_ID}"
FS_LICENSE="/scratch/connectome/kimbo/beacon-benchmark/license.txt"
SINGULARITY_IMG="/scratch/connectome/kimbo/singularity_images/fmriprep-23.2.1.sif"
TEMPLATEFLOW_DIR="/scratch/connectome/kimbo/templateflow"
TIMING_LOG="/storage/bigdata/Emo-FilM/brain_data/logs/timing_fmriprep.csv"

mkdir -p ${OUTPUT_DIR} ${WORK_DIR} $(dirname ${TIMING_LOG})

echo "=== fMRIPrep Emo-FiLM - node1 - sub-${SUBJECT_ID} - $(date) ==="

if [ -d "${OUTPUT_DIR}/sub-${SUBJECT_ID}/ses-1/func" ]; then
    echo ">>> Already processed, skipping..."
    exit 0
fi

START_TIME=$(date +%s)
rm -rf ${WORK_DIR} && mkdir -p ${WORK_DIR}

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
ELAPSED=$(( $(date +%s) - START_TIME ))
HOURS=$(echo "scale=2; ${ELAPSED}/3600" | bc)

if [ $STATUS -eq 0 ]; then
    echo "sub-${SUBJECT_ID},node1,$(date -Iseconds),${ELAPSED},${HOURS},success" >> ${TIMING_LOG}
    echo ">>> SUCCESS (${HOURS}h)"
else
    echo "sub-${SUBJECT_ID},node1,$(date -Iseconds),${ELAPSED},${HOURS},failed" >> ${TIMING_LOG}
    exit 1
fi

rm -rf ${WORK_DIR}
