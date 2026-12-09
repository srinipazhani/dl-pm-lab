# Standing principles

<!-- Injected into context at session start and on every prompt by the Build Harness hooks. Keep it under 25 lines. Add a rule only with the decision number that settled it. -->

1. Build only the node `node_start.py` says GO for. Nothing builds ahead of a dependency that is not green.
2. Product decisions (D nodes) belong to the owner and the class. Never fill a `TBD` in `decisions/product.toml` yourself.
3. No feature may use data from after its cut-off (D-3). Ask of every feature: would we know this on prediction day?
4. Every model beats a baseline on the metric its decision names (D-0, D-4, D-6), or it does not ship.
5. Failing test first; green only with proof on every dimension. Never bypass a gate or weaken a test.
6. Search `docs/decisions.md` before asking the owner anything; ask only what it leaves open, with your recommendation first.
7. Never push, merge or deploy without the owner's go.
