#!/usr/bin/env python3
"""Make a review sheet of randomly chosen source items and the nodes they link to.

Usage:
    python scripts/make_review_sample.py elof            # 25 items, seed 2026
    python scripts/make_review_sample.py elof --n 40 --seed 7

Writes review/<source_id>_sample.csv with empty "Sara: OK?" and "Sara: fix"
columns for a person to fill in. It never changes any link or node status:
approving is done by a person.
"""
import argparse
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source_id")
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    items = list(csv.DictReader(open(ROOT / f"source_items/{args.source_id}.csv", encoding="utf-8")))
    nodes = {n["node_id"]: n for n in csv.DictReader(open(ROOT / "spine/nodes.csv", encoding="utf-8"))}
    links = {}
    for l in csv.DictReader(open(ROOT / "crosswalk/links.csv", encoding="utf-8")):
        links.setdefault(l["source_item_id"], []).append(l)

    sample = random.Random(args.seed).sample(items, min(args.n, len(items)))
    sample.sort(key=lambda r: items.index(r))
    out = ROOT / f"review/{args.source_id}_sample.csv"
    out.parent.mkdir(exist_ok=True)
    cols = ["item_id", "item_text", "page", "linked_node_ids", "linked_node_statements",
            "link_types", "Sara: OK?", "Sara: fix"]
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in sample:
            ls = links.get(r["item_id"], [])
            w.writerow({
                "item_id": r["item_id"],
                "item_text": r["indicator_text"],
                "page": r["page"],
                "linked_node_ids": " | ".join(l["node_id"] for l in ls),
                "linked_node_statements": " | ".join(nodes[l["node_id"]]["statement"] for l in ls),
                "link_types": " | ".join(l["link_type"] for l in ls),
                "Sara: OK?": "",
                "Sara: fix": "",
            })
    print(f"{len(sample)} items -> {out}")


if __name__ == "__main__":
    main()
