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

    def __init__(
        self,
        checkpoint_path: Optional[str] = None,
        task_type: Literal["classification", "regression"] = "classification",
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
        **kwargs,
    ):
        """Initialize NeuroMamba model.

        Args:
            checkpoint_path: Path to pretrained FMamba checkpoint (.ckpt).
            task_type: "classification" or "regression".
            num_classes: Number of classes (2 for binary).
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
        """
        super().__init__(**kwargs)

        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required for NeuroMambaModel.")

        self.checkpoint_path = checkpoint_path
        self.task_type = task_type
        self.num_classes = num_classes if task_type == "classification" else 1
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
        self._model = None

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
        """Load pretrained weights."""
        checkpoint = torch.load(self.checkpoint_path, map_location=self.device)

        if "state_dict" in checkpoint:
            state_dict = checkpoint["state_dict"]
            encoder_state = {}
            for k, v in state_dict.items():
                if k.startswith("model."):
                    new_key = k[6:]
                    encoder_state[new_key] = v

            if encoder_state:
                encoder.load_state_dict(encoder_state, strict=False)
                print(f"Loaded encoder weights from {self.checkpoint_path}")
        else:
            try:
                encoder.load_state_dict(checkpoint, strict=False)
                print(f"Loaded encoder weights from {self.checkpoint_path}")
            except Exception as e:
                print(f"Warning: Could not load checkpoint: {e}")

    def _build_model(self):
        """Build complete model."""
        if self._model is not None:
            return self._model

        self._encoder = self._load_encoder()
        config = self._get_config()
        embed_dim = config["embed_dim"]

        if self.freeze_encoder:
            for param in self._encoder.parameters():
                param.requires_grad = False
            print("Encoder weights frozen")

        # Create head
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

        class FMambaWithHead(nn.Module):
            def __init__(self, encoder, head, head_type):
                super().__init__()
                self.encoder = encoder
                self.head = head
                self.head_type = head_type

            def forward(self, x):
                features = self.encoder(x)  # (B, num_patches, embed_dim)

                if self.head_type == "conv_mlp":
                    features = features.transpose(1, 2)  # (B, embed_dim, num_patches)
                    output = self.head(features)
                else:
                    features = features.transpose(1, 2)  # (B, embed_dim, num_patches)
                    output = self.head(features)

                return output

        self._model = FMambaWithHead(self._encoder, self._head, self.head_type)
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

    def fit(self, X: np.ndarray, y: np.ndarray) -> "NeuroMambaModel":
        """Train the model."""
        model = self._build_model()

        X = self._prepare_input(X)
        y = np.asarray(y).flatten()

        X_tensor = torch.tensor(X, dtype=torch.float32)
        if self.task_type == "classification":
            y_tensor = torch.tensor(y, dtype=torch.float32)
        else:
            y_tensor = torch.tensor(y, dtype=torch.float32).unsqueeze(1)

        dataset = TensorDataset(X_tensor, y_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=True, num_workers=0)

        if self.freeze_encoder:
            optimizer = torch.optim.AdamW(self._head.parameters(), lr=self.learning_rate)
        else:
            optimizer = torch.optim.AdamW(model.parameters(), lr=self.learning_rate)

        if self.task_type == "classification":
            criterion = nn.BCEWithLogitsLoss()
        else:
            criterion = nn.MSELoss()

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
                    outputs = outputs.squeeze()
                    loss = criterion(outputs, batch_y)
                else:
                    loss = criterion(outputs, batch_y)

                loss.backward()
                optimizer.step()
                epoch_loss += loss.item()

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

        self._is_fitted = True
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Generate predictions."""
        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before prediction")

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
                    probs = torch.sigmoid(outputs.squeeze())
                    preds = (probs > 0.5).long()
                else:
                    preds = outputs.squeeze()

                predictions.append(preds.cpu().numpy())

        return np.concatenate(predictions)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Get prediction probabilities (classification only)."""
        if self.task_type != "classification":
            raise ValueError("predict_proba only available for classification")

        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before prediction")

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
                probs = torch.sigmoid(outputs.squeeze())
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

    @property
    def model_name(self) -> str:
        return f"neuromamba_{self._model_variant}"

    def save(self, path: str) -> None:
        """Save model to disk."""
        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before saving")

        state = {
            "encoder_state": self._encoder.state_dict(),
            "head_state": self._head.state_dict(),
            "config": {
                "task_type": self.task_type,
                "num_classes": self.num_classes,
                "model_name": self._model_variant,
                "img_size": self.img_size,
                "sequence_length": self.sequence_length,
                "head_type": self.head_type,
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
            device=device,
        )

        model._build_model()
        model._encoder.load_state_dict(state["encoder_state"])
        model._head.load_state_dict(state["head_state"])
        model._is_fitted = True

        print(f"Model loaded from {path}")
        return model
