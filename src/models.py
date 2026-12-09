"""PyTorch models, parameter counting, and the training loop."""

from __future__ import annotations

import time

import torch
import torch.nn as nn

from common import device, messy, set_seed


class Logistic(nn.Module):
    """Multinomial logistic regression on flattened 28x28 grayscale images."""

    def __init__(self) -> None:
        super().__init__()
        self.net = nn.Sequential(nn.Flatten(), nn.Linear(28 * 28, 10))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class ANN(nn.Module):
    """Two-hidden-layer fully connected network (784 -> 256 -> 128 -> 10, ReLU)."""

    def __init__(self) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Flatten(),
            nn.Linear(28 * 28, 256),
            nn.ReLU(),
            nn.Linear(256, 128),
            nn.ReLU(),
            nn.Linear(128, 10),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


MODELS: dict[str, type[nn.Module]] = {
    "logistic": Logistic,
    "ann": ANN,
}


def n_params(model: nn.Module) -> int:
    """Return the total number of trainable parameters in `model`."""
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def train(
    name: str,
    x: torch.Tensor,
    y: torch.Tensor,
    epochs: int,
    seed: int = 42,
    augment: bool = False,
    batch: int = 128,
    lr: float = 1e-3,
) -> tuple[nn.Module, float]:
    """Train `MODELS[name]` with Adam and cross-entropy on `device()`; return `(model, seconds)`."""
    if name not in MODELS:
        raise ValueError(f"Unknown model {name!r}; expected one of {sorted(MODELS)}")

    set_seed(seed)
    dev = device()
    model = MODELS[name]().to(dev)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.CrossEntropyLoss()
    g = torch.Generator().manual_seed(seed)

    n = len(x)
    t0 = time.perf_counter()
    model.train()
    for epoch in range(epochs):
        x_ep = x
        if augment:
            x_ep = x.clone()
            half = torch.randperm(n, generator=g)[: n // 2]
            if len(half) > 0:
                x_ep[half] = messy(x[half], seed + 1000 + epoch)
        perm = torch.randperm(n, generator=g)
        for start in range(0, n, batch):
            idx = perm[start : start + batch]
            xb = x_ep[idx].to(dev)
            yb = y[idx].to(dev)
            optimizer.zero_grad()
            loss = criterion(model(xb), yb)
            loss.backward()
            optimizer.step()

    elapsed = time.perf_counter() - t0
    return model, elapsed
