"""N1.1: the photos are downloaded and profiled, and only two scripts may open the test set."""

import json
import re

from config import REPORTS_DIR, ROOT


def test_profile_report():
    p = json.loads((REPORTS_DIR / "profile.json").read_text())
    assert p["n_train"] == 60000 and p["n_test"] == 10000
    assert len(p["classes"]) == 10 and sum(p["per_class_train"].values()) == 60000
    assert p["image_shape"] == [28, 28]
    assert (REPORTS_DIR / "sample_grid.png").stat().st_size > 10_000


def test_only_final_opens_the_test_set():
    users = {f.name for f in (ROOT / "src").glob("*.py") if re.search(r"train\s*=\s*False", f.read_text())}
    assert users <= {"data.py", "final.py"}, users
