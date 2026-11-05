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
│           └── patent-search/
│               └── SKILL.md          # 专利检索工作流
├── .gitignore
└── README.md
```

市场名称为 `patsnap-plugins`，当前包含 `patsnap-ip` 插件。`patsnap-ip` 面向知识产权（IP）场景，集成智慧芽 MCP 工具与 Skills，为查新、自由实施分析（FTO）等工作提供支持；当前随包提供的 Skill 见下文。

## MCP 说明

`plugins/patsnap-ip/.mcp.json` 定义 `patsnap-ip` 服务，使用远程 HTTP 连接：

```text
https://stage-ai-fabric.zhihuiya.com/logic-mcp/patsnap-ip?APP_ID=Patsnap
```

客户端所在网络需要能够访问该服务。

## Skill 说明

MCP 提供工具能力，Skill 定义调用流程，两者由 `plugin.json` 关联并随插件一起分发。

### patent-search：专利检索与技术证据整理

文件：[SKILL.md](plugins/patsnap-ip/skills/patent-search/SKILL.md)

**适用场景**：技术主题检索、专利号查询、申请人检索、现有技术查找和检索结果对比；在 MCP 提供相应能力时，也支持查找相关技术文献。

**主要能力**：

- 根据 MCP 实际提供的工具说明与参数选择检索方式，保留用户指定的时间、申请人和技术范围等约束。
- 在结果不足时调整术语、同义词或技术特征组合，并说明检索范围的变化。
- 根据可用的摘要、权利要求或全文整理技术匹配依据，区分来源事实与分析判断。
- 汇总标题、公开编号、申请人、相关日期和来源链接，说明证据范围及检索限制。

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
2. 新建对话，确认 `patent-search` Skill 可被发现，并确认本插件提供的 MCP 工具已加载。
3. 如果此前已单独配置过同一 MCP，检查实际调用的工具来源，避免把原有连接的成功误认为插件中的 MCP 已加载。

### MCP 与 Skill 联动

在对话中输入：

> 使用 patsnap-ip 插件中的 patent-search 技能，检索固态电池界面阻抗优化相关专利，整理主要技术特征、公开编号和来源链接，并说明技术匹配依据。

检查以下结果：

- 执行过程使用了 `patent-search` 技能，并实际调用插件提供的 MCP 检索工具。
- 检索参数符合用户的技术主题和范围要求；最终回答基于工具返回的数据。
- 结果包含可追溯的公开编号或来源链接，区分原文事实与分析判断，并说明仅获取摘要、未读取全文等证据限制。

当前此用例验证通用专利检索工作流；查新、FTO 等专项能力应结合实际 MCP 工具及后续对应 Skill 另行验证。

### 常见问题

- **市场添加失败**：确认本地路径指向仓库根目录，或确认 Git 地址可访问、SSH 权限已配置且文件已推送。
- **Skill 未加载**：检查插件启用状态及 `plugin.json` 中的 `skills` 路径；刷新市场、更新插件后重新打开对话，仍未加载时重启客户端。
- **MCP 未连接或调用失败**：检查 `.mcp.json` 中的服务地址、客户端网络及服务要求的鉴权信息，根据实际错误排查。

## 维护

- **修改 MCP**：编辑 `plugins/patsnap-ip/.mcp.json`，更新服务地址或连接参数。
- **修改 Skill**：编辑 `plugins/patsnap-ip/skills/patent-search/SKILL.md`，更新工具使用流程和结果要求。
- **新增插件**：在 `plugins/` 下创建独立插件目录，并在 `.codebuddy-plugin/marketplace.json` 的 `plugins` 列表中登记。
- **发布更新**：更新对应 `plugin.json` 的版本号，将修改推送到仓库，再在客户端刷新市场并更新插件。
- **凭据管理**：真实 API Key、访问令牌和个人客户端配置不提交到仓库。

## 参考

- [WorkBuddy 国内版插件格式与组件配置](https://www.workbuddy.cn/docs/cli/plugins-reference)
- [WorkBuddy 国内版插件市场清单与分发](https://www.workbuddy.cn/docs/cli/plugin-marketplaces)
- [WorkBuddy 国内版插件说明](https://www.workbuddy.cn/docs/workbuddy/Plugins)
- [WorkBuddy AI 国际版快速入门](https://www.workbuddy.ai/docs/workbuddy/Quickstart)
