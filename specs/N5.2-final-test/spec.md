# N5.2: Act on D5, then open the test set once

Build node: built by Claude Code behind the gates.

## Problem
The test set is opened once, at the end, for the model we would ship.

## Scope
src/final.py acts on the D5 decision (for retraining: the D3 model trained again with seeded random shifts, rotations and lighting changes), scores it on clean and changed validation photos, then opens the test set once and scores clean and changed test photos at the D4 threshold. reports/final.json: augmented {clean, messy}, test {clean, messy} each {accuracy, coverage, error_auto}, test_set_used. Read decided values via config.decision.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.

## Build notes
- `src/final.py`: if D5 is retrain_with_augmentation, `train(D3 model, ..., 10 epochs, augment=True)` and save models/<name>_aug.pt; for any other D5 choice (a process change), reload the current model; for humans_review_all use threshold 1.01, so nothing is auto-tagged. Then open the test set (the only script that does): report validation and test, each clean and messy (`messy(test, seed=8)`), with `test_set_used: true`.
