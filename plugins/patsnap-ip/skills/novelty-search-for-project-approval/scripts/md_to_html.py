#!/usr/bin/env python3
"""Convert a project novelty review Markdown report to styled desktop HTML. Includes sticky navigation, source links, references, summary cards and a footer. Requires markdown>=3.5. Example: python md_to_html.py -i report.md -o report.html --date 2026-08-10"""

import json
import re
import sys
import argparse
from html import escape
from pathlib import Path
from datetime import datetime

try:
    import markdown as md_lib
except ImportError:
    print("ERROR: markdown library not found. Install with: pip install markdown>=3.5", file=sys.stderr)
    sys.exit(1)


DEFAULT_LANGUAGE = 'zh-CN'
RATING_KEYS = ('innovation', 'market', 'risk', 'feasibility')
LOCALES = {
    'en': {
        'contents': 'Report contents',
        'no_headings': 'No headings',
        'references': 'References',
        'references_intro': 'Sources cited as [S#] are listed below. Click a citation marker to jump to its source.',
        'marker': 'Marker',
        'source': 'Source',
        'description': 'Description',
        'original_link': 'Original link',
        'patent_source': 'Patent search result',
        'literature_source': 'Non-patent literature search result',
        'duplication_source': 'Project duplication search result',
        'generated_by': 'Report generated with Eureka (PatSnap)',
        'search_date': 'Search date',
        'disclaimer': 'This report supports project planning and does not constitute a formal legal opinion.',
        'ratings': {
            'innovation': ['Innovation', 'Strong', 'Moderately strong', 'Moderate', 'Weak'],
            'market': ['Market outlook', 'Good', 'Fairly good', 'Moderate', 'Poor'],
            'risk': ['Infringement risk', 'High', 'Medium', 'Low'],
            'feasibility': ['Technical feasibility', 'High', 'Medium', 'Low'],
        },
    },
    'zh-CN': {
        'contents': '报告目录',
        'no_headings': '无标题',
        'references': '引用来源说明',
        'references_intro': '本报告中标记 [S#] 的引用来源如下，点击标记可跳转至对应来源。',
        'marker': '标记',
        'source': '来源',
        'description': '说明',
        'original_link': '原始链接',
        'patent_source': '专利检索结果',
        'literature_source': '非专利文献检索结果',
        'duplication_source': '项目查重检索结果',
        'generated_by': '报告生成工具：Eureka（智慧芽）',
        'search_date': '检索日期',
        'disclaimer': '本报告仅供立项参考，不构成正式法律意见。',
        'ratings': {
            'innovation': ['创新性', '强', '较强', '一般', '弱'],
            'market': ['市场前景', '好', '较好', '一般', '差'],
            'risk': ['侵权风险', '高', '中', '低'],
            'feasibility': ['技术可行性', '高', '中', '低'],
        },
    },
}


def resolve_locale(language, locale_file=None):
    """Resolve a built-in locale or require a complete translation for another language."""
    if not re.fullmatch(r'[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*', language):
        raise ValueError(f'Invalid HTML language tag: {language}')
    key = {'zh': 'zh-CN', 'zh-cn': 'zh-CN', 'en': 'en'}.get(language.lower(), language)
    if locale_file is None:
        if key not in LOCALES:
            raise ValueError(f'Language {language} needs a complete --locale-file translation.')
        return key, LOCALES[key]

    locale = json.loads(Path(locale_file).read_text(encoding='utf-8'))
    required = LOCALES['en']
    if not isinstance(locale, dict) or set(locale) != set(required):
        raise ValueError('Locale file must have the same keys as a built-in locale.')
    if any(not isinstance(locale[k], str) or not locale[k].strip() for k in required if k != 'ratings'):
        raise ValueError('All page labels must be nonempty strings.')
    ratings = locale['ratings']
    if not isinstance(ratings, dict) or set(ratings) != set(RATING_KEYS):
        raise ValueError('Locale file must define all four rating dimensions.')
    for key_name in RATING_KEYS:
        values = ratings[key_name]
        if (
            not isinstance(values, list) or len(values) != len(required['ratings'][key_name])
            or any(not isinstance(value, str) or not value.strip() for value in values)
            or len(set(values)) != len(values)
        ):
            raise ValueError(f'Locale file must define a label and distinct rating values for {key_name}.')
    return key, locale


# ─── CSS template ───────────────────────────────────────────────

CSS_TEMPLATE = r"""
:root {
  --primary: #1a5276;
  --primary-light: #2980b9;
  --primary-dark: #0d3b5e;
  --accent: #e67e22;
  --accent-dark: #b9420f;
  --bg: #f5f7fa;
  --sidebar-bg: #2c3e50;
  --sidebar-text: #ecf0f1;
  --sidebar-active: #3498db;
  --card-bg: #ffffff;
  --border: #d5dbdb;
  --text: #2c3e50;
  --text-light: #7f8c8d;
  --highlight: #fff3cd;
  --highlight-border: #e67e22;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans SC", -apple-system, BlinkMacSystemFont, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.8;
  font-size: 15px;
}
.layout {
  display: flex;
  max-width: 1600px;
  margin: 0 auto;
  gap: 0;
}
.sidebar {
  width: 260px;
  min-width: 260px;
  background: var(--sidebar-bg);
  color: var(--sidebar-text);
  height: 100vh;
  position: sticky;
  top: 0;
  overflow-y: auto;
  padding: 20px 0;
  flex-shrink: 0;
}
.sidebar h3 {
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 1px;
  padding: 0 20px 10px 20px;
  border-bottom: 1px solid #34495e;
  margin-bottom: 10px;
  color: #95a5a6;
}
.toc { list-style: none; padding: 0; }
.toc li { margin: 0; }
.toc a {
  display: block;
  padding: 6px 20px;
  color: var(--sidebar-text);
  text-decoration: none;
  font-size: 13px;
  border-left: 3px solid transparent;
  transition: all 0.2s ease;
}
.toc a:hover { background: rgba(52,152,219,0.15); border-left-color: var(--sidebar-active); }
.toc a.active {
  background: var(--sidebar-active);
  color: #fff;
  border-left-color: var(--accent);
}
.toc .toc-h2 { padding-left: 20px; font-size: 13px; }
.toc .toc-h3 { padding-left: 35px; font-size: 12px; color: #bdc3c7; }
.toc .toc-h4 { padding-left: 50px; font-size: 12px; color: #95a5a6; }
.main-content {
  flex: 1;
  padding: 30px 50px;
  min-width: 0;
}
.report-header {
  background: linear-gradient(135deg, var(--primary-dark), var(--primary));
  color: #fff;
  padding: 35px 40px;
  border-radius: 10px;
  margin-bottom: 25px;
  box-shadow: 0 4px 15px rgba(0,0,0,0.1);
}
.report-header h1 { font-size: 24px; margin-bottom: 12px; }
.report-header .header-meta {
  font-size: 14px;
  opacity: 0.95;
  line-height: 2;
}
.report-header .header-meta strong { color: #fff; }
.summary-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
  margin-bottom: 25px;
}
.summary-card {
  background: var(--card-bg);
  border-radius: 8px;
  padding: 18px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  border-top: 4px solid var(--primary-light);
}
.summary-card .label { font-size: 12px; color: var(--text-light); margin-bottom: 5px; }
.summary-card .value { font-size: 18px; font-weight: bold; color: var(--primary); }
.summary-card.good { border-top-color: #27ae60; }
.summary-card.good .value { color: #27ae60; }
.summary-card.warn { border-top-color: var(--accent); }
.summary-card.warn .value { color: var(--accent); }
.main-content h2 {
  font-size: 20px;
  color: var(--primary);
  border-bottom: 2px solid var(--primary-light);
  padding-bottom: 8px;
  margin: 30px 0 15px 0;
}
.main-content h3 {
  font-size: 17px;
  color: var(--primary-dark);
  margin: 22px 0 10px 0;
}
.main-content h4 {
  font-size: 15px;
  color: var(--text);
  margin: 18px 0 8px 0;
}
.main-content p { margin: 8px 0; text-align: justify; }
.main-content ul, .main-content ol { margin: 8px 0 8px 25px; }
.main-content li { margin: 4px 0; }
.main-content table {
  width: 100%;
  border-collapse: collapse;
  margin: 15px 0;
  font-size: 13px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.05);
}
.main-content table th {
  background: var(--primary);
  color: #fff;
  padding: 10px 12px;
  text-align: left;
  font-weight: 600;
}
.main-content table td {
  padding: 8px 12px;
  border-bottom: 1px solid var(--border);
}
.main-content table tr:nth-child(even) td { background: #f8f9fa; }
.main-content table tr:hover td { background: #e8f4f8; }
.main-content blockquote {
  background: #fdf2e9;
  border-left: 4px solid var(--accent);
  padding: 12px 18px;
  margin: 15px 0;
  border-radius: 0 6px 6px 0;
  font-size: 14px;
}
.main-content blockquote strong { color: var(--accent-dark); }
.main-content code {
  background: #f0f0f0;
  padding: 2px 6px;
  border-radius: 3px;
  font-size: 13px;
  font-family: "SF Mono", "Fira Code", monospace;
}
.main-content pre {
  background: #2c3e50;
  color: #ecf0f1;
  padding: 15px;
  border-radius: 6px;
  overflow-x: auto;
  margin: 12px 0;
  font-size: 13px;
}
.main-content pre code { background: none; color: inherit; }
.main-content hr { border: none; border-top: 1px solid var(--border); margin: 20px 0; }
.ref-link {
  display: inline-block;
  font-size: 11px;
  font-weight: bold;
  color: var(--primary-light);
  background: #e8f4f8;
  padding: 1px 5px;
  border-radius: 3px;
  text-decoration: none;
  cursor: pointer;
  vertical-align: super;
  line-height: 1;
  transition: all 0.2s;
}
.ref-link:hover { background: var(--primary-light); color: #fff; }
@keyframes highlight-flash {
  0% { background: var(--highlight); }
  100% { background: transparent; }
}
.ref-target {
  animation: highlight-flash 2s ease-out;
}
.references-section {
  margin-top: 40px;
  padding: 25px 30px;
  background: var(--card-bg);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.references-section h2 {
  border-bottom: 2px solid var(--accent);
  color: var(--primary-dark);
}
.ref-item {
  padding: 10px 15px;
  margin: 8px 0;
  background: #f8f9fa;
  border-radius: 5px;
  border-left: 3px solid var(--primary-light);
  transition: all 0.2s;
  font-size: 13px;
}
.ref-item:hover { box-shadow: 0 2px 6px rgba(0,0,0,0.08); }
.ref-item .ref-id {
  display: inline-block;
  font-weight: bold;
  color: var(--primary);
  margin-right: 8px;
}
.ref-item .ref-desc { color: var(--text); }
.ref-item .ref-url {
  display: inline-block;
  margin-top: 4px;
  color: var(--primary-light);
  text-decoration: none;
  font-size: 12px;
  word-break: break-all;
}
.ref-item .ref-url:hover { text-decoration: underline; }
.footer {
  max-width: 1600px;
  margin: 0 auto;
  background: var(--sidebar-bg);
  color: #bdc3c7;
  text-align: center;
  padding: 18px 30px;
  font-size: 13px;
  line-height: 1.8;
}
.footer .footer-divider { margin: 0 12px; color: #7f8c8d; }
.footer strong { color: #ecf0f1; }
@media print {
  .sidebar { display: none; }
  .layout { display: block; }
  .main-content { padding: 0; }
  .footer { background: none; color: #333; border-top: 1px solid #ccc; }
}
"""

# ─── JavaScript template ─────────────────────────────────────────────

JS_TEMPLATE = r"""
<script>
// Highlight the active section in the sidebar while scrolling.
document.addEventListener('DOMContentLoaded', function() {
  var tocLinks = document.querySelectorAll('.toc a');
  var sections = [];
  tocLinks.forEach(function(link) {
    var id = link.getAttribute('data-target');
    if (id) {
      var el = document.getElementById(id);
      if (el) sections.push({id: id, el: el, link: link});
    }
  });
  var observer = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        tocLinks.forEach(function(l) { l.classList.remove('active'); });
        var match = sections.find(function(s) { return s.el === entry.target; });
        if (match) match.link.classList.add('active');
      }
    });
  }, { rootMargin: '-80px 0px -70% 0px', threshold: 0 });
  sections.forEach(function(s) { observer.observe(s.el); });

  // Scroll to and highlight the clicked [S#] source.
  document.querySelectorAll('.ref-link').forEach(function(el) {
    el.addEventListener('click', function(e) {
      e.preventDefault();
      var target = this.getAttribute('data-ref');
      var dest = document.getElementById('ref-' + target);
      if (dest) {
        dest.scrollIntoView({behavior: 'smooth', block: 'center'});
        dest.classList.remove('ref-target');
        void dest.offsetWidth;
        dest.classList.add('ref-target');
      }
    });
  });
});
</script>
"""


# ─── Helpers ───────────────────────────────────────────────────

def slugify(text: str) -> str:
    """Convert heading text into an HTML anchor ID."""
    import unicodedata
    text = unicodedata.normalize('NFKC', text).strip().lower()
    text = re.sub(r'[^\w\u4e00-\u9fff\- ]', '', text)
    text = re.sub(r'\s+', '-', text)
    return text or 'section'


def extract_headings(md_text: str) -> list:
    """Extract h2/h3/h4 headings as (level, text, slug) tuples."""
    headings = []
    for line in md_text.split('\n'):
        m = re.match(r'^(#{2,4})\s+(.+)$', line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            text = re.sub(r'`', '', text)
            slug = slugify(text)
            headings.append((level, text, slug))
    return headings


def extract_references(md_text: str) -> list:
    """Return sorted unique source numbers found in [S#] markers."""
    refs = set()
    for m in re.finditer(r'\[S(\d+)\]', md_text):
        s_id = int(m.group(1))
        refs.add(s_id)
    return sorted(refs)


def build_ref_url(s_id: int, locale=None) -> tuple:
    """Return the source category and an empty URL. URLs come from actual entries."""
    locale = locale or LOCALES[DEFAULT_LANGUAGE]
    if s_id < 100:
        key = 'patent_source'
    elif s_id < 200:
        key = 'literature_source'
    else:
        key = 'duplication_source'
    return locale[key], ''


def extract_ref_entries_from_md(md_text: str) -> dict:
    """Read standalone, list or table [S#] entries, preserving actual URLs. Inline body citations do not override source entries. Return {source_id: (description, url)}."""
    entries = {}
    pattern = r'^\s*(?:[-*]\s+|\|\s*)?\[S(\d+)\]\s*(.*)$'
    for m in re.finditer(pattern, md_text, re.MULTILINE):
        s_id = int(m.group(1))
        body = m.group(2).strip().strip('|').strip()
        link = re.search(r'\[([^\]]*)\]\(((?:https?://|\.{1,2}/)[^\s)]+)\)', body)
        if link:
            url = link.group(2)
            desc = body[:link.start()] + link.group(1) + body[link.end():]
        else:
            link = re.search(r'https?://[^\s<>|]+', body)
            url = link.group(0).rstrip('。，；') if link else ""
            desc = body[:link.start()] + body[link.end():] if link else body
        desc = desc.strip().strip('—-|：: ').strip()
        if s_id not in entries or (url and not entries[s_id][1]):
            entries[s_id] = (desc, url)
    return entries


def make_ref_links(html_content: str) -> str:
    """Replace [S#] markers with clickable source anchors."""
    def replacer(m):
        s_num = m.group(1)
        return f'<a class="ref-link" data-ref="S{s_num}" href="#ref-S{s_num}">[S{s_num}]</a>'
    return re.sub(r'\[S(\d+)\]', replacer, html_content)


def inject_heading_ids(html_content: str, headings: list) -> str:
    """Inject IDs into h2/h3/h4 tags based on heading slugs, including headings containing inline code."""
    slug_map = {}
    for level, text, slug in headings:
        plain_text = re.sub(r'`', '', text)
        slug_map[slugify(plain_text)] = slug

    def add_id_to_heading(match):
        tag = match.group(1)  # h2, h3, h4
        attrs = match.group(2)  # existing attributes (may be empty)
        content = match.group(3)  # heading content (may contain HTML tags)

        # Skip if already has id
        if 'id=' in attrs:
            return match.group(0)

        # Strip HTML tags from content to get plain text
        plain_text = re.sub(r'<[^>]+>', '', content).strip()
        plain_text = re.sub(r'`', '', plain_text)
        slug = slugify(plain_text)

        if slug in slug_map:
            target_slug = slug_map[slug]
            return f'<{tag} id="{target_slug}"{attrs}>{content}</{tag}>'
        return match.group(0)

    # Match <hN attrs>content</hN>, including multiline
    html_content = re.sub(
        r'<(h[2-4])([^>]*)>(.*?)</\1>',
        add_id_to_heading,
        html_content,
        flags=re.DOTALL
    )
    return html_content

# ─── Conversion ─────────────────────────────────────────────────

def build_toc_sidebar(headings: list, locale=None, include_references=True) -> str:
    """Build navigation for available headings and references."""
    locale = locale or LOCALES[DEFAULT_LANGUAGE]
    toc_items = []
    for level, text, slug in headings:
        toc_items.append(
            f'<li><a class="toc-h{level}" data-target="{slug}" href="#{slug}">{escape(text)}</a></li>'
        )
    if include_references:
        toc_items.append(
            '<li><a class="toc-h2" data-target="references-section" href="#references-section">'
            f'{escape(locale["references"])}</a></li>'
        )
    if not toc_items:
        toc_items.append(f'<li>{escape(locale["no_headings"])}</li>')
    return (
        '<div class="sidebar">\n'
        f'  <h3>{escape(locale["contents"])}</h3>\n'
        '  <ul class="toc">\n'
        + '\n'.join(toc_items) + '\n'
        '  </ul>\n'
        '</div>'
    )


def build_references_section(ref_ids: list, md_text: str = "", locale=None) -> str:
    """Build a four-column source table with marker, source, description and original link. Prefer report entries, then fallback labels. Each ref-S# row is the citation target."""
    if not ref_ids:
        return ''

    locale = locale or LOCALES[DEFAULT_LANGUAGE]
    md_refs = extract_ref_entries_from_md(md_text) if md_text else {}

    rows = []
    for s_id in ref_ids:
        s_label = f"S{s_id}"
        if s_id in md_refs:
            desc, url = md_refs[s_id]
            source_name = desc if desc else f'{locale["source"]} S{s_id}'
            description = desc
        else:
            source_name, url = build_ref_url(s_id, locale)
            description = ""

        url_cell = f'<a href="{escape(url, quote=True)}" target="_blank">{escape(url)}</a>' if url else '—'

        rows.append(
            f'<tr id="ref-{s_label}">'
            f'<td>[{s_label}]</td>'
            f'<td>{escape(source_name)}</td>'
            f'<td>{escape(description)}</td>'
            f'<td>{url_cell}</td>'
            f'</tr>'
        )

    columns = ''.join(
        f'<th>{escape(locale[key])}</th>'
        for key in ('marker', 'source', 'description', 'original_link')
    )
    return (
        '<div class="references-section" id="references-section">\n'
        f'  <h2>{escape(locale["references"])}</h2>\n'
        f'  <p>{escape(locale["references_intro"])}</p>\n'
        '  <table>\n'
        f'    <thead><tr>{columns}</tr></thead>\n'
        '    <tbody>\n'
        + '\n'.join(rows) + '\n'
        '    </tbody>\n'
        '  </table>\n'
        '</div>'
    )


def build_footer(date_str: str, locale=None) -> str:
    """Build the localized full-width footer."""
    locale = locale or LOCALES[DEFAULT_LANGUAGE]
    return (
        '<div class="footer">\n'
        f'  <strong>{escape(locale["generated_by"])}</strong>'
        '  <span class="footer-divider">|</span>'
        f'  <strong>{escape(locale["search_date"])}: {escape(date_str)}</strong>\n'
        '  <br>\n'
        f'  {escape(locale["disclaimer"])}\n'
        '</div>'
    )


def build_summary_cards(md_text: str, locale=None) -> str:
    """Render cards only when the assessment provides four recognized ratings."""
    locale = locale or LOCALES[DEFAULT_LANGUAGE]
    summary = re.search(r'^#{2,4}[ \t]+9\.1\b[^\n]*\n(.*?)(?=^#{1,4}[ \t]+|\Z)', md_text, re.M | re.S)
    if summary:
        md_text = summary[1]
    elif re.search(r'^#{2,4}[ \t]+', md_text, re.M):
        return ''

    cards = []
    for key in RATING_KEYS:
        label, *values = locale['ratings'][key]
        match = re.search(
            rf'^[ \t]*(?:[-*][ \t]+)?{re.escape(label)}[ \t]*[:：][ \t]*([^\n]+)$',
            md_text, re.I | re.M,
        )
        if not match:
            return ''
        ratings = {value.casefold(): value for value in values}
        value = ratings.get(match[1].strip().casefold())
        if value is None:
            return ''
        css = 'warn' if key == 'risk' else 'good'
        cards.append(
            f'<div class="summary-card {css}">'
            f'<div class="label">{escape(label)}</div>'
            f'<div class="value">{escape(value)}</div>'
            '</div>'
        )
    return f'<div class="summary-cards">{"".join(cards)}</div>'


def convert_md_to_html(
    input_path: str, output_path: str, date_str: str, language=DEFAULT_LANGUAGE, locale_file=None
):
    """Read UTF-8 Markdown and write a complete styled HTML report. date_str is the search date, e.g. 2026-08-10."""
    language, locale = resolve_locale(language, locale_file)
    # 1. Read Markdown
    md_path = Path(input_path)
    if not md_path.exists():
        print(f"ERROR: Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)
    md_text = md_path.read_text(encoding='utf-8')

    # 2. Extract headings and source markers
    headings = extract_headings(md_text)
    ref_ids = extract_references(md_text)

    # 3. Convert Markdown, including tables
    html_body = md_lib.markdown(
        md_text,
        extensions=['tables', 'fenced_code', 'nl2br', 'sane_lists'],
        output_format='html5'
    )

    # 4. Inject heading IDs for navigation
    html_body = inject_heading_ids(html_body, headings)

    # 5. Make source markers clickable
    html_body = make_ref_links(html_body)

    # 6. Build page components
    toc_sidebar = build_toc_sidebar(headings, locale, include_references=bool(ref_ids))
    references_section = build_references_section(ref_ids, md_text, locale)
    footer = build_footer(date_str, locale)
    summary_cards = build_summary_cards(md_text, locale)

    # 7. Use the first h1 or filename as report title
    title_match = re.search(r'^#\s+(.+)$', md_text, re.MULTILINE)
    report_title = title_match.group(1).strip() if title_match else md_path.stem

    # 8. Assemble the HTML page
    full_html = f"""<!DOCTYPE html>
<html lang="{escape(language, quote=True)}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(report_title)}</title>
  <style>
{CSS_TEMPLATE}
  </style>
</head>
<body>
  <div class="layout">
    {toc_sidebar}
    <div class="main-content">
      <div class="report-header">
        <h1>{escape(report_title)}</h1>
      </div>
      {summary_cards}
      {html_body}
      {references_section}
    </div>
  </div>
  {footer}
  {JS_TEMPLATE}
</body>
</html>
"""

    # 9. Write output
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(full_html, encoding='utf-8')

    # 10. Print conversion statistics
    table_count = html_body.count('<table>')
    tr_count = html_body.count('<tr>')
    cell_count = html_body.count('<th>') + html_body.count('<td>')
    toc_count = len(headings) + bool(ref_ids)
    file_size = len(full_html.encode('utf-8'))

    print(f"✅ HTML conversion complete")
    print(f"   Input file: {input_path}")
    print(f"   Output file: {output_path}")
    print(f"   File size: {file_size:,} bytes")
    print(f"   Tables: {table_count}")
    print(f"   Table rows: {tr_count}")
    print(f"   Cells: {cell_count}")
    print(f"   Contents entries: {toc_count}")
    print(f"   Source markers: {len(ref_ids)} (S1-S{max(ref_ids) if ref_ids else 0})")
    print(f"   Search date: {date_str}")


# ─── Command-line entry point ─────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Project novelty review Markdown to HTML converter',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python md_to_html.py --input report.md --output report.html --date "2026-08-10"
  python md_to_html.py -i report.md -o report.html -d "2026-08-10"
        """
    )
    parser.add_argument(
        '-i', '--input',
        required=True,
        help='Input Markdown file path'
    )
    parser.add_argument(
        '-o', '--output',
        required=True,
        help='Output HTML file path'
    )
    parser.add_argument(
        '-d', '--date',
        default=datetime.now().strftime('%Y-%m-%d'),
        help='Search date (e.g. "2026-08-10"); defaults to today'
    )

    parser.add_argument('--language', default=DEFAULT_LANGUAGE, help='Output language tag (default: %(default)s)')
    parser.add_argument('--locale-file', help='Complete UI translation JSON for another language')

    args = parser.parse_args()
    try:
        convert_md_to_html(args.input, args.output, args.date, args.language, args.locale_file)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
