#!/bin/bash
#SBATCH --job-name=prep_lpp
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/prep_lpp_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/prep_lpp_%j.err
#SBATCH --nodelist=node1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=04:00:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

echo "LePetitPrince Multi-Run Preprocessing"
echo "49 subjects × 9 runs = 441 files"
echo ""

/scratch/connectome/kimbo/env/neuromamba/bin/python -u scripts/preprocess_lepetitprince_multirun.py --overwrite
