# Decisions

<!-- One entry per decision, newest last. D-0 to D-6 are the product decisions, one per D node in docs/graph/graph.md and one table in decisions/product.toml. Engineering decisions start at D-7. Never reuse a number. -->

## D-0: What do we build first to auto-tag 10,000 seller photos a day?

**Date:** 2026-12-07 · **Decided by:** owner with the class (poll) · **Node:** D0.1

**Decision:** options = baseline_first | cnn_first | buy_vision_api | keep_humans_only, choice = baseline_first, photos_per_day = 10000, review_capacity_per_day = 3000
**Why:** Start with baseline_first so we know where to start and can decide next steps accordingly.
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)

## D-1: How do we keep the test score honest while we build?

**Date:** 2026-12-09 · **Decided by:** owner with the class (class vote 2026-12-09) · **Node:** D1.1

**Decision:** options = validation_split | tune_on_test, choice = validation_split, validation_size = 10000
**Why:** Hold out 10,000 validation photos from the 60,000 training set for model selection, tuning, and stress testing so the 10,000-photo test set stays untouched until N5.2.
**Strongest argument against:** (from the minority view in class)
**Reopen if:** (agreed in class)
