# 三工具公开调用契约

供 FTO 与立项查新在首次相关调用前读取。运行时 Schema 是调用事实源；本规范只描述当前公开入口。若客户端仍显示旧兼容分支，也统一使用以下 purpose 输入；新结构缺失或实际拒绝时记录环境、定义与回执，停止受影响步骤，不回退旧参数或改用其他身份绕过。服务端是否部署、Hub 定义是否更新、业务及下载是否通过分别验证。

## 输入与用途

三个工具顶层只有 input，purpose 必填：novelty=查新、fto=FTO。text 与 attachments 至少一项非空，表达同一真实方案；附件使用已授权可读取的 HTTP(S) URL，保留顺序、来源与版本。

- feature_extract 接收 purpose/text/attachments，提取方案特征，不提供公开的专利权项拆解模式。
- bulk_filter 额外接受 search 或 patents，恰好二选一。search 是实际 query 及可选 jurisdictions/legal_statuses；patents 是真实 UUID／公开号，或仅含 patent_id／publication_number 之一的对象。
- claim_chart 额外必填 patents，由服务内部读取专利及提取特征，不要求提前调用 feature_extract。流程需要特征表时仍按业务步骤提取，并核对下游实际采用内容。

禁止提交 documents/reference/mode/scope/language/instruction/extraction_instruction/features/filters/top_k、result_id 或 collection；新旧字段混传也会被新服务拒绝。自定义筛选条件、法域解释和补充意见在检索或本地复核落实，不把控制指令或候选原文塞进方案事实。

novelty：筛选按全文技术相关性，对比在专利说明书查找方案特征的公开依据。fto：筛选检查全部权项是否可能覆盖实际方案，CC 仅比较独立权利要求。全部对象、全部筛选权项与全部 CC 权项是不同范围。从权／局部权项、论文和项目材料保留本地有来源的分析与未完成缺口，不能宣称工具已完成不支持的范围。

## 输出与证据

一次同步返回。检查 status=completed/partial/failed、errors、逐对象覆盖及未知，成功回执不证明业务完整。业务数据读取 structuredContent，或唯一可解析的 JSON 文本；未知包装停止依赖步骤。

- feature_extract：data.items[].data={subject,features,warnings}，特征为 feature_id/text/importance/evidence；importance 为 core/general/support。引文 quote 是原文，图像 description 是模型解释。
- claim_chart：data={purpose,proposal_features,patents}；proposal_features 只返回一次，各专利保留 comparisons 或明确 error。比较行按 proposal_feature_ids/patent_feature/patent_evidence/comparison_result/reason 关联，FTO 还核对权项号与引用关系。
- bulk_filter：读取全部候选判断、证据、推荐和逐项失败。未知不计为排除，推荐不是全部处理结果，更不是 CC 授权或法律风险结论。

result_id 只标识证据和完整下载，不能传给下游。保留完整原件；必要时读取真实 download_url 的完整 JSON，download_error 单独说明发布缺口。细粒度来源、定位与本地补证分存，不改写工具原件。分析成功不代表文件可下载。

prod_us 的生成内容为英文，其他环境简体中文；字段、枚举和原文引文保留。按用户要求在本地转换交付语种并标明译文来源，不传 language。缓存只由服务配置，命中不证明范围或证据已核验。
