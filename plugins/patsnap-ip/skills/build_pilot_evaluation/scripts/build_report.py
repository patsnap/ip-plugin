#!/usr/bin/env python3
"""Render the fixed evaluation template and charts. Requires python-docx and Pillow."""

import argparse
import io
import json
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from report_charts import (STATUSES, BUSINESS_STATUSES, ADOPTION_STATUSES, load_font,
                           number, render_dashboard, summarize, validate_chart_data)


TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "assets" / "report-template.json"
INVALID_XML = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def load_template():
    return json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))


def plugin_servers():
    plugin_root = Path(__file__).resolve().parents[3]
    manifest = json.loads((plugin_root / ".codebuddy-plugin" / "plugin.json").read_text(encoding="utf-8"))
    configuration = json.loads((plugin_root / manifest["mcpServers"]).read_text(encoding="utf-8"))
    return set(configuration["mcpServers"])


def exact_keys(value, keys, location):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f"{location}: expected fields {', '.join(sorted(keys))}")


def check_text(value, location):
    if not isinstance(value, str) or not value.strip() or INVALID_XML.search(value):
        raise ValueError(f"{location}: expected nonempty text with valid XML characters")


def validate_report(data, template):
    exact_keys(data, {"template_version", "subtitle", "chart_data", "sections"}, "report")
    if data["subtitle"] is not None:
        check_text(data["subtitle"], "subtitle")
    if data["template_version"] != template["template_version"]:
        raise ValueError("template_version does not match the bundled template")
    validate_chart_data(data["chart_data"], plugin_servers())
    if data["chart_data"]["reason"] is not None:
        check_text(data["chart_data"]["reason"], "chart_data.reason")
    exact_keys(data["sections"], {s["key"] for s in template["sections"]}, "sections")
    for section in template["sections"]:
        key = section["key"]
        content = data["sections"][key]
        exact_keys(content, {"paragraphs", "tables"}, key)
        paragraphs = content["paragraphs"]
        if not isinstance(paragraphs, list) or (key == "conclusion" and not paragraphs):
            raise ValueError(f"{key}.paragraphs must be a list; conclusion requires text")
        for index, paragraph in enumerate(paragraphs):
            check_text(paragraph, f"{key}.paragraphs[{index}]")
        manual_tables = [t for t in section["tables"] if not t.get("generated")]
        exact_keys(content["tables"], {t["key"] for t in manual_tables}, f"{key}.tables")
        for table in manual_tables:
            rows = content["tables"][table["key"]]
            if not isinstance(rows, list) or (not rows and not table.get("allow_empty")):
                raise ValueError(f"{key}.{table['key']} must contain at least one row")
            for row_index, row in enumerate(rows):
                if not isinstance(row, list) or len(row) != len(table["columns"]):
                    raise ValueError(f"{key}.{table['key']} row {row_index}: wrong column count")
                for column, cell in enumerate(row):
                    check_text(cell, f"{key}.{table['key']}[{row_index}][{column}]")


def blank_report(template):
    return {
        "template_version": template["template_version"],
        "subtitle": None,
        "chart_data": {"coverage": "unknown", "reason": "No call data is available in this template preview; no illustrative values are plotted.", "calls": []},
        "sections": {
            section["key"]: {
                "paragraphs": ["Enter the overall conclusion and key actions."] if section["key"] == "conclusion" else [],
                "tables": {
                    table["key"]: [[f"Enter {column}" for column in table["columns"]]]
                    for table in section["tables"] if not table.get("generated")
                },
            }
            for section in template["sections"]
        },
    }


def font_style(style, size, bold=False, font_name="Arial"):
    style.font.name = font_name
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0, 0, 0)
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    for attribute in list(fonts.attrib):
        if "theme" in attribute.lower():
            del fonts.attrib[attribute]
    fonts.set(qn("w:eastAsia"), font_name)
    for border in style.element.xpath("./w:pPr/w:pBdr"):
        border.getparent().remove(border)
    style.paragraph_format.line_spacing = 1.15
    style.paragraph_format.space_after = Pt(6)


def configure_document(doc, font_name):
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = section.right_margin = Inches(0.75)
    section.top_margin = section.bottom_margin = Inches(0.7)
    font_style(doc.styles["Normal"], 11, font_name=font_name)
    font_style(doc.styles["Title"], 22, True, font_name)
    font_style(doc.styles["Heading 1"], 15, True, font_name)
    font_style(doc.styles["Heading 2"], 11, True, font_name)
    for name in ("Heading 1", "Heading 2"):
        doc.styles[name].paragraph_format.keep_with_next = True
        doc.styles[name].paragraph_format.space_before = Pt(12)
    doc.core_properties.title = "Session Tool Evaluation Report"
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""


def add_table(doc, spec, rows):
    doc.add_paragraph(spec["caption"], style="Heading 2")
    table = doc.add_table(rows=1, cols=len(spec["columns"]))
    table.autofit = False
    for column, width in zip(table.columns, spec["widths"]):
        column.width = Inches(width)
    properties = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{edge}")
        for key, value in {"val": "single", "sz": "4", "color": "D9D9D9"}.items():
            border.set(qn(f"w:{key}"), value)
        borders.append(border)
    properties.append(borders)
    margins = OxmlElement("w:tblCellMar")
    for edge, value in (("top", "75"), ("bottom", "75"), ("left", "85"), ("right", "85")):
        margin = OxmlElement(f"w:{edge}")
        margin.set(qn("w:w"), value)
        margin.set(qn("w:type"), "dxa")
        margins.append(margin)
    properties.append(margins)
    header_flag = OxmlElement("w:tblHeader")
    table.rows[0]._tr.get_or_add_trPr().append(header_flag)
    for row_index, values in enumerate([spec["columns"], *rows]):
        row = table.rows[0] if row_index == 0 else table.add_row()
        # Keep compact records intact; unusually long records may flow across pages.
        if all(len(value) <= 160 and value.count("\n") <= 8 for value in values):
            row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for index, (cell, value, width) in enumerate(zip(row.cells, values, spec["widths"])):
            cell.width = Inches(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(2)
            paragraph.paragraph_format.space_before = Pt(2)
            paragraph.paragraph_format.line_spacing = 1.1
            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER
                if row_index == 0 or (spec["key"] == "tools" and index == 1)
                else WD_ALIGN_PARAGRAPH.LEFT
            )
            run = paragraph.add_run(value)
            run.font.size = Pt(10.5)
            run.bold = row_index == 0
            if row_index == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "E8EFF5")
                cell._tc.get_or_add_tcPr().append(shade)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def generated_tool_rows(chart_data):
    facts = summarize(chart_data)
    rows = []
    for item in facts["tools"]:
        status = " / ".join(f"{label} {item['statuses'][key]}" for key, (label, _) in STATUSES.items() if item["statuses"][key])
        rows.append([
            item["label"], str(item["count"]), status,
            f"{number(item['seconds'])} s" if item["known"] else "Unknown",
            f"{item['known']}/{item['count']}",
        ])
    return rows


def add_charts(doc, chart_data, font_path=None):
    if not chart_data["calls"]:
        doc.add_paragraph("No in-scope plugin MCP calls; charts are not applicable." if chart_data["coverage"] == "complete" else
                          f"Charts unavailable: {chart_data['reason']}")
        return
    png, mapping = render_dashboard(chart_data, font_path)
    inline = doc.add_picture(png, width=Inches(7))
    facts = summarize(chart_data)
    inline._inline.docPr.set("descr", f"Observed plugin requests: {facts['count']}; successful: {facts['statuses']['success']}; failed: {facts['statuses']['failed']}; timing coverage: {facts['known']}/{facts['count']}. Full values appear in the appendix table by tool.")
    doc.add_paragraph("; ".join(mapping))
    if len(facts["tools"]) > 6:
        doc.add_paragraph("Counts and durations each show the top six tools, with remaining tools combined. See the appendix for complete data.")
    if chart_data["coverage"] != "complete":
        doc.add_paragraph(f"Coverage limitation: {chart_data['reason']}")


def generated_call_rows(chart_data):
    if not chart_data["calls"]:
        complete = chart_data["coverage"] == "complete"
        return [["No calls" if complete else "Insufficient records", "Not applicable", "Not applicable",
                 "No in-scope requests" if complete else "Cannot establish zero calls",
                 "Complete scope verified" if complete else chart_data["reason"]]]
    return [[
        f"{c['id']}\n{c['server']}\n{c['tool']}", c["operation"],
        f"{c['time']}\n{str(c['duration_seconds']) + ' s' if c['duration_seconds'] is not None else 'Duration unknown'}"
        f" / Request: {STATUSES[c['status']][0]}",
        f"Business: {BUSINESS_STATUSES[c['business_status']]}\nAdoption: {ADOPTION_STATUSES[c['adoption']]}\n{c['result_summary']}",
        c["evidence"],
    ] for c in chart_data["calls"]]


def table_rows(table, content, chart_data):
    if not table.get("generated"):
        return content["tables"][table["key"]]
    if table["key"] == "tools":
        return generated_tool_rows(chart_data)
    if table["key"] == "calls":
        return generated_call_rows(chart_data)
    raise ValueError(f"Unknown generated table: {table['key']}")


def build_document(data, output, template=None, chart_font=None):
    template = template or load_template()
    validate_report(data, template)
    output = Path(output)
    if output.suffix.lower() != ".docx":
        raise ValueError("output must have a .docx extension")
    font = load_font(16, chart_font)
    doc = Document()
    configure_document(doc, font.getname()[0])
    doc.add_paragraph(template["title"], style="Title")
    if data["subtitle"]:
        doc.add_paragraph(data["subtitle"])
    doc.add_paragraph(template["scope_notice"])
    for section in template["sections"]:
        content = data["sections"][section["key"]]
        doc.add_paragraph(section["heading"], style="Heading 1")
        for index, paragraph in enumerate(content["paragraphs"]):
            added = doc.add_paragraph(paragraph)
            if section["tables"] and index == len(content["paragraphs"]) - 1:
                added.paragraph_format.keep_with_next = True
        if section["key"] == "statistics":
            add_charts(doc, data["chart_data"], chart_font)
        for table in section["tables"]:
            rows = table_rows(table, content, data["chart_data"])
            if rows:
                add_table(doc, table, rows)
    buffer = io.BytesIO()
    doc.save(buffer)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as destination:
        destination.write(buffer.getvalue())
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="Evaluation JSON matching the fixed template")
    source.add_argument("--template", action="store_true", help="Create a blank template preview only")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--chart-font", type=Path, help="Local TTF/OTF/TTC font supporting the report language, for document and charts")
    args = parser.parse_args()
    try:
        template = load_template()
        data = blank_report(template) if args.template else json.loads(args.input.read_text(encoding="utf-8"))
        print(build_document(data, args.output, template, args.chart_font))
    except (ValueError, OSError) as error:
        parser.exit(2, f"Cannot generate report: {error}\n")


if __name__ == "__main__":
    main()
