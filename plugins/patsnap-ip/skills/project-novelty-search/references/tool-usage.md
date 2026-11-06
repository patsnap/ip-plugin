# 工具使用要点

本参考只保留影响业务执行的工具衔接、关键参数规则和字段含义。调用时读取环境暴露的工具定义；完整参数、类型、默认值、分页限制和返回结构以运行时定义为准。

## 检索与证据衔接

- 专利检索用`search_patent`；需要从自然语言构建查询时才用`build_patent_boolean_query`。已有可执行式直接搜索，不经构建工具改写。构建结果的`data.reference_query`供阅读，`data.boolean_query`原样交给搜索，不解码或重建引用。
- 布尔检索使用`search_strategy=["boolean"]`与`boolean_query`，不混入其他策略、过滤或专业领域条件。其他检索策略按工具定义绑定参数；论文不套用专利布尔检索参数。使用专业领域字段前，先通过`describe_search_capability`核对该领域能力。
- `search_patent`返回的`data.docs[].id`可传给`fetch_patent`获取原文；同族、引证或原图需要时才请求`relations`或`media`。检索中的`text`只是摘要或片段；核验依据是实际权项与说明书，技术总结不等于原文，媒体链接不等于已读取内容。
- 论文使用`search_literature`，将`data.docs[].id`作为`fetch_literature`的`paper_id`；详情中的著录与摘要不代表论文全文。
- 法律记录使用`fetch_patent_lifecycle`。简单状态或正常空集合不能证明特定时点的法律状态或从未发生法律事件；按实际记录核验，缺失保持待核实。
- 主体有歧义时用`get_standard_assignee_name`，需要公司关系时再用`get_corptree_hierarchy`。分别核对公司与申请人的匹配状态，`resolved`表示首项已识别且可有备选，`ambiguous`不能默认选首项；`company_id`用于公司关系，专利申请人筛选使用已确认的`ans_id`/直接关联`ans_ids`，两者不可互换。关系结果不是完整集团树，不能自动扩大主体范围，`patent_signal`也不是检索总量。

## 查新分析工具接力

### 方案特征与材料范围

Step 1 提取技术特征后，Step 2／3／4 的筛选和公开性比对复用同一采用方案版本。以下变量是编排示意：P 为真实方案原文，L 为工具输出语言（zh-CN 或 en），D 为已取得的候选材料列表，F 为实际提取且与原文核对的特征数组，CRITERIA 为本次明确筛选条件。不要把变量名当字面输入。

```python
feature_extract(action="submit", input={"documents": [{"type": "text", "text": P}], "mode": "technical", "scope": "full_text", "language": L})
bulk_filter(action="submit", input={"documents": D, "reference": {"type": "text", "text": P}, "features": F, "instruction": CRITERIA, "scope": "full_text", "language": L})
claim_chart(action="submit", input={"documents": D_selected, "reference": {"type": "text", "text": P}, "features": F, "mode": "disclosure", "scope": "full_text", "language": L})
```

按顺序取得并核对实际结果后再调用下游，不在前一步仍运行时假定已有 F 或 D_selected。D 的条目使用实际 patent／literature ID；用户提供的完整材料用 text 并记录来源。F 保留真实 feature_id、text、source_id、source_quote、source_location；已返回的关系、条件和引用不得丢弃。实际输出为开放对象，先核对结果内容再选字段，不假定固定返回路径，不补造原文偏移。提取的特征概述不能取代引用原文。

需要结果引用时，使用真实 result_id／job_id 及用途对应的 collection；features 只引用已核验的方案特征，documents／retained_documents 只引用已核对身份及范围的材料。若推荐集合遗漏未知对象，改用显式核对后的名单；不盲目传递 retained_documents。

### 筛选、公开性与权项覆盖

- bulk_filter 不检索；先完成实际候选取数。筛选指令明确技术相关性、保留／排除依据和未知处理，保留部分特征相关或关键关系待核文献，不能用“必须全部特征一致”过滤掉最接近现有技术。数量多时按预算与可达范围安排批次，不自动无限扩检。
- 不设 top_k 截断本次筛选推荐；即使已有结果设置了 top_k，也必须读取全部判断，完整记录未知与失败。报告3–5件是展示重点，不是只判断前3–5件，也不能把被引次数当查新相关性。法律失效不构成技术公开证据的排除理由；时间／地域等过滤必须有本次需求与证据依据。
- disclosure 判断对比文献是否公开方案特征。每篇分别记录特征对应、双方引文、区别及未知，再形成有条件的本地查新意见；不同文献联合启示需另作分析，不拼成单篇公开。明确比较时点与公开日期；日期未核对不作时间资格结论。
- claim_coverage 用于第5章 FTO 初筛，documents 是被评估专利，reference 是客户实施方案。默认独权；需完整权项范围时显式 all_claims。不要向此模式传方案特征 F；确需传 features 时，用 feature_extract 的 claim 模式从对应专利权项提取并保留依附关系，或省略该可选参数让工具按实际专利材料分析。
- 相同、可能等同、存疑、不同是工具比对判断，不直接换成相似度百分比、新颖性结论或法律风险等级。报告按实际证据形成并标注本地意见；未读取全文、缺少原句或对象版本不明时标待核。全文请求成功不证明全文实际可得，摘要分析不能证明全文未披露。

FTO 初筛示例（P_impl 为实际采用方案，D_patents 为已核对身份与适用权项的专利材料）：

```python
claim_chart(action="submit", input={"documents": D_patents, "reference": {"type": "text", "text": P_impl}, "mode": "claim_coverage", "scope": "all_claims", "language": L})
```

### 任务结果与恢复

三项工具提交用 action="submit"、业务参数放 input。同步结果后续 get 使用实际 result_id；异步提交 execution="async"，get／cancel 使用实际 job_id。分别记录工具、完整请求、结果身份、方案／文献版本和来源标记；本地案件号不能替代服务端身份。

检查实际状态、全部结果页或下载结果及输入对象覆盖。cursor 只使用当前结果真实返回值，不混入搜索 offset；没有明确读完、状态未知、对象遗漏或失败时停止依赖该结果的结论，可继续独立统计和其他有据章节。按工具建议与本次时间／调用预算等待，预算到达保留待完成状态，不无限轮询或重新提交同一任务。

冻结请求记录 idempotency_key；同请求重试复用，新材料／新参数使用新键。有 result_id／job_id 时优先 get 恢复，提交超时但状态未知不盲目重提。取消只用于明确取消或不再需要的任务。原始工具回执和本地特征表、筛选处置、报告判断分开保存，不把模型失败当不相关或低风险。

## 查询范围与数量口径

- `data.total_hits`是查询命中总量，`data.returned_count`是本页返回数量；报告的`matched_total`是本地映射字段。跨查询或分页的命中数不能相加；合并明细须按真实文献身份去重。受分页限制未取回全量时披露样本覆盖。
- 公开件口径显式使用`collapse_family=false`；启用折叠会同时改变明细和命中总量，不能直接称为申请号去重或简单同族口径。申请号去重只对实际具有申请号的记录计算，同族依据`fetch_patent`的`relations.simple_family`实际成员核对，并披露覆盖限制。
- IPC、日期、辖区和公司范围按业务流程确认，不把候选条件当作用户已给条件。字段参考用于构式，不证明工具已接受该语法；执行时保留查询及结果或错误。
- 文献链接只使用真实返回值并绑定文献身份；无链接时显示文献号及“未取得链接”，未实际读取时不声称已验证在线内容。

## 全量统计与图表

- 全量计数、趋势、排名和分布使用`field_analysis`；同一数据集的一次分析合并提交所需维度，维度及数量限制查运行时定义。
- 查询来源的`source.query`使用已确认的自然语言范围或可执行式，不传构建工具的不透明引用。用返回的`source_resolution.query`核对统计范围；缺少有效空间与目录ID时不猜测Workspace来源。
- 总量读取`source_resolution.matched_count`，分布读取`response.results[].display_rows`或实际桶，并检查警告、错误及截断。桶数或桶之和不是去重专利总量。
- 多分类、多申请人可能重叠，不直接拼成互斥占比图。技术主题不等于技术功效或自定义分支；不支持对应维度时保留分析栏目并说明限制，或对已取得记录人工分类并明确样本口径。近20年趋势核对实际年份与查询时限，缺失年份不自动补零。

## 能力与证据缺失处理

- 上述专利工具不提供市场规模、政策/标准原文或金额估值。公司、产业及标准调研可结合用户材料和可用的网页能力；记录来源、版本与时点。没有证据时明确未取得。
- 定性技术/法律/市场价值评估可基于已有证据开展；不能伪造美元估值、五维得分、TRL证据或现行标准条文。行业公知仅用于一般原理，不证明特定公司的现状或某文献存在。
- HTML优先使用本地资源以便离线分享。原图不可取得时，按已读文本生成注明“分析示意，非原始专利附图”的SVG；来源链接不等于已核实图像内容。
- 工具可用不代表需要扩大任务；风险、规避与创新评估应依据具体文本和技术要素，不以额外分析工具替代证据对照或用户确认。
- 工具不可用时继续已有材料分析，保留缺口及受影响阶段；不把样本统计、框架报告或待核实材料包装成已完成全量检索。
