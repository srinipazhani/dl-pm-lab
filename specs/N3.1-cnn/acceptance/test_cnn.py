"""N3.1: the CNN, and every model compared on the bar from D2."""

import json

import numpy as np

from common import coverage_at_bar
from config import REPORTS_DIR, decision


def test_coverage_at_bar_on_toy_data():
    y = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
    pred = np.array([0, 0, 0, 0, 1, 0, 0, 0, 1, 1])
    conf = np.linspace(0.99, 0.5, 10)
    assert coverage_at_bar(pred, conf, y, 0.0) == (0.4, 0.8267)
    assert coverage_at_bar(pred, conf, y, 0.2)[0] == 0.8


def test_models_compared_on_the_bar():
    c = json.loads((REPORTS_DIR / "compare.json").read_text())
    m = c["models"]
    assert m["cnn"]["val_accuracy"] > m["ann"]["val_accuracy"] > m["logistic"]["val_accuracy"]
    assert c["max_error"] == float(decision("D2", "max_error"))
    for x in m.values():
        assert x["clears_bar"] == (x["coverage_at_bar"] >= c["min_coverage"])
