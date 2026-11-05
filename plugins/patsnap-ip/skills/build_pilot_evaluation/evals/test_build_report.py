"""File generation and input integrity checks; no business service calls."""

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from docx import Document


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_report", ROOT / "scripts" / "build_report.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "evals" / "sample-session.json").read_text(encoding="utf-8"))
        self.template = MODULE.load_template()

    def test_content_and_complete_ledger_survive_word_roundtrip(self):
        data = copy.deepcopy(self.data)
        rows = data["sections"]["appendix"]["tables"]["calls"]
        rows.extend([[f"LONG-{i}", "结果读取", "未知", "较长结果说明" * 35, f"原始消息 {i}"] for i in range(40)])
        with tempfile.TemporaryDirectory() as directory:
            output = MODULE.build_document(data, Path(directory) / "report.docx")
            doc = Document(output)
            expected_rows = [row for section in data["sections"].values() for table in section["tables"].values() for row in table]
            actual_rows = [[c.text for c in row.cells] for table in doc.tables for row in table.rows[1:]]
            self.assertEqual(actual_rows, expected_rows)
            self.assertEqual(sum(p.style.name == "Heading 1" for p in doc.paragraphs), 8)
            with self.assertRaises(FileExistsError):
                MODULE.build_document(data, output)

    def test_missing_sections_and_bad_cells_rejected_before_writing(self):
        mutations = [
            lambda d: d["sections"].pop("appendix"),
            lambda d: d["sections"]["statistics"]["tables"]["tools"][0].pop(),
            lambda d: d["sections"]["conclusion"].update(paragraphs=["bad\x00value"]),
            lambda d: d.update(template_version="999"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "invalid.docx"
            for mutation in mutations:
                with self.subTest(mutation=mutation):
                    data = copy.deepcopy(self.data)
                    mutation(data)
                    with self.assertRaises(ValueError):
                        MODULE.build_document(data, output)
                    self.assertFalse(output.exists())

    def test_blank_preview_is_explicit_and_valid(self):
        MODULE.validate_report(MODULE.blank_report(self.template), self.template)


if __name__ == "__main__":
    unittest.main()
