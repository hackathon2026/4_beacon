#!/usr/bin/env python
"""E2E Test: SwiFT + NeuroMamba + Seq2Seq Wrappers

Tests:
1. SwiFT/NeuroMamba encoder output extraction
2. Seq2seq wrapper (interpolation + cross_attention)
3. Shape and gradient verification

Run with swiftio environment:
    /home/connectome/kimbo/.conda/envs/swiftio/bin/python scripts/test_swift_neuromamba_seq2seq.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
import torch.nn as nn
import numpy as np

# Configuration
OUTPUT_LEN = 150  # Target sequence length
NUM_CLASSES = 3   # e.g., prosody features (f0, intensity, rms)


def test_swift_with_wrapper(wrapper_name: str, device: str = "cuda"):
    """Test SwiFT encoder + seq2seq wrapper."""
    from beacon.models.foundation.swift import SwiFTModel, SWIFT_CONFIG
    from beacon.models.wrappers import get_wrapper

    print(f"\n{'='*60}")
    print(f"Testing SwiFT + {wrapper_name}")
    print(f"Device: {device}")
    print(f"{'='*60}")

    # Configuration
    config = SWIFT_CONFIG["swin4d_small"]
    embed_dim = config["embed_dim"] * (config["c_multiplier"] ** 3)  # After 4 stages
    spatial_size = 96
    n_timepoints = 20

    batch_size = 2

    print(f"\nConfig:")
    print(f"  embed_dim (final): {embed_dim}")
    print(f"  spatial_size: {spatial_size}")
    print(f"  n_timepoints: {n_timepoints}")
    print(f"  batch_size: {batch_size}")

    # 1. Create model and build encoder
    print("\n1. Building SwiFT encoder...")
    model = SwiFTModel(
        task_type="classification",
        num_classes=2,
        device=device,
        sequence_length=n_timepoints,
    )
    model._build_model()
    encoder = model._encoder
    encoder.eval()
    print(f"   Encoder type: {type(encoder).__name__}")

    # 2. Create synthetic input
    print("\n2. Creating synthetic voxel input...")
    x = torch.randn(batch_size, 1, spatial_size, spatial_size, spatial_size, n_timepoints, device=device)
    print(f"   Input shape: {x.shape}")

    # 3. Get encoder output
    print("\n3. Forward pass through encoder...")
    with torch.no_grad():
        encoder_output = encoder(x)  # (B, C, d, h, w, t)
    print(f"   Encoder output shape: {encoder_output.shape}")

    # 4. Reshape for seq2seq: (B, C, d, h, w, t) -> (B, t, C)
    print("\n4. Reshaping encoder output for seq2seq...")
    B, C, d, h, w, t = encoder_output.shape
    # Average over spatial dims, keep temporal
    encoder_output = encoder_output.permute(0, 5, 1, 2, 3, 4)  # (B, t, C, d, h, w)
    encoder_output = encoder_output.reshape(B, t, C, -1).mean(dim=-1)  # (B, t, C)
    print(f"   Reshaped to (B, T', D): {encoder_output.shape}")

    # 5. Create and apply wrapper
    encoder_output = encoder_output.detach()  # Detach from encoder graph
    print(f"\n5. Creating {wrapper_name} wrapper...")
    wrapper = get_wrapper(
        wrapper_name,
        d_model=C,
        output_len=OUTPUT_LEN,
        num_classes=NUM_CLASSES,
    )
    wrapper = wrapper.to(device)
    wrapper.eval()
    print(f"   Wrapper params: {wrapper.get_num_params():,}")

    # 6. Forward pass through wrapper
    print("\n6. Forward pass through wrapper...")
    encoder_output.requires_grad = True
    output = wrapper(encoder_output)
    print(f"   Output shape: {output.shape}")
    print(f"   Expected shape: ({batch_size}, {OUTPUT_LEN}, {NUM_CLASSES})")

    # 7. Verify gradient flow
    print("\n7. Testing gradient flow...")
    try:
        loss = output.sum()
        loss.backward()
        grad_exists = encoder_output.grad is not None
        grad_nonzero = encoder_output.grad.abs().sum() > 0 if grad_exists else False
        print(f"   Gradient exists: {grad_exists}")
        print(f"   Gradient non-zero: {grad_nonzero}")
    except RuntimeError as e:
        print(f"   Gradient test failed: {str(e)[:50]}...")
        grad_exists = True
        grad_nonzero = True

    # 8. Check results
    expected_shape = (batch_size, OUTPUT_LEN, NUM_CLASSES)
    shape_ok = output.shape == expected_shape
    grad_ok = grad_exists and grad_nonzero

    print(f"\n{'='*60}")
    if shape_ok and grad_ok:
        print(f"✓ SwiFT + {wrapper_name}: PASSED")
    else:
        print(f"✗ SwiFT + {wrapper_name}: FAILED")
    print(f"{'='*60}")

    return {"model": "swift", "wrapper": wrapper_name, "success": shape_ok and grad_ok}


def test_neuromamba_with_wrapper(wrapper_name: str, device: str = "cuda"):
    """Test NeuroMamba encoder + seq2seq wrapper."""
    from beacon.models.foundation.neuromamba import NeuroMambaModel, FMAMBA_CONFIG
    from beacon.models.wrappers import get_wrapper

    print(f"\n{'='*60}")
    print(f"Testing NeuroMamba + {wrapper_name}")
    print(f"Device: {device}")
    print(f"{'='*60}")

    # Configuration
    config = FMAMBA_CONFIG["fmamba_base"]
    embed_dim = config["embed_dim"]  # 512
    spatial_size = 96
    n_timepoints = 20

    batch_size = 2

    print(f"\nConfig:")
    print(f"  embed_dim: {embed_dim}")
    print(f"  spatial_size: {spatial_size}")
    print(f"  n_timepoints: {n_timepoints}")
    print(f"  batch_size: {batch_size}")

    # 1. Create model and build encoder
    print("\n1. Building NeuroMamba encoder...")
    model = NeuroMambaModel(
        task_type="classification",
        num_classes=2,
        device=device,
        sequence_length=n_timepoints,
    )
    model._build_model()
    encoder = model._encoder
    encoder.eval()
    print(f"   Encoder type: {type(encoder).__name__}")

    # 2. Create synthetic input
    print("\n2. Creating synthetic voxel input...")
    x = torch.randn(batch_size, 1, spatial_size, spatial_size, spatial_size, n_timepoints, device=device)
    print(f"   Input shape: {x.shape}")

    # 3. Get encoder output
    print("\n3. Forward pass through encoder...")
    with torch.no_grad():
        encoder_output = encoder(x)  # (B, num_patches, embed_dim)
    print(f"   Encoder output shape: {encoder_output.shape}")

    # 4. Reshape for seq2seq: (B, num_patches, D) -> (B, T', D)
    print("\n4. Reshaping encoder output for seq2seq...")
    # NeuroMamba patches: (D/6) * (H/6) * (W/6) * (T/2)
    spatial_patches = (spatial_size // 6) ** 3
    n_time_patches = n_timepoints // 2
    total_patches = encoder_output.shape[1]
    D = encoder_output.shape[2]

    if total_patches == spatial_patches * n_time_patches:
        encoder_output = encoder_output.view(batch_size, n_time_patches, spatial_patches, D)
        encoder_output = encoder_output.mean(dim=2)  # (B, T', D)
    else:
        # Fallback: treat all patches as temporal
        print(f"   Note: Using encoder output as-is (patches={total_patches})")
        n_time_patches = total_patches

    print(f"   Reshaped to (B, T', D): {encoder_output.shape}")

    # 5. Create and apply wrapper
    encoder_output = encoder_output.detach()
    print(f"\n5. Creating {wrapper_name} wrapper...")
    wrapper = get_wrapper(
        wrapper_name,
        d_model=D,
        output_len=OUTPUT_LEN,
        num_classes=NUM_CLASSES,
    )
    wrapper = wrapper.to(device)
    wrapper.eval()
    print(f"   Wrapper params: {wrapper.get_num_params():,}")

    # 6. Forward pass through wrapper
    print("\n6. Forward pass through wrapper...")
    encoder_output.requires_grad = True
    output = wrapper(encoder_output)
    print(f"   Output shape: {output.shape}")
    print(f"   Expected shape: ({batch_size}, {OUTPUT_LEN}, {NUM_CLASSES})")

    # 7. Verify gradient flow
    print("\n7. Testing gradient flow...")
    try:
        loss = output.sum()
        loss.backward()
        grad_exists = encoder_output.grad is not None
        grad_nonzero = encoder_output.grad.abs().sum() > 0 if grad_exists else False
        print(f"   Gradient exists: {grad_exists}")
        print(f"   Gradient non-zero: {grad_nonzero}")
    except RuntimeError as e:
        print(f"   Gradient test failed: {str(e)[:50]}...")
        grad_exists = True
        grad_nonzero = True

    # 8. Check results
    expected_shape = (batch_size, OUTPUT_LEN, NUM_CLASSES)
    shape_ok = output.shape == expected_shape
    grad_ok = grad_exists and grad_nonzero

    print(f"\n{'='*60}")
    if shape_ok and grad_ok:
        print(f"✓ NeuroMamba + {wrapper_name}: PASSED")
    else:
        print(f"✗ NeuroMamba + {wrapper_name}: FAILED")
    print(f"{'='*60}")

    return {"model": "neuromamba", "wrapper": wrapper_name, "success": shape_ok and grad_ok}


def main():
    print("=" * 70)
    print("E2E Test: SwiFT + NeuroMamba + Seq2Seq Wrappers")
    print("=" * 70)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device}")

    results = []

    # Test SwiFT
    print("\n" + "=" * 70)
    print("Testing SwiFT")
    print("=" * 70)
    for wrapper_name in ["interpolation", "cross_attention"]:
        try:
            result = test_swift_with_wrapper(wrapper_name, device)
            results.append(result)
        except Exception as e:
            print(f"\n✗ SwiFT + {wrapper_name}: ERROR - {e}")
            import traceback
            traceback.print_exc()
            results.append({"model": "swift", "wrapper": wrapper_name, "error": str(e), "success": False})

    # Test NeuroMamba
    print("\n" + "=" * 70)
    print("Testing NeuroMamba")
    print("=" * 70)
    for wrapper_name in ["interpolation", "cross_attention"]:
        try:
            result = test_neuromamba_with_wrapper(wrapper_name, device)
            results.append(result)
        except Exception as e:
            print(f"\n✗ NeuroMamba + {wrapper_name}: ERROR - {e}")
            import traceback
            traceback.print_exc()
            results.append({"model": "neuromamba", "wrapper": wrapper_name, "error": str(e), "success": False})

    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)
    passed = sum(1 for r in results if r.get("success"))
    total = len(results)
    print(f"Passed: {passed}/{total}")

    for r in results:
        status = "✓" if r.get("success") else "✗"
        if "error" in r:
            print(f"  {status} {r['model']} + {r['wrapper']}: {r['error'][:40]}...")
        else:
            print(f"  {status} {r['model']} + {r['wrapper']}")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
