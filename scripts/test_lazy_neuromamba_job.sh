#!/bin/bash
#SBATCH --job-name=lazy_test
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/lazy_test_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/lazy_test_%j.err
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:30:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

/scratch/connectome/kimbo/env/neuromamba/bin/python scripts/test_lazy_neuromamba.py \
    --task sex \
    --epochs 3 \
    --batch-size 2 \
    --pretrained

