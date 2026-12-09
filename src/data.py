"""N1.1: download Fashion-MNIST, profile the dataset, and serve the D1 split."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import torch  # noqa: E402

from common import CLASSES, load_split, set_seed, train_val_split  # noqa: E402
from config import DATA_DIR, REPORTS_DIR, SEED, decision  # noqa: E402


def profile() -> dict:
    """Return summary counts, classes, class balance, and image shape (test set loaded only to count)."""
    x_train, y_train = load_split(DATA_DIR, train=True)
    _, y_test = load_split(DATA_DIR, train=False)
    return {
        "n_train": int(len(y_train)),
        "n_test": int(len(y_test)),
        "classes": list(CLASSES),
        "per_class_train": {name: int((y_train == idx).sum().item()) for idx, name in enumerate(CLASSES)},
        "image_shape": [int(d) for d in x_train.shape[-2:]],
    }


def sample_grid(path: Path = REPORTS_DIR / "sample_grid.png", per_class: int = 8) -> Path:
    """Save a grid of `per_class` sample photos per category."""
    set_seed(SEED)
    x_train, y_train = load_split(DATA_DIR, train=True)
    g = torch.Generator().manual_seed(SEED)

    fig, axes = plt.subplots(len(CLASSES), per_class, figsize=(per_class * 1.1, len(CLASSES) * 1.1))
    for row, name in enumerate(CLASSES):
        idx = torch.nonzero(y_train == row, as_tuple=False).squeeze(1)
        pick = idx[torch.randperm(len(idx), generator=g)[:per_class]]
        for col in range(per_class):
            ax = axes[row, col]
            ax.imshow(x_train[pick[col], 0].numpy(), cmap="gray")
            ax.set_xticks([])
            ax.set_yticks([])
            if col == 0:
                ax.set_ylabel(name, rotation=0, ha="right", va="center", fontsize=8)

    fig.suptitle("Fashion-MNIST samples (8 per class)", fontsize=11)
    fig.tight_layout(rect=(0.08, 0, 1, 0.97))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def splits() -> tuple[tuple[torch.Tensor, torch.Tensor], tuple[torch.Tensor, torch.Tensor]]:
    """Return (train, validation) tensors from the 60,000 training photos per D1."""
    choice = decision("D1")
    if choice != "validation_split":
        raise SystemExit(f"Unsupported D1.choice={choice!r}; only 'validation_split' keeps the test set honest.")
    validation_size = int(decision("D1", "validation_size"))
    x_train, y_train = load_split(DATA_DIR, train=True)
    return train_val_split(x_train, y_train, validation_size=validation_size, seed=SEED)


def main() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    p = profile()
    (REPORTS_DIR / "profile.json").write_text(json.dumps(p, indent=2) + "\n", encoding="utf-8")
    grid_path = sample_grid(REPORTS_DIR / "sample_grid.png")
    print(
        f"Profiled Fashion-MNIST: n_train={p['n_train']}, n_test={p['n_test']}, "
        f"classes={len(p['classes'])}, shape={p['image_shape']}, grid={grid_path.name}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
