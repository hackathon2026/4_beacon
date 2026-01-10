#!/bin/bash
#SBATCH --job-name=prep_lpp_par
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/prep_lpp_par_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/prep_lpp_par_%j.err
#SBATCH --nodelist=node2
#SBATCH --cpus-per-task=32
#SBATCH --mem=128G
#SBATCH --time=02:00:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

echo "LePetitPrince Parallel Preprocessing"
echo "Using 32 workers"
echo ""

# Use unbuffered output for real-time logging
PYTHONUNBUFFERED=1 /scratch/connectome/kimbo/env/neuromamba/bin/python scripts/preprocess_lpp_parallel.py --workers 32
