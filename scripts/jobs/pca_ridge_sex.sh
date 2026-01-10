#!/bin/bash
#SBATCH --job-name=pca_sex
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/pca_sex_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/pca_sex_%j.err
#SBATCH --nodelist=node2
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=00:30:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

/scratch/connectome/kimbo/env/neuromamba/bin/python -u scripts/test_pca_ridge.py --task sex
