"""Shared report components for offline PatSnap IP evaluation replays."""

from collections import Counter
from functools import lru_cache
from html import escape
from textwrap import wrap
import argparse
import importlib.util
import json
from pathlib import Path
import re
import shutil


HERE = Path(__file__).resolve().parent
CSS = (HERE / "report-style.css").read_text(encoding="utf-8")
NAVIGATION = (HERE / "report-navigation.js").read_text(encoding="utf-8")
COLUMNS = {
    "representatives": (
        "序号|专利号|公开／授权日|辖区|标题与技术说明|法律状态|评估价值|布局国家",
        "No.|Patent number|Publication/grant date|Jurisdiction|Title and technical description|Legal status|Assessed value|Jurisdictional coverage",
    ),
    "claim-comparison": (
        "权项限定（原文／翻译）|解释依据|客户方案|比对意见",
        "Claim limitation (original / translation)|Interpretive evidence|Customer implementation|Comparison opinion",
    ),
    "project-decision": (
        "决策维度|已取得证据及位置|判断／待核|决定性缺口|补证后如何影响建议",
        "Decision dimension|Evidence/location|Judgment/pending|Decisive gap|How new evidence changes recommendation",
    ),
    "project-recommendation": ("建议等级|说明", "Level|Explanation"),
    "portfolio-matrix": (
        "技术类别／方向|专利类型|已有覆盖|未来动作|证据状态|布局策略|已有权利的已核验地域|拟申请地域",
        "Category / direction|Patent type|Existing coverage|Future action|Evidence status|Strategy|Verified existing-rights regions|Proposed filing regions",
    ),
    "cp-0": ("字段|冻结记录", "Field|Frozen record"),
    "mining-evaluation": (
        "概念|技术|法律|市场|证据门槛|处置",
        "Concept|Technical|Legal|Market|Evidence gate|Disposition",
    ),
    "review-dimensions": ("维度|判断|简要依据", "Dimension|Judgment|Brief basis"),
}
SECTION_COUNTS = {"C": 5, "F": 6, "N": 11, "L": 13, "M": 6, "R": 3}
REQUIRED_TABLES = {
    "F": (),
    "N": ("project-decision", "project-recommendation"),
    "L": ("portfolio-matrix",),
    "M": ("cp-0", "mining-evaluation"),
    "R": ("review-dimensions",),
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def paragraph(text):
    return f"<p>{escape(str(text))}</p>"


def raw_receipt(record):
    result = record.get("result", {})
    if not isinstance(result, dict):
        return {}
    if isinstance(result.get("structuredContent"), dict):
        return result["structuredContent"]
    for item in result.get("content", []):
        if item.get("type") == "text":
            try:
                return json.loads(item["text"])
            except (ValueError, TypeError):
                pass
    return result


class Replay:
    def __init__(self, language):
        parser = argparse.ArgumentParser(description="Render an offline evaluation replay from saved receipts.")
        parser.add_argument("--run-dir", type=Path, required=True, help="Original evaluation folder containing work/ and outputs/")
        parser.add_argument("--output-dir", type=Path, required=True, help="New folder for the rendered report and evidence")
        parser.add_argument("--plugin-dir", type=Path, default=HERE.parent / "plugins" / "patsnap-ip")
        args = parser.parse_args()
        self.language = language
        self.english = language == "en"
        self.plugin = args.plugin_dir.resolve()
        self.version = read_json(self.plugin / "plugin.json")["version"]
        self.source = args.run_dir.resolve() / "outputs"
        if self.english:
            self.source /= "english-rerun"
        self.output = args.output_dir.resolve()
        case_book = read_json(self.source / "cases.json")
        self.cases = case_book["cases"]
        self.date = case_book["date"]
        self.source_version = case_book["version"]
        self.editorial = read_json(args.run_dir / "work" / ("en-editorial.json" if self.english else "editorial.json"))
        self.reports = self.output / "reports"
        self.output.mkdir(parents=True, exist_ok=False)
        self.reports.mkdir()
        shutil.copytree(self.source / "evidence", self.output / "evidence")
        self.links = []

    def tr(self, chinese, english):
        return english if self.english else chinese

    @lru_cache(maxsize=None)
    def records(self, cid):
        records = [read_json(path) for path in sorted((self.source / "evidence" / cid).glob("*.json"))]
        return [record for record in records if isinstance(record, dict) and "tool" in record]

    @lru_cache(maxsize=None)
    def corpus(self, cid):
        docs = {}
        for record in self.records(cid):
            data = raw_receipt(record)
            for doc in data.get("data", {}).get("docs", []):
                number = doc.get("pn") or doc.get("patent_number")
                if isinstance(number, list):
                    number = number[0] if number else None
                if number:
                    docs.setdefault(number, {}).update(doc)
            for item in data.get("data", {}).get("items", []):
                source = (item.get("data") or {}).get("source", {})
                number = source.get("metadata", {}).get("pn")
                if number:
                    docs.setdefault(number, {}).update(source=source, screening_or_comparison=record["step"])
            response = data.get("response", {})
            bib = response.get("bibliography", {})
            if bib.get("publication_number"):
                docs.setdefault(bib["publication_number"], {}).update(
                    bibliography=bib, original=response, evidence=record["step"]
                )
        return docs

    def table(self, key, rows):
        return contract_table(key, rows, self.language)

    def page(self, case, title, status, summary, sections, translated_input=None):
        cid = case["id"]
        if len(sections) != SECTION_COUNTS[cid[0]]:
            raise ValueError(f"{cid}: incorrect section count")
        combined = "".join(body for _, body in sections)
        for key in REQUIRED_TABLES[cid[0]]:
            if f'data-contract="{key}"' not in combined:
                raise ValueError(f"{cid}: missing required table {key}")
        status_text = self.tr("状态", "Status")
        input_label = self.tr("冻结输入（原文）", "Frozen input (original)")
        snapshot = f'<details class="input"><summary>{input_label}</summary>'
        snapshot += f'<div data-evidence="true">{paragraph(case["input"])}</div>'
        if translated_input:
            snapshot += paragraph(self.tr("输入译文", "Input translation")) + paragraph(translated_input)
        snapshot += "</details>"
        md_path = self.reports / f"{cid}.md"
        html_path = self.reports / f"{cid}.html"
        if cid.startswith("N"):
            markdown = [
                f"# {title}", f"{status_text}: {status}", summary, snapshot,
                *(f"## {heading}\n\n{body}" for heading, body in sections),
                *novelty_source_entries(self, cid),
            ]
            md_path.write_text("\n\n".join(markdown) + "\n", encoding="utf-8")
            converter_path = self.plugin / "skills/novelty-search-for-project-approval/scripts/md_to_html.py"
            spec = importlib.util.spec_from_file_location("md_to_html", converter_path)
            converter = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(converter)
            converter.convert_md_to_html(str(md_path), str(html_path), self.date, self.language)
        else:
            nav = "".join(f'<a href="#s{i}">{escape(heading)}</a>' for i, (heading, _) in enumerate(sections))
            body = "".join(
                f'<section id="s{i}"><h2>{escape(heading)}</h2>{content}</section>'
                for i, (heading, content) in enumerate(sections)
            )
            report_note = self.tr(
                "按已保存证据重放的评测样本", "Evaluation sample replayed from saved evidence"
            )
            header = (
                f'<header><a href="../review.html">{self.tr("返回评测", "Back to evaluation")}</a>'
                f'<p class="muted">PatSnap IP {escape(self.version)} · {report_note} · {escape(cid)}</p>'
                f"<h1>{escape(title)}</h1><p>{escape(status)}</p>{paragraph(summary)}</header>"
            )
            html_path.write_text(
                f'<!doctype html><html lang="{self.language}"><head><meta charset="utf-8">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1">'
                f"<title>{escape(title)}</title><style>{CSS}</style></head>"
                f"<body><nav>{nav}</nav><main>{header}{snapshot}{body}</main>"
                f"<script>{NAVIGATION}</script></body></html>",
                encoding="utf-8",
            )
        self.links.append((cid, title))

    def finish(self):
        title = self.tr("离线评测产物", "Offline evaluation reports")
        items = []
        for cid, label in self.links:
            files = f'<a href="reports/{cid}.html">HTML</a>'
            if cid.startswith("N"):
                files += f' · <a href="reports/{cid}.md">Markdown</a>'
            items.append(f"<li>{escape(cid)} · {escape(label)} · {files}</li>")
        (self.output / "review.html").write_text(
            f'<!doctype html><html lang="{self.language}"><head><meta charset="utf-8">'
            f"<title>{title}</title><style>{CSS}</style></head>"
            f"<body><main><h1>{title}</h1>"
            f"<p>{self.tr('生成器版本', 'Renderer version')}: {escape(self.version)} · "
            f"{self.tr('证据版本', 'Evidence version')}: {escape(self.source_version)}</p><ul>{''.join(items)}</ul></main></body></html>",
            encoding="utf-8",
        )


def contract_table(key, rows, language):
    headers = COLUMNS[key][language == "en"].split("|")
    headings = "".join(f"<th>{escape(heading)}</th>" for heading in headers)
    body = []
    for row in rows:
        if len(row) != len(headers):
            raise ValueError(f"{key}: expected {len(headers)} cells, got {len(row)}")
        body.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>")
    return (
        f'<div class="table-wrap"><table data-contract="{key}"><thead><tr>{headings}</tr></thead>'
        f"<tbody>{''.join(body)}</tbody></table></div>"
    )


def representative_rows(numbers, descriptions, docs):
    """Build the canonical eight-column table from saved records and editorial descriptions."""
    rows = []
    for index, (number, description) in enumerate(zip(numbers, descriptions, strict=True), 1):
        doc = docs.get(number, {})
        bibliography = doc.get("bibliography", {})
        family = doc.get("original", {}).get("relations", {}).get("simple_family", [])
        codes = set()
        for member in family:
            match = re.match(r"[A-Z]+", member.get("publication_number") or "")
            if match:
                codes.add(match[0])
        title = bibliography.get("title") or doc.get("title") or "—"
        date = bibliography.get("publication_date") or doc.get("publication_date") or "—"
        status = bibliography.get("simple_legal_status") or doc.get("legal_status") or "—"
        if isinstance(status, (int, float)):
            status = "—"
        authority = re.match(r"[A-Z]+", number)
        link = escape(doc.get("view_url") or doc.get("url") or "", quote=True)
        identity = f'<a href="{link}">{escape(number)}</a>' if link else escape(number)
        rows.append((
            index, identity, escape(str(date)), authority[0] if authority else "—",
            f'{escape(str(title))}<em class="tech-desc">{escape(description)}</em>',
            escape(str(status)), "—", escape(" / ".join(sorted(codes)) or "—"),
        ))
    return rows


def comparison_rows(comparisons, language):
    """Keep originals, translations, sources and tool opinions in their corresponding columns."""
    english = language == "en"
    label = ("原文", "Original")[english]
    translation = ("工具译文或提取表述，完整性待核", "Tool rendering or extracted wording; completeness pending")[english]
    unknown = ("待核", "Pending verification")[english]
    parents_label = ("依附", "Parents")[english]
    reason_label = ("工具判断", "Tool judgment")[english]
    rows = []
    for comparison in comparisons:
        feature = comparison.get("feature") or {}
        number = escape(str(feature.get("claim_no") or comparison.get("feature_id") or unknown))
        parents = escape(str(feature.get("parent_claims", [])))
        original = escape(str(feature.get("source_quote") or unknown))
        location = escape(str(feature.get("source_location") or unknown))
        rendered = escape(str(feature.get("text") or unknown))
        limit = (
            f"<b>{number}</b><small>{parents_label}: {parents}</small>"
            f'<blockquote data-evidence="true">{label}: {original}</blockquote>'
            f"<small>{location}</small><p>{translation}: {rendered}</p>"
        )
        quotations = []
        for evidence in comparison.get("evidence", []):
            quote = escape(str(evidence.get("quote") or unknown))
            loc = escape(str(evidence.get("location") or unknown))
            quotations.append(f'<blockquote data-evidence="true">{quote}</blockquote><small>{loc}</small>')
        opinion = f'<p>{reason_label}: {escape(str(comparison.get("status") or unknown))}</p>'
        opinion += paragraph(comparison.get("reason") or unknown)
        rows.append((limit, unknown, "".join(quotations) or unknown, opinion))
    return rows


def screening_counts(records):
    progress = Counter()
    decisions = Counter()
    for record in records:
        data = raw_receipt(record)
        progress.update(data.get("progress", {}))
        for item in data.get("data", {}).get("items", []):
            decisions[(item.get("data") or {}).get("decision", "failed")] += 1
    return dict(progress), dict(decisions)


def portfolio_matrix(replay, modules):
    record = (
        replay.tr("发明／实用新型待选", "Invention / utility model pending"),
        replay.tr("? 模块覆盖待核", "? Module coverage pending"),
        replay.tr("补充模块检索和工程验证", "Search the module and validate implementation"),
        replay.tr("仅核查部分原文", "Limited source sample checked"),
        replay.tr("暂列储备，待补证", "Provisional reserve pending evidence"),
        replay.tr("已核验权利地域待核", "Verified existing-rights regions pending"),
        replay.tr("CN 候选，尚未确定", "CN candidate; filing undecided"),
    )
    return replay.table("portfolio-matrix", [(escape(module), *record) for module in modules])


def project_decision(replay, hypothesis):
    zh = [
        ("技术差异", "第 3 章逐件对比", "局部线索", "覆盖及矛盾行待核", "明确哪项技术差异值得验证"),
        ("可实施性", hypothesis, "待验证", "样机与边界试验", "判断机理和工程可行性"),
        ("成熟度", "第 7 章设计阶段记录", "暂不评级", "验证数据", "按达标证据更新成熟度"),
        ("知识产权风险", "第 5 章单篇初步比较", "待核验", "适用权项、版本与实际方案", "限定待核风险和补证范围"),
        ("市场依据", "第 6 章所列应用场景", "待核验", "行业与市场数据", "判断是否支持商业化预研"),
        ("重复立项", "第 8 章用户所述空台账", "待核验", "组织及公开项目成果", "确认需避开或复用的已有项目"),
    ]
    en = [
        ("Technical difference", "Chapter 3 reference comparisons", "Limited indications", "Coverage and inconsistent rows", "Identify differences worth testing"),
        ("Implementability", hypothesis, "Pending validation", "Prototype and boundary tests", "Assess mechanism and engineering feasibility"),
        ("Maturity", "Chapter 7 design-stage record", "Unrated", "Validation data", "Rate maturity against demonstrated criteria"),
        ("IP risk", "Chapter 5 preliminary single-reference comparison", "Pending verification", "Applicable claims, versions and implementation", "Bound the unresolved risk and evidence needs"),
        ("Market basis", "Chapter 6 intended application", "Pending verification", "Industry and market evidence", "Assess the case for commercialization research"),
        ("Project duplication", "Chapter 8 reported empty project register", "Pending verification", "Organizational and public-project records", "Identify work to avoid duplicating or reuse"),
    ]
    rows = [tuple(escape(cell) for cell in row) for row in replay.tr(zh, en)]
    recommendation = replay.tr(
        ("暂不能判断", "正式立项证据不足。可先开展限定目标的预研验证。"),
        ("Unable to determine yet", "The record does not support formal approval. A bounded feasibility study can gather the missing evidence."),
    )
    summary = replay.tr("9.1 综合评估结论", "9.1 Summary")
    statement = replay.tr("决定性证据不足，四项等级待核。", "Decisive evidence is incomplete. The four ratings remain pending.")
    heading = replay.tr("9.2 立项建议等级", "9.2 Initiation recommendation")
    return (
        f"<h3>{summary}</h3>{paragraph(statement)}<h3>{heading}</h3>"
        + replay.table("project-decision", rows)
        + replay.table("project-recommendation", [recommendation])
    )


def mining_snapshot(replay, case, translated_input):
    """Capture the supplied statements verbatim and distinguish the replay's adopted settings."""
    sentences = case["input"].rstrip("。").split("。")
    if len(sentences) != 3:
        raise ValueError(f'{case["id"]}: the mining case must provide context, design and requested work')
    entity, problem = sentences[0].split("，想", 1)
    design, constraints = sentences[1].split("；", 1)
    rows = [
        (replay.tr("挖掘类型", "Mining type"), replay.tr("研发技术改进（评测采用）", "R&D improvement (adopted for replay)")),
        (replay.tr("挖掘模式", "Mining mode"), replay.tr("快速（评测采用）", "Quick (adopted for replay)")),
        (replay.tr("挖掘立足方", "Entity and background"), entity),
        (replay.tr("预判卡点", "Bottleneck"), "想" + problem),
        (replay.tr("技术主线摘要", "Technical line"), design),
        (replay.tr("用户补充信息", "Additional requirements"), constraints + "。" + sentences[2] + "。"),
    ]
    snapshot = replay.table("cp-0", [(escape(key), escape(value)) for key, value in rows])
    if translated_input:
        snapshot += paragraph(replay.tr("冻结输入译文（评测编译）", "Frozen input translation (evaluation translation)"))
        snapshot += paragraph(translated_input)
    return snapshot


def mining_evaluation(replay, ideas):
    rows = []
    for name, _, difference, validation in ideas:
        rows.append((
            escape(name),
            escape(difference),
            replay.tr("差异及权项边界待补证", "Difference and claim boundaries pending evidence"),
            replay.tr("成本与应用价值待验证", "Cost and application value pending validation"),
            escape(validation),
            replay.tr("补充试验与检索后再确定去向", "Run tests and searches before deciding disposition"),
        ))
    return replay.table("mining-evaluation", rows)


def review_overview(replay, cid):
    rows = [
        replay.tr(
            ("给定论证", "需修订", "限于输入给出的论证"),
            ("Supplied reasoning", "Needs revision", "Limited to the reasoning supplied in the input"),
        ),
        replay.tr(
            ("原文事实", "待核实", "本次只辅助核对术语" if cid == "R1" else "缺少可识别的来源"),
            ("Source facts", "Pending verification", "Terminology assistance only" if cid == "R1" else "No identifiable source"),
        ),
        replay.tr(
            ("替代检索", "本次未审", "超出所委托的审核范围"),
            ("Replacement search", "Not reviewed", "Outside the commissioned review scope"),
        ),
    ]
    return replay.table("review-dimensions", rows)


def reviewed_query(replay, case):
    query = re.search(r'“([^”]+\bAND\b[^”]+)”', case["input"])
    if not query:
        raise ValueError(f'{case["id"]}: the supplied query fragment is missing')
    label = replay.tr("用例输入所引检索式（原文）", "Query quoted in the case input (original)")
    return f'<p>{label}: <code data-evidence="true">{escape(query[1])}</code></p>'


def cluster(nodes, language):
    """Draw the same analytical module diagram, allowing long labels to wrap."""
    label = ("建议技术模块示意", "Proposed technical modules")[language == "en"]
    width = max(1, len(nodes)) * 190
    wrapped = [wrap(node, width=20) or [""] for node in nodes]
    height = max((len(lines) for lines in wrapped), default=1) * 18 + 62
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{label}">']
    for index, lines in enumerate(wrapped):
        x = 5 + index * 190
        parts.append(f'<rect x="{x}" y="15" width="175" height="{height - 30}" rx="8" fill="#e8f4f5" stroke="#72a6b1"/>')
        for offset, line in enumerate(lines):
            parts.append(f'<text x="{x + 87}" y="{43 + offset * 18}" text-anchor="middle" font-size="13" fill="#174559">{escape(line)}</text>')
        if index + 1 < len(nodes):
            parts.append(f'<path d="M{x + 175} {height // 2} H{x + 190}" stroke="#72a6b1"/>')
    return "".join(parts) + "</svg>"


def competitor_report(replay, case, editorial, original_claims, queries, log):
    """Fill the packaged competitor template with the single area used by each replay case."""
    cid = case["id"]
    template = replay.plugin / "skills/competitor-analysis/assets/report_template.html"
    html = template.read_text(encoding="utf-8")
    if f'<html lang="{replay.language}">' not in html:
        raise ValueError(f"{cid}: supply --plugin-dir for the corresponding report language")
    html = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    unknown = replay.tr("待核", "Pending verification")
    number_list = editorial["selected"]
    docs = replay.corpus(cid)
    receipt_data = {record["step"]: raw_receipt(record).get("data", {}) for record in replay.records(cid)}
    company = case.get("entity") or editorial["title"]
    source = editorial["url" if replay.english else "source"]
    if source:
        source_link = f'<a href="{escape(source, quote=True)}">{replay.tr("背景来源", "Background source")}</a>'
    else:
        source_link = unknown

    profile = [
        (replay.tr("研究法人", "Legal entity"), company),
        (replay.tr("技术主题", "Technology topic"), editorial["title"]),
        (replay.tr("检索地域", "Search geography"), replay.tr("全球公开文本", "Global public records")),
        (replay.tr("检索语言", "Search languages"), replay.tr("中文、英文", "Chinese and English")),
        (replay.tr("认证", "Certifications"), unknown),
        (replay.tr("产品规格", "Product specifications"), unknown),
    ]
    match = re.search(r'<div class="profile-item">.*?</div>\s*</div>\s*</div>', html, re.S)
    if not match:
        raise ValueError("Competitor profile template is missing")
    card = match[0]
    cards = "".join(card.replace("{{LABEL}}", escape(label)).replace("{{VALUE}}", escape(value)) for label, value in profile)
    html = html[:match.start()] + cards + html[match.end():]
    html = re.sub(r"<tr>[^\n]*\{\{(?:M[23]|T[23])\}\}[^\n]*</tr>\s*", "", html)
    start = html.index('<table data-contract="representatives">')
    body_start = html.index("<tbody>", start) + len("<tbody>")
    body_end = html.index("</tbody>", body_start)
    rows = representative_rows(number_list, editorial["descriptions"], docs)
    html = html[:body_start] + "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows
    ) + html[body_end:]

    adopted_date = replay.date
    base = receipt_data.get("05-baseline", {})
    area = receipt_data.get("06-area-search", {})
    base_record = next((record for record in replay.records(cid) if record["step"] == "05-baseline"), {})
    base_args = base_record.get("args", {})
    query = base_args.get("boolean_query") or base_args.get("semantic_query") or base_args.get("keywords")
    dates = sorted(
        date for number in number_list
        if (date := docs.get(number, {}).get("bibliography", {}).get("publication_date"))
    )
    sample_role = replay.tr("阶段样本，战略地位待核", "Interim sample; strategic role pending")
    values = {
        "COMPANY": company, "COMPANY_EN": company, "INDUSTRY": editorial["title"],
        "REPORT_DATE": adopted_date, "TECH_DIRECTION_COUNT": 1, "LISTED_PATENT_COUNT": len(rows),
        "APPLICANT_FIELD": replay.tr("精确法人", "Exact legal entity"),
        "SCOPE": replay.tr("全球公开文本，中文及英文", "Global public records, Chinese and English"),
        "PARA_1_POSITION_AND_ORIGIN": editorial["intro"],
        "PARA_2_PRODUCTS_AND_MILESTONES": replay.tr("产品与里程碑以背景来源为限。", "Product and milestone facts are limited to the background source."),
        "PARA_3_COMPETITIVE_LOGIC": sample_role,
        "BASELINE_QUERY": query or "—", "RAW": base.get("total_hits", "—"),
        "BASELINE_SCOPE_NOTE": replay.tr("范围见实际回执", "Scope in the saved receipt"),
        "M1": area.get("total_hits", "—"), "R1": area.get("returned_count", "—"),
        "F1": unknown, "E1": unknown, "L1": len(rows),
        "TECH_1_TITLE": editorial["title"], "STRATEGIC_ROLE": sample_role,
        "TECH_1_CORE": editorial["summary"],
        "MATCHED_TOTAL": area.get("total_hits", "—"), "RETURNED_COUNT": area.get("returned_count", "—"),
        "INDEPENDENT_FAMILY_COUNT": unknown, "ELIGIBLE_FAMILY_COUNT": unknown, "LISTED_COUNT": len(rows),
        "TECH_1_MONITOR_WITH_SPECIFIC_FAMILY_OR_PATENT_NUMBERS": " / ".join(number_list),
        "T1": editorial["title"], "ROLE": sample_role, "CORE_FAMILIES": " / ".join(number_list),
        "START": dates[0] if dates else "—", "END": dates[-1] if dates else "—",
        "CONCLUSION_1": unknown, "CONCLUSION_2": editorial["summary"], "CONCLUSION_3": unknown,
    }
    html = html.replace("{{COMPANY_FACT_VERIFICATION_NOTE}}", source_link)
    html = re.sub(r"\{\{([A-Z0-9_]+)\}\}", lambda match: escape(str(values[match[1]])), html)
    if "{{" in html:
        raise ValueError(f"{cid}: unresolved competitor template placeholders")
    label = replay.tr("评测输入与原始回执", "Evaluation input and source receipts")
    status = editorial.get("verdict") or replay.tr("有条件样本报告", "Conditional sample report")
    scope_note = replay.tr(
        "仅展示已返回的简单同族辖区。同族完整性与现行权利仍待核。",
        "Coverage shows returned simple-family authorities. Family completeness and active rights remain pending.",
    )
    detail = (
        f'<div class="container"><details class="note-box"><summary>{label}</summary>'
        f'{paragraph(scope_note)}'
        f'<p>{escape(status)}</p><div data-evidence="true">{paragraph(case["input"])}</div>'
        f'{original_claims}{queries}{log}</details></div>'
    )
    footer = '<div class="report-footer">'
    html = html.replace(footer, detail + footer, 1)
    (replay.reports / f"{cid}.html").write_text(html, encoding="utf-8")
    replay.links.append((cid, editorial["title"]))


def novelty_source_entries(replay, cid):
    """Keep traceable marker ranges for the saved references in the Markdown appendix."""
    next_id = {"patent": 1, "literature": 100, "duplication": 200}
    entries = []
    for record in replay.records(cid):
        step = record["step"]
        tool = record["tool"].rsplit("__", 1)[-1]
        category = "patent"
        if "literature" in step or "literature" in tool:
            category = "literature"
        elif "duplication" in step:
            category = "duplication"
        source_id = next_id[category]
        next_id[category] += 1
        entries.append(f"- [S{source_id}] [{step}](../evidence/{cid}/{step}.json)")
    return entries
