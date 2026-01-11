#!/bin/bash
#SBATCH --job-name=bj_lpft_sex
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=logs/slurm_brainjepa_lpft_sex_%j.out
#SBATCH --error=logs/slurm_brainjepa_lpft_sex_%j.err

echo "=============================================="
echo "Brain-JEPA LP-FT - Sex Classification"
echo "=============================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo ""

# Environment
source ~/.bashrc
export TMPDIR=/scratch/connectome/kimbo/tmp
export PYTHONUNBUFFERED=1

# Python environment (brainjepa)
PYTHON="/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python"

cd /scratch/connectome/kimbo/beacon-benchmark

echo "Running LP-FT (Kumar et al. 2022)..."
echo "  Stage1: 20 epochs, LR=1e-3 (head only)"
echo "  Stage2: 30 epochs, LR=1e-4 (full model)"
echo ""

$PYTHON scripts/test_brainjepa_scalar.py \
    --task sex \
    --strategy lpft \
    --expand-runs

echo ""
echo "=============================================="
echo "End time: $(date)"
echo "=============================================="
