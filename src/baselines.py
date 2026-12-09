"""N2.1: train logistic regression and ANN baselines and score them on validation photos."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch

from common import per_class, predict
from config import MODELS_DIR, REPORTS_DIR, SEED, decision
from data import splits
from models import n_params, train

BASELINE_EPOCHS = {
    "logistic": 5,
    "ann": 10,
}


def evaluate_baseline(
    name: str,
    x_train: torch.Tensor,
    y_train: torch.Tensor,
    x_val: torch.Tensor,
    y_val_np: np.ndarray,
    epochs: int,
    models_dir: Path = MODELS_DIR,
) -> dict:
    """Train one baseline model, save its weights, and return its validation metrics."""
    model, seconds = train(name, x_train, y_train, epochs=epochs, seed=SEED)
    models_dir.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), models_dir / f"{name}.pt")

    pred, _ = predict(model, x_val)
    val_accuracy = round(float((pred == y_val_np).mean()), 4)
    return {
        "val_accuracy": val_accuracy,
        "params": n_params(model),
        "train_seconds": round(seconds, 2),
        "epochs": epochs,
        "per_class": per_class(pred, y_val_np),
    }


def run_baselines() -> dict:
    """Train both baselines on D1 splits, save weights, and write reports/baselines.json."""
    decision("D0")
    (x_train, y_train), (x_val, y_val) = splits()
    y_val_np = y_val.numpy()

    report: dict = {
        "test_set_used": False,
        "n_train": int(len(y_train)),
        "n_validation": int(len(y_val)),
    }

    for name, epochs in BASELINE_EPOCHS.items():
        metrics = evaluate_baseline(name, x_train, y_train, x_val, y_val_np, epochs=epochs)
        report[name] = metrics
        print(
            f"{name}: val_accuracy={metrics['val_accuracy']:.4f}, "
            f"params={metrics['params']}, train_seconds={metrics['train_seconds']:.2f}s, "
            f"epochs={metrics['epochs']}"
        )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "baselines.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    run_baselines()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
