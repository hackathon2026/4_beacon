"""Voxel resampling preprocessor for SwiFT compatibility.

Converts 4D voxel fMRI data to the format expected by SwiFT:
- Input: (1, D, H, W, T) where D, H, W = 96, 96, 96
- Handles MNI space resampling and padding
- Supports SwiFT-compatible normalization with brain mask
"""

from pathlib import Path
from typing import Optional, Tuple, Union

import numpy as np

from beacon.preprocessing.base import BasePreprocessor

# Try importing nilearn - optional dependency
try:
    from nilearn import image
    import nibabel as nib
    NILEARN_AVAILABLE = True
except ImportError:
    NILEARN_AVAILABLE = False


class VoxelResampler(BasePreprocessor):
    """Resample voxel-level fMRI data to fixed resolution.

    Designed for SwiFT compatibility which expects:
    - Input: (1, 96, 96, 96, T) for 4D fMRI
    - Brain mask applied (background separated)
    - Global z-norm on brain voxels only (SwiFT default)

    SwiFT processes 4D fMRI volumes with:
    - Fixed spatial resolution (96 x 96 x 96)
    - Variable temporal length

    Example:
        >>> # SwiFT-compatible preprocessing (recommended)
        >>> resampler = VoxelResampler(normalization_method="swift_znorm")
        >>> voxel_4d = resampler.transform(fmri_4d, affine=affine)
        >>> print(voxel_4d.shape)  # (1, 96, 96, 96, T)
    """

    # Standard target shape for SwiFT
    DEFAULT_TARGET_SHAPE = (96, 96, 96)

    def __init__(
        self,
        target_shape: Tuple[int, int, int] = DEFAULT_TARGET_SHAPE,
        target_affine: Optional[np.ndarray] = None,
        normalize: bool = True,
        normalization_method: str = "swift_znorm",  # "swift_znorm", "swift_minmax", "voxelwise", "global", "none"
        background_mode: str = "minback",  # "minback" (min z-value) or "zeroback" (0)
        interpolation: str = "continuous",
    ):
        """Initialize Voxel Resampler.

        Args:
            target_shape: Target spatial dimensions (D, H, W). Default (96, 96, 96).
            target_affine: Target affine transformation matrix. If None, uses 2mm MNI.
            normalize: Whether to apply normalization. Default True.
            normalization_method:
                - "swift_znorm": SwiFT default - global z-norm on brain voxels only (recommended)
                - "swift_minmax": SwiFT minmax - normalize to [0, 1] on brain voxels
                - "voxelwise": per-voxel z-score across time
                - "global": whole-volume z-score (includes background)
                - "none": no normalization
            background_mode: How to fill background voxels after normalization
                - "minback": fill with min(z-value) of brain (SwiFT default)
                - "zeroback": fill with 0
            interpolation: Interpolation method for resampling. Default "continuous".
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

        # Default 2mm MNI affine if not provided
        if target_affine is None:
            # Standard 2mm MNI152 affine (approximate)
            # This places the origin at the center of the brain
            self.target_affine = np.array([
                [-2., 0., 0., 90.],
                [0., 2., 0., -126.],
                [0., 0., 2., -72.],
                [0., 0., 0., 1.]
            ])
        else:
            self.target_affine = target_affine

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
        **kwargs,
    ) -> np.ndarray:
        """Transform 4D voxel fMRI to SwiFT-compatible format.

        Args:
            data: fMRI data, either:
                - np.ndarray (T, X, Y, Z) or (X, Y, Z, T) voxels
                - nibabel Nifti1Image
            affine: Affine transformation matrix (required if data is ndarray)
            **kwargs: Additional arguments (unused)

        Returns:
            Resampled voxel data (1, D, H, W, T) in SwiFT format
        """
        # Handle nibabel image input
        if hasattr(data, 'get_fdata'):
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

        # Resample to target resolution
        resampled_img = image.resample_img(
            nii_img,
            target_affine=self.target_affine,
            target_shape=self.target_shape,
            interpolation=self.interpolation,
        )

        # Get resampled data (D, H, W, T)
        resampled_data = resampled_img.get_fdata()

        # Handle 3D input (single volume)
        if resampled_data.ndim == 3:
            resampled_data = resampled_data[..., np.newaxis]

        # Ensure we have the right spatial shape
        if resampled_data.shape[:3] != self.target_shape:
            resampled_data = self._pad_to_target(resampled_data)

        # Apply normalization
        if self.normalize:
            if self.normalization_method == "swift_znorm":
                resampled_data = self._swift_znorm(resampled_data)
            elif self.normalization_method == "swift_minmax":
                resampled_data = self._swift_minmax(resampled_data)
            elif self.normalization_method == "voxelwise":
                resampled_data = self._voxelwise_normalize(resampled_data)
            elif self.normalization_method == "global":
                resampled_data = self._global_normalize(resampled_data)
            # "none" - no normalization

        # Add channel dimension for SwiFT: (1, D, H, W, T)
        resampled_data = resampled_data[np.newaxis, :, :, :, :]

        return resampled_data.astype(np.float32)

    @property
    def name(self) -> str:
        """Return preprocessor name."""
        return f"voxel_{self.target_shape[0]}_{self.normalization_method}"

    @property
    def output_shape(self) -> Tuple[int, int, int]:
        """Return expected output spatial shape."""
        return self.target_shape
