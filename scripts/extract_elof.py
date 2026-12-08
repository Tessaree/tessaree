#!/usr/bin/env python3
"""Extract the Head Start ELOF (2015) into source_items/elof.csv.

Usage:
    python scripts/extract_elof.py path/to/elof-ohs-framework.pdf

The PDF itself is not stored in the repository. Download it from the URL in
sources/registry.csv and check its SHA-256 against the value recorded there.

What this script extracts, word for word:
  * every goal's DEVELOPMENTAL PROGRESSION cells (item_type = progression)
      infant/toddler: Birth to 9, 8 to 18 and 16 to 36 months
      preschool:      36 to 48 and 48 to 60 months
  * every INDICATOR bullet (item_type = indicator)
      infant/toddler: "By 36 Months"   -> stored as 16-36 months
      preschool:      "By 60 Months"   -> stored as 48-60 months
    (ELOF gives indicators only at the end of each band; we store them with
    the age range of the band's last progression column. See the notes column.)

It relies on the PDF's fonts: table text is ProximaNovaCond-Regular 10pt,
headers are ProximaNovaCond-Bold 11pt, goals are 12pt, and the indicator
bullets are 6pt Wingdings glyphs.

Requires: pdfplumber (see requirements.txt).
"""
import csv
import re
import sys
from pathlib import Path

import pdfplumber

SOURCE_ID = "elof"
OUT = Path(__file__).resolve().parent.parent / "source_items" / "elof.csv"

COLUMNS = [
    "item_id", "source_id", "original_code", "item_type", "section",
    "domain", "subdomain", "goal", "indicator_text", "age_label",
    "age_min_months", "age_max_months", "page", "pdf_page", "notes",
]

# ELOF's age headings -> (min, max) in whole months.
AGE_LABELS = {
    "Birth to 9 Months": (0, 9),
    "8 to 18 Months": (8, 18),
    "16 to 36 Months": (16, 36),
    "36 to 48 Months": (36, 48),
    "48 to 60 Months": (48, 60),
    "By 36 Months": (16, 36),
    "By 60 Months": (48, 60),
}
BY_NOTES = {
    "By 36 Months": "ELOF gives this indicator 'By 36 Months'; stored as 16-36 months "
                    "(the last infant/toddler progression band).",
    "By 60 Months": "ELOF gives this indicator 'By 60 Months'; stored as 48-60 months "
                    "(the last preschool progression band).",
}

# Line-break hyphens that the typesetter added or that need a space kept.
# Every other line-end hyphen is a real hyphen (e.g. "back-and-forth").
HYPHEN_FIXES = {
    "Chil-dren": "Children",   # word broken across lines (P-LC 2)
    "two-and": "two- and",     # "two- and three-dimensional" (P-MATH 9)
}

HEADER_MAX_TOP = 100   # running page header
FOOTER_MIN_TOP = 750   # running page footer


def font(w):
    return w["fontname"].split("+")[-1]


def is_body(w):
    # Regular table text, plus the bold-italic "Emerging" placeholder cells.
    return (font(w) in ("ProximaNovaCond-Regular", "ProximaNovaCond-BoldIt")
            and 9.5 <= w["size"] <= 10.5)


def is_bullet(w):
    return font(w).startswith("Wingdings") and w["size"] < 7


def lines_of(words, tol=2.5):
    """Group words into lines by their top coordinate."""
    lines = []
    for w in sorted(words, key=lambda w: (w["top"], w["x0"])):
        if lines and abs(lines[-1][0] - w["top"]) <= tol:
            lines[-1][1].append(w)
        else:
            lines.append([w["top"], [w]])
    return [(t, sorted(ws, key=lambda w: w["x0"])) for t, ws in lines]


def join_lines(lines, log, where):
    """Join wrapped lines into one string, keeping the printed wording."""
    out = ""
    for _, ws in lines:
        text = " ".join(w["text"] for w in ws)
        if not out:
            out = text
        elif out.endswith("-") and not out.endswith(" -"):
            joined = out.split()[-1] + text.split()[0]
            fixed = HYPHEN_FIXES.get(joined)
            log.append(f"{where}: line-end hyphen '{joined}'" + (f" -> '{fixed}'" if fixed else " kept"))
            out += text
            if fixed:
                head, _, tail = out.rpartition(joined)
                out = head + fixed + tail
        elif out.endswith("/"):
            # "How/" + "Why?" and "and/" + "or": a slash pair broken over a line
            log.append(f"{where}: line-end slash '{out.split()[-1]}{text.split()[0]}' joined")
            out += text
        else:
            out += " " + text
    return re.sub(r"\s+", " ", out).strip()


def slug_domain(code):
    # "IT-ATL 1" -> ("it", "atl", 1)
    m = re.match(r"(IT|P)-([A-Z]+) (\d+)$", code)
    if not m:
        raise ValueError(f"unexpected goal code {code!r}")
    return m.group(1).lower(), m.group(2).lower(), int(m.group(3))


def extract(pdf_path):
    log = []
    goals = []          # list of dicts, in document order
    domain = subdomain = None
    section = None
    cur = None          # current goal
    cols = None         # current table: list of (label, x_left_boundary)

    with pdfplumber.open(pdf_path) as pdf:
        for pidx, page in enumerate(pdf.pages, start=1):
            words = page.extract_words(extra_attrs=["fontname", "size"])
            footer = [w for w in words if w["top"] >= FOOTER_MIN_TOP]
            nums = [w["text"] for w in footer if w["text"].isdigit()]
            printed = int(nums[0]) if nums else None
            words = [w for w in words if HEADER_MAX_TOP < w["top"] < FOOTER_MIN_TOP
                     or w["text"] == "Domain:"]
            all_lines = lines_of(words)

            # Pass 1: structural markers on this page, top to bottom.
            events = []
            for top, ws in all_lines:
                texts = [w["text"] for w in ws]
                if "Domain:" in texts:
                    i = texts.index("Domain:")
                    events.append((top, "domain", " ".join(texts[i + 1:])))
                elif texts and texts[0] == "SUB-DOMAIN:":
                    name = " ".join(texts[1:])
                    name = re.sub(r"\s*\(continued\)\s*$", "", name, flags=re.I)
                    events.append((top, "subdomain", name))
                elif "Goal" in texts and any(font(w) == "ProximaNovaCond-Bold" and w["text"] == "Goal" for w in ws):
                    i = texts.index("Goal")
                    code = f"{texts[i + 1]} {texts[i + 2].rstrip('.')}"
                    rest = [w for w in ws[i + 3:] if not is_bullet(w)]
                    events.append((top, "goal", (code, rest)))
                elif "DEVELOPMENTAL" in texts and "INDICATORS" in texts:
                    events.append((top, "tablehead", None))
                elif ws and font(ws[0]) == "ProximaNovaCond-Regular" and 8.5 <= ws[0]["size"] < 9.5 and texts[0] == "*":
                    events.append((top, "footnote", " ".join(texts[1:])))

            if not events and cur is None:
                continue

            # Section from the running header.
            head = " ".join(w["text"] for w in page.extract_words() if w["top"] < HEADER_MAX_TOP)
            if "INFANT" in head:
                section = "Infant/Toddler"
            elif "PRESCHOOL" in head:
                section = "Preschool"

            # Pass 2: walk markers, collecting goal headings and table regions.
            events.sort(key=lambda e: e[0])
            for k, (top, kind, val) in enumerate(events):
                nxt = events[k + 1][0] if k + 1 < len(events) else FOOTER_MIN_TOP
                if kind == "domain":
                    domain = val
                elif kind == "subdomain":
                    subdomain = val
                elif kind == "goal":
                    code, rest = val
                    # goal statement may wrap onto following 12pt lines
                    stmt_lines = [(top, rest)]
                    for t2, ws2 in all_lines:
                        if top < t2 < nxt and all(font(w) == "ProximaNovaCond-Regular" and abs(w["size"] - 12) < 0.6 for w in ws2):
                            stmt_lines.append((t2, ws2))
                    stmt = join_lines(stmt_lines, log, code)
                    footnoted = stmt.endswith("*")
                    stmt = stmt.rstrip("*").strip()
                    cur = {"code": code, "goal": stmt, "domain": domain,
                           "subdomain": subdomain, "section": section,
                           "page": printed, "pdf_page": pidx, "cells": [],
                           "notes": [], "footnoted": footnoted}
                    goals.append(cur)
                elif kind == "footnote" and cur is not None:
                    cur["notes"].append(val)
                elif kind == "tablehead":
                    # The age-label row sits just below the table head.
                    labels_ws = [w for w in words if top + 5 < w["top"] < top + 30
                                 and font(w) == "ProximaNovaCond-Bold"]
                    labels = []
                    for w in sorted(labels_ws, key=lambda w: w["x0"]):
                        if labels and not labels[-1][0].endswith("Months"):
                            labels[-1][0] += " " + w["text"]
                            labels[-1][2] = w["x1"]
                        else:
                            labels.append([w["text"], w["x0"], w["x1"]])
                    names = [l[0] for l in labels]
                    for n in names:
                        if n not in AGE_LABELS:
                            raise ValueError(f"p{pidx}: unknown age label {n!r}")
                    centers = [(l[1] + l[2]) / 2 for l in labels]
                    bounds = [0] + [(centers[i] + centers[i + 1]) / 2 for i in range(len(centers) - 1)]
                    cols = list(zip(names, bounds))
                    label_bottom = max(w["bottom"] for w in labels_ws)
                    region = [w for w in words if label_bottom < w["top"] < nxt]
                    add_cells(cur, cols, region, printed, pidx, log)
    return goals, log


def add_cells(goal, cols, region, printed, pidx, log):
    body = [w for w in region if is_body(w)]
    bullets = [w for w in region if is_bullet(w)]

    def col_of(x):
        idx = 0
        for i, (_, b) in enumerate(cols):
            if x >= b:
                idx = i
        return idx

    by_col = {i: [] for i in range(len(cols))}
    for w in body:
        by_col[col_of(w["x0"])].append(w)
    # sanity: no column's words should start within 3pt of its boundary
    for i, (_, b) in enumerate(cols):
        if i and by_col[i] and min(w["x0"] for w in by_col[i]) < b + 3:
            log.append(f"{goal['code']}: column {i} text close to boundary; check")

    last = len(cols) - 1
    for i, (label, _) in enumerate(cols):
        ls = lines_of(by_col[i])
        if i < last:
            text = join_lines(ls, log, goal["code"])
            if text:
                goal["cells"].append(("progression", label, text, printed, pidx))
            else:
                log.append(f"{goal['code']}: empty progression cell {label}")
        else:
            starts = sorted(b["top"] for b in bullets)
            if not starts:
                log.append(f"{goal['code']}: no indicator bullets")
                continue
            groups = [[] for _ in starts]
            for t, ws in ls:
                j = max([k for k, s in enumerate(starts) if t >= s - 4] or [0])
                groups[j].append((t, ws))
            for g in groups:
                text = join_lines(g, log, goal["code"])
                if text:
                    goal["cells"].append(("indicator", label, text, printed, pidx))
                else:
                    log.append(f"{goal['code']}: empty indicator")


def to_rows(goals):
    rows = []
    for g in goals:
        band, dom, num = slug_domain(g["code"])
        ind_n = 0
        for kind, label, text, printed, pidx in g["cells"]:
            lo, hi = AGE_LABELS[label]
            if kind == "progression":
                item_id = f"{SOURCE_ID}-{band}-{dom}-{num}-prog-{lo:02d}-{hi:02d}m"
                notes = []
                if text == "Emerging":
                    notes.append("ELOF prints 'Emerging' for this band: no behaviour is described yet.")
            else:
                ind_n += 1
                item_id = f"{SOURCE_ID}-{band}-{dom}-{num}-ind-{hi:02d}m-{ind_n:02d}"
                notes = [BY_NOTES[label], f"Indicator {ind_n} under {g['code']} (ELOF does not number indicators)."]
            for bad, good in HYPHEN_FIXES.items():
                if good in text:
                    notes.append(f"Line break in the PDF printed '{bad}'; stored as '{good}'.")
            if g["notes"]:
                notes.append("Goal footnote: " + "; ".join(g["notes"]))
            rows.append({
                "item_id": item_id, "source_id": SOURCE_ID,
                "original_code": g["code"], "item_type": kind,
                "section": g["section"], "domain": g["domain"],
                "subdomain": g["subdomain"], "goal": g["goal"],
                "indicator_text": text, "age_label": label,
                "age_min_months": lo, "age_max_months": hi,
                "page": printed, "pdf_page": pidx, "notes": " ".join(notes),
            })
    return rows


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    goals, log = extract(sys.argv[1])
    rows = to_rows(goals)
    ids = [r["item_id"] for r in rows]
    assert len(ids) == len(set(ids)), "duplicate item ids"
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(goals)} goals, {len(rows)} items -> {OUT}")
    for line in log:
        print("NOTE:", line)


if __name__ == "__main__":
    main()
