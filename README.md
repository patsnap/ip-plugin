<!-- mcp-name: <REGISTRY_NAME> -->
<!-- TODO: from=github follows the Open "from" convention; confirm the value and that it survives sign-up redirects -->
<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
  <img src="assets/logo-light.svg" alt="Patsnap" height="48">
</picture>

# Patsnap IP Plugin

### Turn your AI agent into a patent expert.

Search and analyze patents in Claude, ChatGPT and Codex.<br>
Run novelty and FTO searches from a plain-language request, with every finding cited.

<p>
  <!-- TODO: show after the Claude directory listing goes live
  <a href="<CLAUDE_DIRECTORY_LINK>"><img src="https://img.shields.io/badge/Add_to-Claude-D97757?style=for-the-badge&logo=claude&logoColor=white" alt="Add to Claude"></a>
  -->
  <!-- TODO: show after the new ChatGPT plugin goes live
  <a href="<CHATGPT_PLUGIN_LINK>"><img src="https://img.shields.io/badge/ChatGPT-Plugin-10A37F?style=for-the-badge" alt="ChatGPT plugin"></a>
  -->
  <a href="#installation"><img src="https://img.shields.io/badge/Install_in-Claude_Code-D97757?style=for-the-badge&logo=claude&logoColor=white" alt="Install in Claude Code"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/Install_in-Codex-1F2328?style=for-the-badge" alt="Install in Codex"></a>
</p>

<p>
  <a href="https://open.patsnap.com/?from=github"><img src="https://img.shields.io/badge/website-open.patsnap.com-0A5BFF" alt="Website"></a>
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/version-1.0.1-0A5BFF" alt="Version 1.0.1"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-555" alt="Apache License 2.0"></a>
  <a href="https://github.com/patsnap/ip-plugin/tree/release-cn"><img src="https://img.shields.io/badge/docs-中文-555" alt="中文文档"></a>
</p>

[How it works](#how-it-works) · [Install](#installation) · [What's inside](#whats-inside) · [Which skill](#which-skill-should-i-use) · [Data & trust](#data--trust) · [Troubleshooting](#troubleshooting)

</div>

<br>

| <img src="https://api.iconify.design/lucide/circle-x.svg?color=%23CF222E&height=18" width="18" alt="" align="top"> Without Patsnap IP Plugin | <img src="https://api.iconify.design/lucide/circle-check.svg?color=%231A7F37&height=18" width="18" alt="" align="top"> With Patsnap IP Plugin |
|-|-|
| General-purpose AI has no patent database to search, so it can make up publication numbers. | Your AI searches Patsnap's patent and scientific literature data directly. |
| A novelty or FTO search means switching between several tools. | Built-in workflows take you from a plain-language request to a finished report. |
| Every citation in a report has to be checked by hand. | Every finding links to its publication number and source record. |

## How it works

```mermaid
graph LR;
  A["You ask in plain language"] --> B["The plugin picks the right skill"];
  B --> C["Patsnap tools search, read and compare"];
  C --> D["You get a cited report to check and share"];
```

## See it in action

<p align="center">
  <img src="assets/scenarios.gif" alt="Six sample runs: novelty search, FTO search, portfolio planning, competitor analysis, invention harvesting and report review, each with its prompt and the real report" width="800">
</p>

<p align="center"><b>Six sample runs</b> · novelty, FTO, portfolio, competitor, invention harvesting, report review · names blurred</p>

## Installation

### Before you start

- Create a Patsnap account at [open.patsnap.com](https://open.patsnap.com/?from=github). New accounts get **10,000 free credits for 14 days**. No credit card required.
- Searches use your organization's credits, and the tools you can use depend on your organization and member permissions.
- Novelty reports use bundled standalone HTML templates. Final validation uses Python 3.9 or later. The optional offline author uses Node. Report generation requires no package installation.

### <img src="https://api.iconify.design/lucide/bot.svg?color=%231F2328&height=18" width="18" alt="" align="top"> Quickest: let your AI install it

Open Claude Code or Codex, paste this, and your agent does the rest:

```
Install the Patsnap IP Plugin from https://github.com/patsnap/ip-plugin, then help me sign in to Patsnap.
```

### <img src="https://cdn.simpleicons.org/claude" width="18" alt="" align="top"> Claude Code

**In the Claude desktop app**

1. Open **Customize → Plugins → Discover**, then click **＋ (Add marketplace) → Add from a repository**.
2. Enter `patsnap/ip-plugin` as the URL and click **Sync**.
3. Under **Personal → patsnap-plugins**, find the plugin published by **Patsnap** and click **Install**.

**In the terminal**

```bash
claude plugin marketplace add patsnap/ip-plugin
claude plugin install patsnap-ip-plugin@patsnap-plugins --scope user
```

**Sign in:** open the plugin details and select **Connectors → patsnap-ip**. If it shows **Not connected**, click **Connect** and sign in to Patsnap in your browser. When it shows **Connected**, start a new session.

### <img src="https://api.iconify.design/logos/openai-icon.svg?height=18" width="18" alt="" align="top"> Codex

Works in the Codex app, the Codex CLI and Codex mode in the ChatGPT desktop app.

**In the app**

1. Open **Plugins → Add → Add a marketplace**.
2. Enter `patsnap/ip-plugin` as the **Source**, leave **Git ref** and **Sparse paths** blank, and click **Add marketplace**.
3. Open **Patsnap Plugins**, select **Patsnap IP Plugin** and click **Install**.

**In the terminal**

```bash
codex plugin marketplace add patsnap/ip-plugin
codex plugin add patsnap-ip-plugin@patsnap-plugins
```

**Sign in:** your browser opens after installation. Sign in and allow access. If it doesn't open, go to the plugin details, find **MCP servers → patsnap-ip**, click the gear and then **Authenticate**. When the browser shows **Authentication complete**, return to Codex and start a new chat.

### <img src="https://api.iconify.design/lucide/blocks.svg?color=%231F2328&height=18" width="18" alt="" align="top"> WorkBuddy AI

1. Open **Experts · Skills · Connectors → Skills → Plugins → Add Marketplace**.
2. Paste the English ZIP URL (`https://github.com/patsnap/ip-plugin/archive/refs/tags/v1.0.1-en.zip`) into **Marketplace Source** and click **Submit**.
3. Open **patsnap-plugins**, install **patsnap-ip-plugin** and enable it.

**Sign in:** open **Experts · Skills · Connectors → Connectors → Custom connectors → My MCP** and find **patsnap-ip** (From plugin patsnap-ip-plugin). If it shows **Needs authentication**, click **Connect** and sign in in your browser. A green dot and a tool count mean you're ready.

<details>
<summary><b>Can't install plugins in your client? Connect the MCP server directly (tools only, no workflows)</b></summary>

<br>

Connecting only the MCP server gives your AI the core: the 15 tools, without the 7 skills. Install the plugin wherever your client supports it. See [What's inside](#whats-inside).

**Claude.ai and ChatGPT:** add a custom connector with this URL.

<!-- TODO: after listing, replace with "Find Patsnap IP Plugin in the Claude or ChatGPT directory" -->

```
https://connect.patsnap.com/2b0355/logic-mcp
```

**Other MCP clients** (Cursor, VS Code, Windsurf and others): add this to the client's MCP configuration.

```json
{
  "mcpServers": {
    "patsnap-ip": {
      "type": "http",
      "url": "https://connect.patsnap.com/2b0355/logic-mcp"
    }
  }
}
```

</details>

### <img src="https://api.iconify.design/lucide/circle-check.svg?color=%231F2328&height=18" width="18" alt="" align="top"> Check it works

Start a new chat and send:

```
Confirm that patsnap-ip-plugin is enabled and its skills are loaded, then call one of its read-only tools to check the connection. If I need to sign in, tell me and continue afterwards.
```

### Update or remove

```bash
claude plugin update patsnap-ip-plugin@patsnap-plugins      # restart Claude Code to apply
claude plugin uninstall patsnap-ip-plugin@patsnap-plugins
```

<!-- TODO: add the Codex update / remove commands once confirmed -->

## What's inside

Patsnap IP Plugin is the next step for **Patsnap Patent & Literature Search MCP**. The same MCP server is still at its core, now with 15 professional tools, and the plugin adds 7 skills on top.

| | Patent & Literature Search MCP (before) | Patsnap IP Plugin (now) |
|-|-|-|
| Tools | 2 (`patsnap_search`, `patsnap_fetch`) | 15 professional tools |
| Workflows | — | 7 skills: novelty, FTO, portfolio, competitor, harvesting, evidence of use, report review |
| Setup | Add the MCP URL | One install command |

### 1. MCP server: Patsnap data and professional tools

The tools let your AI work the way a patent searcher does, not just run a keyword search:

- **Search like a professional.** Build executable Boolean queries, expand terms into synonyms and other languages, and filter by classification, assignee and date.
- **Read the source.** Full claims and descriptions, legal events, transfers and licenses, and scientific paper records.
- **Know who owns what.** Resolve company names and aliases to standard assignees and parent companies.
- **Compare feature by feature.** Extract technical features, check what a patent discloses against its full text, PDF pages and figures, screen candidates for FTO, and build claim charts.

<details>
<summary>All 15 tools</summary>

<!-- TODO: tool list follows plugin v1.0.0 -->

| Group | Tool | What it does |
|-|-|-|
| Search | `search_patent` | Search patents by semantic query, keywords, filters or a Patsnap Boolean query |
| Search | `search_literature` | Search scientific papers by topic, keywords, author, institution or date |
| Search | `build_patent_boolean_query` | Turn a confirmed technical intent into an executable patent Boolean query |
| Search | `expand_patent_search_terms` | Expand technical features into synonyms, broader terms and other-language equivalents |
| Search | `describe_search_capability` | Describe the fields and operators of a professional search domain |
| Read | `fetch_patent` | Get a patent's bibliography, claims and description |
| Read | `fetch_literature` | Get a paper's bibliographic data and abstract |
| Read | `fetch_patent_lifecycle` | Get legal events, transfers, licenses and invalidity records |
| Companies | `get_standard_assignee_name` | Resolve a company name or alias to standard assignees |
| Companies | `get_corptree_hierarchy` | Find a company's parent and root company |
| Analyze | `field_analysis` | Count patents by year, assignee, country, classification and more |
| Screen & compare | `extract_technical_features` | Extract comparable technical features from a disclosure or a selected independent claim, with source quotes |
| Screen & compare | `screen_patents_for_FTO` | Screen candidate patents for an FTO task, with keep, exclude or review decisions and evidence |
| Screen & compare | `assess_feature_disclosure` | Check which features of a solution one patent discloses, reading its full text, PDF pages and figures |
| Screen & compare | `build_claim_chart` | Build an editable claim chart that maps claims or features to prior art or product evidence |

</details>

### 2. Skills: workflows for real IP tasks

Each skill tells your AI how to run the whole task: what to confirm with you first, which tools to call in what order, what to verify against the source, and what goes into the report.

<!-- TODO: add a "Sample" column with public sample report links once they exist -->

| Task | Skill | You get |
|-|-|-|
| <img src="https://api.iconify.design/lucide/search-check.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> Novelty search before filing | `ip-novelty-search` | Feature-by-feature comparison with the closest prior art, separate novelty and inventive-step assessments, HTML report |
| <img src="https://api.iconify.design/lucide/shield-check.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> FTO search before launch | `ip-fto-search` | Risk screening and independent-claim charts; an HTML preview first, then HTML, Word, PDF or Markdown |
| <img src="https://api.iconify.design/lucide/building-2.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> Competitor technology analysis | `competitive-patent-analysis` | A company's strongest technology directions and representative patents, offline HTML report |
| <img src="https://api.iconify.design/lucide/map.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> Patent portfolio planning | `ip-portfolio-analysis` | A portfolio matrix with technical directions, filing priorities and target countries, HTML report |
| <img src="https://api.iconify.design/lucide/lightbulb.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> Invention harvesting | `ip-innovation-harvesting` | Candidate inventions from your R&D results, how they differ from prior art and what to validate next; Markdown in chat, HTML for the full report |
| <img src="https://api.iconify.design/lucide/scan-search.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> Evidence-of-use investigation | `ip-eou-investigation` | An evidence matrix by product model and claim point, HTML report |
| <img src="https://api.iconify.design/lucide/clipboard-check.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> Search report review | `patent-search-report-reviewer` | A three-part review of a search report's strategy, references, facts and sources, in Markdown |

You can also ask for any patent's claims, family and legal status at any time.

## Which skill should I use?

| I want to… | Use | Try this |
|-|-|-|
| Check whether my idea is new before filing | `ip-novelty-search` | *Find prior art for a foldable phone hinge that uses a liquid-metal damper.* |
| Check patent risk before launching a product | `ip-fto-search` | *Could any active US patents block a wireless earbud with bone-conduction voice pickup?* |
| Understand a competitor's technology | `competitive-patent-analysis` | *Analyze a leading EV battery maker's strongest technology directions and key patents.* |
| Plan where to file next | `ip-portfolio-analysis` | *Plan our patent portfolio for solid-state battery electrolytes in the US, EU and China.* |
| Turn R&D results into inventions | `ip-innovation-harvesting` | *Find candidate inventions in our vibration-detection test results.* |
| Find products that may use our patents | `ip-eou-investigation` | *Look for evidence that smart-ring products use our heart-rate sensing patents.* |
| Check an existing search report | `patent-search-report-reviewer` | *Review this novelty report and check every citation against the source.* |

## Tips for better results

- Describe the key technical features, or attach the invention disclosure.
- Name the target countries or regions and the cutoff date.
- For FTO, confirm the product version and where it will be made and sold.
- Say what format you want the report in.

## Data & trust

- <img src="https://api.iconify.design/lucide/database.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> **Data:** 215M+ patents and 216M+ scientific papers across 174 jurisdictions. Legal status is updated daily. [See data coverage](https://open.patsnap.com/data-coverage)
- <img src="https://api.iconify.design/lucide/target.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> **Accuracy:** On PatentBench, our public test on 340 real novelty cases, Patsnap found an examiner-cited X document in the top 100 results in 85% of cases. [How we tested](https://www.patsnap.com/benchmark)
- <img src="https://api.iconify.design/lucide/lock.svg?color=%230A5BFF&height=18" width="18" alt="" align="top"> **Security:** Your client sends tool inputs to Patsnap over HTTPS. For details about how Patsnap handles data, see the [Trust Center](https://trust.patsnap.com/).

### What the plugin runs and sends

- The plugin configures one Patsnap MCP server: `https://connect.patsnap.com/2b0355/logic-mcp`. When your client calls a tool, it sends inputs such as search queries, technical descriptions and publication numbers. A comparison can also include selected text or figure references.
- You sign in with your Patsnap account in the browser. The plugin stores no credentials.
- Skills are Markdown instructions. Two skills run local Python scripts: `ip-novelty-search` validates its report data before HTML authoring, and `ip-fto-search` helps select claims for charting. The plugin has no hooks.
- Depending on the skill, results appear in the conversation or as report files in your workspace.
- Evidence-of-use investigations and competitor analysis may also use your client’s web search, sending search terms to its provider to find public product or company information.

## Limitations

- Results are research support, not legal advice. Have a qualified professional confirm patentability, validity and infringement conclusions.
- Full text and legal status coverage vary by jurisdiction.
- Each tool call uses credits. When credits run out, calls pause until you add more.
- FTO claim charts compare independent claims only.

## Troubleshooting

| Problem | What to do |
|-|-|
| Tools don't show up | Restart your AI client after installing, and check that the MCP server is enabled. |
| Can't connect | Check that the MCP URL matches the one under *Connect the MCP server directly* and that your network allows it. |
| Sign-in failed | Open the patsnap-ip connector in your client, click **Connect** or **Authenticate** again, and finish signing in in the browser. |
| A skill is missing | Check that the plugin is enabled, update the marketplace and the plugin, then start a new chat. Restart the client if needed. |
| Out of credits | Add credits at [open.patsnap.com/pricing](https://open.patsnap.com/pricing?from=github). |
| A report stops partway through | Ask your AI to continue from the last finished step. |

## Repository layout

```text
.claude-plugin/marketplace.json      Claude Code marketplace
.agents/plugins/marketplace.json     Codex marketplace
.codebuddy-plugin/marketplace.json   WorkBuddy / CodeBuddy marketplace
plugins/patsnap-ip/
├── plugin.json, mcp.json            Plugin manifest and MCP service
├── .claude-plugin/ .codex-plugin/ .codebuddy-plugin/   Client manifests
└── skills/                          7 skills, one folder each with SKILL.md
```

## Upgrading from Patent & Literature Search MCP

The MCP server was upgraded in place, at the same address. If you already connect to it, you already have the 15 new tools and nothing to set up. [Install the plugin](#installation) to add the 7 skills.

If your prompts or scripts call the old tool names, switch to the new ones:

| Old tool | New tool |
|-|-|
| `patsnap_search` | `search_patent`, `search_literature` |
| `patsnap_fetch` | `fetch_patent`, `fetch_literature` |

## Pricing

Pay as you go, no subscription. New accounts get 10,000 free credits for 14 days, then $100 buys 10,000 credits valid for 1 year. [See pricing](https://open.patsnap.com/pricing?from=github)

## Support

- Open an [issue](https://github.com/patsnap/ip-plugin/issues) for bugs and requests.
- To report a security issue, follow the [private reporting instructions](SECURITY.md).
- [Privacy policy](https://www.patsnap.com/legal/privacy-policy/) · [Changelog](CHANGELOG.md)

## License

[Apache License 2.0](LICENSE)

---

<p align="center">If Patsnap IP Plugin helps your work, please star this repository.</p>
