#!/bin/bash
#SBATCH --job-name=nm_lp_age
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_lp_age_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/nm_lp_age_%j.err
#SBATCH --nodelist=node3
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

/scratch/connectome/kimbo/env/neuromamba/bin/python -u scripts/test_lazy_neuromamba.py \
    --task age \
    --epochs 50 \
    --batch-size 4 \
    --lr 1e-3 \
    --pretrained \
    --freeze-encoder
