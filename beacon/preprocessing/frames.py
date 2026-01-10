"""Frame-based preprocessing for SwiFT/NeuroMamba lazy loading.

Converts 4D voxel fMRI data to frame_*.pt files for lazy loading during training.
This follows the original SwiFT/NeuroMamba data loading pattern where each timepoint
is stored as a separate .pt file and loaded on-demand during training.

Usage:
    >>> preprocessor = FramePreprocessor(output_dir="/path/to/frames")
    >>> preprocessor.preprocess_subject(nifti_path, subject_id="sub-01")
    >>> # Creates: /path/to/frames/sub-01/frame_0.pt, frame_1.pt, ..., global_stats.pt
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import numpy as np

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False

try:
    import nibabel as nib
    NIBABEL_AVAILABLE = True
except ImportError:
    NIBABEL_AVAILABLE = False

from beacon.preprocessing.voxel import VoxelResampler


class FramePreprocessor:
    """Preprocess fMRI to frame_*.pt files for lazy loading.

    This class uses VoxelResampler for the core preprocessing (resampling,
    normalization) but saves each timepoint as a separate .pt file instead
    of one large file. This enables lazy loading during training.

    Output structure:
        {output_dir}/{subject_id}/
        ├── frame_0.pt      # (1, 96, 96, 96) tensor
        ├── frame_1.pt
        ├── ...
        ├── frame_{T-1}.pt
        └── global_stats.pt # {global_mean, global_std, global_max, num_frames}

    Example:
        >>> preprocessor = FramePreprocessor(
        ...     output_dir="/data/derivatives/.beacon_cache/frames"
        ... )
        >>> preprocessor.preprocess_subject(
        ...     "/data/derivatives/sub-01/func/sub-01_bold.nii.gz",
        ...     subject_id="sub-01"
        ... )
    """

    DEFAULT_TARGET_SHAPE = (96, 96, 96)

    def __init__(
        self,
        output_dir: Union[str, Path],
        target_shape: Tuple[int, int, int] = DEFAULT_TARGET_SHAPE,
        normalization_method: str = "swift_znorm",
        background_mode: str = "minback",
        use_center_padding: bool = True,
        overwrite: bool = False,
    ):
        """Initialize FramePreprocessor.

        Args:
            output_dir: Directory to save frame_*.pt files.
            target_shape: Target spatial dimensions (D, H, W). Default (96, 96, 96).
            normalization_method: Normalization method (see VoxelResampler).
            background_mode: Background fill mode ("minback" or "zeroback").
            use_center_padding: If True, use center-padding (SwiFT style).
            overwrite: If True, overwrite existing preprocessed files.
        """
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required. Install with: pip install torch")
        if not NIBABEL_AVAILABLE:
            raise ImportError("nibabel is required. Install with: pip install nibabel")

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.target_shape = target_shape
        self.normalization_method = normalization_method
        self.background_mode = background_mode
        self.use_center_padding = use_center_padding
        self.overwrite = overwrite

        # Create VoxelResampler for core preprocessing (no caching - we handle it)
        self._resampler = VoxelResampler(
            target_shape=target_shape,
            normalization_method=normalization_method,
            background_mode=background_mode,
            use_center_padding=use_center_padding,
            cache_dir=None,  # We handle caching ourselves
            target_time_len=None,  # Keep all timepoints
        )

    def get_subject_dir(self, subject_id: str, run_id: Optional[str] = None) -> Path:
        """Get output directory for a subject (optionally with run).

        Args:
            subject_id: Subject identifier
            run_id: Optional run identifier (e.g., "run-15")

        Returns:
            Path to output directory
        """
        if run_id:
            return self.output_dir / subject_id / run_id
        return self.output_dir / subject_id

    def is_preprocessed(self, subject_id: str, run_id: Optional[str] = None) -> bool:
        """Check if subject (and optionally run) is already preprocessed."""
        subject_dir = self.get_subject_dir(subject_id, run_id)
        stats_file = subject_dir / "global_stats.pt"
        return stats_file.exists() and not self.overwrite

    def get_num_frames(self, subject_id: str, run_id: Optional[str] = None) -> Optional[int]:
        """Get number of frames for a preprocessed subject/run."""
        subject_dir = self.get_subject_dir(subject_id, run_id)
        stats_file = subject_dir / "global_stats.pt"
        if stats_file.exists():
            stats = torch.load(stats_file)
            return stats.get("num_frames", 0)
        return None

    def preprocess_subject(
        self,
        nifti_path: Union[str, Path],
        subject_id: str,
        run_id: Optional[str] = None,
        affine: Optional[np.ndarray] = None,
    ) -> Dict[str, any]:
        """Preprocess a single subject's fMRI to frame_*.pt files.

        Args:
            nifti_path: Path to NIfTI file (.nii or .nii.gz).
            subject_id: Subject identifier (used for output directory).
            run_id: Optional run identifier (e.g., "run-15") for multi-run datasets.
            affine: Optional affine matrix. If None, read from NIfTI.

        Returns:
            Dict with preprocessing info:
            - subject_id: str
            - run_id: str (if provided)
            - num_frames: int
            - output_dir: Path
            - global_stats: Dict
        """
        # Display name for logging
        display_name = f"{subject_id}/{run_id}" if run_id else subject_id

        # Check if already preprocessed
        if self.is_preprocessed(subject_id, run_id):
            num_frames = self.get_num_frames(subject_id, run_id)
            print(f"  {display_name}: Already preprocessed ({num_frames} frames)")
            result = {
                "subject_id": subject_id,
                "num_frames": num_frames,
                "output_dir": self.get_subject_dir(subject_id, run_id),
                "skipped": True,
            }
            if run_id:
                result["run_id"] = run_id
            return result

        # Load NIfTI
        nifti_path = Path(nifti_path)
        img = nib.load(nifti_path)
        data = img.get_fdata()
        if affine is None:
            affine = img.affine

        # Ensure (X, Y, Z, T) format
        # NiBabel's get_fdata() returns data in the order specified by the NIfTI header.
        # For standard fMRI data, this is (X, Y, Z, T).
        # We trust nibabel's ordering and don't apply heuristic transposes,
        # as dimension size comparisons can be misleading (e.g., X=73, T=282).
        if data.ndim == 3:
            data = data[..., np.newaxis]
        # Note: Removed faulty heuristic that transposed when shape[0] < shape[-1]
        # This caused bugs with data like (73, 90, 74, 282) where X < T.

        T = data.shape[-1]
        print(f"    Input shape: {data.shape}, T={T} timepoints")

        # Use VoxelResampler for preprocessing (returns (1, 96, 96, 96, T))
        processed = self._resampler.transform(data, affine=affine)
        # processed shape: (1, D, H, W, T)

        # Compute global stats (before splitting into frames)
        # Stats are computed on the processed data
        processed_flat = processed.flatten()
        non_zero = processed_flat[processed_flat != 0]  # Brain voxels only

        global_stats = {
            "global_mean": float(non_zero.mean()) if len(non_zero) > 0 else 0.0,
            "global_std": float(non_zero.std()) if len(non_zero) > 0 else 1.0,
            "global_max": float(processed.max()),
            "global_min": float(processed.min()),
            "num_frames": T,
            "shape": list(processed.shape),
        }

        # Create output directory
        subject_dir = self.get_subject_dir(subject_id, run_id)
        subject_dir.mkdir(parents=True, exist_ok=True)

        # Save each frame as separate .pt file
        for t in range(T):
            frame = processed[..., t]  # (1, D, H, W)
            frame_tensor = torch.from_numpy(frame).half()  # float16 to save space
            frame_path = subject_dir / f"frame_{t}.pt"
            torch.save(frame_tensor, frame_path)

        # Save global stats
        stats_path = subject_dir / "global_stats.pt"
        torch.save(global_stats, stats_path)

        print(f"  {display_name}: Saved {T} frames to {subject_dir}")

        result = {
            "subject_id": subject_id,
            "num_frames": T,
            "output_dir": subject_dir,
            "global_stats": global_stats,
            "skipped": False,
        }
        if run_id:
            result["run_id"] = run_id
        return result

    def preprocess_dataset(
        self,
        nifti_paths: List[Tuple],
        verbose: bool = True,
    ) -> List[Dict]:
        """Preprocess multiple subjects/runs.

        Args:
            nifti_paths: List of tuples, either:
                - (subject_id, nifti_path) for single-run datasets
                - (subject_id, run_id, nifti_path) for multi-run datasets
            verbose: Print progress.

        Returns:
            List of preprocessing results (one per subject/run).
        """
        results = []
        total = len(nifti_paths)

        for i, item in enumerate(nifti_paths):
            # Handle both 2-tuple and 3-tuple formats
            if len(item) == 2:
                subject_id, nifti_path = item
                run_id = None
            else:
                subject_id, run_id, nifti_path = item

            display_name = f"{subject_id}/{run_id}" if run_id else subject_id

            if verbose:
                print(f"[{i+1}/{total}] Processing {display_name}...")

            try:
                result = self.preprocess_subject(nifti_path, subject_id, run_id=run_id)
                results.append(result)
            except Exception as e:
                print(f"  ERROR: {display_name} failed: {e}")
                error_result = {
                    "subject_id": subject_id,
                    "error": str(e),
                }
                if run_id:
                    error_result["run_id"] = run_id
                results.append(error_result)

        # Summary
        if verbose:
            successful = sum(1 for r in results if "error" not in r)
            skipped = sum(1 for r in results if r.get("skipped", False))
            print(f"\nDone: {successful}/{total} successful, {skipped} skipped")

        return results


def preprocess_beacon_dataset(
    dataset_name: str,
    output_base_dir: Optional[str] = None,
    overwrite: bool = False,
    runs: Optional[List[str]] = None,
    multi_run: bool = False,
) -> List[Dict]:
    """Convenience function to preprocess a BEACON dataset.

    Args:
        dataset_name: One of "lepetitprince", "song", "narratives", "mrbean", "sherlock".
        output_base_dir: Base directory for frame output.
            Default: {data_dir}/derivatives/.beacon_cache/frames
        overwrite: Overwrite existing preprocessed files.
        runs: For multi-run datasets, which runs to include (e.g., ["run-15", "run-16"]).
        multi_run: If True, process each run separately with run-specific directories.
            Output structure: {subject_id}/{run_id}/frame_*.pt

    Returns:
        List of preprocessing results.
    """
    import re

    # Dataset configs
    DATASET_CONFIGS = {
        "lepetitprince": {
            "data_dir": "/storage/connectome/kimbo/ds003643",
            "multi_run_default": True,  # LePetitPrince has 9 runs per subject
        },
        "song": {
            "data_dir": "/storage/connectome/kimbo/ds004592",
            "multi_run_default": False,
        },
        "narratives": {
            "data_dir": "/storage/connectome/kimbo/ds002345",
            "multi_run_default": True,  # Narratives has multiple stories
        },
        "mrbean": {
            "data_dir": "/storage/connectome/kimbo/Mr_Bean",
            "multi_run_default": False,
        },
        "sherlock": {
            "data_dir": "/storage/connectome/kimbo/Sherlock",
            "multi_run_default": False,
        },
    }

    if dataset_name not in DATASET_CONFIGS:
        raise ValueError(f"Unknown dataset: {dataset_name}. "
                        f"Available: {list(DATASET_CONFIGS.keys())}")

    config = DATASET_CONFIGS[dataset_name]
    data_dir = Path(config["data_dir"])

    # Use default multi_run setting if not specified
    if multi_run is False and config.get("multi_run_default", False):
        print(f"Note: {dataset_name} is a multi-run dataset. Use multi_run=True for run-specific processing.")

    # Set output directory
    if output_base_dir is None:
        output_base_dir = data_dir / "derivatives" / ".beacon_cache" / "frames"
    else:
        output_base_dir = Path(output_base_dir)

    # Scan filesystem for subject directories (faster than loading dataset)
    derivatives_dir = data_dir / "derivatives"
    subject_dirs = sorted([d for d in derivatives_dir.iterdir()
                           if d.is_dir() and d.name.startswith("sub-")])
    subject_ids = [d.name for d in subject_dirs]

    if not subject_ids:
        raise ValueError(f"No subject directories found in {derivatives_dir}")

    # Collect NIfTI paths
    nifti_paths = []
    for subject_id in subject_ids:
        # Get NIfTI path based on dataset structure
        if dataset_name == "song":
            func_dir = data_dir / "derivatives" / subject_id / "ses-01" / "func"
        else:
            func_dir = data_dir / "derivatives" / subject_id / "func"

        nii_files = sorted(func_dir.glob("*_desc-preproc_bold.nii.gz"))
        if not nii_files:
            nii_files = sorted(func_dir.glob("*_bold.nii.gz"))

        if not nii_files:
            print(f"Warning: No NIfTI files found for {subject_id} in {func_dir}")
            continue

        if multi_run:
            # Process each run separately
            for nii_file in nii_files:
                # Extract run ID from filename (e.g., "run-15" from "sub-EN057_task-lppEN_run-15_...")
                match = re.search(r'(run-\d+)', nii_file.name)
                if match:
                    run_id = match.group(1)
                else:
                    # If no run ID found, use file index
                    run_id = f"run-{nii_files.index(nii_file):02d}"

                # Filter by runs if specified
                if runs is not None and run_id not in runs:
                    continue

                nifti_paths.append((subject_id, run_id, nii_file))
        else:
            # Single-run mode: use first file only
            nifti_paths.append((subject_id, nii_files[0]))

    # Create preprocessor and run
    preprocessor = FramePreprocessor(
        output_dir=output_base_dir / dataset_name,
        overwrite=overwrite,
    )

    n_subjects = len(subject_ids)
    n_files = len(nifti_paths)
    mode_str = "multi-run" if multi_run else "single-run"
    print(f"Preprocessing {dataset_name} ({n_subjects} subjects, {n_files} files, {mode_str})")
    print(f"Output: {output_base_dir / dataset_name}")

    return preprocessor.preprocess_dataset(nifti_paths)
