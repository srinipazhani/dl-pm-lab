"""N2.1: two baselines, scored on validation photos only."""

import json

from config import REPORTS_DIR


def _r():
    return json.loads((REPORTS_DIR / "baselines.json").read_text())


def test_baseline_scores():
    r = _r()
    assert 0.8 < r["logistic"]["val_accuracy"] < r["ann"]["val_accuracy"]
    assert r["ann"]["params"] > r["logistic"]["params"]


def test_test_set_untouched():
    r = _r()
    assert r["test_set_used"] is False
    assert r["n_train"] + r["n_validation"] == 60000
