#!/bin/bash
#SBATCH --job-name=nm_scratch_age
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_scratch_age_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_scratch_age_%j.err
#SBATCH --nodelist=node3
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

# Optimize for speed
export OMP_NUM_THREADS=16
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

/storage/connectome/jubin/neuromamba_env/bin/python scripts/run_neuromamba_fixed.py \
    --task age \
    --strategy scratch \
    --epochs 50 \
    --batch-size 4 \
    --lr 1e-4 \
    --lr-head 1e-3
