#!/bin/bash
#SBATCH --job-name=jepa_emofilm_pt
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_jepa_pt.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_jepa_pt.err
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=04:00:00

# Usage:
#   sbatch scripts/slurm_emofilm_brainjepa_pt.sh sex scratch
#   sbatch scripts/slurm_emofilm_brainjepa_pt.sh sex ft
#   sbatch scripts/slurm_emofilm_brainjepa_pt.sh age scratch
#   sbatch scripts/slurm_emofilm_brainjepa_pt.sh age ft

TASK=${1:-sex}
STRATEGY=${2:-scratch}

echo "=========================================="
echo "Emo-FilM: BrainJEPA + ${TASK} (${STRATEGY}) - PT Mode"
echo "=========================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start: $(date)"
echo "=========================================="

export TMPDIR=/scratch/connectome/kimbo/tmp
mkdir -p $TMPDIR

cd /scratch/connectome/kimbo/beacon-benchmark

PYTHON=/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python

echo ""
echo "Python: $PYTHON"
$PYTHON --version

echo ""
echo "CUDA devices: $CUDA_VISIBLE_DEVICES"
nvidia-smi --query-gpu=name,memory.total --format=csv

# Check if pre-processed data exists
PT_DIR="/scratch/connectome/kimbo/beacon-benchmark/data/processed/emofilm_${TASK}_1film"
if [ ! -d "$PT_DIR" ]; then
    echo ""
    echo "ERROR: Pre-processed data not found at $PT_DIR"
    echo "Run preprocessing first: sbatch scripts/slurm_preprocess_emofilm.sh"
    exit 1
fi

echo ""
echo "Pre-processed data found at: $PT_DIR"
ls -la $PT_DIR/

echo ""
echo "=========================================="
echo "Running benchmark..."
echo "=========================================="

$PYTHON scripts/run_benchmark_emofilm.py \
    --model brainjepa \
    --task ${TASK} \
    --strategy ${STRATEGY} \
    --epochs 50 \
    --use-pt \
    --processed-dir ${PT_DIR} \
    --phase test

echo ""
echo "=========================================="
echo "End: $(date)"
echo "=========================================="
