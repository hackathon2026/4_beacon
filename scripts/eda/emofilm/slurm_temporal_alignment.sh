#!/bin/bash
#SBATCH --job-name=emofilm_temporal
#SBATCH --output=logs/emofilm_temporal_%j.out
#SBATCH --error=logs/emofilm_temporal_%j.err
#SBATCH --nodelist=node1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=01:00:00

echo "=== Emo-FilM Temporal Alignment Validation ==="
echo "Start time: $(date)"
echo "Node: $(hostname)"
echo ""

PYTHON=/home/connectome/kimbo/.conda/envs/swiftio/bin/python

cd /scratch/connectome/kimbo/beacon-benchmark

$PYTHON scripts/eda/emofilm/test_temporal_alignment.py

echo ""
echo "End time: $(date)"
