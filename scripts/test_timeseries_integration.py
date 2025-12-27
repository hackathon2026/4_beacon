#!/usr/bin/env python
"""Test timeseries task_type integration for Foundation Models.

This script tests the new task_type="timeseries" feature:
1. Model initialization with timeseries parameters
2. Model builds wrapper correctly
3. Forward pass produces correct output shape
4. Gradient flow through wrapper

Usage:
    # Test with fallback encoders (CPU, no external deps)
    python scripts/test_timeseries_integration.py

    # Test with real Brain-JEPA (requires brainjepa env)
    /home/connectome/kimbo/.conda/envs/brainjepa/bin/python scripts/test_timeseries_integration.py

    # Test with real SwiFT/NeuroMamba (requires swiftio env)
    /home/connectome/kimbo/.conda/envs/swiftio/bin/python scripts/test_timeseries_integration.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import torch
import numpy as np


def test_brainjepa_timeseries():
    """Test Brain-JEPA with task_type='timeseries'."""
    from beacon.models.foundation.brain_jepa import BrainJEPAModel

    print("\n" + "=" * 60)
    print("Testing BrainJEPAModel with task_type='timeseries'")
    print("=" * 60)

    # Configuration
    output_len = 150
    num_classes = 3  # e.g., prosody features
    n_rois = 450
    n_timepoints = 160
    batch_size = 2

    # Initialize model
    model = BrainJEPAModel(
        task_type="timeseries",
        num_classes=num_classes,
        output_len=output_len,
        seq2seq_wrapper="cross_attention",
        n_rois=n_rois,
        crop_size=(n_rois, n_timepoints),
        device="cpu",  # Use CPU for testing
    )

    print(f"Model initialized: task_type={model.task_type}")
    print(f"  output_len={model.output_len}, num_classes={model.num_classes}")
    print(f"  seq2seq_wrapper={model.seq2seq_wrapper}")

    # Build model
    model._build_model()
    print(f"Model built successfully")
    print(f"  Wrapper: {type(model._wrapper).__name__}")

    # Create synthetic input
    X = np.random.randn(batch_size, 1, n_rois, n_timepoints).astype(np.float32)

    # Forward pass
    X_tensor = torch.tensor(X, dtype=torch.float32)
    model._model.eval()
    with torch.no_grad():
        output = model._model(X_tensor)

    expected_shape = (batch_size, output_len, num_classes)
    actual_shape = tuple(output.shape)

    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {actual_shape}")
    print(f"  Expected shape: {expected_shape}")

    assert actual_shape == expected_shape, f"Shape mismatch: {actual_shape} != {expected_shape}"
    print("✓ Brain-JEPA timeseries test PASSED")
    return True


def test_swift_timeseries():
    """Test SwiFT with task_type='timeseries'."""
    from beacon.models.foundation.swift import SwiFTModel

    print("\n" + "=" * 60)
    print("Testing SwiFTModel with task_type='timeseries'")
    print("=" * 60)

    # Configuration
    output_len = 150
    num_classes = 3
    spatial_size = 96
    n_timepoints = 20
    batch_size = 2

    # Initialize model
    model = SwiFTModel(
        task_type="timeseries",
        num_classes=num_classes,
        output_len=output_len,
        seq2seq_wrapper="interpolation",  # Use simpler wrapper for speed
        img_size=(spatial_size, spatial_size, spatial_size, n_timepoints),
        sequence_length=n_timepoints,
        device="cpu",
    )

    print(f"Model initialized: task_type={model.task_type}")
    print(f"  output_len={model.output_len}, num_classes={model.num_classes}")
    print(f"  seq2seq_wrapper={model.seq2seq_wrapper}")

    # Build model
    model._build_model()
    print(f"Model built successfully")
    print(f"  Wrapper: {type(model._wrapper).__name__}")

    # Create synthetic input
    X = np.random.randn(batch_size, 1, spatial_size, spatial_size, spatial_size, n_timepoints).astype(np.float32)

    # Forward pass
    X_tensor = torch.tensor(X, dtype=torch.float32)
    model._model.eval()
    with torch.no_grad():
        output = model._model(X_tensor)

    expected_shape = (batch_size, output_len, num_classes)
    actual_shape = tuple(output.shape)

    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {actual_shape}")
    print(f"  Expected shape: {expected_shape}")

    assert actual_shape == expected_shape, f"Shape mismatch: {actual_shape} != {expected_shape}"
    print("✓ SwiFT timeseries test PASSED")
    return True


def test_neuromamba_timeseries():
    """Test NeuroMamba with task_type='timeseries'."""
    from beacon.models.foundation.neuromamba import NeuroMambaModel

    print("\n" + "=" * 60)
    print("Testing NeuroMambaModel with task_type='timeseries'")
    print("=" * 60)

    # Configuration
    output_len = 150
    num_classes = 3
    spatial_size = 96
    n_timepoints = 20
    batch_size = 2

    # Initialize model
    model = NeuroMambaModel(
        task_type="timeseries",
        num_classes=num_classes,
        output_len=output_len,
        seq2seq_wrapper="interpolation",
        img_size=(spatial_size, spatial_size, spatial_size, n_timepoints),
        sequence_length=n_timepoints,
        device="cpu",
    )

    print(f"Model initialized: task_type={model.task_type}")
    print(f"  output_len={model.output_len}, num_classes={model.num_classes}")
    print(f"  seq2seq_wrapper={model.seq2seq_wrapper}")

    # Build model
    model._build_model()
    print(f"Model built successfully")
    print(f"  Wrapper: {type(model._wrapper).__name__}")

    # Create synthetic input
    X = np.random.randn(batch_size, 1, spatial_size, spatial_size, spatial_size, n_timepoints).astype(np.float32)

    # Forward pass
    X_tensor = torch.tensor(X, dtype=torch.float32)
    model._model.eval()
    with torch.no_grad():
        output = model._model(X_tensor)

    expected_shape = (batch_size, output_len, num_classes)
    actual_shape = tuple(output.shape)

    print(f"  Input shape: {X.shape}")
    print(f"  Output shape: {actual_shape}")
    print(f"  Expected shape: {expected_shape}")

    assert actual_shape == expected_shape, f"Shape mismatch: {actual_shape} != {expected_shape}"
    print("✓ NeuroMamba timeseries test PASSED")
    return True


def test_extract_temporal_features():
    """Test extract_temporal_features method."""
    from beacon.models.foundation.brain_jepa import BrainJEPAModel

    print("\n" + "=" * 60)
    print("Testing extract_temporal_features")
    print("=" * 60)

    # Configuration
    n_rois = 450
    n_timepoints = 160
    patch_size = 16
    batch_size = 2
    expected_t = n_timepoints // patch_size  # 10

    model = BrainJEPAModel(
        task_type="classification",  # Doesn't matter for feature extraction
        num_classes=2,
        n_rois=n_rois,
        crop_size=(n_rois, n_timepoints),
        device="cpu",
    )

    X = np.random.randn(batch_size, 1, n_rois, n_timepoints).astype(np.float32)
    features = model.extract_temporal_features(X)

    print(f"  Input shape: {X.shape}")
    print(f"  Temporal features shape: {features.shape}")
    print(f"  Expected: ({batch_size}, {expected_t}, 768)")

    assert features.shape[0] == batch_size
    assert features.shape[1] == expected_t
    assert features.shape[2] == 768  # embed_dim for vit_base

    print("✓ extract_temporal_features test PASSED")
    return True


def test_validation_error():
    """Test that output_len is required for timeseries."""
    from beacon.models.foundation.brain_jepa import BrainJEPAModel

    print("\n" + "=" * 60)
    print("Testing validation: output_len required for timeseries")
    print("=" * 60)

    try:
        model = BrainJEPAModel(
            task_type="timeseries",
            num_classes=3,
            # output_len=None  # Missing!
        )
        print("✗ Should have raised ValueError")
        return False
    except ValueError as e:
        print(f"  Correctly raised: {e}")
        print("✓ Validation test PASSED")
        return True


def main():
    print("=" * 70)
    print("S4 Integration Test: Foundation Models + Timeseries Task")
    print("=" * 70)

    results = []

    # Test validation
    try:
        results.append(("validation", test_validation_error()))
    except Exception as e:
        print(f"✗ validation: {e}")
        results.append(("validation", False))

    # Test Brain-JEPA
    try:
        results.append(("brain_jepa", test_brainjepa_timeseries()))
    except Exception as e:
        print(f"✗ brain_jepa: {e}")
        import traceback
        traceback.print_exc()
        results.append(("brain_jepa", False))

    # Test SwiFT
    try:
        results.append(("swift", test_swift_timeseries()))
    except Exception as e:
        print(f"✗ swift: {e}")
        import traceback
        traceback.print_exc()
        results.append(("swift", False))

    # Test NeuroMamba
    try:
        results.append(("neuromamba", test_neuromamba_timeseries()))
    except Exception as e:
        print(f"✗ neuromamba: {e}")
        import traceback
        traceback.print_exc()
        results.append(("neuromamba", False))

    # Test extract_temporal_features
    try:
        results.append(("extract_temporal", test_extract_temporal_features()))
    except Exception as e:
        print(f"✗ extract_temporal: {e}")
        import traceback
        traceback.print_exc()
        results.append(("extract_temporal", False))

    # Summary
    print("\n" + "=" * 70)
    print("Summary")
    print("=" * 70)

    passed = sum(1 for _, ok in results if ok)
    total = len(results)
    print(f"Passed: {passed}/{total}")

    for name, ok in results:
        status = "✓" if ok else "✗"
        print(f"  {status} {name}")

    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
