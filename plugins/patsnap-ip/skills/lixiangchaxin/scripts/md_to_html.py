#!/usr/bin/env python3
"""
md_to_html.py - 立项审查报告 Markdown → HTML 转换器

功能：
1. 读取 Markdown 报告文件，使用 markdown 库（含 tables 扩展）完整转换为 HTML
2. 生成左侧固定侧边栏目录（260px，position: sticky），滚动联动高亮
3. 将 [S#] 源标记转为可点击锚点链接，跳转到底部参考文献列表
4. 自动提取参考文献条目，含原始 URL 可点击链接
5. 页面底部全宽 footer（生成工具 + 检索日期 + 免责声明）
6. 仅适配桌面端（最大宽度 1600px），不做移动端响应式

用法：
  python md_to_html.py --input report.md --output report.html --date 2026年8月10日

依赖：
  pip install markdown>=3.5
"""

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


# ─── CSS 样式模板 ───────────────────────────────────────────────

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

# ─── JavaScript 模板 ─────────────────────────────────────────────

JS_TEMPLATE = r"""
<script>
// 滚动联动高亮：浏览到某章节时，左侧对应目录项自动高亮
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

  // 点击 [S#] 锚点跳转 + 高亮闪烁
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


# ─── 辅助函数 ───────────────────────────────────────────────────

def slugify(text: str) -> str:
    """将标题文本转为合法的 HTML id 锚点。"""
    import unicodedata
    text = unicodedata.normalize('NFKC', text).strip().lower()
    text = re.sub(r'[^\w\u4e00-\u9fff\- ]', '', text)
    text = re.sub(r'\s+', '-', text)
    return text or 'section'


def extract_headings(md_text: str) -> list:
    """从 Markdown 文本提取所有标题（h2/h3/h4），返回 [(level, text, slug)] 列表。"""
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
    """
    从 Markdown 文本提取所有 [S#] 引用标记。
    返回排序去重后的列表 [(s_id, full_match)]。
    """
    refs = set()
    for m in re.finditer(r'\[S(\d+)\]', md_text):
        s_id = int(m.group(1))
        refs.add(s_id)
    return sorted(refs)


def build_ref_url(s_id: int) -> tuple:
    """
    根据引用编号返回 (来源名称, 原始URL)。
    编号规则见 SKILL.md 源标记规则（三段制）：
      S1-S99   → 专利检索结果（智慧芽专利数据库）
      S100-S199 → 非专利文献检索结果（论文/产业报告/标准）
      S200+    → 项目查重检索结果
    具体来源 URL 优先从 MD 报告内容中提取，此函数仅提供回退默认值。
    """
    if 1 <= s_id <= 99:
        return ("专利检索结果", "")
    elif 100 <= s_id <= 199:
        return ("非专利文献检索结果", "")
    else:
        return ("项目查重检索结果", "")


def extract_ref_entries_from_md(md_text: str) -> dict:
    """
    从 MD 报告内容中尝试提取引用来源条目。
    读取独立条目、列表或表格行中的 [S#]，保留实际来源 URL。
    正文中的行内引用不覆盖来源条目；不根据编号生成网址。
    返回 {s_id: (description, url)} 字典。
    """
    entries = {}
    pattern = r'^\s*(?:[-*]\s+|\|\s*)?\[S(\d+)\]\s*(.*)$'
    for m in re.finditer(pattern, md_text, re.MULTILINE):
        s_id = int(m.group(1))
        body = m.group(2).strip().strip('|').strip()
        link = re.search(r'\[([^\]]*)\]\((https?://[^\s)]+)\)', body)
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
    """将 HTML 内容中的 [S#] 文本替换为可点击的锚点链接。"""
    def replacer(m):
        s_num = m.group(1)
        return f'<a class="ref-link" data-ref="S{s_num}" href="#ref-S{s_num}">[S{s_num}]</a>'
    return re.sub(r'\[S(\d+)\]', replacer, html_content)


def inject_heading_ids(html_content: str, headings: list) -> str:
    """在 HTML 标题标签中注入 id 属性，用于 TOC 锚点跳转。

    使用正则匹配所有 <hN>...</hN> 标签，根据标题文本的 slug 化结果注入 id。
    支持标题中包含 <code> 等内联标签的情况。
    """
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

# ─── 主转换逻辑 ─────────────────────────────────────────────────

def build_toc_sidebar(headings: list) -> str:
    """构建左侧侧边栏目录 HTML。"""
    if not headings:
        return '<div class="sidebar"><h3>目录</h3><ul class="toc"><li><a>无标题</a></li></ul></div>'

    toc_items = []
    for level, text, slug in headings:
        css_class = f'toc-h{level}'
        toc_items.append(
            f'<li><a class="{css_class}" data-target="{slug}" href="#{slug}">{text}</a></li>'
        )
    # 在目录末尾添加"引用来源说明"
    toc_items.append(
        '<li><a class="toc-h2" data-target="references-section" href="#references-section">引用来源说明</a></li>'
    )
    return (
        '<div class="sidebar">\n'
        '  <h3>报告目录</h3>\n'
        '  <ul class="toc">\n'
        + '\n'.join(toc_items) + '\n'
        '  </ul>\n'
        '</div>'
    )


def build_references_section(ref_ids: list, md_text: str = "") -> str:
    """构建底部参考文献列表 HTML（表格形式，4列：标记/来源/说明/原始链接）。

    优先从 MD 内容提取来源信息，回退到默认映射。
    使用 <tr id="ref-S#"> 作为锚点目标，确保 [S#] 点击跳转有效。
    """
    if not ref_ids:
        return ''

    md_refs = extract_ref_entries_from_md(md_text) if md_text else {}

    rows = []
    for s_id in ref_ids:
        s_label = f"S{s_id}"
        if s_id in md_refs:
            desc, url = md_refs[s_id]
            source_name = desc if desc else f"来源 S{s_id}"
            description = desc
        else:
            source_name, url = build_ref_url(s_id)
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

    return (
        '<div class="references-section" id="references-section">\n'
        '  <h2 id="引用来源说明">引用来源说明</h2>\n'
        '  <p>本报告中标记 <code>[S#]</code> 的引用来源如下，点击标记可跳转至此处：</p>\n'
        '  <table>\n'
        '    <thead><tr><th>标记</th><th>来源</th><th>说明</th><th>原始链接</th></tr></thead>\n'
        '    <tbody>\n'
        + '\n'.join(rows) + '\n'
        '    </tbody>\n'
        '  </table>\n'
        '</div>'
    )


def build_footer(date_str: str) -> str:
    """构建页面底部全宽 footer。"""
    return (
        '<div class="footer">\n'
        f'  <strong>报告生成工具：Eureka（智慧芽）</strong>'
        f'  <span class="footer-divider">|</span>'
        f'  <strong>检索日期：{date_str}</strong>\n'
        '  <br>\n'
        '  本报告仅供立项参考，不构成正式法律意见。\n'
        '</div>'
    )


def build_summary_cards(md_text: str) -> str:
    """
    从报告内容提取四象限摘要卡片（创新性/市场前景/侵权风险/技术可行性）。
    如果无法提取，返回空字符串。
    """
    cards = []
    # 尝试从 9.1 综合评估结论 提取
    patterns = [
        (r'创新性[：:]\s*(强|较强|一般|弱)', '创新性', 'good'),
        (r'市场前景[：:]\s*(好|较好|一般|差)', '市场前景', 'good'),
        (r'侵权风险[：:]\s*(高|中|低)', '侵权风险', 'warn'),
        (r'技术可行性[：:]\s*(高|中|低)', '技术可行性', 'good'),
    ]
    for pat, label, css in patterns:
        m = re.search(pat, md_text)
        if m:
            val = m.group(1)
            cards.append(
                f'<div class="summary-card {css}">'
                f'<div class="label">{label}</div>'
                f'<div class="value">{val}</div>'
                f'</div>'
            )
    if len(cards) == 4:
        return f'<div class="summary-cards">{"".join(cards)}</div>'
    return ''


def convert_md_to_html(input_path: str, output_path: str, date_str: str):
    """
    主转换函数：读取 MD 文件，转换为带完整样式的 HTML 文件。

    Args:
        input_path: 输入 Markdown 文件路径
        output_path: 输出 HTML 文件路径
        date_str: 检索日期字符串（如 "2026年8月10日"）
    """
    # 1. 读取 MD 文件
    md_path = Path(input_path)
    if not md_path.exists():
        print(f"ERROR: Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)
    md_text = md_path.read_text(encoding='utf-8')

    # 2. 提取标题和引用标记
    headings = extract_headings(md_text)
    ref_ids = extract_references(md_text)

    # 3. 使用 markdown 库转换（含 tables 扩展，确保表格完整转换）
    html_body = md_lib.markdown(
        md_text,
        extensions=['tables', 'fenced_code', 'nl2br', 'sane_lists'],
        output_format='html5'
    )

    # 4. 注入标题 id（用于 TOC 锚点跳转）
    html_body = inject_heading_ids(html_body, headings)

    # 5. 将 [S#] 标记替换为可点击锚点链接
    html_body = make_ref_links(html_body)

    # 6. 构建各组件
    toc_sidebar = build_toc_sidebar(headings)
    references_section = build_references_section(ref_ids, md_text)
    footer = build_footer(date_str)
    summary_cards = build_summary_cards(md_text)

    # 7. 提取报告标题（第一个 # 标题或文件名）
    title_match = re.search(r'^#\s+(.+)$', md_text, re.MULTILINE)
    report_title = title_match.group(1).strip() if title_match else md_path.stem

    # 8. 组装完整 HTML 页面
    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{report_title}</title>
  <style>
{CSS_TEMPLATE}
  </style>
</head>
<body>
  <div class="layout">
    {toc_sidebar}
    <div class="main-content">
      <div class="report-header">
        <h1>{report_title}</h1>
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

    # 9. 写入输出文件
    out_path = Path(output_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(full_html, encoding='utf-8')

    # 10. 输出统计信息
    table_count = html_body.count('<table>')
    tr_count = html_body.count('<tr>')
    cell_count = html_body.count('<th>') + html_body.count('<td>')
    toc_count = len(headings) + 1  # +1 for references section
    file_size = len(full_html.encode('utf-8'))

    print(f"✅ HTML 转换完成")
    print(f"   输入文件: {input_path}")
    print(f"   输出文件: {output_path}")
    print(f"   文件大小: {file_size:,} 字节")
    print(f"   表格数量: {table_count}")
    print(f"   表格行数: {tr_count}")
    print(f"   单元格数: {cell_count}")
    print(f"   TOC条目: {toc_count}")
    print(f"   引用标记: {len(ref_ids)} 个 (S1-S{max(ref_ids) if ref_ids else 0})")
    print(f"   检索日期: {date_str}")


# ─── 命令行入口 ─────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='立项审查报告 Markdown → HTML 转换器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python md_to_html.py --input report.md --output report.html --date "2026年8月10日"
  python md_to_html.py -i report.md -o report.html -d "2026年8月10日"
        """
    )
    parser.add_argument(
        '-i', '--input',
        required=True,
        help='输入 Markdown 文件路径'
    )
    parser.add_argument(
        '-o', '--output',
        required=True,
        help='输出 HTML 文件路径'
    )
    parser.add_argument(
        '-d', '--date',
        default=datetime.now().strftime('%Y年%m月%d日'),
        help='检索日期（如 "2026年8月10日"），默认为今天'
    )

    args = parser.parse_args()
    convert_md_to_html(args.input, args.output, args.date)


if __name__ == '__main__':
    main()
