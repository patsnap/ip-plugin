---
name: novelty-search-for-project-approval
description: "Generate review reports for proposed science and technology R&D projects using patent data, scientific literature and industry information. Follow the R&D-oriented patent navigation framework of GB/T 39551-2020, incorporating the technology readiness assessment of GB/T 22900-2022 and the scientific and technological achievement evaluation of GB/T 44731-2024. Produce structured project initiation review reference reports in Markdown and HTML for researchers to incorporate into project proposals."
---

# R&D project novelty and initiation review

## Tools and language

Choose tools by business step. Read [tool usage](references/tool-usage.md) for handoffs, counting and evidence limits; runtime schemas govern parameters/results. Verify company/product/industry/standards information using user material and available web sources. Disclose missing evidence/capabilities; samples, abstracts and links are not complete evidence.

Default reports, dialogue, templates and labels to English; honor explicit other-language requests. Preserve evidence originals with appropriate translations. Search languages remain independent. Markdown and HTML use the same output language, chapters, tables and source markers.

## Applicability and input

Use for patent navigation and project-initiation review of proposed R&D: project novelty/duplication checks, patent-navigation analysis and preliminary pre-project IP risk review.

| Field | Required | Meaning |
|---|---|---|
| project_name | Yes | Project name; a proposal-derived provisional title is allowed. |
| tech_field | Yes | Technical domain/direction. |
| core_problem | Yes | Main technical problem. |
| tech_route | Yes | Proposed technical route. |
| keywords | Derivable | Chinese/English terms mapped to concepts; confirm new technical meaning. |
| classification | No | IPC/CPC. |
| target_market | Yes | Market/application. |
| client_org | Before organization duplication review | Organization name; absence does not block independent technical analysis, but its duplication review remains unfinished. |

Extract existing facts first. Ask once for missing problem/route/application facts that change technical understanding; derive keywords locally. Never invent an organization or claim its duplication review complete when unidentified.

## Workflow

Patent details: search_patent; totals/trends/distributions: field_analysis; originals/legal records: fetch_patent/fetch_patent_lifecycle; articles: search_literature/fetch_literature.

Novelty chain: proposal features → candidates → relevance screening → featurewise evidence comparison → conclusions, using feature_extract, bulk_filter and claim_chart. Reuse complete verifiable results only for identical proposal/document version/scope. Missing tools/material/failures remain analysis gaps, not locally summarized “completed tool analysis.” Read [analysis handoffs](references/tool-usage.md#novelty-analysis-handoffs) before calls. Missing population statistics cannot be inferred from samples. Industry/market/standards facts need sources; an article mentioning a standard does not prove it current.

### Step 1 — Confirm information

1. Extract required/derivable/duplication metadata and ask only material gaps.
2. Freeze proposal original/version, separating established design, targets, alternatives and unknowns. Do not invent missing core structures/methods/relationships.
3. Run feature_extract with original proposal text in input.text, optional real attachment URLs, and purpose="novelty". Verify quotes/locations, IDs, core combination, quantities/conditions and gaps; keywords do not replace features.
4. Build local `feature ID | content/relationships | proposal quote/location | fact/target/alternative/pending | search expression`, without editing original feature receipts. Record/compare alternatives separately.
5. Prepare queries from verified features/terms/classes. Proceed only on verified extraction or explicitly bounded independent work with extraction failures disclosed.

### Step 2 — Patent search

1. Discover search_patent/field_analysis and inspect actual schemas.
2. Combine terms with evidence-supported IPC, plus an independent topic/mechanism route not restricted by the same class. If classes are unknown, search candidates then verify. Compare new relevant evidence from both routes; never make an unverified class the sole gateway.
3. Obtain population totals, annual trends, assignee ranks and distributions through field_analysis, never sample extrapolation. Retrieve Top 20 assignees, class/branch distributions and trends under supported dimensions.
4. Paginate real candidates with query/identity/coverage records. Run bulk_filter using actual patent UUIDs/publication numbers in input.patents, the proposal in text/attachments and purpose="novelty" for full-text technical relevance. Record extra relevance requirements as local evidence review, not instruction/scope inputs. Queries are not material; partial-feature relevant documents must not be excluded merely for lacking every feature.
5. Read every synchronous judgment/evidence; record retained/evidenced excluded/unknown/failed. Failure is not irrelevance. Citations supplement importance, not relevance. Present 3–5 closest key patents while retaining other relevant/pending objects and unexpanded scope; do not pad conclusions.
6. For selected key patents use claim_chart with purpose="novelty", actual patent identifiers in patents and the same proposal version in text/attachments. Features are extracted internally; do not pass features or result_id collections. Reconcile actual proposal_features with the earlier feature table without assuming stable IDs across calls. Check both sides' quotes, feature mapping, differences and unknowns independently per document for chapter 3. Never combine features from different references as one complete disclosure.
7. For chapter 5 preliminary FTO, separately establish markets/date/status/applicable claims and run claim_chart with purpose="fto", actual patents and adopted implementation in text/attachments. Official CC compares independent claims only. Obtain originals for separate local dependent/particular-claim review and disclose unassessed scope; never claim tool-based all-claim comparison. Do not reuse disclosure conclusions/proposal feature arrays as claim-coverage evidence. Missing implementation/applicable claims stays pending.

Required data:
- field_analysis population: patent total, 20-year filing trend, Top 20 assignees, China/overseas geography, IPC/CPC or level-2/3 theme classes, labeled overlapping classification distributions.
- Local sample annotation: project-specific technical branches/effect matrix over actually retrieved/verified records, with sample scope. field_analysis has no effect dimension; level-1 theme is a broad discipline, not a custom project branch.
- Search records: 3–5 highly cited patents as supplementary observations, not automatically closest prior art.

See [search strategy](references/search_strategy.md).

### Step 3 — Nonpatent evidence

Search articles through search_literature for hotspots/breakthroughs, with actual PatSnap article URLs. Verify details via fetch_literature using actual data.docs[].id as paper_id. Obtain industry/policy/standards material from user/available web sources. Analyze market size/growth/players where sourced; retain missing sections with gaps. Verify standards' originals/version/effective information; without originals mark pending.

Read key webpage bodies, not snippets/URLs alone; if reading is unavailable request necessary content. Record original URL/date/read coverage and distinguish user assertions from independent checks.

For novelty/duplication articles, screen locally against the same relevance criteria and compare each feature against actual originals. Save feature, article identity/version, quote/location, disclosed/different/unknown state and review provenance. Current bulk_filter/claim_chart accept patent candidates only: do not submit literature/complete candidate text through legacy documents or disguise articles as proposal facts. Abstract-only work states its scope; an unmentioned feature remains unknown, not absent from fulltext. Separate local review from MCP patent receipts. Market/policy background stays outside this technical comparison chain.

### Step 4 — Project duplication

Search the identified organization's published patents by assignee and articles by affiliation. Separate public patents/articles, public project records and supplied internal project lists. No internal list means no exhaustive internal check.

Use purpose="novelty" bulk_filter/claim_chart for actual patents against the same proposal. For articles, public projects and internal lists, locally compare source text featurewise and retain evidence records; identify 3–5 highly similar results where available, labeling tool and local provenance separately. Reuse earlier results only for identical document/version/proposal/scope. Assess duplicate-project risk from featurewise evidence/core combinations/differences; distinguish topic similarity, disclosure and infringement. Tool labels do not make the final project decision.

### Step 5 — Markdown report

Use the nine chapters in [report structure](references/report_structure.md). Preflight Python/Markdown dependencies/output directory and retain dual-format delivery via Step 6 fallback.

Before novelty/duplication conclusions, verify proposal features, candidate coverage, all screening judgments, individual comparisons and originals. Submission-only receipts, unread results or material failures require “Analysis incomplete / pending verification.” Bounded reports may still be delivered, without claiming complete novelty review. Chapters 3/5/8 cite disclosure/claim-coverage/duplication evidence separately. Keep all chapters without unsupported ratings.

All data needs [S#] provenance. Missing facts are unavailable/need verification. Estimates must disclose assumptions/method/sourced inputs and differ from measurements/targets; no unsupported numbers disguised as estimates, including markets, patent counts or TRL evidence. Add “Detailed analytical methods” before a **tabular** search-strategy appendix. Save to the requested directory or current workspace.

### Step 6 — HTML

```bash
python scripts/md_to_html.py --input <md_file> --output <html_file> --date <search_date> --language en
```

Use `--language en` or `--language zh-CN` to select the output language. For other languages supply `--locale-file` as documented in the [HTML style reference](references/html_style_spec.md) and localize both page labels and rating values.

Follow [HTML style](references/html_style_spec.md). Requires local Python/Markdown. If unavailable, retain MD and create equivalent HTML with local file tools, not an external conversion service.

## Nine chapters and provenance

1. International industry/technology status and trends.
2. Chinese industry/technology status and trends.
3. Project innovation: key-patent comparison and quantitative benchmarking.
4. IP objectives and portfolio planning, with priority tiers.
5. IP risk identification: preliminary FTO.
6. Market outlook and commercialization.
7. Technology maturity: evidence-based TRL and milestones.
8. Project duplication.
9. Overall initiation recommendation.

Keep the original China/international analytical scope; English localization does not change target countries.

[S1]–[S99]: patent evidence; [S100]–[S199]: articles/industry/standards; [S200]+: duplication evidence. Each marker resolves to a source name and original URL in the references.

## Quality checks

Check located facts, disclosed gaps, estimates with sourced assumptions/methods; concrete technical comparisons; supported risk ratings; accurate IDs/assignees/numbers; proportionate inference; appropriate limitations; restrained professional language; correct standard identifiers/names; verified extraction, patent Screening/comparison receipts, article/project local evidence records or valid reuse with all failures/unknowns; and separate disclosure/coverage, document/feature citations and actual material scope. HTML checks are in its style reference.

## Standards

Verify number/name/version before use. State maturity scale/project type and actual evidence; methodology cannot replace evidence. Without originals, state clauses were not individually verified. Preserve original standard titles as source identifiers where needed, with English explanations:

| Standard | Subject | Intended framework (verify applicability) |
|---|---|---|
| GB/T 39551-2020 | Patent navigation guidelines | R&D patent-navigation methods. |
| GB/T 22900-2022 | General rules for evaluating scientific and technological research projects | Project evaluation/maturity method; verify the applicable nine-level scale for the project type. |
| GB/T 44731-2024 | Evaluation specification for scientific and technological achievements | Technology-value evaluation indicators. |
