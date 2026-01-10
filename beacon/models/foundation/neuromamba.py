"""NeuroMamba (FMamba) model wrapper for BEACON.

NeuroMamba/FMamba: Mamba-based architecture for 4D fMRI.
Uses State Space Models instead of Transformers.

This wrapper loads FMamba encoder and adds task-specific heads
for classification (e.g., sex) or regression (e.g., age) tasks.
"""

import sys
from pathlib import Path
from typing import Dict, Optional, Sequence, Tuple, Union

import numpy as np

try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

from beacon.core.registry import Registry
from beacon.models.base import BaseModel
from beacon.models.wrappers import get_wrapper

# Try importing torch
try:
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


# FMamba configuration
FMAMBA_CONFIG = {
    "fmamba_small": {
        "embed_dim": 256,
        "num_layers": 8,
        "d_state": 64,
        "d_conv": 4,
        "expand": 2,
        "patch_size": (6, 6, 6, 2),
    },
    "fmamba_base": {
        "embed_dim": 512,
        "num_layers": 12,
        "d_state": 64,
        "d_conv": 4,
        "expand": 2,
        "patch_size": (6, 6, 6, 2),
    },
    "fmamba_large": {
        "embed_dim": 768,
        "num_layers": 16,
        "d_state": 64,
        "d_conv": 4,
        "expand": 2,
        "patch_size": (6, 6, 6, 2),
    },
}


@Registry.register_model("neuromamba")
class NeuroMambaModel(BaseModel):
    """NeuroMamba/FMamba wrapper for BEACON benchmark.

    Loads a FMamba encoder (Mamba-based 4D fMRI model) and adds a linear head
    for downstream tasks (classification or regression).

    Input format: (N, 1, D, H, W, T)
        - N: batch size
        - 1: channel (fixed)
        - D, H, W: spatial dimensions (typically 96, 96, 96)
        - T: time points (must be divisible by patch_size[3]=2)

    Example:
        >>> # With auto preprocessing (recommended)
        >>> model = NeuroMambaModel(
        ...     task_type="classification",
        ...     num_classes=2,
        ...     auto_preprocess=True,
        ...     cache_dir="/path/to/cache",
        ... )
        >>> model.fit(X_raw, y_train, subject_ids=["sub-01", "sub-02"])
        >>>
        >>> # Without auto preprocessing (manual VoxelResampler)
        >>> model = NeuroMambaModel(
        ...     checkpoint_path="/path/to/checkpoint.ckpt",
        ...     task_type="classification",
        ...     num_classes=2,
        ... )
        >>> model.fit(X_train, y_train)
        >>> predictions = model.predict(X_test)

    Attributes:
        input_type: "voxel" - expects 4D voxel data from VoxelResampler
    """

    input_type = "voxel"

    # Default cache directory (shared with SwiFT)
    DEFAULT_CACHE_SUBDIR = "voxel_cache"

    def __init__(
        self,
        checkpoint_path: Optional[str] = None,
        task_type: Literal["classification", "regression", "timeseries"] = "classification",
        num_classes: int = 2,
        freeze_encoder: bool = True,
        model_name: str = "fmamba_base",
        img_size: Tuple[int, int, int, int] = (96, 96, 96, 20),
        sequence_length: int = 20,
        pe_method: str = "nerf",  # nerf, ff, cpe, none
        head_type: str = "mlp",  # mlp, conv_mlp, mamba_head
        learning_rate: float = 1e-4,
        batch_size: int = 4,
        num_epochs: int = 100,
        patience: int = 10,
        device: Optional[str] = None,
        fmamba_path: Optional[str] = None,
        # Timeseries-specific parameters
        output_len: Optional[int] = None,
        seq2seq_wrapper: str = "cross_attention",
        # Auto preprocessing parameters
        auto_preprocess: bool = False,
        cache_dir: Optional[str] = None,
        data_dir: Optional[str] = None,
        **kwargs,
    ):
        """Initialize NeuroMamba model.

        Args:
            checkpoint_path: Path to pretrained FMamba checkpoint (.ckpt).
            task_type: "classification", "regression", or "timeseries".
            num_classes: Number of classes (2 for binary).
                For timeseries, this is the number of output features per timestep.
            freeze_encoder: If True, freeze encoder weights.
            model_name: Encoder variant ("fmamba_small", "fmamba_base", "fmamba_large").
            img_size: Expected input size (D, H, W, T). Default (96, 96, 96, 20).
            sequence_length: Number of time frames. Must be even (divisible by 2).
            pe_method: Position encoding method ("nerf", "ff", "cpe", "none").
            head_type: Classification head type ("mlp", "conv_mlp", "mamba_head").
            learning_rate: Learning rate for training.
            batch_size: Batch size for training.
            num_epochs: Maximum training epochs.
            patience: Early stopping patience.
            device: Device ("cuda", "cpu", or None for auto).
            fmamba_path: Path to FMamba source code.
            output_len: Target sequence length for timeseries task (required if task_type="timeseries").
            seq2seq_wrapper: Wrapper type for timeseries ("interpolation", "cross_attention").
            auto_preprocess: If True, automatically preprocess raw fMRI data using VoxelResampler.
                Uses caching to avoid re-preprocessing on subsequent runs.
                SwiFT-preprocessed cache files are reused if available.
            cache_dir: Directory for caching preprocessed .pt files.
                If None, uses data_dir/derivatives/.beacon_cache/voxel_cache.
                Shared with SwiFT for cache reuse.
            data_dir: Base data directory (for auto cache path). Only used if cache_dir is None.
        """
        super().__init__(**kwargs)

        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required for NeuroMambaModel.")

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
        self.pe_method = pe_method
        self.head_type = head_type
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.num_epochs = num_epochs
        self.patience = patience

        # Timeseries parameters
        self.output_len = output_len
        self.seq2seq_wrapper = seq2seq_wrapper

        # Ensure sequence_length is even (divisible by patch_size[3]=2)
        if self.sequence_length % 2 != 0:
            self.sequence_length = self.sequence_length + 1
            print(f"Warning: sequence_length adjusted to {self.sequence_length} (must be even)")

        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        if fmamba_path is None:
            fmamba_path = "/scratch/connectome/kimbo/SwiFT_v2/project"
        self.fmamba_path = Path(fmamba_path)

        self._encoder = None
        self._head = None
        self._wrapper = None  # Seq2Seq wrapper for timeseries
        self._model = None

        # Auto preprocessing parameters
        self.auto_preprocess = auto_preprocess
        self.data_dir = data_dir
        self._resampler = None

        # Setup cache directory (shared with SwiFT)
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

    def _add_fmamba_to_path(self):
        """Add FMamba source to Python path."""
        if str(self.fmamba_path) not in sys.path:
            sys.path.insert(0, str(self.fmamba_path))
        parent_path = str(self.fmamba_path.parent)
        if parent_path not in sys.path:
            sys.path.insert(0, parent_path)

    def _get_config(self) -> Dict:
        """Get model configuration."""
        if self._model_variant not in FMAMBA_CONFIG:
            raise ValueError(
                f"Unknown model variant: {self._model_variant}. "
                f"Available: {list(FMAMBA_CONFIG.keys())}"
            )
        return FMAMBA_CONFIG[self._model_variant].copy()

    def _create_fallback_encoder(self):
        """Create a simple Mamba-like encoder when FMamba is not available."""
        config = self._get_config()
        embed_dim = config["embed_dim"]
        num_layers = config["num_layers"]
        patch_size = config["patch_size"]

        class SimplePatchEmbed(nn.Module):
            """Simple patch embedding for 4D fMRI."""
            def __init__(self, img_size, patch_size, embed_dim):
                super().__init__()
                self.patch_size = patch_size
                self.grid_size = (
                    img_size[0] // patch_size[0],
                    img_size[1] // patch_size[1],
                    img_size[2] // patch_size[2],
                    img_size[3] // patch_size[3],
                )
                self.num_patches = (
                    self.grid_size[0] * self.grid_size[1] *
                    self.grid_size[2] * self.grid_size[3]
                )
                patch_vol = patch_size[0] * patch_size[1] * patch_size[2] * patch_size[3]
                self.proj = nn.Linear(patch_vol, embed_dim)
                self.pos_embed = nn.Parameter(torch.randn(1, self.num_patches, embed_dim) * 0.02)

            def forward(self, x):
                B, C, D, H, W, T = x.shape
                pD, pH, pW, pT = self.patch_size
                gD, gH, gW, gT = self.grid_size

                # Reshape to patches
                x = x.view(B, C, gD, pD, gH, pH, gW, pW, gT, pT)
                x = x.permute(0, 2, 4, 6, 8, 3, 5, 7, 9, 1).contiguous()
                x = x.view(B, -1, pD * pH * pW * pT * C)
                x = self.proj(x)
                x = x + self.pos_embed
                return x

        class SimpleRMSNorm(nn.Module):
            def __init__(self, d, eps=1e-5):
                super().__init__()
                self.eps = eps
                self.weight = nn.Parameter(torch.ones(d))

            def forward(self, x):
                return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps) * self.weight

        class SimpleMambaBlock(nn.Module):
            """Simplified Mamba-like block using GRU."""
            def __init__(self, d_model, expand=2):
                super().__init__()
                d_inner = d_model * expand
                self.in_proj = nn.Linear(d_model, d_inner * 2)
                self.conv = nn.Conv1d(d_inner, d_inner, kernel_size=4, padding=3, groups=d_inner)
                self.out_proj = nn.Linear(d_inner, d_model)

            def forward(self, x):
                B, L, D = x.shape
                xz = self.in_proj(x)
                x, z = xz.chunk(2, dim=-1)
                x = x.transpose(1, 2)
                x = self.conv(x)[:, :, :L]
                x = x.transpose(1, 2)
                x = x * torch.sigmoid(z)
                return self.out_proj(x)

        class SimpleFMamba(nn.Module):
            def __init__(self, img_size, patch_size, embed_dim, num_layers, expand=2):
                super().__init__()
                self.embed_dim = embed_dim
                self.embedder = SimplePatchEmbed(img_size, patch_size, embed_dim)
                self.layers = nn.ModuleList([
                    nn.Sequential(
                        SimpleRMSNorm(embed_dim),
                        SimpleMambaBlock(embed_dim, expand),
                        nn.Dropout(0.1),
                    )
                    for _ in range(num_layers)
                ])
                self.norm = SimpleRMSNorm(embed_dim)

            def forward(self, x):
                x = self.embedder(x)
                for layer in self.layers:
                    x = x + layer(x)
                x = self.norm(x)
                return x

        encoder = SimpleFMamba(
            img_size=self.img_size,
            patch_size=patch_size,
            embed_dim=embed_dim,
            num_layers=num_layers,
            expand=config["expand"],
        )
        return encoder.to(self.device)

    def _load_encoder(self):
        """Load FMamba encoder."""
        config = self._get_config()

        try:
            self._add_fmamba_to_path()
            from module.models.fmamba import FMamba

            encoder = FMamba(
                embed_dim=config["embed_dim"],
                num_layers=config["num_layers"],
                d_state=config["d_state"],
                d_conv=config["d_conv"],
                expand=config["expand"],
                img_size=self.img_size,
                patch_size=config["patch_size"],
                pe_method=self.pe_method,
                remove_last_layer=True,  # For downstream tasks
                init_weights=True,
            )
            encoder = encoder.to(self.device)
            print("Loaded FMamba successfully")

        except ImportError as e:
            print(f"FMamba not available ({e}), using fallback encoder")
            encoder = self._create_fallback_encoder()

        if self.checkpoint_path is not None:
            self._load_checkpoint(encoder)

        return encoder

    def _load_checkpoint(self, encoder):
        """Load pretrained weights with validation."""
        checkpoint = torch.load(self.checkpoint_path, map_location=self.device)

        if "state_dict" in checkpoint:
            state_dict = checkpoint["state_dict"]
            encoder_state = {}
            for k, v in state_dict.items():
                if k.startswith("model."):
                    new_key = k[6:]
                    encoder_state[new_key] = v

            if encoder_state:
                missing_keys, unexpected_keys = encoder.load_state_dict(
                    encoder_state, strict=False
                )
                print(f"Loaded encoder weights from {self.checkpoint_path}")
                if missing_keys:
                    print(f"  ⚠️  Missing keys ({len(missing_keys)}): {missing_keys[:5]}..."
                          f"{' (truncated)' if len(missing_keys) > 5 else ''}")
                if unexpected_keys:
                    print(f"  ⚠️  Unexpected keys ({len(unexpected_keys)}): {unexpected_keys[:5]}..."
                          f"{' (truncated)' if len(unexpected_keys) > 5 else ''}")
                if not missing_keys and not unexpected_keys:
                    print(f"  ✅ All {len(encoder_state)} keys matched perfectly")
        else:
            try:
                missing_keys, unexpected_keys = encoder.load_state_dict(
                    checkpoint, strict=False
                )
                print(f"Loaded encoder weights from {self.checkpoint_path}")
                if missing_keys:
                    print(f"  ⚠️  Missing keys ({len(missing_keys)}): {missing_keys[:5]}..."
                          f"{' (truncated)' if len(missing_keys) > 5 else ''}")
                if unexpected_keys:
                    print(f"  ⚠️  Unexpected keys ({len(unexpected_keys)}): {unexpected_keys[:5]}..."
                          f"{' (truncated)' if len(unexpected_keys) > 5 else ''}")
                if not missing_keys and not unexpected_keys:
                    print(f"  ✅ All {len(checkpoint)} keys matched perfectly")
            except Exception as e:
                print(f"  ❌ Warning: Could not load checkpoint: {e}")

    def _build_model(self):
        """Build complete model."""
        if self._model is not None:
            return self._model

        self._encoder = self._load_encoder()
        config = self._get_config()
        embed_dim = config["embed_dim"]
        patch_size = config["patch_size"]

        if self.freeze_encoder:
            for param in self._encoder.parameters():
                param.requires_grad = False
            # Verify freeze
            frozen_params = sum(1 for p in self._encoder.parameters() if not p.requires_grad)
            total_params = sum(1 for p in self._encoder.parameters())
            print(f"Encoder weights frozen ({frozen_params}/{total_params} params)")

        # Create task-specific head or wrapper
        if self.task_type == "timeseries":
            # Create seq2seq wrapper for timeseries prediction
            self._wrapper = get_wrapper(
                self.seq2seq_wrapper,
                d_model=embed_dim,
                output_len=self.output_len,
                num_classes=self.num_classes,
            )
            self._wrapper.to(self.device)
            self._head = None
            print(f"Created {self.seq2seq_wrapper} wrapper (params: {self._wrapper.get_num_params():,})")
        else:
            num_outputs = 1 if self.num_classes == 2 else self.num_classes
            if self.head_type == "mlp":
                self._head = nn.Sequential(
                    nn.AdaptiveAvgPool1d(1),
                    nn.Flatten(start_dim=1),
                    nn.Linear(embed_dim, num_outputs),
                )
            elif self.head_type == "conv_mlp":
                self._head = nn.Sequential(
                    nn.Conv1d(embed_dim, embed_dim, kernel_size=10, stride=2, padding=1),
                    nn.GELU(),
                    nn.Conv1d(embed_dim, embed_dim, kernel_size=10, stride=2, padding=1),
                    nn.GELU(),
                    nn.AdaptiveAvgPool1d(1),
                    nn.Flatten(start_dim=1),
                    nn.LayerNorm(embed_dim),
                    nn.Linear(embed_dim, num_outputs),
                )
            else:  # mamba_head - simplified
                self._head = nn.Sequential(
                    nn.AdaptiveAvgPool1d(1),
                    nn.Flatten(start_dim=1),
                    nn.Linear(embed_dim, num_outputs),
                )
            self._head.to(self.device)

        # Calculate spatial and temporal patches
        spatial_patches = (self.img_size[0] // patch_size[0]) * \
                          (self.img_size[1] // patch_size[1]) * \
                          (self.img_size[2] // patch_size[2])
        n_time_patches = self.sequence_length // patch_size[3]

        class FMambaWithHead(nn.Module):
            def __init__(self, encoder, head, wrapper, task_type, head_type, spatial_patches, n_time_patches):
                super().__init__()
                self.encoder = encoder
                self.head = head
                self.wrapper = wrapper
                self.task_type = task_type
                self.head_type = head_type
                self.spatial_patches = spatial_patches
                self.n_time_patches = n_time_patches

            def forward(self, x):
                features = self.encoder(x)  # (B, num_patches, embed_dim)
                B = features.shape[0]

                if self.task_type == "timeseries":
                    # Reshape: (B, spatial * temporal, D) -> (B, temporal, D)
                    total_patches = features.shape[1]
                    if total_patches == self.spatial_patches * self.n_time_patches:
                        features = features.view(B, self.n_time_patches, self.spatial_patches, -1)
                        features = features.mean(dim=2)  # (B, T', D)
                    else:
                        # Fallback: simple reshape
                        features = features.view(B, self.n_time_patches, -1, features.shape[-1])
                        features = features.mean(dim=2)
                    output = self.wrapper(features)  # (B, T, num_classes)
                else:
                    if self.head_type == "conv_mlp":
                        features = features.transpose(1, 2)  # (B, embed_dim, num_patches)
                        output = self.head(features)
                    else:
                        features = features.transpose(1, 2)  # (B, embed_dim, num_patches)
                        output = self.head(features)

                return output

        self._model = FMambaWithHead(
            self._encoder, self._head, self._wrapper,
            self.task_type, self.head_type, spatial_patches, n_time_patches
        )
        self._model.to(self.device)

        return self._model

    def _prepare_input(self, X: np.ndarray) -> np.ndarray:
        """Prepare input to correct shape."""
        X = np.asarray(X)

        if X.ndim == 5:
            X = X[:, np.newaxis, :, :, :, :]
        elif X.ndim == 6:
            pass
        else:
            raise ValueError(f"Expected 5D or 6D input, got {X.ndim}D")

        T = X.shape[-1]
        target_T = self.sequence_length

        # Ensure even number of timepoints
        if target_T % 2 != 0:
            target_T += 1

        if T < target_T:
            pad_width = [(0, 0)] * 5 + [(0, target_T - T)]
            X = np.pad(X, pad_width, mode='constant', constant_values=0)
        elif T > target_T:
            X = X[..., :target_T]

        return X

    def fit(
        self,
        X: Union[np.ndarray, Sequence],
        y: np.ndarray,
        subject_ids: Optional[Sequence[str]] = None,
        affine: Optional[np.ndarray] = None,
    ) -> "NeuroMambaModel":
        """Train the model.

        Args:
            X: Input features - one of:
                - (N, 1, D, H, W, T) or (N, D, H, W, T): preprocessed voxel data
                - List of (T, X, Y, Z) arrays: raw fMRI (requires auto_preprocess=True)
            y: Target values
                - (N,) for classification/regression
                - (N, T, C) for timeseries
            subject_ids: Subject identifiers for caching (required if auto_preprocess=True).
                Cached .pt files are shared with SwiFT.
            affine: Affine matrix for raw data (required if auto_preprocess=True and raw input).

        Returns:
            self for method chaining
        """
        # Auto preprocess if enabled
        if self.auto_preprocess:
            X = self._preprocess_data(X, subject_ids=subject_ids, affine=affine)

        model = self._build_model()

        X = self._prepare_input(X)
        y = np.asarray(y)

        # Convert to tensors based on task type
        X_tensor = torch.tensor(X, dtype=torch.float32)
        if self.task_type == "classification":
            y_tensor = torch.tensor(y.flatten(), dtype=torch.float32)
        elif self.task_type == "timeseries":
            y_tensor = torch.tensor(y, dtype=torch.float32)  # (N, T, C)
        else:  # regression
            y_tensor = torch.tensor(y.flatten(), dtype=torch.float32).unsqueeze(1)

        dataset = TensorDataset(X_tensor, y_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=True, num_workers=0)

        # Setup training - get trainable parameters
        if self.freeze_encoder:
            if self.task_type == "timeseries":
                trainable_params = self._wrapper.parameters()
            else:
                trainable_params = self._head.parameters()
            # Verify: encoder should not have gradients
            encoder_has_grad = any(p.requires_grad for p in self._encoder.parameters())
            head_has_grad = any(p.requires_grad for p in self._head.parameters())
            num_trainable = sum(p.numel() for p in trainable_params if p.requires_grad)
            print(f"\n🔍 Freeze verification:")
            print(f"  Encoder trainable: {encoder_has_grad} (should be False)")
            print(f"  Head trainable: {head_has_grad} (should be True)")
            print(f"  Trainable parameters: {num_trainable:,}")
            if encoder_has_grad:
                print(f"  ❌ WARNING: Encoder has trainable parameters despite freeze_encoder=True!")
            if not head_has_grad:
                print(f"  ❌ WARNING: Head has no trainable parameters!")
        else:
            trainable_params = model.parameters()
            num_trainable = sum(p.numel() for p in trainable_params if p.requires_grad)
            print(f"\n🔍 Training from scratch:")
            print(f"  Trainable parameters: {num_trainable:,}")
        optimizer = torch.optim.AdamW(trainable_params, lr=self.learning_rate)

        # Loss function
        if self.task_type == "classification":
            criterion = nn.BCEWithLogitsLoss()
        else:  # regression or timeseries
            criterion = nn.MSELoss()

        best_loss = float("inf")
        patience_counter = 0

        model.train()
        initial_loss = None
        for epoch in range(self.num_epochs):
            epoch_loss = 0.0
            batch_count = 0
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
                
                # Debug: Check gradients after backward (first batch of first epoch only)
                if epoch == 0 and batch_count == 0:
                    if self.freeze_encoder:
                        # Check encoder gradients (should be None)
                        encoder_grads = [p.grad for p in self._encoder.parameters() if p.grad is not None]
                        head_grads = [p.grad for p in self._head.parameters() if p.grad is not None]
                        print(f"\n🔍 Gradient check (first batch, epoch 1):")
                        print(f"  Encoder gradients: {len(encoder_grads)}/{sum(1 for _ in self._encoder.parameters())} "
                              f"(should be 0)")
                        print(f"  Head gradients: {len(head_grads)}/{sum(1 for _ in self._head.parameters())} "
                              f"(should be {sum(1 for _ in self._head.parameters())})")
                        if encoder_grads:
                            print(f"  ⚠️  WARNING: Encoder has gradients despite freeze_encoder=True!")
                            print(f"      First encoder grad norm: {encoder_grads[0].norm().item():.6f}")
                        if head_grads:
                            print(f"  ✅ Head has gradients (OK)")
                            print(f"      First head grad norm: {head_grads[0].norm().item():.6f}")
                        else:
                            print(f"  ❌ ERROR: Head has no gradients!")
                
                optimizer.step()
                epoch_loss += loss.item()
                batch_count += 1
                
                # Record initial loss
                if initial_loss is None:
                    initial_loss = loss.item()

            avg_loss = epoch_loss / len(loader)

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
        
        # Final loss check
        if initial_loss is not None:
            loss_change = avg_loss - initial_loss
            print(f"\n🔍 Training summary:")
            print(f"  Initial loss: {initial_loss:.4f}")
            print(f"  Final loss: {avg_loss:.4f}")
            print(f"  Loss change: {loss_change:+.4f}")
            if abs(loss_change) < 1e-6 and self.freeze_encoder:
                print(f"  ⚠️  WARNING: Loss barely changed! Head may not be learning.")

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

        dataset = TensorDataset(X_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=False)

        predictions = []
        with torch.no_grad():
            for (batch_X,) in loader:
                batch_X = batch_X.to(self.device)
                outputs = model(batch_X)

                if self.task_type == "classification":
                    outputs = outputs.view(-1)  # Always (batch_size,)
                    probs = torch.sigmoid(outputs)
                    preds = (probs > 0.5).long()
                elif self.task_type == "timeseries":
                    preds = outputs  # (B, T, C)
                else:  # regression
                    preds = outputs.view(-1)  # Always (batch_size,)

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
            Probabilities (N, 2) for binary classification.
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
                outputs = outputs.view(-1)  # Always (batch_size,)
                probs = torch.sigmoid(outputs)
                prob_neg = 1 - probs
                probs_2d = torch.stack([prob_neg, probs], dim=-1)
                probabilities.append(probs_2d.cpu().numpy())

        return np.concatenate(probabilities)

    def extract_features(self, X: np.ndarray) -> np.ndarray:
        """Extract features from encoder."""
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
                outputs = self._encoder(batch_X)  # (B, num_patches, embed_dim)
                pooled = outputs.mean(dim=1)  # Global average pooling
                features.append(pooled.cpu().numpy())

        return np.concatenate(features)

    def extract_temporal_features(self, X: np.ndarray) -> np.ndarray:
        """Extract temporal features from encoder (for seq2seq tasks).

        Returns encoder output averaged over spatial dims but keeping temporal dimension.
        Useful for timeseries prediction with external decoders.

        Args:
            X: Input features (N, 1, D, H, W, T) or (N, D, H, W, T)

        Returns:
            Temporal features (N, T', embed_dim) where T' = T / patch_size[3]
        """
        if self._encoder is None:
            self._build_model()

        self._encoder.eval()
        X = self._prepare_input(X)
        X_tensor = torch.tensor(X, dtype=torch.float32)

        config = self._get_config()
        patch_size = config["patch_size"]
        spatial_patches = (self.img_size[0] // patch_size[0]) * \
                          (self.img_size[1] // patch_size[1]) * \
                          (self.img_size[2] // patch_size[2])
        n_time_patches = self.sequence_length // patch_size[3]

        dataset = TensorDataset(X_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=False)

        features = []
        with torch.no_grad():
            for (batch_X,) in loader:
                batch_X = batch_X.to(self.device)
                outputs = self._encoder(batch_X)  # (B, num_patches, embed_dim)
                B = outputs.shape[0]
                # Reshape: (B, spatial * temporal, D) -> (B, temporal, D)
                total_patches = outputs.shape[1]
                if total_patches == spatial_patches * n_time_patches:
                    outputs = outputs.view(B, n_time_patches, spatial_patches, -1)
                    temporal = outputs.mean(dim=2)  # (B, T', D)
                else:
                    # Fallback
                    outputs = outputs.view(B, n_time_patches, -1, outputs.shape[-1])
                    temporal = outputs.mean(dim=2)
                features.append(temporal.cpu().numpy())

        return np.concatenate(features)

    @property
    def model_name(self) -> str:
        return f"neuromamba_{self._model_variant}"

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
                "head_type": self.head_type,
                "output_len": self.output_len,
                "seq2seq_wrapper": self.seq2seq_wrapper,
            },
        }
        torch.save(state, path)
        print(f"Model saved to {path}")

    @classmethod
    def load(cls, path: str, device: Optional[str] = None) -> "NeuroMambaModel":
        """Load model from disk."""
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required to load NeuroMambaModel")

        state = torch.load(path, map_location="cpu")
        config = state["config"]

        model = cls(
            task_type=config["task_type"],
            num_classes=config["num_classes"],
            model_name=config["model_name"],
            img_size=config["img_size"],
            sequence_length=config["sequence_length"],
            head_type=config.get("head_type", "mlp"),
            output_len=config.get("output_len"),
            seq2seq_wrapper=config.get("seq2seq_wrapper", "cross_attention"),
            device=device,
        )

        model._build_model()
        model._encoder.load_state_dict(state["encoder_state"])
        if state.get("head_state"):
            model._head.load_state_dict(state["head_state"])
        if state.get("wrapper_state"):
            model._wrapper.load_state_dict(state["wrapper_state"])
        model._is_fitted = True

        print(f"Model loaded from {path}")
        return model
