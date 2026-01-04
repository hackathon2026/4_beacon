"""fMRI Quality Control module for BEACON.

This module provides tools for quality control of fMRI preprocessing outputs,
following best practices from the neuroimaging literature.

References:
- Power et al., 2012, 2014: Motion QC (FD, DVARS)
- Murphy et al., 2007: tSNR
- Esteban et al., 2019: fMRIPrep
- Ciric et al., 2017: Confound regression

Example usage:
    from beacon.qc import QCPipeline
    from beacon.qc.motion import MotionQC
    from beacon.qc.tsnr import tSNRQC

    # Quick motion analysis
    from beacon.qc.motion import analyze_motion_from_confounds
    metrics = analyze_motion_from_confounds("confounds.tsv")

    # Full pipeline
    pipeline = QCPipeline(config)
    results = pipeline.run_all()
"""

from .base import BaseQC, QCMetric, RunQCResult
from .results import QCResult, GroupQCResult
from .motion import MotionQC, analyze_motion_from_confounds
from .tsnr import tSNRQC, compute_tsnr
from .completeness import CompletenessQC, check_subject_completeness
from .confounds import ConfoundsQC, validate_confounds
from .pipeline import QCPipeline, load_config

__all__ = [
    # Base classes
    "BaseQC",
    "QCMetric",
    "RunQCResult",
    # Result classes
    "QCResult",
    "GroupQCResult",
    # QC modules
    "MotionQC",
    "tSNRQC",
    "CompletenessQC",
    "ConfoundsQC",
    # Pipeline
    "QCPipeline",
    "load_config",
    # Convenience functions
    "analyze_motion_from_confounds",
    "compute_tsnr",
    "check_subject_completeness",
    "validate_confounds",
]
