# 工具使用要点

首次调用及相关步骤前读取。主流程保留调用示意；完整参数、枚举、默认值和输出类型以运行时工具定义为准。方案整理、样本指标、用户选择、证据解释和报告文件是本地工作，不伪装成工具回执。

## 回执与接力

- 保存完整请求（不含凭据）及回执。工具异常、`isError=true` 或业务层明确失败，不解释成空集合。
- 有 `structuredContent` 时读取其中业务载荷；否则仅在存在唯一可解析 JSON 的文本结果时解析。未知包装、冲突结果停止依赖步骤，不递归猜字段或预设固定的 `result` 包装。
- 核对实际字段及类型，不把缺失变零、null 变空数组或数值字符串强制当计数。保存工具对象原样，展示摘要与本地字段另存。
- 开放对象输出不保证文档中提及的每个字段必有。所需字段缺失时说明缺口；结构合格仍须检查范围、身份及业务完整性。

## 同步分析与可追溯特征

先读[三工具公开调用契约](../../../references/analysis-tools.md)。本流程统一使用 purpose="fto"，方案正文放 text，附件放 attachments；筛选与 CC 的既有候选名单放 patents。方案版本和名单身份逐步冻结，不传结果 ID、特征数组或旧材料对象接力；下游会在服务内部提取特征，同一有效方案可命中共享缓存，但不能据此假定采用了前一步全部特征，仍须核对回执。

feature_extract 的业务数据在 data.items[].data，包含 subject/features/warnings；每个 feature 保存 feature_id/text/importance/evidence。文本核对 evidence 的 source、quote 和实际定位；图像 description 是模型解释，不是逐字原文。完整下载可含更细证据，按实际字段读取，不补造偏移。特征表、检索术语和本地审阅记录另存。

result_id 只用于证据标识和完整 JSON 下载，不是查询入口或下游输入。核对 status、逐项错误、全部判断和对象覆盖；截断、缺项或状态不明停止依赖步骤。服务明确超时停止时不假定后台续跑；客户端超时也不能断言服务已停止。保存已有结果，明确重做范围，避免整批重复。

附件只用已授权可读取的 HTTP(S) URL；本地路径不是附件 URL。正文与附件至少一项非空且表达同一方案，冻结附件顺序与版本。读取或图像解释失败保留缺口，不当作不存在。

关键词扩展在本地完成；build_patent_boolean_query 不提供独立同义词表或查全率。工具生成语言由部署环境决定，报告按用户交付语种转换并保留原始回执，不传 language 参数，不把生成语言当检索国家或语种范围。

## 搜索、查询检查和候选信息

专利主题检索的关键词保留完整技术概念及必要限定，不拆成可独立召回的宽泛部件词；语义与关键词是独立召回路径，不能假定 semantic_query 会约束关键词命中。未明确检索语言时，按当前工具要求准备等义中、英、日表达；已有明确语言范围从其要求，披露未覆盖语种。普通主题按运行时策略选择语义／关键词，需严格概念交集时使用可核验的布尔分组。

- 可执行布尔式：`search_patent(search_strategy=["boolean"], boolean_query=Q, collapse_family=False, limit=1, offset=0)` 可用于执行检查和取得可用总量。Boolean 必须独占，不混入 semantic、keyword、filters、domain 或 domain_filters；实际范围全部放在已核对的完整查询中。
- 语义／关键词与结构化条件路线按当前 schema 调用：semantic 对应 semantic_query，keyword 对应 keywords，filter 对应非空 filters／domain_filters；未选择的策略不传对应参数。固定范围必须等价表达；专业领域先核对 `describe_search_capability`，不用未声明的领域或专业字段。仅结构化条件查询也须选用接口实际支持的检索策略。
- `data.total_hits` 是可用时的命中总量，`data.returned_count` 是返回数，`data.docs` 是本次实际可见集合；任何一项不等于 Screening 已处理数。按实际分页边界取数，截断或部分失败不能标全量。
- `data.docs[].id` 是文献内部 ID；`pn` 可能为数组，核对对应公开件后使用。不同国家、公开／授权版本不能仅按同族折叠。以公开件计数时显式不折叠同族。
- 搜索片段不是权项或说明书全文；返回主 IPC 不能证明没有其他分类。完整身份、标题、申请人、文本等用 `fetch_patent` 核对。候选目录元数据单独保存，缺失对象保留未知，不删行。
- `get_standard_assignee_name` 用于申请人消歧；`get_corptree_hierarchy` 提供所选公司、直接母公司及根公司。`company_id` 与申请人 `ans_id` 不互换，当前信息不能证明取得全部子公司。明确要求集团检索且标准主体已核实时，可按当前 Boolean 字段指南使用 TREE@ 范围；这不等于公司树工具已返回完整子公司名单。

`build_patent_boolean_query` 适合从完整意图生成查询。其 `data.boolean_query` 可能是不透明句柄，只原样交给 `search_patent` 的 Boolean 路线；可读的 `reference_query` 用于审阅，不自动当可执行式。不能在句柄上追加条件，也不能将句柄交给 bulk_filter 当作材料。需要 Screening 时先搜索取得并核对实际文献，将真实 UUID／公开号交 patents；必须保留窗口边界。新增范围需重新构式或选用支持该条件的独立检索路线，不能把并集混称同时满足所有过滤条件。

本地范围核对与搜索执行检查分别存档。搜索成功不返回独立的语法认证、自动修复或固定范围保护结论；不能生成这些虚构回执。局部改式后重新核对每个 OR 分支、实际语言与范围。

## 文本与程序证据

`fetch_patent(patent_id=PID, format="json")` 默认取得 response.bibliography、response.claims、response.description 等内容。仅有 PN 时先通过 search_patent 解析实际内部 ID 并核对公开件身份，不假定 patent_id 参数接受 PN。`include` 按工具定义请求可选关系／媒体。检查实际文本、身份、语种、公开／授权及修订版本；技术摘要不能当完整权项或说明书。所需版本未取得时明确待核，不用相关同族静默替代。

需要译文时依据原文在本地逐项翻译并标来源，保留逐字原文和完整依附。`fetch_patent_lifecycle` 用于可见法律／程序事件；事件不等于完整审查案卷，空事件不证明无修改。修改前后全文或程序材料未取得时保留报告栏目并列缺口，不由事件名称推导具体修改。

## Screening 与选择脚本

默认先用 search_patent 取得采用范围的真实候选，核对公开件身份，再用 bulk_filter(input={"purpose":"fto","text":P,"patents":PNs})。FTO 固定按全部权项保守筛选，不接收自定义 instruction 或 scope；本地筛选条件和解释必须另存，不能冒充后端已采用。只处理已交名单，缺材料、模型失败和 unknown 不当低相关或有据排除。

也可选择 search={query,jurisdictions,legal_statuses}，与 patents 恰好二选一。query 是已核对的实际检索式，不是不透明构式句柄；先核对法域、数量上限、实际命中及处理范围。超限先明确可执行范围或分批计划，不擅自截断。不能传 input.filters 或 top_k；日期、申请人、IPC 等条件在检索式或已核验名单落实，未知元数据保留。无论入口都进入同一 Step 6.5 选择门，不由推荐集合自动授权 CC。

读取完整回执的全部候选判断、证据和逐项错误；推荐名单不等于完整结果，不等于低风险。按[筛选与最终名单](screening-selection.md)生成本地规范化记录，原回执不改写。脚本读取的本地格式不作为工具输出 Schema。

`scripts/select_cc.py` 仅用 Python 标准库，生成目录、冻结真实用户选择并按每批 10 件编排，全文模式检查来源／分析文件散列。10 是本地核验大小，不是工具硬上限。脚本不认证真人、结论或全部服务端结果已读取，执行者仍须核对分析完成与对象覆盖。

## CC 与报告接力

claim_chart 使用 purpose="fto"：patents 是冻结名单当前批，text／attachments 是客户真实方案。当前服务仅比较独立权利要求；bulk_filter 的全部权项筛选不能证明从属权项已完成 CC。需要从属权项或局部权项审阅时，取得原文后单列本地复核，未完成部分明确待核，不通过旧参数或把专利原文塞进方案绕过入口。

返回 data={purpose,proposal_features,patents}。proposal_features 含 subject/features/warnings；patents 每项包含 patent_id、pn、comparisons 或明确 error。比较行按实际返回的 proposal_feature_ids、patent_feature、patent_evidence、comparison_result、reason 关联；FTO 另检查 claim_no、parent_claims、parent_mode、match_type。按身份关联，不能用数组顺序硬配；完整下载的细粒度证据与本地补充分别保存。

按冻结名单串行分批，核对全部对象、独权限定和双方证据。工具判断包括 identical/possibly_equivalent/questionable/different/unknown，不直接转换法律风险等级。全文解释、逐项翻译和四列表属于本地复核；工具不接收 instruction、features 或 result_id 写回意见。缺失或失败不转为不同、低风险或零值。

报告按[统一模板](../assets/report-template.md)本地生成，保留六部分结构，引用查询、全部入选对象的工具结果与本地复核记录。明确独权 CC、从权本地复核及未分析范围，文件生成、阅读核对和业务完成分别记状态，只交付实际存在的文件。
