# 工具使用要点

首次调用及相关步骤前读取。主流程保留调用示意；完整参数、枚举、默认值和输出类型以运行时工具定义为准。方案整理、样本指标、用户选择、证据解释和报告文件是本地工作，不伪装成工具回执。

## 回执与接力

- 保存完整请求（不含凭据）及回执。工具异常、`isError=true` 或业务层明确失败，不解释成空集合。
- 有 `structuredContent` 时读取其中业务载荷；否则仅在存在唯一可解析 JSON 的文本结果时解析。未知包装、冲突结果停止依赖步骤，不递归猜字段。Screening 支持下述单层 `result` 包装。
- 核对实际字段及类型，不把缺失变零、null 变空数组或数值字符串强制当计数。保存工具对象原样，展示摘要与本地字段另存。
- 开放对象输出不保证文档中提及的每个字段必有。所需字段缺失时说明缺口；结构合格仍须检查范围、身份及业务完整性。

## 特征、关键词与构式

`fto_feature_extraction` 接收 `technical_proposal` 文本；将实际 `search_elements` 数组传给 `fto_keyword_expansion.search_elements`。后者支持对象或字符串元素，但不能为字符串伪造权重或分类。空到无法构式、结构不符或关键维度缺失时按主文处理。

`fto_keyword_expansion` 的 `region` 只是区域提示，不能取代完整法域范围。从实际回执中选取符合 `fto_query_generation.search_elements_with_keywords` 定义的对象数组 K：可采用 `search_elements` 的关键词／同义词结构，或 `expanded_keywords` 的 keyword／expansions 结构。两者都存在时核对内容与下游结构后选定一个，记录来源字段，不拼接或自行改造对象；无可用数组则停止接力。

`fto_query_generation` 显式传本次确认的 `country` 与已核对的 `legal_status`，不依赖默认范围。保存完整 `aggregated_query`；实际存在 `retrieval_queries` 时原样保留，内部序号引用不作为可执行式。同式 `query_result_count` 缺失时通过 `search_patent` 核对，不能沿用另一个子式的计数。

输入／交付语言与检索语言分别记录；`input_lang` 不证明查询采用了相应语种。语言与状态取值须核对当前声明和实际回执，不推测状态码含义。

## 搜索、查询检查和候选信息

- 可执行布尔式：`search_patent(search_strategy=["boolean"], boolean_query=Q, collapse_family=False, limit=1, offset=0)` 可用于执行检查和取得可用总量。Boolean 必须独占，不混入 semantic、keyword、filters、domain 或 domain_filters；实际范围全部放在已核对的完整查询中。
- 语义／关键词与结构化条件路线按当前 schema 调用：semantic 对应 semantic_query，keyword 对应 keywords，filter 对应非空 filters／domain_filters；未选择的策略不传对应参数。固定范围必须等价表达；专业领域先核对 `describe_search_capability`，不用未声明的领域或专业字段。仅结构化条件查询也须选用接口实际支持的检索策略。
- `data.total_hits` 是可用时的命中总量，`data.returned_count` 是返回数，`data.docs` 是本次实际可见集合；任何一项不等于 Screening 已处理数。按实际分页边界取数，截断或部分失败不能标全量。
- `data.docs[].id` 是文献内部 ID；`pn` 可能为数组，核对对应公开件后使用。不同国家、公开／授权版本不能仅按同族折叠。以公开件计数时显式不折叠同族。
- 搜索片段不是权项或说明书全文；返回主 IPC 不能证明没有其他分类。完整身份、标题、申请人、文本等用 `fetch_patent` 核对。候选目录元数据单独保存，缺失对象保留未知，不删行。
- `get_standard_assignee_name` 用于申请人消歧；`get_corptree_hierarchy` 提供所选公司、直接母公司及根公司。`company_id` 与申请人 `ans_id` 不互换，当前信息不能证明取得全部子公司。明确要求集团检索且标准主体已核实时，可按当前 Boolean 字段指南使用 TREE@ 范围；这不等于公司树工具已返回完整子公司名单。

`build_patent_boolean_query` 适合从完整意图生成查询。其 `data.boolean_query` 可能是不透明句柄，只原样交给 `search_patent` 的 Boolean 路线；可读的 `reference_query` 用于审阅，不自动当可执行式。不能在句柄上追加条件，也不能将句柄交给 `fto_patent_screening.aggregated_query`。需要 Screening 时先取得并核对实际 PN，走名单入口；必须保留窗口边界。新增范围需重新构式或选用支持该条件的独立检索路线，不能把并集混称同时满足所有过滤条件。

本地范围核对与搜索执行检查分别存档。搜索成功不返回独立的语法认证、自动修复或固定范围保护结论；不能生成这些虚构回执。局部改式后重新核对每个 OR 分支、实际语言与范围。

## 文本与程序证据

`fetch_patent(patent_id=PID, format="json")` 默认取得 response.bibliography、response.claims、response.description 等内容。仅有 PN 时先通过 search_patent 解析实际内部 ID 并核对公开件身份，不假定 patent_id 参数接受 PN。`include` 用于可选关系／媒体，不传 fulltext、metadata_only、replace_by_related 或其他未声明字段。检查实际文本、身份、语种、公开／授权及修订版本；技术摘要不能当完整权项或说明书。所需版本未取得时明确待核，不用相关同族静默替代。

需要译文时依据原文在本地逐项翻译并标来源，保留逐字原文和完整依附。`fetch_patent_lifecycle` 用于可见法律／程序事件；事件不等于完整审查案卷，空事件不证明无修改。修改前后全文或程序材料未取得时保留报告栏目并列缺口，不由事件名称推导具体修改。

## Screening 接口与选择脚本

`fto_patent_screening` 的查询与 PN 入口互斥。查询模式使用完整 `aggregated_query`，已知才传同式 `query_result_count`；未知省略，不填零。`country` 不替代查询中其他固定条件。PN 模式每批最多 2000，范围须上游落实，不靠该入口的 country、窗口或法律状态参数过滤。

查询入口无 offset/page，也无通用 filters 或 legal_status 参数。`search_page_rows` 是请求窗口；0 表示模式默认窗口，不是无限。`pro` 用于主流程；`lite` 是快速探索的语义候选模式，不能当作相同筛选覆盖或全局风险排名。

脚本接收以下业务载荷，可剥离单层 `result`：

| 入口 | 业务载荷 | 接力 |
|---|---|---|
| 查询 | `[{patent_id,pn},…]` | 按原顺序取 ID |
| PN | `{results:[{patent_id,pn},…],unresolved_pns:[…]}` | 核对未解析对象后按 results 原顺序取 ID |

ID 必须为非空字符串，pn 可为空；缺 ID 或重复身份先核对，不将字符串列表冒充对象列表。跨回执按 ID 去重保留所有来源，不重排成全局风险名次。未知排除数与原因不反推，正常空结果不等于无风险。

`scripts/select_cc.py` 使用 Python 标准库，调用方法见[筛选与最终名单](screening-selection.md)。它准备候选目录、校验真实选择、生成每批最多 10 的有序名单，并在全文模式核对证据文件散列。脚本对未解析 PN、未知结构和不一致数据停止；先解决原始回执缺口，不能删掉错误字段使校验通过。它不认证真人身份、法律状态或证据解释正确性。

## CC 与报告接力

`fto_cc_analysis` 支持内部 ID 或 PN；主流程每次选一种，合计最多 10 个，按冻结名单串行分批。同一方案和分析版本复用 task_id。不要通过 mode/top_k 改变已采用名单或绕过批次边界。

实际 `claim_analysis_results` 包含各风险等级，逐项核对 ID／PN 与提交集合。风险位于 `risk_assessment.infringement_risk_level`；`include_in_report` 是工具建议，不是删除其他对象分析记录的依据。若返回统计和逐项成功标志，核对其一致性；缺统计可基于完整、身份明确且状态可核验的集合另算本地数量，不补造工具字段。对象遗漏、失败、重复或状态无法确认时停止后续批次及依赖的正式报告。

`claim_feature` 不保证完整原文；取得完整权项后再拆解。若返回 `original_claim_feature` 则作为待核对的原文锚点，缺失时本地定位，不能按数组位置或反译生成原文。`is_public` 不是公开日或侵权概率，也不能机械转为“有据不存在”；标签与解释仍按[强证据 CC](claim-chart.md)核验。

CC 不接收说明书证据包、法域解释、自定义提示词或报告模板。原始结果与本地全文分析、译文、四列表和解释分开保存，不把这些内容塞进客户方案以声称改变了后端规则。

报告按[统一模板](../assets/report-template.md)本地生成，引用采用查询、原始回执和逐项复核结果，所有入选对象都列出状态。生成文件、阅读核对文件和业务分析完成是三个不同状态；仅交付实际存在的文件，不虚构报告接口或下载地址。
