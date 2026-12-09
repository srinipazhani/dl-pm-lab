# N5.1: Real seller photos (stress test)

Build node: built by Claude Code behind the gates.

## Problem
Studio photos are centred and evenly lit; photos from sellers' phones are not.

## Scope
src/robustness.py applies seeded shifts, rotations and lighting changes to the validation photos to imitate seller uploads, and scores the D3 model at the D4 threshold on clean and changed photos. reports/robustness.json: threshold, clean {accuracy, coverage, error_auto}, messy {accuracy, coverage, error_auto}, transforms. reports/messy_examples.png shows examples. Read decided values via config.decision.

## Design
See docs/graph/graph.md for dependencies and docs/decisions.md for the reasoning.

## Build notes
- `src/robustness.py`: `score(model, x, y, threshold)` -> accuracy, coverage, error_auto. Use the D3 model and the D4 threshold on the validation photos and on `messy(validation, seed=7)`. Save 8 studio vs seller-style pairs to reports/messy_examples.png. Write `transforms` as a sentence (see the docstring of `messy`). Print one line for clean and one for messy, including photos to people per day.
