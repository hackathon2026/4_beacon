#!/bin/bash
#SBATCH --job-name=emofilm_p2
#SBATCH --output=logs/emofilm_phase2_%j.out
#SBATCH --error=logs/emofilm_phase2_%j.err
#SBATCH --nodelist=node1
#SBATCH --cpus-per-task=8
#SBATCH --mem=96G
#SBATCH --time=04:00:00

echo "=== Emo-FilM Phase 2: Core Analyses ==="
echo "Start: $(date)"
echo "Node: $(hostname)"

PYTHON=/home/connectome/kimbo/.conda/envs/swiftio/bin/python
cd /scratch/connectome/kimbo/beacon-benchmark

$PYTHON scripts/eda/emofilm/run_full_eda.py --phase 2 --n-subjects 10

echo "End: $(date)"
