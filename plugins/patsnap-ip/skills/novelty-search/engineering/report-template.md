# 报告生成：默认模块与用户模板

查新报告在宿主生成，MCP 不提供报告工具或任务存储。默认使用固定 HTML 模块，把本次数据填进去；用户提供模板时，由 harness 阅读模板并填入数据，保留用户选择的结构和样式。用户选择申请人技术路线图时，按[独立路线图报告规则](../business/applicant-roadmap.md)另行生成与交付，不修改本协议的查新报告草稿或输出。

## 默认报告

宿主用下面的格式写 `report-draft.json`，由包内的 [渲染器](../scripts/render_report_html.py) 校验原始回执、嵌入图证和阅读交互，再按[报告内容规范](../references/report_structure.md)输出单文件 HTML。宿主 Python 环境需要 `markdown-it-py`。在 Skill 根目录运行：

```sh
python3 scripts/render_report_html.py --input /path/to/task/report-draft.json --output /path/to/task/report.html
```

## 阅读与打印约定

- 首页先给主方案结论与风险，再展示统计、本次评价对象和完整理由；`not_supported` 的创造性统一标为「创造性支持不足」。标题与阶段提示写面向读者的文字，不使用重跑、格数等内部执行术语。
- 「对照表关注方案」只放在第 05 节；选择方案用于突出矩阵中的关联特征，不改变前文主方案结论。章节链接使用 `data-report-chapter-link`，直接定位章节；具体格子、段落与附图继续使用原有证据弹窗，内部隐藏仓库不能整体展开。
- 颜色统一读取 `report.css` 的 Core UI 色阶，正文 16px、元数据及矩阵 14px、章节标题 24px；字号为偶数，间距限定 0/2/4/8/12/16/20/24/32/40/48。Eureka 品牌图形保持原样。
- HTML 与分片导出都加载 `report-print.css`。超过两篇文献时打印专用表每组至多两篇，重复完整特征与文献身份，保留全部事实、复核信息和出处；两篇以内直接打印原矩阵。屏幕矩阵保持原有横向布局。

## 封面与检索附录

- 封面使用「查新结论 · 主方案」。`primary_verdict` 从已核对的主方案判断填写。主方案的新颖性不成立时写「主方案不具备新颖性」；创造性未单独评价时保持该状态。新颖性尚未完成时说明关键依据待补。多方案总摘要放在总览正文，不替换主方案判断。未设公开日上限时在 `primary_scope_and_date` 说明本次采用的范围，保留时间资格的限定。封面固定对应主方案。
- 附录 A 固定为「数量概览 → 日期与记录说明 → 实际使用的检索路线 → 逐次记录」。数量、状态、输入、筛选条件均取自回执；语义检索的返回上限不冒充数据库命中数。`searches[].purpose` 保留已记录的查询目的；可补 `searches[].appendix: {title, summary}`，提供忠实于实际输入的简短标题与说明。没有摘要时展示输入前 300 字，完整输入、执行检索式、全部参数及失败信息始终保留在记录弹窗。
- 附录 B 固定为「文献身份 / 相关技术内容 / 已核对材料」三栏，D 编号与矩阵一致，公开号直接打开已有专利原文阅读器。只计数实际有比较结果的文献，未完成者单列，部分完成不标成完成。`documents[].reason` 继续保存纳入理由；可补 `documents[].appendix: {title, summary, materials: ["核实过的材料范围"]}`。短标题与相关内容缺省复用新颖性展示字段或原始文献名称，材料缺省使用 CC 的 `coverage.text_scope`；不自动猜测权利要求范围、说明书范围、附图数量。完整核对范围、图证清单与材料缺口保留在「查看核对记录」弹窗。
- `report.appendix_presentation` 可提供 `introduction`、`search_note`、`scope_summary`、`supplementary_summary` 和 `supplementary: [{title, description}]`。复用旧检索时在 `search_note` 如实说明；仅填真实补读资料。补读资料不计为正式对比文献。原 `search_summary`、章节 Markdown 和 `limitations` 完整保留在对应弹窗。以上均为宿主展示数据，不增加 MCP 状态或改变工具参数。
- 两个附录正文直接展开；弹窗只承载长记录与核对材料。采用 Core UI 白底色阶、16px 正文、14px 元数据、24px 标题和 Eureka 蓝色文字链接（无箭头）。模板与分片导出共同加载 `report-appendices.css`；保留 `search-strategy` / `search-results` 章节锚点及现有原文阅读器。

结论 `reason` 是直接给读者看的连贯说明，不是内部分析摘要。先用一句话说结论，再分段讲清理由；不要以 D1、F2 等编号代替文献或具体技术关系。新颖性按决定性文献说明「公开什么、缺少什么、为何仍有区别」，直接使用准确公开号，并在已有依据时带上日期、段落或图号。创造性说明最接近技术、具体改动、改动动机与配合条件，区分文献事实和工程推断，最后说明为什么支持当前结论。篇幅由证据决定，不为短而省掉推理，也不重复抄完整矩阵。

封面直接展示 `reason` 的 Markdown 段落，不截断，也不自动附加技术效果、问题、路径等字段清单。结构化 `analysis` 保留在后面的完整分析中；宿主写结论时应将其中决定性内容组织成普通文字。没有完整依据时如实说清未决点，不由渲染器补造理由。标题、主评方案名称与说明都使用具体名称和纯文字；D/F 编号仅用于详细对照和证据关联。

## Markdown 正文

章节正文可放在任务内独立 `.md` 文件，在 `report-draft.json` 的 `parts` 引用；也可直接填写 `content`，两者二选一。不配置 `parts` 时使用默认六部分，矩阵和分析照常生成。

```json
{
  "parts": [
    {"type": "overview", "content_file": "narrative/overview.md"},
    {"type": "novelty", "content_file": "narrative/novelty.md"},
    {"type": "inventiveness", "content_file": "narrative/inventiveness.md"},
    {"type": "recommendations"},
    {"type": "comparison"},
    {"type": "search"}
  ]
}
```

例如 `narrative/overview.md` 可以写普通段落、列表及 `**加粗**`，也可用 `[特征对比](#comparison)` 指向默认模块。章节正文放在对应结构化模块之前，不能替代矩阵、修改 CC 事实或覆盖方案结论。

结论 `reason`、建议、技术效果、实际问题、结合路径的说明和 `search_summary` 同样支持 Markdown。引文、特征文字、图号和原文位置保持结构化原值。正文图片使用 `![说明](asset:名称)`，并在顶层 `assets` 登记任务内 `path`、`name` 和可选 SHA256 `ref`；不用远程图片或 Base64 文本。文件路径相对于草稿，不能逃出任务目录。

方案 `description` 用两到三句连贯文字说明评价对象、关键部件或步骤怎样配合以及本次范围，内容只取自交底。首页只展示该方案名称和连贯说明，不追加特征编号条或字段列表；完整特征定义在后面的对照表展开。

## 先准备方案与共同特征

先按完整交底确定实际要评价的产品、方法和有独立价值的具体化方案。不强制每个任务都有多个方案。为同一关系使用同一条特征，各方案只选择自己采用的条目；不能把具体方法步骤直接作为更宽产品的必要条件。

宿主保存 `feature-plan.json`：

```json
{
  "disclosure_sha256": "原始disclosure.txt的SHA256",
  "features": ["完整技术关系1", "完整技术关系2"],
  "feature_evidence": [
    {"feature": "完整技术关系1", "source_quote": "交底原句", "image_labels": []},
    {"feature": "完整技术关系2", "source_quote": "另一段交底原句", "image_labels": []}
  ],
  "solutions": [
    {"name": "方案名称", "kind": "product", "description": "本方案的完整组合", "feature_numbers": [1, 2]}
  ],
  "coverage": [
    {"quote": "原始交底中的连续文字", "treatment": "evaluated", "feature_numbers": [1, 2], "reason": "该段关系纳入本方案"}
  ]
}
```

`feature_labels` 可在特征计划顶层提供与 `features` 等长的非空短标题列表，用于方案总览的文字标签，例如「贴合盘绕保持」。必须忠实概括对应关系，不代替完整特征、不改变 CC 输入；缺省时展示完整关系文字，不猜缩写。

### 技术方案概述的展示数据

正式生成的报告固定使用「主方案说明 → 关键关系 → 问题/方案/效果 → 评价范围 → 完整技术关系表」。章节内容直接展开，长交底原文只在出处弹窗中显示。原有 `comparison-fN` 锚点与后续矩阵保持对应。

- `report.technical_overview` 可提供 `title`（自然语言标题，可用一个换行分成两行）、`technical_solution`（主方案的连贯说明）、`technical_problem`、`solution_summary`（问题/方案/效果一行里的简明做法）、`technical_effect`。只填写交底有支持的内容，缺少问题或效果时不补造。标题与概要不堆 D/F 编号。
- `feature_summaries` 是与 `features` 等长的简明说明列表，与 `feature_labels` 配合展示关键关系。宿主从原交底整理；完整定义仍在表格中，不因摘要而删除。旧数据未提供这些字段时直接显示原有定义。
- `feature_evidence[].highlight_quotes` 可列出当前 `source_quote` 中需要高亮的连续原句。脚本逐字校验，不能写概括、拼接句或其他特征的引文；缺省高亮整个 `source_quote`。同一段支持多个特征时分别保存各自高亮。
- `image_labels` 只关联该次输入的 `disclosure_images`。有图时在出处弹窗中展示图号、原图和放大；没有图不占位、不借用对比文献的图、不让模型生成结构图。
- `solutions[].steps` 可为确有操作顺序的方法方案提供 `[{"title", "description", "feature_numbers"}]`。编号须属于该方案，描述和顺序由宿主按原交底核对。未填写时不从特征排列推断流程。
- 关键关系 1～3 项按数量横排，4 项两行，5 项以上逐行展示；手机统一单列。数量不由模型决定，也不固定凑三点。

`solutions[]` 与顶层还可带以下可选字段，只影响封面方案总览的呈现，缺省时保持平铺布局：

| 字段 | 位置 | 作用 |
| --- | --- | --- |
| `groups` | 顶层 `[{"title","feature_numbers"}]` | 给特征命名分组，如「容器配合」。一个特征至多属于一组，编号须存在。 |
| `parent` | `solutions[]` | 指向另一个已规划方案的名称，用于标出「新增」的特征，不能指向自己。 |
| `change_description` | `solutions[]` | 相对 `parent` 的具体化说明，非空文字。 |
| `optional_feature_numbers` | `solutions[]` | 本方案明确采用的可选实现，须是本方案 `feature_numbers` 的子集；折叠展示。 |

`features` 可以由提取工具生成或由用户/Skill 填写；Skill 核对并保留原句、图片出处。同一套关系不为每篇文献重新提取。多个方案共享的关系合成一份比较清单，各篇 CC 一次核对这份清单，报告按方案选择对应条目。

`coverage` 覆盖原始文字，逐段分清已评价关系、可选细化和背景。`treatment` 为 `evaluated`、`optional` 或 `background`；已评价段落关联特征，可选细化说明未纳入的理由。脚本核对原文、哈希和文字覆盖；技术内容如何归类仍由 Skill 负责。

## 报告数据

`report-draft.json` 只写数据和真实文件路径：

```json
{
  "title": "技术方案查新报告",
  "language": "zh-CN",
  "report": {
    "feature_plan_file": "feature-plan.json",
    "primary_solution": "方案名称",
    "status": "partial",
    "publication_date": "2020-01-01",
    "headline": "本次主要结论",
    "notice": "需要展示的阶段状态",
    "findings": [
      {
        "solution": "方案名称",
        "novelty": {"status": "pending", "reason": "逐篇对应与关键区别"},
        "inventiveness": {"status": "pending", "reason": "已有风险和未决问题"},
        "recommendation": "有依据的申请方向与下一步",
        "recommendation_detail": {"risk": "主要风险", "direction": "优化方向", "value": "技术价值"}
      }
    ],
    "documents": [
      {
        "label": "D1",
        "request_file": "calls/本篇CC/request.json",
        "comparison_file": "calls/本篇CC/response.json",
        "reviews": [
          {"request_file": "calls/某次复核/request.json", "response_file": "calls/某次复核/response.json"}
        ]
      }
    ],
    "searches": [
      {"tool": "search_patent", "request_file": "calls/检索/request.json", "response_file": "calls/检索/response.json"}
    ],
    "search_summary": "实际检索思路",
    "limitations": ["具体未决事项"]
  }
}
```

- `recommendation_detail` 可选，三项至少填一项，按「主要风险 / 优化方向 / 技术价值」分段展示；不填则显示 `recommendation` 原文。`recommendation` 仍必填，用于封面。

### 04 改进建议的阅读字段

`report.recommendation_presentation` 是可选的宿主展示数据，不进入 MCP 输入、不替代 CC、复核或新创性判断。新报告应按业务规则撰写这些字段。模板不会替作者补写建议或推导新结论。

```json
{
  "headline": "产品，明确具体配合\n方法，讲清完整顺序",
  "emphasis": "讲清完整顺序",
  "eyebrow": "报告评价对象的简短名称",
  "summary_title": "下一步行动方向",
  "summary": "有实际依据的总体建议。",
  "chapter_note": "从评价结论，到下一步行动",
  "sections": [
    {
      "kind": "structure",
      "title": "产品结构怎么深化",
      "solutions": ["与 feature plan 完全相同的方案名称"],
      "lead": "结构改进的重点",
      "introduction": "为什么建议这样做，已有何种支持。",
      "points": [{"title": "实际改进方向", "body": "具体结构配合与应说明的效果。"}],
      "notes": [{"title": "某方案特有限定", "body": "只说明该限定带来的变化。"}]
    },
    {
      "kind": "process",
      "title": "方法顺序怎么讲清",
      "solutions": ["实际评价的方法方案名称"],
      "lead": "需要解释的关键衔接",
      "introduction": "已有局部依据和待核实的完整关系。",
      "stages": [{"label": "阶段名称", "title": "动作", "body": "说明该阶段的顺序与配合。", "highlight": true}],
      "focus": {"title": "下一步集中核实", "body": "具体待核实问题。"}
    },
    {
      "kind": "materials",
      "title": "建议补充的材料",
      "subtitle": "材料需要说明什么",
      "items": [{"title": "实际材料名称", "body": "需补充的具体内容。"}]
    }
  ],
  "closing": {"title": "材料明确后的动作", "body": "具体的后续评价安排。"}
}
```

- 根节点必填 `headline`、`summary_title`、`summary`、非空 `sections`；其余根字段可选。`emphasis` 必须是标题中确实存在的连续文字，标题可用换行。
- `structure` / `process` 必须有非空 `solutions`、`title`、`lead`、`introduction` 和对应非空 `points` / `stages`。`notes`、`focus` 都可选。`materials` 必填 `title` 和非空 `items`，`subtitle` 可选。
- `points` / `notes` / `items` / `focus` / `closing` 只接受非空 `title`、`body`。`stages` 额外允许非空 `label` 和布尔 `highlight`，每组至多高亮一个关注阶段；它不表示风险、完成进度或结论。所有对象拒绝未知字段。
- 全部 `structure` / `process` 的 `solutions` 合起来必须恰好覆盖所有评价方案一次。允许一个组适用多个方案；没有方法就不生成方法组，没有材料清单就不凑材料组。分组数、条目数、阶段数均不固定。
- 正文 `body`、`summary`、`introduction` 采用安全 Markdown；标题和标签纯文字转义。文案按报告目标语言撰写，不引入固定中文业务内容。
- 正式报告保留每个 `recommendations-solution-N` 定位锚点；合并组的多个方案定位到同一建议组。建议是跨方案行动说明，切换评价方案不会隐藏相关建议；展开/恢复阅读也不折叠本章。
- 不提供该对象时，完整保留每个方案原有 `recommendation` / `recommendation_detail`，用同一左右分栏展示，不凭模板自动概括或删减。数据导出保留该对象，渲染和工具仍无状态。
- `publication_date` 为含当天的公开日上限；用户要求某日之前时换算成前一天，没有日期不自行填写。
- `novelty.summary`、`inventiveness.summary` 可各提供一句完整的关键理由，专用于方案总览；不写 D/F 编号，必须与完整 `reason` 和状态一致。缺省时使用 `reason` 的第一句完整文字，不按字数截断。首页与详细分析始终展示完整 `reason`。
- `findings` 每个方案恰好一项。状态使用 `supported`、`not_supported`、`pending`、`not_assessed`。报告整体只有全部应评价内容完成时才填 `complete`；否则为 `partial`。
- 可在 `report.technical_overview` 补充 `technical_problem`、`technical_solution` 和 `technical_effect`，依据原交底撰写。旧草稿可直接重渲染，方案描述可作为技术方案概述，缺少依据的技术问题和效果省略。
- 按编号 CC 的正文/图片来自响应，按详情 CC 来自原请求。按详情结果没有标题、日期时，`metadata_file` 可直接引用原始取文回执，渲染器按精确公开号读取 `materials[].source`，也兼容原来的 `patent` 元数据文件。路径均在任务目录内。
- 批量 CC 的整批请求和回执可以共用文件。每个报告文献项增加 `document_index`，使用原始结果的 `index`（从 0 开始）。正文、图片与比较从同一项读取，失败项单列待处理。
- `reviews` 引用实际请求和回执。脚本核对原判断、交底、特征及材料；改判更新当前表格，同时保留原判断。旧复核、失败和材料不足不冒充通过。
- 结论为 `not_supported` 时须有在先文献同一安排的证据。若复核改变了本方案的公开事实或依据，或者原 CC 的互斥判断覆盖了更大的特征集合，用同一交底、同一篇文献的同一图文材料调用单篇 `compare_patent_by_detail`，`features` 只传该方案采用的特征，顺序与方案一致。把宿主保存的实际回执填到 `findings[].novelty.arrangement_check`，对象包含 `request_file` 与 `response_file`。无法确认同一安排时将结论标为 `pending`。

### 格子上的常规设计与公知常识

- 新的逐篇 CC 可在 `comparisons[].routine` 返回 `difference`、`basis` 和 `expectation`。报告对仍为「未公开」或「未提及」的格子展示「常规设计」，点开格子可读完整理由。历史回执没有此字段时保留原状。事实改判或原依据发生变化时，旧常规理由不能沿用。
- 确有依据的公知常识由宿主写入 `report.common_knowledge[]`。每项提供 `publication_number`、从 1 开始的 `feature_number`、当前生效的 `comparison` 原对象、说明为何适用于该区别的 `reason`，以及 `source`（`file` 为任务内可核对的原文文本路径，另填 `title`、ISO `date`、`locator` 和原文 `quote`）。脚本核对当前格子、原句和日期上限。出处还须能支持评价时点的本领域公知性及适用性，由宿主核查。
- 两个标记用于创造性分析，文献公开状态保持其原有口径。复核回执只认证公开事实，标签本身不能作为惯用直接置换或整体创造性的结论。

### 创造性分析数据

需要形成创造性评价时，在该方案 `inventiveness.analysis` 中填写：

```json
{
  "closest_publication_number": "本方案已比较的公开号",
  "difference_feature_numbers": [2, 3],
  "technical_effect": "真实区别的技术效果",
  "objective_problem": "实际技术问题",
  "routes": [
    {
      "title": "具体结合或改造路径",
      "scope": "whole_solution",
      "result": "unresolved",
      "feature_numbers": [2, 3],
      "teaching": "原文起点与启示",
      "motivation": "为什么会这样改",
      "obstacles": "必要配合、障碍及解决情况",
      "reason": "这条路径的实际判断",
      "evidence_refs": [
        {"publication_number": "实际公开号", "feature_number": 2, "evidence_number": 1}
      ]
    }
  ],
  "overall_reason": "各项改动在完整方案中能否共同成立"
}
```

`scope` 为 `local`（局部区别）或 `whole_solution`（完整方案）；`result` 为 `established`、`not_established`、`unresolved`。证据编号从1开始，指向当前比较或复核后的实际证据。区别必须与当前 CC 一致；完整路径覆盖全部区别。

确定否定创造性需要成立的完整路径；肯定创造性需要已核实的完整路径分析，不能还有成立或未决的决定性路径。新颖性肯定须逐篇有已核实区别；决定性未提及和必要隐含按业务规则复核。脚本检查关联和逻辑一致性，技术判断由 harness 负责。

## 生成默认报告

1. 保存结构化草稿和章节正文，引用任务内的原始回执与附件。按开头命令运行渲染器。
2. 核对方案切换、逐篇判断、矩阵、证据弹窗、原图、复核和两个附录。只有文字证据时说明材料范围。保留阶段结论与具体未决事项。
3. 用宿主已有的制品能力预览并交付生成的 `report.html`。

## 用户提供模板时

用 `--validate-only --data-output /path/to/task/report-data.json` 导出校验后的数据。由宿主读取实际模板并填充，保留其章节、样式和交付形式。复核、证据或材料缺口可放在模板的附录或附带文件中。

面向读者的说明不重复追加「在本次检索范围内」「仅供参考」「不构成授权保证」等通用防御性套话。结论直接表述，必要的日期条件、未核实的技术关系和材料缺口应写在对应位置。风险条下保留模板统一的一行口径说明，正文不再重复。

## 02/03 的阅读排版与专利原文

正式模板将新颖性组织为「左侧结论＋右侧判断摘要、评价范围与连贯解释、逐篇公开内容与关键区别、其他方案的结论变化」，将创造性组织为「左侧结论＋右侧判断摘要、评价范围与连贯解释、已有起点与逐项改造、动机/配合条件/整体判断、其他方案的风险与未决阶段」。核心解释不折叠。05 保留完整逐格事实、常规设计/公知依据和复核记录，不再在 02 复制一套长卡片。

每个 `findings[].novelty` / `inventiveness` 可选 `presentation`，仅供宿主组织展示，不传给 MCP，不替代原判断：

- `headline`：纯文字标题，不用 D/F 编号代替技术名称；可用换行组织两行结论。
- `verdict_summary`：右侧判断下的简短解释，可用 Markdown 加粗决定性关系。判定标签始终取真实 `status`。
- `scope`：本节评价范围的阅读版；准确保留部件/步骤关系和边界，完整方案定义仍在 01。未提供时使用方案原描述。
- `introduction`：章节顶部的连贯解释。未提供时完整显示 `reason`，不自动截断。提供时保留判断所需的逻辑，不只写一个结论标签；原 `reason` 继续保存在草稿及封面。
- 新颖性的 `documents`：按 `publication_number` 关联实际比较文献，每项含 `known`（已经公开什么）、`difference`（关键区别及原因），可选 `title`（易读名称）、`evidence_refs`（选出支撑该行说明的真实引用，格式与分析引用相同）。未选引用时显示对应区别的全部依据；显示段落号、权利要求号或图号，不以一个计数替代出处。完整证据仍在 05 和原文阅读器中。不写新的状态字段。没有摘要的文献直接采用真实 CC 判断，不删掉该文献。
- 创造性的 `routes`：与 `analysis.routes` 一一按序对应，可选 `title`、`teaching`、`motivation`、`obstacles`、`reason` 的阅读版文字；缺项回退原字段。`engineering` 可把配合说明中的工程约束单独成段。保留具体改动、动机、配合约束与未决点，不能把局部成立写成完整路径成立。路径状态、范围、特征和出处始终取原分析。

创造性可再补 `starting_point: {title, description, evidence_refs}`，其引用必须来自实际最接近文献。每条展示路线的 `changes` 是 `{title, description, feature_numbers, evidence_refs}` 数组，按具体改动逐项说明；必须覆盖该条原路线的全部特征，不固定为两项或三项。来源可取同方案其他关系的启示，但不能据此把待改造的区别标为已公开。提供路线阅读版时，必须将技术问题、效果和整体判断完整组织进引言、起点、动机、配合或结果中；不是删除这部分论证。

其他方案可用 `delta: {title?, scope, reason}` 代替重复整张逐篇表。`scope` 说清新增/改变的限定，`reason` 说明结论为何改变或不变、独立的决定性区别和未决点；只改排版不改原 `reason` / `analysis`。没有完整变化摘要时，模板继续显示原完整分析，不自动截断。主评方案不能使用 delta。

方法方案的创造性 delta 可含 `stages: [{title, description, route_numbers}]`。`route_numbers` 是实际 `analysis.routes` 的 1 基序号，所有原路线都必须被覆盖。阶段状态由关联路线导出：全为成立才标成立；包含未决则标未决；全为不成立则标不成立。显示局部/完整范围，不允许展示字段自行指定状态，也不能拿局部成立替代全流程成立。阶段数量自适应。

所有公开号直接进入「技术要点＋原文」双栏阅读器，中间不再展示专利详情卡片页。链接使用蓝色文字，不加箭头。左侧要点数由真实特征决定，不限三项；右侧保留完整已获取原文，按摘要/权利要求/说明书分区，引用按逐字匹配高亮，段落号及上下文保留。没有匹配引文时不伪造高亮；附图只展示真实保存的材料。引用弹窗也显示前后文。独立 HTML 和 App 共用阅读器交互，关闭、看图返回均恢复阅读位置。

打包须包含 `report_analysis.py`、`report_patent.py`、`report-analysis.css`、`report-patent-reader.css/js`。导出片段的 manifest 已列出所需样式及合并后的 runtime；不能只取 HTML 片段而遗漏这些资源。模板、阅读器和宿主草稿负责展示，工具继续保持无状态。

### 05：技术关系对照与引用阅读器（1.5.11）

`report_comparison.py` 只组织展示，不重新判断公开情况。特征 × 文献表保持完整；逐篇详情、完整复核理由和引用原文保存在隐藏证据库，由原锚点打开。组合路径集中在第 03 节，第 05 节不重复展开。

第 05 节的 `parts[].content` 用于补充依据说明；有公知资料时写清实际支持范围与来源。常规设计理由仍在对应格。不能把流程参考自动升级为公知常识，不能补造尚未执行的复核。

可在宿主草稿 `report.comparison_presentation` 中提供简明展示文字：

```json
{
  "reviews": [{"publication_number": "CN100A", "feature_number": 2, "summary": "对已保存复核理由的简明说明。"}],
  "optional": [{"coverage_index": 3, "title": "可选接口细化", "summary": "解释本次未纳入必要条件的内容。"}]
}
```

`feature_number` 从 1 开始，`coverage_index` 是 feature plan 的 `coverage` 数组下标（从 0 开始）。复核摘要必须关联真实复核；可选细化必须关联 `treatment=optional` 的原交底段。状态、原文、原始复核理由仍取保存回执；缺少展示字段时直接展示原理由，不截断，也不猜摘要。条目数量不限。

App 与导出 HTML 共用 `report-evidence-reader.js` 的段落排版、来源定位和高亮保留逻辑。证据页签显示实际段落/图号；原文不改写，保留前后段和附图。打包需包含 `report_comparison.py`、`report-comparison.css`、`report-evidence-reader.js/.d.ts/.css`，并遵循片段 manifest 的完整样式表列表。新增字段完全由宿主管理，不增加 MCP 工具会话状态。

“查看完整对照与依据”仍指向原对照行锚点，由两端共用的 `renderComparisonReader` 展示：左侧保留完整要求、事实判断、复核及补充依据，右侧直接切换已保存的上下文、高亮和附图。标题优先使用对应文献原文阅读器中的技术要点短标题；没有材料时明确显示空态，不生成引文。独立报告进入全文后返回须恢复原页签和两栏滚动位置，App 保留父弹窗；单点说明书继续使用原引用阅读器。
