"""Provided toolkit for the DL lab: the photos as tensors, the split, scoring at a confidence threshold, and the seller-photo transform.

The models and the training loop live in src/models.py, which is built in class."""

from __future__ import annotations

import math

import numpy as np
import torch
import torch.nn.functional as F
from torchvision import datasets

CLASSES = ["T-shirt/top", "Trouser", "Pullover", "Dress", "Coat", "Sandal", "Shirt", "Sneaker", "Bag", "Ankle boot"]


def set_seed(seed: int = 42) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def device() -> torch.device:
    return torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def load_split(data_dir, train: bool) -> tuple[torch.Tensor, torch.Tensor]:
    """Images as float tensors in [0, 1], shape (n, 1, 28, 28), and integer labels."""
    ds = datasets.FashionMNIST(str(data_dir), train=train, download=True)
    x = ds.data.float().div(255).unsqueeze(1)
    return x, ds.targets.clone()


def train_val_split(x, y, validation_size: int, seed: int = 42):
    g = torch.Generator().manual_seed(seed)
    idx = torch.randperm(len(x), generator=g)
    val, tr = idx[:validation_size], idx[validation_size:]
    return (x[tr], y[tr]), (x[val], y[val])


def messy(x: torch.Tensor, seed: int) -> torch.Tensor:
    """Make studio photos look like seller photos: a random tilt (up to 15 degrees), off-centre (up to 15%),
    zoom (85-110%) and darker lighting (60-100% brightness). Same seed, same photos."""
    g = torch.Generator().manual_seed(seed)
    n = len(x)
    ang = (torch.rand(n, generator=g) * 2 - 1) * math.radians(15)
    scale = 0.85 + torch.rand(n, generator=g) * 0.25
    tx, ty = (torch.rand(2, n, generator=g) * 2 - 1) * 0.3
    bright = 0.6 + torch.rand(n, generator=g) * 0.4
    cos, sin = torch.cos(ang) / scale, torch.sin(ang) / scale
    theta = torch.stack([torch.stack([cos, -sin, tx], 1), torch.stack([sin, cos, ty], 1)], 1).to(x.device)
    grid = F.affine_grid(theta, list(x.shape), align_corners=False)
    out = F.grid_sample(x, grid, align_corners=False, padding_mode="zeros")
    return out * bright.to(x.device).view(-1, 1, 1, 1)


@torch.no_grad()
def predict(model, x, batch: int = 2048) -> tuple[np.ndarray, np.ndarray]:
    """Predicted class and confidence (the top softmax probability) for every photo."""
    model.eval()
    dev = next(model.parameters()).device
    probs = torch.cat([F.softmax(model(x[i : i + batch].to(dev)), 1).cpu() for i in range(0, len(x), batch)])
    conf, pred = probs.max(1)
    return pred.numpy(), conf.numpy()


def at_threshold(pred, conf, y, threshold: float) -> dict:
    """Photos at or above the threshold are auto-tagged; the rest go to people."""
    y = np.asarray(y)
    auto = conf >= threshold
    coverage = float(auto.mean())
    error = float((pred[auto] != y[auto]).mean()) if auto.any() else 0.0
    return {"coverage": round(coverage, 4), "error_auto": round(error, 4)}


def coverage_at_bar(pred, conf, y, max_error: float) -> tuple[float, float]:
    """The largest share of photos we can auto-tag (most confident first) while the error among them stays within max_error.
    Returns (coverage, the confidence threshold that achieves it)."""
    y = np.asarray(y)
    order = np.argsort(-conf, kind="stable")
    wrong = (pred[order] != y[order]).astype(float)
    err = np.cumsum(wrong) / np.arange(1, len(wrong) + 1)
    ok = np.nonzero(err <= max_error)[0]
    if len(ok) == 0:
        return 0.0, 1.0
    k = ok[-1]
    return round(float((k + 1) / len(y)), 4), round(float(conf[order][k]), 4)


def per_class(pred, y) -> dict:
    y = np.asarray(y)
    return {c: round(float((pred[y == i] == i).mean()), 4) for i, c in enumerate(CLASSES)}
