"""ROI extraction preprocessor for Brain-JEPA compatibility.

Converts 4D voxel fMRI data to ROI timeseries using Schaefer + Tian parcellation.
Includes caching support to avoid repeated extraction.
"""

from pathlib import Path
from typing import Optional, Sequence, Tuple, Union

import numpy as np

from beacon.preprocessing.base import BasePreprocessor

# Try importing torch for caching
try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

# Try importing nilearn - optional dependency
try:
    from nilearn import datasets, image
    from nilearn.maskers import NiftiLabelsMasker
    import nibabel as nib
    NILEARN_AVAILABLE = True
except ImportError:
    NILEARN_AVAILABLE = False


class ROIExtractor(BasePreprocessor):
    """Extract ROI timeseries from voxel-level fMRI data.

    Designed for Brain-JEPA compatibility which expects:
    - Input: (1, 450, T) where 450 = Schaefer400 + Tian50
    - Robust scaling (median/IQR normalization)

    Brain-JEPA uses:
    - Schaefer 17 networks, 400 ROIs (cortical)
    - Tian Subcortex S3, 50 ROIs (subcortical)

    Example:
        >>> extractor = ROIExtractor()
        >>> roi_ts = extractor.transform(fmri_4d, affine=affine)
        >>> print(roi_ts.shape)  # (1, 450, T)
    """

    # Atlas files for Tian subcortical (not in nilearn, need manual download)
    # MNI152 2009cAsym space (compatible with fMRIPrep outputs)
    TIAN_URL = "https://github.com/yetianmed/subcortex/raw/master/Group-Parcellation/3T/Subcortex-Only/Tian_Subcortex_S3_3T_2009cAsym.nii.gz"
    TIAN_FILENAME = "Tian_Subcortex_S3_3T_2009cAsym.nii.gz"

    def __init__(
        self,
        n_cortical_rois: int = 400,
        n_subcortical_rois: int = 50,
        normalize: bool = True,
        normalization_method: str = "robust",  # "robust" (median/IQR) or "zscore"
        atlas_cache_dir: Optional[str] = None,
        roi_cache_dir: Optional[str] = None,  # Cache for extracted ROI .pt files
        target_n_rois: Optional[int] = None,  # Pad to this many ROIs if specified
        target_time_len: Optional[int] = None,  # Pad/truncate to this time length
    ):
        """Initialize ROI extractor.

        Args:
            n_cortical_rois: Number of cortical ROIs (Schaefer atlas). Default 400.
            n_subcortical_rois: Number of subcortical ROIs (Tian atlas). Default 50.
            normalize: Whether to apply normalization. Default True.
            normalization_method: "robust" for median/IQR (Brain-JEPA default) or "zscore".
            atlas_cache_dir: Directory to cache atlas files. Default ~/.beacon/atlases.
            roi_cache_dir: Directory to cache extracted ROI .pt files. If set, enables caching.
            target_n_rois: Pad output to exactly this many ROIs (for Brain-JEPA: 450).
            target_time_len: Pad/truncate time dimension to this length (for Brain-JEPA: 160).
        """
        super().__init__(
            n_cortical_rois=n_cortical_rois,
            n_subcortical_rois=n_subcortical_rois,
            normalize=normalize,
            normalization_method=normalization_method,
        )

        if not NILEARN_AVAILABLE:
            raise ImportError(
                "nilearn is required for ROIExtractor. "
                "Install with: pip install nilearn nibabel"
            )

        self.n_cortical_rois = n_cortical_rois
        self.n_subcortical_rois = n_subcortical_rois
        self.n_rois = n_cortical_rois + n_subcortical_rois  # 450 total
        self.normalize = normalize
        self.normalization_method = normalization_method
        self.target_n_rois = target_n_rois if target_n_rois is not None else self.n_rois
        self.target_time_len = target_time_len

        # Cache directory for atlases
        if atlas_cache_dir is None:
            atlas_cache_dir = Path.home() / ".beacon" / "atlases"
        self.atlas_cache_dir = Path(atlas_cache_dir)
        self.atlas_cache_dir.mkdir(parents=True, exist_ok=True)

        # Cache directory for extracted ROI .pt files
        self.roi_cache_dir = Path(roi_cache_dir) if roi_cache_dir else None
        if self.roi_cache_dir:
            self.roi_cache_dir.mkdir(parents=True, exist_ok=True)

        # Load atlases (lazy loading)
        self._cortical_masker = None
        self._subcortical_masker = None

    def _get_cortical_masker(self) -> "NiftiLabelsMasker":
        """Load Schaefer 400 atlas and create masker."""
        if self._cortical_masker is None:
            # Fetch Schaefer atlas (7 or 17 networks version)
            schaefer = datasets.fetch_atlas_schaefer_2018(
                n_rois=self.n_cortical_rois,
                yeo_networks=7,  # 7 networks version
                resolution_mm=2,
                data_dir=str(self.atlas_cache_dir),
            )
            self._cortical_masker = NiftiLabelsMasker(
                labels_img=schaefer["maps"],
                standardize=False,  # We handle normalization ourselves
            )
        return self._cortical_masker

    def _get_subcortical_masker(self) -> "NiftiLabelsMasker":
        """Load Tian subcortical atlas and create masker."""
        if self._subcortical_masker is None:
            # Tian atlas needs to be downloaded manually
            tian_path = self.atlas_cache_dir / self.TIAN_FILENAME

            if not tian_path.exists():
                # Try to download
                try:
                    import urllib.request
                    print(f"Downloading Tian subcortical atlas to {tian_path}...")
                    urllib.request.urlretrieve(self.TIAN_URL, tian_path)
                    print(f"Downloaded Tian atlas successfully")
                except Exception as e:
                    raise FileNotFoundError(
                        f"Tian subcortical atlas not found at {tian_path}. "
                        f"Please download manually from: {self.TIAN_URL}\n"
                        f"Error: {e}"
                    )

            self._subcortical_masker = NiftiLabelsMasker(
                labels_img=str(tian_path),
                standardize=False,
            )
        return self._subcortical_masker

    def _get_cache_path(self, subject_id: str) -> Path:
        """Get cache file path for a subject."""
        if self.roi_cache_dir is None:
            return None
        return self.roi_cache_dir / f"{subject_id}_roi.pt"

    def _load_from_cache(self, subject_id: str) -> Optional[np.ndarray]:
        """Load cached ROI data if available."""
        if not TORCH_AVAILABLE or self.roi_cache_dir is None:
            return None

        cache_path = self._get_cache_path(subject_id)
        if cache_path and cache_path.exists():
            try:
                data = torch.load(cache_path)
                if isinstance(data, torch.Tensor):
                    return data.numpy()
                return data
            except Exception as e:
                print(f"Warning: Failed to load cache for {subject_id}: {e}")
                return None
        return None

    def _save_to_cache(self, subject_id: str, data: np.ndarray) -> None:
        """Save ROI data to cache."""
        if not TORCH_AVAILABLE or self.roi_cache_dir is None:
            return

        cache_path = self._get_cache_path(subject_id)
        if cache_path:
            try:
                torch.save(torch.from_numpy(data), cache_path)
            except Exception as e:
                print(f"Warning: Failed to save cache for {subject_id}: {e}")

    def _robust_scale(self, data: np.ndarray) -> np.ndarray:
        """Apply robust scaling (median/IQR) per ROI.

        This is the normalization used by Brain-JEPA.

        Args:
            data: ROI timeseries (n_rois, T)

        Returns:
            Normalized data (n_rois, T)
        """
        median = np.median(data, axis=1, keepdims=True)
        q75, q25 = np.percentile(data, [75, 25], axis=1)
        iqr = (q75 - q25).reshape(-1, 1)

        # Avoid division by zero
        iqr = np.where(iqr == 0, 1.0, iqr)

        return (data - median) / iqr

    def _zscore(self, data: np.ndarray) -> np.ndarray:
        """Apply z-score normalization per ROI.

        Args:
            data: ROI timeseries (n_rois, T)

        Returns:
            Normalized data (n_rois, T)
        """
        mean = np.mean(data, axis=1, keepdims=True)
        std = np.std(data, axis=1, keepdims=True)

        # Avoid division by zero
        std = np.where(std == 0, 1.0, std)

        return (data - mean) / std

    def transform(
        self,
        data: np.ndarray,
        affine: Optional[np.ndarray] = None,
        subject_id: Optional[str] = None,
        **kwargs,
    ) -> np.ndarray:
        """Transform 4D voxel fMRI to ROI timeseries.

        Args:
            data: fMRI data, either:
                - np.ndarray (T, X, Y, Z) or (X, Y, Z, T) voxels
                - nibabel Nifti1Image
            affine: Affine transformation matrix (required if data is ndarray)
            subject_id: Subject identifier for caching. If provided and roi_cache_dir
                is set, will check cache first and save result to cache.
            **kwargs: Additional arguments (unused)

        Returns:
            ROI timeseries (1, n_rois, T) in Brain-JEPA format
            - First 50 ROIs: Subcortical (Tian S3)
            - Last 400 ROIs: Cortical (Schaefer 400)
        """
        # Check cache first
        if subject_id:
            cached = self._load_from_cache(subject_id)
            if cached is not None:
                return cached
        # Handle nibabel image input
        if hasattr(data, 'get_fdata'):
            # It's a nibabel image
            nii_img = data
        else:
            # It's a numpy array - need affine
            if affine is None:
                raise ValueError(
                    "affine matrix is required when data is numpy array. "
                    "Pass the affine from the original NIfTI file."
                )

            # Ensure (X, Y, Z, T) format for nibabel
            if data.ndim == 4:
                if data.shape[0] < data.shape[-1]:
                    # Likely (T, X, Y, Z) - transpose to (X, Y, Z, T)
                    data = np.transpose(data, (1, 2, 3, 0))

            nii_img = nib.Nifti1Image(data.astype(np.float32), affine)

        # Get maskers (lazy loading)
        cortical_masker = self._get_cortical_masker()
        subcortical_masker = self._get_subcortical_masker()

        # Extract ROI timeseries
        # NiftiLabelsMasker.fit_transform returns (T, n_rois)
        cortical_ts = cortical_masker.fit_transform(nii_img)  # (T, 400)
        subcortical_ts = subcortical_masker.fit_transform(nii_img)  # (T, 50)

        # Concatenate: subcortical first (Brain-JEPA convention)
        # Shape: (T, n_extracted_rois)
        roi_ts = np.concatenate([subcortical_ts, cortical_ts], axis=1)
        T_orig = roi_ts.shape[0]
        n_extracted = roi_ts.shape[1]

        # Transpose to (n_rois, T)
        roi_ts = roi_ts.T  # (n_extracted, T)

        # Pad ROIs to target_n_rois if needed (fill with zeros)
        if n_extracted < self.target_n_rois:
            padding = np.zeros((self.target_n_rois - n_extracted, T_orig), dtype=roi_ts.dtype)
            roi_ts = np.concatenate([roi_ts, padding], axis=0)
        elif n_extracted > self.target_n_rois:
            roi_ts = roi_ts[:self.target_n_rois, :]

        # Apply normalization (before time padding to avoid normalizing zeros)
        if self.normalize:
            if self.normalization_method == "robust":
                roi_ts = self._robust_scale(roi_ts)
            elif self.normalization_method == "zscore":
                roi_ts = self._zscore(roi_ts)

        # Pad/truncate time dimension to target_time_len if specified
        if self.target_time_len is not None:
            T_current = roi_ts.shape[1]
            if T_current < self.target_time_len:
                # Pad with zeros (edge padding could also be used)
                time_padding = np.zeros(
                    (roi_ts.shape[0], self.target_time_len - T_current),
                    dtype=roi_ts.dtype
                )
                roi_ts = np.concatenate([roi_ts, time_padding], axis=1)
            elif T_current > self.target_time_len:
                # Truncate to target length (take first target_time_len frames)
                roi_ts = roi_ts[:, :self.target_time_len]

        # Add channel dimension for Brain-JEPA: (1, n_rois, T)
        roi_ts = roi_ts[np.newaxis, :, :]
        roi_ts = roi_ts.astype(np.float32)

        # Save to cache
        if subject_id:
            self._save_to_cache(subject_id, roi_ts)

        return roi_ts

    @property
    def name(self) -> str:
        """Return preprocessor name."""
        return f"roi_{self.n_rois}_{self.normalization_method}"

    @property
    def output_shape(self) -> Tuple[int, int]:
        """Return expected output shape (without batch/channel dims)."""
        return (self.n_rois,)  # T is variable
