<!-- TODO: from=github follows the Open "from" convention; confirm the value and that it survives sign-up redirects -->
<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo-light.svg" alt="Patsnap" height="48">
</picture>

# 智慧芽 IP 专家套件

### 让你的 AI 变成专利专家。

在 Claude、ChatGPT、Codex 里直接查专利、做分析。<br>
用大白话提需求就能做查新、FTO，每条结论都能追到原文。

<p>
  <!-- TODO：Claude 目录上架后再显示
  <a href="<CLAUDE_DIRECTORY_LINK>"><img src="https://img.shields.io/badge/添加到-Claude-D97757?style=for-the-badge&logo=claude&logoColor=white" alt="添加到 Claude"></a>
  -->
  <!-- TODO：ChatGPT 新插件上架后再显示
  <a href="<CHATGPT_PLUGIN_LINK>"><img src="https://img.shields.io/badge/ChatGPT-插件-10A37F?style=for-the-badge" alt="ChatGPT 插件"></a>
  -->
  <a href="#安装"><img src="https://img.shields.io/badge/安装到-Claude_Code-D97757?style=for-the-badge&logo=claude&logoColor=white" alt="安装到 Claude Code"></a>
  <a href="#安装"><img src="https://img.shields.io/badge/安装到-Codex-1F2328?style=for-the-badge" alt="安装到 Codex"></a>
</p>

<p>
  <a href="https://open.zhihuiya.com/?from=github"><img src="https://img.shields.io/badge/官网-open.zhihuiya.com-0A5BFF" alt="官网"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/版本-1.0.1-0A5BFF" alt="版本 1.0.1"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/许可证-Apache--2.0-555" alt="Apache 2.0 许可证"></a>
  <a href="https://github.com/patsnap/ip-plugin"><img src="https://img.shields.io/badge/docs-English-555" alt="English"></a>
</p>

[怎么工作](#怎么工作) · [安装](#安装) · [里面有什么](#里面有什么) · [怎么选](#该用哪个-skill) · [数据与可信度](#数据与可信度) · [常见问题](#常见问题)

</div>

<br>

| <img src="https://api.iconify.design/lucide/circle-x.svg?color=%23CF222E&height=18" width="18" alt="" align="top"> 没有 智慧芽 IP 专家套件 | <img src="https://api.iconify.design/lucide/circle-check.svg?color=%231A7F37&height=18" width="18" alt="" align="top"> 有了 智慧芽 IP 专家套件 |
|-|-|
| 通用 AI 没有专利库可查，给出的公开号可能是编的。 | AI 直接检索Patsnap的专利和科技文献数据。 |
| 做一次查新或 FTO，要在好几个系统之间来回切。 | 内置查新、FTO 等工作流，从需求直接做到报告。 |
| 报告里的每条引用，都得回原文一条条核对。 | 每条结论都带公开号和原文链接。 |

## 怎么工作

```mermaid
graph LR;
  A["你用大白话提需求"] --> B["插件选对 skill"];
  B --> C["Patsnap工具检索、读取并对比"];
  C --> D["交付带引用、可核对的报告"];
```

## 效果演示

<p align="center">
  <img src="assets/scenarios-zh.gif" alt="六个样例：查新、FTO、专利布局、竞对分析、专利挖掘、报告审核，每个都有提问和真实报告" width="800">
</p>

<p align="center"><b>六个样例</b> · 查新、FTO、布局、竞对、专利挖掘、报告审核 · 名称已模糊</p>

## 安装

### 开始之前

- 先注册一个 Patsnap 账号。
- 检索消耗的是你所在组织的额度；能用哪些工具，取决于组织和成员权限。
- 查新报告使用随包模板生成单文件 HTML。最终校验使用 Python 3.9 或更高版本，可用 Node 离线出稿。报告生成无需安装依赖包。

### <img src="https://api.iconify.design/lucide/bot.svg?color=%231F2328&height=18" width="18" alt="" align="top"> 最快：让 AI 帮你装

打开 Claude Code 或 Codex，把下面这段话发给 AI，它会自己完成安装：

```
帮我安装 https://github.com/patsnap/ip-plugin 中文分支（release-cn）里的 智慧芽 IP 专家套件，然后带我登录 Patsnap 账号。
```

### <img src="https://cdn.simpleicons.org/claude" width="18" alt="" align="top"> Claude Code

**在 Claude 桌面应用里**

1. 打开 **Customize → Plugins → Discover**，点击 **＋（Add marketplace）→ Add from a repository**。
2. 在 **URL** 中填入 `patsnap/ip-plugin#release-cn`，点击 **Sync**。
3. 在 **Personal → patsnap-plugins** 中找到发布者为 **Patsnap** 的插件，点击 **Install**。

**在终端里**

```bash
claude plugin marketplace add "patsnap/ip-plugin#release-cn"
claude plugin install patsnap-ip-plugin@patsnap-plugins --scope user
```

**登录：** 打开插件详情 **Connectors → patsnap-ip**。如果显示 **Not connected**，点击 **Connect**，在浏览器里登录 Patsnap 并授权。看到 **Connected** 后新建会话。

### <img src="https://api.iconify.design/logos/openai-icon.svg?height=18" width="18" alt="" align="top"> Codex

Codex 应用、Codex 命令行和 ChatGPT 桌面端的 Codex 模式都能用。

**在应用里**

1. 打开 **Plugins → Add → Add a marketplace**。
2. 在 **Source** 中填入 `patsnap/ip-plugin`，**Git ref** 填 `release-cn`，**Sparse paths** 留空，点击 **Add marketplace**。
3. 打开插件市场，选择 智慧芽 IP 专家套件，点击 **Install**。

**在终端里**

```bash
codex plugin marketplace add patsnap/ip-plugin --ref release-cn
codex plugin add patsnap-ip-plugin@patsnap-plugins
```

**登录：** 安装后浏览器会自动打开，登录并授权即可。如果没有打开，在插件详情页找到 **MCP servers → patsnap-ip**，点击设置齿轮，再点 **Authenticate**。浏览器显示 **Authentication complete** 后回到 Codex，新建对话。

### WorkBuddy

1. 打开 **专家·技能·连接器 → 技能 → 套件 → 添加市场**。国际版入口为 **Experts · Skills · Connectors → Skills → Plugins → Add Marketplace**。
2. 按需复制 GitHub 链接（[中文版](https://github.com/patsnap/ip-plugin/archive/refs/tags/v1.0.0-cn.zip) 或 [英文版](https://github.com/patsnap/ip-plugin/archive/refs/tags/v1.0.0-en.zip)），将完整 URL 粘贴到 **市场源** 并提交。在 `patsnap-plugins` 中安装并启用 `patsnap-ip-plugin`。
3. 打开 **连接器 → 自定义连接器 → 我的 MCP**，找到 `patsnap-ip`，点击**连接**并在浏览器中授权。看到绿点和已启用工具数后新建任务。

<details>
<summary><b>客户端装不了插件？直接连 MCP（只有工具，没有工作流）</b></summary>

<br>

只连 MCP，拿到的是内核：15 个工具，没有 7 个 skill 工作流。客户端支持插件时，优先装插件，区别见[里面有什么](#里面有什么)。

**Claude.ai 和 ChatGPT：** 在 connector 设置里添加自定义 connector，地址填：

<!-- TODO：上架后改成"在 Claude 或 ChatGPT 的目录里搜 智慧芽 IP 专家套件" -->

```
https://connect.zhihuiya.com/2b0355/logic-mcp
```

**其他 MCP 客户端**（Cursor、VS Code、Windsurf 等）：在客户端的 MCP 配置里加上：

```json
{
  "mcpServers": {
    "patsnap-ip": {
      "type": "http",
      "url": "https://connect.zhihuiya.com/2b0355/logic-mcp"
    }
  }
}
```

</details>

### <img src="https://api.iconify.design/lucide/circle-check.svg?color=%231F2328&height=18" width="18" alt="" align="top"> 检查是否装好

新建一个对话，发送：

```
请确认 patsnap-ip-plugin 已启用、插件技能已加载，并调用一个只读工具验证连接；如果需要登录，请提示我，登录后继续验证。
```

### 更新和卸载

```bash
claude plugin update patsnap-ip-plugin@patsnap-plugins      # 更新后重启 Claude Code 生效
claude plugin uninstall patsnap-ip-plugin@patsnap-plugins
```

<!-- TODO：确认后补上 Codex 的更新和卸载命令 -->

## 里面有什么

智慧芽 IP 专家套件是**融合检索 MCP（Patsnap Patent & Literature Search MCP）的进化版**：内核还是同一个 MCP 服务，工具升级成 15 个专业工具，再加上 7 个 skill 工作流。

| | 融合检索 MCP（原来） | 智慧芽 IP 专家套件（现在） |
|-|-|-|
| 工具 | 2 个（`patsnap_search`、`patsnap_fetch`） | 15 个专业工具 |
| 工作流 | — | 7 个 skill：查新、FTO、布局、竞对、专利挖掘、侵权证据调查、报告审核 |
| 安装 | 填 MCP 地址 | 一条安装命令 |

### 1. MCP 服务：Patsnap 数据和专业工具

这些工具让 AI 像专利检索人员一样干活，而不只是搜关键词：

- **专业检索**：生成可执行的布尔检索式，把技术词扩展成同义词和多语种表达，按分类号、申请人、日期筛选。
- **读原文**：完整的权利要求和说明书，法律事件、转让和许可，以及论文信息。
- **查清归属**：把公司名、简称对应到标准申请人和母公司。
- **逐特征比对**：提取技术特征，对照全文、PDF 页面和附图判断一篇专利公开了哪些特征，做 FTO 筛选，生成权利要求对比表（claim chart）。

> 工具清单以安装后客户端里显示的为准；英文版 README 有完整列表。

### 2. Skills：面向真实 IP 任务的工作流

每个 skill 告诉 AI 整个任务怎么做：先跟你确认什么、按什么顺序调工具、哪些要回原文核对、报告里要有什么。

<!-- TODO：有公开样例报告后，再加一列"样例"放链接 -->

| 想做的事 | Skill | 你会拿到 |
|-|-|-|
| <img src="https://api.iconify.design/lucide/search-check.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> 申请前查新 | `ip-novelty-search` | 与最接近现有技术逐特征对比，新颖性、创造性分开评述，HTML 报告 |
| <img src="https://api.iconify.design/lucide/shield-check.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> 上市前 FTO 检索 | `ip-fto-search` | 风险筛选和独立权利要求对比表；先出 HTML 预览，确认后可出 HTML、Word、PDF 或 Markdown |
| <img src="https://api.iconify.design/lucide/building-2.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> 竞对技术分析 | `competitive-patent-analysis` | 一家公司的优势技术方向和代表专利，可离线打开的 HTML 报告 |
| <img src="https://api.iconify.design/lucide/map.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> 专利布局规划 | `ip-portfolio-analysis` | 布局矩阵：技术方向、申请优先级、目标国家，HTML 报告 |
| <img src="https://api.iconify.design/lucide/lightbulb.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> 专利挖掘 | `ip-innovation-harvesting` | 从研发成果里梳理候选发明点、与现有技术的差异和待验证项；对话里给 Markdown，完整报告为 HTML |
| <img src="https://api.iconify.design/lucide/scan-search.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> 侵权证据调查（EoU） | `ip-eou-investigation` | 按产品型号和保护点整理的证据矩阵，HTML 报告 |
| <img src="https://api.iconify.design/lucide/clipboard-check.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> 检索报告审核 | `patent-search-report-reviewer` | 对检索报告的策略、引用文献、事实和出处做三段式审核，Markdown |

随时也可以直接问任意专利的权利要求、同族和法律状态。

## 该用哪个 skill？

| 我想…… | 用 | 可以这样问 |
|-|-|-|
| 申请前看看点子是不是新的 | `ip-novelty-search` | *帮我查查：用液态金属做阻尼的折叠屏铰链，已经有人申请过类似专利吗？* |
| 产品上市前排查专利风险 | `ip-fto-search` | *想做一款骨传导拾音的无线耳机，在美国卖会不会碰到有效专利？* |
| 了解竞争对手的技术 | `competitive-patent-analysis` | *分析某动力电池头部企业的优势技术方向和代表专利。* |
| 规划下一步往哪儿申请 | `ip-portfolio-analysis` | *帮我们规划固态电解质在美国、欧洲、中国的专利布局。* |
| 把研发成果变成专利 | `ip-innovation-harvesting` | *从我们的振动检测实验结果里梳理候选发明点。* |
| 找可能用了我们专利的产品 | `ip-eou-investigation` | *找找智能戒指产品使用我们心率检测专利的证据。* |
| 审一份已有的检索报告 | `patent-search-report-reviewer` | *帮我审这份查新报告，逐条核对引用和原文。* |

## 使用技巧

- 把技术方案的关键特征写清楚，最好附上技术交底书。
- 说明目标国家/地区和截止日期。
- 做 FTO 时，先说清产品版本，以及在哪里生产、在哪里卖。
- 想要什么格式的报告，直接告诉 AI。

## 数据与可信度

- <img src="https://api.iconify.design/lucide/database.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> **数据：** 2.15 亿+ 专利、2.16 亿+ 科技文献，覆盖 174 个国家和地区，法律状态每日更新。[查看数据覆盖](https://open.patsnap.com/data-coverage)
- <img src="https://api.iconify.design/lucide/target.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> **准确度：** 在 PatentBench（我们基于 340 个真实查新案例的公开测试）中，Patsnap在前 100 条结果里找到审查员引用的 X 类文献的比例为 85%。[测试方法](https://www.patsnap.com/benchmark)
- <img src="https://api.iconify.design/lucide/lock.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> **安全：** 客户端通过 HTTPS 将工具调用所需的内容发给智慧芽。智慧芽的数据处理说明见[信任中心](https://trust.patsnap.com/)。

### 插件会运行和发送什么

- 插件配置了一个智慧芽 MCP 服务：`https://connect.zhihuiya.com/2b0355/logic-mcp`。客户端在调用工具时会发送检索式、技术描述、公开号等参数。部分比对还会发送选定的正文或附图引用。
- 你在浏览器里用 Patsnap 账号登录，插件本身不保存任何凭证。
- Skill 是 Markdown 写的说明。有两个 skill 会在本机运行 Python 脚本：`ip-novelty-search` 用来生成和检查 HTML 报告，`ip-fto-search` 用来帮你选择要比对的权利要求。插件没有 hook。
- 按所用 Skill，结果可在对话中返回，或生成为工作目录中的报告文件。
- 侵权证据调查和竞对技术分析也可能使用客户端的网页搜索，向搜索服务发送查询词以查找公开的产品或企业资料。

## 局限

- 结果是研究参考，不是法律意见。可专利性、有效性、侵权结论请由专业人员确认。
- 全文和法律状态的覆盖因国家/地区而异。
- FTO 的 claim chart 只对比独立权利要求。

## 常见问题

| 问题 | 怎么办 |
|-|-|
| 看不到工具 | 安装后重启 AI 客户端，并确认 MCP 服务已启用。 |
| 连不上 | 检查 MCP 地址是否和"直接连 MCP"里的一致，以及网络是否允许访问。 |
| 登录失败 | 在客户端里重新打开 patsnap-ip 连接，再点一次 **Connect** 或 **Authenticate**，在浏览器里完成登录。 |
| 找不到 skill | 确认插件已启用，更新插件市场和插件后新建对话，必要时重启客户端。 |
| 报告做到一半停了 | 让 AI 从上一个完成的步骤继续。 |

## 仓库结构

```text
.claude-plugin/marketplace.json      Claude Code 插件市场
.agents/plugins/marketplace.json     Codex 插件市场
.codebuddy-plugin/marketplace.json   WorkBuddy / CodeBuddy 插件市场
plugins/patsnap-ip/
├── plugin.json、mcp.json            插件清单和 MCP 服务
├── .claude-plugin/ .codex-plugin/ .codebuddy-plugin/   各客户端清单
└── skills/                          7 个 skill，每个一个文件夹，含 SKILL.md
```

## 从融合检索 MCP 升级

MCP 服务是原地升级的，地址没变。已经接入的用户不用做任何设置，直接就是 15 个新工具；想要 7 个 skill 工作流，再[装上插件](#安装)。

如果你的提示词或脚本里写了旧工具名，换成新名字：

| 旧工具 | 新工具 |
|-|-|
| `patsnap_search` | `search_patent`、`search_literature` |
| `patsnap_fetch` | `fetch_patent`、`fetch_literature` |

## 定价

> 定价和免费额度请以 Patsnap 官网为准。

## 支持

- 有问题或需求请提 [issue](https://github.com/patsnap/ip-plugin/issues)。
- 报告安全问题请参阅[安全问题报告方式](SECURITY.md)。
- [隐私政策](https://www.zhihuiya.com/legal/privacy) · [版本记录](CHANGELOG.md)

## 许可证

[Apache 2.0 许可证](LICENSE)

---

<p align="center">如果 智慧芽 IP 专家套件对你有帮助，欢迎给仓库点个 Star。</p>
