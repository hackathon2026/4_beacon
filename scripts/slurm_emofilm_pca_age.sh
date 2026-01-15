#!/bin/bash
#SBATCH --job-name=emofilm_pca_age
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_pca_age.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_pca_age.err
#SBATCH --partition=debug
#SBATCH --nodelist=node3
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=24:00:00

echo "=========================================="
echo "Emo-FilM: PCA Ridge + Age"
echo "=========================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start: $(date)"
echo "=========================================="

export TMPDIR=/scratch/connectome/kimbo/tmp
mkdir -p $TMPDIR

cd /scratch/connectome/kimbo/beacon-benchmark

PYTHON=/scratch/connectome/kimbo/env/neuromamba/bin/python

echo "Python: $PYTHON"
$PYTHON --version

echo ""
echo "Running benchmark..."
$PYTHON scripts/run_benchmark_emofilm.py \
    --model pca_ridge \
    --task age \
    --phase test

echo ""
echo "End: $(date)"
