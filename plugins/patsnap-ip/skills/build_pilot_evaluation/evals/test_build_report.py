"""File generation and input integrity checks; no business service calls."""

import copy
import importlib.util
import json
import tempfile
import unittest
import sys
from pathlib import Path

from docx import Document


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location("build_report", ROOT / "scripts" / "build_report.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
from report_charts import select_rows, summarize, validate_chart_data


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "evals" / "sample-session.json").read_text(encoding="utf-8"))
        self.template = MODULE.load_template()

    def test_content_and_complete_ledger_survive_word_roundtrip(self):
        data = copy.deepcopy(self.data)
        rows = data["sections"]["appendix"]["tables"]["calls"]
        rows.extend([[f"LONG-{i}", "结果读取", "未知", "较长结果说明" * 35, f"原始消息 {i}"] for i in range(40)])
        data["chart_data"]["calls"].extend([
            {"id": f"LONG-{i}", "server": "patsnap-ip", "tool": "bulk_filter", "status": "unknown", "duration_seconds": None}
            for i in range(40)
        ])
        with tempfile.TemporaryDirectory() as directory:
            output = MODULE.build_document(data, Path(directory) / "report.docx")
            doc = Document(output)
            expected_rows = []
            for section in self.template["sections"]:
                for table in section["tables"]:
                    expected_rows.extend(MODULE.generated_tool_rows(data["chart_data"]) if table.get("generated") else data["sections"][section["key"]]["tables"][table["key"]])
            actual_rows = [[c.text for c in row.cells] for table in doc.tables for row in table.rows[1:]]
            self.assertEqual(actual_rows, expected_rows)
            self.assertEqual(sum(p.style.name == "Heading 1" for p in doc.paragraphs), 8)
            self.assertEqual(len(doc.inline_shapes), 1)
            with self.assertRaises(FileExistsError):
                MODULE.build_document(data, output)

    def test_missing_sections_and_bad_cells_rejected_before_writing(self):
        mutations = [
            lambda d: d["sections"].pop("appendix"),
            lambda d: d["sections"]["statistics"]["tables"]["metrics"][0].pop(),
            lambda d: d["sections"]["conclusion"].update(paragraphs=["bad\x00value"]),
            lambda d: d.update(template_version="999"),
            lambda d: d["chart_data"]["calls"][0].update(server="other-mcp"),
            lambda d: d["chart_data"]["calls"][0].update(duration_seconds=float("nan")),
            lambda d: d["chart_data"]["calls"][0].update(duration_seconds=-1),
            lambda d: d["chart_data"]["calls"][0].update(duration_seconds=True),
            lambda d: d["chart_data"]["calls"][0].update(id="missing-in-ledger"),
            lambda d: d["chart_data"]["calls"].append(copy.deepcopy(d["chart_data"]["calls"][0])),
            lambda d: d["chart_data"].update(calls=[]),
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

    def test_chart_numbers_keep_unknown_durations_separate_from_zero(self):
        data = copy.deepcopy(self.data["chart_data"])
        data["calls"][0]["duration_seconds"] = None
        data["calls"][1]["duration_seconds"] = 0
        validate_chart_data(data, {"patsnap-ip"})
        facts = summarize(data)
        self.assertEqual(facts["count"], 8)
        self.assertEqual(facts["known"], 7)
        self.assertEqual(facts["seconds"], 12)
        self.assertEqual(facts["statuses"]["failed"], 1)
        tool = next(t for t in facts["tools"] if t["label"].endswith("search_patent"))
        self.assertEqual((tool["known"], tool["seconds"]), (1, 0))

    def test_top_tools_aggregation_preserves_totals(self):
        rows = [{"label": f"tool-{i}", "count": i + 1, "known": i, "seconds": i * 2} for i in range(20)]
        for metric in ("count", "seconds"):
            selected = select_rows(rows, metric)
            self.assertEqual(len(selected), 7)
            for key in ("count", "known", "seconds"):
                self.assertEqual(sum(x[key] for x in selected), sum(x[key] for x in rows))

    def test_complete_zero_and_missing_data_do_not_create_misleading_charts(self):
        for coverage, reason in (("complete", None), ("unknown", "历史调用记录不可取得")):
            with self.subTest(coverage=coverage), tempfile.TemporaryDirectory() as directory:
                data = MODULE.blank_report(self.template)
                data["chart_data"] = {"coverage": coverage, "reason": reason, "calls": []}
                if coverage == "complete":
                    data["sections"]["appendix"]["tables"]["calls"] = [["无调用", "不适用", "不适用", "不适用", "完整范围"]]
                path = MODULE.build_document(data, Path(directory) / "empty.docx")
                doc = Document(path)
                self.assertEqual(len(doc.inline_shapes), 0)
                text = "\n".join(p.text for p in doc.paragraphs)
                self.assertIn("图表不适用" if coverage == "complete" else reason, text)


if __name__ == "__main__":
    unittest.main()
