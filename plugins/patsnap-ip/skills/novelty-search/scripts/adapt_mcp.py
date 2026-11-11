#!/usr/bin/env python3
"""Adapt complete PatSnap IP responses to the local report schema.

This local converter makes no network calls. Original responses must be kept
separately; these report fields never replace the tool's evidence archive.
"""
from __future__ import annotations

import argparse
import copy
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from workflow_state import read_json, write_json


def payload(value: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("isError"):
        raise ValueError("Expected a complete successful tool response")
    if "structuredContent" in value:
        value = value["structuredContent"]
    elif "content" in value:
        parsed = []
        for block in value["content"]:
            if block.get("type") == "text":
                try:
                    candidate = json.loads(block["text"])
                except (ValueError, KeyError):
                    continue
                if isinstance(candidate, dict):
                    parsed.append(candidate)
        if len(parsed) != 1:
            raise ValueError("Expected one complete JSON text response")
        value = parsed[0]
    if not isinstance(value, dict) or not isinstance(value.get("data"), dict):
        raise ValueError("Unknown response shape: expected an object with data")
    if value.get("status") not in {"success", "completed", "partial"}:
        raise ValueError(f"Tool did not complete: {value.get('status')}")
    if value.get("error_message") not in {None, "", "ok"}:
        raise ValueError(str(value["error_message"]))
    return value


def feature_rows(response: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    seen = set()
    items = response["data"].get("items")
    if not isinstance(items, list):
        raise ValueError("Missing feature data.items")
    for item in items:
        if item.get("error"):
            continue
        data = item.get("data")
        if not isinstance(data, dict) or not isinstance(data.get("features"), list):
            raise ValueError("Missing item features")
        for feature in data["features"]:
            identifier, text = feature.get("feature_id"), feature.get("text")
            if not identifier or not text or identifier in seen:
                raise ValueError("Missing or duplicate feature identity")
            if feature.get("importance") not in {"core", "general", "support"}:
                raise ValueError("Unknown feature importance")
            seen.add(identifier)
            rows.append({**copy.deepcopy(feature), "feature_num": identifier,
                         "feature_text_original": text, "weight": feature["importance"]})
    if not rows:
        raise ValueError("No usable extracted features")
    return rows


def normalize_patent(doc: dict[str, Any]) -> dict[str, Any]:
    identifier = doc.get("id")
    if not identifier:
        raise ValueError("Search document has no real id")
    numbers = doc.get("pn") or []
    if not isinstance(numbers, list):
        raise ValueError("Search pn must be an array")
    return {**copy.deepcopy(doc), "patent_id": identifier,
            "PN_STR": doc.get("patent_number") or next(iter(numbers), ""),
            "TITLE": doc.get("title") or "",
            "url": doc.get("view_url") or doc.get("url") or "",
            "applicant": doc.get("assignees") or []}


def search_rows(response: dict[str, Any]) -> list[dict[str, Any]]:
    docs = response["data"].get("docs")
    if not isinstance(docs, list):
        raise ValueError("Missing search data.docs; an empty list is valid")
    return [normalize_patent(doc) for doc in docs]


def boolean_rounds(response: dict[str, Any], state: dict[str, Any],
                   request: dict[str, Any]) -> list[dict[str, Any]]:
    """Keep all returned docs; rank cumulative boolean results using local RRF."""
    rounds = copy.deepcopy(state.get("search_results", {}).get("boolean", []))
    number = request.get("round_no")
    query = request.get("query")
    if number not in {1, 2, 3} or number != len(rounds) + 1:
        raise ValueError("Boolean rounds must be appended in sequence")
    if not isinstance(query, dict) or not query.get("boolean_query") or not query.get("query"):
        raise ValueError("Save the actual executable query and reference expression")
    docs = search_rows(response)
    rounds.append({"round_no": number, "query": copy.deepcopy(query),
                   "hit_count": response["data"].get("total_hits"),
                   "returned_count": len(docs), "result_count": len(docs),
                   "status": response["status"], "patents": docs})
    scores: dict[str, float] = defaultdict(float)
    merged: dict[str, dict[str, Any]] = {}
    for prior in rounds:
        seen = set()
        for rank, doc in enumerate(prior["patents"], 1):
            identifier = doc["patent_id"]
            if identifier in seen:
                continue
            seen.add(identifier)
            merged.setdefault(identifier, copy.deepcopy(doc))
            scores[identifier] += 1 / (60 + rank)
    ordered = sorted(merged, key=lambda key: (-scores[key], key))
    rounds[-1]["merged_patents"] = [
        {**merged[key], "boolean_rank": rank,
         "boolean_fusion_score": round(scores[key], 10), "ranking_source": "local_rrf"}
        for rank, key in enumerate(ordered, 1)
    ]
    return rounds


def keys(doc: dict[str, Any]) -> set[str]:
    values = [doc.get(k) for k in ("patent_id", "id", "PN_STR", "patent_number")]
    pn = doc.get("pn")
    values.extend(pn if isinstance(pn, list) else [pn])
    return {str(value) for value in values if value}


def normalized_text(value: str) -> str:
    return " ".join(value.split())


def comparison_rows(response: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
    data = response["data"]
    if data.get("purpose") != "novelty":
        raise ValueError("Expected novelty comparison, not FTO")
    baseline = state.get("feature_extract_result") or []
    selected = state.get("comparison_patents")
    if not isinstance(selected, list) or not selected or not baseline:
        raise ValueError("Save nonempty comparison_patents and extracted features first")
    proposal = data.get("proposal_features") or {}
    actual = proposal.get("features") or []
    patents = data.get("patents")
    if not isinstance(patents, list):
        raise ValueError("Missing comparison data.patents")
    # Feature IDs can be regenerated by the service. Text equality is required
    # even for equal IDs; position and semantic similarity cannot prove identity.
    id_counts = Counter(feature["feature_id"] for feature in actual if feature.get("feature_id"))
    text_ids: dict[str, list[str]] = defaultdict(list)
    for feature in actual:
        if feature.get("feature_id") and feature.get("text"):
            text_ids[normalized_text(feature["text"])].append(feature["feature_id"])
    warnings = []
    result = []
    for selected_doc in selected:
        matched = [doc for doc in patents if keys(doc) & keys(selected_doc)]
        doc = matched[0] if len(matched) == 1 else {}
        error = doc.get("error") or ({} if doc else {"reason": "Missing or ambiguous comparison document"})
        comparisons = doc.get("comparisons") or []
        if not isinstance(comparisons, list):
            raise ValueError("comparisons must be an array")
        rows = []
        for feature in baseline:
            text = feature["feature_text_original"]
            ids = text_ids.get(normalized_text(text), [])
            duplicate_id = any(id_counts[identifier] > 1 for identifier in ids)
            aligned = [row for row in comparisons
                       if len(ids) == 1 and not duplicate_id and ids[0] in row.get("proposal_feature_ids", [])]
            outcomes = {row.get("comparison_result") for row in aligned}
            outcome = next(iter(outcomes)) if len(outcomes) == 1 else "unknown"
            evidence = [copy.deepcopy(ev) for row in aligned for ev in row.get("patent_evidence", [])]
            # Without a verified source quote an affirmative disclosure claim
            # must remain unknown. Do not promote a generated summary to proof.
            if outcome in {"disclosed", "partially_disclosed"} and not any(ev.get("quote") for ev in evidence):
                outcome = "unknown"
            status = {"disclosed": "public", "partially_disclosed": "partial",
                      "not_disclosed": "not_public", "unknown": "unknown"}.get(outcome, "unknown")
            if error:
                status = "unknown"
            reason = "；".join(str(row.get("reason") or "") for row in aligned)
            if error:
                reason = json.dumps(error, ensure_ascii=False)
            elif not aligned:
                reason = ("对比返回的特征 ID 重复，无法确定证据归属" if duplicate_id
                          else "未取得可确定对齐的逐特征对比")
                warnings.append({"patent_id": selected_doc.get("patent_id"),
                                 "feature_id": feature["feature_id"], "reason": reason})
            rows.append({"feature_id": feature["feature_id"], "feature_num": feature["feature_id"],
                         "feature_text_original": text,
                         "comparison_feature": "；".join(str(row.get("patent_feature") or "") for row in aligned),
                         "type": status, "reason": reason, "patent_evidence": evidence,
                         "comparisons": copy.deepcopy(aligned)})
        result.append({**copy.deepcopy(selected_doc), "features": rows,
                       "status": "failed" if error else ("partial" if any(r["type"] == "unknown" for r in rows) else "success"),
                       "error": error or None})
    return {"final_res": result, "proposal_features": copy.deepcopy(proposal),
            "alignment_warnings": warnings, "source": "claim_chart",
            "status": response["status"], "errors": copy.deepcopy(response.get("errors", []))}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=["feature", "search", "boolean", "comparison"])
    parser.add_argument("--response", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--state")
    parser.add_argument("--request")
    args = parser.parse_args()
    try:
        response = payload(read_json(args.response))
        if args.kind == "feature":
            result = feature_rows(response)
        elif args.kind == "search":
            result = search_rows(response)
        elif args.kind == "boolean":
            if not args.state or not args.request:
                raise ValueError("boolean requires --state and --request")
            result = boolean_rounds(response, read_json(args.state), read_json(args.request))
        else:
            if not args.state:
                raise ValueError("comparison requires --state")
            result = comparison_rows(response, read_json(args.state))
        write_json(Path(args.out), result)
    except (ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
