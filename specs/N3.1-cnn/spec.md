# N3.1: A CNN, compared on the bar

Build node: built by Claude Code behind the gates.

## Problem
A convolutional network costs more to train; the bar decides whether that buys anything.

## Scope
src/cnn.py trains a small convolutional network with PyTorch, seed 42, on the same photos as N2.1, then compares all three models on the D2 bar. reports/cnn.json: val_accuracy, params, train_seconds, per_class. reports/compare.json: max_error, min_coverage, models {logistic, ann, cnn: val_accuracy, params, train_seconds, coverage_at_bar, threshold_at_bar}. Read decided values via config.decision.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.

## Build notes
- Add `CNN` to `src/models.py`: Conv(1->32, 3x3, padding 1), ReLU, MaxPool 2; Conv(32->64, 3x3, padding 1), ReLU, MaxPool 2; Flatten, Dropout 0.25, Dense 3136->128, ReLU, Dropout 0.25, Dense 128->10. Register it in `MODELS`.
- `src/cnn.py`: `load(name)` reloads models/<name>.pt. Train the CNN 8 epochs, save models/cnn.pt. For each model, `coverage_at_bar(pred, conf, y, max_error)` from common.py on the validation photos. `min_coverage = 1 - review_capacity_per_day / photos_per_day` (D0). `clears_bar = coverage_at_bar >= min_coverage` (a JSON bool). Whatever D2 says, compare on coverage at D2 max_error and also report accuracy.
