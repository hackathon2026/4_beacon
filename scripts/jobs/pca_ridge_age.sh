#!/bin/bash
#SBATCH --job-name=pca_age
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/pca_age_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/pca_age_%j.err
#SBATCH --nodelist=node3
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:30:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

/scratch/connectome/kimbo/env/neuromamba/bin/python -u scripts/test_pca_ridge.py --task age
