# PatSnap 无状态 MCP 工具说明书

通过 MCP Prompt `novelty_tool_guide` 可读取本说明。具体参数和约束以 `tools/list` 为准。这里说明如何准备参数、读取回执和把材料交给下一步。

## 公共约定

- 各工具均按当前请求执行。工作区、任务进度、回执、附件与报告由宿主管理。调用完成后读取实际回执，保留原始入参及完整结果。
- 检索参数以 `tools/list` 的实际 Schema 为准。`search_patent` 用 `limit`、`offset` 分页；公开日范围放入 `filters.date_from`、`filters.date_to`，用户未指定时不自行补日期。
- `search_patent` 的 `search_strategy` 与 `semantic_query`、`keywords`、`filters`、`boolean_query` 严格绑定；`boolean` 独占，不能与其他策略组合。
- `partial` 表示已有结果但存在缺口。保留候选或有效判断，查看错误和覆盖范围。检索回执的 `preview_verified` 表示预览核实情况；摘要、日期或全文缺失需要在用作结论前核对。

## 工具、材料与回执

| 工具 | 关键输入 | 回执及接续 |
| --- | --- | --- |
| `search_patent` | `search_strategy`；按所选策略提供 `semantic_query`、`keywords`、`filters` 或独占的 `boolean_query`，可加 `limit`、`offset` | 同一入口完成语义、关键词、结构化过滤或智慧芽布尔检索；保留策略、实际参数和分页信息。 |
| `build_patent_boolean_query` | 完整的自然语言布尔检索意图 | 仅构造查询，不执行检索。将返回的 `data.boolean_query` 原样传给 `search_patent` 的独占 `boolean` 策略。 |
| `fetch_patent` | 一件已知专利的 `patent_id`；仅在需要时用 `include` 指定 `relations` 或 `media` | 默认返回书目信息、权利要求、说明书和技术摘要；`relations` 用于引用、被引和同族关系，`media` 用于附图等媒体。 |
| `extract_patent_features` | `disclosure_text`、可用的 `disclosure_images` | `features` 和 `feature_evidence`。核对后将同一份 `features` 传给各篇 CC。 |
| `compare_patent_by_id` | 原交底、共同特征、单篇 ID／公开号或 `patents` | 比较结果、文献身份和本次使用的材料。可将材料交给复核。 |
| `compare_patent_by_id` | 原交底、共同特征、单篇 `patent_text`／`patent_images` 或 `patents` | 比较结果。正文与图片至少提供一种；已取文时可复用原材料。 |
| `review_patent_comparison` | 原交底、原特征、原文献材料和一条原 CC `comparison` | `upheld`、`overturned` 或 `material_insufficient`。宿主保存原判断及实际复核结果。 |

## 最常用的接续

1. **检索到取文。** 普通语义、关键词和过滤需求直接构造 `search_patent` 请求；只有明确的复杂布尔意图才先调用 `build_patent_boolean_query`。按精确公开版本选定候选后，逐件用 `fetch_patent` 取正文；仅在确实需要附图时包含 `media`。
2. **引证扩展。** 对强候选调用 `fetch_patent` 并包含 `relations`，保存引用／被引方向、源文献和目标标识。需要补元数据、日期限定或筛选时，再用 `search_patent` 按取得的公开号／申请号过滤；不能把引证数量阈值当成某篇文献的引证列表。
3. **批量比较到单条复核。** CC 入口按其实际 Schema 提交候选；交底与特征共用。复核直接取目标篇的 `comparisons` 一项和实际材料。
4. **读比较结果。** `judgment` 记录文献事实；`disclosure_type` 区分明确、必要隐含及二者结合。材料不足时判断为 null。可选 `routine` 是局部常规改造理由，用于创造性分析；独立复核核验文献事实。`arrangement` 回答「被认定公开的内容是否来自该文献的同一技术方案」：`single_embodiment`、`linked_combination`（`link_quotes` 须为原文连续引句）、`incompatible_pieces`（须拼接互斥实施例，`locators` 至少两处），或在没有任何已公开特征时用 `not_applicable`；缺失特征由 `judgment` 表达，不得据此写 `incompatible_pieces`；无法判断时为 `null`，早期回执没有该字段。报告由宿主生成。
