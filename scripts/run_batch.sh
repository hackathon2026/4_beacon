#!/bin/bash
# BEACON Batch Benchmark Runner
#
# Usage:
#   ./scripts/run_batch.sh <task> [models...]
#
# Examples:
#   ./scripts/run_batch.sh sex              # All models
#   ./scripts/run_batch.sh sex swift        # Single model
#   ./scripts/run_batch.sh age ridge pca    # Multiple models
#
# Models: ridge, pca_ridge, swift, neuromamba, brainjepa

set -e

TASK=${1:-sex}
shift 2>/dev/null || true

# Default: all models
if [ $# -eq 0 ]; then
    MODELS="ridge pca_ridge swift neuromamba brainjepa"
else
    MODELS="$@"
fi

echo "============================================"
echo "BEACON Batch Benchmark"
echo "============================================"
echo "Task: ${TASK}"
echo "Models: ${MODELS}"
echo "Date: $(date)"
echo ""

cd /scratch/connectome/kimbo/beacon-benchmark

# Submit each model
for model in $MODELS; do
    echo -n "Submitting ${model}... "

    # GPU models need --gres=gpu:1
    case $model in
        swift|neuromamba|brainjepa)
            GRES="--gres=gpu:1"
            ;;
        *)
            GRES=""
            ;;
    esac

    JOB_ID=$(sbatch --parsable ${GRES} scripts/slurm_benchmark.sh ${model} ${TASK})

    echo "Job ID: ${JOB_ID} ${GRES:+(GPU)}"
done

echo ""
echo "============================================"
echo "All jobs submitted. Monitor with:"
echo "  squeue -u kimbo"
echo ""
echo "Check results after completion:"
echo "  ls results/*_${TASK}_*.yaml"
echo "============================================"
