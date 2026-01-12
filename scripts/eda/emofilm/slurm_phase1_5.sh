#!/bin/bash
#SBATCH --job-name=emofilm_phase1_5
#SBATCH --output=logs/emofilm_phase1_5_%j.out
#SBATCH --error=logs/emofilm_phase1_5_%j.err
#SBATCH --nodelist=node1
#SBATCH --cpus-per-task=8
#SBATCH --mem=96G
#SBATCH --time=02:00:00

echo "=== Emo-FilM Phase 1.5: Preprocessing Comparison ==="
echo "Start time: $(date)"
echo "Node: $(hostname)"
echo ""

PYTHON=/home/connectome/kimbo/.conda/envs/swiftio/bin/python

cd /scratch/connectome/kimbo/beacon-benchmark

$PYTHON scripts/eda/emofilm/test_phase1_5_preprocessing.py

echo ""
echo "End time: $(date)"
