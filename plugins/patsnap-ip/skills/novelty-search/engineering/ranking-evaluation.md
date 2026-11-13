# 检索排序评测执行协议

宿主固定 `execution_profile=ranking_evaluation`。检索、读文、收敛、排序和公开工作摘要全部使用 business/retrieval.md，本文件只定义输入、工具、记录及输出边界。

## 输入和工具

宿主一次提供完整业务输入；deadline_at、prior_art_cutoff_at、filters、collapse、benchmark 由本次请求固定，不因测评而自行改变。缺必要参数由接口明确拒绝；无法确定的技术关系或证据局限在结果摘要中说明，不编造用户补充。

仅使用宿主提供的 patent_search、patent_semantic_search、patent_references、patent_details、patent_read_publications 与已启用的原生网页能力。服务已建立本任务记录，无需创建工作区或调用额外记录工具。网页发现的精确公开号先通过 patent_read_publications 解析到真实 patent_id 并核实。

## 过程和结束位置

按共享规则公开查证目标、发现、依据来源及下一步。宿主自动保存公开摘要、实际参数、返回、耗时和失败；不为补齐记录虚构步骤，不披露隐藏思维链。此模式不调用正式 CC、独立复核、报告工具或额外代理，不提交完整特征矩阵。

完成本轮检索排序即交付，不因未做 CC 延长检索，不将完整模式的 CC 入选篇数当作最终候选数上限；结果数量依据共享规则决定。

## 输出

遵守宿主 outputSchema：results 按最终优先级排序，每项提供本轮工具实际返回的 patent_id 和简短 reason，说明决定性覆盖、差异及原文位置；final_summary 说明发现、范围和未完成原因。日期未核实的候选不进入最终列表。

不添加 CC 分数、逐特征对比、正式新颖性／创造性结论或客户报告。API 的 final_results、full_result 和 execution_trace 由宿主投影，不另造一套字段。
