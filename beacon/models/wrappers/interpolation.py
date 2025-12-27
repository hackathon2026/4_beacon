"""Simple Seq2Seq wrapper using linear interpolation.

This is a baseline approach: MLP projection followed by linear interpolation.
Used in AVSR as baseline (AUREXA-SE 2025).

Pros:
    - Simple, fast, few parameters
    - Good baseline for comparison

Cons:
    - Interpolation is not learned (fixed linear)
    - Cannot predict patterns, just smoothly connects points
"""

import torch
import torch.nn as nn
import torch.nn.functional as F

from beacon.models.wrappers.base import BaseSeq2SeqWrapper


class SimpleSeq2SeqWrapper(BaseSeq2SeqWrapper):
    """Linear interpolation baseline for Seq2Seq.

    Pipeline:
        1. MLP projection: (B, T', D) -> (B, T', C)
        2. Linear interpolation: (B, T', C) -> (B, T, C)

    Example:
        >>> wrapper = SimpleSeq2SeqWrapper(d_model=768, output_len=300, num_classes=7)
        >>> x = torch.randn(4, 75, 768)  # encoder output
        >>> out = wrapper(x)              # (4, 300, 7)
    """

    def __init__(
        self,
        d_model: int,
        output_len: int,
        num_classes: int,
        hidden_dim: int = None,
        dropout: float = 0.1,
        **kwargs,
    ):
        """Initialize SimpleSeq2SeqWrapper.

        Args:
            d_model: Encoder output dimension
            output_len: Target sequence length
            num_classes: Number of output features
            hidden_dim: Hidden dimension for MLP (default: d_model // 2)
            dropout: Dropout probability
        """
        super().__init__(d_model, output_len, num_classes, **kwargs)

        if hidden_dim is None:
            hidden_dim = d_model // 2

        # MLP projection with one hidden layer
        self.mlp = nn.Sequential(
            nn.Linear(d_model, hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim, num_classes),
        )

    def forward(self, encoder_output: torch.Tensor) -> torch.Tensor:
        """Transform encoder output using MLP + interpolation.

        Args:
            encoder_output: (B, T', D) - encoder output

        Returns:
            (B, T, C) - interpolated predictions
        """
        # Step 1: MLP projection at each timestep
        x = self.mlp(encoder_output)  # (B, T', C)

        # Step 2: Interpolate to target length
        # F.interpolate expects (B, C, L) format
        x = x.permute(0, 2, 1)  # (B, C, T')
        x = F.interpolate(
            x,
            size=self.output_len,
            mode='linear',
            align_corners=False
        )
        x = x.permute(0, 2, 1)  # (B, T, C)

        return x


class BilinearSeq2SeqWrapper(BaseSeq2SeqWrapper):
    """Learnable upsampling using transposed convolution.

    Instead of fixed linear interpolation, uses learnable transposed conv.
    Still simpler than attention-based methods.
    """

    def __init__(
        self,
        d_model: int,
        output_len: int,
        num_classes: int,
        upsample_factor: int = 4,
        dropout: float = 0.1,
        **kwargs,
    ):
        """Initialize BilinearSeq2SeqWrapper.

        Args:
            d_model: Encoder output dimension
            output_len: Target sequence length
            num_classes: Number of output features
            upsample_factor: Upsampling factor (default: 4)
            dropout: Dropout probability
        """
        super().__init__(d_model, output_len, num_classes, **kwargs)

        self.upsample_factor = upsample_factor

        # Project to num_classes first
        self.proj = nn.Linear(d_model, num_classes)

        # Learnable upsampling via transposed conv
        self.upsample = nn.Sequential(
            nn.ConvTranspose1d(
                num_classes,
                num_classes,
                kernel_size=upsample_factor * 2,
                stride=upsample_factor,
                padding=upsample_factor // 2,
            ),
            nn.ReLU(),
            nn.Dropout(dropout),
        )

        # Final adjustment to exact output length
        self.final_proj = nn.Linear(num_classes, num_classes)

    def forward(self, encoder_output: torch.Tensor) -> torch.Tensor:
        """Transform encoder output using learnable upsampling.

        Args:
            encoder_output: (B, T', D)

        Returns:
            (B, T, C)
        """
        # Project to num_classes
        x = self.proj(encoder_output)  # (B, T', C)

        # Transposed conv upsampling
        x = x.permute(0, 2, 1)  # (B, C, T')
        x = self.upsample(x)    # (B, C, T'*factor ± some)

        # Adjust to exact output length
        if x.size(2) > self.output_len:
            x = x[:, :, :self.output_len]
        elif x.size(2) < self.output_len:
            x = F.interpolate(x, size=self.output_len, mode='linear', align_corners=False)

        x = x.permute(0, 2, 1)  # (B, T, C)
        x = self.final_proj(x)

        return x
