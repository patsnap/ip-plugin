"""Offline contract checks; all patent records here are synthetic fixtures."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import adapt_mcp as adapter
import merge_candidates as merger
import render_html_report as renderer
import workflow_state


def search(ids, total=None):
    return {"status": "success", "data": {"total_hits": total, "returned_count": len(ids), "docs": [
        {"id": identifier, "pn": [f"TEST-{identifier}"], "title": f"测试文献 {identifier}",
         "assignees": ["测试机构"], "publication_date": 20200101,
         "view_url": f"https://example.com/patent/{identifier}?signed=original"}
        for identifier in ids
    ]}}


def fixtures():
    features = [{"feature_id": f"F{i}", "text": f"测试结构 {i}", "importance": "core" if i == 1 else "general",
                 "evidence": [{"source": "text", "quote": f"测试结构 {i}"}]} for i in range(1, 5)]
    extracted = adapter.feature_rows({"status": "completed", "data": {"items": [{"data": {
        "subject": "测试方案", "features": features}, "error": None}]}})
    state = workflow_state.default_state("offline-fixture", "用于离线验证的测试方案", "CN")
    state["feature_extract_result"] = extracted
    state["summary_result"] = {"tech_subject": "离线验证样本（非真实查新结论）", "tech_solution": "测试技术方案",
                               "tech_problem": "验证适配", "tech_efficacy": "不作业务判断", "core_points": ["测试结构 1"]}
    state["search_results"]["semantic"] = adapter.search_rows(search([str(i) for i in range(1, 8)], 100))
    state["candidate_patents"] = merger.merge_candidate_patents(state["search_results"]["semantic"], [])
    state["comparison_patents"] = state["candidate_patents"][:6]
    state["search_queries"] = {"semantic": "测试技术方案", "paper": "测试机构的测试机制"}
    state["failed_searches"] = [{"branch": "website", "reason": "当前服务未提供网页检索，未执行"}]
    state["novelty_review_with_suggestions_result"] = {
        "novelty_conclusion": "待确认", "creativity_conclusion": "待确认", "source": "local_analysis",
        "reviews": [{"review_type": "新颖性评述", "content": "仅为适配验证，缺少真实公开时点依据。"},
                    {"review_type": "创造性评述", "content": "仅为适配验证，不作真实创造性判断。"}],
        "summary": "本报告用于离线验证。", "suggestions": [{"title": "主要风险", "content": "测试数据不能作为查新证据。"}]}
    actual = [{**f, "feature_id": f"CC-{f['feature_id']}"} for f in reversed(features)]
    outcomes = ["disclosed", "partially_disclosed", "not_disclosed", "unknown"]
    patents = [{"patent_id": doc["patent_id"], "pn": doc["PN_STR"], "comparisons": [
        {"proposal_feature_ids": [f"CC-{f['feature_id']}"], "comparison_result": outcome,
         "patent_feature": f"文献中的测试内容 {i}", "reason": "离线验证理由",
         "patent_evidence": [{"quote": f"原文测试内容 {i}", "source": "description",
                              "location": {"section": "description", "start": i, "end": i + 1}, "paragraph": "[0001]"}]}
        for i, (f, outcome) in enumerate(zip(features, outcomes), 1)
    ]} for doc in state["comparison_patents"]]
    patents[-1] = {"patent_id": "6", "pn": "TEST-6", "error": {"reason": "测试超时"}}
    response = {"status": "partial", "errors": [{"reason": "测试超时"}], "data": {
        "purpose": "novelty", "proposal_features": {"features": actual, "subject": "测试方案"},
        "patents": list(reversed(patents))}}
    return state, response


class AdaptationTests(unittest.TestCase):
    def test_complete_response_wrappers_and_rejection(self):
        raw = search(["1"])
        self.assertEqual(adapter.payload({"structuredContent": raw}), raw)
        self.assertEqual(adapter.payload({"content": [{"type": "text", "text": json.dumps(raw)}]}), raw)
        for value in ({"status": "error", "data": {}}, {"data": {}},
                      {"isError": True, "structuredContent": raw},
                      {"content": [{"type": "text", "text": "truncated {"}]},
                      {"content": [{"type": "text", "text": json.dumps(raw)}] * 2}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                adapter.payload(value)

    def test_original_links_metadata_and_no_input_mutation(self):
        raw = search(["1", "2"])
        original = copy.deepcopy(raw)
        docs = adapter.search_rows(raw)
        self.assertEqual(raw, original)
        self.assertEqual(docs[0]["PN_STR"], "TEST-1")
        self.assertEqual(docs[0]["applicant"], ["测试机构"])
        self.assertEqual(renderer.patent_url(docs[0]), raw["data"]["docs"][0]["view_url"])
        self.assertEqual(renderer.patent_url({"patent_id": "1"}), "")
        self.assertNotIn("href=", renderer.link("plain", "javascript:alert(1)"))

    def test_three_rounds_unknown_total_dedup_and_zero_hits(self):
        state = workflow_state.default_state("test", "方案", "CN")
        for number, ids in enumerate((["1", "2"], ["2", "3"], []), 1):
            request = {"round_no": number, "query": {"query_no": f"BQ{number}", "query": f"测试式{number}",
                       "boolean_query": f"opaque-{number}", "reason": "本地调整"}}
            state["search_results"]["boolean"] = adapter.boolean_rounds(search(ids), state, request)
        rounds = state["search_results"]["boolean"]
        self.assertIsNone(rounds[0]["hit_count"])
        self.assertEqual(rounds[-1]["status"], "success")
        self.assertEqual(rounds[-1]["returned_count"], 0)
        self.assertEqual(rounds[-1]["merged_patents"][0]["patent_id"], "2")
        self.assertEqual(len(rounds[-1]["merged_patents"]), 3)
        self.assertNotIn("score", rounds[-1]["merged_patents"][0])

    def test_top50_is_selection_not_raw_truncation(self):
        docs = adapter.search_rows(search([str(i) for i in range(80)]))
        candidates = merger.merge_candidate_patents(docs, docs[40:])
        self.assertEqual(len(candidates), 50)
        self.assertEqual(len(docs), 80)
        self.assertEqual(len({row["patent_id"] for row in candidates}), 50)

    def test_reordered_feature_ids_and_documents(self):
        state, response = fixtures()
        original = copy.deepcopy(response)
        compared = adapter.comparison_rows(response, state)
        self.assertEqual(response, original)
        self.assertEqual([doc["patent_id"] for doc in compared["final_res"]], ["1", "2", "3", "4", "5", "6"])
        self.assertEqual([row["type"] for row in compared["final_res"][0]["features"]],
                         ["public", "partial", "not_public", "unknown"])
        self.assertEqual(compared["final_res"][-1]["status"], "failed")
        self.assertTrue(all(row["type"] == "unknown" for row in compared["final_res"][-1]["features"]))
        self.assertEqual(compared["final_res"][0]["features"][0]["patent_evidence"][0]["quote"], "原文测试内容 1")

    def test_changed_feature_with_same_id_and_missing_evidence_stay_unknown(self):
        state, response = fixtures()
        response["data"]["proposal_features"]["features"][-1]["text"] = "另一个不相同的结构"
        for patent in response["data"]["patents"]:
            for row in patent.get("comparisons", []):
                if row["comparison_result"] == "partially_disclosed":
                    row["patent_evidence"] = []
        rows = adapter.comparison_rows(response, state)["final_res"][0]["features"]
        self.assertEqual([row["type"] for row in rows[:2]], ["unknown", "unknown"])

    def test_missing_document_never_borrows_another_title(self):
        state, response = fixtures()
        response["data"]["patents"] = response["data"]["patents"][:1]
        docs = adapter.comparison_rows(response, state)["final_res"]
        self.assertEqual(docs[0]["TITLE"], "测试文献 1")
        self.assertEqual(docs[0]["status"], "failed")
        self.assertTrue(all(row["type"] == "unknown" for row in docs[0]["features"]))

    def test_duplicate_service_feature_ids_never_share_evidence(self):
        for duplicate in ("different_text", "same_text", "missing_text"):
            with self.subTest(duplicate=duplicate):
                state, response = fixtures()
                actual = response["data"]["proposal_features"]["features"]
                if duplicate == "different_text":
                    actual[-2]["feature_id"] = "CC-F1"
                else:
                    extra = copy.deepcopy(actual[-1])
                    if duplicate == "missing_text":
                        extra.pop("text")
                    actual.append(extra)
                original = copy.deepcopy(response)
                compared = adapter.comparison_rows(response, state)
                rows = compared["final_res"][0]["features"]
                ambiguous = rows[:2] if duplicate == "different_text" else rows[:1]
                for row in ambiguous:
                    self.assertEqual(row["type"], "unknown")
                    self.assertEqual(row["patent_evidence"], [])
                    self.assertEqual(row["comparisons"], [])
                    self.assertIn("重复", row["reason"])
                self.assertEqual(rows[2]["type"], "not_public")
                self.assertEqual(rows[2]["patent_evidence"][0]["quote"], "原文测试内容 3")
                warnings = compared["alignment_warnings"]
                self.assertTrue(any(w["patent_id"] == "1" and w["feature_id"] == "F1" for w in warnings))
                self.assertEqual(compared["proposal_features"], response["data"]["proposal_features"])
                self.assertEqual(response, original)

    def test_unverified_first_document_is_not_closest_or_basis_for_advice(self):
        for problem in ("failed", "unknown", "no_quote", "missing_only"):
            with self.subTest(problem=problem):
                state, response = fixtures()
                first = next(doc for doc in response["data"]["patents"] if doc["patent_id"] == "1")
                if problem == "failed":
                    first["error"] = {"reason": "首篇测试超时"}
                else:
                    for row in first["comparisons"]:
                        if problem == "no_quote":
                            row["patent_evidence"] = []
                        else:
                            row["comparison_result"] = "unknown" if problem == "unknown" else "not_disclosed"
                state["feature_comparison_result"] = adapter.comparison_rows(response, state)
                original = copy.deepcopy(state)
                adapted = renderer.adapt_workflow_state(state)
                docs = renderer.comparison_docs(adapted)
                self.assertEqual(renderer.closest_doc(adapted), {})
                self.assertEqual([doc["patent_id"] for doc in docs], ["1", "2", "3", "4", "5", "6"])
                insights = renderer.render_executive_insights(adapted, docs, "待确认", "待确认", "建议申请")
                self.assertIn("最接近现有技术待确认", insights)
                self.assertNotIn("最接近现有技术为", insights)
                self.assertNotIn("当前未识别到", insights)
                self.assertNotIn("以现有关键区别为主线推进专利申请", insights)
                html = renderer.render_html(state, "", renderer.DEFAULT_TEMPLATE.read_text())
                self.assertNotIn('class="doc-role">最接近', html)
                self.assertNotIn('class="doc-card is-closest"', html)
                for number in range(1, 7):
                    self.assertIn(f"TEST-{number}", html)
                if problem == "failed":
                    self.assertIn("首篇测试超时", html)
                self.assertEqual(state, original)

    def test_verified_first_document_keeps_closest_summary_and_badge(self):
        state, response = fixtures()
        state["feature_comparison_result"] = adapter.comparison_rows(response, state)
        adapted = renderer.adapt_workflow_state(state)
        self.assertEqual(renderer.closest_doc(adapted)["patent_id"], "1")
        html = renderer.render_html(state, "", renderer.DEFAULT_TEMPLATE.read_text())
        self.assertIn("最接近现有技术为 TEST-1", html)
        self.assertEqual(html.count('class="doc-role">最接近'), 1)
        self.assertIn("候选未公开区别：测试结构 3", html)

    def test_boolean_summary_preserves_zero_rounds_and_fallback(self):
        for counts in ((2, 0, 1), (0, 2, 1), (2, 1, 0), (0, 0, 0)):
            with self.subTest(counts=counts):
                state, response = fixtures()
                state["feature_comparison_result"] = adapter.comparison_rows(response, state)
                for number, count in enumerate(counts, 1):
                    request = {"round_no": number, "query": {"query": f"测试式{number}",
                               "boolean_query": f"opaque-{number}"}}
                    state["search_results"]["boolean"] = adapter.boolean_rounds(
                        search([str(i) for i in range(count)]), state, request)
                expected = " / ".join(str(count) for count in counts)
                self.assertEqual(renderer.boolean_round_result_summary(state, 99), expected)
                html = renderer.render_html(state, "", renderer.DEFAULT_TEMPLATE.read_text())
                self.assertIn(f'class="metric-summary-value">{expected}</div>', html)
        self.assertEqual(renderer.boolean_round_result_summary({"search_results": {}}, 7), "7")

    def test_report_has_all_selected_columns_evidence_and_real_queries(self):
        state, response = fixtures()
        state["feature_comparison_result"] = adapter.comparison_rows(response, state)
        html = renderer.render_html(state, renderer.DEFAULT_STYLE.read_text(), renderer.DEFAULT_TEMPLATE.read_text())
        self.assertNotIn("{{", html)
        self.assertNotIn("data-preview-style", html)
        self.assertIn("data:image/png;base64,", html)
        for value in ("TEST-6", "部分公开", "待确认", "原文测试内容 1", "[0001]", "测试超时", "当前服务未提供网页检索，未执行"):
            self.assertIn(value, html)
        adapted = renderer.adapt_workflow_state(state)
        self.assertEqual(len(renderer.comparison_docs(adapted)), 6)
        self.assertNotIn("website", adapted["search_queries"])

    def test_unknown_coverage_is_not_missing(self):
        html = renderer.render_coverage({"_counts": {"public": 1, "unknown": 2}, "_expected_feature_count": 4})
        self.assertIn("✕ 0 / ? 3", html)
        self.assertIn("coverage-unknown", html)

    def test_empty_or_all_unknown_comparison_blocks_export(self):
        state, _ = fixtures()
        for comparison in ({"final_res": []}, {"final_res": [{"patent_id": "1", "features": [{"type": "unknown"}]}]}):
            state["feature_comparison_result"] = comparison
            with self.assertRaises(ValueError):
                renderer.render_html(state, "", renderer.DEFAULT_TEMPLATE.read_text())

    def test_process_language_guard_still_applies(self):
        state, response = fixtures()
        state["feature_comparison_result"] = adapter.comparison_rows(response, state)
        state["novelty_review_with_suggestions_result"]["reviews"][0]["content"] = "特征对比表显示方案有区别"
        with self.assertRaises(ValueError):
            renderer.render_html(state, "", renderer.DEFAULT_TEMPLATE.read_text())

    def test_cli_state_adapter_merger_and_export(self):
        state, response = fixtures()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            state_path, raw_path, adapted_path = [folder / name for name in ("state.json", "raw.json", "comparison.json")]
            workflow_state.write_json(state_path, state)
            workflow_state.write_json(raw_path, {"structuredContent": response})
            commands = [
                ["adapt_mcp.py", "comparison", "--response", str(raw_path), "--state", str(state_path), "--out", str(adapted_path)],
                ["workflow_state.py", "set", str(state_path), "feature_comparison_result", str(adapted_path)],
                ["merge_candidates.py", "--input", str(state_path), "--out", str(folder / "candidates.json")],
                ["render_html_report.py", "--state", str(state_path), "--out", str(folder / "report.html"), "--print-path"],
            ]
            for script, *args in commands:
                run = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args], capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stderr)
            self.assertTrue((folder / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
