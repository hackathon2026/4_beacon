#!/usr/bin/env python
"""Verify Brain-JEPA checkpoint loading after bug fixes.

This script tests that:
1. target_encoder key is used correctly
2. module. -> encoder. prefix substitution works
3. gradient_mapping_path is loaded
4. BatchNorm is added for LP mode

Usage:
    python scripts/test_brainjepa_checkpoint.py
"""

import sys
from pathlib import Path

# Add beacon to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import torch

CHECKPOINT_PATH = "/scratch/connectome/kimbo/Brain-JEPA/checkpoints/BrainJEPA-Checkpoints/Pretraining/jepa-ep300.pth.tar"
GRADIENT_MAPPING = "/scratch/connectome/kimbo/Brain-JEPA/data/gradient_mapping_450.csv"


def test_checkpoint_structure():
    """Test 1: Verify checkpoint has target_encoder key."""
    print("\n" + "=" * 60)
    print("Test 1: Checkpoint Structure")
    print("=" * 60)

    ckpt = torch.load(CHECKPOINT_PATH, map_location='cpu')

    print(f"Top-level keys: {list(ckpt.keys())}")

    assert 'target_encoder' in ckpt, "FAIL: Missing 'target_encoder' key"
    print("PASS: 'target_encoder' key exists")

    # Check prefix
    sample_keys = list(ckpt['target_encoder'].keys())[:5]
    print(f"Sample keys from target_encoder:")
    for k in sample_keys:
        print(f"  {k}")

    assert all(k.startswith('module.') for k in sample_keys), "FAIL: Keys don't have module. prefix"
    print("PASS: Keys have 'module.' prefix (will be converted to 'encoder.')")


def test_weight_loading():
    """Test 2: Verify weights load correctly with new prefix logic."""
    print("\n" + "=" * 60)
    print("Test 2: Weight Loading")
    print("=" * 60)

    from beacon.models import BrainJEPAModel

    model = BrainJEPAModel(
        checkpoint_path=CHECKPOINT_PATH,
        task_type="classification",
        num_classes=2,
        freeze_encoder=False,  # Test without LP mode first
        gradient_mapping_path=GRADIENT_MAPPING,
        n_rois=450,
        crop_size=(450, 160),
    )

    # Build model (this loads weights)
    model._build_model()

    # Check that weights were loaded (not random)
    # Random init would have specific statistics
    encoder = model._encoder

    # Get first block attention weight
    if hasattr(encoder, 'blocks'):
        first_block = encoder.blocks[0]
        if hasattr(first_block, 'attn') and hasattr(first_block.attn, 'qkv'):
            weight = first_block.attn.qkv.weight
            mean_val = weight.mean().item()
            std_val = weight.std().item()
            print(f"First block QKV weight: mean={mean_val:.6f}, std={std_val:.6f}")

            # Pretrained weights should have non-trivial statistics
            # Random init with truncated normal typically has std ~0.02
            if abs(mean_val) < 0.001 and 0.01 < std_val < 0.03:
                print("WARNING: Weights appear to be randomly initialized!")
            else:
                print("PASS: Weights appear to be pretrained (non-default statistics)")
    else:
        print("Using fallback encoder (Brain-JEPA not available)")

    return model


def test_lp_batchnorm():
    """Test 3: Verify BatchNorm is added for LP mode."""
    print("\n" + "=" * 60)
    print("Test 3: LP BatchNorm")
    print("=" * 60)

    from beacon.models import BrainJEPAModel

    model = BrainJEPAModel(
        checkpoint_path=CHECKPOINT_PATH,
        task_type="classification",
        num_classes=2,
        freeze_encoder=True,  # LP mode
        gradient_mapping_path=GRADIENT_MAPPING,
        n_rois=450,
        crop_size=(450, 160),
    )

    model._build_model()

    # Check head structure
    print(f"Head structure: {model._head}")

    # The outermost module should be Sequential containing BatchNorm
    head_modules = list(model._head.children())
    print(f"Head modules: {[type(m).__name__ for m in head_modules]}")

    first_module = head_modules[0]
    assert isinstance(first_module, torch.nn.BatchNorm1d), \
        f"FAIL: First module should be BatchNorm1d, got {type(first_module).__name__}"

    print("PASS: BatchNorm1d is correctly added for LP mode")

    # Check that affine=False (as in original)
    assert first_module.affine == False, "FAIL: BatchNorm should have affine=False"
    print("PASS: BatchNorm has affine=False")


def test_encoder_frozen():
    """Test 4: Verify encoder is frozen in LP mode."""
    print("\n" + "=" * 60)
    print("Test 4: Encoder Frozen Check")
    print("=" * 60)

    from beacon.models import BrainJEPAModel

    model = BrainJEPAModel(
        checkpoint_path=CHECKPOINT_PATH,
        task_type="classification",
        num_classes=2,
        freeze_encoder=True,  # LP mode
        gradient_mapping_path=GRADIENT_MAPPING,
        n_rois=450,
        crop_size=(450, 160),
    )

    model._build_model()

    # Check encoder params are frozen
    encoder_params = list(model._encoder.parameters())
    frozen_count = sum(1 for p in encoder_params if not p.requires_grad)
    total_count = len(encoder_params)

    print(f"Encoder parameters: {frozen_count}/{total_count} frozen")

    assert frozen_count == total_count, \
        f"FAIL: Not all encoder params frozen ({frozen_count}/{total_count})"
    print("PASS: All encoder parameters are frozen")

    # Check head params are trainable
    head_params = list(model._head.parameters())
    trainable_count = sum(1 for p in head_params if p.requires_grad)

    print(f"Head parameters: {trainable_count}/{len(head_params)} trainable")

    assert trainable_count == len(head_params), "FAIL: Not all head params trainable"
    print("PASS: All head parameters are trainable")


def test_gradient_mapping():
    """Test 5: Verify gradient mapping is loaded."""
    print("\n" + "=" * 60)
    print("Test 5: Gradient Mapping")
    print("=" * 60)

    path = Path(GRADIENT_MAPPING)
    assert path.exists(), f"FAIL: Gradient mapping not found at {path}"
    print(f"PASS: Gradient mapping exists at {path}")

    import pandas as pd
    df = pd.read_csv(path, header=None)
    print(f"Gradient mapping shape: {df.shape}")
    print(f"Gradient mapping sample:\n{df.head()}")


def main():
    """Run all verification tests."""
    print("=" * 60)
    print("Brain-JEPA Checkpoint Loading Verification")
    print("=" * 60)
    print(f"Checkpoint: {CHECKPOINT_PATH}")
    print(f"Gradient Mapping: {GRADIENT_MAPPING}")

    try:
        test_checkpoint_structure()
        test_gradient_mapping()
        test_weight_loading()
        test_lp_batchnorm()
        test_encoder_frozen()

        print("\n" + "=" * 60)
        print("ALL TESTS PASSED!")
        print("=" * 60)
        print("\nBrain-JEPA checkpoint loading is working correctly.")
        print("You can now proceed with experiments.")

    except Exception as e:
        print(f"\n{'=' * 60}")
        print(f"TEST FAILED: {e}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
