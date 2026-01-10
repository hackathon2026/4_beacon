#!/bin/bash
#SBATCH --job-name=ts_f0
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/ts_f0_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/ts_f0_%j.err
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

echo "Timeseries F0 Prediction with CrossAttentionDecoder"
echo "Preprocessing: FIR delays (2, 4, 6, 8s) - Standard encoding model method"
echo ""
echo "References:"
echo "  - VEM Tutorial (MIT Press, 2025)"
echo "  - Scientific Data (2023)"
echo ""

/scratch/connectome/kimbo/env/neuromamba/bin/python -u scripts/test_timeseries_f0.py \
    --method fir \
    --fir-delays "1,2,3,4" \
    --epochs 30 \
    --batch-size 1 \
    --lr 1e-4 \
    --decoder-layers 2 \
    --decoder-heads 8 \
    --output-len 150 \
    --max-trs 300 \
    --freeze-encoder
