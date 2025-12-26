"""Spatial preprocessing for BEACON.

This module provides spatial preprocessing operations for fMRI data.
Currently supports Gaussian spatial smoothing.

What is spatial smoothing?
- Blurs the image slightly to reduce noise
- Uses a Gaussian (bell-curve) shaped kernel
- FWHM (Full Width at Half Maximum) controls how much blurring
- Common values: 4-8mm FWHM for fMRI

When to use smoothing:
- Traditional GLM analyses often use 6-8mm
- MVPA/decoding may use less (4mm) or none
- Ridge regression typically doesn't need it (regularization handles noise)

Example:
    >>> from beacon.preprocessing import SpatialSmoother
    >>> smoother = SpatialSmoother(fwhm=6.0)
    >>> smoothed_data = smoother.transform(fmri_data)
"""

from typing import Optional, Union

import numpy as np

from beacon.preprocessing.base import BasePreprocessor


class SpatialSmoother(BasePreprocessor):
    """Apply Gaussian spatial smoothing to fMRI data.

    Smoothing reduces high-frequency noise by averaging nearby voxels.
    The amount of smoothing is controlled by FWHM (mm).

    Technical details:
    - Uses scipy.ndimage.gaussian_filter
    - FWHM is converted to sigma: sigma = FWHM / (2 * sqrt(2 * ln(2)))
    - sigma is then converted from mm to voxels using voxel_size

    Args:
        fwhm: Full Width at Half Maximum in millimeters
              - 6.0 (default): Standard smoothing for group analysis
              - 0 or None: No smoothing (returns data unchanged)
              - 4.0: Light smoothing (preserves more detail)
              - 8.0: Heavy smoothing (more noise reduction)

        voxel_size: Voxel dimensions in mm
              - float (e.g., 2.0): Same size in all directions (isotropic)
              - tuple (e.g., (2, 2, 2)): Different sizes (anisotropic)

    Example:
        >>> smoother = SpatialSmoother(fwhm=6.0, voxel_size=2.0)
        >>>
        >>> # For 4D data (time, x, y, z)
        >>> fmri_4d = np.random.randn(100, 64, 64, 40)  # 100 timepoints
        >>> smoothed_4d = smoother.transform(fmri_4d)
        >>>
        >>> # For 3D data (x, y, z)
        >>> fmri_3d = np.random.randn(64, 64, 40)
        >>> smoothed_3d = smoother.transform(fmri_3d)
    """

    def __init__(
        self,
        fwhm: Optional[float] = 6.0,
        voxel_size: Union[float, tuple] = 2.0,
        **kwargs,
    ):
        super().__init__(fwhm=fwhm, voxel_size=voxel_size, **kwargs)
        self.fwhm = fwhm
        self.voxel_size = voxel_size

    def transform(self, data: np.ndarray, **kwargs) -> np.ndarray:
        """Apply Gaussian smoothing to fMRI data.

        Handles both 3D (single volume) and 4D (timeseries) data.
        For 4D, each timepoint is smoothed independently.

        Args:
            data: fMRI data array
                  - 3D: (X, Y, Z) single volume
                  - 4D: (T, X, Y, Z) timeseries
            **kwargs: Optional parameters
                  - affine: 4x4 affine matrix (extracts voxel size automatically)

        Returns:
            Smoothed data with same shape as input
        """
        # If smoothing is disabled, return data unchanged
        if self.fwhm is None or self.fwhm <= 0:
            return data

        # Get voxel size (from affine matrix if provided, else use stored value)
        voxel_size = self._get_voxel_size(kwargs.get('affine'))

        # Convert FWHM (mm) to sigma (voxels)
        sigma_voxels = self._fwhm_to_sigma(self.fwhm, voxel_size)

        # Apply the Gaussian filter
        return self._smooth(data, sigma_voxels)

    def _get_voxel_size(self, affine: Optional[np.ndarray] = None) -> np.ndarray:
        """Get voxel size from affine matrix or stored value.

        The affine matrix (4x4) describes how voxel coordinates map to mm.
        The diagonal elements give the voxel sizes.

        Args:
            affine: Optional 4x4 affine matrix from NIfTI file

        Returns:
            Array of [x_size, y_size, z_size] in mm
        """
        if affine is not None:
            # Voxel sizes are on the diagonal of the affine matrix
            return np.abs(np.diag(affine)[:3])

        # Use stored voxel size
        if isinstance(self.voxel_size, (int, float)):
            # Isotropic: same size in all directions
            return np.array([self.voxel_size] * 3)

        return np.array(self.voxel_size)

    def _fwhm_to_sigma(self, fwhm: float, voxel_size: np.ndarray) -> np.ndarray:
        """Convert FWHM (mm) to sigma (voxels) for Gaussian filter.

        The relationship is: FWHM = 2 * sqrt(2 * ln(2)) * sigma

        This is because FWHM is the width of the Gaussian curve at half height,
        and sigma is the standard deviation of the Gaussian.

        Args:
            fwhm: Full Width at Half Maximum in mm
            voxel_size: Array of voxel sizes in mm

        Returns:
            Array of sigma values in voxels (for scipy.ndimage)
        """
        # The magic constant: 2 * sqrt(2 * ln(2)) ≈ 2.355
        fwhm_to_sigma_factor = 2.0 * np.sqrt(2.0 * np.log(2.0))

        # Convert FWHM to sigma in mm
        sigma_mm = fwhm / fwhm_to_sigma_factor

        # Convert sigma from mm to voxels
        sigma_voxels = sigma_mm / voxel_size

        return sigma_voxels

    def _smooth(self, data: np.ndarray, sigma: np.ndarray) -> np.ndarray:
        """Apply Gaussian filter to the data.

        Args:
            data: 3D or 4D array
            sigma: Sigma values for each spatial dimension (x, y, z)

        Returns:
            Smoothed array
        """
        try:
            from scipy.ndimage import gaussian_filter
        except ImportError:
            raise ImportError("scipy required for smoothing. Install with: pip install scipy")

        if data.ndim == 4:
            # 4D data: (T, X, Y, Z)
            # Smooth each timepoint independently
            smoothed = np.zeros_like(data)
            for t in range(data.shape[0]):
                smoothed[t] = gaussian_filter(data[t], sigma=sigma)
            return smoothed

        elif data.ndim == 3:
            # 3D data: (X, Y, Z)
            return gaussian_filter(data, sigma=sigma)

        else:
            raise ValueError(f"Expected 3D or 4D data, got {data.ndim}D")

    @property
    def name(self) -> str:
        """Return a descriptive name for this preprocessor."""
        if self.fwhm is None or self.fwhm <= 0:
            return "no_smoothing"
        return f"smooth_{self.fwhm}mm"
