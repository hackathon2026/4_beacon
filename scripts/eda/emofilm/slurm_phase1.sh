#!/bin/bash
#SBATCH --job-name=emofilm_phase1
#SBATCH --output=logs/emofilm_phase1_%j.out
#SBATCH --error=logs/emofilm_phase1_%j.err
#SBATCH --nodelist=node1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=01:00:00

echo "=== Emo-FilM Phase 1: Data Validation ==="
echo "Start time: $(date)"
echo "Node: $(hostname)"
echo ""

# Use swiftio environment
PYTHON=/home/connectome/kimbo/.conda/envs/swiftio/bin/python

cd /scratch/connectome/kimbo/beacon-benchmark

$PYTHON scripts/eda/emofilm/test_phase1.py

echo ""
echo "End time: $(date)"
