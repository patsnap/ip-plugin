# Tool usage

Runtime definitions govern full parameters, types, defaults, pagination and response structures. These notes retain consequential handoffs, parameter rules and evidence meanings.

## Search and evidence

Keep complete technical concepts/qualifiers in keywords, not broad independent component terms. Semantic and keyword routes are independent; semantic_query does not necessarily constrain keyword hits. Without explicit language scope, prepare equivalent Chinese/English/Japanese expressions as current tool requirements indicate. Honor established languages and disclose gaps. Use supported semantic/keyword routes for ordinary topics, verified Boolean grouping for strict intersections.

- search_patent searches patents; use build_patent_boolean_query only to construct from natural-language intent. Existing executable queries go directly to search. data.reference_query is readable; pass data.boolean_query unchanged without decoding/rebuilding references.
- Boolean uses search_strategy=["boolean"] and boolean_query exclusively, without other strategies/filters/domains. Other strategies bind their declared parameters. Literature does not use patent Boolean parameters. Verify specialized fields through describe_search_capability first.
- search_patent data.docs[].id can feed fetch_patent. Request relations/media only for needed family/citation/image evidence. Search text is a snippet/abstract; actual claims/descriptions support verification. Technical summaries are not originals and media links are not read images.
- search_literature data.docs[].id becomes fetch_literature.paper_id. Bibliography/abstract is not full article text.
- fetch_patent_lifecycle supplies legal records. Simple status/empty results cannot establish time-specific legal conclusions or absence of all past events. Verify actual records; missing stays pending.
- Disambiguate with get_standard_assignee_name; use get_corptree_hierarchy only for needed relationships. Check company/assignee matches separately. resolved may include alternatives; ambiguous never defaults to first. company_id is for relationships, confirmed ans_id/direct ans_ids for patent-assignee filters. Do not interchange IDs. Relationships are not a full group tree, do not automatically expand identity scope, and patent_signal is not search total.

## Scope and counts

- data.total_hits is query hits; data.returned_count is page count; matched_total is a local report mapping. Do not sum hits across queries/pages. Deduplicate merged details by real document identity and disclose paging-limited samples.
- Publication-level counts explicitly use collapse_family=false. Folding changes both details/totals and is not automatically application-number or simple-family deduplication. Application deduplication requires actual application numbers; simple families require actual fetch_patent relations.simple_family membership with coverage limits.
- Confirm IPC/date/jurisdiction/company scope under business rules; candidate conditions are not user choices. Field references help construct queries but do not prove tool acceptance; retain execution results/errors.
- Use actual returned links tied to document identity. Otherwise show the number and “Link unavailable.” Do not claim online verification without reading content.

## Population statistics and charts

- Use field_analysis for totals/trends/rankings/distributions. Combine requested dimensions for one dataset within runtime group limits; when splitting, preserve query/counting conventions. Use country for geography and authorize_year for grant year.
- source.query takes confirmed natural-language scope or an executable query, not opaque builder references. Check source_resolution.query. Never guess Workspace sources without valid space/directory IDs.
- Read total from source_resolution.matched_count and distribution from response.results[].display_rows or actual buckets; inspect warnings/errors/truncation. Bucket counts/sums are not deduplicated patent totals.
- Multiple classes/assignees overlap; do not present them as mutually exclusive shares. Technical themes differ from effects/custom branches. If a dimension is unsupported, retain the report section with a limitation or classify retrieved records locally as a sample. For 20-year trends verify actual years/date bounds; missing years are not automatically zero.

## Missing capabilities/evidence

These patent tools do not supply market size, policy/standards originals or monetary valuations. Use user material/available web sources with source/version/date; otherwise mark unavailable. Qualitative technical/legal/market assessment may use existing evidence, but no invented dollar values, five-axis scores, TRL evidence or current standard clauses. General industry knowledge supports general principles, not current company facts or document existence.

Prefer local HTML resources for offline sharing. If original figures are unavailable, create SVG only from read text, labeled “Analytical illustration, not an original patent drawing.” Links do not verify image content. Tool availability does not expand tasks; risk/design-around/innovation require concrete evidence and relevant user decisions, not additional analyses as substitutes. Continue bounded analysis with existing material when tools are unavailable; samples/frameworks/pending evidence are not completed exhaustive searches.

## Novelty analysis handoffs

Read the [public three-tool contract](../../../references/analysis-tools.md). P is the real proposal original; PNs/PN_selected are publication-verified patent UUIDs/publication numbers. This is the patent chain; check each complete response before its dependent call:

```python
feature_extract(input={"purpose": "novelty", "text": P})
bulk_filter(input={"purpose": "novelty", "text": P, "patents": PNs})
claim_chart(input={"purpose": "novelty", "text": P, "patents": PN_selected})
```

Novelty Screening retains full-text technical relevance, including partial-feature matches; it does not require every feature or use low citations as exclusion. Compare each patent's disclosure against proposal features, description quotes and differences. Do not combine multiple documents into one complete disclosure. Preserve unknowns, failures and evidenced exclusions separately. Three-to-five report highlights do not limit assessed objects to three-to-five.

feature_extract data.items[].data contains subject/features/warnings with feature_id/text/importance/evidence. Text requires source/quote and actual locations; image description is model interpretation, not verbatim evidence. claim_chart data contains purpose/proposal_features/patents; verify actual comparisons by patent identity. Reconcile upstream feature tables by source/text, without assuming IDs are stable across calls or supplied features are forcibly reused. Keep finer download evidence and local knowledge states separate; never invent locations.

There are no documents, reference, features, mode, scope, language, instruction, filters or top_k parameters, and no result_id/collection handoff. Submit the adopted proposal version and verified candidates each time. Internal extraction/cache does not establish adoption of extra local interpretation. Apply custom conditions in search or local review, not as instructions disguised as proposal facts.

### Preliminary FTO

For chapter 5, verify actual implementation, markets/date, status and applicable texts, then:

```python
claim_chart(input={"purpose": "fto", "text": P_impl, "patents": PN_patents})
```

FTO CC compares independent claims only; FTO bulk_filter Screening checks all claims. Novelty disclosure or proposal features are not claim-coverage analysis, and all_claims cannot be requested publicly. Obtain originals for separate local dependent/particular-claim review with explicit gaps. Tool labels do not directly establish legal risk; insufficient evidence is not low risk.

### Articles and project material

Continue obtaining articles with search_literature/fetch_literature and reading genuine project sources. The public interfaces provide no literature or custom candidate-text input. Screen and compare articles/projects locally against the same proposal features, preserving `proposal feature | document/version | quote/location | disclosed/different/unknown | review provenance`. Retain these report sections; do not label local analysis as MCP receipts or mix article/patent originals into proposal facts to bypass limits. Abstract-only work states that scope; missing mentions remain unknown.

### Synchronous results and recovery

Save full requests/receipts, actual result_id, proposal/document versions and provenance. result_id identifies evidence/downloads only, not downstream input or a polling endpoint. Check completed/partial/failed, all judgments, errors and object coverage; read actual download_url for complete JSON when needed. download_error records a separate publishing gap: analysis completion does not establish successful download delivery.

Deployment selects generated language: English in prod_us, Simplified Chinese elsewhere. Preserve originals and fully convert local delivery into the requested language without language input. Source quotations, jurisdictions and search languages remain independent. At least one of text or authorized readable HTTP(S) attachments must be nonempty and express the same proposal, with attachment order/version preserved.

Truncation, missing items, unclear status or timeouts stop dependent conclusions; independent statistics/evidenced chapters may continue. Explicit server stop does not imply background execution; client timeout alone does not prove stop. Preserve completed/uncompleted objects and define redo scope before recovery. Failures are neither irrelevant nor low risk.
