# Project Rules (`dl-pm-lab`)

## Reproducibility & Data Rules
- **Seed 42:** Use `seed 42` (`config.SEED = 42` / `config.set_seed(42)`) for all splits, training, and stress transforms so anyone can rerun and reproduce the exact numbers.
- **Test set rule:** Never tune on or inspect the test set while building. All model selection, thresholding, and stress testing use validation photos only; the test set is opened once at `N5.2`.
- **Product decisions:** All product decisions live in `decisions/product.toml` and are read via `config.decision(...)`. Any `TBD` decision stops the build; never hardcode or override a decision.

## Build & Harness Rules
- Follow the build graph in `docs/graph/graph.md`: run `node_start.py <node> --mark-building` before editing, and finish with `node_done.py <node>` (never bypass gates).
- Keep `data/` and `models/` out of git (`.gitignore`).
- Pin exact package versions (`pkg==version`) in `requirements.txt` so the environment is easy to rerun.

## Communication
- Provide short summaries of changes, results, and the next ready node.
