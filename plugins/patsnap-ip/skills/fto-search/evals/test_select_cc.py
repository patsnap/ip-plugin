"""Offline integration checks using synthetic records, never live MCP results.

Run: python3 -m unittest discover -s evals -p 'test_*.py'
"""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "select_cc.py"
SPEC = importlib.util.spec_from_file_location("select_cc", SCRIPT)
select = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(select)


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="fto-selection-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        # This arbitrary fixture shape is NOT a claimed service output schema.
        self.source = self.root / "synthetic-result.json"
        self.write(self.source, {"fixture_rows": [{"identity": f"p{i}", "evidence": "synthetic"} for i in range(25)]})
        self.receipt = {
            "schema_version": "fto-screening-evidence-2", "results_complete": True,
            "sources": [select.file_record(self.source)[0]],
            "submitted_pns": [f"CN{i:08}B" for i in range(25)],
            "identity_remaps": [],
            "unresolved_pns": [],
            "nonreturned_pns": [f"CN{i:08}B" for i in range(2)],
            "records": [{"patent_id": f"p{i}", "pn": f"CN{i:08}B",
                         "evidence_refs": [{"source_index": 1, "pointer": f"/fixture_rows/{i}"}]}
                        for i in range(2, 25)]}
        self.normalized = self.root / "screening.json"
        self.write(self.normalized, self.receipt)
        self.catalog = select.prepare_catalog([self.normalized], "SYNTHETIC", "v1", "Test only")
        self.choice = {"schema_version": "fto-cc-choice-3", "catalog_sha256": self.catalog["catalog_sha256"],
                       "strategy": "all", "evidence_mode": "claims",
                       "selected_patent_ids": [f"p{i}" for i in range(2, 25)]}
        self.choice_path = self.root / "choice.json"
        self.action = self.root / "action.txt"
        self.action.write_text("SYNTHETIC TEST FIXTURE; not a real user authorization", encoding="utf-8")

    def write(self, path, value):
        path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def selection(self):
        self.write(self.choice_path, self.choice)
        return select.confirm_selection(self.catalog, self.choice_path, self.action)

    def test_returned_candidates_and_original_positions(self):
        self.assertEqual(self.catalog["candidate_count"], 23)
        row = self.catalog["candidates"][0]
        self.assertEqual(row["screening_decision"], "returned_candidate")
        self.assertEqual(row["origins"][0]["screening_position"], 1)

    def test_all_batches_and_validate(self):
        selection = self.selection()
        self.assertEqual([len(b["patent_ids"]) for b in selection["batches"]], [10, 10, 3])
        self.assertEqual(len(select.validate_selection(self.catalog, selection)), 23)
        self.assertEqual(select.ready_batch(selection, 3), ["p22", "p23", "p24"])

    def test_manual_subset(self):
        self.choice.update(strategy="subset", subset_method="manual", selected_patent_ids=["p8", "p3"])
        selection = self.selection()
        self.assertEqual(selection["patent_ids"], ["p3", "p8"])
        self.assertEqual(selection["deferred_count"], 21)

    def test_failure_and_incomplete_results_block(self):
        for mutate in [lambda r: r.update(results_complete=False),
                       lambda r: r["nonreturned_pns"].pop(),
                       lambda r: r["records"].pop(),
                       lambda r: r["records"].append(copy.deepcopy(r["records"][0])),
                       lambda r: r["records"][0].update(evidence_refs=[])]:
            with self.subTest(mutate=mutate):
                receipt = copy.deepcopy(self.receipt)
                mutate(receipt)
                with self.assertRaises(ValueError):
                    select.screening_items(receipt)

    def test_invalid_source_or_pointer_blocks(self):
        for key, value in [("source_index", 2), ("source_index", True),
                           ("pointer", "/fixture_rows/90"), ("pointer", "/fixture_rows/-1"),
                           ("pointer", "/fixture_rows/01"), ("pointer", "/x~"), ("pointer", "")]:
            with self.subTest(key=key, value=value):
                receipt = copy.deepcopy(self.receipt)
                receipt["records"][0]["evidence_refs"][0][key] = value
                with self.assertRaises(ValueError):
                    select.screening_items(receipt)
        self.assertEqual(select.evidence_value({"a/b": {"~": "quote"}}, "/a~1b/~0"), "quote")

    def test_verified_publication_to_grant_remap(self):
        receipt = copy.deepcopy(self.receipt)
        row = receipt["records"][0]
        original = row["pn"]
        granted = original[:-1] + "U"
        row["pn"] = granted
        receipt["identity_remaps"] = [{"input_pn": original, "returned_pn": granted,
                                       "reason": "synthetic verified application identity"}]
        self.assertEqual(select.screening_items(receipt)[0]["pn"], granted)
        receipt["identity_remaps"] = []
        with self.assertRaises(ValueError):
            select.screening_items(receipt)

    def test_raw_service_shape_not_guessed(self):
        for value in [[], {"result": [{"patent_id": "p2", "pn": "CN2B"}]}, {"results": [], "unresolved_pns": []}]:
            with self.assertRaises(ValueError):
                select.screening_items(value)

    def test_changed_original_source_blocks_frozen_catalog(self):
        selection = self.selection()
        self.write(self.source, {"fixture_rows": []})
        with self.assertRaises(ValueError):
            select.validate_selection(self.catalog, selection)

    def test_choice_requires_both_decisions_and_full_all_set(self):
        for key in ["strategy", "evidence_mode"]:
            original = self.choice.pop(key)
            with self.assertRaises(ValueError):
                self.selection()
            self.choice[key] = original
        self.choice["selected_patent_ids"].pop()
        with self.assertRaises(ValueError):
            self.selection()

    def test_metadata_unknowns_retained(self):
        catalog = copy.deepcopy(self.catalog)
        catalog["candidates"][0]["display"] = {"legal_status": "active"}
        catalog["candidates"][1]["display"] = {"legal_status": "inactive"}
        eligible, unknown = select.filtered_candidates(catalog, {"legal_status": ["active"]})
        self.assertEqual((len(eligible), len(unknown)), (22, 21))

    def test_fulltext_gate_and_changed_evidence(self):
        self.choice["evidence_mode"] = "fulltext"
        selection = self.selection()
        with self.assertRaises(ValueError):
            select.ready_batch(selection, 1)
        analysis = self.root / "analysis.txt"
        analysis.write_text("Synthetic analysis", encoding="utf-8")
        reviews = [{"patent_id": pid, "status": "complete", "source_record": select.file_record(self.source)[0],
                    "analysis_record": select.file_record(analysis)[0]} for pid in selection["batches"][0]["patent_ids"]]
        evidence = {"schema_version": "fto-fulltext-review-1", "selection_sha256": select.sha(select.canonical(selection)), "reviews": reviews}
        self.assertEqual(len(select.ready_batch(selection, 1, evidence)), 10)
        with self.assertRaises(ValueError):
            select.ready_batch(selection, 2, evidence)
        analysis.write_text("Changed", encoding="utf-8")
        with self.assertRaises(ValueError):
            select.ready_batch(selection, 1, evidence)

    def test_cli_prepare_confirm_validate(self):
        catalog_path = self.root / "catalog.json"
        html_path = self.root / "select.html"
        selection_path = self.root / "selection.json"
        commands = [
            ["prepare", "--screening", str(self.normalized), "--case-id", "SYNTHETIC", "--input-version", "v1",
             "--scope", "Test only", "--out", str(catalog_path), "--html", str(html_path)],
            ["confirm", "--catalog", str(catalog_path), "--choice", str(self.choice_path), "--user-action", str(self.action), "--out", str(selection_path)],
            ["validate", "--catalog", str(catalog_path), "--selection", str(selection_path), "--batch", "3"]]
        self.write(self.choice_path, self.choice)
        for command in commands:
            result = subprocess.run([sys.executable, str(SCRIPT), *command], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('screeningUnknown', html_path.read_text(encoding="utf-8"))
        self.assertNotIn('__CATALOG_JSON__', html_path.read_text(encoding="utf-8"))

    def test_explicit_languages_keep_the_same_candidate_data(self):
        for language, title in (("zh", "确定 CC 范围与全文策略"), ("en", "Choose CC scope and evidence depth")):
            with self.subTest(language=language):
                catalog = select.prepare_catalog([self.normalized], "SYNTHETIC", "v1", "Test only", language=language)
                self.assertEqual(catalog["output_language"], language)
                page = select.render_html(catalog)
                self.assertIn(f'<html lang="{language}">', page)
                self.assertIn(title, page)
                self.assertEqual(catalog["candidates"], self.catalog["candidates"])

    def test_html_escapes_source_text(self):
        self.catalog["scope"] = '</script><script>alert(1)</script>'
        self.assertNotIn(self.catalog["scope"], select.render_html(self.catalog))


if __name__ == "__main__":
    unittest.main()
