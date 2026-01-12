#!/bin/bash
#SBATCH --job-name=emofilm_ts_good
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_ts_good.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_emofilm_ts_good.err
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=24:00:00

echo "=========================================="
echo "Emo-FilM Timeseries Test: BrainJEPA + emotion_ts_good"
echo "=========================================="
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start: $(date)"
echo "=========================================="

# Environment setup
export TMPDIR=/scratch/connectome/kimbo/tmp
mkdir -p $TMPDIR

cd /scratch/connectome/kimbo/beacon-benchmark

# Use brainjepa environment
PYTHON=/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python

echo ""
echo "Python: $PYTHON"
$PYTHON --version

echo ""
echo "Running timeseries benchmark..."
$PYTHON scripts/run_benchmark_emofilm.py \
    --model brainjepa \
    --task emotion_ts_good \
    --strategy ft \
    --epochs 1 \
    --phase test

echo ""
echo "=========================================="
echo "End: $(date)"
echo "=========================================="
