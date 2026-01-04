#!/bin/bash
#SBATCH --job-name=beacon-fm-ts
#SBATCH --output=logs/slurm_%j_%x.out
#SBATCH --error=logs/slurm_%j_%x.err
#SBATCH --partition=debug
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --gres=gpu:1
#SBATCH --time=4:00:00

# Usage: sbatch scripts/slurm_benchmark_timeseries_fm.sh <model> <target> <hrf_method> [wrapper]
# Example: sbatch scripts/slurm_benchmark_timeseries_fm.sh neuromamba f0 convolve cross_attention

MODEL=${1:-neuromamba}
TARGET=${2:-f0}
HRF_METHOD=${3:-convolve}
WRAPPER=${4:-cross_attention}

# Select Python based on model (all paths on /scratch for node accessibility)
case $MODEL in
    brainjepa)
        PYTHON="/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python"
        ;;
    swift)
        PYTHON="/home/connectome/kimbo/.conda/envs/swiftio/bin/python"
        ;;
    neuromamba)
        PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
        ;;
esac

echo "============================================"
echo "Foundation Model Timeseries Benchmark"
echo "============================================"
echo "Date: $(date)"
echo "Node: $(hostname)"
echo "Model: ${MODEL}"
echo "Target: ${TARGET}"
echo "HRF Method: ${HRF_METHOD}"
echo "Wrapper: ${WRAPPER}"
echo "Python: ${PYTHON}"
echo "GPU: $CUDA_VISIBLE_DEVICES"
echo ""

cd /scratch/connectome/kimbo/beacon-benchmark

PYTHONPATH=/scratch/connectome/kimbo/beacon-benchmark:$PYTHONPATH \
${PYTHON} -u scripts/run_benchmark_timeseries_fm.py \
    --model ${MODEL} \
    --target ${TARGET} \
    --hrf-method ${HRF_METHOD} \
    --wrapper ${WRAPPER}

echo ""
echo "Done: $(date)"
