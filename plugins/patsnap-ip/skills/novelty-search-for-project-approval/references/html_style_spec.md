# HTML 样式规范

本规范定义 `scripts/md_to_html.py` 生成的 HTML 报告的样式要求。

转换器用 `--language zh-CN` 或 `--language en` 同时设置网页 `lang`、目录、来源表、页脚和摘要等级。其他交付语种用 `--language <语言标签> --locale-file <UTF-8 JSON>`。参照脚本内 `LOCALES` 的任意一项保留全部键，翻译标签和 `ratings` 各数组的维度名称及等级值，保持等级顺序。Markdown 第 9.1 节使用对应的「维度：等级」行，任一等级无依据时省略四张卡并在正文标待核。

---

## 布局结构

```
┌──────────────────────────────────────────────────┐
│                  .layout (1600px)                 │
│  ┌────────┐  ┌──────────────────────────────────┐│
│  │sidebar │  │        .main-content             ││
│  │(260px) │  │  ┌─.report-header──────────────┐ ││
│  │sticky  │  │  │  报告标题 + meta              │ ││
│  │        │  │  └─────────────────────────────┘ ││
│  │ 目录    │  │  ┌─.summary-cards─────────────┐ ││
│  │ 导航    │  │  │ 创新/市场/风险/可行性       │ ││
│  │        │  │  └─────────────────────────────┘ ││
│  │        │  │  正文内容（h2/h3/h4/p/table/...） ││
│  │        │  │  ┌─.references-section─────────┐ ││
│  │        │  │  │  引用来源说明 [S#]           │ ││
│  │        │  │  └─────────────────────────────┘ ││
│  └────────┘  └──────────────────────────────────┘│
├──────────────────────────────────────────────────┤
│              .footer (全宽 1600px)                │
│  报告生成工具：Eureka（智慧芽）| 检索日期 | 免责   │
└──────────────────────────────────────────────────┘
```

## 核心样式要求

### 1. 左侧侧边栏（.sidebar）
- 宽度：260px，`min-width: 260px`，`flex-shrink: 0`
- 背景：`#2c3e50`（深蓝灰）
- `position: sticky; top: 0; height: 100vh; overflow-y: auto`
- 目录项 `.toc a`：13px，左边框 3px transparent，hover 时高亮
- `.toc a.active`：蓝底 `#3498db` 白字，左边框橙色 `#e67e22`
- 层级缩进：h2=20px, h3=35px, h4=50px

### 2. 右侧主内容区（.main-content）
- `flex: 1; padding: 30px 50px; min-width: 0`
- 最大宽度由 `.layout` 的 `max-width: 1600px` 控制

### 3. 报告头部（.report-header）
- 渐变背景：`linear-gradient(135deg, #0d3b5e, #1a5276)`
- 白色文字
- `.header-meta strong` 必须 `color: #fff`（确保深蓝背景上的可读性）

### 4. 摘要卡片（.summary-cards）
- 4列网格：`grid-template-columns: repeat(4, 1fr)`
- 卡片顶部 4px 彩色边框（good=绿, warn=橙, default=蓝）

### 5. 表格样式
- `width: 100%; border-collapse: collapse`
- 表头 `th`：深蓝底 `#1a5276` 白字，`padding: 10px 12px`
- 单元格 `td`：`padding: 8px 12px`，底部 1px 边框
- 斑马纹：偶数行 `#f8f9fa`
- hover：`#e8f4f8`

### 6. 引用块（blockquote）
- 背景：`#fdf2e9`（浅橙）
- 左边框：4px `#e67e22`
- `blockquote strong` 必须 `color: #b9420f`（对比度 5.4:1，确保浅橙背景上的可读性）

### 7. 源标记链接（.ref-link）
- 内联超链接样式，11px 加粗
- 蓝色文字 `#2980b9`，浅蓝背景 `#e8f4f8`
- hover 时反转为蓝底白字
- `vertical-align: super` 上标定位
- 点击后平滑滚动到对应参考文献，目标元素黄色高亮闪烁 2 秒

### 8. 参考文献列表（.references-section）
- 位于正文之后、footer 之前
- **使用表格形式**（4列：标记/来源/说明/原始链接），不使用 div 列表
- 每条 `<tr id="ref-S#">` 供锚点跳转（id 在表格行上）
- 含原始 URL 可点击链接（`target="_blank"`）
- **仅保留一个引用来源区块**，不得重复

### 9. Footer（.footer）
- 位于 `.layout` 之外，全宽横跨页面底部
- 深色背景 `#2c3e50`，灰色文字
- 内容：报告生成工具：Eureka（智慧芽）| 检索日期 | 免责声明
- `max-width: 1600px; margin: 0 auto`

### 10. 打印样式（@media print）
- 隐藏侧边栏
- `.layout` 改为 `display: block`
- footer 改为无背景、深色文字

## 不做的适配
- **不做移动端响应式**：无 `@media (max-width: 768px)` 断点
- **不做表格列数限制**：表格保持 MD 原始列数，桌面端可横向滚动

## JavaScript 功能

### 滚动联动高亮
- 使用 `IntersectionObserver`，`rootMargin: '-80px 0px -70% 0px'`
- 滚动到某章节时，左侧对应目录项自动高亮为蓝底白字

### [S#] 点击跳转
- 点击 `[S#]` 标记 → `preventDefault` → 平滑滚动到 `#ref-S#`
- 目标元素先移除 `.ref-target` 类，触发 reflow 后重新添加，实现高亮闪烁动画

### 标题 ID 注入（TOC 导航跳转）
- HTML 生成时必须为正文所有 `<h2>`/`<h3>`/`<h4>` 标题注入 `id` 属性
- `id` 值为标题文本的 slug 化结果（小写、去标点、空格转 `-`）
- 与左侧目录 `data-target` 值一一对应，确保点击目录可平滑滚动到对应章节
- 注入逻辑须使用正则匹配（非字符串替换），以处理标题中含 `<code>` 等内联标签的情况
- 注入前须检查标题是否已有 `id`，避免重复

## HTML 输出质量检查

生成 HTML 后须检查以下项目：

1. HTML 内容是否与 MD 完全一致（无遗漏章节/表格/段落）？
2. `[S#]` 标记是否可点击跳转？参考文献是否含原始 URL？
3. 左侧目录是否可滚动联动高亮？
4. Footer 是否全宽显示在页面最底部？
