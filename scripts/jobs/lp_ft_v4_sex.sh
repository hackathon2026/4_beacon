#!/bin/bash
#SBATCH --job-name=lpft_v4_sex
#SBATCH --output=/scratch/connectome/kimbo/beacon-benchmark/logs/lpft_v4_sex_%j.out
#SBATCH --error=/scratch/connectome/kimbo/beacon-benchmark/logs/lpft_v4_sex_%j.err
#SBATCH --nodelist=node1
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=02:00:00

source ~/.bashrc
cd /scratch/connectome/kimbo/beacon-benchmark

echo "LP-FT v4: LLRD (Layer-wise Learning Rate Decay)"
echo "Lower layers get lower LR to preserve pretrained knowledge"
echo ""
echo "Comparing: v2 (LR only) vs v3 (best practices) vs v4 (LLRD)"

/scratch/connectome/kimbo/env/neuromamba/bin/python -u scripts/test_lp_ft_v4.py \
    --task sex \
    --stage1-epochs 20 \
    --stage1-lr 1e-3 \
    --stage2-epochs 30 \
    --stage2-lr 1e-4 \
    --llrd-decay 0.9 \
    --head-lr-mult 10.0 \
    --weight-decay 0.01 \
    --warmup-ratio 0.1 \
    --grad-clip 1.0 \
    --batch-size 2
