#!/usr/bin/env python3
"""N6.1: write the case study for the company from what the class actually decided and built.

Reads only outputs, never model code:
  decisions/product.toml   the class's decisions, rationales and votes
  docs/decisions.md        the strongest objection recorded for each decision
  reports/*.json, *.png    the results of the live run

Writes reports/case_study.md and reports/case_study.docx. A missing report shows as "not run".

Usage: .venv/bin/python tools/case_study.py
"""

from __future__ import annotations

import datetime as dt
import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
OUT_MD = REPORTS / "case_study.md"
OUT_DOCX = REPORTS / "case_study.docx"

SECTIONS = [
    "1. Summary", "2. Business problem", "3. Data", "4. How a CNN works", "5. How we trained",
    "6. Baselines against the CNN", "7. Threshold and the review queue", "8. Stress test: seller photos",
    "9. Final test", "10. Decision log", "11. Business impact",
]

LABELS = {
    "D0": {"baseline_first": "Start with simple baselines", "cnn_first": "Go straight to a CNN",
           "buy_vision_api": "Buy a vision API", "keep_humans_only": "Keep tagging by hand"},
    "D1": {"validation_split": "Hold out validation photos; open the test set once at the end",
           "tune_on_test": "Tune on the test set"},
    "D2": {"error_on_auto_tagged": "Error among auto-tagged photos", "overall_accuracy": "Overall accuracy"},
    "D3": {"cnn": "The CNN", "ann": "The ANN (fully connected network)", "logistic": "Logistic regression"},
    "D4": {"confidence_threshold": "Confidence threshold"},
    "D5": {"retrain_with_augmentation": "Retrain with augmented photos", "ship_as_is": "Ship as is",
           "photo_guidelines_only": "Photo guidelines for sellers only", "humans_review_all": "Humans review every photo"},
    "D6": {"launch_with_review_queue": "Launch with a human review queue", "full_auto": "Fully automatic",
           "pilot_one_category": "Pilot on one category", "do_not_launch": "Do not launch"},
}
QUESTIONS = {
    "D0": "What do we build first?", "D1": "How do we keep the test honest?", "D2": "What bar must a model meet?",
    "D3": "Which model goes forward?", "D4": "Where is the confidence threshold?", "D5": "What do we do about seller photos?",
    "D6": "Do we launch?",
}
NOT_RUN = "not run"


# ---------- inputs ----------
def load(name: str) -> dict:
    p = REPORTS / name
    return json.loads(p.read_text()) if p.exists() else {}


def decisions() -> dict:
    return tomllib.loads((ROOT / "decisions" / "product.toml").read_text())


def objections() -> dict[str, str]:
    p = ROOT / "docs" / "decisions.md"
    out: dict[str, str] = {}
    if not p.exists():
        return out
    for sec in re.split(r"(?m)^(?=## D-\d+:)", p.read_text())[1:]:
        k = re.match(r"## D-(\d+):", sec).group(1)
        m = re.search(r"\*\*Strongest argument against:\*\*\s*(.+)", sec)
        if m and not m.group(1).startswith("("):
            out[f"D{k}"] = m.group(1).strip()
    return out


def val(d: dict, k: str, key: str, default=None):
    v = d.get(k, {}).get(key, "TBD")
    return default if v in ("TBD", "") else v


def label(d: dict, k: str) -> str:
    c = val(d, k, "choice")
    if c is None:
        return "Not decided"
    text = LABELS.get(k, {}).get(c, str(c))
    if k == "D0" and val(d, k, "review_capacity_per_day"):
        text += f"; {int(val(d, k, 'photos_per_day', 0)):,} photos a day, review capacity {int(val(d, k, 'review_capacity_per_day')):,}"
    if k == "D1" and val(d, k, "validation_size"):
        text += f" ({int(val(d, k, 'validation_size')):,} validation photos)"
    if k == "D2" and c == "error_on_auto_tagged" and val(d, k, "max_error"):
        text += f", at most {float(val(d, k, 'max_error')):.0%}"
    if k == "D4" and val(d, k, "threshold"):
        text = f"Auto-tag when the model is at least {float(val(d, k, 'threshold')):.0%} confident"
    if k == "D6" and val(d, k, "alert_review_share"):
        text += f"; alert when more than {float(val(d, k, 'alert_review_share')):.0%} of a day's photos go to humans"
    return text


def pct(x, digits: int = 1) -> str:
    return NOT_RUN if x is None else f"{float(x) * 100:.{digits}f}%"


def num(x) -> str:
    return NOT_RUN if x is None else f"{int(round(float(x))):,}"


def secs(x) -> str:
    return NOT_RUN if x is None else f"{float(x):.0f} s"


def img(b: list, name: str, caption: str) -> None:
    p = REPORTS / name
    if p.exists():
        b.append(("img", p, caption))
    else:
        b.append(("p", f"{caption}: {NOT_RUN}."))


# ---------- document model: list of blocks, rendered to Markdown and Word ----------
def build() -> list[tuple]:
    d, obj = decisions(), objections()
    prof, base, cnn, comp = load("profile.json"), load("baselines.json"), load("cnn.json"), load("compare.json")
    thr, rob, fin = load("threshold.json"), load("robustness.json"), load("final.json")
    photos = int(val(d, "D0", "photos_per_day", 10000))
    capacity = int(val(d, "D0", "review_capacity_per_day", 3000))
    threshold = val(d, "D4", "threshold")
    test = fin.get("test", {})
    tc, tm = test.get("clean", {}), test.get("messy", {})
    b: list[tuple] = []

    b.append(("title", "Case study: auto-tagging seller photos with a neural network"))
    b.append(("note", f"Deep learning for a fashion marketplace's catalog team. Generated on {dt.date.today():%d %B %Y} "
                      "from the decisions the class made and the models it built in the live session."))

    # 1. Summary
    b.append(("h1", SECTIONS[0]))
    if tc:
        auto = tc.get("coverage", 0) * photos
        b.append(("lead", f"{label(d, 'D6')}. {label(d, 'D3')} auto-tags about {num(auto)} of {photos:,} photos a day "
                          f"with {pct(tc.get('error_auto'))} wrong tags; about {num(photos - auto)} go to the catalog team "
                          f"(capacity {capacity:,})."))
    else:
        b.append(("lead", f"The final test has {NOT_RUN}. Decisions so far: {label(d, 'D3')}; {label(d, 'D6')}."))
    rows = [
        ["Which model goes forward?", label(d, "D3")],
        ["How sure must it be to auto-tag?", label(d, "D4") if threshold else "Not decided"],
        ["Final test, studio photos", f"accuracy {pct(tc.get('accuracy'))}, auto-tagged {pct(tc.get('coverage'))}, "
                                      f"wrong among auto-tagged {pct(tc.get('error_auto'))}" if tc else NOT_RUN],
        ["Final test, seller-style photos", f"accuracy {pct(tm.get('accuracy'))}, auto-tagged {pct(tm.get('coverage'))}, "
                                            f"wrong among auto-tagged {pct(tm.get('error_auto'))}" if tm else NOT_RUN],
        ["Launch", label(d, "D6")],
    ]
    b.append(("table", ["Question", "Answer"], rows))

    # 2. Business problem
    b.append(("h1", SECTIONS[1]))
    b.append(("p", f"Sellers upload about {photos:,} new product photos a day. The catalog team tags each one with one of 10 "
                   "categories by hand. A wrong tag puts the listing on the wrong category page: shoppers do not find it, and "
                   f"the seller complains. The team can review {capacity:,} photos a day. The question: can a neural network "
                   "tag the photos it is sure about, and send only the rest to people?"))

    # 3. Data
    b.append(("h1", SECTIONS[2]))
    if prof:
        b.append(("p", f"Fashion-MNIST (Zalando Research, MIT licence): {num(prof.get('n_train'))} training photos and "
                       f"{num(prof.get('n_test'))} test photos, greyscale, {'x'.join(str(x) for x in prof.get('image_shape', [28, 28]))} "
                       f"pixels, {len(prof.get('classes', []))} categories: {', '.join(prof.get('classes', []))}."))
        per = prof.get("per_class_train", {})
        if per:
            lo, hi = min(per.values()), max(per.values())
            count = f"{lo:,}" if lo == hi else f"between {lo:,} and {hi:,}"
            b.append(("p", f"Each category has {count} training photos, so accuracy is not inflated by one large category."))
    else:
        b.append(("p", f"Data profile: {NOT_RUN}."))
    img(b, "sample_grid.png", "Figure 1. Example photos from each category")

    # 4. How a CNN works
    b.append(("h1", SECTIONS[3]))
    b.append(("bullets", [
        "A neural network (ANN) is layers of simple units. Each unit weighs its inputs, adds them up and passes the result on. "
        "Training adjusts the weights to reduce the error on labelled examples.",
        "A fully connected ANN flattens the photo into a list of 784 numbers, so it loses where each pixel sits. A sleeve "
        "moved by three pixels looks like a new photo to it.",
        "A convolutional network (CNN) slides small filters across the photo. Early filters find edges, later ones find "
        "shapes such as collars, heels and straps, wherever they appear. Pooling shrinks the map so later layers see more of the photo.",
        "The final layer turns the evidence into a confidence for each category. The confidence is what lets us auto-tag only "
        "the photos the model is sure about.",
    ]))

    # 5. How we trained
    b.append(("h1", SECTIONS[4]))
    vsize = val(d, "D1", "validation_size")
    b.append(("bullets", [
        f"Split: {label(d, 'D1')}. Models are compared on validation photos; the test set is scored once, at the end"
        + (f" (test set opened: {'yes' if fin.get('test_set_used') else 'no'})." if fin else "."),
        f"Training photos: {num(60000 - int(vsize)) if vsize else NOT_RUN}. Validation photos: {num(vsize) if vsize else NOT_RUN}.",
        "Models: logistic regression on the pixels, a fully connected ANN, and a small CNN, all in PyTorch with seed 42, "
        "so every rerun gives the same numbers.",
        f"The bar, set before the CNN's results were shown: {label(d, 'D2')}.",
    ]))

    # 6. Baselines vs CNN
    b.append(("h1", SECTIONS[5]))
    models = comp.get("models", {})
    if models:
        names = {"logistic": "Logistic regression", "ann": "ANN (fully connected)", "cnn": "CNN"}
        rows = [[names.get(m, m), pct(r.get("val_accuracy")), num(r.get("params")), secs(r.get("train_seconds")),
                 pct(r.get("coverage_at_bar")), pct(r.get("threshold_at_bar"), 0)] for m, r in models.items()]
        b.append(("table", ["Model", "Validation accuracy", "Parameters", "Training time", "Share auto-tagged at the bar",
                            "Confidence needed"], rows))
        if comp.get("max_error") is not None:
            b.append(("p", f"The bar: at most {pct(comp['max_error'], 0)} wrong tags among auto-tagged photos. With "
                           f"{capacity:,} reviews a day, at least {pct(comp.get('min_coverage'), 0)} of photos must be auto-tagged."))
    elif base or cnn:
        rows = [["Logistic regression", pct(base.get("logistic", {}).get("val_accuracy"))],
                ["ANN", pct(base.get("ann", {}).get("val_accuracy"))], ["CNN", pct(cnn.get("val_accuracy"))]]
        b.append(("table", ["Model", "Validation accuracy"], rows))
    else:
        b.append(("p", f"Model comparison: {NOT_RUN}."))
    b.append(("p", f"Chosen: {label(d, 'D3')}."))

    # 7. Threshold
    b.append(("h1", SECTIONS[6]))
    if thr.get("rows"):
        rows = [[pct(r["threshold"], 0), pct(r["coverage"]), pct(r["error_auto"]), num(r["to_humans_per_day"])] for r in thr["rows"]]
        b.append(("table", ["Confidence threshold", "Auto-tagged", "Wrong among auto-tagged", "Photos to humans a day"], rows))
        conf = thr.get("top_confusions", [])[:3]
        if conf:
            b.append(("p", "Most common confusions: " + "; ".join(f"{c['true']} tagged as {c['predicted']} ({c['count']})" for c in conf) + "."))
    else:
        b.append(("p", f"Threshold sweep: {NOT_RUN}."))
    b.append(("p", f"Decision: {label(d, 'D4') if threshold else 'not decided'}."))
    img(b, "confusion.png", "Figure 2. Confusion matrix on validation photos")

    # 8. Stress test
    b.append(("h1", SECTIONS[7]))
    if rob:
        c, m = rob.get("clean", {}), rob.get("messy", {})
        b.append(("p", f"Seller-style photos were imitated with {rob.get('transforms', 'shifts, rotations and lighting changes')}."))
        b.append(("table", ["Photos", "Accuracy", "Auto-tagged", "Wrong among auto-tagged"],
                  [["Studio (clean)", pct(c.get("accuracy")), pct(c.get("coverage")), pct(c.get("error_auto"))],
                   ["Seller-style", pct(m.get("accuracy")), pct(m.get("coverage")), pct(m.get("error_auto"))]]))
    else:
        b.append(("p", f"Stress test: {NOT_RUN}."))
    b.append(("p", f"Response: {label(d, 'D5')}."))
    img(b, "messy_examples.png", "Figure 3. Studio photos and their seller-style versions")

    # 9. Final test
    b.append(("h1", SECTIONS[8]))
    if fin:
        aug = fin.get("augmented", {})
        rows = []
        for name, r in (("Validation, studio", aug.get("clean", {})), ("Validation, seller-style", aug.get("messy", {})),
                        ("Test, studio", tc), ("Test, seller-style", tm)):
            if r:
                rows.append([name, pct(r.get("accuracy")), pct(r.get("coverage")), pct(r.get("error_auto"))])
        b.append(("table", ["Photos", "Accuracy", "Auto-tagged", "Wrong among auto-tagged"], rows))
        b.append(("p", "The test set was opened once, here, for the model we would ship."))
    else:
        b.append(("p", f"Final test: {NOT_RUN}."))

    # 10. Decision log
    b.append(("h1", SECTIONS[9]))
    rows = []
    for k in ("D0", "D1", "D2", "D3", "D4", "D5", "D6"):
        e = d.get(k, {})
        rows.append([k, QUESTIONS[k], label(d, k), e.get("rationale", "TBD") if e.get("rationale") != "TBD" else "",
                     obj.get(k, ""), e.get("decided_by", "") if e.get("decided_by") != "TBD" else ""])
    b.append(("table", ["#", "Question", "Decision", "Why", "Strongest objection", "Decided by"], rows))

    # 11. Business impact
    b.append(("h1", SECTIONS[10]))
    if tc:
        auto = tc.get("coverage", 0) * photos
        human = photos - auto
        wrong = auto * tc.get("error_auto", 0)
        bullets = [
            f"Auto-tagged: about {num(auto)} photos a day, with about {num(wrong)} wrong tags a day ({pct(tc.get('error_auto'))}).",
            f"To the catalog team: about {num(human)} photos a day, against a capacity of {capacity:,} "
            f"({'within' if human <= capacity else 'over'} capacity).",
        ]
        if tm:
            hm = photos * (1 - tm.get("coverage", 0))
            bullets.append(f"On seller-style photos: about {num(hm)} photos a day would go to people "
                           f"({'within' if hm <= capacity else 'over'} capacity), with {pct(tm.get('error_auto'))} wrong among auto-tagged.")
        alert = val(d, "D6", "alert_review_share")
        if alert:
            bullets.append(f"Drift alert: when more than {float(alert):.0%} of a day's photos (about {num(photos * float(alert))}) "
                           "fall below the threshold, the photos have changed and the model needs attention, before tagging errors pile up.")
        b.append(("bullets", bullets))
    else:
        b.append(("p", f"Business impact: {NOT_RUN} (needs the final test)."))
    return b


# ---------- renderers ----------
def to_markdown(blocks: list[tuple]) -> str:
    out = []
    for blk in blocks:
        kind = blk[0]
        if kind == "title":
            out.append(f"# {blk[1]}")
        elif kind == "h1":
            out.append(f"## {blk[1]}")
        elif kind == "note":
            out.append(f"*{blk[1]}*")
        elif kind == "lead":
            out.append(f"**{blk[1]}**")
        elif kind == "p":
            out.append(blk[1])
        elif kind == "bullets":
            out.append("\n".join(f"- {x}" for x in blk[1]))
        elif kind == "table":
            head, rows = blk[1], blk[2]
            esc = lambda s: str(s).replace("|", "/")  # noqa: E731
            out.append("\n".join(["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |",
                                  *["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]]))
        elif kind == "img":
            out.append(f"![{blk[2]}]({Path(blk[1]).relative_to(REPORTS).as_posix()})")
    return "\n\n".join(out) + "\n"


def to_docx(blocks: list[tuple], path: Path) -> None:
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Inches(0.9))
    width = sec.page_width - sec.left_margin - sec.right_margin
    base = doc.styles["Normal"]
    base.font.name, base.font.size = "Arial", Pt(10.5)
    accent = RGBColor(0x1F, 0x4E, 0x79)
    for name, size in (("Title", 22), ("Heading 1", 15)):
        st = doc.styles[name]
        st.font.name, st.font.size, st.font.bold, st.font.color.rgb = "Arial", Pt(size), True, accent

    def shade(cell, fill: str) -> None:
        tcpr = cell._tc.get_or_add_tcPr()
        el = OxmlElement("w:shd")
        el.set(qn("w:val"), "clear")
        el.set(qn("w:color"), "auto")
        el.set(qn("w:fill"), fill)
        tcpr.append(el)

    for blk in blocks:
        kind = blk[0]
        if kind == "title":
            doc.add_paragraph(blk[1], style="Title")
        elif kind == "h1":
            doc.add_heading(blk[1], level=1)
        elif kind == "note":
            r = doc.add_paragraph().add_run(blk[1])
            r.italic, r.font.color.rgb = True, RGBColor(0x59, 0x59, 0x59)
        elif kind == "lead":
            doc.add_paragraph().add_run(blk[1]).bold = True
        elif kind == "p":
            doc.add_paragraph(blk[1])
        elif kind == "bullets":
            for x in blk[1]:
                doc.add_paragraph(x, style="List Bullet")
        elif kind == "table":
            head, rows = blk[1], blk[2]
            t = doc.add_table(rows=1, cols=len(head))
            t.style = "Table Grid"
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, h in enumerate(head):
                c = t.rows[0].cells[i]
                c.text = ""
                run = c.paragraphs[0].add_run(h)
                run.bold, run.font.size = True, Pt(9.5)
                shade(c, "DCE6F1")
            for r in rows:
                cells = t.add_row().cells
                for i, v in enumerate(r):
                    cells[i].text = ""
                    cells[i].paragraphs[0].add_run(str(v)).font.size = Pt(9.5)
            doc.add_paragraph()
        elif kind == "img":
            doc.add_picture(str(blk[1]), width=min(width, Inches(6)))
            cap = doc.add_paragraph().add_run(blk[2])
            cap.italic, cap.font.size = True, Pt(9)
    doc.save(path)


def main() -> None:
    blocks = build()
    REPORTS.mkdir(exist_ok=True)
    OUT_MD.write_text(to_markdown(blocks))
    to_docx(blocks, OUT_DOCX)
    print(f"Case study written: {OUT_DOCX.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)} ({len(blocks)} blocks)")


if __name__ == "__main__":
    main()
