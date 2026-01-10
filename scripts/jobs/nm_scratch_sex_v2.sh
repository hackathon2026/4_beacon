#!/bin/bash
#SBATCH --job-name=nm_scratch_sex
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_scratch_sex_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_scratch_sex_%j.err
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=128G
#SBATCH --time=04:00:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=16

/storage/connectome/jubin/neuromamba_env/bin/python scripts/run_neuromamba_fixed.py \
    --task sex \
    --strategy scratch \
    --epochs 50 \
    --batch-size 4
