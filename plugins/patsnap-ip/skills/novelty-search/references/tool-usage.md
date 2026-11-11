# 工具使用要点

在步骤 2、4、6 首次使用转换脚本时读取。本文件只记录调用衔接与本地映射，完整参数以实际工具 Schema 为准；分析工具还须遵守[公开调用契约](analysis-tools.md)。

## 原件、适配数据与本地分析

每次保存完整请求、响应和来源后，再转换报告字段。脚本仅用 Python 3 标准库，无额外依赖，不连接任何服务。脚本从 `structuredContent`、唯一 JSON 文本或已解析的业务对象读取；未知结构、失败响应或缺少必要字段直接报错，不猜测。

`raw_results` 保存完整工具原件；`feature_extract_result`、`search_results`、`feature_comparison_result` 为本地适配层。摘要、关键词、布尔轮次思路和新创性评述均为有来源的本地分析，不是工具输出。用 `workflow_state.py set` 写入状态，不能覆盖原件。

路径占位符需替换为实际绝对路径；多行技术文本优先先保存 UTF-8 文件后用 `--text-file`，不要将未经转义的用户内容拼入 shell 命令。

```bash
python3 <SKILL_DIR>/scripts/workflow_state.py init <STATE_PATH>/workflow_state.json --task-id <TASK_ID> --text-file <TECH_TEXT_FILE> --language CN
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json raw_results.feature_extract <RAW_RESPONSE_JSON>
python3 <SKILL_DIR>/scripts/adapt_mcp.py feature --response <RAW_RESPONSE_JSON> --out <FEATURES_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json feature_extract_result <FEATURES_JSON>
```

原始响应为 `partial` 时，转换脚本只处理已返回的可用对象；必须同时保存 `errors`、逐项失败和覆盖限制到原始状态与 `failed_searches`。转换成功不能抹去部分执行状态。下载 URL 只用于取回该次完整证据，不能作为下游请求的结果集引用。

## 检索与三轮布尔合并

`search_patent` 返回 `data.docs/total_hits/returned_count`；实际命中总量可能为空，不能用列表长度替代。分页上限遵守当前 Schema，记录实际覆盖。默认语义 50 条、每轮布尔 50 条和论文 30 条是轻量样本范围，不宣称穷尽检索。公开件默认 `collapse_family=false`，各路保持一致；需要同族折叠时明确口径，不能把当前样本说成全部同族。

```bash
python3 <SKILL_DIR>/scripts/adapt_mcp.py search --response <SEARCH_RAW_JSON> --out <PATENTS_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json search_results.semantic <PATENTS_JSON>
```

三轮依次构式、检索。`build_patent_boolean_query` 的真实 `data.boolean_query` 原样传给独占布尔策略；`reference_query` 只供展示。每轮本地请求记录格式：

```json
{
  "round_no": 1,
  "query": {
    "query_no": "BQ1",
    "query": "实际返回的 reference_query",
    "boolean_query": "实际返回的完整 boolean_query",
    "reason": "本地基于上一轮命中与样本形成的调整理由",
    "source": "local_analysis"
  }
}
```

```bash
python3 <SKILL_DIR>/scripts/adapt_mcp.py boolean --response <ROUND_SEARCH_RAW_JSON> --state <STATE_PATH>/workflow_state.json --request <ROUND_REQUEST_JSON> --out <ALL_ROUNDS_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json search_results.boolean <ALL_ROUNDS_JSON>
```

每轮成功转换后先落盘，再开始下一轮。跨轮列表按真实 ID 去重，用 `sum(1/(60+rank))` 的本地倒数排名融合排序，平分按 ID；保留各轮完整 `patents`，累积列表保存在当前轮 `merged_patents`。轮次失败时保存本轮 `status="failed"`、空 `patents`、错误及前一轮的 `merged_patents`，`hit_count=null`、返回数 0；通过状态脚本写入完整轮次数组，禁止伪造一次成功响应交给转换器。

步骤 5 使用语义与布尔结果的加权融合，默认选择前 50 件作为候选；不覆盖语义及布尔原始列表。服务无相关性分数时沿用排名计算，`final_score`、`boolean_fusion_score` 均为本地排序量，不作技术相似度或专利可授权概率。

## 特征公开性对比

先把实际选择的完整专利对象数组保存为 `comparison_patents`；默认前五件，用户选择优先。请求为 `claim_chart(input={purpose:"novelty",text:<原方案>,patents:<真实 UUID/公开号数组>})`，可附同一方案的已授权附件。不可提交论文、关键词清单、拼入控制指令的方案或未声明的接口字段。

```bash
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json comparison_patents <SELECTED_PATENTS_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json raw_results.claim_chart <COMPARISON_RAW_JSON>
python3 <SKILL_DIR>/scripts/adapt_mcp.py comparison --response <COMPARISON_RAW_JSON> --state <STATE_PATH>/workflow_state.json --out <COMPARISON_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json feature_comparison_result <COMPARISON_JSON>
```

对比工具自行提取 `proposal_features`。转换器按技术特征完整文本（仅归一空白）核验一致性，通过对比结果的 `proposal_feature_ids` 对齐；不能靠数组顺序或模型估算对齐。特征重写、拆分／合并、重复而无法唯一匹配时保留原件，报告标待确认并人工复核。不同特征 ID 但文本唯一一致时可确定性对齐。

`disclosed → public`、`partially_disclosed → partial`、`not_disclosed → not_public`、`unknown → unknown`。同特征多行结论冲突、缺少可核实的阳性引文、文献缺失或逐篇错误均标未知；错误文献仍保留列。原始 `patent_evidence`、`comparisons` 和理由保留，不把 `general` 重要性转换成“公知”。摘要检索片段不能替代专利说明书公开依据。

## 报告

报告包含摘要、评述、建议、证据地图、矩阵、检索概览、文献和免责声明。部分公开、未知单列；空比较或全部未知时导出脚本拒绝生成完整新创性报告。仅显示实际执行查询及真实返回链接。网页支路保留“未执行”原因；用户补充的材料不得伪装成检索命中。

HTML 内联样式和 Logo，可离线阅读；原文证据可展开查看。脚本使用本目录的中文模板，不自动翻译整份报告；指定其他语言时本地翻译模板与生成文案后复核，原文标题、引文和来源不改写。
