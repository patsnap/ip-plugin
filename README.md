# Patsnap Plugins

面向研发与知识产权团队的插件市场，提供专利检索、分析与报告工作流。

## 目录结构

```text
s-search-agent-plugins/
├── .codebuddy-plugin/marketplace.json # WorkBuddy / CodeBuddy 市场
├── .claude-plugin/marketplace.json    # Claude Code 市场
├── .agents/plugins/marketplace.json   # Codex 市场
├── plugins/
│   └── patsnap-ip/
│       ├── plugin.json              # 标准插件清单，供 ZIP 上传及兼容客户端读取
│       ├── mcp.json                 # 标准 MCP 配置
│       ├── .codebuddy-plugin/plugin.json # WorkBuddy / CodeBuddy 插件清单
│       ├── .claude-plugin/plugin.json    # Claude Code 插件清单
│       ├── .codex-plugin/plugin.json     # Codex 插件清单
│       ├── .mcp.json                 # 兼容客户端的 MCP 配置
│       └── skills/
│           ├── competitor-analysis/                    # 竞对技术与专利 HTML 报告
│           ├── patent-search-report-reviewer/          # 既有专利报告审核
│           ├── novelty-search/                    # 技术方案查新、证据核查与 HTML
│           ├── patent-portfolio-analysis/              # 研发布局，十阶段与13章报告
│           ├── innovation-mining/                      # 专利挖掘，九类场景与四块十步
│           ├── fto-search/                             # FTO检索、筛选、权项比对与报告
│           └── eou-investigation/                     # EoU 侵权线索调查与证据矩阵
├── .gitignore
├── SKILL_MAINTENANCE.md              # Skill 编写、工具适配与维护规则
└── README.md
```

市场名称为 `patsnap-plugins`，包含 `patsnap-ip` 插件。

## MCP 说明

`plugins/patsnap-ip/mcp.json` 与兼容配置 `.mcp.json` 定义同一个 `patsnap-ip` 服务，分别使用 `streamable-http` 和 `http` 传输标识，连接地址保持一致：

```text
https://ai-fabric.zhihuiya.com/logic-mcp/patsnap-ip?APP_ID=Patsnap
```

客户端所在网络需要能够访问该服务。Skills围绕专利检索、文献、全文、法律记录和聚合分析工具定义工作流程；工具参数以实际暴露的schema为准。

## Skill 说明

MCP 提供工具能力，Skill 定义调用流程，两者由 `plugin.json` 关联并随插件一起分发。

当前插件版本 **0.9.1**，中文版发布标签为 `v0.9.1-cn`。
中文版使用 `main`，英文版使用 `release-en`。

### competitor-analysis：竞对技术与专利报告

文件：[SKILL.md](plugins/patsnap-ip/skills/competitor-analysis/SKILL.md)

围绕单一公司的优势技术，检索代表专利、核对简单同族、撰写技术解读并输出单文件 HTML。公司调研结合主体解析、用户材料和可用网页来源；未取得估值时，报告保留“评估价值”列并填 `—`。工具调用和缺失处理规则见上述Skill的对应步骤。

### patent-search-report-reviewer：专利报告审核

文件：[SKILL.md](plugins/patsnap-ip/skills/patent-search-report-reviewer/SKILL.md)

审核已有报告的检索策略、入选文献、事实与原文推导，输出质量概览、主要问题和修订建议。复合任务中仅审核实际已形成的报告；不从零执行完整检索，不审核筛选过程。按审核争点调用检索与全文工具，无需单独填写Skill连接配置。

### novelty-search：技术方案查新

文件：[SKILL.md](plugins/patsnap-ip/skills/novelty-search/SKILL.md)

根据完整交底理解方案、提取特征、检索筛选、逐项比较、核查决定性事实并生成 HTML，支持已有任务续跑。使用 `extract_technical_features`、`search_patent`、`fetch_patent`、`compare_technical_disclosure_to_solution`；引证通过 `search_patent` 的 `B_CITES`／`F_CITES` 布尔式检索。不固定检索轮数或 Top5，不弹出固定范围表。保留现有单文件 HTML、完整矩阵、原文附图和 Agent 核查记录；渲染依赖 Python 3、`markdown-it-py` 和 `Pillow`。

### patent-portfolio-analysis：研发专利布局

文件：[SKILL.md](plugins/patsnap-ip/skills/patent-portfolio-analysis/SKILL.md)

包含P1—P10十阶段、13章HTML报告、四套内置方法论、创新点挖掘、规避设计、布局矩阵与集群设计。全量统计通过`field_analysis`取得；记录分页覆盖与统计口径，缺失能力须说明证据和覆盖限制。图表使用已有本地库或原生SVG，离线交付时内联资源。

### innovation-mining：专利挖掘

文件：[SKILL.md](plugins/patsnap-ip/skills/innovation-mining/SKILL.md)

支持九类场景、快速/深度模式、CP-0确认快照、四块十步、条件触发的风险与规避分析，以及路线图和Markdown/HTML交付。专利链接采用工具真实返回值，不自行拼接详情地址。

### fto-search：FTO 检索与分析

文件：[SKILL.md](plugins/patsnap-ip/skills/fto-search/SKILL.md)

支持新方案、已有查询、候选名单、指定专利、既有 CC 和 FTO 报告接入。流程包含范围确认、`extract_technical_features` 特征提取、`keyword_expansion` 关键词扩展、Boolean 与语义独立召回、`fto_patent_screening` Screening、全部／部分 CC 选择、可选全文分析、`claim_chart` 比对与六部分报告；专利原文和生命周期证据分别由对应 Tool 核对。候选选择脚本仅需 Python 标准库。Skill 不复制 Tool 参数、返回结构或接口上限，完整调用协议以运行时 MCP 定义为准。

### eou-investigation：EoU 侵权线索调查

文件：[SKILL.md](plugins/patsnap-ip/skills/eou-investigation/SKILL.md)

以自家专利为起点，调查第三方具体产品的潜在侵权线索。通过 MCP 核验公司与申请人身份、检索专利、分析布局和阅读权利要求，按需核查法律状态、权属及相关文献。确认公司范围、专利组合和核心保护点后，使用宿主的网页搜索与读取能力查找产品官网、手册等型号级证据。确认保留线索后，生成可独立打开的 HTML 报告，逐项呈现证据依据、实际读取范围和待核条件。

### 文件职责

- 根目录 `plugin.json` 使用 Agent Plugins 1.0 格式，自动发现 `skills/` 和 `mcp.json`。三份客户端兼容清单分别声明 `./skills/` 及 `./.mcp.json`，共享相同的技能和服务配置；清单放在各自隐藏目录中。
- 每个`SKILL.md`说明业务场景、输入、流程、工具选择和交付要求。简短的工具规则直接放入对应步骤；较详细的规则按需放在`references/tool-usage.md`，不要求每个Skill提供独立工具参考文件。完整接口定义以运行时工具声明为准。
- `references/`保存业务方法和输出规范，`assets/`保存模板，`scripts/`保存本地转换程序。
- Skill直接使用`SKILL.md`中的`name`，不配置单独的展示名称；`agents/openai.yaml`仅按需保留调用策略，`evals/`保存业务审核用例，不参与正常报告生成。
- 技术方案查新的本地脚本仅负责报告与回执整理，HTML 渲染需要 `markdown-it-py` 和 `Pillow`；原始响应与本地分析字段分存。

### 交付格式

| Skill | 交付产物 |
|---|---|
| `competitor-analysis` | 可离线打开的单文件 HTML，使用正式模板，代表专利表保留估值和布局国家。 |
| `eou-investigation` | 可独立打开的 HTML，含产品型号与核心保护点的证据矩阵、逐格依据和待核条件。 |
| `fto-search` | 六部分 Markdown／HTML 审阅稿，按需提供 Word。权项比对主表四列。 |
| `novelty-search` | 查新结论与单文件 HTML，含实际检索、逐特征证据、Agent 核查、分别的新颖性/创造性评述及未决事项。 |
| `patent-portfolio-analysis` | 13 章 HTML，布局矩阵八列。行动计划仅在用户要求时提供。 |
| `innovation-mining` | 对话用 Markdown，完整报告用浅色 HTML，保留 CP-0 六字段与六个月路线图。 |
| `patent-search-report-reviewer` | 默认三段式 Markdown，指定其他文件格式时保持三段结构。 |

## 安装方式

[WorkBuddy](#workbuddy国内版) · [WorkBuddy AI](#workbuddy-ai国际版) · [Codex（ChatGPT 桌面端）](#codexchatgpt-桌面端) · [Claude Code（CC）](#claude-codecc)

- 中文版：`main`；英文版：`release-en`。两版采用相同的交付格式、章节、必填字段及模板结构。对话和交付默认分别使用中文和英文，用户明确指定语种时优先。检索语言、法域和证据原文独立保留。
- 市场：`patsnap-plugins`；插件：`patsnap-ip`。同一客户端选择一个语言版本安装。
- 本地安装使用已有仓库目录；示例中的 `/absolute/path/...` 替换为实际路径。GitLab 安装需要公司网络访问权限及 SSH 凭据。
- 命令在终端执行，示例适用于 macOS / Linux / Git Bash。ZIP 由本地打包并手动传输，不使用远程下载链接。

# WorkBuddy（国内版）

## 本地安装

### 界面：Marketplace → 插件

在已有仓库中选择中文或英文分支：

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git switch "$branch"
pwd
```

1. 打开 **专家·技能·连接器 → 技能 → 套件 → 添加市场**。
2. 在 **市场源** 填入 `pwd` 输出的仓库根目录，点击 **提交**。
3. 选择 `patsnap-plugins → patsnap-ip → 安装`，启用后新建任务。

## GitLab 安装

### 界面：Marketplace → 插件

1. 打开 **专家·技能·连接器 → 技能 → 套件 → 添加市场**。
2. 在 **市场源** 填入以下仓库地址，点击 **提交**。
3. 选择 `patsnap-plugins → patsnap-ip → 安装`，启用后新建任务。

```text
git@git.patsnap.com:search-engine/search-service/s-search-agent-plugins.git
```

该方式安装仓库默认分支；选择指定中文 / 英文版本时，在本地切换分支后添加目录。

# WorkBuddy AI（国际版）

## 本地安装

### 界面：Marketplace → 插件

在已有仓库中选择中文或英文分支：

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git switch "$branch"
pwd
```

1. 打开 **Experts · Skills · Connectors → Skills → Plugins → Add Marketplace**。
2. 在 **Marketplace Source** 填入 `pwd` 输出的仓库根目录，点击 **Submit**。
3. 选择 `patsnap-plugins → patsnap-ip → Install`，启用后新建任务。

## GitLab 安装

### 界面：Marketplace → 插件

1. 打开 **Experts · Skills · Connectors → Skills → Plugins → Add Marketplace**。
2. 在 **Marketplace Source** 填入以下仓库地址，点击 **Submit**。
3. 选择 `patsnap-plugins → patsnap-ip → Install`，启用后新建任务。

```text
git@git.patsnap.com:search-engine/search-service/s-search-agent-plugins.git
```

该方式安装仓库默认分支；选择指定中文 / 英文版本时，在本地切换分支后添加目录。

# Codex（ChatGPT 桌面端）

## 本地安装

### 界面：Marketplace → 插件

在已有仓库中选择中文或英文分支：

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git switch "$branch"
pwd
```

1. 打开桌面端 **Plugins / 插件 → Add / 添加 → Add a marketplace / 添加市场**。
2. 在 **Source / 来源** 中填写 `pwd` 输出的仓库根目录绝对路径。该目录须包含 `.agents/plugins/marketplace.json`。
3. 在 **Git ref / 分支** 中按语言选择对应分支：中文版为 `main`，英文版为 `release-en`，与上方切换的本地分支保持一致。
4. 点击 **Add marketplace / 添加市场**，等待市场加载完成。
5. 在市场列表选择 **Patsnap Plugins**，找到 **Patsnap IP**，点击 **＋ / Install** 安装。
6. 完成连接提示，确认插件已安装并启用，然后新建对话。

### CLI：Marketplace → 插件

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git switch "$branch"
codex plugin marketplace add "$(pwd)"
codex plugin add patsnap-ip@patsnap-plugins
```

安装完成后重启桌面端并新建对话。

## GitLab 安装

### 界面：Marketplace → 插件

本机需具备公司 GitLab 的访问权限和 SSH 凭据。

1. 打开 **Plugins / 插件 → Add / 添加 → Add a marketplace / 添加市场**。
2. 在 **Source / 来源** 中填写以下 GitLab 仓库地址。
3. 在 **Git ref** 中填写所需语言分支：`main` 为中文版，`release-en` 为英文版。
4. 点击 **Add marketplace / 添加市场**，等待市场加载完成。
5. 选择 **Patsnap Plugins → Patsnap IP → ＋ / Install**，完成连接提示后新建对话。

```text
git@git.patsnap.com:search-engine/search-service/s-search-agent-plugins.git
```

### CLI：Marketplace → 插件

```bash
branch=main # 中文版；英文版改为 release-en
codex plugin marketplace add 'git@git.patsnap.com:search-engine/search-service/s-search-agent-plugins.git' --ref "$branch"
codex plugin add patsnap-ip@patsnap-plugins
```

安装完成后重启桌面端并新建对话。

## ZIP 安装

### 界面：上传单插件 ZIP

在仓库根目录打包单插件。目标分支须已提交所需的插件清单和 MCP 配置；`git archive` 不包含暂存区或未提交修改。

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git archive --format=zip --output="../patsnap-ip-$branch.zip" "$branch:plugins/patsnap-ip"
```

本仓库同时保留两种受支持的格式：Agent Plugins 格式使用根目录 `plugin.json`、`mcp.json` 和 `skills/`；Codex 兼容格式使用 `.codex-plugin/plugin.json` 引用 `skills/` 和 `.mcp.json`。前者的根清单须声明 Agent Plugins 1.0 schema；兼容格式不要求额外的根清单。打包整个插件目录即可，无需包含仓库级 Marketplace 清单，也无需手动解压。

1. 打开桌面端 **Plugins / 插件 → Add / 添加 → Upload plugin archive / 上传插件压缩包**。
2. 选择生成的 `patsnap-ip-main.zip`（中文）或 `patsnap-ip-release-en.zip`（英文），点击 **Add plugin / 添加插件**。
3. 上传完成后，在插件详情中安装或确认已安装，按提示连接 MCP，然后新建对话。

工作空间需允许上传插件及包含自定义 MCP 的插件。

# Claude Code（CC）

## 本地安装

### CLI：直接加载插件（开发调试）

在已有仓库中切换语言分支，直接加载插件目录，无需添加 Marketplace：

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git switch "$branch"
claude --plugin-dir "$(pwd)/plugins/patsnap-ip"
```

插件仅在本次终端会话生效，不会持久安装到桌面端。

### CLI：安装插件（供后续本地会话使用）

此方式通过本地 Marketplace 安装，需要先登记市场，再安装插件：

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git switch "$branch"
claude plugin marketplace add "$(pwd)"
claude plugin install patsnap-ip@patsnap-plugins --scope user
```

安装后打开 **Claude 桌面应用 → Code**，在同一系统用户下新建本地项目会话，按提示连接 MCP。

## GitLab 安装

### 界面：从仓库安装插件

此方式先同步仓库中的 Marketplace，再选择插件安装。同步环境的出站网络策略必须允许访问 `git.patsnap.com`；仅本机能访问 GitLab 并不足够。使用仓库默认分支，默认分支为 `main` 时安装中文版。

1. 打开 **Claude 桌面应用 → Code**，点击输入框旁 **＋ → Add plugins**，进入 **Directory → Plugins**。
2. 点击 **Filter by** 右侧的 **＋（Add marketplace）**，选择 **Add from a repository**。
3. 展开 **URL / Select a repository**，在 **Search GitHub or paste a repository URL** 中粘贴以下 GitLab 仓库地址，并选中该地址：

   ```text
   https://git.patsnap.com/search-engine/search-service/s-search-agent-plugins.git
   ```

4. 点击 **Sync**，等待市场同步完成；此页面没有单独的分支选择字段。
5. 在插件目录中搜索 `patsnap-ip`，确认来源为 `patsnap-plugins`，点击 **＋ / Install**，按提示完成安装。
6. 完成 MCP 连接提示后，在 **Code** 页新建会话。

出现 `Network access to "git.patsnap.com" is blocked by egress settings.` 时，表示同步请求被出站网络策略拦截，市场尚未添加成功。需要由管理该同步环境的管理员核查域名访问策略；不要反复点击 Sync。可选择本机 CLI 安装，或在允许上传插件的账号中上传单插件 ZIP。

### CLI：从 GitLab 安装插件

由本机 Git 拉取仓库。本机需能访问 `git.patsnap.com`，并已配置具有仓库读取权限的 SSH 凭据。此方式需要先登记 Marketplace，再安装插件：

```bash
branch=main # 中文版；英文版改为 release-en
claude plugin marketplace add "git@git.patsnap.com:search-engine/search-service/s-search-agent-plugins.git#$branch"
claude plugin install patsnap-ip@patsnap-plugins --scope user
```

安装后打开 **Claude 桌面应用 → Code**，在同一系统用户下新建本地项目会话，按提示连接 MCP。

## ZIP 安装

### 界面：上传单插件 ZIP

在仓库根目录打包单插件，无需打包或添加 Marketplace。目标分支须已提交 `.claude-plugin/plugin.json`、Skills 和 MCP 配置；`git archive` 不包含未提交修改。

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git archive --format=zip --output="../patsnap-ip-$branch.zip" "$branch:plugins/patsnap-ip"
```

1. 打开 **Claude 桌面应用 → Customize → Plugins → Add → Upload plugin**；在 Cowork 布局中先选择 **Cowork**，再打开 **Customize**。
2. 选择 `patsnap-ip-main.zip`（中文）或 `patsnap-ip-release-en.zip`（英文），按提示完成上传并启用插件。
3. 在同一 Claude 账号下启动新的 Code 会话，确认插件已同步并可用，再按提示连接服务。

此入口将插件保存到 Claude 账号。同步到 Claude Code 需 v2.1.273 或更高版本、使用 Claude 账号登录，且组织允许插件同步；API Key 或云服务商登录不支持该账号同步方式。上传成功不等于已在 Code 中加载，需在目标会话确认。

### CLI：直接加载插件 ZIP（仅当前会话）

在仓库根目录打包单插件。目标分支须已提交 `.claude-plugin/plugin.json`、Skills 和 MCP 配置；`git archive` 不包含未提交修改。

```bash
cd /absolute/path/s-search-agent-plugins
branch=main # 中文版；英文版改为 release-en
git archive --format=zip --output="../patsnap-ip-$branch.zip" "$branch:plugins/patsnap-ip"
```

将 ZIP 手动传到安装机器，在终端直接加载，无需解压或添加 Marketplace：

```bash
branch=main # 中文版；英文版改为 release-en
claude --plugin-dir "/absolute/path/packages/patsnap-ip-$branch.zip"
```

插件仅在本次终端会话生效，不会持久安装到桌面端。

# 验证与维护

## 切换语言或安装来源

通过 Marketplace 安装的中文、英文及不同来源共用同一市场和插件标识。切换时先卸载已有插件、移除旧市场，再执行目标安装方式的完整步骤。Codex 及 Claude 通过界面上传的插件在各自插件管理界面中管理，无需移除本地 Marketplace。

| 客户端 | 卸载插件 | 移除市场 |
| --- | --- | --- |
| WorkBuddy / WorkBuddy AI | 在插件管理中卸载 `patsnap-ip` | 在市场管理中移除 `patsnap-plugins` |
| Codex（ChatGPT 桌面端） | `codex plugin remove patsnap-ip@patsnap-plugins` | `codex plugin marketplace remove patsnap-plugins` |
| Claude Code | `claude plugin uninstall patsnap-ip@patsnap-plugins --scope user` | `claude plugin marketplace remove patsnap-plugins` |

Claude Code 命令对应本文的用户安装范围；其他范围应使用实际安装范围。切换后新建会话，核对插件描述语言及来源分支。

## 验证

安装后检查插件、Skills 和 MCP 工具是否可用。

### 安装与能力加载

1. 在插件管理中确认 `patsnap-ip` 已安装并启用，版本与仓库中的 `plugin.json` 一致；通过 Marketplace 安装时，来源为 `patsnap-plugins`。
2. 新建对话，确认上述七个 Skill 均可被发现，并确认本插件提供的 MCP 工具已加载。
3. 如果此前已单独配置过同一 MCP，检查实际调用的工具来源，避免把原有连接的成功误认为插件中的 MCP 已加载。

### MCP 与 Skill 联动

分别验证七个流程：

> 使用 patsnap-ip 插件中的 competitor-analysis 技能，为一家指定公司生成技术与专利报告。先按技能要求确认技术方向，再完成检索和报告。

> 使用 patsnap-ip 插件中的 patent-search-report-reviewer 技能，审核我提供的专利报告，重点核对检索式与引用专利原文。

> 使用 novelty-search，对我提供的完整方案检索、逐特征对比并核查决定性事实，分别评价新颖性和创造性，生成 HTML；明确实际范围和证据缺口。

> 使用 patent-portfolio-analysis，对指定技术主题和企业进行研发专利布局分析，保留十阶段流程和13章报告。

> 使用 innovation-mining，按快速模式挖掘我提供的技术方案，先输出CP-0确认卡，确认后推进四块十步。

> 使用 fto-search，对我提供的技术方案进行FTO检索与分析，落实实际国家与检索语言，筛选后确认CC范围和全文策略，再分批比对并生成报告。

> 使用 eou-investigation，从我方公司及自有专利出发调查指定第三方产品。依次确认公司范围、专利组合、核心保护点和保留线索，交付含型号、逐格证据及待核条件的 HTML。

检查技能是否加载、工具调用与参数是否正确、证据是否可追溯。竞对报告应披露分页、同族与估值限制；审核流程应按争点取证。补充网页材料须记录来源、时点和实际读取范围。

### 常见问题

- **市场添加失败**：确认本地路径指向仓库根目录，或确认 Git 地址可访问、SSH 权限已配置且文件已推送。
- **Skill 未加载**：检查插件启用状态及 `plugin.json` 中的 `skills` 路径；刷新市场、更新插件后重新打开对话，仍未加载时重启客户端。
- **MCP 未连接或调用失败**：检查 `.mcp.json` 中的服务地址、客户端网络及服务要求的鉴权信息，根据实际错误排查。

## 维护

客户端适配在同一个分支内共存，不为 Codex 或 Claude Code 长期拆分发布分支。`main` / `release-en` 分别提供中文与英文默认语种和本地化文案，共用交付契约。

Skill 的目录组织、工具适配、文件清理和检查要求见 [Skill 维护说明](SKILL_MAINTENANCE.md)。

- **修改 MCP**：同步编辑 `plugins/patsnap-ip/mcp.json` 和 `.mcp.json`，保持服务名称、地址及连接参数一致。
- **修改 Skill**：编辑 `plugins/patsnap-ip/skills/<skill-name>/SKILL.md` 及其引用资源，更新工具使用流程和结果要求。
- **新增插件**：在 `plugins/` 下创建独立插件目录，并在 `.codebuddy-plugin/marketplace.json`、`.claude-plugin/marketplace.json` 和 `.agents/plugins/marketplace.json` 中同步登记。
- **发布更新**：同步更新标准清单和三份兼容清单的版本号。共同改动先进入 `main`，再同步到 `release-en` 并保留英文默认语种和本地化文案。两版 README 的安装说明和交付规则同步维护。提交并推送后，再让用户刷新市场、更新插件。
- **凭据管理**：真实 API Key、访问令牌和个人客户端配置不提交到仓库。

## 按发布标签打包

正式分发使用不可变的发布标签，避免分支后续提交导致同名 ZIP 内容变化。完成版本、RN 和文档的发布提交后，在该提交上创建标签，再从标签导出单插件：

```bash
release_tag=v0.9.1-cn
mkdir -p outputs/releases
git archive --format=zip --output="outputs/releases/patsnap-ip-$release_tag.zip" "$release_tag:plugins/patsnap-ip"
(cd outputs/releases && shasum -a 256 "patsnap-ip-$release_tag.zip" > "patsnap-ip-$release_tag.zip.sha256")
unzip -t "outputs/releases/patsnap-ip-$release_tag.zip"
```

ZIP 根目录包含标准清单、三份隐藏客户端清单、两份 MCP 配置及七个 Skill；不包含仓库市场清单、发布文档或工作区临时文件。将 ZIP 和 `.sha256` 校验文件一起分发。上文按分支打包的方式适合本地开发，正式发布使用此处的标签包。

## 参考

- [WorkBuddy：插件](https://www.workbuddy.cn/docs/workbuddy/Plugins)
- [WorkBuddy AI：快速开始](https://www.workbuddy.ai/docs/workbuddy/Quickstart)
- [Codex（ChatGPT 桌面端）：插件结构与本地市场](https://developers.openai.com/plugins/build/plugins)
- [Codex（ChatGPT 桌面端）：插件界面](https://learn.chatgpt.com/docs/plugins)
- [Codex / ChatGPT：插件上传权限](https://learn.chatgpt.com/docs/enterprise/apps-and-connectors)
- [Codex：CLI 命令](https://learn.chatgpt.com/docs/developer-commands)
- [Claude Code：桌面端插件安装](https://code.claude.com/docs/en/desktop#install-plugins)
- [Claude：上传插件与账号同步要求](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)
- [Claude Code：插件安装与私有市场](https://code.claude.com/docs/en/plugins/install)
- [Claude Code：托管插件市场](https://code.claude.com/docs/en/plugins/host-marketplace)
- [Claude Code：CLI 参考](https://code.claude.com/docs/en/plugins/cli-reference)
- [Git：git archive](https://git-scm.com/docs/git-archive)
