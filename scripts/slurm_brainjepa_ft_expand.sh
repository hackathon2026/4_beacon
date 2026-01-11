#!/bin/bash
#SBATCH --job-name=bj_ft_expand
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/bj_ft_expand_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/bj_ft_expand_%j.err
#SBATCH --time=24:00:00
#SBATCH --mem=32G
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:1
#SBATCH --nodelist=node1

cd /scratch/connectome/kimbo/beacon-benchmark

# Disable Python output buffering for real-time logs
export PYTHONUNBUFFERED=1

echo "============================================"
echo "Brain-JEPA FT with expand_runs"
echo "============================================"
echo "Node: $(hostname)"
echo "Date: $(date)"
echo "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)"

# Sex task - FT (Fine-tuning with pretrained, all params trainable)
echo ""
echo "--- SEX TASK (FT) ---"
/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python scripts/test_brainjepa_scalar.py \
    --task sex \
    --strategy ft \
    --expand-runs

# Age task - FT
echo ""
echo "--- AGE TASK (FT) ---"
/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python scripts/test_brainjepa_scalar.py \
    --task age \
    --strategy ft \
    --expand-runs

echo ""
echo "Done!"
