"""Brain-JEPA model wrapper for BEACON.

Brain-JEPA: Joint Embedding Predictive Architecture for fMRI analysis.
Paper: https://arxiv.org/abs/2310.xxxxx

This wrapper loads pretrained Brain-JEPA encoder and adds task-specific heads
for classification (e.g., sex) or regression (e.g., age) tasks.
"""

import sys
from pathlib import Path
from typing import Dict, Optional, Tuple, Union

import numpy as np

# Literal requires typing_extensions for Python < 3.8
try:
    from typing import Literal
except ImportError:
    from typing_extensions import Literal

from beacon.core.registry import Registry
from beacon.models.base import BaseModel

# Try importing torch - required for this model
try:
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False


# Brain-JEPA model configuration
BRAIN_JEPA_CONFIG = {
    "vit_base": {
        "embed_dim": 768,
        "depth": 12,
        "num_heads": 12,
        "patch_size": (1, 16),  # (ROI, time)
    },
    "vit_large": {
        "embed_dim": 1024,
        "depth": 24,
        "num_heads": 16,
        "patch_size": (1, 16),
    },
}


@Registry.register_model("brain_jepa")
class BrainJEPAModel(BaseModel):
    """Brain-JEPA wrapper for BEACON benchmark.

    Loads a pretrained Brain-JEPA encoder and adds a linear head for
    downstream tasks (classification or regression).

    Input format: (N, 1, 450, T)
        - N: batch size
        - 1: channel (fixed)
        - 450: ROIs (Schaefer400 + Tian50)
        - T: time points

    Example:
        >>> model = BrainJEPAModel(
        ...     checkpoint_path="/path/to/checkpoint.pth",
        ...     task_type="classification",
        ...     num_classes=2,  # For sex classification
        ... )
        >>> model.fit(X_train, y_train)
        >>> predictions = model.predict(X_test)

    Attributes:
        input_type: "roi" - expects ROI timeseries from ROIExtractor
    """

    input_type = "roi"  # Expects ROI timeseries input

    def __init__(
        self,
        checkpoint_path: Optional[str] = None,
        task_type: Literal["classification", "regression"] = "classification",
        num_classes: int = 2,
        freeze_encoder: bool = True,
        model_name: str = "vit_base",
        n_rois: int = 450,
        crop_size: Tuple[int, int] = (450, 160),  # (n_rois, n_timepoints)
        learning_rate: float = 1e-4,
        batch_size: int = 16,
        num_epochs: int = 100,
        patience: int = 10,
        device: Optional[str] = None,
        brain_jepa_path: Optional[str] = None,
        **kwargs,
    ):
        """Initialize Brain-JEPA model.

        Args:
            checkpoint_path: Path to pretrained Brain-JEPA checkpoint.
                If None, initializes encoder with random weights.
            task_type: "classification" or "regression".
            num_classes: Number of classes for classification (e.g., 2 for sex).
                For regression, this is treated as output dimension (usually 1).
            freeze_encoder: If True, freeze encoder weights during training.
            model_name: Encoder architecture ("vit_base" or "vit_large").
            n_rois: Number of ROIs (default 450 for Schaefer400+Tian50).
            crop_size: Expected input size (n_rois, n_timepoints).
            learning_rate: Learning rate for fine-tuning.
            batch_size: Batch size for training.
            num_epochs: Maximum training epochs.
            patience: Early stopping patience.
            device: Device to run on ("cuda", "cpu", or None for auto).
            brain_jepa_path: Path to Brain-JEPA source code.
                Default: /scratch/connectome/kimbo/Brain-JEPA
        """
        super().__init__(**kwargs)

        if not TORCH_AVAILABLE:
            raise ImportError(
                "PyTorch is required for BrainJEPAModel. "
                "Install with: pip install torch"
            )

        self.checkpoint_path = checkpoint_path
        self.task_type = task_type
        self.num_classes = num_classes if task_type == "classification" else 1
        self.freeze_encoder = freeze_encoder
        self._model_variant = model_name  # "vit_base" or "vit_large"
        self.n_rois = n_rois
        self.crop_size = crop_size
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.num_epochs = num_epochs
        self.patience = patience

        # Set device
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        # Brain-JEPA source path
        if brain_jepa_path is None:
            brain_jepa_path = "/scratch/connectome/kimbo/Brain-JEPA"
        self.brain_jepa_path = Path(brain_jepa_path)

        # Model components (initialized lazily)
        self._encoder = None
        self._head = None
        self._model = None

    def _add_brain_jepa_to_path(self):
        """Add Brain-JEPA source to Python path."""
        if str(self.brain_jepa_path) not in sys.path:
            sys.path.insert(0, str(self.brain_jepa_path))

    def _create_fallback_encoder(self):
        """Create a simple ViT encoder when Brain-JEPA is not available.

        This is a minimal implementation that matches Brain-JEPA's interface
        but doesn't require flash_attn or other complex dependencies.
        """
        config = BRAIN_JEPA_CONFIG[self._model_variant]
        embed_dim = config["embed_dim"]
        depth = config["depth"]
        num_heads = config["num_heads"]
        patch_size = config["patch_size"][1]  # Temporal patch size

        class SimplePatchEmbed(nn.Module):
            """Simple patch embedding for 2D fMRI data (ROIs x Time)."""
            def __init__(self, in_chans, embed_dim, n_rois, patch_size):
                super().__init__()
                self.proj = nn.Conv2d(
                    in_chans, embed_dim,
                    kernel_size=(1, patch_size),
                    stride=(1, patch_size)
                )
                self.n_rois = n_rois
                self.patch_size = patch_size

            def forward(self, x):
                # x: (B, 1, n_rois, T)
                x = self.proj(x)  # (B, embed_dim, n_rois, T//patch_size)
                x = x.flatten(2).transpose(1, 2)  # (B, num_patches, embed_dim)
                return x

        class SimpleAttention(nn.Module):
            """Simple multi-head attention."""
            def __init__(self, dim, num_heads):
                super().__init__()
                self.num_heads = num_heads
                self.head_dim = dim // num_heads
                self.scale = self.head_dim ** -0.5
                self.qkv = nn.Linear(dim, dim * 3)
                self.proj = nn.Linear(dim, dim)

            def forward(self, x):
                B, N, C = x.shape
                qkv = self.qkv(x).reshape(B, N, 3, self.num_heads, self.head_dim)
                qkv = qkv.permute(2, 0, 3, 1, 4)  # (3, B, heads, N, head_dim)
                q, k, v = qkv[0], qkv[1], qkv[2]

                attn = (q @ k.transpose(-2, -1)) * self.scale
                attn = attn.softmax(dim=-1)
                x = (attn @ v).transpose(1, 2).reshape(B, N, C)
                return self.proj(x)

        class SimpleBlock(nn.Module):
            """Simple transformer block."""
            def __init__(self, dim, num_heads, mlp_ratio=4.0):
                super().__init__()
                self.norm1 = nn.LayerNorm(dim)
                self.attn = SimpleAttention(dim, num_heads)
                self.norm2 = nn.LayerNorm(dim)
                self.mlp = nn.Sequential(
                    nn.Linear(dim, int(dim * mlp_ratio)),
                    nn.GELU(),
                    nn.Linear(int(dim * mlp_ratio), dim),
                )

            def forward(self, x):
                x = x + self.attn(self.norm1(x))
                x = x + self.mlp(self.norm2(x))
                return x

        class SimpleViT(nn.Module):
            """Simple Vision Transformer for fMRI data."""
            def __init__(self, n_rois, n_time, embed_dim, depth, num_heads, patch_size):
                super().__init__()
                self.embed_dim = embed_dim
                self.patch_embed = SimplePatchEmbed(1, embed_dim, n_rois, patch_size)

                # Calculate number of patches
                n_patches = n_rois * (n_time // patch_size)
                self.pos_embed = nn.Parameter(torch.zeros(1, n_patches, embed_dim))

                self.blocks = nn.ModuleList([
                    SimpleBlock(embed_dim, num_heads) for _ in range(depth)
                ])
                self.norm = nn.LayerNorm(embed_dim)

                # Initialize
                nn.init.trunc_normal_(self.pos_embed, std=0.02)

            def forward(self, x):
                # x: (B, 1, n_rois, T)
                x = self.patch_embed(x)  # (B, num_patches, embed_dim)
                x = x + self.pos_embed
                for blk in self.blocks:
                    x = blk(x)
                x = self.norm(x)
                return x

        encoder = SimpleViT(
            n_rois=self.n_rois,
            n_time=self.crop_size[1],
            embed_dim=embed_dim,
            depth=depth,
            num_heads=num_heads,
            patch_size=patch_size,
        )

        return encoder.to(self.device)

    def _load_encoder(self):
        """Load Brain-JEPA encoder from checkpoint or initialize fresh."""
        # First try to load Brain-JEPA if available
        try:
            self._add_brain_jepa_to_path()
            from src.helper import init_model
            import pandas as pd

            # Load gradient mapping (required for positional embedding)
            gradient_csv_path = self.brain_jepa_path / "dataset/ukbiobank/gradient_mapping_450.csv"
            if gradient_csv_path.exists():
                df = pd.read_csv(gradient_csv_path, header=None)
                gradient = torch.tensor(df.values, dtype=torch.float32)
                gradient = gradient.unsqueeze(0).to(self.device)
            else:
                gradient = None
                print(f"Warning: gradient mapping not found at {gradient_csv_path}")

            # Create args-like object for init_model
            class Args:
                pass

            args = Args()
            args.patch_size = BRAIN_JEPA_CONFIG[self._model_variant]["patch_size"][1]
            args.crop_size = self.crop_size
            args.pred_depth = 12
            args.pred_emb_dim = 384
            args.add_w = False
            args.gradient_checkpointing = False

            # Initialize encoder
            encoder, _ = init_model(
                device=self.device,
                patch_size=args.patch_size,
                crop_size=args.crop_size,
                pred_depth=args.pred_depth,
                pred_emb_dim=args.pred_emb_dim,
                model_name=self._model_variant,
                gradient_pos_embed=gradient,
                attn_mode="flash_attn" if torch.cuda.is_available() else "normal",
                add_w=args.add_w,
                gradient_checkpointing=args.gradient_checkpointing,
            )
            print("Loaded Brain-JEPA encoder successfully")

        except ImportError as e:
            # Fallback to simple ViT
            print(f"Brain-JEPA not available ({e}), using fallback encoder")
            encoder = self._create_fallback_encoder()

        # Load pretrained weights if checkpoint provided
        if self.checkpoint_path is not None:
            checkpoint = torch.load(self.checkpoint_path, map_location=self.device)
            if "encoder" in checkpoint:
                encoder.load_state_dict(checkpoint["encoder"])
                print(f"Loaded encoder weights from {self.checkpoint_path}")
            else:
                # Try loading directly
                encoder.load_state_dict(checkpoint)
                print(f"Loaded encoder weights from {self.checkpoint_path}")

        return encoder

    def _build_model(self):
        """Build complete model with encoder and head."""
        if self._model is not None:
            return self._model

        # Load encoder
        self._encoder = self._load_encoder()
        embed_dim = BRAIN_JEPA_CONFIG[self._model_variant]["embed_dim"]

        # Freeze encoder if requested
        if self.freeze_encoder:
            for param in self._encoder.parameters():
                param.requires_grad = False
            print("Encoder weights frozen")

        # Create task-specific head
        if self.task_type == "classification":
            self._head = nn.Sequential(
                nn.LayerNorm(embed_dim),
                nn.Linear(embed_dim, self.num_classes),
            )
        else:  # regression
            self._head = nn.Sequential(
                nn.LayerNorm(embed_dim),
                nn.Linear(embed_dim, 1),
            )

        self._head.to(self.device)

        # Create combined model
        class BrainJEPAWithHead(nn.Module):
            def __init__(self, encoder, head, use_global_pool=True):
                super().__init__()
                self.encoder = encoder
                self.head = head
                self.use_global_pool = use_global_pool

            def forward(self, x):
                # Encoder output: (B, num_patches, embed_dim)
                features = self.encoder(x)

                # Global average pooling
                if self.use_global_pool:
                    pooled = features.mean(dim=1)  # (B, embed_dim)
                else:
                    pooled = features[:, 0]  # CLS token

                # Task head
                output = self.head(pooled)
                return output

        self._model = BrainJEPAWithHead(self._encoder, self._head)
        self._model.to(self.device)

        return self._model

    def fit(self, X: np.ndarray, y: np.ndarray) -> "BrainJEPAModel":
        """Train the model.

        Args:
            X: Input features (N, 1, 450, T) or (N, 450, T)
            y: Target values (N,) for classification/regression

        Returns:
            self for method chaining
        """
        # Build model
        model = self._build_model()

        # Prepare data
        X = self._prepare_input(X)
        y = np.asarray(y).flatten()

        # Convert to tensors
        X_tensor = torch.tensor(X, dtype=torch.float32)
        if self.task_type == "classification":
            y_tensor = torch.tensor(y, dtype=torch.long)
        else:
            y_tensor = torch.tensor(y, dtype=torch.float32).unsqueeze(1)

        # Create data loader
        dataset = TensorDataset(X_tensor, y_tensor)
        loader = DataLoader(
            dataset,
            batch_size=self.batch_size,
            shuffle=True,
            num_workers=0,
        )

        # Setup training
        if self.freeze_encoder:
            optimizer = torch.optim.AdamW(self._head.parameters(), lr=self.learning_rate)
        else:
            optimizer = torch.optim.AdamW(model.parameters(), lr=self.learning_rate)

        if self.task_type == "classification":
            criterion = nn.CrossEntropyLoss()
        else:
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

    def predict(self, X: np.ndarray) -> np.ndarray:
        """Generate predictions.

        Args:
            X: Input features (N, 1, 450, T) or (N, 450, T)

        Returns:
            Predictions (N,) for classification (class labels)
            Predictions (N,) for regression (continuous values)
        """
        if not self._is_fitted:
            raise RuntimeError("Model must be fitted before prediction")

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
                    preds = outputs.argmax(dim=1)
                else:
                    preds = outputs.squeeze(1)

                predictions.append(preds.cpu().numpy())

        return np.concatenate(predictions)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Get prediction probabilities (classification only).

        Args:
            X: Input features (N, 1, 450, T) or (N, 450, T)

        Returns:
            Probabilities (N, num_classes)
        """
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
                probs = torch.softmax(outputs, dim=1)
                probabilities.append(probs.cpu().numpy())

        return np.concatenate(probabilities)

    def _prepare_input(self, X: np.ndarray) -> np.ndarray:
        """Prepare input to correct shape.

        Ensures input is (N, 1, n_rois, T).
        """
        X = np.asarray(X)

        if X.ndim == 3:
            # (N, n_rois, T) -> (N, 1, n_rois, T)
            X = X[:, np.newaxis, :, :]
        elif X.ndim == 4:
            # Already (N, 1, n_rois, T)
            pass
        else:
            raise ValueError(f"Expected 3D or 4D input, got {X.ndim}D")

        # Validate shape
        if X.shape[2] != self.n_rois:
            raise ValueError(
                f"Expected {self.n_rois} ROIs, got {X.shape[2]}. "
                "Make sure to use ROIExtractor with Schaefer400+Tian50."
            )

        return X

    def extract_features(self, X: np.ndarray) -> np.ndarray:
        """Extract features from encoder (without head).

        Useful for feature analysis or transfer learning.

        Args:
            X: Input features (N, 1, 450, T) or (N, 450, T)

        Returns:
            Features (N, embed_dim)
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
                pooled = outputs.mean(dim=1)  # Global average pooling
                features.append(pooled.cpu().numpy())

        return np.concatenate(features)

    @property
    def model_name(self) -> str:
        """Return model name."""
        return f"brain_jepa_{self._model_variant}"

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
                "model_name": self._params.get("model_name", "vit_base"),
                "n_rois": self.n_rois,
                "crop_size": self.crop_size,
            },
        }
        torch.save(state, path)
        print(f"Model saved to {path}")

    @classmethod
    def load(cls, path: str, device: Optional[str] = None) -> "BrainJEPAModel":
        """Load model from disk."""
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required to load BrainJEPAModel")

        state = torch.load(path, map_location="cpu")
        config = state["config"]

        model = cls(
            task_type=config["task_type"],
            num_classes=config["num_classes"],
            model_name=config["model_name"],
            n_rois=config["n_rois"],
            crop_size=config["crop_size"],
            device=device,
        )

        # Build model and load weights
        model._build_model()
        model._encoder.load_state_dict(state["encoder_state"])
        model._head.load_state_dict(state["head_state"])
        model._is_fitted = True

        print(f"Model loaded from {path}")
        return model
