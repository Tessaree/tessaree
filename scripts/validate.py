#!/usr/bin/env python3
"""Check every Tessaree data file against the project's rules.

Usage:
    python scripts/validate.py            # check this repository
    python scripts/validate.py --root DIR # check another copy (used by tests)

Exit code 0 means no errors. Warnings are printed but do not fail the run.

The rules, in plain words:
  1. sources/registry.csv lists every framework once, with a licence and a
     status of ingest, check_first or cite_only. Only the frameworks named in
     INGEST_ALLOWED may have status ingest.
  2. source_items/<source_id>.csv: every item names a registered source, has
     a page, and has whole-number ages in months. Original wording is allowed
     only for sources with status ingest; for check_first and cite_only the
     indicator_text column must be empty (citations only).
  3. spine/nodes.csv: Tessaree's own steps. Each has a domain, strand,
     statement, whole-month ages, status draft|approved and at least one
     source. Statements are original: none may share 6 or more consecutive
     words with any source item.
  4. crosswalk/links.csv: every link points to an item and a node that exist,
     with type same_as|part_of|builds_toward, status proposed|approved, who
     proposed it and a reason.
  5. Ages are stored only as whole months. No column may hold years.
  6. Nothing about any individual child: no personal-data columns, no
     e-mail addresses, phone numbers or dates of birth, and no folders for
     child records.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

INGEST_ALLOWED = {"elof", "development-matters", "eylf-v2", "learning-commons-kg"}
SOURCE_STATUSES = {"ingest", "check_first", "cite_only"}
USE_FOR_STATUS = {"ingest": "ingested", "check_first": "cited-only", "cite_only": "cited-only"}
NODE_STATUSES = {"draft", "approved"}
LINK_TYPES = {"same_as", "part_of", "builds_toward"}
LINK_STATUSES = {"proposed", "approved"}
MAX_AGE_MONTHS = 228  # birth to the end of age 18
OVERLAP_WORDS = 6

REGISTRY_COLUMNS = ["source_id", "title", "publisher", "country", "url", "version",
                    "licence", "attribution", "status", "terms_checked", "notes"]
ITEM_COLUMNS = ["item_id", "source_id", "original_code", "domain", "subdomain", "goal",
                "indicator_text", "age_min_months", "age_max_months", "page", "notes"]
NODE_COLUMNS = ["node_id", "domain", "strand", "order", "statement",
                "age_min_months", "age_max_months", "status", "sources", "notes"]
LINK_COLUMNS = ["source_item_id", "node_id", "link_type", "status", "proposed_by", "reason"]

PERSONAL_COLUMNS = {
    "name", "child", "child_name", "first_name", "last_name", "surname", "given_name",
    "child_id", "student_id", "pupil_id", "dob", "date_of_birth", "birth_date", "birthdate",
    "address", "postcode", "zip", "zipcode", "email", "phone", "telephone",
    "parent", "guardian", "observation", "observed_on", "assessment_date", "score",
}
FORBIDDEN_DIRS = {"children", "child_records", "observations", "assessments", "records"}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<![\w–-])\+?\d[\d ()-]{8,}\d(?![\w–-])")
DATE = re.compile(r"\b\d{1,2}[/.]\d{1,2}[/.]\d{2,4}\b")
WHOLE = re.compile(r"^\d+$")


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


def read_csv(path, rep, required):
    if not path.exists():
        rep.error(path.name, "file is missing")
        return []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        rows = list(reader)
    missing = [c for c in required if c not in cols]
    if missing:
        rep.error(str(path), f"missing columns: {', '.join(missing)}")
    check_columns(path, cols, rep)
    for i, row in enumerate(rows, start=2):
        if None in row:
            rep.error(f"{path}:{i}", "row has more cells than the header")
    return rows


def check_columns(path, cols, rep):
    for c in cols:
        low = c.strip().lower()
        if "year" in low:
            rep.error(str(path), f"column '{c}': ages are stored in months only; years are for display")
        if low in PERSONAL_COLUMNS:
            rep.error(str(path), f"column '{c}' looks like data about an individual child")
        if low.endswith("_months"):
            pass  # values checked per row


def whole_months(value, where, field, rep):
    v = (value or "").strip()
    if not WHOLE.match(v):
        rep.error(where, f"{field} must be a whole number of months, got {value!r}")
        return None
    n = int(v)
    if n > MAX_AGE_MONTHS:
        rep.error(where, f"{field} {n} is beyond {MAX_AGE_MONTHS} months (age 18)")
    return n


def check_age_pair(row, where, rep):
    lo = whole_months(row.get("age_min_months"), where, "age_min_months", rep)
    hi = whole_months(row.get("age_max_months"), where, "age_max_months", rep)
    if lo is not None and hi is not None and lo > hi:
        rep.error(where, f"age_min_months {lo} is greater than age_max_months {hi}")


def words(text):
    return re.findall(r"[a-z0-9’']+", text.lower())


def grams(text, n=OVERLAP_WORDS):
    w = words(text)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def scan_personal(path, rows, rep):
    for i, row in enumerate(rows, start=2):
        for k, v in row.items():
            if not v or k is None:
                continue
            found = []
            if EMAIL.search(v):
                found.append("an e-mail address")
            if any(looks_like_phone(m.group()) for m in PHONE.finditer(v)):
                found.append("a phone number")
            if DATE.search(v):
                found.append("a date that could be a date of birth")
            for what in found:
                rep.error(f"{path}:{i}", f"column '{k}' contains {what}; no personal data allowed")


def looks_like_phone(s):
    """9+ digits, and not an ISO date such as 2026-12-08 (used for record-keeping)."""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s.strip()):
        return False
    return sum(ch.isdigit() for ch in s) >= 9


def validate(root):
    root = Path(root)
    rep = Report()

    for d in FORBIDDEN_DIRS:
        if (root / d).exists():
            rep.error(d + "/", "folders for individual children's records are not allowed")

    # 1. registry
    reg_path = root / "sources" / "registry.csv"
    reg_rows = read_csv(reg_path, rep, REGISTRY_COLUMNS)
    registry = {}
    for i, r in enumerate(reg_rows, start=2):
        where = f"{reg_path.relative_to(root)}:{i}"
        sid = (r.get("source_id") or "").strip()
        if not re.match(r"^[a-z0-9][a-z0-9-]*$", sid):
            rep.error(where, f"source_id {sid!r} must be lower-case letters, digits and hyphens")
            continue
        if sid in registry:
            rep.error(where, f"duplicate source_id {sid}")
        registry[sid] = r
        for field in ("title", "licence"):
            if not (r.get(field) or "").strip():
                rep.error(where, f"{sid}: {field} is empty")
        status = r.get("status")
        if status not in SOURCE_STATUSES:
            rep.error(where, f"{sid}: status must be one of {sorted(SOURCE_STATUSES)}, got {status!r}")
        if status == "ingest" and sid not in INGEST_ALLOWED:
            rep.error(where, f"{sid}: only {sorted(INGEST_ALLOWED)} may have status ingest")
    scan_personal(reg_path.relative_to(root), reg_rows, rep)

    # 2. source items
    items = {}
    item_text = []
    items_dir = root / "source_items"
    for path in sorted(items_dir.glob("*.csv")) if items_dir.exists() else []:
        rel = path.relative_to(root)
        sid = path.stem
        src = registry.get(sid)
        if src is None:
            rep.error(str(rel), f"file name must match a source_id in the registry; {sid!r} is not registered")
        else:
            for field in ("url", "attribution"):
                if not (src.get(field) or "").strip():
                    rep.error(str(reg_path.relative_to(root)), f"{sid} has items, so its {field} must be filled in")
        rows = read_csv(path, rep, ITEM_COLUMNS)
        scan_personal(rel, rows, rep)
        for i, r in enumerate(rows, start=2):
            where = f"{rel}:{i}"
            iid = (r.get("item_id") or "").strip()
            if not re.match(rf"^{re.escape(sid)}-[a-z0-9-]+$", iid):
                rep.error(where, f"item_id {iid!r} must start with '{sid}-' and use lower-case letters, digits and hyphens")
            if iid in items:
                rep.error(where, f"duplicate item_id {iid}")
            items[iid] = r
            if r.get("source_id") != sid:
                rep.error(where, f"source_id {r.get('source_id')!r} does not match file name {sid!r}")
            page = (r.get("page") or "").strip()
            if not WHOLE.match(page) or int(page) < 1:
                rep.error(where, f"page must be a page number, got {page!r}")
            check_age_pair(r, where, rep)
            text = (r.get("indicator_text") or "").strip()
            status = (src or {}).get("status")
            if text and status != "ingest":
                rep.error(where, f"{sid} has status {status}: only a citation is allowed, so indicator_text must be empty")
            if not text and status == "ingest":
                rep.warn(where, "indicator_text is empty")
            if text:
                item_text.append(text)
            if not (r.get("original_code") or "").strip():
                rep.warn(where, "original_code is empty")

    # 3. spine nodes
    node_path = root / "spine" / "nodes.csv"
    node_rows = read_csv(node_path, rep, NODE_COLUMNS)
    scan_personal(node_path.relative_to(root), node_rows, rep)
    source_grams = set()
    for t in item_text:
        source_grams |= grams(t)
    nodes = {}
    for i, n in enumerate(node_rows, start=2):
        where = f"{node_path.relative_to(root)}:{i}"
        nid = (n.get("node_id") or "").strip()
        if not re.match(r"^tsn-[a-z]+-\d{4}$", nid):
            rep.error(where, f"node_id {nid!r} must look like tsn-abc-0001")
        if nid in nodes:
            rep.error(where, f"duplicate node_id {nid}")
        nodes[nid] = n
        for field in ("domain", "strand", "statement"):
            if not (n.get(field) or "").strip():
                rep.error(where, f"{field} is empty")
        if not WHOLE.match((n.get("order") or "").strip()):
            rep.error(where, f"order must be a whole number, got {n.get('order')!r}")
        check_age_pair(n, where, rep)
        if n.get("status") not in NODE_STATUSES:
            rep.error(where, f"status must be draft or approved, got {n.get('status')!r}")
        srcs = [s.strip() for s in (n.get("sources") or "").split(";") if s.strip()]
        if not srcs:
            rep.error(where, "every node needs at least one source")
        for s in srcs:
            sid, _, use = s.partition(":")
            if sid not in registry:
                rep.error(where, f"source {sid!r} is not in the registry")
            elif use not in ("ingested", "cited-only"):
                rep.error(where, f"source {sid}: use must be ingested or cited-only, got {use!r}")
            elif use != USE_FOR_STATUS.get(registry[sid].get("status")):
                rep.error(where, f"source {sid}: registry status {registry[sid].get('status')} allows use "
                                 f"{USE_FOR_STATUS.get(registry[sid].get('status'))}, not {use}")
        hit = grams(n.get("statement") or "") & source_grams
        if hit:
            rep.error(where, f"statement shares {OVERLAP_WORDS}+ words with a source item ({sorted(hit)[0]!r}); "
                             "rewrite it in original words")

    # 4. crosswalk links
    link_path = root / "crosswalk" / "links.csv"
    link_rows = read_csv(link_path, rep, LINK_COLUMNS)
    scan_personal(link_path.relative_to(root), link_rows, rep)
    pairs = set()
    linked_items, linked_nodes = set(), set()
    for i, l in enumerate(link_rows, start=2):
        where = f"{link_path.relative_to(root)}:{i}"
        iid, nid = l.get("source_item_id"), l.get("node_id")
        if iid not in items:
            rep.error(where, f"source_item_id {iid!r} does not exist")
        if nid not in nodes:
            rep.error(where, f"node_id {nid!r} does not exist")
        if (iid, nid) in pairs:
            rep.error(where, f"duplicate link {iid} -> {nid}")
        pairs.add((iid, nid))
        linked_items.add(iid)
        linked_nodes.add(nid)
        if l.get("link_type") not in LINK_TYPES:
            rep.error(where, f"link_type must be one of {sorted(LINK_TYPES)}, got {l.get('link_type')!r}")
        if l.get("status") not in LINK_STATUSES:
            rep.error(where, f"status must be proposed or approved, got {l.get('status')!r}")
        for field in ("proposed_by", "reason"):
            if not (l.get(field) or "").strip():
                rep.error(where, f"{field} is empty")

    for iid, r in items.items():
        if registry.get(r.get("source_id"), {}).get("status") == "ingest" and iid not in linked_items:
            rep.warn(iid, "item is not linked to any node yet")
    for nid in nodes:
        if nid not in linked_nodes:
            rep.warn(nid, "node has no links to any source item")

    # 5/6. every other CSV in the repo: no year columns, whole months, no personal data
    checked = {reg_path, node_path, link_path} | set(items_dir.glob("*.csv") if items_dir.exists() else [])
    for path in sorted(root.rglob("*.csv")):
        if ".git" in path.parts or path in checked:
            continue
        rows = read_csv(path, rep, [])
        scan_personal(path.relative_to(root), rows, rep)
        for i, r in enumerate(rows, start=2):
            for k, v in r.items():
                if k and k.endswith("_months") and v:
                    whole_months(v, f"{path.relative_to(root)}:{i}", k, rep)

    return rep, {"sources": len(registry), "items": len(items), "nodes": len(nodes), "links": len(link_rows)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=Path(__file__).resolve().parent.parent)
    ap.add_argument("--quiet-warnings", action="store_true", help="only count warnings")
    args = ap.parse_args(argv)
    rep, counts = validate(args.root)
    if not args.quiet_warnings:
        for w in rep.warnings:
            print("warning:", w)
    for e in rep.errors:
        print("ERROR:", e)
    print(f"{counts['sources']} sources, {counts['items']} source items, {counts['nodes']} nodes, "
          f"{counts['links']} links: {len(rep.errors)} errors, {len(rep.warnings)} warnings")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
