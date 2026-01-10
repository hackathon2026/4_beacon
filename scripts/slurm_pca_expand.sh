#!/bin/bash
#SBATCH --job-name=pca_expand
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/pca_expand_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/pca_expand_%j.err
#SBATCH --time=02:00:00
#SBATCH --mem=32G
#SBATCH --cpus-per-task=8
#SBATCH --nodelist=node2

cd /scratch/connectome/kimbo/beacon-benchmark

# Disable Python output buffering for real-time logs
export PYTHONUNBUFFERED=1

echo "============================================"
echo "PCA Ridge with expand_runs"
echo "============================================"
echo "Node: $(hostname)"
echo "Date: $(date)"

# Sex task
echo ""
echo "--- SEX TASK ---"
/scratch/connectome/kimbo/env/neuromamba/bin/python scripts/run_benchmark.py \
    --model pca_ridge \
    --dataset lepetitprince \
    --tasks sex \
    --expand-runs

# Age task
echo ""
echo "--- AGE TASK ---"
/scratch/connectome/kimbo/env/neuromamba/bin/python scripts/run_benchmark.py \
    --model pca_ridge \
    --dataset lepetitprince \
    --tasks age \
    --expand-runs

echo ""
echo "Done!"
