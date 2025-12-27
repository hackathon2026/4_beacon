#!/bin/bash
#SBATCH --job-name=bjepa_sex
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_sex.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_sex.err
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00

echo "========================================"
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $SLURM_NODELIST"
echo "GPU: $CUDA_VISIBLE_DEVICES"
echo "Start: $(date)"
echo "========================================"

cd /scratch/connectome/kimbo/beacon-benchmark
export PYTHONPATH="/scratch/connectome/kimbo/beacon-benchmark:/scratch/connectome/kimbo/Brain-JEPA:$PYTHONPATH"

nvidia-smi --query-gpu=name,memory.total --format=csv

echo ""
echo "Running Brain-JEPA Sex Classification Test..."
/home/connectome/kimbo/.conda/envs/swiftio/bin/python scripts/test_brainjepa_sex.py

echo ""
echo "========================================"
echo "End: $(date)"
echo "========================================"
