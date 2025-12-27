"""Cross-Attention Decoder for Seq2Seq prediction.

This is the recommended approach based on cross-domain SOTA:
- ASR: CTC/Attention Hybrid (IEEE JSTSP 2017+)
- AVSR: Bi-directional Cross-Attention (IEEE TASLP 2024)
- Video Captioning: Cross-Attention Transformer Decoder (ACCV 2024)

Key idea:
    Learnable output queries attend to encoder output to generate
    predictions at target sequence length.

Compared to Perceiver IO:
    - Simpler architecture
    - Better performance in direct comparison (ECCV 2022: +20-69%)
    - Domain-specific > Universal (for this problem)
"""

import math
from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from beacon.models.wrappers.base import BaseSeq2SeqWrapper


class CrossAttentionDecoder(BaseSeq2SeqWrapper):
    """Cross-Attention based Seq2Seq decoder.

    Architecture:
        1. Learnable output queries: (T, D) - one query per output position
        2. Cross-attention layers: queries attend to encoder output
        3. Final projection: (B, T, D) -> (B, T, C)

    Example:
        >>> decoder = CrossAttentionDecoder(
        ...     d_model=768, output_len=300, num_classes=7
        ... )
        >>> encoder_out = torch.randn(4, 75, 768)
        >>> output = decoder(encoder_out)  # (4, 300, 7)
    """

    def __init__(
        self,
        d_model: int,
        output_len: int,
        num_classes: int,
        num_heads: int = 8,
        num_layers: int = 2,
        dim_feedforward: int = None,
        dropout: float = 0.1,
        use_positional_encoding: bool = True,
        **kwargs,
    ):
        """Initialize CrossAttentionDecoder.

        Args:
            d_model: Encoder output dimension
            output_len: Target sequence length
            num_classes: Number of output features
            num_heads: Number of attention heads
            num_layers: Number of decoder layers
            dim_feedforward: FFN hidden dimension (default: 4 * d_model)
            dropout: Dropout probability
            use_positional_encoding: Add sinusoidal positional encoding to queries
        """
        super().__init__(d_model, output_len, num_classes, **kwargs)

        if dim_feedforward is None:
            dim_feedforward = 4 * d_model

        self.num_heads = num_heads
        self.num_layers = num_layers
        self.use_positional_encoding = use_positional_encoding

        # Learnable output queries: each position has its own learnable query
        self.output_queries = nn.Parameter(torch.randn(1, output_len, d_model))
        nn.init.trunc_normal_(self.output_queries, std=0.02)

        # Optional positional encoding for queries
        if use_positional_encoding:
            self.register_buffer(
                'pos_encoding',
                self._create_sinusoidal_encoding(output_len, d_model)
            )

        # Cross-attention decoder layers
        decoder_layer = nn.TransformerDecoderLayer(
            d_model=d_model,
            nhead=num_heads,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            activation='gelu',
            batch_first=True,
            norm_first=True,  # Pre-norm for stability
        )
        self.decoder = nn.TransformerDecoder(decoder_layer, num_layers=num_layers)

        # Final projection to output classes
        self.output_norm = nn.LayerNorm(d_model)
        self.output_proj = nn.Linear(d_model, num_classes)

    def _create_sinusoidal_encoding(self, length: int, d_model: int) -> torch.Tensor:
        """Create sinusoidal positional encoding.

        Args:
            length: Sequence length
            d_model: Model dimension

        Returns:
            (1, length, d_model) positional encoding
        """
        position = torch.arange(length).unsqueeze(1).float()
        div_term = torch.exp(
            torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model)
        )

        pe = torch.zeros(1, length, d_model)
        pe[0, :, 0::2] = torch.sin(position * div_term)
        pe[0, :, 1::2] = torch.cos(position * div_term)

        return pe

    def forward(self, encoder_output: torch.Tensor) -> torch.Tensor:
        """Generate predictions using cross-attention.

        Args:
            encoder_output: (B, T', D) - encoder output (memory)

        Returns:
            (B, T, C) - predictions at target resolution
        """
        B = encoder_output.size(0)

        # Expand queries for batch
        queries = self.output_queries.expand(B, -1, -1)  # (B, T, D)

        # Add positional encoding if enabled
        if self.use_positional_encoding:
            queries = queries + self.pos_encoding

        # Cross-attention: queries attend to encoder output
        # In PyTorch TransformerDecoder:
        #   - tgt: target sequence (our queries)
        #   - memory: encoder output (what queries attend to)
        decoded = self.decoder(tgt=queries, memory=encoder_output)  # (B, T, D)

        # Final projection
        output = self.output_norm(decoded)
        output = self.output_proj(output)  # (B, T, C)

        return output


class LightweightCrossAttentionDecoder(BaseSeq2SeqWrapper):
    """Lightweight version using only nn.MultiheadAttention.

    For faster training/inference when full transformer decoder is overkill.
    Single cross-attention layer without self-attention or FFN.
    """

    def __init__(
        self,
        d_model: int,
        output_len: int,
        num_classes: int,
        num_heads: int = 8,
        dropout: float = 0.1,
        **kwargs,
    ):
        """Initialize LightweightCrossAttentionDecoder.

        Args:
            d_model: Encoder output dimension
            output_len: Target sequence length
            num_classes: Number of output features
            num_heads: Number of attention heads
            dropout: Dropout probability
        """
        super().__init__(d_model, output_len, num_classes, **kwargs)

        # Learnable output queries
        self.output_queries = nn.Parameter(torch.randn(output_len, d_model))
        nn.init.trunc_normal_(self.output_queries, std=0.02)

        # Single cross-attention layer
        self.cross_attn = nn.MultiheadAttention(
            embed_dim=d_model,
            num_heads=num_heads,
            dropout=dropout,
            batch_first=True,
        )

        # Output layers
        self.norm = nn.LayerNorm(d_model)
        self.proj = nn.Linear(d_model, num_classes)

    def forward(self, encoder_output: torch.Tensor) -> torch.Tensor:
        """Generate predictions using single cross-attention.

        Args:
            encoder_output: (B, T', D)

        Returns:
            (B, T, C)
        """
        B = encoder_output.size(0)

        # Expand queries
        queries = self.output_queries.unsqueeze(0).expand(B, -1, -1)  # (B, T, D)

        # Cross-attention
        attn_out, _ = self.cross_attn(
            query=queries,
            key=encoder_output,
            value=encoder_output,
        )  # (B, T, D)

        # Residual + norm + projection
        output = self.norm(attn_out + queries)
        output = self.proj(output)  # (B, T, C)

        return output
