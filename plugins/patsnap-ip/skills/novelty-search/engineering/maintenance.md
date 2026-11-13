# 业务与工程维护

专家在[业务流程](../business/workflow.md)维护各环节的判断和工具选择，在[共享检索规则](../business/retrieval.md)维护检索、阅读和排序方法。工程维护接口、回执、材料交接及发布。两部分随 `novelty-search` 一起分发。

## 联动位置

| 改动 | 对应位置 |
| --- | --- |
| 业务流程、何时调用工具 | `business/workflow.md`；检索规则改 `business/retrieval.md`。完整查新和排序评测共享检索规则。 |
| 无状态工具参数、回执或批次能力 | `backend/stateless/server.py`、`atomic_models.py`、`atomic_service.py`；同步实际 Schema、[工具说明书](mcp-tool-guide.md)和受影响的调用方。 |
| 公开事实、必要隐含、常规判断或复核 | [公开判断规则](../business/cc-disclosure-rules.md)、`backend/prompts/native/disclosure-rules.txt`、`backend/stateless/atomic_service.py`；公开语义发生变化时同步案例和适用的规则版本。 |
| 结论条件、证据关联及报告字段 | [分析协议](../business/expert-report.md)、[报告文件协议](report-template.md)、`scripts/report_parts.py` 和 `scripts/render_report_html.py`；核对受影响的结论门槛。 |
| 排序评测接口 | [评测协议](ranking-evaluation.md)、`backend/evaluation/runtime.py`；保持独立的工具目录及输出边界。 |

MCP Prompt `novelty_tool_guide` 与 Skill 包内的 `engineering/mcp-tool-guide.md` 同源。修改工具说明更新这一个文件。模型执行 CC 与复核用上表的服务端提示词，技术规则变化需要同步验证。

发布前检查包内引用、真实工具 Schema、Prompt 读取以及各模式的冻结加载。发布用 `release.json` 标识完整包版本。旧任务继续读取自己的冻结包及回执。
