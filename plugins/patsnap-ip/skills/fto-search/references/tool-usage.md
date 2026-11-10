# Tool usage

Read before first/relevant calls. Runtime definitions govern complete parameters, enums, defaults and return types. Proposal preparation, sample metrics, user selection, interpretation and report files are local work, never fabricated receipts.

## Receipts and handoffs

- Save full credential-free requests/responses. Exceptions, `isError=true` and explicit business failures are not empty collections.
- Read business payload from `structuredContent` when present; otherwise parse text only if exactly one unambiguous JSON result exists. Unknown wrappers/conflicting results stop dependencies; do not recursively guess fields or assume a fixed `result` wrapper.
- Check actual types. Missing is not zero, null is not an empty list, numeric strings are not automatically counts. Preserve official objects; save presentation summaries/local fields separately.
- Open-object outputs do not guarantee every documented field. Disclose missing dependencies; structural validity still requires scope/identity/completeness checks.

## Synchronous analysis and traceable features

Read the [public three-tool contract](../../../references/analysis-tools.md) first. Use purpose="fto", proposal text/attachments and verified patents lists for screening and CC. Freeze proposal versions and candidate identities. Do not pass result IDs, feature arrays or legacy material objects downstream. The service extracts features internally and may reuse a shared cache for equivalent input; this does not establish that every upstream feature was adopted. Verify the actual response.

feature_extract business data is data.items[].data={subject,features,warnings}. Preserve feature_id/text/importance/evidence. For text, verify evidence source/quote and actual location; image description is model interpretation, not a verbatim quote. Complete downloads may contain finer evidence: inspect actual fields without inventing offsets. Keep local feature tables, search terms and review records separate.

result_id identifies evidence and complete JSON downloads only; it is neither a polling endpoint nor downstream input. Check status, per-object errors, every judgment and coverage. Truncation, missing items or unclear state stops dependent work. Explicit server timeout does not imply background continuation; client timeout does not prove the server stopped. Save existing results and define redo scope before retrying to avoid whole-batch duplication.

Attachments require authorized readable HTTP(S) URLs, not local paths. Text or attachments must be nonempty and describe the same proposal. Freeze attachment order/version. Retrieval/image interpretation failures are gaps, not absent features.

Expand keywords locally; build_patent_boolean_query does not supply an independent synonym list or recall metric. Deployment selects generated language; preserve original receipts and convert local reports to the requested output language. Do not pass language or confuse generation language with search jurisdictions/languages.

## Search, query checking and metadata

Keep complete technical concepts and necessary qualifiers in topic keywords, not broad independently retrievable component words. Semantic and keyword routes are independent; semantic_query does not necessarily constrain keyword hits. Without an explicit language plan, prepare equivalent Chinese/English/Japanese expressions as current tool requirements indicate; honor explicit scope and disclose gaps. Use supported semantic/keyword strategies for ordinary topics and verified Boolean grouping for strict intersections.

- Boolean execution/count check: `search_patent(search_strategy=["boolean"], boolean_query=Q, collapse_family=False, limit=1, offset=0)`. Boolean is exclusive: no semantic/keyword/filters/domain/domain_filters. All scope must be in the verified full query.
- Other strategies bind semantic→semantic_query, keyword→keywords, filter→nonempty filters/domain_filters. Omit parameters for unselected strategies. Fixed scope must be equivalent. Call `describe_search_capability` before specialized domains and use declared domains/fields only. Even structured-only queries need a supported strategy.
- `data.total_hits` is available total hits; returned_count is returned count; docs is the actual visible set. None equals Screening processed count. Respect actual pagination limits; truncation/partial failure is not exhaustive coverage.
- `data.docs[].id` is an internal document ID; pn may be an array, requiring publication verification. Do not merge countries or publication/grant versions merely by family. Publication counts explicitly disable family collapse.
- Search snippets are not complete claims/descriptions; main IPC does not prove no other classification. Verify identity/title/assignee/text with fetch_patent. Save display metadata separately and retain unknown rows.
- `get_standard_assignee_name` disambiguates assignees; `get_corptree_hierarchy` gives selected company/direct parent/root. company_id and ans_id differ; this is not a complete subsidiary list. For explicitly requested group searches with verified identity, current Boolean TREE@ guidance may apply, without claiming the company-tree tool returned all subsidiaries.

`build_patent_boolean_query.data.boolean_query` may be an opaque handle; pass unchanged to Boolean search. `reference_query` is readable, not automatically executable. Do not append conditions or submit handles as bulk_filter patents. Search first, verify actual UUIDs/publication numbers for patents and retain window boundaries. New scope requires rebuilding or an independently supported route; a union is not the intersection of all filters.

Archive local scope checks separately from execution. Search success is not independent syntax certification, auto-repair or scope-protection evidence. Recheck every OR branch, language and scope after edits.

## Text and procedural evidence

`fetch_patent(patent_id=PID, format="json")` normally supplies response.bibliography/claims/description. Resolve PNs to real internal IDs through search and verify publication identity; do not assume patent_id accepts PNs. Request optional relations/media only via declared include values. Check text, identity, language and publication/grant/amended version. Summaries are not complete text; unavailable versions stay pending, never silently replaced with family siblings.

Translate actual originals itemwise locally, labeling provenance and preserving verbatim text/dependencies. `fetch_patent_lifecycle` gives visible legal/procedural events, not full prosecution files; no events does not prove no amendments. Retain missing before/after text/procedural fields as gaps; event titles cannot establish exact changes.

## Screening and selection script

Default: retrieve scoped candidates with search_patent, verify publication identity, then use bulk_filter(input={"purpose": "fto", "text": P, "patents": PNs}). FTO screening checks all claims conservatively and accepts no custom instruction or scope. Record additional local criteria/interpretation separately, never as backend-adopted rules. Only supplied candidates are processed; missing material, model failures and unknowns are not low relevance or evidenced exclusions.

Alternatively provide search={query,jurisdictions,legal_statuses}, exactly one of search or patents. query is a verified actual search expression, not an opaque builder handle. Verify jurisdictions, limits, hits and processed scope. Resolve explicit finite scope or batch plans before limits; do not silently truncate. There is no input.filters or top_k. Apply dates/assignees/IPC/other fields in queries or verified lists, retaining unknown metadata. Both routes enter the same 6.5 choice gate; recommendations do not authorize CC.

Read all candidate judgments, evidence, recommendations and itemwise errors in complete receipts. Recommendations are not all results or low-risk conclusions. Create local normalized records under [screening rules](screening-selection.md), preserving originals. Script input formats are local records, not the MCP output schema.

`scripts/select_cc.py` uses the standard library to prepare catalogues, freeze actual choices and create batches of ten. Fulltext mode checks source/analysis file hashes. Ten is a local convention, not an API limit. The script cannot authenticate human choice, conclusions or complete server-result reading; the operator must verify completion/coverage.

## CC and report handoff

Use purpose="fto", frozen batch identities in patents, and the actual proposal in text/attachments. The service compares independent claims only; all-claim bulk_filter screening does not establish dependent-claim CC. For dependent or particular claims, obtain originals and record local review separately with remaining gaps. Do not use legacy parameters or mix patent text into the proposal to bypass input limits.

The response data={purpose,proposal_features,patents}. proposal_features contains subject/features/warnings; each patent contains patent_id, pn, comparisons or explicit error. Join actual proposal_feature_ids, patent_feature, patent_evidence, comparison_result and reason; for FTO also inspect claim_no, parent_claims, parent_mode and match_type. Associate by identity, never array position. Preserve finer download evidence separately from local additions.

Run frozen batches serially and verify every object, independent-claim limitation and both sides' evidence. identical/possibly_equivalent/questionable/different/unknown are not legal risk grades. Description interpretation, complete translations and four-column tables are local review; instruction, features or result_id cannot write them back to the service. Missing/failure is not different, low risk or zero.

Generate the six-part report locally with the [template](../assets/report-template.md), actual queries, all adopted objects' results and local reviews. Distinguish independent-claim CC, local dependent-claim review and unassessed scope. Track file creation, readback and business completion separately; deliver existing files only.
