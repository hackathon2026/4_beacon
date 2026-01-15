#!/bin/bash
#SBATCH --job-name=preprocess_emofilm
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_preprocess_emofilm.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_preprocess_emofilm.err
#SBATCH --partition=debug
#SBATCH --nodelist=node3
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=12:00:00

echo "=========================================="
echo "Emo-FilM Preprocessing for BrainJEPA"
echo "=========================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start: $(date)"
echo "=========================================="

export TMPDIR=/scratch/connectome/kimbo/tmp
mkdir -p $TMPDIR

cd /scratch/connectome/kimbo/beacon-benchmark

PYTHON=/scratch/connectome/kimbo/env/neuromamba/bin/python

echo ""
echo "Python: $PYTHON"
$PYTHON --version

echo ""
echo "=========================================="
echo "Step 1: Preprocessing Sex Task (1 film)"
echo "=========================================="
$PYTHON scripts/preprocess_emofilm_for_brainjepa.py \
    --task sex \
    --films AfterTheRain \
    --output-dir /scratch/connectome/kimbo/beacon-benchmark/data/processed/emofilm_sex_1film

echo ""
echo "=========================================="
echo "Step 2: Preprocessing Age Task (1 film)"
echo "=========================================="
$PYTHON scripts/preprocess_emofilm_for_brainjepa.py \
    --task age \
    --films AfterTheRain \
    --output-dir /scratch/connectome/kimbo/beacon-benchmark/data/processed/emofilm_age_1film

echo ""
echo "=========================================="
echo "Preprocessing Complete!"
echo "End: $(date)"
echo "=========================================="
