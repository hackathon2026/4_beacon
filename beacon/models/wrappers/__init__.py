"""Seq2Seq wrappers for timeseries prediction.

These wrappers transform Brain FM encoder output (T' timesteps)
to target sequence length (T timesteps).

Available wrappers:
    - SimpleSeq2SeqWrapper: Linear interpolation baseline
    - BilinearSeq2SeqWrapper: Learnable transposed conv upsampling
    - CrossAttentionDecoder: Cross-attention based (recommended)
    - LightweightCrossAttentionDecoder: Single-layer cross-attention

Usage:
    >>> from beacon.models.wrappers import CrossAttentionDecoder
    >>> decoder = CrossAttentionDecoder(d_model=768, output_len=300, num_classes=7)
    >>> encoder_out = torch.randn(4, 75, 768)
    >>> output = decoder(encoder_out)  # (4, 300, 7)
"""

from beacon.models.wrappers.base import BaseSeq2SeqWrapper
from beacon.models.wrappers.interpolation import (
    SimpleSeq2SeqWrapper,
    BilinearSeq2SeqWrapper,
)
from beacon.models.wrappers.cross_attention import (
    CrossAttentionDecoder,
    LightweightCrossAttentionDecoder,
)

__all__ = [
    "BaseSeq2SeqWrapper",
    "SimpleSeq2SeqWrapper",
    "BilinearSeq2SeqWrapper",
    "CrossAttentionDecoder",
    "LightweightCrossAttentionDecoder",
]

# Wrapper registry for easy access by name
WRAPPER_REGISTRY = {
    "interpolation": SimpleSeq2SeqWrapper,
    "bilinear": BilinearSeq2SeqWrapper,
    "cross_attention": CrossAttentionDecoder,
    "lightweight_cross_attention": LightweightCrossAttentionDecoder,
}


def get_wrapper(name: str, **kwargs):
    """Get wrapper by name.

    Args:
        name: Wrapper name (interpolation, cross_attention, etc.)
        **kwargs: Arguments passed to wrapper constructor

    Returns:
        Wrapper instance

    Example:
        >>> wrapper = get_wrapper("cross_attention", d_model=768, output_len=300, num_classes=7)
    """
    if name not in WRAPPER_REGISTRY:
        raise ValueError(
            f"Unknown wrapper: {name}. Available: {list(WRAPPER_REGISTRY.keys())}"
        )
    return WRAPPER_REGISTRY[name](**kwargs)
