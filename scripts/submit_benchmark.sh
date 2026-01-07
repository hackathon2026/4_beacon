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
BATCH_SIZE=""
TEST_TIME=false
DISTRIBUTE_CPU=false
CPU_NODE_COUNTER=0
AUTO_SETTINGS=false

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
        --batch-size)
            BATCH_SIZE="$2"
            shift 2
            ;;
        --test-time)
            TEST_TIME=true
            shift
            ;;
        --distribute-cpu)
            DISTRIBUTE_CPU=true
            shift
            ;;
        --auto)
            AUTO_SETTINGS=true
            shift
            ;;
        --reset-cpu-counter)
            rm -f /tmp/beacon_cpu_node_counter
            echo "CPU node counter reset."
            exit 0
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
            echo "  --batch-size Batch size for training"
            echo "  --test-time Run 1-epoch test to measure timing (sets --epochs 1, --time 06:00:00)"
            echo "  --distribute-cpu  Distribute CPU jobs across node2/node4 (for pca_ridge)"
            echo "  --auto      Auto-apply optimal settings from configs/optimal/settings.cache"
            echo "  --reset-cpu-counter  Reset the CPU node distribution counter"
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

# Handle test-time mode: 1 epoch, 6 hour timeout (large datasets need time for data loading)
if [[ "$TEST_TIME" == true ]]; then
    EPOCHS="1"
    TIME="06:00:00"
    echo "[TEST-TIME MODE] Running 1 epoch with 6 hour timeout"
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
        # If user specified --node explicitly, use that
        # Otherwise default to node2 (or distribute if --distribute-cpu)
        if [[ "$NODE" == "node1" || "$NODE" == "node3" ]]; then
            # User didn't specify CPU node, use node2 as default
            NODE="node2"
        fi
        ;;
    swift)
        # SwiFT requires swiftio env with monai installed
        # swiftio is in /home, only accessible from node1
        PYTHON="/home/connectome/kimbo/.conda/envs/swiftio/bin/python"
        GPU=true
        # Force node1 only (swiftio env in /home not accessible from node3)
        NODE="node1"
        ;;
    neuromamba)
        PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
        GPU=true
        # Keep user-specified node if it's a GPU node, otherwise default to node1
        if [[ "$NODE" != "node1" && "$NODE" != "node3" ]]; then
            NODE="node1"
        fi
        ;;
    brain_jepa|brainjepa)
        PYTHON="/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python"
        GPU=true
        # Keep user-specified node if it's a GPU node, otherwise default to node1
        if [[ "$NODE" != "node1" && "$NODE" != "node3" ]]; then
            NODE="node1"
        fi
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
    # GPU jobs should use node1 or node3 (GPU nodes)
    if [[ "$NODE" != "node1" && "$NODE" != "node3" ]]; then
        echo "Warning: GPU requested but $NODE is CPU-only. Using node1."
        NODE="node1"
    fi
fi

# Handle CPU node distribution for pca_ridge
CPU_NODES=("node2" "node4")
CPU_COUNTER_FILE="/tmp/beacon_cpu_node_counter"

get_next_cpu_node() {
    if [[ ! -f "$CPU_COUNTER_FILE" ]]; then
        echo "0" > "$CPU_COUNTER_FILE"
    fi
    local counter=$(cat "$CPU_COUNTER_FILE")
    local idx=$((counter % 2))
    echo $((counter + 1)) > "$CPU_COUNTER_FILE"
    echo "${CPU_NODES[$idx]}"
}

# Apply distribute-cpu for pca_ridge
if [[ "$DISTRIBUTE_CPU" == true && "$MODEL" == "pca_ridge" ]]; then
    NODE=$(get_next_cpu_node)
    echo "[DISTRIBUTE-CPU] Using $NODE for this job"
fi

SLURM_OPTS="$SLURM_OPTS --nodelist=$NODE"

# Submit jobs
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

# Separate scalar and timeseries tasks
SCALAR_TASKS=""
TIMESERIES_TASKS=""
for TASK in $TASKS; do
    if [[ "$TASK" == "f0" || "$TASK" == "intensity" || "$TASK" == "engagement" ]]; then
        TIMESERIES_TASKS="$TIMESERIES_TASKS $TASK"
    else
        SCALAR_TASKS="$SCALAR_TASKS $TASK"
    fi
done
SCALAR_TASKS=$(echo $SCALAR_TASKS | xargs)  # trim whitespace
TIMESERIES_TASKS=$(echo $TIMESERIES_TASKS | xargs)

# ============================================================
# Submit SCALAR tasks
# ============================================================
# For pca_ridge: all scalar tasks in ONE job (data loaded once)
# For FM: one job per task (GPU parallelism)

if [[ -n "$SCALAR_TASKS" ]]; then
    if [[ "$MODEL" == "pca_ridge" ]]; then
        # PCA-Ridge: bundle all scalar tasks into ONE job
        TASK_LIST=$(echo $SCALAR_TASKS | tr ' ' '_')
        JOB_NAME="${DATASET}_${MODEL}_${TASK_LIST}"
        LOG_FILE="$LOG_DIR/${JOB_NAME}_%j.out"
        ERR_FILE="$LOG_DIR/${JOB_NAME}_%j.err"

        CMD="$PYTHON -u $PROJECT_DIR/scripts/run_benchmark.py --model $MODEL --dataset $DATASET --tasks \"$SCALAR_TASKS\""

        if [[ "$DRY_RUN" == true ]]; then
            echo "[DRY-RUN] sbatch --job-name=$JOB_NAME --output=$LOG_FILE --error=$ERR_FILE $SLURM_OPTS --wrap=\"$CMD\""
        else
            OUTPUT=$(sbatch --job-name="$JOB_NAME" \
                --output="$LOG_FILE" \
                --error="$ERR_FILE" \
                $SLURM_OPTS \
                --wrap="$CMD")
            JOB_ID=$(echo "$OUTPUT" | awk '{print $4}')
            JOB_IDS="$JOB_IDS $JOB_ID"
            echo "Submitted: $JOB_NAME (Job $JOB_ID) - tasks: $SCALAR_TASKS"
        fi
    else
        # Foundation models: one job per task (for GPU parallelism)
        for TASK in $SCALAR_TASKS; do
            JOB_NAME="${DATASET}_${MODEL}_${TASK}"
            LOG_FILE="$LOG_DIR/${JOB_NAME}_%j.out"
            ERR_FILE="$LOG_DIR/${JOB_NAME}_%j.err"

            # Auto-apply optimal settings if --auto flag is set
            TASK_TIME="$TIME"
            TASK_BATCH="$BATCH_SIZE"
            TASK_MEM="$MEM"
            if [[ "$AUTO_SETTINGS" == true ]]; then
                echo "[AUTO] Loading optimal settings for $MODEL/$DATASET/$TASK..."
                OPT_OUTPUT=$("$SCRIPT_DIR/get_optimal_settings.sh" --model "$MODEL" --dataset "$DATASET" --task "$TASK" 2>/dev/null || echo "")
                if [[ -n "$OPT_OUTPUT" ]]; then
                    # Parse output without overwriting existing vars
                    OPT_BATCH=$(echo "$OPT_OUTPUT" | grep '^BATCH_SIZE=' | cut -d'"' -f2)
                    OPT_TIME=$(echo "$OPT_OUTPUT" | grep '^TIME_LIMIT=' | cut -d'"' -f2)
                    OPT_MEM=$(echo "$OPT_OUTPUT" | grep '^MEM_LIMIT=' | cut -d'"' -f2)
                    OPT_SOURCE=$(echo "$OPT_OUTPUT" | grep '^SETTINGS_SOURCE=' | cut -d'"' -f2)
                    # Only override if user didn't specify (check against defaults)
                    [[ -z "$BATCH_SIZE" && -n "$OPT_BATCH" ]] && TASK_BATCH="$OPT_BATCH"
                    [[ "$TIME" == "01:00:00" && -n "$OPT_TIME" ]] && TASK_TIME="$OPT_TIME"
                    [[ "$MEM" == "32G" && -n "$OPT_MEM" ]] && TASK_MEM="$OPT_MEM"
                    echo "[AUTO] Applied: batch=$TASK_BATCH, time=$TASK_TIME, mem=$TASK_MEM (source: ${OPT_SOURCE:-default})"
                fi
            fi

            # Override SLURM opts with task-specific values
            TASK_SLURM_OPTS="--cpus-per-task=4 --mem=$TASK_MEM --time=$TASK_TIME --nodelist=$NODE"
            [[ "$GPU" == true ]] && TASK_SLURM_OPTS="$TASK_SLURM_OPTS --gres=gpu:1"

            CMD="$PYTHON -u $PROJECT_DIR/scripts/run_benchmark.py --model $MODEL --dataset $DATASET --tasks \"$TASK\""
            if [[ -n "$EPOCHS" ]]; then
                CMD="$CMD --epochs $EPOCHS"
            fi
            if [[ -n "$TASK_BATCH" ]]; then
                CMD="$CMD --batch-size $TASK_BATCH"
            fi

            if [[ "$DRY_RUN" == true ]]; then
                echo "[DRY-RUN] sbatch --job-name=$JOB_NAME --output=$LOG_FILE --error=$ERR_FILE $TASK_SLURM_OPTS --wrap=\"$CMD\""
            else
                OUTPUT=$(sbatch --job-name="$JOB_NAME" \
                    --output="$LOG_FILE" \
                    --error="$ERR_FILE" \
                    $TASK_SLURM_OPTS \
                    --wrap="$CMD")
                JOB_ID=$(echo "$OUTPUT" | awk '{print $4}')
                JOB_IDS="$JOB_IDS $JOB_ID"
                echo "Submitted: $JOB_NAME (Job $JOB_ID)"
            fi
        done
    fi
fi

# ============================================================
# Submit TIMESERIES tasks (always one job per task)
# ============================================================
for TASK in $TIMESERIES_TASKS; do
    JOB_NAME="${DATASET}_${MODEL}_${TASK}"
    LOG_FILE="$LOG_DIR/${JOB_NAME}_%j.out"
    ERR_FILE="$LOG_DIR/${JOB_NAME}_%j.err"

    if [[ "$MODEL" == "pca_ridge" ]]; then
        SCRIPT="run_benchmark_timeseries.py"
    else
        SCRIPT="run_benchmark_timeseries_fm.py"
    fi

    if [[ "$DATASET" == "narratives" ]]; then
        CMD="$PYTHON -u $PROJECT_DIR/scripts/$SCRIPT --dataset $DATASET --model $MODEL --target $TASK --story pieman --hrf-method shift"
    else
        CMD="$PYTHON -u $PROJECT_DIR/scripts/$SCRIPT --dataset $DATASET --model $MODEL --target $TASK --hrf-method shift"
    fi

    if [[ -n "$EPOCHS" && "$MODEL" != "pca_ridge" ]]; then
        CMD="$CMD --epochs $EPOCHS"
    fi
    if [[ -n "$BATCH_SIZE" && "$MODEL" != "pca_ridge" ]]; then
        CMD="$CMD --batch-size $BATCH_SIZE"
    fi

    if [[ "$DRY_RUN" == true ]]; then
        echo "[DRY-RUN] sbatch --job-name=$JOB_NAME --output=$LOG_FILE --error=$ERR_FILE $SLURM_OPTS --wrap=\"$CMD\""
    else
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
