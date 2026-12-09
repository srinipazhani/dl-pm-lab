# N4.1: Confidence threshold and confusions

Build node: built by Claude Code behind the gates.

## Problem
The model auto-tags only the photos it is sure about; the threshold sets how many reach humans.

## Scope
src/threshold.py takes the D3 model and, on validation photos, sweeps confidence thresholds: coverage, error among auto-tagged photos, photos sent to humans per day. It also draws the confusion matrix and lists the most common confusions. reports/threshold.json: model, rows [{threshold, coverage, error_auto, to_humans_per_day}], top_confusions [{true, predicted, count}]. Read decided values via config.decision.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.

## Build notes
- `src/threshold.py`: for the D3 model, thresholds [0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99]; each row is `at_threshold(...)` plus `to_humans_per_day = round((1 - coverage) * photos_per_day)`. The 5 largest off-diagonal confusion counts as `top_confusions`; save a labelled confusion matrix to reports/confusion.png. Print the table.
