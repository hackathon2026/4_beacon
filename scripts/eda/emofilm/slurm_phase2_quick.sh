#!/bin/bash
#SBATCH --job-name=emofilm_p2q
#SBATCH --output=logs/emofilm_phase2_quick_%j.out
#SBATCH --error=logs/emofilm_phase2_quick_%j.err
#SBATCH --nodelist=node1
#SBATCH --cpus-per-task=4
#SBATCH --mem=96G
#SBATCH --time=01:00:00

echo "=== Emo-FilM Phase 2: QUICK TEST ==="
echo "Start: $(date)"
echo "Node: $(hostname)"

PYTHON=/home/connectome/kimbo/.conda/envs/swiftio/bin/python
cd /scratch/connectome/kimbo/beacon-benchmark

$PYTHON scripts/eda/emofilm/run_full_eda.py --phase 2 --quick --n-subjects 3

echo "End: $(date)"
