#!/bin/bash
# submit_benchmark.sh - Submit benchmark jobs (1 job per model × task)
#
# Usage:
#   ./scripts/submit_benchmark.sh --model pca_ridge --dataset song --tasks "sex age"
#   ./scripts/submit_benchmark.sh --model swift --dataset song --tasks "sex age context" --gpu
#
# This script ensures:
#   - 1 Job = 1 Model × 1 Task (parallel execution)
#   - Consistent job names and log paths
#   - Correct python environment per model

set -e

# Default values
MODEL=""
DATASET=""
TASKS=""
GPU=false
DRY_RUN=false
NODE="node1"
TIME="01:00:00"
MEM="32G"
EPOCHS=""
TEST_TIME=false

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --model)
            MODEL="$2"
            shift 2
            ;;
        --dataset)
            DATASET="$2"
            shift 2
            ;;
        --tasks)
            TASKS="$2"
            shift 2
            ;;
        --gpu)
            GPU=true
            shift
            ;;
        --node)
            NODE="$2"
            shift 2
            ;;
        --time)
            TIME="$2"
            shift 2
            ;;
        --mem)
            MEM="$2"
            shift 2
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --epochs)
            EPOCHS="$2"
            shift 2
            ;;
        --test-time)
            TEST_TIME=true
            shift
            ;;
        -h|--help)
            echo "Usage: $0 --model MODEL --dataset DATASET --tasks \"task1 task2 ...\""
            echo ""
            echo "Options:"
            echo "  --model     Model name (pca_ridge, swift, neuromamba, brain_jepa)"
            echo "  --dataset   Dataset name (song, lepetitprince, narratives, sherlock, mrbean)"
            echo "  --tasks     Space-separated list of tasks (e.g., \"sex age context\")"
            echo "  --gpu       Request GPU (for foundation models)"
            echo "  --node      Node to use (default: node1)"
            echo "  --time      Time limit (default: 01:00:00)"
            echo "  --mem       Memory limit (default: 32G)"
            echo "  --epochs    Number of epochs (default: 50 for FM)"
            echo "  --test-time Run 1-epoch test to measure timing (sets --epochs 1, --time 00:15:00)"
            echo "  --dry-run   Print commands without submitting"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Validate required arguments
if [[ -z "$MODEL" || -z "$DATASET" || -z "$TASKS" ]]; then
    echo "Error: --model, --dataset, and --tasks are required"
    echo "Run with --help for usage"
    exit 1
fi

# Handle test-time mode: 1 epoch, 15 min timeout
if [[ "$TEST_TIME" == true ]]; then
    EPOCHS="1"
    TIME="00:15:00"
    echo "[TEST-TIME MODE] Running 1 epoch with 15 min timeout"
fi

# Select Python environment and node based on model
# IMPORTANT:
#   - Use /scratch paths for node compatibility
#   - CPU models (pca_ridge) → node2 (CPU-only)
#   - GPU models (swift, neuromamba, brain_jepa) → node1 (GPU)
case $MODEL in
    pca_ridge)
        PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
        # Baselines use CPU nodes by default
        if [[ "$NODE" == "node1" ]]; then
            NODE="node2"
        fi
        ;;
    swift)
        PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
        GPU=true
        NODE="node1"  # GPU required
        ;;
    neuromamba)
        PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
        GPU=true
        NODE="node1"  # GPU required
        ;;
    brain_jepa|brainjepa)
        PYTHON="/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python"
        GPU=true
        NODE="node1"  # GPU required
        MODEL="brainjepa"  # Normalize model name for run_benchmark.py
        ;;
    *)
        echo "Warning: Unknown model '$MODEL', using default python"
        PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
        ;;
esac

# Directories
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
LOG_DIR="$PROJECT_DIR/logs"

mkdir -p "$LOG_DIR"

# Build SLURM options
SLURM_OPTS="--cpus-per-task=4 --mem=$MEM --time=$TIME"

if [[ "$GPU" == true ]]; then
    SLURM_OPTS="$SLURM_OPTS --gres=gpu:1"
    # GPU jobs should use node1 or node3
    if [[ "$NODE" == "node2" || "$NODE" == "node4" ]]; then
        echo "Warning: GPU requested but $NODE is CPU-only. Using node1."
        NODE="node1"
    fi
fi

SLURM_OPTS="$SLURM_OPTS --nodelist=$NODE"

# Submit jobs for each task
echo "=============================================="
echo "Submitting benchmark jobs"
echo "  Model:   $MODEL"
echo "  Dataset: $DATASET"
echo "  Tasks:   $TASKS"
echo "  Python:  $PYTHON"
echo "  Node:    $NODE"
echo "  GPU:     $GPU"
echo "=============================================="
echo ""

JOB_IDS=""
for TASK in $TASKS; do
    JOB_NAME="${DATASET}_${MODEL}_${TASK}"
    LOG_FILE="$LOG_DIR/${JOB_NAME}_%j.out"
    ERR_FILE="$LOG_DIR/${JOB_NAME}_%j.err"

    # Determine which script to use based on task type
    if [[ "$TASK" == "f0" || "$TASK" == "intensity" ]]; then
        # Timeseries task - use appropriate script
        if [[ "$MODEL" == "pca_ridge" ]]; then
            SCRIPT="run_benchmark_timeseries.py"
        else
            # Foundation models use FM script
            SCRIPT="run_benchmark_timeseries_fm.py"
        fi
        # Build timeseries command with dataset-specific args
        if [[ "$DATASET" == "narratives" ]]; then
            CMD="$PYTHON -u $PROJECT_DIR/scripts/$SCRIPT --dataset $DATASET --model $MODEL --target $TASK --story pieman --hrf-method shift"
        else
            CMD="$PYTHON -u $PROJECT_DIR/scripts/$SCRIPT --dataset $DATASET --model $MODEL --target $TASK --hrf-method shift"
        fi
        # Add epochs parameter for FM models (not pca_ridge)
        if [[ -n "$EPOCHS" && "$MODEL" != "pca_ridge" ]]; then
            CMD="$CMD --epochs $EPOCHS"
        fi
    else
        # Scalar task - use standard benchmark script
        CMD="$PYTHON -u $PROJECT_DIR/scripts/run_benchmark.py --model $MODEL --dataset $DATASET --task $TASK"
    fi

    SBATCH_CMD="sbatch --job-name=$JOB_NAME --output=$LOG_FILE --error=$ERR_FILE $SLURM_OPTS --wrap=\"$CMD\""

    if [[ "$DRY_RUN" == true ]]; then
        echo "[DRY-RUN] $SBATCH_CMD"
    else
        # Submit and capture job ID
        OUTPUT=$(sbatch --job-name="$JOB_NAME" \
            --output="$LOG_FILE" \
            --error="$ERR_FILE" \
            $SLURM_OPTS \
            --wrap="$CMD")

        JOB_ID=$(echo "$OUTPUT" | awk '{print $4}')
        JOB_IDS="$JOB_IDS $JOB_ID"
        echo "Submitted: $JOB_NAME (Job $JOB_ID)"
    fi
done

echo ""
echo "=============================================="
if [[ "$DRY_RUN" == true ]]; then
    echo "Dry run complete. No jobs submitted."
else
    echo "All jobs submitted:$JOB_IDS"
    echo ""
    echo "Monitor with:"
    echo "  squeue -u \$USER"
    echo ""
    echo "Check logs:"
    echo "  tail -f $LOG_DIR/${DATASET}_${MODEL}_*.out"
fi
echo "=============================================="
