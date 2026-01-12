#!/bin/bash
#SBATCH --job-name=emofilm_p3
#SBATCH --output=logs/emofilm_phase3_%j.out
#SBATCH --error=logs/emofilm_phase3_%j.err
#SBATCH --nodelist=node1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=01:00:00

echo "=== Emo-FilM Phase 3: Advanced Analyses ==="
echo "Start: $(date)"
echo "Node: $(hostname)"

PYTHON=/home/connectome/kimbo/.conda/envs/swiftio/bin/python
cd /scratch/connectome/kimbo/beacon-benchmark

$PYTHON scripts/eda/emofilm/run_full_eda.py --phase 3

echo "End: $(date)"
