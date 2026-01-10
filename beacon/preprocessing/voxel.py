"""Voxel preprocessing for SwiFT/NeuroMamba compatibility.

Converts 4D voxel fMRI data to the format expected by SwiFT:
- Output: (1, D, H, W, T) where D, H, W = 96, 96, 96
- Uses center-padding (not resampling) to preserve resolution
- Supports .pt caching for fast subsequent runs
- SwiFT-compatible normalization with brain mask
"""

import hashlib
from pathlib import Path
from typing import Optional, Tuple, Union

import numpy as np

from beacon.preprocessing.base import BasePreprocessor

# Try importing dependencies
try:
    from nilearn import image
    import nibabel as nib
    NILEARN_AVAILABLE = True
except ImportError:
    NILEARN_AVAILABLE = False

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


class VoxelResampler(BasePreprocessor):
    """Preprocess voxel-level fMRI data for SwiFT/NeuroMamba.

    Uses SwiFT-style preprocessing:
    - Center-padding to 96x96x96 (preserves original resolution)
    - Only resamples if voxel size != 2mm or brain > 96 in any dimension
    - Global z-norm on brain voxels only
    - Caches results as .pt files for fast repeat runs

    Input: 4D fMRI in MNI space (from fMRIPrep)
    Output: (1, 96, 96, 96, T) tensor

    Example:
        >>> resampler = VoxelResampler(cache_dir="/path/to/cache")
        >>> voxel_4d = resampler.transform(fmri_4d, affine=affine, subject_id="sub-01")
        >>> print(voxel_4d.shape)  # (1, 96, 96, 96, T)
    """

    DEFAULT_TARGET_SHAPE = (96, 96, 96)

    def __init__(
        self,
        target_shape: Tuple[int, int, int] = DEFAULT_TARGET_SHAPE,
        target_affine: Optional[np.ndarray] = None,
        normalize: bool = True,
        normalization_method: str = "swift_znorm",
        background_mode: str = "minback",
        interpolation: str = "continuous",
        cache_dir: Optional[str] = None,
        target_time_len: Optional[int] = None,
        use_center_padding: bool = True,  # SwiFT style: pad instead of resample
    ):
        """Initialize Voxel Resampler.

        Args:
            target_shape: Target spatial dimensions (D, H, W). Default (96, 96, 96).
            target_affine: Target affine transformation matrix. If None, uses 2mm MNI.
            normalize: Whether to apply normalization. Default True.
            normalization_method:
                - "swift_znorm": SwiFT default - global z-norm on brain voxels only
                - "swift_minmax": normalize to [0, 1] on brain voxels
                - "voxelwise": per-voxel z-score across time
                - "global": whole-volume z-score
                - "none": no normalization
            background_mode: How to fill background after normalization
                - "minback": fill with min(z-value) of brain (SwiFT default)
                - "zeroback": fill with 0
            interpolation: Interpolation method if resampling needed.
            cache_dir: Directory to cache .pt files. If None, no caching.
            target_time_len: Truncate/pad time to this length. If None, keep original.
            use_center_padding: If True, use center-padding (SwiFT style).
                If False, use nilearn resampling.
        """
        super().__init__(
            target_shape=target_shape,
            normalize=normalize,
            normalization_method=normalization_method,
        )

        if not NILEARN_AVAILABLE:
            raise ImportError(
                "nilearn is required for VoxelResampler. "
                "Install with: pip install nilearn nibabel"
            )

        self.target_shape = target_shape
        self.normalize = normalize
        self.normalization_method = normalization_method
        self.background_mode = background_mode
        self.interpolation = interpolation
        self.target_time_len = target_time_len
        self.use_center_padding = use_center_padding

        # Cache directory for .pt files
        if cache_dir is not None:
            self.cache_dir = Path(cache_dir)
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        else:
            self.cache_dir = None

        # Default 2mm MNI affine if not provided
        if target_affine is None:
            self.target_affine = np.array([
                [-2., 0., 0., 90.],
                [0., 2., 0., -126.],
                [0., 0., 2., -72.],
                [0., 0., 0., 1.]
            ])
        else:
            self.target_affine = target_affine

    def _get_cache_path(self, subject_id: str) -> Optional[Path]:
        """Get cache file path for a subject.

        Note: Cache key does NOT include target_time_len.
        Spatial preprocessing is cached; temporal truncation is applied after loading.
        This allows reuse of same cache for different sequence lengths.
        """
        if self.cache_dir is None:
            return None
        # Include only spatial config in cache key (NOT temporal)
        config_hash = hashlib.md5(
            f"{self.target_shape}_{self.normalization_method}".encode()
        ).hexdigest()[:8]
        return self.cache_dir / f"{subject_id}_{config_hash}.pt"

    def _load_from_cache(self, subject_id: str) -> Optional[np.ndarray]:
        """Load preprocessed data from cache if available."""
        cache_path = self._get_cache_path(subject_id)
        if cache_path is not None and cache_path.exists():
            if TORCH_AVAILABLE:
                data = torch.load(cache_path)
                if isinstance(data, torch.Tensor):
                    return data.numpy()
                return data
        return None

    def _save_to_cache(self, data: np.ndarray, subject_id: str) -> None:
        """Save preprocessed data to cache."""
        cache_path = self._get_cache_path(subject_id)
        if cache_path is not None and TORCH_AVAILABLE:
            # Save as float16 to save space (SwiFT convention)
            tensor = torch.from_numpy(data).half()
            torch.save(tensor, cache_path)

    def _center_pad_to_target(self, data: np.ndarray, background_value: float = 0) -> np.ndarray:
        """Center-pad data to target shape (SwiFT style).

        Places the brain in the center of the target volume and pads with background.

        Args:
            data: fMRI data (D, H, W, T)
            background_value: Value to use for padding

        Returns:
            Padded data (target_D, target_H, target_W, T)
        """
        current_shape = data.shape[:3]
        target = self.target_shape

        # Calculate padding for each dimension (symmetric)
        pad_total = [max(0, target[i] - current_shape[i]) for i in range(3)]
        pad_before = [p // 2 for p in pad_total]
        pad_after = [pad_total[i] - pad_before[i] for i in range(3)]

        # If current > target, we need to crop (center crop)
        crop_total = [max(0, current_shape[i] - target[i]) for i in range(3)]
        crop_before = [c // 2 for c in crop_total]
        crop_after = [current_shape[i] - crop_before[i] - (target[i] if c > 0 else current_shape[i])
                      for i, c in enumerate(crop_total)]

        # Apply crop first if needed
        if any(c > 0 for c in crop_total):
            slices = tuple(
                slice(crop_before[i], current_shape[i] - crop_after[i]) if crop_total[i] > 0
                else slice(None)
                for i in range(3)
            ) + (slice(None),)
            data = data[slices]

        # Then apply padding
        if any(p > 0 for p in pad_total):
            pad_width = [
                (pad_before[0], pad_after[0]),
                (pad_before[1], pad_after[1]),
                (pad_before[2], pad_after[2]),
                (0, 0),  # No padding on time
            ]
            data = np.pad(data, pad_width, mode='constant', constant_values=background_value)

        return data

    def _get_brain_mask(self, data: np.ndarray, threshold: float = 1e-6) -> np.ndarray:
        """Get brain mask (background = near-zero voxels).

        SwiFT uses 0-thresholding, but after resampling we need a small tolerance.

        Args:
            data: fMRI data (D, H, W, T)
            threshold: Values below this are considered background.
                       For resampled data, use small positive value.

        Returns:
            Boolean mask where True = background (to be masked out)
        """
        # Background = voxels that are near-zero across all timepoints
        # Use mean across time for robustness after resampling
        if data.ndim == 4:
            # Mean across time, then check if near zero
            mean_signal = np.abs(data).mean(axis=-1)
            background = mean_signal < threshold
        else:
            background = np.abs(data) < threshold
        return background

    def _swift_znorm(self, data: np.ndarray) -> np.ndarray:
        """Apply SwiFT-style global z-normalization.

        Normalizes using only brain voxels (non-zero), then fills
        background with min z-value or 0 based on background_mode.

        This matches SwiFT preprocessing.py:
            background = data == 0
            global_mean = data[~background].mean()
            global_std = data[~background].std()
            data_temp = (data - global_mean) / global_std
            data[background] = data_temp[~background].min()  # or 0

        Args:
            data: fMRI data (D, H, W, T)

        Returns:
            Normalized data with background filled appropriately
        """
        # Get background mask (0 voxels = background)
        background = self._get_brain_mask(data)

        # Expand mask to 4D for broadcasting
        background_4d = np.broadcast_to(background[..., np.newaxis], data.shape)

        # Compute mean/std on brain voxels only
        brain_voxels = data[~background_4d]
        global_mean = brain_voxels.mean()
        global_std = brain_voxels.std()

        if global_std == 0:
            global_std = 1.0

        # Normalize
        data_norm = (data - global_mean) / global_std

        # Fill background
        if self.background_mode == "minback":
            # Use min z-value of brain (SwiFT default)
            min_val = data_norm[~background_4d].min()
            data_norm[background_4d] = min_val
        else:  # zeroback
            data_norm[background_4d] = 0.0

        return data_norm

    def _swift_minmax(self, data: np.ndarray) -> np.ndarray:
        """Apply SwiFT-style min-max normalization.

        Normalizes to [0, 1] using only brain voxels.

        Args:
            data: fMRI data (D, H, W, T)

        Returns:
            Normalized data in [0, 1] range
        """
        background = self._get_brain_mask(data)
        background_4d = np.broadcast_to(background[..., np.newaxis], data.shape)

        brain_voxels = data[~background_4d]
        min_val = brain_voxels.min()
        max_val = brain_voxels.max()

        if max_val - min_val == 0:
            return np.zeros_like(data)

        data_norm = (data - min_val) / (max_val - min_val)

        # Background is 0 for minmax (min value maps to 0)
        data_norm[background_4d] = 0.0

        return data_norm

    def _global_normalize(self, data: np.ndarray) -> np.ndarray:
        """Apply global z-score normalization (includes background).

        Note: This is NOT the SwiFT default. Use swift_znorm for SwiFT.

        Args:
            data: fMRI data (D, H, W, T)

        Returns:
            Normalized data
        """
        mean = np.mean(data)
        std = np.std(data)
        if std == 0:
            std = 1.0
        return (data - mean) / std

    def _voxelwise_normalize(self, data: np.ndarray) -> np.ndarray:
        """Apply voxel-wise z-score normalization across time.

        Note: This is NOT the SwiFT default. Use swift_znorm for SwiFT.

        Args:
            data: fMRI data (D, H, W, T)

        Returns:
            Normalized data
        """
        # Compute mean and std across time dimension (axis=-1)
        mean = np.mean(data, axis=-1, keepdims=True)
        std = np.std(data, axis=-1, keepdims=True)

        # Avoid division by zero
        std = np.where(std == 0, 1.0, std)

        return (data - mean) / std

    def _pad_to_target(self, data: np.ndarray, background_value: float = None) -> np.ndarray:
        """Pad data to target shape if needed.

        SwiFT uses background_value for padding (typically min z-value or 0).

        Args:
            data: fMRI data (D, H, W, T)
            background_value: Value to use for padding. If None, uses first voxel.

        Returns:
            Padded data matching target_shape
        """
        current_shape = data.shape[:3]
        target = self.target_shape

        # Use first voxel as background value (SwiFT convention)
        if background_value is None:
            background_value = data.flatten()[0]

        # Calculate padding for each dimension
        pad_d = max(0, target[0] - current_shape[0])
        pad_h = max(0, target[1] - current_shape[1])
        pad_w = max(0, target[2] - current_shape[2])

        # Symmetric padding (pad before and after)
        pad_d_before = pad_d // 2
        pad_d_after = pad_d - pad_d_before
        pad_h_before = pad_h // 2
        pad_h_after = pad_h - pad_h_before
        pad_w_before = pad_w // 2
        pad_w_after = pad_w - pad_w_before

        # Pad format for np.pad: ((before_0, after_0), (before_1, after_1), ...)
        # Data is (D, H, W, T), we only pad spatial dimensions
        padded = np.pad(
            data,
            ((pad_d_before, pad_d_after),
             (pad_h_before, pad_h_after),
             (pad_w_before, pad_w_after),
             (0, 0)),  # No padding on time dimension
            mode='constant',
            constant_values=background_value
        )

        # Crop to exact target shape if needed
        padded = padded[:target[0], :target[1], :target[2], :]

        return padded

    def transform(
        self,
        data: np.ndarray,
        affine: Optional[np.ndarray] = None,
        subject_id: Optional[str] = None,
        **kwargs,
    ) -> np.ndarray:
        """Transform 4D voxel fMRI to SwiFT-compatible format.

        Uses SwiFT-style preprocessing:
        1. Center-pad to 96x96x96 (preserves resolution)
        2. Apply brain-masked z-normalization
        3. Cache results for fast repeat runs

        Args:
            data: fMRI data, either:
                - np.ndarray (T, X, Y, Z) or (X, Y, Z, T) voxels
                - nibabel Nifti1Image
            affine: Affine transformation matrix (required if data is ndarray)
            subject_id: Subject identifier for caching. If None, no caching.
            **kwargs: Additional arguments (unused)

        Returns:
            Preprocessed voxel data (1, D, H, W, T) in SwiFT format
        """
        # Check cache first (contains full sequence, temporal truncation applied after)
        if subject_id is not None:
            cached = self._load_from_cache(subject_id)
            if cached is not None:
                # Apply temporal truncation after loading from cache
                if self.target_time_len is not None:
                    T = cached.shape[-1]
                    if T > self.target_time_len:
                        cached = cached[..., :self.target_time_len]
                    elif T < self.target_time_len:
                        pad_t = self.target_time_len - T
                        pad_width = [(0, 0)] * 4 + [(0, pad_t)]
                        cached = np.pad(cached, pad_width, mode='constant')
                return cached

        # Handle nibabel image input
        if hasattr(data, 'get_fdata'):
            nii_img = data
            raw_data = data.get_fdata()
            if affine is None:
                affine = data.affine
        else:
            # It's a numpy array - need affine
            if affine is None:
                raise ValueError(
                    "affine matrix is required when data is numpy array. "
                    "Pass the affine from the original NIfTI file."
                )
            raw_data = data
            # NIfTI standard: nibabel returns data in (X, Y, Z, T) format.
            # We trust this ordering and don't apply heuristic transposes.
            # Note: Removed faulty heuristic that transposed when shape[0] < shape[-1]
            # This caused bugs with data like (73, 90, 74, 282) where X < T.
            nii_img = nib.Nifti1Image(raw_data.astype(np.float32), affine)

        # Check if we can use center-padding (same voxel size, fits in target)
        voxel_size = np.abs(np.diag(affine[:3, :3]))
        is_2mm = np.allclose(voxel_size, 2.0, atol=0.1)

        if self.use_center_padding and is_2mm:
            # SwiFT style: center-pad without resampling
            processed_data = raw_data.copy()

            # Handle 3D input
            if processed_data.ndim == 3:
                processed_data = processed_data[..., np.newaxis]

            # Apply normalization BEFORE padding (to compute stats on brain only)
            if self.normalize:
                if self.normalization_method == "swift_znorm":
                    processed_data = self._swift_znorm(processed_data)
                elif self.normalization_method == "swift_minmax":
                    processed_data = self._swift_minmax(processed_data)
                elif self.normalization_method == "voxelwise":
                    processed_data = self._voxelwise_normalize(processed_data)
                elif self.normalization_method == "global":
                    processed_data = self._global_normalize(processed_data)

            # Determine background value for padding
            if self.background_mode == "minback":
                background_val = processed_data.min()
            else:
                background_val = 0.0

            # Center-pad to target shape
            processed_data = self._center_pad_to_target(processed_data, background_val)
        else:
            # Fallback: use nilearn resampling (for non-2mm data)
            resampled_img = image.resample_img(
                nii_img,
                target_affine=self.target_affine,
                target_shape=self.target_shape,
                interpolation=self.interpolation,
            )
            processed_data = resampled_img.get_fdata()

            if processed_data.ndim == 3:
                processed_data = processed_data[..., np.newaxis]

            if processed_data.shape[:3] != self.target_shape:
                processed_data = self._pad_to_target(processed_data)

            # Apply normalization after resampling
            if self.normalize:
                if self.normalization_method == "swift_znorm":
                    processed_data = self._swift_znorm(processed_data)
                elif self.normalization_method == "swift_minmax":
                    processed_data = self._swift_minmax(processed_data)
                elif self.normalization_method == "voxelwise":
                    processed_data = self._voxelwise_normalize(processed_data)
                elif self.normalization_method == "global":
                    processed_data = self._global_normalize(processed_data)

        # Add channel dimension for SwiFT: (1, D, H, W, T)
        processed_data = processed_data[np.newaxis, :, :, :, :]
        result = processed_data.astype(np.float32)

        # Save to cache (full sequence, NO temporal truncation)
        if subject_id is not None:
            self._save_to_cache(result, subject_id)

        # Apply temporal truncation AFTER caching (so cache has full sequence)
        if self.target_time_len is not None:
            T = result.shape[-1]
            if T > self.target_time_len:
                result = result[..., :self.target_time_len]
            elif T < self.target_time_len:
                pad_t = self.target_time_len - T
                pad_width = [(0, 0)] * 4 + [(0, pad_t)]
                result = np.pad(result, pad_width, mode='constant')

        return result

    @property
    def name(self) -> str:
        """Return preprocessor name."""
        return f"voxel_{self.target_shape[0]}_{self.normalization_method}"

    @property
    def output_shape(self) -> Tuple[int, int, int]:
        """Return expected output spatial shape."""
        return self.target_shape
