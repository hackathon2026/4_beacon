#!/bin/bash
#SBATCH --job-name=beacon
#SBATCH --output=logs/slurm_%j_%x.out
#SBATCH --error=logs/slurm_%j_%x.err
#SBATCH --partition=debug
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=4:00:00

# Usage: sbatch scripts/slurm_benchmark.sh <model> <task> [pretrained] [checkpoint]
# Example: sbatch scripts/slurm_benchmark.sh neuromamba sex
# Example: sbatch scripts/slurm_benchmark.sh neuromamba sex pretrained
# Example: sbatch scripts/slurm_benchmark.sh neuromamba sex pretrained 5M_E256
#
# Models:
#   - ridge, pca_ridge: CPU only (beacon env)
#   - swift, neuromamba: GPU required (swiftio env)
#   - brainjepa: GPU required (brainjepa env)
#
# Pretrained options:
#   - neuromamba: 1M_E128, 3M_E192, 5M_E256 (default)
#   - swift: contrastive
#   - brainjepa: (TBD)

MODEL=${1:-pca_ridge}
TASK=${2:-sex}
PRETRAINED=${3:-}
CHECKPOINT=${4:-}

# Select Python environment based on model
# - GPU models (node1/node3): use /home envs
# - CPU baselines (node2): use /scratch/neuromamba env (has sklearn)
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
    pca_ridge)
        PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
        ;;
    *)
        PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
        ;;
esac

# Build pretrained args
PRETRAINED_ARGS=""
if [ "$PRETRAINED" = "pretrained" ]; then
    PRETRAINED_ARGS="--pretrained"
    if [ -n "$CHECKPOINT" ]; then
        PRETRAINED_ARGS="$PRETRAINED_ARGS --checkpoint $CHECKPOINT"
    fi
fi

echo "============================================"
echo "BEACON Benchmark: ${MODEL} - ${TASK}"
if [ -n "$PRETRAINED_ARGS" ]; then
    echo "Mode: PRETRAINED ${CHECKPOINT:-default}"
else
    echo "Mode: SCRATCH"
fi
echo "============================================"
echo "Date: $(date)"
echo "Node: $(hostname)"
echo "Python: ${PYTHON}"

# Check GPU availability for GPU models
case $MODEL in
    swift|neuromamba|brainjepa)
        echo "GPU: $CUDA_VISIBLE_DEVICES"
        if [ -z "$CUDA_VISIBLE_DEVICES" ]; then
            echo "WARNING: No GPU assigned but model requires GPU!"
        fi
        ;;
    *)
        echo "GPU: Not required (CPU model)"
        ;;
esac
echo ""

cd /scratch/connectome/kimbo/beacon-benchmark

# Run benchmark
PYTHONPATH=/scratch/connectome/kimbo/beacon-benchmark:$PYTHONPATH \
${PYTHON} -u scripts/run_benchmark.py \
    --model ${MODEL} \
    --task ${TASK} \
    ${PRETRAINED_ARGS}

echo ""
echo "Done: $(date)"
