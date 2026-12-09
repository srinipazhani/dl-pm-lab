"""N5.2: act on D5, then the test set, opened once."""

import json

from config import REPORTS_DIR, decision


def _r():
    return json.loads((REPORTS_DIR / "final.json").read_text())


def test_augmentation_recovers():
    r, before = _r(), json.loads((REPORTS_DIR / "robustness.json").read_text())
    assert r["choice"] == decision("D5")
    gain = r["validation"]["messy"]["accuracy"] - before["messy"]["accuracy"]
    if r["choice"] == "retrain_with_augmentation":
        assert gain > 0.1
        assert r["validation"]["clean"]["accuracy"] > before["clean"]["accuracy"] - 0.02
    else:
        assert abs(gain) < 1e-9


def test_test_set_opened_once():
    r = _r()
    assert r["test_set_used"] is True
    for k in ("clean", "messy"):
        assert 0 < r["test"][k]["accuracy"] <= 1
