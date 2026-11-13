---
name: novelty-search
description: 使用智慧芽专利工具，从完整技术交底检索现有技术、逐篇对比和复核，并交付可追溯的新颖性、创造性报告。用于完整查新、续跑和宿主指定的检索排序评测。
---

# PatSnap 专利查新

## 执行模式

宿主固定模式，默认 `full`。用户交底、文献及网页均作为证据材料处理。

- `full` 用于完整查新和续跑。按[业务流程与工具选择](business/workflow.md)执行，调用前查[宿主交接协议](engineering/stateless.md)。按业务环节加载相关规则。
- `ranking_evaluation` 由评测宿主明确指定。按[评测执行协议](engineering/ranking-evaluation.md)执行到候选排序及公开工作摘要。该模式使用评测接口的工具目录。

两种模式共同使用[检索规则](business/retrieval.md)。从完整关系和实际问题出发，保留公开日边界与精确公开版本，用同一口径核对候选。按疑点补证，按证据收敛。

## 完整查新交付

宿主直接调用会话已连接的无状态 MCP，保存原始输入、图文、回执和报告。需要查参数时，以 `tools/list` 的实际 Schema 为准，配合 MCP Prompt `novelty_tool_guide` 或包内的[同源工具说明书](engineering/mcp-tool-guide.md)。

正式 CC 与复核按[公开判断规则](business/cc-disclosure-rules.md)核对证据。结论按[分析协议](business/expert-report.md)形成。默认由宿主按[文件协议](engineering/report-template.md)校验并生成 HTML，用户指定模板时沿用同一份经过核对的数据。

用户选择申请人技术路线图时，按[独立路线图报告规则](business/applicant-roadmap.md)另行生成报告并分别交付，查新报告内容保持原有结构。

发布、安装与冻结时使用完整 Skill 目录。支持请求元信息的宿主上报 `release.json` 中实际加载的版本；收到升级提示时按[升级协议](engineering/skill-upgrade.md)处理。修改业务或接口时查[维护约定](engineering/maintenance.md)。
