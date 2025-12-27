"""Base class for Seq2Seq wrappers.

Seq2Seq wrappers transform Brain FM encoder output (T' timesteps)
to target sequence length (T timesteps) for timeseries prediction tasks.

Problem:
    Encoder output: (B, T', D) where T' < T (downsampled)
    Target: (B, T, C) where T is original length

Solution:
    Wrapper learns to upsample/transform encoder output to match target length.
"""

from abc import ABC, abstractmethod
from typing import Optional

import torch
import torch.nn as nn


class BaseSeq2SeqWrapper(nn.Module, ABC):
    """Base class for Seq2Seq wrappers.

    All Seq2Seq wrappers must implement:
        - forward(encoder_output) -> (B, T, C)

    Attributes:
        d_model: Encoder output dimension (e.g., 768 for Brain-JEPA)
        output_len: Target sequence length T
        num_classes: Number of output features/classes

    Example:
        >>> wrapper = SomeWrapper(d_model=768, output_len=300, num_classes=7)
        >>> encoder_out = torch.randn(4, 75, 768)  # (B, T', D)
        >>> output = wrapper(encoder_out)          # (B, 300, 7)
    """

    def __init__(
        self,
        d_model: int,
        output_len: int,
        num_classes: int,
        **kwargs,
    ):
        """Initialize Seq2Seq wrapper.

        Args:
            d_model: Encoder output dimension (e.g., 768 for Brain-JEPA base)
            output_len: Target sequence length T (e.g., 300 TRs)
            num_classes: Number of output features (e.g., 7 emotions, 3 prosody)
            **kwargs: Additional arguments for subclasses
        """
        super().__init__()
        self.d_model = d_model
        self.output_len = output_len
        self.num_classes = num_classes

    @abstractmethod
    def forward(self, encoder_output: torch.Tensor) -> torch.Tensor:
        """Transform encoder output to target sequence length.

        Args:
            encoder_output: (B, T', D) - Brain FM encoder output
                B: batch size
                T': downsampled sequence length (e.g., 75)
                D: encoder dimension (e.g., 768)

        Returns:
            torch.Tensor: (B, T, C) - predictions at target resolution
                B: batch size
                T: target sequence length (e.g., 300)
                C: number of output classes/features
        """
        pass

    def get_num_params(self) -> int:
        """Get total number of trainable parameters."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"d_model={self.d_model}, "
            f"output_len={self.output_len}, "
            f"num_classes={self.num_classes}, "
            f"params={self.get_num_params():,})"
        )
