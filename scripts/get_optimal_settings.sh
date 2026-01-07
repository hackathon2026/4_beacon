#!/bin/bash
# get_optimal_settings.sh - Pure bash lookup for optimal settings
# No Python required - reads from settings.cache directly
#
# Usage:
#   # Get all settings as shell variables
#   eval $(./scripts/get_optimal_settings.sh --model swift --dataset lepetitprince --task sex)
#   echo $BATCH_SIZE  # 2
#
#   # Get specific field
#   ./scripts/get_optimal_settings.sh --model swift --dataset lepetitprince --task sex --field BATCH_SIZE

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
CACHE_FILE="$PROJECT_ROOT/configs/optimal/settings.cache"

# Parse arguments
MODEL=""
DATASET=""
TASK=""
FIELD=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --model) MODEL="$2"; shift 2 ;;
        --dataset) DATASET="$2"; shift 2 ;;
        --task) TASK="$2"; shift 2 ;;
        --field) FIELD="$2"; shift 2 ;;
        *) echo "Unknown option: $1"; exit 1 ;;
    esac
done

if [[ -z "$MODEL" || -z "$DATASET" || -z "$TASK" ]]; then
    echo "Error: --model, --dataset, and --task are required" >&2
    exit 1
fi

if [[ ! -f "$CACHE_FILE" ]]; then
    echo "Warning: Cache file not found: $CACHE_FILE" >&2
    echo "Using model defaults only" >&2
fi

# Source the cache file
source "$CACHE_FILE" 2>/dev/null || true

# Lookup function: experiment > model default > global default
lookup() {
    local setting=$1
    local model=$2
    local dataset=$3
    local task=$4

    # Try experiment-specific first
    local exp_var="${setting}__${model}__${dataset}__${task}"
    local exp_val="${!exp_var}"

    if [[ -n "$exp_val" ]]; then
        echo "$exp_val"
        return
    fi

    # Try model default
    local default_var="DEFAULT__${model}__${setting}"
    local default_val="${!default_var}"

    if [[ -n "$default_val" ]]; then
        echo "$default_val"
        return
    fi

    # Return empty (caller should handle)
    echo ""
}

# Get all settings
BATCH_SIZE=$(lookup "BATCH_SIZE" "$MODEL" "$DATASET" "$TASK")
TIME_LIMIT=$(lookup "TIME_LIMIT" "$MODEL" "$DATASET" "$TASK")
MEM_LIMIT=$(lookup "MEM_LIMIT" "$MODEL" "$DATASET" "$TASK")
GPU=$(lookup "GPU" "$MODEL" "$DATASET" "$TASK")
NODE=$(lookup "NODE" "$MODEL" "$DATASET" "$TASK")
PYTHON=$(lookup "PYTHON" "$MODEL" "$DATASET" "$TASK")

# Apply global defaults if still empty
[[ -z "$BATCH_SIZE" ]] && BATCH_SIZE=2
[[ -z "$TIME_LIMIT" ]] && TIME_LIMIT="01:00:00"
[[ -z "$MEM_LIMIT" ]] && MEM_LIMIT="32G"
[[ -z "$GPU" ]] && GPU="false"
[[ -z "$NODE" ]] && NODE="node1"
[[ -z "$PYTHON" ]] && PYTHON="/scratch/connectome/kimbo/env/neuromamba/bin/python"

# Check if override exists
OVERRIDE_VAR="OVERRIDE__${MODEL}__${DATASET}__${TASK}"
IS_OVERRIDE="${!OVERRIDE_VAR}"
[[ -n "$IS_OVERRIDE" ]] && SOURCE="override" || SOURCE="auto"

# Output
if [[ -n "$FIELD" ]]; then
    # Return specific field
    case "$FIELD" in
        BATCH_SIZE) echo "$BATCH_SIZE" ;;
        TIME_LIMIT) echo "$TIME_LIMIT" ;;
        MEM_LIMIT) echo "$MEM_LIMIT" ;;
        GPU) echo "$GPU" ;;
        NODE) echo "$NODE" ;;
        PYTHON) echo "$PYTHON" ;;
        SOURCE) echo "$SOURCE" ;;
        *) echo "Unknown field: $FIELD" >&2; exit 1 ;;
    esac
else
    # Return all as shell variables
    echo "BATCH_SIZE=\"$BATCH_SIZE\""
    echo "TIME_LIMIT=\"$TIME_LIMIT\""
    echo "MEM_LIMIT=\"$MEM_LIMIT\""
    echo "GPU=\"$GPU\""
    echo "NODE=\"$NODE\""
    echo "PYTHON=\"$PYTHON\""
    echo "SETTINGS_SOURCE=\"$SOURCE\""
fi
