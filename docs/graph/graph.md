# Build graph: auto-tagging seller photos

Source of truth for node dependencies. A node may start only when every node in its `Depends on` cell is green (all its rows in `catalog.tsv` are green). No cycles.

There are two kinds of node:

- **D nodes are product decisions.** The PM and the class make them. A D node goes green when its value is written in `decisions/product.toml` with a rationale and its test passes. Until then, every build node below it gets NO-GO from `node_start.py`.
- **W and N nodes are build steps.** Claude Code builds them. Each one goes green only through `node_converge.py`, with a test cited as proof.

Numbering: decision D-*k* in `docs/decisions.md` = node `Dk.1` here = table `[Dk]` in `decisions/product.toml`.

```mermaid
flowchart TD
  D0_1["D0.1 What do we<br/>build first?"]:::dec
  D0_1 --> W0_1["W0.1 Workspace and rules"]
  W0_1 --> N1_1["N1.1 Get and profile<br/>the photos"]
  N1_1 --> D1_1["D1.1 Keep the test honest"]:::dec
  D1_1 --> N2_1["N2.1 Baselines:<br/>logistic + ANN"]
  N2_1 --> D2_1["D2.1 Set the bar<br/>before results"]:::dec
  D2_1 --> N3_1["N3.1 A CNN, compared<br/>on the bar"]
  N3_1 --> D3_1["D3.1 Which model<br/>goes forward?"]:::dec
  D3_1 --> N4_1["N4.1 Threshold<br/>and confusions"]
  N4_1 --> D4_1["D4.1 Where do we set<br/>the threshold?"]:::dec
  D4_1 --> N5_1["N5.1 Real seller photos"]
  N5_1 --> D5_1["D5.1 What now?"]:::dec
  D5_1 --> N5_2["N5.2 Act on D5,<br/>open the test set once"]
  N5_2 --> D6_1["D6.1 Launch?"]:::dec
  D6_1 --> N6_1["N6.1 Case study, live"]
  classDef dec fill:#fde68a,stroke:#b45309,color:#111
```

| Node | Title | Depends on | Verified by | Deliverable |
| --- | --- | --- | --- | --- |
| **D0.1** | What do we build first? | — | test_decisions | `[D0]`: what to build first, photos per day, review capacity per day |
| **W0.1** | Workspace and rules | D0.1 | node_converge | CLAUDE.md rules, pinned `requirements.txt`, `.gitignore`, README with the decision |
| **N1.1** | Get and profile the photos | W0.1 | node_converge | `src/data.py`, `reports/profile.json`, `reports/sample_grid.png` |
| **D1.1** | How do we keep the test honest? | N1.1 | test_decisions | `[D1]`: how the 70,000 photos are used while we build and when the test set is opened |
| **N2.1** | Baselines: logistic regression and an ANN | D1.1 | node_converge | `src/baselines.py`, `reports/baselines.json`, `models/ann.pt` |
| **D2.1** | Set the bar before results | N2.1 | test_decisions | `[D2]`: the metric and the pass mark a model must meet before it may auto-tag |
| **N3.1** | A CNN, compared on the bar | D2.1 | node_converge | `src/cnn.py`, `reports/cnn.json`, `reports/compare.json`, `models/cnn.pt` |
| **D3.1** | Which model goes forward? | N3.1 | test_decisions | `[D3]`: the model the rest of the build uses |
| **N4.1** | Confidence threshold and confusions | D3.1 | node_converge | `src/threshold.py`, `reports/threshold.json`, `reports/confusion.png` |
| **D4.1** | Where do we set the threshold? | N4.1 | test_decisions | `[D4]`: the confidence threshold for auto-tagging |
| **N5.1** | Real seller photos (stress test) | D4.1 | node_converge | `src/robustness.py`, `reports/robustness.json`, `reports/messy_examples.png` |
| **D5.1** | The stress test result. What now? | N5.1 | test_decisions | `[D5]`: the response to the stress test |
| **N5.2** | Act on D5, then open the test set once | D5.1 | node_converge | `src/final.py`, `reports/final.json`, `models/cnn_aug.pt` |
| **D6.1** | Launch? | N5.2 | test_decisions | `[D6]`: the launch decision and the drift alert |
| **N6.1** | Case study, generated live | D6.1 | node_converge | `tools/case_study.py` writes `reports/case_study.md` and `reports/case_study.docx` |

## Why this shape

- **The decisions are the critical path.** Every build node after N1.1 waits on a product decision.
- **The bar comes before the CNN.** D2.1 sits between the baselines and the CNN, so the pass mark is fixed before the deeper model's results are seen.
- **The test set is opened once.** Every node before N5.2 works on validation photos only (D-1).
