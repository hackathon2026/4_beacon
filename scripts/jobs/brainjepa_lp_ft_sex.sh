#!/bin/bash
#SBATCH --job-name=bj_lp_then_ft
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=logs/slurm_brainjepa_lp_ft_sex_%j.out
#SBATCH --error=logs/slurm_brainjepa_lp_ft_sex_%j.err

echo "=============================================="
echo "Brain-JEPA LP then FT - Sex Classification"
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

echo "=== Stage 1: Linear Probing ==="
echo "Using test_brainjepa_scalar.py with strategy=lp"
$PYTHON scripts/test_brainjepa_scalar.py \
    --task sex \
    --strategy lp \
    --epochs 20 \
    --expand-runs

echo ""
echo "=== Stage 2: Fine-tuning ==="
echo "Using test_brainjepa_scalar.py with strategy=ft"
$PYTHON scripts/test_brainjepa_scalar.py \
    --task sex \
    --strategy ft \
    --epochs 30 \
    --lr 1e-4 \
    --expand-runs

echo ""
echo "=============================================="
echo "End time: $(date)"
echo "=============================================="
