"""Tests for scripts/validate.py and scripts/ages.py.

Run with:  python -m unittest discover -s tests
"""
import csv
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))

import validate  # noqa: E402
from ages import months_to_display, range_to_display  # noqa: E402


def write(path, columns, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in columns})


def reg_row(sid, status="ingest", **kw):
    row = {"source_id": sid, "title": f"Title {sid}", "licence": "CC BY 4.0", "status": status,
           "url": "https://example.org/doc.pdf", "attribution": f"Credit {sid}"}
    row.update(kw)
    return row


def item_row(iid, sid="elof", text="Stacks three blocks into a tower during play.", **kw):
    row = {"item_id": iid, "source_id": sid, "original_code": "X 1", "domain": "D", "subdomain": "S",
           "goal": "G", "indicator_text": text, "age_min_months": "16", "age_max_months": "36", "page": "12"}
    row.update(kw)
    return row


def node_row(nid="tsn-phy-0001", **kw):
    row = {"node_id": nid, "domain": "physical-development", "strand": "Hand skills", "order": "10",
           "statement": "Builds a small tower.", "age_min_months": "16", "age_max_months": "36",
           "status": "draft", "sources": "elof:ingested"}
    row.update(kw)
    return row


def link_row(iid="elof-x-1", nid="tsn-phy-0001", **kw):
    row = {"source_item_id": iid, "node_id": nid, "link_type": "same_as", "status": "proposed",
           "proposed_by": "tester", "reason": "Same step."}
    row.update(kw)
    return row


class Fixture(unittest.TestCase):
    """Builds a tiny valid repository in a temp folder; each test breaks one rule."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.registry = [reg_row("elof"), reg_row("te-whariki", status="cite_only")]
        self.items = {"elof": [item_row("elof-x-1")]}
        self.nodes = [node_row()]
        self.links = [link_row()]

    def tearDown(self):
        shutil.rmtree(self.root)

    def run_validate(self):
        write(self.root / "sources/registry.csv", validate.REGISTRY_COLUMNS, self.registry)
        for sid, rows in self.items.items():
            cols = validate.ITEM_COLUMNS + [c for r in rows for c in r if c not in validate.ITEM_COLUMNS]
            write(self.root / f"source_items/{sid}.csv", list(dict.fromkeys(cols)), rows)
        write(self.root / "spine/nodes.csv", validate.NODE_COLUMNS, self.nodes)
        write(self.root / "crosswalk/links.csv", validate.LINK_COLUMNS, self.links)
        rep, _ = validate.validate(self.root)
        return rep

    def assertError(self, fragment):
        rep = self.run_validate()
        self.assertTrue(any(fragment in e for e in rep.errors),
                        f"expected an error containing {fragment!r}, got {rep.errors}")


class TestValidFixture(Fixture):
    def test_valid_fixture_has_no_errors(self):
        rep = self.run_validate()
        self.assertEqual(rep.errors, [])
        self.assertEqual(rep.warnings, [])


class TestSourceRules(Fixture):
    def test_cite_only_source_may_not_hold_text(self):
        self.items["te-whariki"] = [item_row("te-whariki-1", sid="te-whariki", text="Any wording at all.")]
        self.assertError("only a citation is allowed")

    def test_check_first_source_may_not_hold_text(self):
        self.registry.append(reg_row("acara-numeracy-v3", status="check_first"))
        self.items["acara-numeracy-v3"] = [item_row("acara-numeracy-v3-1", sid="acara-numeracy-v3")]
        self.assertError("only a citation is allowed")

    def test_cite_only_source_may_hold_a_citation(self):
        self.items["te-whariki"] = [item_row("te-whariki-1", sid="te-whariki", text="")]
        rep = self.run_validate()
        self.assertEqual(rep.errors, [])

    def test_only_named_frameworks_may_be_ingested(self):
        self.registry.append(reg_row("ts-gold", status="ingest"))
        self.assertError("may have status ingest")

    def test_status_must_be_known(self):
        self.registry[0]["status"] = "maybe"
        self.assertError("status must be one of")

    def test_source_needs_licence(self):
        self.registry[0]["licence"] = ""
        self.assertError("licence is empty")

    def test_item_file_must_match_registered_source(self):
        self.items["unknown-src"] = [item_row("unknown-src-1", sid="unknown-src")]
        self.assertError("is not registered")

    def test_item_needs_page(self):
        self.items["elof"][0]["page"] = ""
        self.assertError("page must be a page number")

    def test_item_needs_age(self):
        self.items["elof"][0]["age_min_months"] = ""
        self.assertError("whole number of months")

    def test_ingested_source_with_items_needs_attribution(self):
        self.registry[0]["attribution"] = ""
        self.assertError("attribution must be filled in")


class TestAgeRules(Fixture):
    def test_fractional_months_rejected(self):
        self.items["elof"][0]["age_max_months"] = "36.5"
        self.assertError("whole number of months")

    def test_min_above_max_rejected(self):
        self.nodes[0]["age_min_months"] = "40"
        self.assertError("greater than age_max_months")

    def test_year_columns_rejected(self):
        self.items["elof"][0]["age_years"] = "3"
        self.assertError("years are for display")

    def test_beyond_age_eighteen_rejected(self):
        self.nodes[0]["age_max_months"] = "240"
        self.assertError("beyond")


class TestNodeRules(Fixture):
    def test_node_needs_source(self):
        self.nodes[0]["sources"] = ""
        self.assertError("at least one source")

    def test_node_source_use_must_match_registry(self):
        self.nodes[0]["sources"] = "te-whariki:ingested"
        self.assertError("allows use cited-only")

    def test_node_statement_must_be_original(self):
        self.nodes[0]["statement"] = "Stacks three blocks into a tower during play."
        self.assertError("rewrite it in original words")

    def test_node_status_must_be_draft_or_approved(self):
        self.nodes[0]["status"] = "final"
        self.assertError("draft or approved")

    def test_duplicate_node_id_rejected(self):
        self.nodes.append(node_row())
        self.assertError("duplicate node_id")


class TestLinkRules(Fixture):
    def test_link_to_missing_item(self):
        self.links.append(link_row(iid="elof-nope"))
        self.assertError("does not exist")

    def test_link_to_missing_node(self):
        self.links.append(link_row(nid="tsn-phy-9999"))
        self.assertError("does not exist")

    def test_link_type_checked(self):
        self.links[0]["link_type"] = "similar"
        self.assertError("link_type must be one of")

    def test_link_needs_reason(self):
        self.links[0]["reason"] = ""
        self.assertError("reason is empty")

    def test_unlinked_item_warns(self):
        self.links = []
        rep = self.run_validate()
        self.assertTrue(any("not linked" in w for w in rep.warnings))


class TestNoIndividualChildren(Fixture):
    def test_child_name_column_rejected(self):
        self.items["elof"][0]["child_name"] = "Sam"
        self.assertError("individual child")

    def test_date_of_birth_rejected(self):
        self.nodes[0]["notes"] = "born 03/04/2022"
        self.assertError("date of birth")

    def test_email_rejected(self):
        self.links[0]["reason"] = "ask parent@example.com"
        self.assertError("e-mail")

    def test_child_records_folder_rejected(self):
        (self.root / "children").mkdir()
        self.assertError("individual children")

    def test_other_csv_files_are_scanned(self):
        write(self.root / "review/notes.csv", ["dob"], [{"dob": "2021"}])
        self.assertError("individual child")


class TestRealRepository(unittest.TestCase):
    def test_repository_passes_validation(self):
        rep, counts = validate.validate(REPO)
        self.assertEqual(rep.errors, [])
        self.assertGreater(counts["items"], 0)


class TestAges(unittest.TestCase):
    def test_display(self):
        self.assertEqual(months_to_display(0), "birth")
        self.assertEqual(months_to_display(9), "9 months")
        self.assertEqual(months_to_display(12), "1 year")
        self.assertEqual(months_to_display(18), "1 year 6 months")
        self.assertEqual(months_to_display(60), "5 years")
        self.assertEqual(range_to_display(16, 36), "typically 1 year 4 months to 3 years")

    def test_rejects_non_whole_months(self):
        for bad in (1.5, -1, "12", True):
            with self.assertRaises(ValueError):
                months_to_display(bad)


if __name__ == "__main__":
    unittest.main()
