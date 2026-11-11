---
name: novelty-search
description: 对技术方案、发明交底书或专利文本开展轻量查新，完成现有技术检索、逐特征对比和新颖性／创造性初评，导出 HTML 报告。适用于申请前查新和快速现有技术筛查；不用于 FTO、完整无效证据检索、既有报告质量审核或最终法律意见。
---

# 技术方案查新

用 MCP 工具编排轻量查新：1.总结技术方案 -> 2.提取技术特征 -> 3.生成检索要素 -> 4.多路召回 -> 5.筛选列表 -> 6.特征对比 -> 7.检索报告与导出。

## 适用范围

**适用目标：** 对技术方案开展申请前查新或快速现有技术筛查，依据实际检索文献核对技术特征是否已公开，形成新颖性／创造性初评。

**输入与交付：** 输入为待查新的技术方案、发明交底书或作为技术方案分析对象的专利文本，按“启动引导”取得 `TECH_TEXT`。交付技术特征、检索记录、候选文献、逐特征对比、初评与改进建议，以及 HTML 报告。

**范围限制：** 结论限于实际检索范围和已完成的文献对比，不保证可授权。不执行 FTO 侵权分析、完整无效证据检索或既有报告质量审核，不出具最终法律意见。

## 启动引导

获取技术方案文本，记为 **`TECH_TEXT`**：

- 若用户已提供技术文本，直接赋值。
- 若用户说明“用 case1 开启查新”（或 case2 / case3），读取 `examples/case1.txt`（或对应文件）全文作为 `TECH_TEXT`。
- 若未提供，按下列格式提示用户输入后等待：

请提供待查新的技术方案文本，建议只输入一个技术方案，200-500 字效果最佳。
也可以使用样例开启查新：

- 用 case1 开启查新：*人形机器人的腿部动力结构，包括跨步驱动单元、左大腿、右大腿...*
- 用 case2 开启查新：*具有图像识别能力的电话机。它包括电话、与电话链接的摄像装置...*
- 用 case3 开启查新：*一种管状工件的加工工装及加工方法，包括两个装夹闷头和至少两个支撑座...*

`TECH_TEXT` 确认非空后进入步骤 1。

样例文件映射：case1 -> `examples/case1.txt`；case2 -> `examples/case2.txt`；case3 -> `examples/case3.txt`。

同时根据 `TECH_TEXT` 维护流程语言字段 `WORKFLOW_STATE.language`：

- 中文文本写入 `"CN"`。
- 英文文本写入 `"EN"`。
- 如果用户明确指定报告语言，以用户指定为准。
- 后续步骤凡需要选择语言相关内容（例如品牌名或生成型报告文案），都必须读取 `WORKFLOW_STATE.language`，不要重新根据自然语言上下文猜测。

语言一致性规则：

- 用户可见的生成型内容必须与 `WORKFLOW_STATE.language` 一致。英文输入时，步骤标题、表头、fallback 文案、降级说明、查新结论、评述和建议均使用英文；中文输入时使用中文。
- 不翻译检索系统返回的原始文献标题、专利标题、网页标题和论文标题；但当字段是多语对象（如 `{ "CN": "...", "EN": "..." }`）或同时存在中英文字段时，必须优先取与 `WORKFLOW_STATE.language` 匹配的版本。

## 工具使用

使用插件已配置的专利与论文工具。执行前静默核对当前工具定义；完整参数、分页限制和响应以运行时 Schema 为准。首次提取或对比前读取[三工具公开调用契约](references/analysis-tools.md)。

| 步骤 | 工具或本地处理 | 用途 |
| --- | --- | --- |
| 1 | 本地基于用户原文归纳 | 总结技术方案，保留原文依据 |
| 2 | `feature_extract`，`purpose="novelty"` | 提取技术特征与证据 |
| 3 | 本地检索要素整理 | 从特征归纳关键词、同义词，分类号需核实 |
| 4.1 | `search_patent`，语义策略 | 语义专利检索 |
| 4.2 | `build_patent_boolean_query` → `search_patent`，布尔策略 | 三轮渐进构式与检索 |
| 4.3 | `search_literature`，必要时 `fetch_literature` | 论文检索与摘要核实 |
| 4.4 | 当前服务无网页检索工具 | 保留栏目、明确未执行及覆盖缺口 |
| 5 | `scripts/merge_candidates.py` | 确定性融合语义与布尔候选 |
| 6 | `claim_chart`，`purpose="novelty"`；必要时 `fetch_patent` | 逐特征公开性对比与原文核验 |
| 7 | 本地有来源的分析 + `scripts/render_html_report.py` | 新创性初评、改进建议与 HTML 导出 |

`TASK_ID`、`language`、`round_no`、`summary_result` 等为本地流程字段，不套用到 MCP 请求。提取与对比只使用 `input={purpose,text,attachments?,patents?}`，正文始终为同版本真实方案，不用摘要替换；不传 `task_id/data` 包装，也不传 `language`、`features`、`result_id`、`documents`、`mode` 或 `scope`。语种在本地转换，原文引文保留。

从 `structuredContent` 或唯一可解析的 JSON 文本取得完整响应。检索检查 `status=success/error`、`error_message`；分析检查 `status=completed/partial/failed`、`errors` 与逐项错误。保留原始响应、请求、实际查询与完整下载；下载失败与业务失败分别记录。不能从截断的对话预览落盘。

[工具使用要点](references/tool-usage.md)定义本地字段转换和脚本用法。`scripts/adapt_mcp.py` 只转换完整响应，不调用远程工具；未知响应包装或缺少必需字段时退出，不猜测返回结构。先保存原始响应到 `raw_results`，再把转换结果写到本地报告字段，明确区分服务事实与本地生成内容。

## 状态

步骤之间只通过 `WORKFLOW_STATE` 传递结构化数据，不依赖自然语言记忆。每步结束后写入 `<CWD>/.novelty_search/<TASK_ID>/workflow_state.json`；工作目录不可写时使用 `/tmp/novelty_search/<TASK_ID>/workflow_state.json`。

`WORKFLOW_STATE` 保存后续步骤可直接消费的机器可读数据。工具原件不能被用户可见总结、判断概览或展示摘要替代；本地分析按各步骤约定结构写入独立报告字段，并注明来源。

`WORKFLOW_STATE` 必须保存完整的 MCP 结构化返回结果，禁止保存展示层截断后的数据。`Top30`、`patents[:30]`、`results[:30]` 等切片只允许用于用户可见展示，绝不能写入 `workflow_state.json` 或传给后续步骤。若 Agent 框架展示的 MCP response / raw JSON 已被截断，不能从该截断内容中提取并落盘；必须重新获取完整结构化结果，或停止流程并说明无法保证状态完整性。

原始工具结果保存到 `raw_results.<step_id>`，适配后的完整列表写入对应业务字段；本地摘要、检索要素和评述均标注 `source="local_analysis"`，与原始响应分存。`candidate_patents` 的 Top50 和步骤 6 的 Top5 是流程选择范围，原始召回列表仍完整保留。

状态文件写入必须使用本 skill 自带脚本 `scripts/workflow_state.py`，不要用 REPL、临时脚本或手工拼接 JSON 覆盖状态文件。脚本入参保持简单：

```bash
python3 <SKILL_DIR>/scripts/workflow_state.py init <STATE_PATH>/workflow_state.json --task-id <TASK_ID> --text "<TECH_TEXT>" --language <CN|EN>
# 或者当 TECH_TEXT 来自样例文件/临时文件时：
python3 <SKILL_DIR>/scripts/workflow_state.py init <STATE_PATH>/workflow_state.json --task-id <TASK_ID> --text-file <TECH_TEXT_FILE> --language <CN|EN>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json summary_result <STEP_RESULT_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json search_results.semantic <STEP_RESULT_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json candidate_patents <STEP_RESULT_JSON>
```

其中 `init` 的技术文本可以用 `--text` 直接传入，也可以用 `--text-file` 从文件读取；多行或含特殊字符的文本优先保存为 UTF-8 文件后使用 `--text-file`；不能将用户内容直接拼入 shell 命令。`set` 的第三个参数支持点路径，第四个参数必须是 JSON 文件路径；脚本会把该文件解析为结构化 JSON 后写入目标字段，不会把 object/array 序列化为字符串。每步 MCP 返回后，先把完整结构化原件和适配结果分别写入 JSON 文件，再调用 `workflow_state.py set` 更新对应字段；该临时 JSON 文件不得包含为展示而截断、重排、摘要化后的数据。

最小状态：

```json
{
  "task_id": "<TASK_ID>",
  "tech_text": "<TECH_TEXT>",
  "language": "CN",
  "summary_result": {},
  "feature_extract_result": [],
  "keywords_extract_result": [],
  "search_results": {
    "semantic": [],
    "boolean": [],
    "paper": [],
    "website": []
  },
  "candidate_patents": [],
  "feature_comparison_result": {"final_res": []},
  "novelty_review_with_suggestions_result": {},
  "raw_results": {},
  "search_queries": {},
  "step_durations_seconds": {},
  "failed_searches": []
}
```

4.2 布尔检索完成后，`search_results.boolean` 保存三轮数组，结构如下：

```json
[
  {
    "round_no": 1,
    "query": {"query_no": "BQ1", "query": "<真实参考表达式>", "boolean_query": "<真实执行引用>", "reason": "<本地构建思路>", "source": "local_analysis"},
    "status": "success",
    "hit_count": 0,
    "returned_count": 0,
    "result_count": 0,
    "patents": [],
    "merged_patents": []
  }
]
```

## 输出规范

用户可见输出必须从业务流程开始。`TECH_TEXT` 确认非空后，先展示查新计划，再执行步骤；不要先输出样例文件确认、MCP 检查、工具探测、参数读取、环境判断、准备完成等内部说明。

计划展示步骤状态和耗时，不展示 MCP 工具清单或内部准备细节：

```markdown
## 查新计划

| 步骤 | 状态 | 耗时 |
| --- | --- | --- |
| 1. 总结技术方案 | ⏳ 运行中 | - |
| 2. 提取技术特征 | ⬜ 等待中 | - |
| 3. 生成检索要素表 | ⬜ 等待中 | - |
| 4.1 语义专利检索 | ⬜ 等待中 | - |
| 4.2 布尔专利检索 | ⬜ 等待中 | - |
| 4.3 论文检索 | ⬜ 等待中 | - |
| 4.4 互联网资料检索 | ⬜ 等待中 | - |
| 5. 筛选列表 | ⬜ 等待中 | - |
| 6. 特征对比 | ⬜ 等待中 | - |
| 7. 检索报告与导出 | ⬜ 等待中 | - |
```

每个步骤实际成功后，将计划中对应项更新为 `✅ 完成`；失败或降级保持对应状态，不写成完整完成，当前步骤标为 `⏳ 运行中`，未开始步骤保持 `⬜ 等待中`。每个步骤开始前记录本地开始时间，结束、失败或降级时计算该步骤耗时秒数，写入 `WORKFLOW_STATE.step_durations_seconds.<step_id>`；4.1~4.4 各自按对应工具调用耗时记录，第 5 步“筛选列表”包含本地融合和列表整理，也按统一起止时间记录耗时。包含 `4.1` 等带点步骤键时，将整个耗时对象用 `workflow_state.py set ... step_durations_seconds <DURATIONS_JSON>` 写入，不能把步骤键拆为点路径。`step_durations_seconds` 中的值按小数点后 1 位保存，计划表和步骤标题直接渲染该值。

每一步的输出保持简洁：

1. `## 🟡 N、{名称}（耗时：<duration_seconds>s）`
2. `⏳ {阶段动作}...`
3. `📋 {结果名称}`，失败或无结果也要展示原因
4. `✅ 步骤 N 完成（耗时：<duration_seconds>s）`

关键结论用 `**查新结论：** ...`。失败、超时、降级用引用块：`> 降级说明：...`。表格优先用于技术特征、检索概况、候选列表和特征矩阵。除非用户要求，不输出完整 MCP 原始 JSON。

## 执行流程

### 1. 总结技术方案

在本地阅读 `TECH_TEXT`，按用户原文整理 `summary_result`，不调用不存在的摘要接口。字段为 `tech_subject`、`tech_solution`、`tech_problem`、`tech_efficacy`、`core_points`、`search_notes`、`source="local_analysis"`；每项在 `evidence` 中保存原句和位置。缺失问题、功效或数据写“未提供”，推断单独标识，不补造事实。`search_notes` 记录用户实际指定的时间、国家、语言等范围，未指定则记录未限定；不擅加有效状态或近期年份限制。

用户可见字段只展示 `summary_result.tech_solution`；归纳内容不是远程工具返回，也不替换后续提取、对比所用原方案。

展示格式：标题 + 文本框。

````markdown
📋 技术方案

```text
<summary_result.tech_solution>
```
````

### 2. 提取技术特征

对同版本原方案调用：

```json
{"input":{"purpose":"novelty","text":"<TECH_TEXT>"}}
```

确有同一方案的已授权 HTTP(S) 附件时按当前 Schema 增加 `attachments`；本地文件先读取为文本，不能把本地路径或未授权资料上传地址当下载 URL。

保留完整原件到 `raw_results.feature_extract`。从 `data.items[].data.features` 读取特征，核对逐项错误、证据和 warnings；由 `adapt_mcp.py feature` 转成本地 `feature_extract_result` 数组：

- 原 `feature_id` 保留；`text` → `feature_text_original`，`importance` → `weight`，`evidence` 原样保留。
- 编号按数组顺序显示 a、b、c…；不是后续对齐依据，不能取代真实 `feature_id`。
- `core/general/support` 显示为“核心／一般／辅助”；重要性不等于已证明的区别特征或公知特征。
- 空结果或全部失败时停止依赖特征的步骤；部分完成须列出缺口，不能标为完整成功。

| 特征编号 | 特征描述 | 重要性 |
| --- | --- | --- |
| a、b、c… | `feature_text_original` | `core/general/support` → 核心／一般／辅助 |

### 3. 生成检索要素表

本地基于 `summary_result` 与 `feature_extract_result` 整理，不调用独立的关键词提取接口。每个要素保存 `feature_id`、`feature_text_original`、`express=[{word:{key},extend:[{key}],ipc:[{key}]}]` 和 `source="local_analysis"`。关键词及中英同义词用于召回，不作为方案新增事实。IPC 只使用用户资料或实际检索文献中已核实且贴合的分类号；尚无依据时 `ipc=[]` 并显示 `-`，不得凭记忆编造分类号。

结果写入 `WORKFLOW_STATE.keywords_extract_result`，沿用步骤 2 的展示编号。

| 序号 | 检索要素 | 关键词 | IPC |
| --- | --- | --- | --- |
| a | `<feature_text_original>` | `<word.key>、<extend[].key>` | `<ipc[].key>` |

### 4. 多路召回

第 4 步拆成 4.1~4.4 四个子步骤。各子步骤独立展示；检索按当前分页能力获取预定范围并保留全部已返回结果。
4.1/4.3 互不依赖，可并行调用；4.4 单独记录能力缺口；4.2 依赖步骤 3 的检索要素，且自身是三轮串行调用（4.2.1→4.2.2→4.2.3），后一轮依赖前一轮结果，不能并行。
每个子步骤各自记录耗时到 `step_durations_seconds`（键：`4.1`/`4.2`/`4.3`/`4.4`，其中 `4.2` 为三轮合计），并各自更新计划表状态。

通用约定：

- 不要在展示层重新排序；直接使用工具返回的数组顺序。
- 某子步骤调用失败时，该路检索状态判为 `❌ 失败`；成功零命中为“成功／0 条”，不等于失败。工具不支持或部分执行标为降级，把 `{branch, reason}` 追加到 `WORKFLOW_STATE.failed_searches`，并用引用块说明；其余子步骤继续执行。
- 专利与论文链接只沿用工具真实返回的 `view_url` 或 `url`，不按 UUID 拼接或改写域名。没有可用链接时展示纯文本公开号／标题，内部 ID 只用于调用和追踪。
- 论文/互联网资料若 `url` 非空且支持超链接，标题展示为链接；标题缺失但有 `url` 时标题显示为 `URL`。

专利结果展示列（语义、布尔逐条召回通用）：

| 编号 | 专利号 | 标题 |
| --- | --- | --- |
| 从 1 开始按展示顺序编号 | 优先取 `PN_STR`，其次 `PN`，最后 `patent_id` | 优先取 `TITLE`，其次 `title`，缺失则显示 `-` |

论文/互联网资料展示列（4.3、4.4 通用）：

| 编号 | 标题 | URL |
| --- | --- | --- |
| 从 1 开始按展示顺序编号 | 优先取 `title`，其次 `TITLE`，缺失则显示 `-` | 优先取 `url`，其次 `URL`，缺失则显示 `-` |

以上 `TITLE`/`title`/`PN_STR`/`PN` 若为对象，按 `WORKFLOW_STATE.language` 优先取同语值；例如英文流程优先取 `EN`，中文流程优先取 `CN`。若没有同语值，再回退到另一语言或第一个非空值。

#### 4.1 语义专利检索

把完整方案或明确问题、结构和作用关系的自然语言描述作为语义查询：

```json
{"search_strategy":["semantic"],"semantic_query":"<实际自然语言技术检索描述>","collapse_family":false,"sort":"relevance","limit":50,"offset":0}
```

`search_strategy` 与参数严格绑定；只有用户确实限定范围时使用相应过滤策略。查新默认不限定法律状态，保留历史公开技术；分页大小以当前 Schema 为准。保留请求与完整响应，`data.docs` 经 `adapt_mcp.py search` 转换后写入 `search_results.semantic`。原 `id` → `patent_id`，`patent_number` 或 `pn[0]` → `PN_STR`，`title` → `TITLE`，其余日期、申请人、链接保留。`data.total_hits` 与本页 `returned_count` 分开记录，未知总量保持空值。

把实际执行文本写入 `search_queries.semantic`；展示 Top30，保留完整返回列表。空列表且请求成功时显示“检索成功，未返回语义专利结果”。

#### 4.2 布尔专利检索

保留 4.2.1 → 4.2.2 → 4.2.3 三轮渐进检索。每轮是一次构式、一次实际检索，后一轮依赖前轮实际总量与样本贴题度，不能把三轮并行发起。轮次与历史仅在本地状态维护，不向工具添加 `previous_rounds` 等未声明参数。

每轮先在本地形成完整自然语言检索意图，再调用：

```json
{"text":"<本轮完整自然语言检索意图>"}
```

将 `build_patent_boolean_query` 返回的 `data.boolean_query` **原样**用于检索：

```json
{"search_strategy":["boolean"],"boolean_query":"<实际返回的完整 boolean_query>","collapse_family":false,"sort":"relevance","limit":50,"offset":0}
```

布尔策略独占；不混入 `semantic_query`、`keywords` 或结构化 `filters`。`data.reference_query` 只供展示；不能展开、解析、改写或合成 `BOOLEAN_QUERY_ID:…`，也不能拿参考表达式冒充执行凭据。构式成功不代表检索成功。

每轮本地保存请求记录 `{round_no,query:{query_no,query,boolean_query,reason}}`：`query` 取真实 `reference_query`，`boolean_query` 取真实执行值，`reason` 是本地构建思路并注明来源，不伪称服务评述。保存构式原件和检索原件，使用 `adapt_mcp.py boolean --state ... --request ...` 生成包含新增轮次的完整轮次数组，再写入 `search_results.boolean`。

- 第一轮：覆盖主题对象与核心结构，偏精准。
- 第二轮：根据第一轮真实命中总量和样本贴题度，放宽同义词或换查作用关系；总量不可用时明确按样本调整。
- 第三轮：结合前两轮结果补充互补角度或已核实分类号，避免机械重复。
- 每轮保存 `hit_count=data.total_hits`（未知为 null）、`returned_count/result_count=len(data.docs)`、完整 `patents` 与截至本轮的 `merged_patents`。各轮本地合并按真实 ID 去重，以跨轮倒数排名融合排序；`boolean_fusion_score` 是本地排序值，不是服务相关性分数。
- 三轮均记录，包括失败或零命中；构式失败时不执行无效查询。失败轮保留前轮已取得结果，标 `status=failed/partial` 和原因，不能将其标为成功。

每轮展示：本轮思路、单行检索式表、真实命中数（未知写“未知”）、返回样本数与 Top30 结果。思路需说明相对前轮的调整；本地思路与服务原始表达式分列。

| 序号 | Query | 构建思路 |
| --- | --- | --- |
| BQ1／BQ2／BQ3 | 实际 `reference_query` | 本地本轮思路 |

4.2 整体耗时为三轮起止时间；已返回结果全部落盘，不以展示切片替代。

#### 4.3 论文检索

根据方案中的自然语言研究问题调用：

```json
{"search_strategy":["semantic"],"semantic_query":"<自然语言技术问题或机制>","limit":30,"offset":0}
```

术语检索可改用 `search_strategy=["keyword"]` 与 `keywords`；只有用户指定作者、机构、时间或被引约束时增加对应 `filters` 与 `filter` 策略。策略与参数严格绑定。把 `data.docs` 完整保存到 `search_results.paper`，请求和原件分存，实际查询写入 `search_queries.paper`。

标题、日期、DOI 和 URL 沿用真实返回值。需要进一步核实可调用 `fetch_literature(paper_id=<真实 id>)`，其基本信息和摘要不等于论文全文；未取得全文时披露阅读范围。论文不送入专利对比工具，仅作有来源的本地技术背景或补充评述。

展示 Top30；成功零命中与调用失败分开。

#### 4.4 互联网资料检索

当前项目配置的 MCP 无网页检索接口。本步骤保留，标记“降级／未执行：当前服务未提供网页检索”，`search_results.website=[]`，在 `failed_searches` 追加 `{branch:"website",reason:"当前服务未提供网页检索，未执行"}`。不伪造网页查询、成功状态或“互联网未发现相关资料”结论，不改用其他服务补齐。用户已有网页材料可另作有来源的补充材料，明确非本次检索结果。

### 5. 筛选列表

输入：

- `WORKFLOW_STATE.search_results.semantic`（4.1）。
- `WORKFLOW_STATE.search_results.boolean`（4.2 三轮结果数组）。
- `WORKFLOW_STATE.search_results.paper`（4.3）。
- `WORKFLOW_STATE.search_results.website`（4.4）。

先从 `WORKFLOW_STATE.search_results.boolean` 中确定最终布尔专利列表（脚本内部完成，仅供理解口径）：

- 取 `round_no` 最大的轮次（缺 `round_no` 时取数组末项），`final_boolean_patents = last_boolean_round.merged_patents`。
- 若没有可用轮次或最后一轮 `merged_patents` 为空，`final_boolean_patents` 取 `[]`；依据实际请求状态区分成功零命中、失败与部分执行。

执行：直接把已落盘的 `workflow_state.json` 传给本 skill 自带脚本，由脚本内部抽取语义结果与最后一轮布尔 `merged_patents` 并完成融合，不要再手工构造中间 JSON、也不要写临时脚本抽取或重排字段：

```bash
python3 <SKILL_DIR>/scripts/merge_candidates.py --input <CWD>/.novelty_search/<TASK_ID>/workflow_state.json
```

脚本向 stdout 输出 `candidate_patents` 数组 JSON。

输出：

- 取脚本 stdout 的 JSON 数组（脚本融合 `semantic + final_boolean_patents`，选择 Top50；原始列表不截断），写入 `WORKFLOW_STATE.candidate_patents`。
- 融合逻辑（语义/布尔加权排序）由脚本确定性完成，不要让模型自行估算或重排候选顺序。
- 后续输入：参与步骤 6 对比的专利列表默认取 `candidate_patents[:5]`；若用户对候选列表做了人为筛选或调整，则以用户确认后的列表作为对比专利列表。

展示：先汇总展示四路检索状态表，再展示筛选后的专利候选列表（只展示 Top30；论文和互联网资料已在步骤 4 展示，步骤 5 不重复展示）。

检索状态表（四路各自判定，数量取各路最终可展示结果长度；布尔检索取最后一轮 `merged_patents` 长度）：

| 检索路径 | 状态 | 数量 |
| --- | --- | --- |
| 语义检索（4.1） | 4.1 成功且 `failed_searches` 无 `branch=semantic` → `✅ 成功`，否则 `❌ 失败` | `len(search_results.semantic)` |
| 布尔检索（4.2） | 三轮均执行成功且无 `branch=boolean` → `✅ 成功`，成功零命中仍为成功；部分执行另标降级，否则 `❌ 失败` | `len(final_boolean_patents)` |
| 论文检索（4.3） | 4.3 成功且 `failed_searches` 无 `branch=paper` → `✅ 成功`，否则 `❌ 失败` | `len(search_results.paper)` |
| 互联网资料检索（4.4） | 当前服务无此工具 → `降级／未执行` | `len(search_results.website)` |

专利候选列表（按上述专利链接规则将专利号展示为链接，否则纯文本）：

| 编号  | 专利号                           | 标题                | 描述              |
| --- | ----------------------------- | ----------------- | --------------- |
| 1   | `PN_STR` / `PN` / `patent_id` | `TITLE` / `title` | `ranking_reason` |

步骤 5 结束后按实际候选立即调用步骤 6 的 `claim_chart`；没有候选时说明未取得可比文献，不发空请求。

### 6. 特征对比

对比列表默认 `candidate_patents[:5]`；用户已筛选或调整时使用用户实际选择，不在导出时切回默认五件。先写入完整 `comparison_patents`。只向工具提交真实专利 UUID／公开号，并使用同版本原方案：

```json
{"input":{"purpose":"novelty","text":"<TECH_TEXT>","patents":["<真实 UUID 或公开号>"]}}
```

保留完整原件到 `raw_results.claim_chart`。读取 `data.proposal_features` 和每篇 `data.patents[].comparisons`，使用 `adapt_mcp.py comparison --state ...` 写入 `feature_comparison_result`。方案特征由服务内部提取，不能向工具传特征数组；核对下游实际特征与步骤 2 的特征一致性。

本地报告结构仍为 `final_res=[{patent_id,PN_STR,TITLE,features,status,error?}]`，每个特征保存 `feature_id`、`feature_text_original`、`comparison_feature`、`type`、`reason`、`patent_evidence` 和原始 `comparisons`。对齐依赖真实特征 ID 及文本核验，不能按返回位置对齐；重新编号但文本一致时确定性匹配，无法对应则标未知并披露。表头元信息只按 ID／公开号关联，不能按顺序填入其他专利标题。

| 工具状态 | 报告状态 | 解释 |
| --- | --- | --- |
| `disclosed` | `public`／公开 | 有对应公开证据 |
| `partially_disclosed` | `partial`／部分公开 | 不能当全部公开、公知或未公开 |
| `not_disclosed` | `not_public`／未公开 | 仅限该文献和实际分析范围 |
| `unknown`／缺失／错误 | `unknown`／待确认 | 不得转成未公开或低风险 |

重要性 `core/general/support` 不能映射为公开性。当前工具不返回“公知”判断；不得为迎合模板生成该标签。阳性公开判断缺少原文证据时保守标待确认；未公开不等于已经证明具备新颖性或创造性。必要时 `fetch_patent` 核对说明书、公开日期及证据定位，保留核验来源，不改写原始工具结果。

失败专利仍保留一列，逐特征显示“未完成／待确认”和原始原因；缺失特征不能用 `feature_text_original` 作为对比文献内容。逐项 `patent_evidence` 中的原句、section/start/end、页码／段落可展开查看。`final_res` 为空或没有任何可用逐项对比时，不生成确定性新创性报告。

展示仍使用 Markdown 横向矩阵；行编号 a、b、c…仅供阅读：

|  | 发明特征 | 对比文献 1 | 对比文献 2 |
| --- | --- | --- | --- |
| 文献信息 | 方案摘要 | 标题、公开号、真实链接及已有日期／申请人 | 同左 |
| a | 特征原句 | 公开／部分公开／未公开／待确认 + 公开内容及证据位置 | 同左 |

### 7. 检索报告与导出

第 7 步生成“简要新创性评述”和“改进建议”，在本地基于原方案、实际检索范围与逐特征原文证据生成，不调用独立评述接口。使用 `novelty_review_with_suggestions_result` **本地报告字段**保存，并记录 `source="local_analysis"` 与 `evidence_refs`，不将字段名当作 MCP 工具。

结构保持：

- `novelty_conclusion`、`creativity_conclusion`：有充分依据时“是／否”，否则“待确认”。不得因样本未命中、部分公开或缺少网页检索直接下肯定结论。
- `reviews=[{review_type,content}]`：分别为新颖性评述、创造性评述。
- `summary` 与 `suggestions=[{title,content}]`：主要风险、优化方向、技术价值。
- 新颖性逐篇考察单一文献在相关时点是否公开全部必要特征和组合关系；不把多文献拼接当单篇公开。公开日未核实或用户未明确判断时点时列明时间条件。
- 创造性需说明最接近技术、区别特征、技术问题、组合动机及证据限制；工具的公开性标签不是创造性结论。不得把未公开直接等同非显而易见。
- 分析仅覆盖实际召回和默认五件／用户所选文献；记录三轮状态、未读全文、网页能力缺口及逐项未知，缺口影响结论时写“待确认”。

`reviews` 或 `suggestions` 缺失时展示相应“未形成评述／建议”，并说明缺少的依据；空比较结果不能以自然语言包装成完整报告。

展示格式：检索报告，包括 查新结论、简要新创性评述、改进建议和免责声明。引用文献时优先使用 `PN_STR`，不要直接展示内部 `patent_id` UUID。

```markdown
**查新结论：** 新颖性：<novelty_conclusion>；创造性：<creativity_conclusion>（本地初评，附范围与证据限制）

📋 简要新创性评述

| 类型 | 内容 |
| --- | --- |
| 新颖性评述 | <reviews[review_type=新颖性评述].content> |
| 创造性评述 | <reviews[review_type=创造性评述].content> |

📋 改进建议

| 建议 | 内容 |
| --- | --- |
| 主要风险 | <suggestions[title=主要风险].content> |
| 优化方向 | <suggestions[title=优化方向].content> |
| 技术价值 | <suggestions[title=技术价值].content> |

📋 免责声明

本报告部分内容由AI自动生成，仅供参考。本报告仅作为初步专利检索的参考性材料使用，未经专业人士确认前，不可作为法律意见使用，报告生成方不承担因使用、误用或依赖本报告导致的任何直接、间接或特殊损失。报告中的技术分析框架、算法模型及相关数据资产均受著作权法及商业秘密保护，未经授权方书面许可禁止反向工程、商业性传播或用于衍生开发。
```

#### 报告导出

生成上述展示内容后，作为步骤 7 的收尾自动导出一份 HTML 报告文件（无需用户额外要求）；用户另外要求 Word 时再补充导出。

导出 HTML：

- 使用本 skill 自带脚本 `scripts/render_html_report.py` 读取最终落盘的 `workflow_state.json`，不要在 `SKILL.md` 中手工拼接 HTML 或逐个替换占位符。
- 脚本使用本包的 `references/report_template.html` 中文模板和 `references/report_style.css`，并将 CSS 内联为单文件 HTML。模板默认中文；用户指定其他报告语种时，转换全部生成文案、表头和 lang（原文标题、引文保留），不把 CN/EN 字段传给分析接口，也不声称中文模板已自动生成英文报告。
- 此导出只生成本地 HTML 文件。本地评述保存为结构化报告字段；转换与渲染脚本不上传报告或生成在线报告链接。
- 报告封面采用“标题区 + 风险摘要 + 检索指标 + 三项结论卡”结构；三项结论卡固定为“最接近现有技术 / 关键区别 / 下一步工作建议”。
- “最接近现有技术”只展示状态中已有的申请人、申请日、公开日和逐特征公开情况；字段缺失时直接省略，禁止猜测。已公开特征名称只从 `feature_extract_result` 与最接近文献的逐项 `features` 对齐结果生成。
- “关键区别”只从逐特征对比中状态为未公开的特征生成，并同时受最终新颖性、创造性结论约束；没有足够数据时明确提示未识别到可直接支撑结论的区别，不得编造。
- “下一步工作建议”优先使用 `novelty_review_with_suggestions_result.suggestions`，同时按是否存在关键区别补充申请路径或差异补强路径；无关键区别时不得直接建议推进申请。
- 支持两种布尔状态结构：`search_results.boolean` 三轮对象，或 `search_results.boolean_per_query` + 扁平 `search_results.boolean`；报告只显示真实执行的检索策略；网页未执行时显示能力缺口，不能从关键词自动补造查询。结果明细保持完整。
- 文献展开按钮只显示“展开完整列表 / 收起列表”，不显示隐藏条数。
- 文件名：`novelty_report.html`，默认写入 `workflow_state.json` 所在目录；该目录不可写时落到 `/tmp/novelty_search/<TASK_ID>/novelty_report.html`。
- 导出完成后告知用户文件路径。

调用方式：

```bash
python3 <SKILL_DIR>/scripts/render_html_report.py --state <STATE_PATH>/workflow_state.json --out <STATE_PATH>/novelty_report.html --print-path
```

若 `render_html_report.py` 检测到“被标记为”“被标注为”“标签为”“特征对比表显示”等后台过程表达，步骤 7 标记为导出失败，并提示需要重新生成正式评述；不要绕过语言校验生成报告。若 `feature_comparison_result.final_res` 只有文献信息、没有逐特征 `features`，报告中的特征对比矩阵应显示“待确认 / 无对比结果”，不要把缺失数据误写成“未公开”。

导出 Word（仅用户额外要求时）：内容与 HTML 一致，文件名 `novelty_search_report_<TASK_ID>.docx`；若当前环境没有 Word 生成能力，先导出 HTML，并说明 Word 不可用原因。

## 禁止事项

- 允许调用本 skill 自带的 `scripts/merge_candidates.py` 完成步骤 5“筛选列表”中的融合；该脚本直接读 `workflow_state.json`，取值与融合逻辑都在脚本内部，禁止另写临时脚本抽取/重排候选或手工构造中间 JSON。
- 不要把内部准备过程输出给用户，包括样例读取确认、MCP 连通性检查、`list_tools` 结果、工具数量、参数 schema、状态文件写入说明。
- 不要把论文或网页资料送入专利特征对比。
- 不要把 object/array 参数作为字符串传给 MCP。
- 本地摘要、关键词、轮次思路、融合分和评述不能伪称 MCP 原始字段；原始响应与报告字段分存。
- 仅使用当前可用且已配置的工具；没有网页检索能力时如实标明未执行，不编造网页检索结果。
- 不要把为用户展示而截断的 `Top30`、`patents[:30]`、`results[:30]`、表格行或摘要内容写入 `workflow_state.json`；状态只允许保存完整结构化结果。
- 不要从 Agent 对话中已经被截断的 MCP raw response 中提取字段落盘；拿不到完整结构化响应时必须停止并说明。
- 不要在 `feature_comparison_result.final_res` 为空时生成“看似完整”的确定性报告。
