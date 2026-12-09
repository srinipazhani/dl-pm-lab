# N2.1: Baselines: logistic regression and an ANN

Build node: built by Claude Code behind the gates.

## Problem
A deep model is worth its cost only against simpler models measured the same way.

## Scope
src/baselines.py trains a logistic regression on the pixels and a fully connected neural network (ANN) with PyTorch, seed 42, on the training photos the D1 decision allows, and scores them on the validation photos. reports/baselines.json: test_set_used, logistic {val_accuracy, params, train_seconds}, ann {val_accuracy, params, train_seconds, per_class}. Read decided values via config.decision.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.

## Build notes
- `src/models.py`: `Logistic` (one linear layer on the 784 pixels), `ANN` (784 -> 256 -> 128 -> 10, ReLU), `MODELS = {"logistic": ..., "ann": ...}`, `n_params(model)`, and `train(name, x, y, epochs, seed=42, augment=False, batch=128, lr=1e-3)` -> `(model, seconds)` using Adam and cross-entropy on `device()`. With `augment=True`, each epoch replaces a random half of the photos with `messy(x, seed + 1000 + epoch)`.
- `src/baselines.py`: logistic 5 epochs, ANN 10 epochs, on `data.splits()`; saves models/<name>.pt; writes reports/baselines.json with `test_set_used: false`, `n_train`, `n_validation`, and per model `val_accuracy`, `params`, `train_seconds`, `epochs`, `per_class`. Prints one line per model.
