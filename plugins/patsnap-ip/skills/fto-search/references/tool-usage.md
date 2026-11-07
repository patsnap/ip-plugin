# Tool usage

Read before first/relevant calls. Runtime definitions govern complete parameters, enums, defaults and return types. Proposal preparation, sample metrics, user selection, interpretation and report files are local work, never fabricated receipts.

## Receipts and handoffs

- Save full credential-free requests/responses. Exceptions, `isError=true` and explicit business failures are not empty collections.
- Read business payload from `structuredContent` when present; otherwise parse text only if exactly one unambiguous JSON result exists. Unknown wrappers/conflicting results stop dependencies; do not recursively guess fields or assume a fixed `result` wrapper.
- Check actual types. Missing is not zero, null is not an empty list, numeric strings are not automatically counts. Preserve official objects; save presentation summaries/local fields separately.
- Open-object outputs do not guarantee every documented field. Disclose missing dependencies; structural validity still requires scope/identity/completeness checks.

## Synchronous analysis and traceable features

`feature_extract`, `bulk_filter`, `claim_chart` receive business data in `input` and return synchronously.

Default to `documents`, explicitly setting applicable `mode`, `scope`, `language` and `instruction`. Purpose-based input may use `purpose="fto"` with text/attachments and, for comparison, patents. Follow each declared form; use documents when explicit depth/language/interpretation is needed and verify actual depth.

Check actual state, per-object errors, coverage and all judgments; read complete JSON at actual `download_url` if necessary. `result_id` identifies evidence/downstream references, not a polling endpoint. Truncated/missing/unclear results stop dependencies. Explicit server timeout does not imply continued background work; client timeout alone does not prove the server stopped. Save completed/uncompleted objects; check evidence and redo scope before retrying to avoid entire-batch duplication.

Documents contain actual patent/literature identities or full `type="text"` material; reference is one material object. Reuse results with `{"result_id":actual_id,"collection":actual_collection}`: documents or verified retained_documents for materials, features for features. Check identity/version/completion/coverage before reuse. Recommended collections do not authorize all/partial CC. Failed references stop handoff; complete verifiable material may support a separately recorded explicit-document request, never fabricated IDs or unread results.

Extraction modes: search for retrieval concepts; technical for decomposition; claim for limitations/dependencies. Check actual evidence shape:

- Document-based features retain feature_id, text, source_id, source_quote, source_location and returned claim dependencies.
- Purpose-based evidence requires source, quote and actual page/section checks. Image descriptions are model interpretation, not verbatim text. Freeze attachment order for provenance; do not invent quotes/offsets.
- Explicit bulk_filter/claim_chart.features must satisfy the receiving schema; evidence-only arrays cannot be passed unchanged. Verified result_id collection references may be used, checking actual adopted features/evidence. Without qualified features/references, stop rather than silently discard features.

Store local locations separately from official evidence. Mismatched quotes remain pending; adjacent positions do not establish identity. Attachments require authorized readable HTTP(S) URLs, not local paths; text or attachments must be nonempty. Failed attachment/image interpretation leaves affected features pending, not absent.

For claim_coverage, features belong to patent claims in documents; for disclosure, they belong to the technical proposal in reference. Customer search features are not assessed claim limitations. Use real originals, explicit scope/instruction and check receipts; submission does not prove requirements were met.

Expand keywords locally with feature/term provenance. The query builder takes complete intent, not independent synonym lists or recall metrics. `language` supports zh-CN/en for analysis output and does not change jurisdictions/search-language coverage.

## Search, query checking and metadata

Keep complete technical concepts and necessary qualifiers in topic keywords, not broad independently retrievable component words. Semantic and keyword routes are independent; semantic_query does not necessarily constrain keyword hits. Without an explicit language plan, prepare equivalent Chinese/English/Japanese expressions as current tool requirements indicate; honor explicit scope and disclose gaps. Use supported semantic/keyword strategies for ordinary topics and verified Boolean grouping for strict intersections.

- Boolean execution/count check: `search_patent(search_strategy=["boolean"], boolean_query=Q, collapse_family=False, limit=1, offset=0)`. Boolean is exclusive: no semantic/keyword/filters/domain/domain_filters. All scope must be in the verified full query.
- Other strategies bind semantic→semantic_query, keyword→keywords, filter→nonempty filters/domain_filters. Omit parameters for unselected strategies. Fixed scope must be equivalent. Call `describe_search_capability` before specialized domains and use declared domains/fields only. Even structured-only queries need a supported strategy.
- `data.total_hits` is available total hits; returned_count is returned count; docs is the actual visible set. None equals Screening processed count. Respect actual pagination limits; truncation/partial failure is not exhaustive coverage.
- `data.docs[].id` is an internal document ID; pn may be an array, requiring publication verification. Do not merge countries or publication/grant versions merely by family. Publication counts explicitly disable family collapse.
- Search snippets are not complete claims/descriptions; main IPC does not prove no other classification. Verify identity/title/assignee/text with fetch_patent. Save display metadata separately and retain unknown rows.
- `get_standard_assignee_name` disambiguates assignees; `get_corptree_hierarchy` gives selected company/direct parent/root. company_id and ans_id differ; this is not a complete subsidiary list. For explicitly requested group searches with verified identity, current Boolean TREE@ guidance may apply, without claiming the company-tree tool returned all subsidiaries.

`build_patent_boolean_query.data.boolean_query` may be an opaque handle; pass unchanged to Boolean search. `reference_query` is readable, not automatically executable. Do not append conditions or submit handles as bulk_filter documents. Search first, verify material and retain window boundaries. New scope requires rebuilding or an independently supported route; a union is not the intersection of all filters.

Archive local scope checks separately from execution. Search success is not independent syntax certification, auto-repair or scope-protection evidence. Recheck every OR branch, language and scope after edits.

## Text and procedural evidence

`fetch_patent(patent_id=PID, format="json")` normally supplies response.bibliography/claims/description. Resolve PNs to real internal IDs through search and verify publication identity; do not assume patent_id accepts PNs. Request optional relations/media only via declared include values. Check text, identity, language and publication/grant/amended version. Summaries are not complete text; unavailable versions stay pending, never silently replaced with family siblings.

Translate actual originals itemwise locally, labeling provenance and preserving verbatim text/dependencies. `fetch_patent_lifecycle` gives visible legal/procedural events, not full prosecution files; no events does not prove no amendments. Retain missing before/after text/procedural fields as gaps; event titles cannot establish exact changes.

## Screening and selection script

Default: retrieve actual scoped materials with search, then bulk_filter.documents with explicit instruction, customer reference and scope="all_claims". Abstract scope is only for explicit quick exploration. This branch analyzes supplied material only; absent material/model failures are not low relevance/evidenced exclusion.

Purpose-based search/screening uses purpose="fto", proposal in text/attachments, and exactly one candidate source: search or patents. search.query is search input, not documents. Before using this route verify syntax, actual jurisdictions, server limits and analysis depth. Do not assume opaque handles or exhaustive retrieval. Resolve executable scope/batch plans before limits; preserve hits, processed objects, all judgments and gaps, then use the same 6.5 strategy gate.

input.filters may constrain authorities, legal status and publication dates under its own declared fields/formats, never copied from search_patent.filters. Apply assignee/IPC/other scope in search or verified local lists. Retain missing metadata, exclusion evidence, unknowns and unprocessed objects.

top_k limits recommendations, not the obligation to read all judgments; this workflow sets no recommendation cap. Recommendations are neither full results nor risk conclusions. retained_documents references require complete reading, verified scope and appropriate purpose; they do not replace user choice.

Do not assume a fixed result wrapper or `{patent_id,pn}` array. Reconcile full responses with submissions and create clearly local normalized records under [screening rules](screening-selection.md), leaving originals unchanged. The script checks identities/source files/evidence locations; unknowns remain and failures block freezing.

`scripts/select_cc.py` uses the standard library to prepare catalogues, freeze actual choices and create batches of ten. Fulltext mode checks source/analysis file hashes. Ten is a local convention, not an API limit. The script cannot authenticate human choice, conclusions or complete server-result reading; the operator must verify completion/coverage.

## CC and report handoff

Use input.mode="claim_coverage", batch patents in documents, actual proposal in reference, explicit scope="all_claims". Disclosure asks whether documents disclose reference features; its direction/conclusion is different and cannot determine claim coverage.

Run frozen batches serially and check completion, documents, claims/features, both sides' evidence and coverage. Instruction expresses scope/evidence/interpretation requirements, not completed legal judgment. Local description analysis/four-column views are not raw tool results. Actual patent text belongs in patent material, never mixed into reference as product facts.

Tool judgments distinguish identical/possibly equivalent/uncertain/different; they do not supply a complete legal-risk conclusion. Do not assume risk levels, report-inclusion flags, scores or fixed result arrays. Follow [CC rules](claim-chart.md) for complete originals/dependencies/local review. Missing/failure is not different, low risk or zero. Any risk summary is a conditional local opinion, separate from tool judgment.

Generate reports locally using the [template](../assets/report-template.md), actual queries, all adopted objects' results and review records. Track file creation, readback verification and business completion separately; deliver existing files only.
