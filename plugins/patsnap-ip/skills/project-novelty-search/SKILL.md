---
name: project-novelty-search
description: "Generate review reports for proposed science and technology R&D projects using patent data, scientific literature and industry information. Follow the R&D-oriented patent navigation framework of GB/T 39551-2020, incorporating the technology readiness assessment of GB/T 22900-2022 and the scientific and technological achievement evaluation of GB/T 44731-2024. Produce structured project initiation review reference reports in Markdown and HTML for researchers to incorporate into project proposals."
---


## 工具使用

按业务步骤选择工具；需要衔接查询、核对统计口径或处理证据限制时，阅读[工具使用要点](references/tool-usage.md)。完整参数和返回结构以运行时工具定义为准。公司、产品、产业和标准资料可结合用户材料及环境可用的网页检索/读取能力核实。能力或证据缺失时明确受限范围，不编造数据，不把摘要、样本或来源链接当作完整证据。

## 适用场景

当用户需要为拟立项研发课题生成专利导航+立项审查报告时使用本 skill。典型触发意图：
- "帮我做一个立项审查报告"
- "课题查新/项目查重"
- "专利导航分析"
- "立项前专利风险评估"

## 输入参数

从用户提供的课题信息中提取以下字段：

| 参数 | 必填 | 说明 |
| :--- | :--- | :--- |
| project_name | 是 | 课题名称 |
| tech_field | 是 | 技术领域/方向 |
| core_problem | 是 | 拟解决的核心技术问题 |
| tech_route | 是 | 拟采用的技术路线 |
| keywords | 是 | 检索关键词（中英文） |
| classification | 否 | IPC/CPC分类号 |
| target_market | 是 | 目标市场/应用场景 |
| client_org | 是 | 委托单位名称 |

若用户提供的信息不完整，通过对话一次性询问缺失的必填字段。

## 工作流程

### 数据与工具

专利明细使用`search_patent`，总量、趋势和分布使用`aggregate_patents`，原文和法律记录分别使用`fetch_patent`与`fetch_patent_lifecycle`；论文使用`search_literature`和`fetch_literature`。

全量统计缺失时说明缺口，不能用检索样本推断全量。产业、市场与标准资料需结合用户材料或网页来源核实；论文提及某标准不证明该标准现行有效。

### Step 1: 信息确认

1. 提取输入参数，确认 8 个字段是否齐全
2. 缺失必填字段时通过对话补齐
3. 基于关键词和分类号预构建检索式

### Step 2: 专利检索

使用 `search_patent` 完成全球专利检索，使用 `aggregate_patents` 获取专利聚合统计。

1. 定位 `search_patent` 与 `aggregate_patents` 并检查实际参数 schema
2. **必须用关键词+IPC分类号构建组合检索式**（不可仅用关键词检索）
3. **全量计数、年度趋势、申请人排名及分布必须调用 `aggregate_patents` 获取**，按实际支持的统计维度执行（不可基于样本推断全量）
4. 获取 Top 20 申请人排名、技术分支分布、年度趋势
5. 筛选高被引专利和核心专利清单

**必须获取的数据（基于全量统计，非样本）：**
- 专利总量 + 年度申请趋势（近20年）
- Top 20 申请人排名
- 技术分支/功效矩阵分布
- 中国 vs 海外专利分布
- 高被引/核心专利清单（3-5件）

详细检索策略见 `references/search_strategy.md`。

### Step 3: 非专利文献检索

1. 论文使用`search_literature`；产业、政策和标准结合用户材料与环境可用的网页检索/读取能力
2. 检索科技论文（研究热点、关键突破）
3. 检索并分析产业报告（市场规模、增长率、主要玩家），无法取得时保留栏目并说明缺口
4. 核对相关国家标准、行业标准的正文、版本与生效信息；未取得原文时标为待核实
5. 关键网页需要读取正文，不能只依据摘要或URL下结论；读取能力不可用时请求必要材料
6. **网页来源记录原始URL、日期和实际读取范围；用户材料与独立核验分开标注**
7. **学术论文必须通过 `search_literature` 查找并给出智慧芽文献链接**；详情核实使用 `fetch_literature`，将检索返回的`data.docs[].id`作为`paper_id`传入

### Step 4: 项目查重检索

1. 使用 `search_patent`，以委托单位名称为申请人检索其已公开专利
2. 使用 `search_literature` 检索委托单位已发表的科技论文
3. 识别与本课题主题高度相似的已有成果（3-5件）
4. 评估重复立项风险

### Step 5: 报告生成（Markdown）

按 `references/report_structure.md` 中定义的九大章节结构生成完整报告。

**关键规则：**
- 所有数据标注来源标记 `[S#]`，S# 与检索步骤对应
- 缺失事实标注“未取得／需进一步验证”；有依据的情景测算须列出来源、公式和假设，不能用“预估”包装缺失的市场数字、专利数量或TRL证据
- 报告末尾附"检索策略附录"，**必须以表格形式输出**（模板见 `references/search_strategy.md`）
- 检索策略附录前须包含"分析方法详细说明"章节（模板见 `references/report_structure.md`）
- 报告保存到用户指定目录，无指定时保存到当前会话工作区

### Step 6: HTML 转换

使用 `scripts/md_to_html.py` 将 MD 报告转换为带样式的 HTML 文件。

**调用方式：**
```bash
python scripts/md_to_html.py --input <md_file> --output <html_file> --date <检索日期>
```

HTML 样式规范详见 `references/html_style_spec.md`。转换器依赖本地Python与Markdown库，库不可用时保留MD并使用本地文件能力按同一版式生成HTML，不调用外部转换服务。

## 报告结构

报告包含九大章节，完整结构定义见 `references/report_structure.md`。概要如下：

1. 国外产业技术现状与发展趋势
2. 国内产业技术现状与发展趋势
3. 课题创新性分析（含关键专利对比表、先进性量化对标表）
4. 知识产权目标与布局规划（含分层布局表）
5. 知识产权风险识别（FTO初筛）
6. 市场预测与产业化前景
7. 技术成熟度评估（TRL等级判定 + 里程碑表）
8. 项目查重
9. 立项综合建议（含建议等级表）

## 源标记规则

- `[S1]`~`[S99]`：专利检索结果（智慧芽专利数据库）
- `[S100]`~`[S199]`：非专利文献检索结果（论文/产业报告/标准）
- `[S200]`+：项目查重检索结果
- 每个标记对应参考文献列表中的一条，含来源名称和原始 URL

## 质量自检清单

输出前必须逐条检查：

1. 所有数据是否有来源？无来源的数据是否标注"预估"或"参考"？
2. 技术对比是否具体？有没有空泛的"创新性强"而无证据？
3. 风险等级判定是否有依据？不是拍脑袋的高/中/低？
4. 专利号、申请人、数字等硬信息是否准确？
5. 有没有超出数据支撑能力的过度推断？
6. 免责声明是否到位？
7. 语言是否专业克制，没有 AI 腔和营销话术？
8. 方法论引用是否准确（标准编号 + 名称）？

HTML 输出质量检查见 `references/html_style_spec.md`。

## 标准依据

引用标准前核对编号、名称、版本及适用条款；不能把TRL或指标映射直接当作标准要求。未取得标准原文时说明核验限制。

| 标准编号 | 标准名称 | 用途 |
| :--- | :--- | :--- |
| GB/T 39551-2020 | 专利导航指南 | 研发活动类导航方法框架 |
| GB/T 22900-2022 | 科学技术研究项目评价通则 | 技术就绪度（TRL）评价方法 |
| GB/T 44731-2024 | 科技成果评估规范 | 技术价值评估指标体系 |
