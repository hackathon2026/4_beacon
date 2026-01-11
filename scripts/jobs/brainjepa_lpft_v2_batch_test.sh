#!/bin/bash
#SBATCH --job-name=bj_lpft_v2_test
#SBATCH --partition=gpu
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:30:00
#SBATCH --output=logs/slurm_brainjepa_lpft_v2_test_%j.out
#SBATCH --error=logs/slurm_brainjepa_lpft_v2_test_%j.err

echo "=============================================="
echo "Brain-JEPA LP-FT v2 - Batch Size Test"
echo "=============================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo ""

# Environment
source ~/.bashrc
export TMPDIR=/scratch/connectome/kimbo/tmp

# Python environment
PYTHON="/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python"

cd /scratch/connectome/kimbo/beacon-benchmark

# Test with 1 epoch each stage for timing
echo "=============================================="
echo "Testing batch_size=8..."
echo "=============================================="
START=$(date +%s)
$PYTHON scripts/test_brainjepa_lpft_v2.py \
    --task sex \
    --lp-epochs 1 \
    --ft-epochs 1 \
    --batch-size 8
END=$(date +%s)
echo "batch_size=8 time: $((END-START))s"
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1
echo ""

echo "=============================================="
echo "Testing batch_size=16..."
echo "=============================================="
START=$(date +%s)
$PYTHON scripts/test_brainjepa_lpft_v2.py \
    --task sex \
    --lp-epochs 1 \
    --ft-epochs 1 \
    --batch-size 16
END=$(date +%s)
echo "batch_size=16 time: $((END-START))s"
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1
echo ""

echo "=============================================="
echo "Testing batch_size=32..."
echo "=============================================="
START=$(date +%s)
$PYTHON scripts/test_brainjepa_lpft_v2.py \
    --task sex \
    --lp-epochs 1 \
    --ft-epochs 1 \
    --batch-size 32
END=$(date +%s)
echo "batch_size=32 time: $((END-START))s"
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1
echo ""

echo "=============================================="
echo "End time: $(date)"
echo "=============================================="
