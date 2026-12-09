# Graph map: how the build is wired

The whole build is a **graph of nodes**, the same format as the churn lab. An arrow means "cannot start until this is done".

- **D nodes (the shaded boxes) are product decisions.** You make them.
- **W and N nodes are build steps.** Claude Code builds them, and each one only counts as done when its tests pass.
- **The last node, N6.1, writes the case study** from your decisions and the results.

```mermaid
flowchart TB
  subgraph R1[" "]
    direction LR
    D0["D0 What do we build first?<br/>10,000 photos a day, 3,000 reviews"]:::dec --> W0["W0.1 Repo + rules<br/>for the AI"] --> N1["N1.1 Get + profile<br/>the photos"] --> D1["D1 How do we keep<br/>the test honest?"]:::dec --> N2["N2.1 Baselines: logistic<br/>regression and an ANN"]
  end
  subgraph R2[" "]
    direction LR
    D2["D2 Set the bar<br/>before results"]:::dec --> N3["N3.1 A CNN, compared<br/>on the bar"] --> D3["D3 Which model<br/>goes forward?"]:::dec --> N4["N4.1 Confidence threshold<br/>+ confusions"] --> D4["D4 Where do we set<br/>the threshold?"]:::dec
  end
  subgraph R3[" "]
    direction LR
    N5["N5.1 Real seller photos:<br/>stress test"] --> D5["D5 Messy photos:<br/>what now?"]:::dec --> N52["N5.2 Act on D5, then open<br/>the test set once"] --> D6["D6 Launch?"]:::dec --> N6["N6.1 Case study from<br/>your decisions"]
  end
  R1 --> R2
  R2 --> R3
  classDef dec fill:#fde68a,stroke:#b45309,color:#111
  style R1 fill:none,stroke:none
  style R2 fill:none,stroke:none
  style R3 fill:none,stroke:none
```

## What each node unlocks

| Node | What it is | What it unlocks |
| --- | --- | --- |
| D0 | What to build first, and the daily numbers | Setting up the repository |
| W0.1 | Repository and the rules Claude Code must follow | Getting the data |
| N1.1 | Download the 70,000 photos and count each category | D1 |
| D1 | How we keep the final score honest | The first models |
| N2.1 | Two simple models: logistic regression and a plain ANN | D2 |
| D2 | The bar a model must clear, set before we see the best results | The CNN and the comparison |
| N3.1 | A CNN, and all three models measured against the bar | D3 |
| D3 | Which model goes forward | The threshold table |
| N4.1 | How many photos the model tags, and how many it gets wrong, at each confidence level | D4 |
| D4 | The confidence threshold | The stress test |
| N5.1 | The model on shifted, rotated and darker photos, like real seller uploads | D5 |
| D5 | What to do about messy photos | The final run |
| N5.2 | Carry out D5, then the one look at the test set | D6 |
| D6 | Launch or not, and the early warning to watch | The case study |
| N6.1 | The case study, written from your votes and the results | The end |

## How to read the screen

| You will see | It means |
| --- | --- |
| `DO NOT START: … dependency D2.1 is spec` | A build step is blocked because a decision above it has not been made. |
| `Recorded D2: …` | The class's decision is written into `decisions/product.toml`, which the code reads. |
| `RESULT: PASS` | Every gate passed: style checks, tests, proofs, no secrets, records. |
| `Ready to start next: N3.1` | The graph has unlocked the next step. |

## Three questions to keep asking

1. **Why does the bar (D2) come before the CNN (N3.1)?** What changes if we set it after we have seen the best number?
2. **Who owns the 3,000?** Find the one node where the review capacity lives (D0), and trace everything downstream of it.
3. **What would a real seller photo look like?** Keep it in mind until N5.1.
