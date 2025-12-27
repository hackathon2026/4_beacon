#!/bin/bash
#SBATCH --job-name=swift_mamba
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_swift_mamba.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/slurm_%j_swift_mamba.err
#SBATCH --partition=debug
#SBATCH --nodelist=node3
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=02:00:00

echo "========================================"
echo "Job ID: $SLURM_JOB_ID"
echo "Node: $SLURM_NODELIST"
echo "GPU: $CUDA_VISIBLE_DEVICES"
echo "Start: $(date)"
echo "========================================"

cd /scratch/connectome/kimbo/beacon-benchmark
export PYTHONPATH="/scratch/connectome/kimbo/beacon-benchmark:$PYTHONPATH"

nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv

echo ""
echo "Running SwiFT & NeuroMamba Sex Classification Test (scratch)..."
/home/connectome/kimbo/.conda/envs/swiftio/bin/python scripts/test_swift_neuromamba_sex.py

echo ""
echo "========================================"
echo "End: $(date)"
echo "========================================"
