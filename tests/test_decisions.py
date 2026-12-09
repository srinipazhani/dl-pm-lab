"""Decision nodes D0.1-D6.1: each product decision is made, explained, and one the code supports.

A decision is due once its node is building or green in docs/graph/catalog.tsv. A due
decision left as "TBD" fails its test, so its node cannot go green and every build
node that depends on it gets NO-GO from node_start.py. A decision that is not due yet
may be TBD, but if it has a value, that value must still be valid.
"""

import csv

import pytest

from config import ROOT, UNDECIDED, DecisionPending, decision, load_decisions


def _due(node: str) -> bool:
    with (ROOT / "docs" / "graph" / "catalog.tsv").open() as f:
        statuses = {r["status"] for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE) if r["node"] == f"{node}.1"}
    return bool(statuses & {"building", "green"})


ALLOWED = {
    "D0": {"baseline_first", "cnn_first", "buy_vision_api", "keep_humans_only"},
    "D1": {"validation_split"},
    "D2": {"error_on_auto_tagged", "overall_accuracy"},
    "D3": {"cnn", "ann", "logistic"},
    "D4": {"confidence_threshold"},
    "D5": {"retrain_with_augmentation", "ship_as_is", "photo_guidelines_only", "humans_review_all"},
    "D6": {"launch_with_review_queue", "full_auto", "pilot_one_category", "do_not_launch"},
}


def _check(node) -> bool:
    """Return True when the decision is made (and valid); False when it is open and not yet due."""
    entry = load_decisions()[node]
    if entry["choice"] == UNDECIDED:
        assert not _due(node), f"{node} is due and still open: {entry['question']} Vote, then record it."
        return False
    assert entry["choice"] in ALLOWED[node], f"{node}={entry['choice']!r} is not an option the build supports"
    assert len(entry.get("rationale", "")) >= 20, f"{node} needs a written rationale"
    assert entry.get("decided_by"), f"{node} needs decided_by"
    return True


def test_d0_build_order_and_capacity_decided():
    if _check("D0"):
        photos, capacity = int(decision("D0", "photos_per_day")), int(decision("D0", "review_capacity_per_day"))
        assert 0 < capacity <= photos


def test_d1_test_set_rule_decided():
    if _check("D1"):
        assert 0 < int(decision("D1", "validation_size")) < 60000


def test_d2_bar_decided():
    if _check("D2") and decision("D2") == "error_on_auto_tagged":
        assert 0 < float(decision("D2", "max_error")) <= 0.1


def test_d3_model_decided():
    _check("D3")


def test_d4_threshold_decided():
    if _check("D4"):
        assert 0 < float(decision("D4", "threshold")) < 1


def test_d5_stress_response_decided():
    _check("D5")


def test_d6_launch_decided():
    if _check("D6"):
        assert 0 < float(decision("D6", "alert_review_share")) < 1


def test_open_decision_stops_the_build(tmp_path):
    f = tmp_path / "product.toml"
    f.write_text('[D3]\nquestion = "Which model?"\nchoice = "TBD"\n')
    with pytest.raises(DecisionPending, match="D3.choice is not made yet"):
        decision("D3", path=f)
