---
name: competitor-analysis
description: "Analyze the existing technical strengths, technology routes and patent-portfolio evolution of one company or group, retrieve and interpret representative patents, and deliver an HTML assessment even when HTML is not explicitly requested. Excludes tasks primarily planning our future filing portfolio or designing new technical proposals, novelty/patentability judgments, FTO, office-action responses and multi-company patent-metric comparisons."
---

# Competitor technology and patent assessment — HTML report

Turn company and technology clues into a shareable technology/patent assessment. Follow the six-step workflow and its gates for technical-area confirmation and counting checks.

## Applicability

**Objective:** Research one company or group’s existing technical strengths, technology routes and portfolio evolution, explaining links between platforms, product improvements and representative patents. Input may be a company name with optional product/technology clues; display and confirm the specific areas at Gate A.

**Deliverables:** Representative patents organized by area, individual interpretations and an integrated HTML assessment. The user need not explicitly request HTML.

**Exclusions:** Tasks primarily planning our future filing portfolio or designing new technical proposals, novelty/patentability judgments, FTO infringement analysis, office-action responses and multi-company patent-metric comparisons.

Decide by the actual research objective when users mention “our R&D” or “portfolio”; researching one company’s existing technologies remains in scope. Separately address additional purchase-value, training or product-benchmarking requests using evidence, without changing the main deliverable or its confirmation requirements.

## Tools and language

Choose and connect tools by the steps below; runtime definitions govern full parameters and response structures. Verify company, product, industry and standards information using user material and available web search/read capabilities. Disclose capability/evidence limits; do not fabricate data or treat abstracts, samples or links as full evidence.

Default to English for dialogue, reports, templates and labels; honor an explicit requested output language. Preserve original evidence with translations as needed. Search language is independent of output language; keep useful Chinese/original-language search terms. Set HTML `lang` to the actual output language.

## Gates

### Gate A — Confirm technical strengths (blocking)

After identifying candidate areas, show the list and obtain confirmation before any patent search:

```text
Based on your input and public information, I propose these N technical strengths:
1. {Area} ({one-sentence technical core}) — strategic role: {physical foundation / licensing barrier / commercial moat}
2. ...
{Where evidence for a layer is insufficient: name the gap and the second area from another layer used instead.}
Shall I search patents for this list? You can add, remove or adjust areas.
```

Do not call patent search before confirmation. If the initial prompt names areas A/B/C, present those as the candidate list for confirmation; do not omit the display.

### Gate B — Integrity of counting conventions (blocking)

- Technology areas use independent keyword-combination queries with overlapping results.
- Never sum area `matched_total` values or turn them into pies, stacked charts, shares or a “technology distribution.”
- Distribution charts may use only IPC/CPC facets over the same result set, or deduplicated manually classified results; state the convention in the caption.
- For IPC/CPC aggregation, use `field_analysis` with confirmed natural-language scope or an executable query, combining required dimensions in one analysis. Do not pass a builder's opaque reference to `source.query`. Check truncation and overlapping classifications; summed buckets are not a deduplicated total.
- End with “Search notes” explaining independent overlapping queries, `matched_total` as hits within that query's scope rather than deduplicated classes, and technical descriptions as assessments rather than claim construction.

### Gate C — Delivery completeness

Do not claim completion without a company introduction, a technical card and patent table for each area, a technical description per patent, a comparative assessment table and search notes. Every representative table must retain “Assessed value” and “Jurisdictional coverage,” with `matched_total`, `returned_count`, `independent_family_count`, `eligible_family_count` and `listed_count` disclosed below it.

## Step 1 — Research the company and technical domain

1. Read supplied background/product/technical material first. If identity is unresolved, use `get_standard_assignee_name(query=company_name)`; use `get_corptree_hierarchy(company_id=confirmed_id)` only when parent/root relationships are needed. Actual responses support names, aliases and directly linked assignees, not a complete company profile, product specifications, certifications or full group membership. Extract founding year, headquarters, technology origins, models, milestones and specifications from materials with provenance/verification status. Check official/authoritative web sources when available, recording dates; otherwise mark not independently verified.
2. Use the user's product names and technical clues as search anchors; do not replace them with guesses.
3. Prepare 6–8 company `profile-grid` key/value facts. Retain company and product/milestone fields; missing data is “To be verified” with source limits, never invented to fill cards. User material is evidence of its statements, not independent patent-tool verification.
4. If only a company name is available and no areas can be supported, ask for product/technology clues or necessary material while continuing identity checks. Do not infer strengths from the name or bypass Gate A through patent search, aggregation or FTO tools.

Check company and assignee match states separately and retain evidence. `resolved` identifies the first match and may still include alternatives; `ambiguous` does not authorize selecting the first. Use `company_id` for corporate relationships and confirmed `ans_id`/directly linked `ans_ids` for `filters.assignee_ids`; do not interchange them or automatically include group assignees. Relationship-tool `patent_signal.patent_count` is not the search baseline.

## Step 2 — Identify technical strengths

1. Default to three areas, or the user's requested count. Each must map to concrete engineering, be searchable by patent keywords, and differ in mechanism or product role.
2. Default narrative uses one area from each strategic layer:
   - Physical/manufacturing foundation: the structure/process enabling the product.
   - Regulatory licensing/certification barrier: differentiated conditions for lawful commercial use. In less-regulated sectors, standards, compulsory certification, market-entry qualifications or customer certification may apply, with evidence.
   - Commercial moat: product families, application coupling and system integration.
   Mark unsupported layers “Not applicable” or “Insufficient evidence,” replacing them with another area from a supported layer and labeling that layer. Do not invent barriers/moats to fill the structure. Classify user-specified areas by evidence without changing them.
3. For each area, state technical core, product role, candidate evidence and strength assessment. Identify whether it came from the user, public evidence or this analysis. Support strength with technical differences, product role or sustained investment. Representative patents alone establish relevance, not leadership, licensing barriers or moats.
4. Proceed to Gate A.

## Step 3 — Search patents by area

Run an independent search for each confirmed area:

1. Use `search_patent`. Boolean mode uses `search_strategy=["boolean"]` and `boolean_query`, without other strategies/filter parameters. Reuse executable queries unchanged; when building from natural language, pass `build_patent_boolean_query`'s `data.boolean_query` unchanged to search. Ordinary topic/company searches may combine keyword and filter with matching parameters. Do not add unconfirmed date, jurisdiction or status restrictions.
2. First obtain one company-wide assignee-field baseline for the first “Search baseline” row. Use current-schema fields and record conventions. Confirm only actual identity ambiguity, not merely because a parameter needs an explicit value.
3. Query structure: `assignee restriction AND area keyword group` (OR-expanded Chinese/English terms, abbreviations and synonyms), covering components, mechanisms, industry abbreviations and upstream/downstream processes.
4. Retrieve the result pool under runtime pagination limits with explicit `collapse_family=false`. Folding changes both details and totals and is not automatically simple-family counting. If paging/return limits prevent full coverage, label family counts “within the returned sample.” Ten is a listing cap per area, not a target; see `references/report-spec.md`.
5. Deduplicate simple families before selection. Results are publications, not independent inventions. Search currently does not return `simple_family_id`; send retrieved IDs to `fetch_patent(include=["relations"], format="json")`, verify simple-family membership and retain one representative (prefer granted and broad coverage). Establish independent-family counts before screening. Similar titles, equal valuations or common assignees do not establish family membership. Skipping deduplication creates false diversity.
6. Review relevance within independent families, then select up to ten eligible representatives under the count tiers in `references/report-spec.md`. Never borrow across areas, relax assignees, lower relevance or add family siblings to meet a count.
7. Distinguish all five counts. Read `matched_total` from `data.total_hits`; report `returned_count` as actually retrieved, document-deduplicated pool size while preserving each page's `data.returned_count`. The three family/listing counts are locally calculated from verified records. Do not sum hits across pages/expanded searches; missing values are `—`.
8. Preserve raw `independent_family_count`, relevance-qualified `eligible_family_count` and actual `listed_count`. Unknown/weak relevance is not eligible; raw hits/families cannot force table filling. Follow the reference for zero results.
9. Collect value and jurisdiction data before writing tables:
   - Search/details tools do not return monetary valuations. Without an actual valuation source, keep “Assessed value” as `—` and explain; never zero or an inferred amount.
   - Reuse actual `response.relations.simple_family` members from `fetch_patent`. Inspect actual member structures/completeness rather than assuming fields. Count genuine jurisdictions/publication prefixes; simple families only. Extended families and member counts cannot substitute for jurisdiction counts. Label EP/WO as regional/international offices.
   - Disclose partial/missing membership; unverifiable coverage is `—`. If deduplication cannot be completed, mark counts unverified and deliver a bounded interim report, without complete-count formulas, false zeroes or completion claims.
   - If valuations exist, verify units and document/family scope; do not assume batch capability or five-dimensional scores.

## Step 4 — Write individual technical descriptions

Use actual claims/descriptions from `fetch_patent` when original-text verification is needed; abstracts and summaries are not claim-scope interpretation.

Below every title, add one italic technical sentence, normally 20–50 English words or 12–60 Chinese characters (use comparable information density for other requested languages). Never omit it or use generic filler. It must include:

1. Protected object: specific structure, mechanism or system level.
2. Technical feature: concrete operating principle/construction, e.g. gravity, density difference, membrane separation or grid topology.
3. Technical relevance: role in the area's strength, commercialization scenario or certification step.

Read `references/description-writing.md` before drafting for templates, layer-specific examples and prohibited claims.

## Step 5 — Comparative assessment

1. Compare: Technology area | Strategic role | Core representative families | Patent date span.
2. Create evidence-based conclusion cards, e.g. most active area over the last three application years, competitive benchmarks from highly cited foundational patents, and product-family signals from families directly linked to models.
3. Anchor every conclusion in specific patent numbers or family names; avoid generalities.

## Step 6 — Generate HTML

1. Read/reuse `assets/report_template.html`. Materialize it into the task's `reports/` folder if supported, otherwise copy/edit it with available tools.
2. Fill its structure using native patch or incremental writing tools. Localize fixed labels for the requested output language while preserving sections, columns and styles. Do not create a temporary Python/JavaScript program embedding the entire HTML merely to generate the report. Verify all placeholders are replaced and each patent row matches its header cell count.
3. Save `reports/{company_slug}_patent_report.html`, unless the task specifies another output directory.
4. Fixed order: header → company introduction → search baseline → confirmed number of technology sections → comparative assessment → search notes → footer.
5. Deliver a host-supported clickable file link or actual returned artifact handle plus a section-structure table; never invent a handle.

## Guardrails

- Source counts from actual current responses or explicitly defined calculations over those records, never guesses or merged cross-query totals.
- Copy publication numbers, publication dates and legal status from responses; missing values are `—`, never blank/guessed. Citation counts are not default table fields unless requested.
- Use complete traceable URLs returned by tools, never constructed links. Without a URL, show the number and “Details link unavailable.”
- State that technical descriptions are assessments, not conclusions about claim scope.
- Company certifications/milestones/specifications need sources and dates. Label unverified user assertions “According to user materials; not independently verified.” Patent disclosure does not prove product launch/certification.
- Preserve the user's removal of any chart/section across revisions.
- Use “simple-family deduplication” in reports; do not use the label `INPADOC`.
- Ten representatives is a cap, not a completion threshold. If fewer eligible families remain after expansion, list the actual number, even one. Never lower relevance, borrow across areas, broaden assignees, list siblings or hide an area to pad results.
- For 0–4 eligible families, perform the three expansion tiers, then report honestly without returning to Gate A merely because the count is low. Retain zero-result sections and explain evidence gaps; return to Gate A only to change confirmed areas/scope.
- Retain value and coverage columns even if entirely missing. Missing tools/data mean `—` with reasons; PCT-stage records are not zero-valued.
- Label values as simple-family level only when the actual source confirms that scope. Equal values do not prove family identity.
- Never rank/select solely by valuation. Family size may inflate market-related value without technical influence. Relevance is the entry criterion; use available citations, rights status, family coverage and text for disclosed qualitative value assessment when monetary data is absent. Do not convert these to money or invented scores.
- Below each table disclose all five counts, marking unknowns `—` with reasons. Limit family counts to retrieved samples unless all results were fetched; disclose expansion and outcomes when fewer than ten are eligible.
