"""N6.1: the case study is generated from the class's decisions and the live reports."""

import sys

from config import ROOT

sys.path.insert(0, str(ROOT / "tools"))
import case_study  # noqa: E402


def test_case_study_written():
    case_study.main()
    md = case_study.OUT_MD.read_text()
    for heading in case_study.SECTIONS:
        assert f"## {heading}" in md, f"case study is missing section {heading!r}"
    d = case_study.decisions()
    for k in ("D0", "D1", "D2", "D3", "D4", "D5", "D6"):
        text = case_study.label(d, k)
        assert text != "Not decided", f"{k} is not decided, so the case study cannot report it"
        assert text in md, f"the decision log does not show {k}"
    assert case_study.OUT_DOCX.stat().st_size > 10_000
