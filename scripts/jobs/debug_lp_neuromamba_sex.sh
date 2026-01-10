#!/bin/bash
#SBATCH --job-name=lp_debug_sex
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/debug_lp_sex_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/debug_lp_sex_%j.err
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00

# Debug script for NeuroMamba LP (Linear Probing)
# Task: sex classification
# Expected: Should learn something (not chance level 0.50)

set -e

echo "============================================================"
echo "NeuroMamba LP Debug - Sex Classification"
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
    --task sex \
    --epochs 20

echo ""
echo "End time: $(date)"
echo "============================================================"

