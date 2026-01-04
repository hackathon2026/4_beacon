#!/bin/bash
#SBATCH --job-name=beacon-ts
#SBATCH --output=logs/slurm_%j_%x.out
#SBATCH --error=logs/slurm_%j_%x.err
#SBATCH --partition=debug
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=4:00:00

# Usage: sbatch scripts/slurm_benchmark_timeseries.sh <model> <target> [section] [hrf_method]
# Example: sbatch scripts/slurm_benchmark_timeseries.sh pca_ridge f0 1 convolve
#
# Models: ridge, pca_ridge
# Targets: f0, intensity, logfreq, top_down, bottom_up, left_corner
# Section: 1-9 (default: 1)
# HRF Method: convolve (default), shift

MODEL=${1:-pca_ridge}
TARGET=${2:-f0}
SECTION=${3:-1}
HRF_METHOD=${4:-convolve}

# Baselines use neuromamba env on /scratch (accessible from all nodes including node2)
PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"

echo "============================================"
echo "BEACON Timeseries Benchmark: ${MODEL} - ${TARGET}"
echo "============================================"
echo "Date: $(date)"
echo "Node: $(hostname)"
echo "Section: ${SECTION}"
echo "HRF Method: ${HRF_METHOD}"
echo "Python: ${PYTHON}"
echo ""

cd /scratch/connectome/kimbo/beacon-benchmark

# Run benchmark
PYTHONPATH=/scratch/connectome/kimbo/beacon-benchmark:$PYTHONPATH \
${PYTHON} -u scripts/run_benchmark_timeseries.py \
    --model ${MODEL} \
    --target ${TARGET} \
    --section ${SECTION} \
    --hrf-method ${HRF_METHOD}

echo ""
echo "Done: $(date)"
