#!/bin/bash
# =============================================================================
# Emo-FilM Benchmark SLURM Submission Script
# =============================================================================
#
# This script submits SLURM jobs for Emo-FilM benchmark experiments.
# Supports pca_ridge (baseline) and brainjepa (foundation model) with
# multiple training strategies (scratch, ft, lpft).
#
# Usage:
#   ./scripts/submit_emofilm_benchmark.sh --model pca_ridge --task sex
#   ./scripts/submit_emofilm_benchmark.sh --model brainjepa --task sex --strategy ft
#   ./scripts/submit_emofilm_benchmark.sh --all-scalar    # Submit all scalar tasks
#   ./scripts/submit_emofilm_benchmark.sh --all-emotion   # Submit all emotion tasks
#   ./scripts/submit_emofilm_benchmark.sh --test-time     # 1-epoch test run
#
# PRD-aligned W&B naming/tagging is automatic.
# =============================================================================

set -e

# =============================================================================
# Default Configuration
# =============================================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Python environments
PCA_RIDGE_PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"
BRAINJEPA_PYTHON="/scratch/connectome/kimbo/conda_envs/brainjepa/bin/python"

# Default SLURM settings
DEFAULT_TIME_BASELINE="00:30:00"
DEFAULT_TIME_FOUNDATION="02:00:00"
DEFAULT_MEM="32G"
DEFAULT_NODE_BASELINE="node2"
DEFAULT_NODE_FOUNDATION="node1"

# Test run settings (1-epoch)
TEST_TIME="00:15:00"
TEST_EPOCHS=1

# =============================================================================
# Parse Arguments
# =============================================================================

MODEL=""
TASK=""
STRATEGY="scratch"
TIME=""
MEM="$DEFAULT_MEM"
NODE=""
DRY_RUN=false
TEST_MODE=false
ALL_SCALAR=false
ALL_EMOTION=false
ALL_TASKS=false
PHASE="full"
GROUP_TYPE="strategy_comparison"

show_help() {
    cat << EOF
Emo-FilM Benchmark SLURM Submission

Usage: $0 [OPTIONS]

Required (unless using --all-* flags):
  --model MODEL       Model to run (pca_ridge, brainjepa)
  --task TASK         Task to run (sex, age, emotion_good, emotion_valence)

Optional:
  --strategy STRAT    Training strategy: scratch, ft, lpft (default: scratch)
  --time TIME         SLURM time limit (default: 30min baseline, 2hr foundation)
  --mem MEM           Memory limit (default: 32G)
  --node NODE         Node to run on (default: node2 for baseline, node1 for foundation)
  --phase PHASE       W&B phase tag: test, debug, full, ablation (default: full)
  --group-type TYPE   W&B group: strategy_comparison, model_comparison (default: strategy_comparison)
  --dry-run           Print command without submitting
  --test-time         1-epoch test run (15min timeout, phase=test)

Batch submission:
  --all-scalar        Submit all scalar tasks (sex, age) for specified model
  --all-emotion       Submit all emotion tasks for specified model
  --all-tasks         Submit ALL tasks for specified model

Examples:
  # Single task
  $0 --model pca_ridge --task sex

  # Foundation model with fine-tuning
  $0 --model brainjepa --task sex --strategy ft

  # 1-epoch test run first
  $0 --model brainjepa --task sex --strategy ft --test-time

  # All scalar tasks with pca_ridge
  $0 --model pca_ridge --all-scalar

  # All tasks with brainjepa (scratch, ft, lpft)
  $0 --model brainjepa --all-tasks --strategy ft
EOF
    exit 0
}

while [[ $# -gt 0 ]]; do
    case $1 in
        --model) MODEL="$2"; shift 2 ;;
        --task) TASK="$2"; shift 2 ;;
        --strategy) STRATEGY="$2"; shift 2 ;;
        --time) TIME="$2"; shift 2 ;;
        --mem) MEM="$2"; shift 2 ;;
        --node) NODE="$2"; shift 2 ;;
        --phase) PHASE="$2"; shift 2 ;;
        --group-type) GROUP_TYPE="$2"; shift 2 ;;
        --dry-run) DRY_RUN=true; shift ;;
        --test-time) TEST_MODE=true; PHASE="test"; shift ;;
        --all-scalar) ALL_SCALAR=true; shift ;;
        --all-emotion) ALL_EMOTION=true; shift ;;
        --all-tasks) ALL_TASKS=true; shift ;;
        --help|-h) show_help ;;
        *) echo "Unknown option: $1"; show_help ;;
    esac
done

# =============================================================================
# Validation
# =============================================================================

if [[ -z "$MODEL" ]]; then
    echo "Error: --model is required"
    exit 1
fi

if [[ "$MODEL" != "pca_ridge" && "$MODEL" != "brainjepa" ]]; then
    echo "Error: model must be pca_ridge or brainjepa"
    exit 1
fi

# Task validation (unless using batch mode)
if [[ "$ALL_SCALAR" = false && "$ALL_EMOTION" = false && "$ALL_TASKS" = false ]]; then
    if [[ -z "$TASK" ]]; then
        echo "Error: --task is required (or use --all-scalar/--all-emotion/--all-tasks)"
        exit 1
    fi
fi

# =============================================================================
# Helper Functions
# =============================================================================

get_python_env() {
    local model=$1
    if [[ "$model" == "pca_ridge" ]]; then
        echo "$PCA_RIDGE_PYTHON"
    else
        echo "$BRAINJEPA_PYTHON"
    fi
}

get_default_node() {
    local model=$1
    if [[ "$model" == "pca_ridge" ]]; then
        echo "$DEFAULT_NODE_BASELINE"
    else
        echo "$DEFAULT_NODE_FOUNDATION"
    fi
}

get_default_time() {
    local model=$1
    if [[ "$model" == "pca_ridge" ]]; then
        echo "$DEFAULT_TIME_BASELINE"
    else
        echo "$DEFAULT_TIME_FOUNDATION"
    fi
}

needs_gpu() {
    local model=$1
    if [[ "$model" == "pca_ridge" ]]; then
        return 1  # false
    else
        return 0  # true
    fi
}

submit_job() {
    local model=$1
    local task=$2
    local strategy=$3
    local time_limit=$4
    local mem=$5
    local node=$6
    local phase=$7
    local group_type=$8
    local test_mode=$9

    local python_env=$(get_python_env "$model")
    local job_name="emofilm_${model}_${task}_${strategy}"

    # Build Python command
    local epochs_arg=""
    if [[ "$test_mode" = true ]]; then
        epochs_arg="--epochs $TEST_EPOCHS"
        job_name="${job_name}_test"
    fi

    local python_cmd="$python_env ${PROJECT_DIR}/scripts/run_benchmark_emofilm.py \\
        --model $model \\
        --task $task \\
        --strategy $strategy \\
        --phase $phase \\
        --group-type $group_type $epochs_arg"

    # Build SLURM command
    local gpu_arg=""
    if needs_gpu "$model"; then
        gpu_arg="#SBATCH --gres=gpu:1"
    fi

    local slurm_script=$(cat << SLURM_EOF
#!/bin/bash
#SBATCH --job-name=$job_name
#SBATCH --nodelist=$node
#SBATCH --time=$time_limit
#SBATCH --mem=$mem
#SBATCH --output=${PROJECT_DIR}/logs/slurm_%j_${job_name}.out
#SBATCH --error=${PROJECT_DIR}/logs/slurm_%j_${job_name}.err
$gpu_arg

# Environment setup
export TMPDIR=/scratch/connectome/kimbo/tmp
mkdir -p \$TMPDIR

# Run benchmark
echo "=========================================="
echo "Emo-FilM Benchmark Job"
echo "=========================================="
echo "Model: $model"
echo "Task: $task"
echo "Strategy: $strategy"
echo "Phase: $phase"
echo "Node: \$(hostname)"
echo "GPU: \$CUDA_VISIBLE_DEVICES"
echo "=========================================="

cd ${PROJECT_DIR}

$python_cmd
SLURM_EOF
)

    if [[ "$DRY_RUN" = true ]]; then
        echo ""
        echo "========================================"
        echo "[DRY RUN] Would submit: $job_name"
        echo "========================================"
        echo "$slurm_script"
        echo ""
    else
        # Create logs directory
        mkdir -p "${PROJECT_DIR}/logs"

        # Submit job
        echo "$slurm_script" | sbatch
        echo "Submitted: $job_name"
    fi
}

# =============================================================================
# Task Lists
# =============================================================================

SCALAR_TASKS=("sex" "age")
EMOTION_TASKS=("emotion_good" "emotion_valence")
ALL_TASK_LIST=("${SCALAR_TASKS[@]}" "${EMOTION_TASKS[@]}")

# =============================================================================
# Main Logic
# =============================================================================

# Set defaults if not specified
if [[ -z "$NODE" ]]; then
    NODE=$(get_default_node "$MODEL")
fi

if [[ -z "$TIME" ]]; then
    if [[ "$TEST_MODE" = true ]]; then
        TIME="$TEST_TIME"
    else
        TIME=$(get_default_time "$MODEL")
    fi
fi

echo ""
echo "============================================"
echo "Emo-FilM Benchmark Submission"
echo "============================================"
echo "Model: $MODEL"
echo "Strategy: $STRATEGY"
echo "Node: $NODE"
echo "Time: $TIME"
echo "Memory: $MEM"
echo "Phase: $PHASE"
echo "Test Mode: $TEST_MODE"
echo "Dry Run: $DRY_RUN"
echo "============================================"
echo ""

# Determine which tasks to run
tasks_to_run=()

if [[ "$ALL_TASKS" = true ]]; then
    tasks_to_run=("${ALL_TASK_LIST[@]}")
elif [[ "$ALL_SCALAR" = true ]]; then
    tasks_to_run=("${SCALAR_TASKS[@]}")
elif [[ "$ALL_EMOTION" = true ]]; then
    tasks_to_run=("${EMOTION_TASKS[@]}")
else
    tasks_to_run=("$TASK")
fi

# Submit jobs
for task in "${tasks_to_run[@]}"; do
    submit_job "$MODEL" "$task" "$STRATEGY" "$TIME" "$MEM" "$NODE" "$PHASE" "$GROUP_TYPE" "$TEST_MODE"
done

# Summary
echo ""
echo "============================================"
echo "Submission Complete"
echo "============================================"
echo "Jobs submitted: ${#tasks_to_run[@]}"
echo ""
echo "Monitor with: squeue -u \$(whoami)"
echo "Logs in: ${PROJECT_DIR}/logs/"
echo ""
echo "W&B Dashboard: https://wandb.ai/snu-connectome/beacon"
echo "============================================"
