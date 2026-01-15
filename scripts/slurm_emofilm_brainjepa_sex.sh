#!/bin/bash
#SBATCH --job-name=emofilm_jepa_sex
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_jepa_sex.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_jepa_sex.err
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=24:00:00

echo "=========================================="
echo "Emo-FilM: BrainJEPA + Sex (FT)"
echo "=========================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start: $(date)"
echo "=========================================="

export TMPDIR=/scratch/connectome/kimbo/tmp
mkdir -p $TMPDIR

cd /scratch/connectome/kimbo/beacon-benchmark

PYTHON=/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python

echo "Python: $PYTHON"
$PYTHON --version

echo ""
echo "Running benchmark..."
$PYTHON scripts/run_benchmark_emofilm.py \
    --model brainjepa \
    --task sex \
    --strategy ft \
    --epochs 50 \
    --phase test

echo ""
echo "End: $(date)"
