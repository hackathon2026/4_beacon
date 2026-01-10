#!/bin/bash
#SBATCH --job-name=nm_e128_test
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_e128_test_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_e128_test_%j.err
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=00:15:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=16

echo "Testing embed_dim=128 to check if Triton shared memory issue is resolved"
echo "Expected: If backward pass works, RTX A5000 can run smaller models"

/storage/connectome/jubin/neuromamba_env/bin/python scripts/run_neuromamba_fixed.py \
    --task sex \
    --strategy scratch \
    --epochs 2 \
    --batch-size 4 \
    --embed-dim 128
