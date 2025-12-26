"""Spatial preprocessing for BEACON."""

from typing import Optional, Union

import numpy as np

from beacon.preprocessing.base import BasePreprocessor


class SpatialSmoother(BasePreprocessor):
    """Apply Gaussian spatial smoothing to fMRI data.

    Uses scipy.ndimage for smoothing, with optional nilearn support.

    Args:
        fwhm: Full Width at Half Maximum in mm (default: 6.0)
              Set to 0 or None to disable smoothing
        voxel_size: Voxel dimensions in mm (default: 2.0)
                    Can be float (isotropic) or tuple (x, y, z)

    Example:
        smoother = SpatialSmoother(fwhm=6.0, voxel_size=2.0)
        smoothed_data = smoother.transform(fmri_data)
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

        Args:
            data: fMRI data (T, X, Y, Z) or (X, Y, Z)
            **kwargs: Can override voxel_size with 'affine' matrix

        Returns:
            Smoothed data with same shape
        """
        # Skip if no smoothing requested
        if self.fwhm is None or self.fwhm <= 0:
            return data

        # Get voxel size from affine if provided
        voxel_size = self._get_voxel_size(kwargs.get('affine'))

        # Calculate sigma in voxels
        sigma_voxels = self._fwhm_to_sigma(self.fwhm, voxel_size)

        # Apply smoothing
        return self._smooth(data, sigma_voxels)

    def _get_voxel_size(self, affine: Optional[np.ndarray] = None) -> np.ndarray:
        """Get voxel size from affine or stored value."""
        if affine is not None:
            # Extract voxel size from affine matrix
            return np.abs(np.diag(affine)[:3])

        if isinstance(self.voxel_size, (int, float)):
            return np.array([self.voxel_size] * 3)

        return np.array(self.voxel_size)

    def _fwhm_to_sigma(self, fwhm: float, voxel_size: np.ndarray) -> np.ndarray:
        """Convert FWHM (mm) to sigma (voxels).

        FWHM = 2 * sqrt(2 * ln(2)) * sigma ≈ 2.355 * sigma
        """
        fwhm_factor = 2.0 * np.sqrt(2.0 * np.log(2.0))  # ≈ 2.355
        sigma_mm = fwhm / fwhm_factor
        sigma_voxels = sigma_mm / voxel_size
        return sigma_voxels

    def _smooth(self, data: np.ndarray, sigma: np.ndarray) -> np.ndarray:
        """Apply Gaussian filter to data."""
        try:
            from scipy.ndimage import gaussian_filter
        except ImportError:
            raise ImportError("scipy required for smoothing. Install with: pip install scipy")

        # Handle 4D data (T, X, Y, Z)
        if data.ndim == 4:
            smoothed = np.zeros_like(data)
            # Smooth each volume independently
            for t in range(data.shape[0]):
                smoothed[t] = gaussian_filter(data[t], sigma=sigma)
            return smoothed

        # Handle 3D data (X, Y, Z)
        elif data.ndim == 3:
            return gaussian_filter(data, sigma=sigma)

        else:
            raise ValueError(f"Expected 3D or 4D data, got {data.ndim}D")

    @property
    def name(self) -> str:
        if self.fwhm is None or self.fwhm <= 0:
            return "no_smoothing"
        return f"smooth_{self.fwhm}mm"
