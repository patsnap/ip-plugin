# 申请人、IPC范围与检索条件

用户指定申请人或IPC时读取本页。普通检索优先把申请人、标准申请人标识、IPC和日期等硬限定放入 `search_patent.filters`，并在 `search_strategy` 中包含 `filter`；可以与 `semantic`、`keyword` 同次组合。只有用户给出可执行的智慧芽字段检索式，或结构化过滤无法表达明确的字段级组合时，才使用独占的 `boolean` 策略和 `boolean_query`。

以下 `ANCS`、`AN` 等代码仅用于布尔查询。需要从自然语言构造复杂布尔式时调用 `build_patent_boolean_query`，并将返回的 `data.boolean_query` 原样交给 `search_patent`；普通申请人或IPC限定不必先构造布尔式。

## 字段选择

| 字段 | 智慧芽含义 | 使用场景 |
| --- | --- | --- |
| `ANCS` | 标准化当前申请（专利权）人 | 一般公司范围检索可优先采用，并说明这是当前归属口径；标准化不等于精确实体匹配 |
| `ANCS_EXACT` | 精确匹配标准化当前申请（专利权）人 | 已核实标准化名称、需要避免名称包含匹配引入其他主体时 |
| `AN` | 原始申请（专利权）人 | 用户要求该主体最初申请的专利，不将其改为当前持有人 |
| `ANC` | 当前申请（专利权）人 | 按当前申请人原始名称字段检索，不采用标准化字段时 |
| `ALL_AN` | 联合申请（专利权）人字段 | 用户需要同时覆盖原始、当前等归属信息时；不能称其为“仅原始申请人” |

用户明确指定口径时优先遵从。仅说“某公司相关专利”时，可推荐 `ANCS` 并说明采用标准化当前申请人口径；若原始与当前归属的区别会改变用户目标，应先简短澄清，不要求用户掌握字段代码。不要将 `AN`、`ANC`、`ANCS` 当作同义字段，也不要猜造 `APPLICANT`、`ANSC` 等名称。

用户说“仅限”时才作为排除范围外结果的硬条件；只说“优先关注”时保留优先级含义，不擅自排除其他申请人。没有申请人限定则不附加申请人字段。

## 如何调用

普通关键词检索同时限定申请人、IPC和公开截止日的示例：

```json
{
  "search_strategy": ["keyword", "filter"],
  "keywords": [
    "液晶面板 间隔结构",
    "liquid crystal panel spacer structure",
    "液晶パネル スペーサ構造"
  ],
  "filters": {
    "assignees": ["京东方科技集团股份有限公司"],
    "ipc": ["G02F"],
    "date_to": 20251231
  },
  "limit": 20
}
```

只设置用户明确给出的过滤条件。现有任务的公开截止日继续生效，不因增加申请人条件而删除或改成申请日。名称存在别名、简称、旧称或实体歧义时，先用 `get_standard_assignee_name` 解析，再按用户确认的主体和口径检索；不把公司树中的母子公司自动并入。

结构化过滤不能表达用户要求的原始／当前申请人字段差异时，才改用布尔模式：

- 原始申请人：`(技术检索式) AND AN:("名称")`。
- 多个标准化当前申请人任选其一：`(技术检索式) AND ANCS:("名称甲" OR "名称乙")`。多个技术分支先用括号分组，确保申请人条件约束全部分支。
- 精确主体：先核实数据库中的标准化名称，再使用 `ANCS_EXACT:("标准化名称")`。普通 `ANCS` 加引号不等同于 `ANCS_EXACT`。

已有可执行布尔式时原样传入 `boolean_query`；需要从自然语言构造时使用 `build_patent_boolean_query`，不自行拼接未经当前字段说明支持的代码。

名称使用用户给出的明确主体及已核实名称，不自行添加同名公司、关联公司或子公司；用户要求集团范围时再核实具体主体或公司树节点。零命中时核查名称、字段口径及技术词，不静默去掉用户的申请人限制。

每次检查实际请求是否保留申请人、IPC和日期限定。仅有命中数或公司名称出现在摘要中，不能证明命中了正确申请人实体；有歧义时补核申请人书目信息。

语义检索需要硬限定申请人时，在同一次 `search_patent` 请求中组合 `semantic` 与 `filter`，分别提供 `semantic_query` 和 `filters`。在语义文本中写入公司名不构成字段过滤；不能把未设置过滤条件的结果声称为申请人限定结果。

## IPC分类号

智慧芽国际专利分类字段为 **`IPC`**；`CPC` 是不同的分类体系，不互相替代，也不猜造 `CLASS_IPC` 等字段。先核实用户提供的号码、具体层级及含义；只填写分类号但未说明用途时，简短确认是硬限定还是检索参考，不自动排除其他类别。

- **明确限定**：普通检索把用户允许的分类号写入 `filters.ipc`。多个允许分类号的组合语义以 `tools/list` 的实际 Schema 为准；只有用户明确要求文献同时具备多个分类，且结构化过滤无法表达时才改用布尔模式。
- **分类层级**：明确区分具体组号与前缀范围，不擅自把一个具体组号扩大为整个小类。需要精确表达前缀或复杂分组且结构化过滤不足时，可在布尔模式使用 `IPC:(G02F*)`；这是语法示例，不是对用户方案的默认分类建议。
- **仅作参考**：可另开带IPC的补充查询并核对相关技术分支，同时保留不带IPC的技术检索；不得把参考号变成全部结果的排除条件。
- **共同约束**：语义或关键词检索与IPC、申请人、日期条件在同一 `search_patent` 请求中组合相应策略。布尔模式下，多个技术分支先加括号，再叠加IPC和申请人条件，例如 `(TACD_ALL:(液晶 AND 间隔球)) AND IPC:(G02F*) AND ANCS:("京东方科技集团股份有限公司")`；布尔模式独占，不再同时传 `semantic_query`、`keywords` 或 `filters`。

在语义文本中写分类号不等于字段过滤。硬限定IPC时必须实际设置 `filters.ipc` 或采用满足该限定的独占布尔式。零命中时核查号码、层级和技术条件，不静默删除用户的硬限定；报告明确实际使用的IPC范围和覆盖边界。

字段依据：[智慧芽官方字段代码说明](https://help.patsnap.com/hc/en-us/articles/207448155-Can-I-manually-specify-which-field-I-want-to-search-in)将 `IPC` 列为 International Classification，将 `CPC` 单列为 Cooperative Classification。下表的历史实际调用仅验证申请人字段，不代表本次已执行IPC实测。

## 核实依据与实际调用

2026-11-05核实：

- [智慧芽官方字段代码说明](https://help.patsnap.com/hc/en-us/articles/207448155-Can-I-manually-specify-which-field-I-want-to-search-in)：列出 `AN` 与标准化当前申请人 `ANCS`。
- [原始与当前申请人的区别](https://help.patsnap.com/hc/en-us/articles/115005281849-What-is-the-difference-between-Original-Assignee-and-Current-Assignee)：说明 `AN`、`ANC` 和 `ALL_AN` 的归属口径。
- [申请人精确匹配](https://help.patsnap.com/hc/en-us/articles/360015141938-How-Can-I-Search-For-Exact-Assignee-Inventor-Names)：说明 `ANCS_EXACT`，以及普通 `ANCS` 可能命中名称包含目标词的其他主体。
- [智慧芽当前申请人API说明](https://open.patsnap.com/devportal/api-reference/search/patent/current-search-patent)：确认标准化当前申请人的检索逻辑对应 `ANCS`；该API的 `assignee` 参数不等于本项目 `search_patent` 的参数。

以下是 2026-11-05 旧布尔检索入口的历史核验记录，仅用于说明字段含义，不代表当前 `search_patent` 的参数契约，也不能替代本次 `tools/list` 校验。独立核验工作区为 `cab1da421d0c49d38016bfb7681067d9`，非查新报告。使用同一技术条件 `TACD_ALL:(液晶 AND 间隔球)` 和同一名称“京东方科技集团股份有限公司”，仅替换申请人字段：

| 字段 | 接口报告总命中数 | 实际返回条数 | discovery_id |
| --- | ---: | ---: | --- |
| `ANCS` | 9 | 2 | 891 |
| `ANCS_EXACT` | 9 | 1 | 900 |
| `AN` | 5 | 2 | 888 |
| `ANC` | 5 | 1 | 897 |
| `ALL_AN` | 10 | 1 | 894 |

五次历史调用均成功，回执实际检索式保留相应字段。命中数是当时接口快照，不是完整阅读量或未来固定数量；本测试确认字段含义，不证明当前工具仍接受旧请求字段，也不证明所有名称均能准确映射到预期实体。
