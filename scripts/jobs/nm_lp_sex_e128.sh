#!/bin/bash
#SBATCH --job-name=nm_lp_e128
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_lp_e128_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_lp_e128_%j.err
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=00:30:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=16

echo "Testing LP with 1M_E128.pt checkpoint"

/storage/connectome/jubin/neuromamba_env/bin/python scripts/run_neuromamba_fixed.py \
    --task sex \
    --strategy lp \
    --epochs 50 \
    --batch-size 4 \
    --embed-dim 128
