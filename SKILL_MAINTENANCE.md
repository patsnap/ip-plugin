# Skill Maintenance

This guide is for maintainers of the repository’s plugin skills. See [README](README.md) for installation and client verification. Skills do not need to load this guide during business execution.

## Scope of changes

- Identify whether a change concerns business behavior, tool adaptation, structure or presentation.
- Tool adaptation changes tool selection, handoffs, essential parameter rules, result interpretation and missing-capability handling. Preserve capabilities, scenarios, business steps, confirmation points, methods and deliverables.
- When a tool cannot provide evidence, disclose the gap and affected conclusions. Do not silently remove report sections or substitute samples, abstracts or model judgments for complete evidence.
- Change capability descriptions, triggers and workflows only when the business scope actually changes.

## Directory and file responsibilities

Skills live in `plugins/<plugin-name>/skills/<skill-name>/`. The directory and `SKILL.md` name must match, using lowercase letters, digits and hyphens. `build_pilot_evaluation` retains its product-specified underscore name; generic naming validation may flag this exception, but all other checks still apply.

Prefer names describing business capabilities and explain responsibilities through concrete execution steps.

| File/directory | Responsibility | Retention rule |
| --- | --- | --- |
| `SKILL.md` | Name, triggers, inputs, workflow, key rules and deliverables | Required |
| `references/` | Longer methods, output specifications or tool guidance | Link from relevant steps and explain when to read |
| `assets/` | Report templates, styles and delivery resources | Keep when actually used |
| `scripts/` | Local conversion or repeatable processing | State purpose, dependencies and invocation |
| `agents/openai.yaml` | Optional client invocation policies | Retain policies where needed; use skill names without display names or an `interface` block |
| `evals/` | Business review and behavior cases | Keep useful cases; not routine business inputs |

Maintain plugin configuration centrally:

- [Standard manifest](plugins/patsnap-ip/plugin.json) uses Agent Plugins 1.0 and discovers `skills/` and `mcp.json`. Keep identity, version, description and display metadata aligned with compatibility manifests. The Codex compatibility format also remains supported; this repository packages both formats.
- [WorkBuddy/CodeBuddy](plugins/patsnap-ip/.codebuddy-plugin/plugin.json), [Claude Code](plugins/patsnap-ip/.claude-plugin/plugin.json) and [Codex](plugins/patsnap-ip/.codex-plugin/plugin.json) manifests declare the same plugin name, version, skills and MCP paths. Client adapters coexist without duplicating business content.
- [Standard MCP configuration](plugins/patsnap-ip/mcp.json) and [compatibility configuration](plugins/patsnap-ip/.mcp.json) use `streamable-http` and `http` respectively. Synchronize service names, endpoints and connection parameters. Do not duplicate endpoints or credentials in individual skills.
- [WorkBuddy/CodeBuddy](.codebuddy-plugin/marketplace.json), [Claude Code](.claude-plugin/marketplace.json) and [Codex](.agents/plugins/marketplace.json) marketplace files register the same plugin directory and description in each client’s format.

## Writing descriptions

Plugin `description` states the audience, main capabilities and workflows. Keep manifests, marketplace entries and README consistent in scope; a low-level tool capability is not automatically a complete skill workflow.

Skill `description` explains what it does and when to use it. Put detailed methods and tool rules in the body or references. Tool adaptation should not incidentally change business positioning.

Avoid repeatedly stating the plugin name, service endpoint, MCP compatibility or “only use this MCP.” Describe the tools actually available; explain dependencies or limitations at the affected step.

### Language branches

`main` is the Chinese edition; `release-en` is the English edition. The English edition localizes the entire delivered package: manifest and marketplace descriptions, skill bodies, references, agent prompts, README, maintenance guidance, templates, script messages, generated document labels and evaluation materials. Default reports and interactions are English, unless the user explicitly requests another language.

Keep identifiers, paths, tool names, schema keys, API enum values, versions and business capabilities aligned. Preserve source evidence verbatim, original bibliographic titles, executable multilingual search terms, explicit Chinese UI dictionaries and Unicode test data where they serve a real purpose. Translate the surrounding guidance and label original-language evidence. Output language never determines jurisdictions or search language automatically.

Shared functional changes enter `main` first, then are synchronized to `release-en` with the corresponding localization. Review semantic parity and the complete branch diff; language differences are expected throughout the package, not only in description fields. Do not overwrite English templates or output defaults during synchronization. Users select a branch when installing; this is not automatic client language switching.

English is the bundled generator default. For an explicitly requested language that a generator does not implement, localize its visible labels consistently or use available document-generation capabilities under the same output contract. Translating input alone is insufficient if fixed labels remain English.

## Tool guidance depth

Before changing tool calls, inspect the target MCP’s current tool list and relevant definitions, including inputs, outputs and limits. Do not infer current capabilities from old tool names, historical receipts or another service. Execute a scoped search only when needed to validate specific behavior.

Keep three types of guidance:

1. Handoffs: when and in what order to call tools, and how results feed the next step.
2. Essential parameter rules: combinations affecting results or prone to misuse, such as Boolean versus other strategies and publication versus family counting.
3. Necessary field meanings: totals versus returned-page counts, company versus applicant identities, and reference expressions versus executable queries.

Full parameter lists, types, defaults, pagination limits, language enums and result structures are governed by runtime definitions. Do not copy interface snapshots, obsolete fields or historical aliases into skills.

Distinguish tool results, user materials and locally calculated report fields. Missing is not zero; a link is not proof of reading; tool success does not establish a conclusion.

## Separate tool reference files

A separate reference file is optional:

- Put short rules in the relevant `SKILL.md` step.
- Put longer, independently useful rules spanning phases in `references/tool-usage.md`, linked as “Tool usage”.
- Maintain a rule once where practical; keep the call purpose in the workflow and link to details.
- Do not create identical files solely for uniformity or require every reference to be read at startup.

For example, the [competitor report](plugins/patsnap-ip/skills/competitor-analysis/SKILL.md) embeds tool rules in company confirmation and area searches; [report review tool guidance](plugins/patsnap-ip/skills/patent-search-report-reviewer/references/tool-usage.md) separately covers query verification and evidence handling.

## Adding, deleting and organizing

Check business scope and resource purpose before adding a skill directory containing `SKILL.md`. Inspect imported `.skill` archives before extraction, avoid extra directory nesting, and remove caches, temporary outputs and unused attachments.

Before deleting files, check Markdown links, prose paths, script dependencies, template references and evaluation inputs. Remove duplicate installation instructions, connection configurations or obsolete interface snapshots only after their purpose is covered elsewhere. Do not delete useful methods, templates, scripts or cases just because the main workflow does not link them directly.

When renaming/deleting a skill, update README structure, descriptions, verification examples and other references. Directory-based discovery does not require a separate per-skill registry.

Document current capabilities, usage and maintenance rules. Keep change histories, test execution logs and temporary troubleshooting notes in version control or task records.

## Checks after changes

- Structure/references: parse YAML frontmatter with `name` and `description`; verify directory names, JSON, links, paths and resources.
- Business scope: preserve scenarios, steps, confirmation points, methods and deliverables; never invent capabilities or evidence to fill tool gaps.
- Tool usage: check names, handoffs and key combinations; distinguish hits, samples, families and local calculations.
- Resources: run representative script inputs; inspect generated templates; use relevant business cases for rule changes.
- Localization: check every distributed text file and DOCX XML. Classify remaining non-English text by purpose, verify English output defaults, and test English heading recognition, navigation, references and document layout.
- Client verification: before release, verify discovery, tool loading and affected workflows per README. Documentation and format checks are not live business integration tests.

Use available skill validators where appropriate and run `git diff --check`. Match verification to the changes; description/link edits alone do not require complete business searches.

Update plugin versions for publication, verify marketplace/README/package agreement, then commit and distribute according to the release process. Routine local document edits do not require a version bump. Never commit real credentials or personal client configuration.
