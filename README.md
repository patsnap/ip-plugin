# PatSnap Plugins

## 目录结构

```text
s-search-agent-plugins/
├── .codebuddy-plugin/
│   └── marketplace.json              # 市场清单：声明市场名称和插件来源
├── plugins/
│   └── patsnap-ip/
│       ├── .codebuddy-plugin/
│       │   └── plugin.json           # 插件清单：声明版本、MCP 和 Skill 路径
│       ├── .mcp.json                 # MCP 服务连接配置
│       └── skills/
│           ├── competitor-patent-report/  # 竞对技术与专利 HTML 报告
│           ├── patent-report-review/      # 既有专利报告审核
│           ├── project-novelty-search/             # 立项查新，Markdown + HTML
│           ├── patent-rd-layout-allinone/  # 研发布局，十阶段与13章报告
│           ├── patent-mining/       # 专利挖掘，九类场景与四块十步
│           ├── fto-search/          # FTO检索、筛选、权项比对与报告
│           └── build_pilot_evaluation/ # 会话调用评估与固定模板 Word 报告
├── .gitignore
├── SKILL_MAINTENANCE.md              # Skill 编写、工具适配与维护规则
└── README.md
```

市场名称为 `patsnap-plugins`，包含 `patsnap-ip` 插件。

面向研发与知识产权团队，集成智慧芽专利检索、科技文献与分析工具，提供立项查新、竞对专利分析、研发专利布局、专利挖掘、FTO检索与分析、报告审核和插件内 MCP 调用评估工作流。

当前随包提供的 Skill 见下文。

## MCP 说明

`plugins/patsnap-ip/.mcp.json` 定义 `patsnap-ip` 服务，使用远程 HTTP 连接：

```text
https://stage-ai-fabric.zhihuiya.com/logic-mcp/patsnap-ip?APP_ID=Patsnap
```

客户端所在网络需要能够访问该服务。Skills围绕专利检索、文献、全文、法律记录和聚合分析工具定义工作流程；工具参数以实际暴露的schema为准。

## Skill 说明

MCP 提供工具能力，Skill 定义调用流程，两者由 `plugin.json` 关联并随插件一起分发。

### competitor-patent-report：竞对技术与专利报告

文件：[SKILL.md](plugins/patsnap-ip/skills/competitor-patent-report/SKILL.md)

围绕单一公司的优势技术，检索代表专利、核对简单同族、撰写技术解读并输出单文件 HTML。公司调研结合主体解析、用户材料和可用网页来源；未取得估值时，报告保留“评估价值”列并填 `—`。工具调用和缺失处理规则见上述Skill的对应步骤。

### patent-report-review：专利报告审核

文件：[SKILL.md](plugins/patsnap-ip/skills/patent-report-review/SKILL.md)

审核已有报告的检索策略、入选文献、事实与原文推导，输出质量概览、主要问题和修订建议；不从零执行完整检索，不审核筛选过程。按审核争点调用检索与全文工具，无需单独填写Skill连接配置。

### project-novelty-search：项目立项查新

文件：[SKILL.md](plugins/patsnap-ip/skills/project-novelty-search/SKILL.md)

包含信息确认、专利检索、非专利材料分析、项目查重、Markdown报告和HTML转换六步流程，以及九章报告结构。产业、市场和标准资料结合用户材料和可用网页来源，缺失内容标为待核实。内置本地HTML转换脚本，需要Python与`Markdown>=3.5`；依赖不可用时按技能说明保留MD并本地生成HTML。

### patent-rd-layout-allinone：研发专利布局

文件：[SKILL.md](plugins/patsnap-ip/skills/patent-rd-layout-allinone/SKILL.md)

包含P1—P10十阶段、13章HTML报告、四套内置方法论、创新点挖掘、规避设计、布局矩阵与集群设计。全量统计通过`field_analysis`取得；记录分页覆盖与统计口径，缺失能力须说明证据和覆盖限制。图表使用已有本地库或原生SVG，离线交付时内联资源。

### patent-mining：专利挖掘

文件：[SKILL.md](plugins/patsnap-ip/skills/patent-mining/SKILL.md)

支持九类场景、快速/深度模式、CP-0确认快照、四块十步、条件触发的风险与规避分析，以及路线图和Markdown/HTML交付。专利链接采用工具真实返回值，不自行拼接详情地址。

### fto-search：FTO 检索与分析

文件：[SKILL.md](plugins/patsnap-ip/skills/fto-search/SKILL.md)

支持新方案、已有查询、候选名单和既有报告接入，保留范围确认、字段初筛、Screening、全部／部分CC选择、可选全文分析与六部分报告。特征提取使用`feature_extract`，候选材料筛选使用`bulk_filter`，权项覆盖比对使用`claim_chart`；先搜索取回候选，读取完整分析结果后接力。关键词整理、固定样本诊断和报告在本地完成，构式使用字段指南或`build_patent_boolean_query`。候选选择脚本仅需Python标准库，完整接口定义以运行时为准。

### build_pilot_evaluation：会话调用评估

文件：[SKILL.md](plugins/patsnap-ip/skills/build_pilot_evaluation/SKILL.md)

引导客户端 Agent 根据本次会话记录，仅纳入本插件配置的 MCP 服务及其工具，按固定八章模板交付 Word 简报：以状态分布、调用次数和已知耗时图展示概况，配合短结论与紧凑表格，附录保留完整工具统计和调用明细。区分请求数与业务任务数、正常轮询与无效重复、执行成功与业务完成；评估自身调用不混入业务统计，缺失记录不补造。其他 MCP、客户端内置工具及本地工具均不评估，归属无法确认时披露覆盖限制。无需新增 MCP 工具或日志采集服务。

随包提供[模板预览](plugins/patsnap-ip/skills/build_pilot_evaluation/assets/report-template.docx)和生成脚本，脚本需要 Python、`python-docx`、Pillow 及本地中文字体；图表与工具统计由同一份逐次调用数据生成。依赖不足时可使用客户端可用的 Word／图表能力，保持同一模板和口径。名称按产品要求保留下划线。

### 文件职责

- 插件根目录的`plugin.json`声明`./skills/`及`.mcp.json`，负责技能发现与服务连接。
- 每个`SKILL.md`说明业务场景、输入、流程、工具选择和交付要求。简短的工具规则直接放入对应步骤；较详细的规则按需放在`references/tool-usage.md`，不要求每个Skill提供独立工具参考文件。完整接口定义以运行时工具声明为准。
- `references/`保存业务方法和输出规范，`assets/`保存模板，`scripts/`保存本地转换程序。
- Skill中的`agents/openai.yaml`提供可选展示信息，`evals/`保存业务审核用例，不参与正常报告生成。
- 立项报告转换脚本需要本地Python及`Markdown>=3.5`；依赖不可用时按技能中的文件生成方式处理。

## 安装方式

### WorkBuddy 国内版：本地安装

1. 将仓库克隆或下载到本机。
2. 打开「专家·技能·连接器 → 技能 → 插件」。部分版本直接显示「插件」入口。
3. 点击市场列表旁的「＋ / 添加市场」。
4. 填写仓库根目录的绝对路径，例如 `/Users/xxx/wk/s-search-agent-plugins`。
5. 选择 `patsnap-plugins` 市场，安装并启用 `patsnap-ip`。

### WorkBuddy 国内版：Git 安装

1. 打开「专家·技能·连接器 → 技能 → 插件」，点击「＋ / 添加市场」。
2. 填写仓库地址：

   ```text
   git@git.patsnap.com:search-engine/search-service/s-search-agent-plugins.git
   ```

3. 添加成功后，选择 `patsnap-plugins` 市场，安装并启用 `patsnap-ip`。

### WorkBuddy AI 国际版：本地安装

1. 将仓库克隆或下载到本机。
2. 打开 `Experts · Skills · Connectors → Skills → Plugins`。
3. 点击市场列表旁的 `+ / Add Marketplace`。
4. 填写仓库根目录的绝对路径，例如 `/Users/xxx/wk/s-search-agent-plugins`。
5. 选择 `patsnap-plugins` 市场，安装并启用 `patsnap-ip`。

### WorkBuddy AI 国际版：Git 安装

1. 打开 `Experts · Skills · Connectors → Skills → Plugins`，点击 `+ / Add Marketplace`。
2. 填写仓库地址：

   ```text
   git@git.patsnap.com:search-engine/search-service/s-search-agent-plugins.git
   ```

3. 添加成功后，选择 `patsnap-plugins` 市场，安装并启用 `patsnap-ip`。

本地安装填写的是包含 `.codebuddy-plugin/marketplace.json` 的仓库根目录。Git 安装前需将插件文件推送到远端，并确保本机能够访问该私有仓库、已配置对应的 SSH 访问权限。

## 验证

本地安装与 Git 安装使用相同的验证步骤。

### 安装与能力加载

1. 在插件市场确认 `patsnap-plugins` 下的 `patsnap-ip` 已安装并启用，版本与仓库中的 `plugin.json` 一致。
2. 新建对话，确认上述七个 Skill 均可被发现，并确认本插件提供的 MCP 工具已加载。
3. 如果此前已单独配置过同一 MCP，检查实际调用的工具来源，避免把原有连接的成功误认为插件中的 MCP 已加载。

### MCP 与 Skill 联动

分别验证七个流程：

> 使用 patsnap-ip 插件中的 competitor-patent-report 技能，为一家指定公司生成技术与专利报告。先按技能要求确认技术方向，再完成检索和报告。

> 使用 patsnap-ip 插件中的 patent-report-review 技能，审核我提供的专利报告，重点核对检索式与引用专利原文。

> 使用 project-novelty-search，为我提供的研发课题生成立项查新报告及HTML；缺失的市场或标准材料请明确标注。

> 使用 patent-rd-layout-allinone，对指定技术主题和企业进行研发专利布局分析，保留十阶段流程和13章报告。

> 使用 patent-mining，按快速模式挖掘我提供的技术方案，先输出CP-0确认卡，确认后推进四块十步。

> 使用 fto-search，对我提供的技术方案进行FTO检索与分析，落实实际国家与检索语言，筛选后确认CC范围和全文策略，再分批比对并生成报告。

> 使用 build_pilot_evaluation，仅评估本次会话截至此请求之前本插件 MCP 工具的调用次数、耗时、过程与结果，按固定模板生成 Word 报告；未知费用不要估造。

检查技能是否加载、工具调用与参数是否正确、证据是否可追溯。竞对报告应披露分页、同族与估值限制；审核流程应按争点取证。补充网页材料须记录来源、时点和实际读取范围。

会话评估核对统计与调用明细一致、评估截止点清晰、固定八章完整，打开 Word 检查中文和跨页表格。该 Skill 本身不要求执行新的业务 MCP 调用。

### 常见问题

- **市场添加失败**：确认本地路径指向仓库根目录，或确认 Git 地址可访问、SSH 权限已配置且文件已推送。
- **Skill 未加载**：检查插件启用状态及 `plugin.json` 中的 `skills` 路径；刷新市场、更新插件后重新打开对话，仍未加载时重启客户端。
- **MCP 未连接或调用失败**：检查 `.mcp.json` 中的服务地址、客户端网络及服务要求的鉴权信息，根据实际错误排查。

## 维护

Skill 的目录组织、工具适配、文件清理和检查要求见 [Skill 维护说明](SKILL_MAINTENANCE.md)。

- **修改 MCP**：编辑 `plugins/patsnap-ip/.mcp.json`，更新服务地址或连接参数。
- **修改 Skill**：编辑 `plugins/patsnap-ip/skills/<skill-name>/SKILL.md` 及其引用资源，更新工具使用流程和结果要求。
- **新增插件**：在 `plugins/` 下创建独立插件目录，并在 `.codebuddy-plugin/marketplace.json` 的 `plugins` 列表中登记。
- **发布更新**：更新对应 `plugin.json` 的版本号，将修改推送到仓库，再在客户端刷新市场并更新插件。
- **凭据管理**：真实 API Key、访问令牌和个人客户端配置不提交到仓库。

## 参考

- [WorkBuddy 国内版插件格式与组件配置](https://www.workbuddy.cn/docs/cli/plugins-reference)
- [WorkBuddy 国内版插件市场清单与分发](https://www.workbuddy.cn/docs/cli/plugin-marketplaces)
- [WorkBuddy 国内版插件说明](https://www.workbuddy.cn/docs/workbuddy/Plugins)
- [WorkBuddy AI 国际版快速入门](https://www.workbuddy.ai/docs/workbuddy/Quickstart)
