"""SwiFT model wrapper for BEACON.

SwiFT: Swin Transformer for 4D fMRI (Spatiotemporal).
Paper: https://arxiv.org/abs/2307.05916

This wrapper loads SwiFT encoder and adds task-specific heads
for classification (e.g., sex) or regression (e.g., age) tasks.
"""

import sys
from pathlib import Path
from typing import Dict, Optional, Sequence, Tuple, Union

import numpy as np

# Literal requires typing_extensions for Python < 3.8
try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

from beacon.core.registry import Registry
from beacon.models.base import BaseModel
from beacon.models.wrappers import get_wrapper

# Try importing torch - required for this model
try:
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


# SwiFT model configuration (based on HBN/UKB experiments)
SWIFT_CONFIG = {
    "swin4d_small": {
        "embed_dim": 24,
        "depths": [2, 2, 6, 2],
        "num_heads": [3, 6, 12, 24],
        "c_multiplier": 2,
        "patch_size": (4, 4, 4, 1),
        "window_size": (4, 4, 4, 4),
        "first_window_size": (4, 4, 4, 4),
    },
    "swin4d_base": {
        "embed_dim": 36,
        "depths": [2, 2, 6, 2],
        "num_heads": [3, 6, 12, 24],
        "c_multiplier": 2,
        "patch_size": (4, 4, 4, 1),
        "window_size": (4, 4, 4, 4),
        "first_window_size": (4, 4, 4, 4),
    },
}


@Registry.register_model("swift")
class SwiFTModel(BaseModel):
    """SwiFT wrapper for BEACON benchmark.

    Loads a pretrained SwiFT encoder (Swin Transformer 4D) and adds a linear head
    for downstream tasks (classification or regression).

    Input format: (N, 1, D, H, W, T)
        - N: batch size
        - 1: channel (fixed)
        - D, H, W: spatial dimensions (typically 96, 96, 96)
        - T: time points (sequence length)

    Example:
        >>> # With auto preprocessing (recommended)
        >>> model = SwiFTModel(
        ...     task_type="classification",
        ...     num_classes=2,
        ...     auto_preprocess=True,
        ...     cache_dir="/path/to/cache",
        ... )
        >>> model.fit(X_raw, y_train, subject_ids=["sub-01", "sub-02"])
        >>>
        >>> # Without auto preprocessing (manual VoxelResampler)
        >>> model = SwiFTModel(
        ...     checkpoint_path="/path/to/checkpoint.ckpt",
        ...     task_type="classification",
        ...     num_classes=2,
        ... )
        >>> model.fit(X_train, y_train)
        >>> predictions = model.predict(X_test)

    Attributes:
        input_type: "voxel" - expects 4D voxel data from VoxelResampler
    """

    input_type = "voxel"  # Expects 4D voxel input

    # Default cache directory (shared with NeuroMamba)
    DEFAULT_CACHE_SUBDIR = "voxel_cache"

    def __init__(
        self,
        checkpoint_path: Optional[str] = None,
        task_type: Literal["classification", "regression", "timeseries"] = "classification",
        num_classes: int = 2,
        freeze_encoder: bool = True,
        model_name: str = "swin4d_small",
        img_size: Tuple[int, int, int, int] = (96, 96, 96, 20),
        sequence_length: int = 20,
        learning_rate: float = 1e-4,
        batch_size: int = 4,
        num_epochs: int = 100,
        patience: int = 10,
        device: Optional[str] = None,
        swift_path: Optional[str] = None,
        # Timeseries-specific parameters
        output_len: Optional[int] = None,
        seq2seq_wrapper: str = "cross_attention",
        # Auto preprocessing parameters
        auto_preprocess: bool = False,
        cache_dir: Optional[str] = None,
        data_dir: Optional[str] = None,
        **kwargs,
    ):
        """Initialize SwiFT model.

        Args:
            checkpoint_path: Path to pretrained SwiFT checkpoint (.ckpt).
                If None, initializes encoder with random weights.
            task_type: "classification", "regression", or "timeseries".
            num_classes: Number of classes for classification (e.g., 2 for sex).
                For regression, this is treated as output dimension (usually 1).
                For timeseries, this is the number of output features per timestep.
            freeze_encoder: If True, freeze encoder weights during training.
            model_name: Encoder architecture ("swin4d_small" or "swin4d_base").
            img_size: Expected input size (D, H, W, T). Default (96, 96, 96, 20).
            sequence_length: Number of time frames to use. Default 20.
            learning_rate: Learning rate for fine-tuning.
            batch_size: Batch size for training.
            num_epochs: Maximum training epochs.
            patience: Early stopping patience.
            device: Device to run on ("cuda", "cpu", or None for auto).
            swift_path: Path to SwiFT source code.
                Default: /scratch/connectome/kimbo/SwiFT/project
            output_len: Target sequence length for timeseries task (required if task_type="timeseries").
            seq2seq_wrapper: Wrapper type for timeseries ("interpolation", "cross_attention").
            auto_preprocess: If True, automatically preprocess raw fMRI data using VoxelResampler.
                Uses caching to avoid re-preprocessing on subsequent runs.
                NeuroMamba-preprocessed cache files are reused if available.
            cache_dir: Directory for caching preprocessed .pt files.
                If None, uses data_dir/derivatives/.beacon_cache/voxel_cache.
                Shared with NeuroMamba for cache reuse.
            data_dir: Base data directory (for auto cache path). Only used if cache_dir is None.
        """
        super().__init__(**kwargs)

        if not TORCH_AVAILABLE:
            raise ImportError(
                "PyTorch is required for SwiFTModel. "
                "Install with: pip install torch"
            )

        # Validate timeseries parameters
        if task_type == "timeseries" and output_len is None:
            raise ValueError("output_len is required for task_type='timeseries'")

        self.checkpoint_path = checkpoint_path
        self.task_type = task_type
        self.num_classes = num_classes if task_type == "classification" else num_classes
        self.freeze_encoder = freeze_encoder
        self._model_variant = model_name
        self.img_size = img_size
        self.sequence_length = sequence_length
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.num_epochs = num_epochs
        self.patience = patience

        # Timeseries parameters
        self.output_len = output_len
        self.seq2seq_wrapper = seq2seq_wrapper

        # Set device
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        # SwiFT source path
        if swift_path is None:
            swift_path = "/scratch/connectome/kimbo/SwiFT/project"
        self.swift_path = Path(swift_path)

        # Model components (initialized lazily)
        self._encoder = None
        self._head = None
        self._wrapper = None  # Seq2Seq wrapper for timeseries
        self._model = None

        # Auto preprocessing parameters
        self.auto_preprocess = auto_preprocess
        self.data_dir = data_dir
        self._resampler = None

        # Setup cache directory (shared with NeuroMamba)
        if cache_dir is not None:
            self.cache_dir = Path(cache_dir)
        elif data_dir is not None:
            self.cache_dir = Path(data_dir) / 'derivatives' / '.beacon_cache' / self.DEFAULT_CACHE_SUBDIR
        else:
            self.cache_dir = None

    def _get_resampler(self):
        """Get or create VoxelResampler with caching enabled."""
        if self._resampler is None:
            from beacon.preprocessing import VoxelResampler
            self._resampler = VoxelResampler(
                target_shape=self.img_size[:3],
                normalization_method='swift_znorm',
                background_mode='minback',
                cache_dir=str(self.cache_dir) if self.cache_dir else None,
                target_time_len=self.sequence_length,
                use_center_padding=True,  # SwiFT style
            )
        return self._resampler

    def _preprocess_data(
        self,
        X: Union[np.ndarray, Sequence],
        subject_ids: Optional[Sequence[str]] = None,
        affine: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Preprocess raw fMRI data using VoxelResampler with caching.

        Args:
            X: Raw fMRI data - either:
                - List of 4D arrays [(T, X, Y, Z), ...]
                - Single 4D array (T, X, Y, Z) for one subject
                - Already preprocessed (N, 1, 96, 96, 96, T) - passed through
            subject_ids: Subject identifiers for caching. Required for caching.
            affine: Affine matrix (required for raw data).

        Returns:
            Preprocessed data (N, 1, 96, 96, 96, T)
        """
        X = np.asarray(X) if not isinstance(X, (list, tuple)) else X

        # Check if already preprocessed (6D with correct shape)
        if isinstance(X, np.ndarray) and X.ndim == 6:
            if X.shape[1:5] == (1,) + self.img_size[:3]:
                return X  # Already preprocessed

        # Get resampler
        resampler = self._get_resampler()

        # Handle list of subjects
        if isinstance(X, (list, tuple)):
            X_list = []
            for i, x in enumerate(X):
                subj_id = subject_ids[i] if subject_ids else None
                processed = resampler.transform(x, affine=affine, subject_id=subj_id)
                X_list.append(processed)
            return np.concatenate(X_list, axis=0)

        # Single subject case
        subj_id = subject_ids[0] if subject_ids else None
        return resampler.transform(X, affine=affine, subject_id=subj_id)

    def _preprocess_single(
        self,
        X: np.ndarray,
        subject_id: str,
        affine: np.ndarray,
    ) -> np.ndarray:
        """Preprocess single subject for timeseries task.

        Used by timeseries benchmark script to preprocess one subject at a time.

        Args:
            X: Raw fMRI data (T, X, Y, Z) for single subject
            subject_id: Subject identifier for caching
            affine: Affine matrix

        Returns:
            Preprocessed data (1, 1, 96, 96, 96, T)
        """
        resampler = self._get_resampler()
        return resampler.transform(X, affine=affine, subject_id=subject_id)

    def _add_swift_to_path(self):
        """Add SwiFT source to Python path."""
        if str(self.swift_path) not in sys.path:
            sys.path.insert(0, str(self.swift_path))
        # Also add parent directory for module imports
        parent_path = str(self.swift_path.parent)
        if parent_path not in sys.path:
            sys.path.insert(0, parent_path)

    def _get_config(self) -> Dict:
        """Get model configuration."""
        if self._model_variant not in SWIFT_CONFIG:
            raise ValueError(
                f"Unknown model variant: {self._model_variant}. "
                f"Available: {list(SWIFT_CONFIG.keys())}"
            )
        return SWIFT_CONFIG[self._model_variant].copy()

    def _create_fallback_encoder(self):
        """Create a simple 4D Swin encoder when SwiFT is not available.

        This is a minimal implementation that matches SwiFT's interface
        but uses standard PyTorch components.
        """
        config = self._get_config()
        embed_dim = config["embed_dim"]
        depths = config["depths"]
        c_multiplier = config["c_multiplier"]
        n_stages = len(depths)

        # Final feature dimension after all stages
        final_dim = embed_dim * (c_multiplier ** (n_stages - 1))

        class SimplePatchEmbed4D(nn.Module):
            """Simple 4D patch embedding for fMRI."""
            def __init__(self, in_chans, embed_dim, patch_size):
                super().__init__()
                self.patch_size = patch_size
                # Flatten spatial and temporal patch, then project
                patch_vol = patch_size[0] * patch_size[1] * patch_size[2] * patch_size[3]
                self.proj = nn.Linear(in_chans * patch_vol, embed_dim)

            def forward(self, x):
                # x: (B, C, D, H, W, T)
                B, C, D, H, W, T = x.shape
                pH, pW, pD, pT = self.patch_size

                # Number of patches in each dimension
                nD = D // pD
                nH = H // pH
                nW = W // pW
                nT = T // pT

                # Reshape to patches
                x = x.view(B, C, nD, pD, nH, pH, nW, pW, nT, pT)
                x = x.permute(0, 2, 4, 6, 8, 3, 5, 7, 9, 1).contiguous()
                x = x.view(B, nD * nH * nW * nT, -1)
                x = self.proj(x)
                x = x.view(B, nD, nH, nW, nT, -1)
                x = x.permute(0, 5, 1, 2, 3, 4)  # (B, C, D, H, W, T)
                return x

        class SimpleTransformerBlock(nn.Module):
            """Simple transformer block."""
            def __init__(self, dim, num_heads, mlp_ratio=4.0):
                super().__init__()
                self.norm1 = nn.LayerNorm(dim)
                self.attn = nn.MultiheadAttention(dim, num_heads, batch_first=True)
                self.norm2 = nn.LayerNorm(dim)
                self.mlp = nn.Sequential(
                    nn.Linear(dim, int(dim * mlp_ratio)),
                    nn.GELU(),
                    nn.Linear(int(dim * mlp_ratio), dim),
                )

            def forward(self, x):
                # x: (B, C, D, H, W, T)
                B, C, D, H, W, T = x.shape
                # Flatten spatial-temporal to sequence
                x = x.permute(0, 2, 3, 4, 5, 1).contiguous()  # (B, D, H, W, T, C)
                x = x.view(B, -1, C)  # (B, D*H*W*T, C)

                # Attention
                x_norm = self.norm1(x)
                x = x + self.attn(x_norm, x_norm, x_norm)[0]

                # MLP
                x = x + self.mlp(self.norm2(x))

                # Reshape back
                x = x.view(B, D, H, W, T, C)
                x = x.permute(0, 5, 1, 2, 3, 4)  # (B, C, D, H, W, T)
                return x

        class SimpleStage(nn.Module):
            """Simple stage with downsampling."""
            def __init__(self, in_dim, out_dim, depth, num_heads, downsample=True):
                super().__init__()
                self.blocks = nn.ModuleList([
                    SimpleTransformerBlock(in_dim, num_heads)
                    for _ in range(depth)
                ])
                self.downsample = None
                if downsample:
                    # Spatial downsampling 2x (no temporal)
                    self.downsample = nn.Conv3d(
                        in_dim, out_dim,
                        kernel_size=(2, 2, 2),
                        stride=(2, 2, 2),
                    )

            def forward(self, x):
                for blk in self.blocks:
                    x = blk(x)
                if self.downsample is not None:
                    # x: (B, C, D, H, W, T) -> merge T into batch for 3D conv
                    B, C, D, H, W, T = x.shape
                    x = x.permute(0, 5, 1, 2, 3, 4).contiguous()  # (B, T, C, D, H, W)
                    x = x.view(B * T, C, D, H, W)
                    x = self.downsample(x)
                    _, C_new, D_new, H_new, W_new = x.shape
                    x = x.view(B, T, C_new, D_new, H_new, W_new)
                    x = x.permute(0, 2, 3, 4, 5, 1)  # (B, C, D, H, W, T)
                return x

        class SimpleSwiFT(nn.Module):
            """Simple SwiFT-like encoder."""
            def __init__(self, img_size, in_chans, embed_dim, depths, num_heads, c_multiplier, patch_size):
                super().__init__()
                self.embed_dim = embed_dim
                self.num_stages = len(depths)
                self.c_multiplier = c_multiplier

                self.patch_embed = SimplePatchEmbed4D(in_chans, embed_dim, patch_size)

                # Build stages
                self.stages = nn.ModuleList()
                curr_dim = embed_dim
                for i in range(self.num_stages):
                    next_dim = curr_dim * c_multiplier if i < self.num_stages - 1 else curr_dim
                    downsample = i < self.num_stages - 1
                    self.stages.append(
                        SimpleStage(
                            curr_dim, next_dim, depths[i], num_heads[i],
                            downsample=downsample
                        )
                    )
                    if downsample:
                        curr_dim = next_dim

                self.num_features = curr_dim

            def forward(self, x):
                # x: (B, 1, D, H, W, T)
                x = self.patch_embed(x)
                for stage in self.stages:
                    x = stage(x)
                return x

        encoder = SimpleSwiFT(
            img_size=self.img_size,
            in_chans=1,
            embed_dim=embed_dim,
            depths=depths,
            num_heads=config["num_heads"],
            c_multiplier=c_multiplier,
            patch_size=config["patch_size"],
        )

        return encoder.to(self.device)

    def _load_encoder(self):
        """Load SwiFT encoder from checkpoint or initialize fresh."""
        config = self._get_config()

        # First try to load SwiFT if available
        try:
            self._add_swift_to_path()
            from module.models.swin4d_transformer_ver7 import SwinTransformer4D

            encoder = SwinTransformer4D(
                img_size=self.img_size,
                in_chans=1,
                embed_dim=config["embed_dim"],
                window_size=config["window_size"],
                first_window_size=config["first_window_size"],
                patch_size=config["patch_size"],
                depths=config["depths"],
                num_heads=config["num_heads"],
                c_multiplier=config["c_multiplier"],
                to_float=True,
            )
            encoder = encoder.to(self.device)
            print("Loaded SwiFT SwinTransformer4D successfully")

        except ImportError as e:
            # Fallback to simple encoder
            print(f"SwiFT not available ({e}), using fallback encoder")
            encoder = self._create_fallback_encoder()

        # Load pretrained weights if checkpoint provided
        if self.checkpoint_path is not None:
            self._load_checkpoint(encoder)

        return encoder

    def _load_checkpoint(self, encoder):
        """Load pretrained weights from checkpoint."""
        checkpoint = torch.load(self.checkpoint_path, map_location=self.device)

        # Handle PyTorch Lightning checkpoint format
        if "state_dict" in checkpoint:
            state_dict = checkpoint["state_dict"]
            # Filter out non-model keys and rename
            encoder_state = {}
            for k, v in state_dict.items():
                if k.startswith("model."):
                    new_key = k[6:]  # Remove "model." prefix
                    encoder_state[new_key] = v

            if encoder_state:
                encoder.load_state_dict(encoder_state, strict=False)
                print(f"Loaded encoder weights from {self.checkpoint_path}")
            else:
                print("Warning: No encoder weights found in checkpoint")
        else:
            # Try loading directly
            try:
                encoder.load_state_dict(checkpoint, strict=False)
                print(f"Loaded encoder weights from {self.checkpoint_path}")
            except Exception as e:
                print(f"Warning: Could not load checkpoint: {e}")

    def _build_model(self):
        """Build complete model with encoder and head."""
        if self._model is not None:
            return self._model

        # Load encoder
        self._encoder = self._load_encoder()

        # Get final feature dimension
        config = self._get_config()
        n_stages = len(config["depths"])
        num_features = config["embed_dim"] * (config["c_multiplier"] ** (n_stages - 1))

        # Freeze encoder if requested
        if self.freeze_encoder:
            for param in self._encoder.parameters():
                param.requires_grad = False
            print("Encoder weights frozen")

        # Create task-specific head or wrapper
        if self.task_type == "timeseries":
            # Create seq2seq wrapper for timeseries prediction
            self._wrapper = get_wrapper(
                self.seq2seq_wrapper,
                d_model=num_features,
                output_len=self.output_len,
                num_classes=self.num_classes,
            )
            self._wrapper.to(self.device)
            self._head = None
            print(f"Created {self.seq2seq_wrapper} wrapper (params: {self._wrapper.get_num_params():,})")
        else:
            num_outputs = 1 if self.num_classes == 2 else self.num_classes
            self._head = nn.Sequential(
                nn.AdaptiveAvgPool1d(1),
                nn.Flatten(start_dim=1),
                nn.Linear(num_features, num_outputs),
            )
            self._head.to(self.device)

        # Create combined model
        class SwiFTWithHead(nn.Module):
            def __init__(self, encoder, head, wrapper, task_type, num_features):
                super().__init__()
                self.encoder = encoder
                self.head = head
                self.wrapper = wrapper
                self.task_type = task_type
                self.num_features = num_features
                self.avgpool = nn.AdaptiveAvgPool1d(1)

            def forward(self, x):
                # Encoder output: (B, C, D, H, W, T)
                features = self.encoder(x)
                B, C, d, h, w, t = features.shape

                if self.task_type == "timeseries":
                    # Reshape for seq2seq: (B, C, d, h, w, t) -> (B, t, C)
                    features = features.permute(0, 5, 1, 2, 3, 4)  # (B, t, C, d, h, w)
                    features = features.reshape(B, t, C, -1).mean(dim=-1)  # (B, t, C)
                    output = self.wrapper(features)  # (B, T, num_classes)
                else:
                    # Flatten spatial dimensions for scalar tasks
                    features = features.flatten(start_dim=2).transpose(1, 2)  # (B, L, C)
                    features = self.avgpool(features.transpose(1, 2))  # (B, C, 1)
                    features = features.squeeze(-1)  # (B, C)
                    output = self.head[-1](features)  # Linear layer
                return output

        self._model = SwiFTWithHead(
            self._encoder, self._head, self._wrapper,
            self.task_type, num_features
        )
        self._model.to(self.device)

        return self._model

    def _prepare_input(self, X: np.ndarray) -> np.ndarray:
        """Prepare input to correct shape.

        Ensures input is (N, 1, D, H, W, T).
        """
        X = np.asarray(X)

        if X.ndim == 5:
            # (N, D, H, W, T) -> (N, 1, D, H, W, T)
            X = X[:, np.newaxis, :, :, :, :]
        elif X.ndim == 6:
            # Already (N, 1, D, H, W, T)
            pass
        else:
            raise ValueError(f"Expected 5D or 6D input, got {X.ndim}D")

        # Adjust sequence length if needed
        T = X.shape[-1]
        if T < self.sequence_length:
            # Pad temporal dimension
            pad_width = [(0, 0)] * 5 + [(0, self.sequence_length - T)]
            X = np.pad(X, pad_width, mode='constant', constant_values=0)
        elif T > self.sequence_length:
            # Truncate temporal dimension
            X = X[..., :self.sequence_length]

        return X

    def fit(
        self,
        X: Union[np.ndarray, Sequence],
        y: np.ndarray,
        subject_ids: Optional[Sequence[str]] = None,
        affine: Optional[np.ndarray] = None,
    ) -> "SwiFTModel":
        """Train the model.

        Args:
            X: Input features - one of:
                - (N, 1, D, H, W, T) or (N, D, H, W, T): preprocessed voxel data
                - List of (T, X, Y, Z) arrays: raw fMRI (requires auto_preprocess=True)
            y: Target values
                - (N,) for classification/regression
                - (N, T, C) for timeseries
            subject_ids: Subject identifiers for caching (required if auto_preprocess=True).
                Cached .pt files are shared with NeuroMamba.
            affine: Affine matrix for raw data (required if auto_preprocess=True and raw input).

        Returns:
            self for method chaining
        """
        # Auto preprocess if enabled
        if self.auto_preprocess:
            X = self._preprocess_data(X, subject_ids=subject_ids, affine=affine)

        # Build model
        model = self._build_model()

        # Prepare data
        X = self._prepare_input(X)
        y = np.asarray(y)

        # Convert to tensors based on task type
        X_tensor = torch.tensor(X, dtype=torch.float32)
        if self.task_type == "classification":
            y_tensor = torch.tensor(y.flatten(), dtype=torch.float32)  # BCE expects float
        elif self.task_type == "timeseries":
            y_tensor = torch.tensor(y, dtype=torch.float32)  # (N, T, C)
        else:  # regression
            y_tensor = torch.tensor(y.flatten(), dtype=torch.float32).unsqueeze(1)

        # Create data loader
        dataset = TensorDataset(X_tensor, y_tensor)
        loader = DataLoader(
            dataset,
            batch_size=self.batch_size,
            shuffle=True,
            num_workers=0,
            drop_last=True,  # Avoid batch_size=1 issues
        )

        # Setup training - get trainable parameters
        if self.freeze_encoder:
            if self.task_type == "timeseries":
                trainable_params = self._wrapper.parameters()
            else:
                trainable_params = self._head.parameters()
        else:
            trainable_params = model.parameters()
        optimizer = torch.optim.AdamW(trainable_params, lr=self.learning_rate)

        # Loss function
        if self.task_type == "classification":
            criterion = nn.BCEWithLogitsLoss()
        else:  # regression or timeseries
            criterion = nn.MSELoss()

        # Training loop
        best_loss = float("inf")
        patience_counter = 0

        model.train()
        for epoch in range(self.num_epochs):
            epoch_loss = 0.0
            for batch_X, batch_y in loader:
                batch_X = batch_X.to(self.device)
                batch_y = batch_y.to(self.device)

                optimizer.zero_grad()
                outputs = model(batch_X)

                if self.task_type == "classification":
                    # Use view(-1) instead of squeeze() to handle batch_size=1
                    outputs = outputs.view(-1)
                    loss = criterion(outputs, batch_y)
                else:
                    loss = criterion(outputs, batch_y)

                loss.backward()
                optimizer.step()

                epoch_loss += loss.item()

            avg_loss = epoch_loss / len(loader)

            # Early stopping
            if avg_loss < best_loss:
                best_loss = avg_loss
                patience_counter = 0
            else:
                patience_counter += 1
                if patience_counter >= self.patience:
                    print(f"Early stopping at epoch {epoch + 1}")
                    break

            if (epoch + 1) % 10 == 0:
                print(f"Epoch {epoch + 1}/{self.num_epochs}, Loss: {avg_loss:.4f}")

        self._is_fitted = True
        return self

    def predict(
        self,
        X: Union[np.ndarray, Sequence],
        subject_ids: Optional[Sequence[str]] = None,
        affine: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Generate predictions.

        Args:
            X: Input features - same format as fit().
            subject_ids: Subject identifiers for caching (if auto_preprocess=True).
            affine: Affine matrix (if auto_preprocess=True and raw input).

        Returns:
            - (N,) for classification (class labels)
            - (N,) for regression (continuous values)
            - (N, T, C) for timeseries
        """
        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before prediction")

        # Auto preprocess if enabled
        if self.auto_preprocess:
            X = self._preprocess_data(X, subject_ids=subject_ids, affine=affine)

        model = self._model
        model.eval()

        X = self._prepare_input(X)
        X_tensor = torch.tensor(X, dtype=torch.float32)

        # Create data loader for batched inference
        dataset = TensorDataset(X_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=False)

        predictions = []
        with torch.no_grad():
            for (batch_X,) in loader:
                batch_X = batch_X.to(self.device)
                outputs = model(batch_X)

                if self.task_type == "classification":
                    # Binary classification with sigmoid
                    probs = torch.sigmoid(outputs.view(-1))
                    preds = (probs > 0.5).long()
                elif self.task_type == "timeseries":
                    preds = outputs  # (B, T, C)
                else:  # regression
                    preds = outputs.view(-1)

                predictions.append(preds.cpu().numpy())

        return np.concatenate(predictions)

    def predict_proba(
        self,
        X: Union[np.ndarray, Sequence],
        subject_ids: Optional[Sequence[str]] = None,
        affine: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Get prediction probabilities (classification only).

        Args:
            X: Input features - same format as fit().
            subject_ids: Subject identifiers for caching (if auto_preprocess=True).
            affine: Affine matrix (if auto_preprocess=True and raw input).

        Returns:
            Probabilities (N, 2) for binary classification
        """
        if self.task_type != "classification":
            raise ValueError("predict_proba only available for classification")

        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before prediction")

        # Auto preprocess if enabled
        if self.auto_preprocess:
            X = self._preprocess_data(X, subject_ids=subject_ids, affine=affine)

        model = self._model
        model.eval()

        X = self._prepare_input(X)
        X_tensor = torch.tensor(X, dtype=torch.float32)

        dataset = TensorDataset(X_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=False)

        probabilities = []
        with torch.no_grad():
            for (batch_X,) in loader:
                batch_X = batch_X.to(self.device)
                outputs = model(batch_X)
                probs = torch.sigmoid(outputs.view(-1))
                # Convert to (N, 2) format
                prob_neg = 1 - probs
                probs_2d = torch.stack([prob_neg, probs], dim=-1)
                probabilities.append(probs_2d.cpu().numpy())

        return np.concatenate(probabilities)

    def extract_features(self, X: np.ndarray) -> np.ndarray:
        """Extract features from encoder (without head).

        Useful for feature analysis or transfer learning.

        Args:
            X: Input features (N, 1, D, H, W, T) or (N, D, H, W, T)

        Returns:
            Features (N, num_features)
        """
        if self._encoder is None:
            self._build_model()

        self._encoder.eval()
        X = self._prepare_input(X)
        X_tensor = torch.tensor(X, dtype=torch.float32)

        dataset = TensorDataset(X_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=False)

        features = []
        with torch.no_grad():
            for (batch_X,) in loader:
                batch_X = batch_X.to(self.device)
                outputs = self._encoder(batch_X)
                # Global average pooling
                outputs = outputs.flatten(start_dim=2)  # (B, C, L)
                pooled = outputs.mean(dim=2)  # (B, C)
                features.append(pooled.cpu().numpy())

        return np.concatenate(features)

    def extract_temporal_features(self, X: np.ndarray) -> np.ndarray:
        """Extract temporal features from encoder (for seq2seq tasks).

        Returns encoder output averaged over spatial dims but keeping temporal dimension.
        Useful for timeseries prediction with external decoders.

        Args:
            X: Input features (N, 1, D, H, W, T) or (N, D, H, W, T)

        Returns:
            Temporal features (N, T', num_features) where T' is encoder temporal output
        """
        if self._encoder is None:
            self._build_model()

        self._encoder.eval()
        X = self._prepare_input(X)
        X_tensor = torch.tensor(X, dtype=torch.float32)

        dataset = TensorDataset(X_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=False)

        features = []
        with torch.no_grad():
            for (batch_X,) in loader:
                batch_X = batch_X.to(self.device)
                outputs = self._encoder(batch_X)  # (B, C, d, h, w, t)
                B, C, d, h, w, t = outputs.shape
                # Reshape: (B, C, d, h, w, t) -> (B, t, C)
                outputs = outputs.permute(0, 5, 1, 2, 3, 4)  # (B, t, C, d, h, w)
                outputs = outputs.reshape(B, t, C, -1).mean(dim=-1)  # (B, t, C)
                features.append(outputs.cpu().numpy())

        return np.concatenate(features)

    @property
    def model_name(self) -> str:
        """Return model name."""
        return f"swift_{self._model_variant}"

    def save(self, path: str) -> None:
        """Save model to disk."""
        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before saving")

        state = {
            "encoder_state": self._encoder.state_dict(),
            "head_state": self._head.state_dict() if self._head else None,
            "wrapper_state": self._wrapper.state_dict() if self._wrapper else None,
            "config": {
                "task_type": self.task_type,
                "num_classes": self.num_classes,
                "model_name": self._model_variant,
                "img_size": self.img_size,
                "sequence_length": self.sequence_length,
                "output_len": self.output_len,
                "seq2seq_wrapper": self.seq2seq_wrapper,
            },
        }
        torch.save(state, path)
        print(f"Model saved to {path}")

    @classmethod
    def load(cls, path: str, device: Optional[str] = None) -> "SwiFTModel":
        """Load model from disk."""
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required to load SwiFTModel")

        state = torch.load(path, map_location="cpu")
        config = state["config"]

        model = cls(
            task_type=config["task_type"],
            num_classes=config["num_classes"],
            model_name=config["model_name"],
            img_size=config["img_size"],
            sequence_length=config["sequence_length"],
            output_len=config.get("output_len"),
            seq2seq_wrapper=config.get("seq2seq_wrapper", "cross_attention"),
            device=device,
        )

        # Build model and load weights
        model._build_model()
        model._encoder.load_state_dict(state["encoder_state"])
        if state.get("head_state"):
            model._head.load_state_dict(state["head_state"])
        if state.get("wrapper_state"):
            model._wrapper.load_state_dict(state["wrapper_state"])
        model._is_fitted = True

        print(f"Model loaded from {path}")
        return model
