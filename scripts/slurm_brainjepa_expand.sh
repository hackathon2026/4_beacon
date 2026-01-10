#!/bin/bash
#SBATCH --job-name=jepa_expand
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/jepa_expand_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/jepa_expand_%j.err
#SBATCH --time=04:00:00
#SBATCH --mem=64G
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --nodelist=node1

cd /scratch/connectome/kimbo/beacon-benchmark

# Disable Python output buffering for real-time logs
export PYTHONUNBUFFERED=1

echo "============================================"
echo "Brain-JEPA Scratch with expand_runs"
echo "============================================"
echo "Node: $(hostname)"
echo "Date: $(date)"
echo "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)"

# Sex task
echo ""
echo "--- SEX TASK (Scratch) ---"
/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python scripts/test_brainjepa_scalar.py \
    --task sex \
    --strategy scratch \
    --epochs 50 \
    --expand-runs

# Age task
echo ""
echo "--- AGE TASK (Scratch) ---"
/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python scripts/test_brainjepa_scalar.py \
    --task age \
    --strategy scratch \
    --epochs 50 \
    --expand-runs

echo ""
echo "Done!"
