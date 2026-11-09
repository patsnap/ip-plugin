"""Check replay artifacts against the language-independent delivery contract."""

import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from reporting import COLUMNS, REQUIRED_TABLES, SECTION_COUNTS


class Report(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.language = None
        self.headings = 0
        self.template_sections = 0
        self.ids = set()
        self.links = []
        self.tables = []
        self.table = None
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if "section-title" in attrs.get("class", "").split():
            self.template_sections += 1
        if tag == "html":
            self.language = attrs.get("lang")
        elif tag == "h2":
            self.headings += 1
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        elif tag == "table" and "data-contract" in attrs:
            self.table = (attrs["data-contract"], [])
        elif tag == "tr" and self.table is not None:
            self.table[1].append(0)
        elif tag in ("th", "td") and self.table is not None:
            self.table[1][-1] += 1

    def handle_endtag(self, tag):
        if tag == "table" and self.table is not None:
            self.tables.append(self.table)
            self.table = None

    def errors(self, cid, language):
        errors = []
        kind = cid[0]
        if self.language != language:
            errors.append(f"expected lang={language}; got {self.language}")
        # The novelty converter appends its generated references section.
        expected_sections = SECTION_COUNTS[kind]
        if kind == "N" and "references-section" in self.ids:
            expected_sections += 1
        section_count = self.template_sections if kind == "C" else self.headings
        if section_count != expected_sections:
            errors.append(f"expected {expected_sections} sections; got {section_count}")
        required = ("representatives",) if kind == "C" else REQUIRED_TABLES[kind]
        found = Counter(key for key, _ in self.tables)
        for key in required:
            if found[key] != 1:
                errors.append(f"expected one {key} table; got {found[key]}")
        for key, widths in self.tables:
            expected = len(COLUMNS[key][language == "en"].split("|"))
            if not widths or any(width != expected for width in widths):
                errors.append(f"{key} has row widths {sorted(set(widths))}; expected {expected}")
        for href in self.links:
            target = urlsplit(href)
            if target.scheme or target.netloc:
                continue
            if target.path and not (self.path.parent / unquote(target.path)).is_file():
                errors.append(f"missing linked file {target.path}")
            elif not target.path and target.fragment and unquote(target.fragment) not in self.ids:
                errors.append(f"missing anchor #{target.fragment}")
        return errors


def validate(root, language):
    expected_ids = {f"{kind}{i}" for kind in SECTION_COUNTS for i in range(1, 4)}
    reports = root / "reports"
    html_ids = {path.stem for path in reports.glob("*.html")}
    markdown_ids = {path.stem for path in reports.glob("*.md")}
    if html_ids != expected_ids or markdown_ids != {"N1", "N2", "N3"}:
        raise ValueError(f"{root}: unexpected HTML or Markdown file set")
    failures = []
    for cid in sorted(html_ids):
        page = Report(reports / f"{cid}.html")
        errors = page.errors(cid, language)
        if cid in markdown_ids:
            markdown = (reports / f"{cid}.md").read_text(encoding="utf-8")
            if len(re.findall(r"^## ", markdown, re.M)) != SECTION_COUNTS["N"]:
                errors.append("incorrect Markdown chapter/appendix count")
            if 'class="input"' not in markdown:
                errors.append("frozen input missing from Markdown")
        failures.extend(f"{cid}: {error}" for error in errors)
    if failures:
        raise ValueError(f"{root}:\n" + "\n".join(sorted(set(failures))))
    return html_ids, markdown_ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chinese", type=Path)
    parser.add_argument("english", type=Path)
    args = parser.parse_args()
    try:
        chinese = validate(args.chinese, "zh-CN")
        english = validate(args.english, "en")
        if chinese != english:
            raise ValueError("The locales produced different file sets")
    except ValueError as exc:
        parser.exit(1, str(exc) + "\n")
    print("Delivery checks passed: 18 HTML + 3 Markdown files per locale.")


if __name__ == "__main__":
    main()
