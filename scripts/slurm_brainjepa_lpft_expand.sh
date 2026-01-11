#!/bin/bash
#SBATCH --job-name=bj_lpft_expand
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/bj_lpft_expand_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/bj_lpft_expand_%j.err
#SBATCH --time=24:00:00
#SBATCH --mem=32G
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --nodelist=node1

cd /scratch/connectome/kimbo/beacon-benchmark

# Disable Python output buffering for real-time logs
export PYTHONUNBUFFERED=1

echo "============================================"
echo "Brain-JEPA LP-FT (2-stage + LLRD) with expand_runs"
echo "============================================"
echo "Node: $(hostname)"
echo "Date: $(date)"
echo "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)"

# Sex task - LP-FT (Stage1: LP 20ep, Stage2: FT 30ep with LLRD)
echo ""
echo "--- SEX TASK (LP-FT) ---"
/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python scripts/test_brainjepa_lp_ft.py \
    --task sex \
    --expand-runs

# Age task - LP-FT
echo ""
echo "--- AGE TASK (LP-FT) ---"
/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python scripts/test_brainjepa_lp_ft.py \
    --task age \
    --expand-runs

echo ""
echo "Done!"
