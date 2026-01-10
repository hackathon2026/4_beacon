#!/bin/bash
#SBATCH --job-name=test_fmamba
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/test_fmamba_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/test_fmamba_%j.err
#SBATCH --nodelist=node3
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=00:10:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

/storage/connectome/jubin/neuromamba_env/bin/python scripts/test_checkpoint_load.py
