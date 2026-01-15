#!/bin/bash
#SBATCH --job-name=jepa_age_scratch
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_jepa_age_scratch.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_jepa_age_scratch.err
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=24:00:00

echo "=========================================="
echo "Emo-FilM: BrainJEPA + Age (SCRATCH)"
echo "=========================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start: $(date)"
echo "=========================================="

export TMPDIR=/scratch/connectome/kimbo/tmp
mkdir -p $TMPDIR

cd /scratch/connectome/kimbo/beacon-benchmark

PYTHON=/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python

$PYTHON scripts/run_benchmark_emofilm.py \
    --model brainjepa \
    --task age \
    --strategy scratch \
    --epochs 50 \
    --phase test

echo "End: $(date)"
