"""N5.1: the stress test on seller-style photos."""

import json

from config import REPORTS_DIR, decision


def test_stress_report():
    r = json.loads((REPORTS_DIR / "robustness.json").read_text())
    assert r["threshold"] == float(decision("D4", "threshold"))
    assert r["messy"]["accuracy"] < r["clean"]["accuracy"]
    assert (REPORTS_DIR / "messy_examples.png").exists()
