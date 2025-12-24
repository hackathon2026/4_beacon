"""Test basic imports work."""

import pytest


def test_beacon_import():
    """Test that beacon package can be imported."""
    import beacon

    assert hasattr(beacon, "__version__")
    assert beacon.__version__ == "0.1.0"


def test_core_imports():
    """Test core module imports."""
    from beacon.core import Config, Registry

    assert Config is not None
    assert Registry is not None


def test_datasets_imports():
    """Test datasets module imports."""
    from beacon.datasets import BaseDataset

    assert BaseDataset is not None


def test_tasks_imports():
    """Test tasks module imports."""
    from beacon.tasks import BaseTask

    assert BaseTask is not None


def test_models_imports():
    """Test models module imports."""
    from beacon.models import BaseModel

    assert BaseModel is not None


def test_evaluation_imports():
    """Test evaluation module imports."""
    from beacon.evaluation import (
        EvalResult,
        accuracy,
        correlation,
        mse,
        non_zero_mse,
        peak_f1,
    )

    assert EvalResult is not None
    assert accuracy is not None
