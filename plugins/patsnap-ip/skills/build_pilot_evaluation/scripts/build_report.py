#!/usr/bin/env python3
"""Render the fixed session evaluation template. Requires python-docx."""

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


TEMPLATE_PATH = Path(__file__).resolve().parents[1] / "assets" / "report-template.json"
INVALID_XML = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


def load_template():
    return json.loads(TEMPLATE_PATH.read_text(encoding="utf-8"))


def exact_keys(value, keys, location):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError(f"{location}: expected fields {', '.join(sorted(keys))}")


def check_text(value, location):
    if not isinstance(value, str) or not value.strip() or INVALID_XML.search(value):
        raise ValueError(f"{location}: expected nonempty text with valid XML characters")


def validate_report(data, template):
    exact_keys(data, {"template_version", "sections"}, "report")
    if data["template_version"] != template["template_version"]:
        raise ValueError("template_version does not match the bundled template")
    exact_keys(data["sections"], {s["key"] for s in template["sections"]}, "sections")
    for section in template["sections"]:
        key = section["key"]
        content = data["sections"][key]
        exact_keys(content, {"paragraphs", "tables"}, key)
        paragraphs = content["paragraphs"]
        if not isinstance(paragraphs, list) or not paragraphs:
            raise ValueError(f"{key}.paragraphs must be a nonempty list")
        for index, paragraph in enumerate(paragraphs):
            check_text(paragraph, f"{key}.paragraphs[{index}]")
        exact_keys(content["tables"], {t["key"] for t in section["tables"]}, f"{key}.tables")
        for table in section["tables"]:
            rows = content["tables"][table["key"]]
            if not isinstance(rows, list) or not rows:
                raise ValueError(f"{key}.{table['key']} must contain at least one row")
            for row_index, row in enumerate(rows):
                if not isinstance(row, list) or len(row) != len(table["columns"]):
                    raise ValueError(f"{key}.{table['key']} row {row_index}: wrong column count")
                for column, cell in enumerate(row):
                    check_text(cell, f"{key}.{table['key']}[{row_index}][{column}]")


def blank_report(template):
    return {
        "template_version": template["template_version"],
        "sections": {
            section["key"]: {
                "paragraphs": ["待填写本节评价及依据。"],
                "tables": {
                    table["key"]: [[f"待填写{column}" for column in table["columns"]]]
                    for table in section["tables"]
                },
            }
            for section in template["sections"]
        },
    }


def font_style(style, size, bold=False):
    style.font.name = "Arial"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor(0, 0, 0)
    fonts = style.element.get_or_add_rPr().get_or_add_rFonts()
    for attribute in list(fonts.attrib):
        if "theme" in attribute.lower():
            del fonts.attrib[attribute]
    fonts.set(qn("w:eastAsia"), "Arial Unicode MS")
    for border in style.element.xpath("./w:pPr/w:pBdr"):
        border.getparent().remove(border)
    style.paragraph_format.line_spacing = 1.15
    style.paragraph_format.space_after = Pt(6)


def configure_document(doc):
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = section.right_margin = Inches(0.75)
    section.top_margin = section.bottom_margin = Inches(0.7)
    font_style(doc.styles["Normal"], 11)
    font_style(doc.styles["Title"], 22, True)
    font_style(doc.styles["Heading 1"], 15, True)
    font_style(doc.styles["Heading 2"], 11, True)
    for name in ("Heading 1", "Heading 2"):
        doc.styles[name].paragraph_format.keep_with_next = True
        doc.styles[name].paragraph_format.space_before = Pt(12)
    doc.core_properties.title = "会话调用评估报告"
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
                if row_index == 0 or spec["columns"][index] == "请求数"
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


def build_document(data, output, template=None):
    template = template or load_template()
    validate_report(data, template)
    output = Path(output)
    if output.suffix.lower() != ".docx":
        raise ValueError("output must have a .docx extension")
    doc = Document()
    configure_document(doc)
    doc.add_paragraph(template["title"], style="Title")
    doc.add_paragraph(template["scope_notice"])
    for section in template["sections"]:
        content = data["sections"][section["key"]]
        doc.add_paragraph(section["heading"], style="Heading 1")
        for index, paragraph in enumerate(content["paragraphs"]):
            added = doc.add_paragraph(paragraph)
            if section["tables"] and index == len(content["paragraphs"]) - 1:
                added.paragraph_format.keep_with_next = True
        for table in section["tables"]:
            add_table(doc, table, content["tables"][table["key"]])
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
    args = parser.parse_args()
    try:
        template = load_template()
        data = blank_report(template) if args.template else json.loads(args.input.read_text(encoding="utf-8"))
        print(build_document(data, args.output, template))
    except (ValueError, OSError) as error:
        parser.exit(2, f"Cannot generate report: {error}\n")


if __name__ == "__main__":
    main()
