# Start here: today's deep learning lab

*Hands-on deep learning lab. Read this at the start of the session (2 minutes).*

**Today we build an image model live, and you make the product decisions that steer it.** First, a 45-minute tour from a single neuron to a convolutional neural network (CNN). Then we build a model that tags product photos for an online fashion marketplace. By the end, the repository will hold a trained model, a confidence threshold for the human review queue, a stress test on messy photos, and a case study written from the decisions you made.

## The problem

Sellers upload about **10,000 new product photos a day**. The catalog team tags each one by hand with one of 10 categories (T-shirt, trouser, bag, sneaker and so on). A wrong tag puts the listing on the wrong category page: lost sales and angry sellers. The catalog team can review **3,000 photos a day**.

The idea: a model tags the photos it is sure about, and sends the rest to the human review queue.

## 1. Open these three things

| What | Where | Why |
| --- | --- | --- |
| The repository | The link the instructor pastes in chat (github.com/biplob819/dl-pm-lab) | Watch the build happen: every step and every decision becomes a commit |
| Your decision worksheet | `02-decision-worksheet.docx` | Write your prediction and your call before each poll |
| The graph map | `03-graph-map.docx`, or `docs/graph/graph.md` in the repository | See which decision unlocks which build step |

Keep `01-ann-to-cnn-primer.docx` open during the overview. It has the glossary.

## 2. Pick your hat and tell the chat

Same format as the churn lab, with one new hat. Type one of these in chat now, and start every message with it:

- **[CAT]** Catalog operations lead: your team's review queue and its 3,000 photos a day.
- **[FIN]** Finance lead: the cost of wrong tags and of the people who fix them.
- **[DATA]** Data and risk owner: test data, honest numbers, failure on real photos.
- **[PM]** Product lead: the decision and the trade-off.

## 3. What happens at each decision

1. Claude Code finishes a build step and prints the evidence.
2. You write your prediction and your call on the worksheet.
3. A poll opens. Vote; results stay hidden until it closes.
4. One line in chat: your hat and your reason.
5. The instructor decides out loud and records it. On screen you will see `RESULT: PASS` and `Ready to start next`.

## 4. Where to look in the repository while we build

| File | What it shows |
| --- | --- |
| `docs/graph/graph.md` | The build graph: decisions (shaded) and build steps |
| `decisions/product.toml` | Every decision. All start as `TBD`, and you will watch them fill in |
| `docs/decisions.md` | The decision log: what we chose, why, and the strongest objection |
| `src/` | The code Claude Code writes, one script per step |
| `reports/` | The results: model scores, sample photos, the threshold table, the stress test, and at the end the case study |
| The commit history | One commit per step and per decision, in the order we made them |

The instructor pushes after each step. Refresh the page to follow along.

## 5. Optional: run it yourself after class

For learners comfortable with a terminal (Python 3.11 or later). Training runs on a laptop in a few minutes.

```bash
git clone https://github.com/biplob819/dl-pm-lab.git && cd dl-pm-lab
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/data.py              # downloads the photos once (about 30 MB)
python3 harness/node_done.py --next       # what the graph says is ready
```

Then try the take-home in the recap pack: change one decision, rerun the build, and see what moves.

## 6. What you will have at the end

- A repository with every step and decision recorded.
- The case study (`reports/case_study.docx`): results, the model and why, the decisions and their reasons, written from **your** votes.
- The recap pack and a 30-minute take-home.
