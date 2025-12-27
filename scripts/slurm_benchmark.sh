#!/bin/bash
#SBATCH --job-name=benchmark
#SBATCH --output=logs/slurm_%j_benchmark.out
#SBATCH --error=logs/slurm_%j_benchmark.err
#SBATCH --partition=debug
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=4:00:00

# Usage: sbatch scripts/slurm_benchmark.sh <model> <task>
# Example: sbatch scripts/slurm_benchmark.sh neuromamba sex

MODEL=${1:-neuromamba}
TASK=${2:-sex}

echo "============================================"
echo "BEACON Benchmark: ${MODEL} - ${TASK}"
echo "============================================"
echo "Date: $(date)"
echo "Node: $(hostname)"
echo "GPU: $CUDA_VISIBLE_DEVICES"
echo ""

cd /scratch/connectome/kimbo/beacon-benchmark

# Run benchmark
PYTHONPATH=/scratch/connectome/kimbo/beacon-benchmark:$PYTHONPATH \
/home/connectome/kimbo/.conda/envs/swiftio/bin/python -u scripts/run_benchmark.py \
    --model ${MODEL} \
    --task ${TASK}

echo ""
echo "Done: $(date)"
