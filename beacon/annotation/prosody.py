"""Prosody (f0, intensity) extraction using Praat/parselmouth."""

from pathlib import Path
from typing import Optional, Union

import numpy as np
import pandas as pd

try:
    import parselmouth
except ImportError:
    raise ImportError(
        "parselmouth is required for ProsodyExtractor. "
        "Install with: pip install praat-parselmouth"
    )

from beacon.annotation.base import BaseAnnotationExtractor


class ProsodyExtractor(BaseAnnotationExtractor):
    """Extract prosodic features (f0, intensity) from audio files.

    Uses Praat (via parselmouth) to extract:
    - f0 (fundamental frequency): pitch in Hz
    - intensity: loudness in dB

    These features are useful for:
    - Auditory cortex tracking (timeseries prediction)
    - Emotion/affect detection
    - Speech rhythm analysis

    Example:
        >>> extractor = ProsodyExtractor(time_step=0.01)
        >>> df = extractor.extract("story.wav")
        >>> print(df.columns)
        Index(['time', 'f0', 'intensity'])

        # Extract all files in a directory
        >>> extractor.extract_all(
        ...     input_dir="/path/to/stimuli/",
        ...     output_dir="/path/to/annotation/",
        ... )

    Attributes:
        time_step: Time interval between samples (seconds). Default 0.01 (10ms).
        pitch_floor: Minimum pitch frequency (Hz). Default 75.
        pitch_ceiling: Maximum pitch frequency (Hz). Default 600.
    """

    def __init__(
        self,
        time_step: float = 0.01,
        pitch_floor: float = 75.0,
        pitch_ceiling: float = 600.0,
    ):
        """Initialize ProsodyExtractor.

        Args:
            time_step: Time interval between samples in seconds. Default 0.01 (10ms).
            pitch_floor: Minimum pitch frequency in Hz. Default 75 (male voice).
            pitch_ceiling: Maximum pitch frequency in Hz. Default 600 (child voice).
        """
        super().__init__(
            time_step=time_step,
            pitch_floor=pitch_floor,
            pitch_ceiling=pitch_ceiling,
        )
        self.time_step = time_step
        self.pitch_floor = pitch_floor
        self.pitch_ceiling = pitch_ceiling

    @property
    def name(self) -> str:
        return "prosody"

    @property
    def version(self) -> str:
        return "1.0.0"

    def extract(
        self,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None,
    ) -> pd.DataFrame:
        """Extract prosody features from audio file.

        Args:
            input_path: Path to audio file (WAV format recommended).
            output_path: Optional path to save CSV. If None, returns DataFrame only.

        Returns:
            DataFrame with columns:
            - time: timestamp in seconds
            - f0: fundamental frequency in Hz (0 = unvoiced)
            - intensity: sound intensity in dB
        """
        input_path = Path(input_path)

        # Load audio
        sound = parselmouth.Sound(str(input_path))

        # Extract pitch (f0)
        pitch = sound.to_pitch(
            time_step=self.time_step,
            pitch_floor=self.pitch_floor,
            pitch_ceiling=self.pitch_ceiling,
        )
        f0_values = pitch.selected_array["frequency"]

        # Extract intensity
        intensity = sound.to_intensity(
            time_step=self.time_step,
            minimum_pitch=self.pitch_floor,
        )
        intensity_values = intensity.values.T.flatten()

        # Align lengths (may differ by 1-2 samples due to windowing)
        min_len = min(len(f0_values), len(intensity_values))
        f0_values = f0_values[:min_len]
        intensity_values = intensity_values[:min_len]

        # Create DataFrame
        df = pd.DataFrame({
            "time": np.arange(min_len) * self.time_step,
            "f0": f0_values,
            "intensity": intensity_values,
        })

        # Replace NaN with 0 for unvoiced frames
        df["f0"] = df["f0"].fillna(0)

        # Save if output path provided
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(output_path, index=True)

        return df

    def align_to_tr(
        self,
        prosody_df: pd.DataFrame,
        tr: float,
        n_trs: Optional[int] = None,
        method: str = "mean",
    ) -> pd.DataFrame:
        """Align prosody features to fMRI TR resolution.

        Args:
            prosody_df: DataFrame with 'time', 'f0', 'intensity' columns.
            tr: fMRI repetition time in seconds.
            n_trs: Number of TRs (if None, calculated from data).
            method: Aggregation method ('mean', 'max', 'median').

        Returns:
            DataFrame with TR-aligned features:
            - tr: TR index
            - f0: aggregated f0 (excluding unvoiced frames)
            - intensity: aggregated intensity
            - voiced_ratio: proportion of voiced frames in TR
        """
        samples_per_tr = int(self.time_step ** -1 * tr)  # e.g., 100 Hz * 1.5s = 150

        if n_trs is None:
            n_trs = len(prosody_df) // samples_per_tr

        aligned_data = []
        for i in range(n_trs):
            start = i * samples_per_tr
            end = (i + 1) * samples_per_tr
            segment = prosody_df.iloc[start:end]

            # f0: aggregate only voiced frames (f0 > 0)
            voiced = segment[segment["f0"] > 0]["f0"]
            if method == "mean":
                f0_agg = voiced.mean() if len(voiced) > 0 else 0
            elif method == "max":
                f0_agg = voiced.max() if len(voiced) > 0 else 0
            elif method == "median":
                f0_agg = voiced.median() if len(voiced) > 0 else 0
            else:
                raise ValueError(f"Unknown method: {method}")

            # Intensity: aggregate all frames
            if method == "mean":
                intensity_agg = segment["intensity"].mean()
            elif method == "max":
                intensity_agg = segment["intensity"].max()
            elif method == "median":
                intensity_agg = segment["intensity"].median()

            # Voiced ratio
            voiced_ratio = len(voiced) / len(segment) if len(segment) > 0 else 0

            aligned_data.append({
                "tr": i,
                "f0": f0_agg,
                "intensity": intensity_agg,
                "voiced_ratio": voiced_ratio,
            })

        return pd.DataFrame(aligned_data)
