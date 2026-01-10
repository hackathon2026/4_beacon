#!/bin/bash
#SBATCH --job-name=lpft_age
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/lpft_age_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/lpft_age_%j.err
#SBATCH --nodelist=node3
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

/scratch/connectome/kimbo/env/neuromamba/bin/python -u scripts/test_lp_ft.py \
    --task age \
    --stage1-epochs 20 \
    --stage1-lr 1e-3 \
    --stage2-epochs 30 \
    --stage2-lr 1e-4 \
    --batch-size 2
