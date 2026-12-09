# N1.1: Get and profile the photos

Build node: built by Claude Code behind the gates.

## Problem
Nobody should model photos they have not looked at.

## Scope
src/data.py downloads Fashion-MNIST with torchvision into data/raw and writes reports/profile.json (n_train, n_test, classes, per_class_train, image_shape) and reports/sample_grid.png (examples of each class). It does not train anything.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.

## Build notes
- `src/common.py` is provided: `CLASSES`, `load_split(data_dir, train)`, `train_val_split(x, y, validation_size, seed)`, `predict`, `at_threshold`, `coverage_at_bar`, `per_class`, `messy`, `set_seed`, `device`. Read it first; do not change it.
- `src/data.py`: `profile()` returns the profile.json keys (load the test set only to count it); `sample_grid(path)` saves 8 photos per category; `splits()` reads D1 and returns `(train, validation)` from the 60,000 training photos; it raises SystemExit for any D1 choice other than validation_split. Running the script writes reports/profile.json and reports/sample_grid.png and prints one line.
