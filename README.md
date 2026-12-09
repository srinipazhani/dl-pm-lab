# dl-pm-lab: auto-tagging seller photos

A hands-on deep learning lab for product managers, built live with Claude Code behind a build graph in which **every product decision is a gate**.

## The problem

An online fashion marketplace receives about **10,000 new product photos a day** from sellers. The catalog team tags each one with one of 10 categories by hand, and a wrong tag puts the listing on the wrong category page. The team can review **3,000 photos a day**.

The goal: a neural network auto-tags the photos it is sure about, and sends the rest to the human review queue, without overloading the team or mis-tagging listings.

Data: [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) (Zalando Research, MIT licence): 70,000 greyscale 28x28 product photos in 10 categories.

## How the build works

- **D0 decision (`baseline_first`):** Start with simple baseline models before building a CNN, sized for **10,000 photos/day** and **3,000 photos/day** human review capacity.
- `docs/graph/graph.md` is the build graph. Shaded nodes are product decisions made by the class; the others are build steps.
- `decisions/product.toml` holds every decision. All start as `TBD`, and the code stops until each one is made.
- `docs/decisions.md` records why each decision was made and the strongest objection.
- `reports/` holds the results, and at the end the case study (`reports/case_study.docx`).

## Run it yourself

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
python3 harness/node_done.py --next      # what the graph says is ready
```

Python 3.11 or later. Training runs on a laptop CPU or Apple GPU in a few minutes.
