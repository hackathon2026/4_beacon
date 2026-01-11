#!/bin/bash
#SBATCH --job-name=bj_lpft_v1_sex
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=logs/slurm_brainjepa_lpft_v1_sex_%j.out
#SBATCH --error=logs/slurm_brainjepa_lpft_v1_sex_%j.err

echo "=============================================="
echo "Brain-JEPA LP-FT v1 (Simple) - Sex Classification"
echo "=============================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo ""

# Environment
source ~/.bashrc
export TMPDIR=/scratch/connectome/kimbo/tmp

# Python environment (brainjepa)
PYTHON="/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python"

cd /scratch/connectome/kimbo/beacon-benchmark

echo "Running LP-FT v1 (Simple)..."
echo "  Stage1: 20 epochs, LR=1e-3 (head only)"
echo "  Stage2: 30 epochs, LR=1e-4 (full model)"
echo ""

$PYTHON scripts/lpft_unified.py \
    --model brain_jepa \
    --task sex \
    --version v1 \
    --batch-size 8

echo ""
echo "=============================================="
echo "End time: $(date)"
echo "=============================================="
