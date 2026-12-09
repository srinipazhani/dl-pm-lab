"""N4.1: the threshold sweep for the chosen model."""

import json

from config import REPORTS_DIR, decision


def test_threshold_rows():
    r = json.loads((REPORTS_DIR / "threshold.json").read_text())
    assert r["model"] == decision("D3")
    rows = r["rows"]
    cov = [x["coverage"] for x in rows]
    assert cov == sorted(cov, reverse=True)
    per_day = decision("D0", "photos_per_day")
    assert all(x["to_humans_per_day"] == round((1 - x["coverage"]) * per_day) for x in rows)
    assert len(r["top_confusions"]) == 5
    assert (REPORTS_DIR / "confusion.png").exists()
