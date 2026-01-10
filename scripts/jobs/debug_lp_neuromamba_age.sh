#!/bin/bash
#SBATCH --job-name=lp_debug_age
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/debug_lp_age_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/debug_lp_age_%j.err
#SBATCH --nodelist=node3
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00

# Debug script for NeuroMamba LP (Linear Probing)
# Task: age regression
# Expected: Should learn something (correlation > 0.1)

set -e

echo "============================================================"
echo "NeuroMamba LP Debug - Age Regression"
echo "============================================================"
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $(hostname)"
echo "Start time: $(date)"
echo ""

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

# Run debug script
echo "Running debug script..."
/scratch/connectome/kimbo/env/neuromamba/bin/python -u scripts/debug_lp_neuromamba.py \
    --task age \
    --epochs 20

echo ""
echo "End time: $(date)"
echo "============================================================"

