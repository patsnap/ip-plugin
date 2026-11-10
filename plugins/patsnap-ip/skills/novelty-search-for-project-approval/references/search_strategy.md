# Search strategy

Covers patents, nonpatent evidence and project duplication. Source-marker ranges are defined in SKILL.md.

## 1. Patent search

### 1.1 Discovery and query construction

Discover actual search/statistics capabilities and inspect schemas. Use search_patent for records and field_analysis for population aggregates. Complete Boolean expressions use boolean_query with search_strategy=["boolean"], with assignee/geography/date restrictions inside the query and no mixed filters/strategies. Express equivalent scope/counting in field_analysis's own schema.

Build from actual verified Step 1 features, user keywords and confirmed classifications, retaining feature-term mappings. Conceptual class-assisted route: `(term1 OR term2 …) AND (class1 OR class2 …)`. Include appropriate Chinese/English expressions and distinguish synonyms/broader/narrower terms. Verify class candidates from technical material/actual records; users need not know IPC and guesses are not a confirmed sole filter.

Also create an independent topic/mechanism route without the same class restriction for cross-domain expressions. Record route scope, added relevant records and remaining feature gaps. Deduplicate with provenance; do not sum counts. If classes are unresolved, start with supported topic search.

### 1.2 Dimensions

Use one executable Q = class-assisted OR topic/mechanism route, or topic-only when classes are unresolved. Aggregate the union once, not sums of separate totals.

| Dimension | Scope / route | Data | Nature |
|---|---|---|---|
| Global total/trend | Q | Total and 20-year trend | Population aggregate |
| Assignees | Q by assignee | Top 20 | Population aggregate |
| Classes | Q by IPC/CPC or theme level 2/3 | Overlapping class distribution | Population aggregate, not exclusive shares |
| Custom branches/effects | Annotate retrieved verified records | Project branches/effect matrix | Explicit sample |
| China/overseas | Q by country | Geography | Population aggregate |
| Highly cited | search_patent Q sorted by supported citation field | 3–5 records | Retrieved records, not aggregate or closest-prior-art proof |
| Competitor | Q plus confirmed assignee | Portfolio | Population aggregate |

Combine Q's required aggregate dimensions in one field_analysis call within runtime limits. It has no effect dimension; level-1 themes are disciplines, not project branches. Use local sample annotation for custom branches. Fetch actual core-patent details as needed; missing aggregation means gaps, never extrapolated totals.

### 1.3 Pagination and analysis

Start research-depth search with limit=20 and supported sort/offset. Continue within runtime limits where relevant evidence remains; change search angles to cover gaps rather than infinite paging. Local matched_total maps actual data.total_hits, page count maps data.returned_count, aggregate total maps source_resolution.matched_count. Missing is not zero and local names are not API parameters.

After retrieval, run bulk_filter then selected claim_chart purpose="novelty" comparison under [analysis handoffs](tool-usage.md#novelty-analysis-handoffs). Citation sorting supplements, not replaces, relevance. Save `candidate/version | query/scope | judgment/evidence | retained/evidenced exclusion/unknown/failed | detailed-comparison inclusion and reason`. Abstract-insufficient relationships remain pending; partial-feature relevance may qualify. Read all judgments before choosing 3–5 highlights and keep other relevant indexes/gaps; recommendations are not all results; the public request accepts no top_k.

For each document/feature bind quotes/locations/disclosure/differences/unknowns and dates. No cross-document single-disclosure mosaic. FTO status/claims are separately verified.

### 1.4 Records

Every result needs [S#], query/date/database/sample size and actual feature/Screening/comparison request-result references/states. Distinguish total from returned sample.

## 2. Nonpatent evidence

Articles: use search_literature's supported semantic/keyword/filter parameters, not patent Boolean syntax. Explore hotspots/breakthroughs and 5–15 highly cited articles where available. Recent trends focus on 3–5 years; disclosure comparisons must not discard earlier evidence by that window. Search through PatSnap and give actual article URLs; fetch details by actual id as paper_id. If unavailable in the literature database, retain a genuine DOI with that limitation, never invent links.

Industry reports: use user/available web material, extracting size/growth/players/policy with source/date/conventions. Retain unavailable sections as gaps. URLs are not read text or independent verification; record actual read coverage.

Standards: verify original/version/effective information from official or supplied sources. Memory/article citations cannot establish current status, clauses or mandatory effect. Without originals, state not independently verified and identify gaps.

## 3. Duplication

Search identified client_org patents by assignee plus project terms and articles by organization. Use purpose="novelty" bulk_filter/claim_chart for patents, and locally screen/compare articles and project records against the same proposal features with source-text evidence. Reuse valid same-version earlier results. Article evidence must distinguish fulltext/abstracts; missing text limits conclusions.

Technical similarity: High=same core route, Medium=some technical overlap, Low=same field only. Assess duplicate-project risk with specific differences and clearly flag highly similar outputs. Public patents/articles/projects and internal supplied lists have separate coverage; public search is not exhaustive internal review.

## 4. Search-strategy appendix

Mandatory report-end table; expressions below are templates requiring current field verification and actual execution records, not prevalidated queries:

| Dimension | Query | Counting method | Actual hits | Data nature | Source |
|---|---|---|---|---|---|
| Class-assisted | TAC:(term1 OR term2) AND IPC:(XXX OR YYY) | Population aggregate | {{actual}} | Population, if obtained | [S1] |
| Topic supplement | TAC:((object terms) AND (mechanism/relationship terms)) | Population aggregate | {{actual}} | Population, if obtained | [S2] |
| Global Q | (class route) OR (topic route) | Single union query | {{actual_union_not_row_sum}} | Population, if obtained | [S3] |
| China | Q AND COUNTRY:(CN) | Population aggregate | {{actual}} | Population, if obtained | [S4] |
| Competitor | Q AND ANCS:(confirmed_standard_name) | Population aggregate | {{actual}} | Population, if obtained | [S5] |
| Organization duplication | Q AND ANCS:(confirmed_client_name) | Population aggregate | {{actual}} | Population, if obtained | [S200] |

ANCS uses a verified standard name from get_standard_assignee_name; unresolved names use ANC with an explanation where supported. If classes remain unknown, omit that route and use topic-only Q.

Supplementary table: databases/channels (PatSnap patents/literature; actual industry/standard sources and read coverage), counting method (field_analysis, with missing metrics explicit), search date, and actual population/sample nature. Do not copy “population” for unavailable/sampled data.

## 5. Detailed analytical methods

Before the search appendix, include A.1 navigation (decomposition→queries→population data→competition→routes→opportunities), A.2 applicable maturity scale/evidence, A.3 verified technology-value indicators, A.4 preliminary FTO scope/claims/risk/limits, A.5 cross-source market checks and A.6 patent/article/project duplication. Refer to report_structure.md for standard attribution and verification requirements; do not assume unverified TRL/indicator structures.

## 6. Data quality

Report search failures honestly; web search does not replace patent-database execution. Market data needs source/year. Never present returned sample size as total.
