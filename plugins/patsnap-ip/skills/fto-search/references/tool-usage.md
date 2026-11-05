# 工具使用要点

首次调用及相关步骤前读取。主流程保留调用示意；完整参数、枚举、默认值和输出类型以运行时工具定义为准。方案整理、样本指标、用户选择、证据解释和报告文件是本地工作，不伪装成工具回执。

## 回执与接力

- 保存完整请求（不含凭据）及回执。工具异常、`isError=true` 或业务层明确失败，不解释成空集合。
- 有 `structuredContent` 时读取其中业务载荷；否则仅在存在唯一可解析 JSON 的文本结果时解析。未知包装、冲突结果停止依赖步骤，不递归猜字段。Screening 支持下述单层 `result` 包装。
- 核对实际字段及类型，不把缺失变零、null 变空数组或数值字符串强制当计数。保存工具对象原样，展示摘要与本地字段另存。
- 开放对象输出不保证文档中提及的每个字段必有。所需字段缺失时说明缺口；结构合格仍须检查范围、身份及业务完整性。

## 分析任务与可追溯特征

feature_extract、bulk_filter、claim_chart 的业务参数位于 input。提交用 action="submit"；默认同步，也可 execution="async"。同步响应仍须核对实际完成状态。get／cancel 使用实际 job_id，不用本地案件编号替代。只在用户取消或任务不再需要时取消，未知超时不自动取消已提交工作。

任务返回开放对象，运行时 schema 不保证固定的状态、结果数组或下载字段路径。先读真实回执，确认状态和分页／文件入口后按实际字段读取；用返回 cursor 与同一任务身份取后续页，读取到明确结束或核对完整下载结果，不靠首屏数量宣称全部完成。遇到未知状态、缺少结果或重复游标停止依赖步骤并保留缺口，不能无限轮询。后台任务等待时按实际状态／建议间隔 get，遵守本次时间与调用预算；预算到达时保留 job_id 与待完成状态，不重提任务。

提交前为本地冻结请求保存 idempotency_key；同一请求的重试复用，新批次或参数变化用新键。已返回 job_id 的任务优先 get 恢复。不同任务的分页与结果不得混接，取消成功不解释为业务已完成。

documents 接收 patent／literature 的实际身份或 type="text" 的完整材料；reference 是一个材料对象。使用已有结果引用时，只引用真实 job_id／result_id，collection 与用途匹配：材料用 documents 或已核对范围的 retained_documents，特征用 features。引用只可来自身份、版本、完成状态和覆盖范围均已核对的任务；推荐集合不自动获得全部／部分 CC 授权。无可验证引用则使用显式材料列表，不拼造 ID。

feature_extract 的 search 模式用于检索要素，technical 用于技术拆解，claim 保留权项限定及引用关系。输出稳定特征 ID、原文引用与定位；具体容器按实际回执读取。传入 bulk_filter／claim_chart.features 的显式特征必须保留真实 feature_id、text、source_id、source_quote、source_location 及已返回的权项依附，不补造引用或偏移。引用与原文对不上时标待核，不把位置相邻当同一特征。

claim_coverage 所用特征应来自 documents 中被比对专利的权项；disclosure 所用特征来自 reference 的技术方案。不要将客户检索要素误作被评估权项。需要限定分析范围时优先使用实际原文、明确 scope 和 instruction；提交提示不证明后端已满足全部要求，仍核对回执。

关键词扩展在本地完成，保留特征与术语来源；build_patent_boolean_query 只负责从完整检索意图生成查询，不返回独立同义词表或查全率。language 使用 zh-CN／en，控制分析输出，不改变检索法域或语种覆盖。

## 搜索、查询检查和候选信息

- 可执行布尔式：`search_patent(search_strategy=["boolean"], boolean_query=Q, collapse_family=False, limit=1, offset=0)` 可用于执行检查和取得可用总量。Boolean 必须独占，不混入 semantic、keyword、filters、domain 或 domain_filters；实际范围全部放在已核对的完整查询中。
- 语义／关键词与结构化条件路线按当前 schema 调用：semantic 对应 semantic_query，keyword 对应 keywords，filter 对应非空 filters／domain_filters；未选择的策略不传对应参数。固定范围必须等价表达；专业领域先核对 `describe_search_capability`，不用未声明的领域或专业字段。仅结构化条件查询也须选用接口实际支持的检索策略。
- `data.total_hits` 是可用时的命中总量，`data.returned_count` 是返回数，`data.docs` 是本次实际可见集合；任何一项不等于 Screening 已处理数。按实际分页边界取数，截断或部分失败不能标全量。
- `data.docs[].id` 是文献内部 ID；`pn` 可能为数组，核对对应公开件后使用。不同国家、公开／授权版本不能仅按同族折叠。以公开件计数时显式不折叠同族。
- 搜索片段不是权项或说明书全文；返回主 IPC 不能证明没有其他分类。完整身份、标题、申请人、文本等用 `fetch_patent` 核对。候选目录元数据单独保存，缺失对象保留未知，不删行。
- `get_standard_assignee_name` 用于申请人消歧；`get_corptree_hierarchy` 提供所选公司、直接母公司及根公司。`company_id` 与申请人 `ans_id` 不互换，当前信息不能证明取得全部子公司。明确要求集团检索且标准主体已核实时，可按当前 Boolean 字段指南使用 TREE@ 范围；这不等于公司树工具已返回完整子公司名单。

`build_patent_boolean_query` 适合从完整意图生成查询。其 `data.boolean_query` 可能是不透明句柄，只原样交给 `search_patent` 的 Boolean 路线；可读的 `reference_query` 用于审阅，不自动当可执行式。不能在句柄上追加条件，也不能将句柄交给 bulk_filter 当作材料。需要 Screening 时先搜索取得并核对实际文献，交 documents；必须保留窗口边界。新增范围需重新构式或选用支持该条件的独立检索路线，不能把并集混称同时满足所有过滤条件。

本地范围核对与搜索执行检查分别存档。搜索成功不返回独立的语法认证、自动修复或固定范围保护结论；不能生成这些虚构回执。局部改式后重新核对每个 OR 分支、实际语言与范围。

## 文本与程序证据

`fetch_patent(patent_id=PID, format="json")` 默认取得 response.bibliography、response.claims、response.description 等内容。仅有 PN 时先通过 search_patent 解析实际内部 ID 并核对公开件身份，不假定 patent_id 参数接受 PN。`include` 用于可选关系／媒体，不传 fulltext、metadata_only、replace_by_related 或其他未声明字段。检查实际文本、身份、语种、公开／授权及修订版本；技术摘要不能当完整权项或说明书。所需版本未取得时明确待核，不用相关同族静默替代。

需要译文时依据原文在本地逐项翻译并标来源，保留逐字原文和完整依附。`fetch_patent_lifecycle` 用于可见法律／程序事件；事件不等于完整审查案卷，空事件不证明无修改。修改前后全文或程序材料未取得时保留报告栏目并列缺口，不由事件名称推导具体修改。

## Screening 与选择脚本

bulk_filter 不执行搜索。先用 search_patent 取得已采用范围的真实材料，再传 documents、明确 instruction，并用 reference 传客户方案。本流程 scope="all_claims"；abstract 仅用于明确的快速探索。材料缺失或模型失败不得判为低相关或有据排除。

input.filters 可限定受理局、法律状态和公开日期；使用当前定义的字段与日期格式，不照搬 search_patent.filters。申请人、IPC及其他范围在搜索或已核验的本地名单中落实。缺失元数据不能因过滤而悄悄丢失；记录过滤条件、排除证据、未知项与未处理项。

top_k 只限制推荐集合，全部判断仍需读取；本流程不设置推荐限额。推荐不是完整结果，也不是风险结论。结果集合引用 retained_documents 仅在已读全、范围已核对且符合本节点用途时使用，不能代替 Step 6.5 用户决定。

返回对象开放，不能假设是固定的 `{patent_id,pn}` 数组或指定结果包装。将完整真实结果与提交集合核对后，按[筛选与最终名单](screening-selection.md)生成明确标注为本地的规范化记录；原回执不改写。选择脚本读取该记录并校验全部身份、来源文件及证据定位，未知对象保留、失败对象阻止冻结。

`scripts/select_cc.py` 仅用 Python 标准库，生成目录、冻结真实用户选择并按每批 10 件编排，全文模式检查来源／分析文件散列。10 是本地核验大小，不是工具硬上限。脚本不认证真人、结论或全部服务端结果已读取，执行者仍须核对任务完成与分页覆盖。

## CC 与报告接力

claim_chart 使用 input.mode="claim_coverage"：documents 为本批专利，reference 为实际客户技术方案；默认分析独权，完整路径显式 scope="all_claims"。不要用 disclosure 判断权项覆盖：disclosure 检查 documents 是否公开 reference 的特征，用于技术公开对比，方向和结论不同。

按冻结名单串行分批，逐项核对任务完成、输入文献、权项及特征、双方证据和结果覆盖。自定义 instruction 用于说明范围、证据和解释要求，不代表工具完成法律判断；本地全文分析和四列表不冒充原始工具结果。材料对象可提供真实文本，但专利原文须作为专利材料，不能拼进 reference 冒充产品事实。

工具区分相同、可能等同、存疑、不同，不提供完整法律风险结论；不预设法律风险等级、报告纳入标志、分数或特定结果数组。完整原文、引用关系及本地审阅仍按[强证据 CC](claim-chart.md)核验。缺失或失败不转为不同、低风险或零值。若报告需要风险归纳，基于证据形成有条件的本地意见并与工具判断分列。

报告按[统一模板](../assets/report-template.md)本地生成，引用实际查询、全部入选对象的工具结果与逐项复核记录。文件生成、文件阅读核对和业务完成分别记状态；只交付实际存在的文件。
