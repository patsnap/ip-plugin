#!/usr/bin/env python3
"""
查新步骤 5 候选融合脚本。

把 4.1 语义检索 patents 与 4.2 最后一轮 merged_patents 融合为 candidate_patents，
供步骤 5/6/7 使用。使用语义/布尔加权融合方法；输入由 adapt_mcp.py
从本项目 MCP 的完整响应转换。融合分是本地排序值，不是服务返回的相关性分数。

用法:
    python3 merge_candidates.py --input <workflow_state.json> [--out <candidate.json>]

输入 JSON（二选一，脚本自动识别）:
    1. workflow_state.json（推荐）: 脚本从 search_results.semantic 取语义结果，
       从 search_results.boolean 三轮中取最后一轮的 merged_patents 作为布尔结果，
       取值规则由脚本内部决定，调用方无需手工构造中间文件。
    2. 独立列表格式: {"semantic_patents": [...], "boolean_patents": [...]}
       - semantic_patents: search_patent 语义结果的本地适配列表
       - boolean_patents:  三轮布尔检索的本地累积 merged_patents

输出: candidate_patents 数组 JSON（stdout 或 --out 文件）。
"""

import argparse
import json
import sys
from typing import Any


def get_patent_id(item: dict) -> str | None:
    return item.get("patent_id") or item.get("PATENT_ID") or item.get("_id") or item.get("id")


MERGED_CANDIDATE_BASE_FIELDS = {
    "patent_id", "PN_STR", "FAMILY_ID", "APNO_FACET", "TITLE",
    "semantic_score", "solr_score", "semantic_rank", "solr_rank",
    "final_score", "final_rank", "ranking_reason",
}
MERGED_CANDIDATE_INTERNAL_FIELDS = {
    "_id", "id", "PATENT_ID", "score", "raw_score", "best_score", "best_rank",
    "query_nos", "hit_count", "source_tags", "semantic_rank", "boolean_rank",
    "solr_rank", "final_score", "final_rank", "semantic_score", "solr_score",
    "ranking_reason",
}


def _normalize_language(value: Any) -> str:
    text = str(value or "").strip().lower().replace("_", "-")
    if text in {"en", "en-us", "en-gb", "english"}:
        return "en-US"
    if text in {"zh", "zh-cn", "zh-hans", "cn", "chinese", "中文"}:
        return "zh-CN"
    return "zh-CN"


def _localized_dict_value(value: dict[str, Any], language: str) -> Any:
    preferred = ("EN", "CN") if _normalize_language(language) == "en-US" else ("CN", "EN")
    for key in preferred:
        if value.get(key) not in (None, "", []):
            return value.get(key)
    return next((item for item in value.values() if item not in (None, "", [])), None)


def _candidate_title(item: dict[str, Any], language: str = "zh-CN") -> Any:
    title = item.get("TITLE") or item.get("title")
    if isinstance(title, dict):
        return _localized_dict_value(title, language)
    return title


def _candidate_pn(item: dict[str, Any]) -> Any:
    return item.get("PN_STR") or item.get("pn") or item.get("PN")


def _number_value(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _rank_norm(rank: int | None, total: int) -> float:
    if not rank or total <= 0:
        return 0.0
    return max(total - rank + 1, 0) / total


def _score_norm(score: float | None, max_score: float) -> float:
    if score is None or max_score <= 0:
        return 0.0
    return max(min(score / max_score, 1.0), 0.0)


def _copy_candidate_details(target: dict[str, Any], item: dict[str, Any]) -> None:
    for key, value in item.items():
        if key in MERGED_CANDIDATE_BASE_FIELDS or key in MERGED_CANDIDATE_INTERNAL_FIELDS:
            continue
        if value is not None:
            target[key] = value


def _build_candidate_ranking_reason(item: dict[str, Any], language: str = "zh-CN") -> str:
    semantic_rank = item.get("semantic_rank")
    solr_rank = item.get("solr_rank")
    semantic_score = item.get("semantic_score")
    solr_score = item.get("solr_score")
    final_score = item.get("final_score")

    if _normalize_language(language) == "en-US":
        hit_parts = []
        if semantic_rank:
            hit_parts.append(f"semantic search rank #{semantic_rank}")
        else:
            hit_parts.append("not found in semantic search")
        if solr_rank:
            hit_parts.append(f"boolean search rank #{solr_rank}")
        else:
            hit_parts.append("not found in boolean search")

        score_parts = []
        if semantic_score is not None:
            score_parts.append(f"semantic score {semantic_score:g}")
        if solr_score is not None:
            score_parts.append(f"boolean score {solr_score:g}")
        if final_score is not None:
            score_parts.append(f"merged score {final_score:g}")

        cohit_text = "; found by both routes" if semantic_rank and solr_rank else ""
        return "; ".join([", ".join(hit_parts), ", ".join(score_parts)]) + f"{cohit_text}."

    hit_parts = []
    if semantic_rank:
        hit_parts.append(f"语义检索第{semantic_rank}位")
    else:
        hit_parts.append("语义检索未命中")
    if solr_rank:
        hit_parts.append(f"布尔检索第{solr_rank}位")
    else:
        hit_parts.append("布尔检索未命中")

    score_parts = []
    if semantic_score is not None:
        score_parts.append(f"语义分{semantic_score:g}")
    if solr_score is not None:
        score_parts.append(f"布尔分{solr_score:g}")
    if final_score is not None:
        score_parts.append(f"融合分{final_score:g}")

    cohit_text = "，两路共同命中" if semantic_rank and solr_rank else ""
    return "；".join(["、".join(hit_parts), "、".join(score_parts)]) + f"{cohit_text}。"


def merge_candidate_patents(
    semantic_patents: list[dict[str, Any]],
    boolean_patents: list[dict[str, Any]],
    language: str = "zh-CN",
) -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}

    semantic_scores = [_number_value(item.get("score")) for item in semantic_patents]
    boolean_scores = [_number_value(item.get("score")) for item in boolean_patents]
    max_semantic_score = max([s for s in semantic_scores if s is not None] or [0.0])
    max_boolean_score = max([s for s in boolean_scores if s is not None] or [0.0])

    for rank, item in enumerate(semantic_patents, start=1):
        patent_id = get_patent_id(item)
        if not patent_id:
            continue
        target = merged.setdefault(str(patent_id), {"patent_id": str(patent_id)})
        target.update(
            {
                "PN_STR": _candidate_pn(item),
                "FAMILY_ID": item.get("FAMILY_ID"),
                "APNO_FACET": item.get("APNO_FACET"),
                "TITLE": _candidate_title(item, language),
                "semantic_score": _number_value(item.get("score")),
                "semantic_rank": rank,
            }
        )
        _copy_candidate_details(target, item)

    for rank, item in enumerate(boolean_patents, start=1):
        patent_id = get_patent_id(item)
        if not patent_id:
            continue
        target = merged.setdefault(str(patent_id), {"patent_id": str(patent_id)})
        for key, value in {
            "PN_STR": _candidate_pn(item),
            "FAMILY_ID": item.get("FAMILY_ID"),
            "APNO_FACET": item.get("APNO_FACET"),
            "TITLE": _candidate_title(item, language),
        }.items():
            if value is not None:
                target[key] = value
        target["solr_score"] = _number_value(item.get("score"))
        target["solr_rank"] = rank
        _copy_candidate_details(target, item)

    total_semantic = len(semantic_patents)
    total_boolean = len(boolean_patents)
    for item in merged.values():
        semantic_rank_part = _rank_norm(item.get("semantic_rank"), total_semantic)
        semantic_score_part = _score_norm(item.get("semantic_score"), max_semantic_score)
        boolean_rank_part = _rank_norm(item.get("solr_rank"), total_boolean)
        boolean_score_part = _score_norm(item.get("solr_score"), max_boolean_score)

        semantic_component = 0.75 * (0.7 * semantic_rank_part + 0.3 * semantic_score_part)
        boolean_component = 0.20 * (0.7 * boolean_rank_part + 0.3 * boolean_score_part)
        cohit_bonus = 0.05 if item.get("semantic_rank") and item.get("solr_rank") else 0.0
        item["final_score"] = round(semantic_component + boolean_component + cohit_bonus, 6)

    ordered = sorted(
        merged.values(),
        key=lambda item: (
            -item["final_score"],
            item.get("semantic_rank") or 999999,
            item.get("solr_rank") or 999999,
            item.get("PN_STR") or "",
            item["patent_id"],
        ),
    )
    for rank, item in enumerate(ordered, start=1):
        item["final_rank"] = rank
        item["ranking_reason"] = _build_candidate_ranking_reason(item, language)
    return ordered[:50]


def _extract_final_boolean_patents(boolean_rounds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """从 4.2 三轮布尔结果中取最后一轮的 merged_patents 作为最终布尔结果。

    优先取 round_no 最大的轮次；缺 round_no 时回退为数组末项。
    """
    rounds = [r for r in boolean_rounds if isinstance(r, dict)]
    if not rounds:
        return []
    if all(r.get("round_no") is not None for r in rounds):
        last_round = max(rounds, key=lambda r: r.get("round_no"))
    else:
        last_round = rounds[-1]
    return last_round.get("merged_patents") or []


def _load_inputs(payload: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str]:
    """从输入 JSON 中解析出 semantic_patents 与 boolean_patents。

    支持两种输入：
    1. workflow_state.json: 取 search_results.semantic 与 search_results.boolean 三轮
       中最后一轮的 merged_patents（推荐，取值规则由脚本内部决定）。
    2. 独立列表格式: {"semantic_patents": [...], "boolean_patents": [...]}。
    """
    search_results = payload.get("search_results")
    if isinstance(search_results, dict):
        semantic_patents = search_results.get("semantic") or []
        boolean_patents = _extract_final_boolean_patents(search_results.get("boolean") or [])
        return semantic_patents, boolean_patents, _normalize_language(payload.get("language"))
    return payload.get("semantic_patents") or [], payload.get("boolean_patents") or [], _normalize_language(payload.get("language"))


def main():
    parser = argparse.ArgumentParser(description="查新语义+布尔候选融合")
    parser.add_argument(
        "--input",
        required=True,
        help="workflow_state.json（脚本自动抽取语义/布尔结果），或独立列表格式 {semantic_patents, boolean_patents} JSON 文件",
    )
    parser.add_argument("--out", help="输出 candidate_patents JSON 文件；不传则打印到 stdout")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        payload = json.load(f)

    semantic_patents, boolean_patents, language = _load_inputs(payload)
    candidates = merge_candidate_patents(semantic_patents, boolean_patents, language=language)

    output = json.dumps(candidates, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"已融合 {len(candidates)} 条候选 -> {args.out}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
