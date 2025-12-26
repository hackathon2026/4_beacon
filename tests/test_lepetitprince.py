"""Tests for Le Petit Prince dataset loader."""

import pytest
from pathlib import Path

# Skip all tests if data not available
DATA_DIR = Path("/storage/connectome/kimbo/ds003643")
pytestmark = pytest.mark.skipif(
    not DATA_DIR.exists(),
    reason="Le Petit Prince dataset not available"
)


class TestLePetitPrinceDataset:
    """Test suite for LePetitPrinceDataset."""

    def test_import(self):
        """Test that dataset can be imported."""
        from beacon.datasets import LePetitPrinceDataset
        assert LePetitPrinceDataset is not None

    def test_init(self):
        """Test dataset initialization."""
        from beacon.datasets import LePetitPrinceDataset

        dataset = LePetitPrinceDataset(DATA_DIR)
        assert len(dataset) > 0
        assert dataset.modality == 'fmri'
        assert dataset.paradigm == 'naturalistic'
        assert dataset.tr == 2.0

    def test_len(self):
        """Test dataset length."""
        from beacon.datasets import LePetitPrinceDataset

        dataset = LePetitPrinceDataset(DATA_DIR)
        # Should have ~112 subjects total
        assert len(dataset) > 100

    def test_get_subjects(self):
        """Test get_subjects method."""
        from beacon.datasets import LePetitPrinceDataset

        dataset = LePetitPrinceDataset(DATA_DIR)
        subjects = dataset.get_subjects()

        assert isinstance(subjects, list)
        assert len(subjects) == len(dataset)
        assert all(s.startswith('sub-') for s in subjects)

    def test_language_filter(self):
        """Test filtering by language."""
        from beacon.datasets import LePetitPrinceDataset

        # Chinese only
        dataset_cn = LePetitPrinceDataset(DATA_DIR, language='CN')
        assert all('CN' in s for s in dataset_cn.get_subjects())

        # English only
        dataset_en = LePetitPrinceDataset(DATA_DIR, language='EN')
        assert all('EN' in s for s in dataset_en.get_subjects())

    def test_getitem_metadata(self):
        """Test that __getitem__ returns correct metadata."""
        from beacon.datasets import LePetitPrinceDataset

        dataset = LePetitPrinceDataset(DATA_DIR)
        fmri, meta = dataset[0]

        # Check metadata fields
        assert 'subject_id' in meta
        assert 'age' in meta
        assert 'sex' in meta
        assert meta['sex'] in ['M', 'F', None]

    def test_getitem_fmri_shape(self):
        """Test that fMRI data has correct shape."""
        from beacon.datasets import LePetitPrinceDataset

        dataset = LePetitPrinceDataset(DATA_DIR, run='first')
        fmri, meta = dataset[0]

        # Shape should be (T, X, Y, Z)
        assert len(fmri.shape) == 4
        assert fmri.shape[0] > 0  # T > 0
        assert fmri.shape[1:] == (73, 90, 74)  # X, Y, Z

    def test_language_counts(self):
        """Test language count method."""
        from beacon.datasets import LePetitPrinceDataset

        dataset = LePetitPrinceDataset(DATA_DIR)
        counts = dataset.get_language_counts()

        assert 'CN' in counts
        assert 'EN' in counts
        assert 'FR' in counts
        assert sum(counts.values()) == len(dataset)

    def test_registry(self):
        """Test that dataset is registered."""
        from beacon.core.registry import Registry

        # Import to trigger registration
        from beacon.datasets import LePetitPrinceDataset

        assert 'lepetitprince' in Registry.list_datasets()
        assert Registry.get_dataset('lepetitprince') == LePetitPrinceDataset
