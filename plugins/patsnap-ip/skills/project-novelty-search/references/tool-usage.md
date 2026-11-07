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

Reuse the same adopted proposal version in Steps 2/3/4 after Step 1 extraction. Local variables: P=actual original proposal, L=supported output language zh-CN/en, D=acquired candidates, F=actual source-verified features, CRITERIA=real screening rules. Do not pass placeholders literally.

```python
feature_extract(input={"documents": [{"type": "text", "text": P}], "mode": "technical", "scope": "full_text", "language": L})
bulk_filter(input={"documents": D, "reference": {"type": "text", "text": P}, "features": F, "instruction": CRITERIA, "scope": "full_text", "language": L})
claim_chart(input={"documents": D_selected, "reference": {"type": "text", "text": P}, "features": F, "mode": "disclosure", "scope": "full_text", "language": L})
```

Verify each actual result before its dependent call; do not assume F/selected objects while upstream work is running. D uses actual patent/literature IDs or sourced complete text. Default documents-based F preserves feature_id/text/source_id/source_quote/source_location and returned relationships/conditions/references. Open outputs require inspection, not assumed paths or invented offsets; summaries cannot replace original quotes.

Result references use real result_id and appropriate collection. features references only verified proposal features; documents/retained_documents require checked identity/scope. If recommendations omit unknowns, use an explicitly verified list rather than blindly forwarding retained_documents.

### Screening, disclosure and claim coverage

Retrieve real materials before documents-based bulk_filter. The purpose-based search/screening route only supports purpose="fto"; novelty/literature/duplication use documents, never queries as material. Criteria address relevance, retention/exclusion evidence and unknowns. Retain partial matches/uncertain key relationships; requiring all features would discard closest prior art. Batch within actual budget/reachable scope, not unlimited expansion.

Do not set top_k to truncate recommendations. Even reused top_k results require all judgments, unknowns/failures. Three-to-five report highlights are not the only objects assessed; citations do not define novelty relevance. Expiry does not disqualify technical disclosure; date/geography restrictions need task/evidence support.

Disclosure asks whether each document discloses proposal features. Record mappings, both quotes, differences/unknowns per document before conditional local novelty opinions. Multi-document teachings require separate analysis, not single-document disclosure. Verify comparison/publication dates before time-eligibility conclusions.

Claim_coverage is chapter 5 preliminary FTO: assessed patents in documents, implementation in reference, explicit all_claims for full coverage. Do not pass proposal F. If explicit features are needed, extract corresponding patent claims in claim mode with dependencies; otherwise omit that optional parameter and verify actual analysis.

```python
claim_chart(input={"documents": D_patents, "reference": {"type": "text", "text": P_impl}, "mode": "claim_coverage", "scope": "all_claims", "language": L})
```

Tool labels identical/possibly equivalent/uncertain/different are not similarity percentages, novelty verdicts or risk grades. Local report opinions need evidence/provenance. Unread originals/missing quotes/unclear versions remain pending. Successful fulltext requests do not prove availability; abstract analysis does not prove no disclosure in fulltext.

### Input branches and evidence

All three tools take input. This workflow uses documents with explicit applicable mode/scope/language/instruction, especially for depth, literature or screening criteria. feature_extract may alternatively use purpose="novelty" with text/attachments; purpose-based claim_chart also needs patents, novelty compares descriptions and fto all claims. Attachments must be authorized readable HTTP(S) URLs, not local paths; text or attachments must be nonempty and ordered/versioned.

Purpose-based evidence uses source/quote with actual page/section for text and source/description for images. Image description is model interpretation, not a verbatim quote. Explicit downstream features must satisfy the receiver schema; evidence-only arrays cannot be passed unchanged or supplemented with invented provenance/offsets. Verified result references may be used with actual adopted feature/evidence checks. Without qualified features/references, stop dependencies rather than silently omit features or mix versions.

### Synchronous results and recovery

Save tool/full request/actual result_id/proposal-document versions/provenance separately. result_id is not a polling endpoint; read actual download_url for complete JSON when needed. Check state/all judgments/per-object errors/coverage; recommendations are not complete processing. Truncation/missing/unclear status stops dependent conclusions while independent statistics/evidenced chapters may continue.

Explicit server timeout does not imply background continuation; client timeout alone does not prove server stop. Preserve completed/uncompleted scope and check evidence/redo targets before retry to avoid full-batch duplication. Keep original receipts/local dispositions/report judgments separate. Failures are not irrelevant or low risk.
