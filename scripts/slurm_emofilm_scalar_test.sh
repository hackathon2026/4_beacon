#!/bin/bash
#SBATCH --job-name=emofilm_sex_pca
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_sex_pca.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_sex_pca.err
#SBATCH --partition=debug
#SBATCH --nodelist=node2
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=24:00:00

echo "=========================================="
echo "Emo-FilM Scalar Test: PCA Ridge + Sex"
echo "=========================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start: $(date)"
echo "=========================================="

# Environment setup
export TMPDIR=/scratch/connectome/kimbo/tmp
mkdir -p $TMPDIR

cd /scratch/connectome/kimbo/beacon-benchmark

# Use neuromamba environment (available on node2)
PYTHON=/scratch/connectome/kimbo/env/neuromamba/bin/python

echo ""
echo "Python: $PYTHON"
$PYTHON --version

echo ""
echo "Running scalar benchmark..."
$PYTHON scripts/run_benchmark_emofilm.py \
    --model pca_ridge \
    --task sex \
    --phase test

echo ""
echo "=========================================="
echo "End: $(date)"
echo "=========================================="
