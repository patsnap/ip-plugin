---
name: novelty-search
description: Conduct lightweight novelty searches for technical proposals, invention disclosures or patent text, retrieve prior art, compare individual features, assess novelty and inventive step preliminarily, and export HTML. Use for pre-filing novelty searches and rapid prior-art screening. Excludes FTO, exhaustive invalidity evidence searches, quality reviews of existing reports and final legal opinions.
---

# Technical-proposal novelty search

Use MCP tools for seven steps: 1. Summarize the proposal → 2. Extract technical features → 3. Create search elements → 4. Retrieve across routes → 5. Select candidates → 6. Compare features → 7. Assess and export the report.

## Applicability

**Objective:** Pre-filing novelty searches or rapid prior-art screening for a technical proposal. Check whether its features are disclosed in actually retrieved documents and provide a preliminary novelty/inventive-step assessment.

**Input and delivery:** A technical proposal, invention disclosure or patent text used as the technical subject. Obtain `TECH_TEXT` under Startup. Deliver features, search records, candidates, per-feature comparisons, preliminary assessment, improvement suggestions and HTML.

**Limits:** Conclusions cover only actual searches and completed comparisons; they do not guarantee grant. Do not perform FTO infringement analysis, exhaustive invalidity evidence searches, existing-report quality reviews or final legal opinions.

## Startup

Obtain the proposal text as **`TECH_TEXT`**:

- If the user supplied technical text, use it directly.
- For “start novelty search with case1” (or case2/case3), read all of `examples/case1.txt` (or the corresponding file).
- Otherwise ask as follows and wait:

Please provide the technical proposal to search. One proposal of approximately 200–500 characters is recommended. You may also start with an example:

- case1: a humanoid robot leg power structure with a stride drive unit, left thigh and right thigh…
- case2: a telephone with image recognition, including a telephone and connected camera…
- case3: tooling and a method for machining tubular workpieces, including two clamping end plugs and at least two supports…

Enter Step 1 only after `TECH_TEXT` is nonempty. Example mappings: case1 → `examples/case1.txt`; case2 → `examples/case2.txt`; case3 → `examples/case3.txt`.

Set `WORKFLOW_STATE.language` to `"EN"` by default for this edition, or `"CN"` when the user explicitly requests Chinese. An explicit requested report language takes precedence. Every later language-sensitive choice, including branding and authored report copy, reads this field rather than inferring language anew from surrounding conversation.

All authored user-visible headings, tables, fallback notices, limitations, conclusions, reviews and suggestions must follow `WORKFLOW_STATE.language`. Preserve original retrieved patent/article/web titles and quotations. For multilingual objects such as `{"CN":"...","EN":"..."}` or parallel fields, prefer the adopted output language, then another language or the first nonempty value. Search language and jurisdictions remain independent of delivery language.

## Tools

Use the configured patent and literature tools. Silently check runtime definitions before execution; runtime schemas govern complete parameters, pagination and responses. Read the [public three-tool contract](references/analysis-tools.md) before the first extraction or comparison.

| Step | Tool or local operation | Purpose |
| --- | --- | --- |
| 1 | Local synthesis from user text | Summarize with source support |
| 2 | `feature_extract`, `purpose="novelty"` | Extract features and evidence |
| 3 | Local search-element preparation | Terms/synonyms from features; verify classification codes |
| 4.1 | `search_patent`, semantic strategy | Semantic patent search |
| 4.2 | `build_patent_boolean_query` → `search_patent`, Boolean strategy | Three progressive query/search rounds |
| 4.3 | `search_literature`, optionally `fetch_literature` | Article search and abstract verification |
| 4.4 | No web-search tool in the current service | Retain the section; disclose nonexecution and gaps |
| 5 | `scripts/merge_candidates.py` | Deterministic semantic/Boolean fusion |
| 6 | `claim_chart`, `purpose="novelty"`; optionally `fetch_patent` | Feature disclosure comparison and source verification |
| 7 | Sourced local analysis + `scripts/render_html_report.py` | Preliminary assessment, suggestions and HTML |

`TASK_ID`, `language`, `round_no`, `summary_result` and similar fields are local workflow fields, not MCP request parameters. Extraction/comparison uses only `input={purpose,text,attachments?,patents?}`. Always use the same-version actual proposal, not its summary. Do not send `task_id/data` wrappers, `language`, `features`, `result_id`, `documents`, `mode` or `scope`. Convert delivery language locally, preserving quotations.

Read the complete response from `structuredContent` or one uniquely parseable JSON text payload. For search, check `status=success/error` and `error_message`; for analysis, check `status=completed/partial/failed`, `errors` and itemwise errors. Preserve originals, requests, actual queries and full downloads. Record download and business failures separately. Do not save a truncated conversational preview as the response.

[Tool usage](references/tool-usage.md) defines field mappings and script calls. `scripts/adapt_mcp.py` converts complete responses without remote calls. Unknown wrappers or missing required fields fail rather than guessing structures. Save originals in `raw_results` before writing adapted report fields, distinguishing service facts from local authorship.

## State

Pass structured data between steps only through `WORKFLOW_STATE`, not conversational memory. After each step write `<CWD>/.novelty_search/<TASK_ID>/workflow_state.json`; if unwritable, use `/tmp/novelty_search/<TASK_ID>/workflow_state.json`.

Save machine-readable data directly consumable by later steps. User-facing summaries and judgment overviews cannot replace original tool objects. Store local analysis in separate fields with provenance.

Preserve complete MCP structured results. `Top30`, `patents[:30]`, `results[:30]` and similar slices are display-only: never write them as the stored result or pass them downstream. If the agent framework truncates a response/raw JSON preview, obtain the complete structured result again or stop and explain that state completeness cannot be guaranteed.

Save originals in `raw_results.<step_id>` and complete adapted lists in their business fields. Summaries, search elements and reviews carry `source="local_analysis"`. Top50 `candidate_patents` and Step 6 Top5 are workflow selections; original retrieval lists remain complete.

Use the bundled `scripts/workflow_state.py` for state writes, not REPL, temporary scripts or hand-built JSON overwrites:

```bash
python3 <SKILL_DIR>/scripts/workflow_state.py init <STATE_PATH>/workflow_state.json --task-id <TASK_ID> --text "<TECH_TEXT>" --language <CN|EN>
# Prefer a UTF-8 file for multiline text or special characters:
python3 <SKILL_DIR>/scripts/workflow_state.py init <STATE_PATH>/workflow_state.json --task-id <TASK_ID> --text-file <TECH_TEXT_FILE> --language <CN|EN>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json summary_result <STEP_RESULT_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json search_results.semantic <STEP_RESULT_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json candidate_patents <STEP_RESULT_JSON>
```

`init` accepts `--text` or `--text-file`; never interpolate unescaped user text into shell commands. `set` takes a dotted field path and a JSON file path; it parses objects/arrays rather than storing JSON strings. After each MCP call, save the complete original and adaptation separately as JSON, then use `set`. These files must not contain display-truncated, reordered or summarized tool results.

Minimum state:

```json
{
  "task_id": "<TASK_ID>", "tech_text": "<TECH_TEXT>", "language": "EN",
  "summary_result": {}, "feature_extract_result": [], "keywords_extract_result": [],
  "search_results": {"semantic": [], "boolean": [], "paper": [], "website": []},
  "candidate_patents": [], "feature_comparison_result": {"final_res": []},
  "novelty_review_with_suggestions_result": {}, "raw_results": {},
  "search_queries": {}, "step_durations_seconds": {}, "failed_searches": []
}
```

After 4.2, `search_results.boolean` is a three-round array:

```json
[{
  "round_no": 1,
  "query": {"query_no": "BQ1", "query": "<actual reference expression>", "boolean_query": "<actual executable reference>", "reason": "<local construction rationale>", "source": "local_analysis"},
  "status": "success", "hit_count": 0, "returned_count": 0, "result_count": 0,
  "patents": [], "merged_patents": []
}]
```

## Output conventions

Start visible output with the business workflow. Once `TECH_TEXT` is nonempty, show the plan and execute; do not preface it with sample-file confirmation, MCP checks, tool discovery, parameter loading, environment checks or preparation status.

Show step status and elapsed time, not tool inventories or internal preparation:

| Step | Status | Elapsed |
| --- | --- | --- |
| 1. Summarize proposal | ⏳ Running | - |
| 2. Extract features | ⬜ Waiting | - |
| 3. Create search elements | ⬜ Waiting | - |
| 4.1 Semantic patent search | ⬜ Waiting | - |
| 4.2 Boolean patent search | ⬜ Waiting | - |
| 4.3 Literature search | ⬜ Waiting | - |
| 4.4 Web-material search | ⬜ Waiting | - |
| 5. Select candidates | ⬜ Waiting | - |
| 6. Compare features | ⬜ Waiting | - |
| 7. Assess and export report | ⬜ Waiting | - |

Mark `✅ Complete` only after actual success. Failures/degraded steps retain those statuses; running steps use `⏳ Running`, unstarted steps `⬜ Waiting`. Record local start time before each step; on completion/failure/degradation store elapsed seconds to one decimal in `step_durations_seconds.<step_id>`. Time 4.1–4.4 separately; 4.2 covers all three rounds. Step 5 includes local fusion and list preparation. For dotted IDs such as `4.1`, write the entire duration object with `set ... step_durations_seconds <DURATIONS_JSON>`, not a dotted field path splitting the ID. Render the stored duration in plan and step headings.

Keep each step concise: `## 🟡 N. {Name} (elapsed: <duration_seconds>s)`, `⏳ {Action}...`, `📋 {Result}` with failure/empty-result reasons, and `✅ Step N complete (elapsed: <duration_seconds>s)` only on success. Use **Novelty-search conclusion:** for key results and `> Limitation: ...` for failures, timeouts and degradation. Prefer tables for features, search overviews, candidates and matrices. Do not show full raw MCP JSON unless requested.

## Workflow

### 1. Summarize the proposal

Read `TECH_TEXT` locally and populate `summary_result`; do not call a nonexistent summary API. Fields: `tech_subject`, `tech_solution`, `tech_problem`, `tech_efficacy`, `core_points`, `search_notes`, `source="local_analysis"`. Preserve supporting original quotes/locations in `evidence`. Missing problems/effects/data are “Not provided”; label inference separately. Record actual requested dates, countries and languages in `search_notes`, otherwise unrestricted. Do not invent active-status or recent-year restrictions.

Show only `summary_result.tech_solution` under `📋 Technical proposal` in a text block. This local synthesis is not a remote response and does not replace the proposal used for extraction/comparison.

### 2. Extract technical features

Call on the same-version original proposal:

```json
{"input":{"purpose":"novelty","text":"<TECH_TEXT>"}}
```

Add `attachments` only for authorized HTTP(S) attachments of the same proposal under the current schema. Read local files as text; local paths and unauthorized uploads are not download URLs.

Save the full original in `raw_results.feature_extract`. Read `data.items[].data.features`, checking item errors, evidence and warnings. Convert using `adapt_mcp.py feature` into `feature_extract_result`:

- Preserve `feature_id`; map `text` → `feature_text_original`, `importance` → `weight`, retaining `evidence` unchanged.
- Display a/b/c… in array order; display numbering does not replace actual IDs or establish downstream alignment.
- Display `core/general/support` as Core/General/Supporting; importance does not prove differences or common knowledge.
- Empty/all-failed results stop feature-dependent steps. Partial completion must list gaps, not claim full success.

Display columns: Feature number | Description (`feature_text_original`) | Importance.

### 3. Create search elements

Prepare locally from `summary_result` and `feature_extract_result`, without a separate keyword API. Store each `feature_id`, `feature_text_original`, `express=[{word:{key},extend:[{key}],ipc:[{key}]}]`, and `source="local_analysis"`. Keywords and Chinese/English synonyms support retrieval, not new proposal facts. Use only relevant IPC codes verified in supplied materials or retrieved documents. Without evidence use `ipc=[]` and display `-`, never invent codes from memory.

Write `keywords_extract_result`, retaining Step 2 display numbering. Columns: Number | Search element (`feature_text_original`) | Keywords (`word.key`, `extend[].key`) | IPC (`ipc[].key`).

### 4. Retrieve across routes

Show 4.1–4.4 independently. Retrieve the intended scope within actual pagination capabilities and preserve all returned results. 4.1/4.3 are independent and may run in parallel; record the 4.4 capability gap separately. 4.2 depends on Step 3 and consists of sequential rounds 4.2.1 → 4.2.2 → 4.2.3, each depending on earlier results; never run them in parallel. Record separate durations under `4.1`/`4.2`/`4.3`/`4.4` and update each plan status.

- Preserve returned array order in display.
- A failed call makes its route `❌ Failed`; successful zero-hit searches remain Success/0. Unsupported or partial routes are degraded: append `{branch,reason}` to `failed_searches`, explain in a blockquote, and continue independent routes.
- Preserve actual returned `view_url` or `url`; never build links from UUIDs or rewrite domains. Without a usable URL, show plain publication number/title; IDs are for calls and tracing only.
- For articles/web materials with a usable URL, link the title; use `URL` as the title when absent.
- Patent columns: Number (from 1) | Patent number (`PN_STR`, then `PN`, then `patent_id`) | Title (`TITLE`, then `title`, else `-`).
- Article/web columns: Number (from 1) | Title (`title`, then `TITLE`, else `-`) | URL (`url`, then `URL`, else `-`).
- For multilingual objects in those fields, prefer `WORKFLOW_STATE.language`, then another language/first nonempty value.

#### 4.1 Semantic patent search

Use the full proposal or a natural-language query clearly describing the problem, structure and functional relationships:

```json
{"search_strategy":["semantic"],"semantic_query":"<actual natural-language technical query>","collapse_family":false,"sort":"relevance","limit":50,"offset":0}
```

Bind strategies to their parameters strictly; filters only implement actual user scope. By default novelty searches have no legal-status filter, retaining historical disclosures. Current schemas determine page size. Preserve request/response; convert `data.docs` with `adapt_mcp.py search` into `search_results.semantic`: `id` → `patent_id`, `patent_number` or `pn[0]` → `PN_STR`, `title` → `TITLE`, preserving dates, applicants and links. Record `data.total_hits` separately from returned-page counts; unknown totals remain null.

Save the executed text in `search_queries.semantic`. Display Top30 but store the complete returned list. A successful empty list reads “Search succeeded; no semantic patent results returned.”

#### 4.2 Boolean patent search

Run all three progressive rounds sequentially. Each performs one query construction and one search. Later rounds depend on real prior totals and sample relevance. Keep round/history fields local, never send undeclared `previous_rounds` parameters.

Form the complete natural-language intent locally, then call `build_patent_boolean_query`:

```json
{"text":"<complete intent for this round>"}
```

Pass the returned `data.boolean_query` **unchanged** into search:

```json
{"search_strategy":["boolean"],"boolean_query":"<complete actual returned boolean_query>","collapse_family":false,"sort":"relevance","limit":50,"offset":0}
```

Boolean is exclusive: do not mix `semantic_query`, `keywords` or structured `filters`. `data.reference_query` is display-only. Never expand, parse, rewrite or fabricate `BOOLEAN_QUERY_ID:…`, or substitute the reference expression for the executable value. Successful construction does not establish successful search.

Save local request `{round_no,query:{query_no,query,boolean_query,reason}}`: use actual `reference_query` for `query`, the returned executable value for `boolean_query`, and source-labeled local rationale for `reason`. Save construction and search originals. Use `adapt_mcp.py boolean --state ... --request ...` to produce the complete array including the new round, then write `search_results.boolean`.

1. Precision-oriented coverage of the subject and core structure.
2. Expand synonyms or investigate functional relationships based on real first-round totals/relevance. If totals are unavailable, explicitly base adjustment on samples.
3. Add complementary angles or verified classification codes using both earlier rounds, avoiding mechanical repetition.

Each round retains `hit_count=data.total_hits` (null if unknown), `returned_count/result_count=len(data.docs)`, full `patents` and cumulative `merged_patents`. Deduplicate by real ID and use local cross-round reciprocal-rank fusion; `boolean_fusion_score` is local ranking, not a service relevance score. Record failed and zero-hit rounds too. Do not search with an invalid query after construction failure. Failed rounds retain prior results, `status=failed/partial` and reasons, never success.

For each round show rationale, a one-line query table, actual total (Unknown if absent), returned sample count and Top30. Explain adjustments from the prior round. Table: BQ1/BQ2/BQ3 | Actual `reference_query` | Local construction rationale. Total 4.2 duration spans all rounds; store all results, not display slices.

#### 4.3 Literature search

Use the proposal’s natural-language research problem:

```json
{"search_strategy":["semantic"],"semantic_query":"<technical problem or mechanism>","limit":30,"offset":0}
```

For terms use `search_strategy=["keyword"]` and `keywords`. Add corresponding `filters` and `filter` strategy only for requested author, institution, date or citation constraints. Bind strategies/parameters correctly. Save full `data.docs` in `search_results.paper`, request/original separately, and actual query in `search_queries.paper`.

Preserve returned titles, dates, DOIs and URLs. Optionally use `fetch_literature(paper_id=<actual id>)` for verification; metadata/abstracts are not full text. Disclose reading coverage. Articles are sourced local background/supplemental analysis, not inputs to patent comparison. Display Top30; distinguish successful zero hits from failures.

#### 4.4 Web-material search

The configured MCP has no web-search interface. Retain the step as “Degraded / not executed: the current service provides no web search”, set `search_results.website=[]`, and append `{branch:"website",reason:"The current service provides no web search; not executed"}` to `failed_searches`. Do not fabricate queries, success or a claim that nothing relevant exists online. Do not substitute another service. Existing user-provided web material may be separately sourced supplemental evidence, not this search’s results.

### 5. Select candidates

Inputs are `search_results.semantic`, the three-round `search_results.boolean`, `search_results.paper` and `search_results.website`. The fusion script determines the final Boolean list: use the highest `round_no` (last array item if absent), with `final_boolean_patents=last_boolean_round.merged_patents`. No usable round or empty final merge gives `[]`; distinguish successful zero hits, failure and partial execution by actual status.

Pass the saved state directly to the bundled script; do not hand-build intermediate JSON or write temporary extraction/reordering scripts:

```bash
python3 <SKILL_DIR>/scripts/merge_candidates.py --input <CWD>/.novelty_search/<TASK_ID>/workflow_state.json
```

Save its stdout array to `candidate_patents`. The script combines semantic and final Boolean lists with deterministic weighted ranking and selects Top50 without truncating originals. Do not estimate/reorder rankings. Step 6 defaults to `candidate_patents[:5]`; the user’s actual confirmed selection/adjustment takes precedence.

Show route statuses before Top30 candidates. Do not repeat articles/web material already displayed in Step 4. Counts use each route’s final displayable list; Boolean uses final `merged_patents`:

| Route | Status | Count |
| --- | --- | --- |
| Semantic | Success only if 4.1 succeeds and no `failed_searches` entry for semantic; otherwise Failed | `len(search_results.semantic)` |
| Boolean | Success only if all three rounds succeed with no Boolean failure entry; zero hits remain success; partial execution is degraded, otherwise Failed | `len(final_boolean_patents)` |
| Literature | Success only if 4.3 succeeds and no paper failure entry; otherwise Failed | `len(search_results.paper)` |
| Web | Unavailable in current service: degraded/not executed | `len(search_results.website)` |

Candidate columns: Number | Patent number (`PN_STR`/`PN`/`patent_id`) | Title (`TITLE`/`title`) | Description (`ranking_reason`). Use actual URLs under the prior rules. After Step 5, call Step 6 `claim_chart` immediately on actual candidates; with no candidates, explain the absence and do not send an empty request.

### 6. Compare features

Use `candidate_patents[:5]` by default or the user’s actual selection, never reverting to five at export. Save complete `comparison_patents` first. Submit real UUIDs/publication numbers and the same-version original proposal:

```json
{"input":{"purpose":"novelty","text":"<TECH_TEXT>","patents":["<real UUID or publication number>"]}}
```

Save originals in `raw_results.claim_chart`. Read `data.proposal_features` and each patent’s `comparisons`; use `adapt_mcp.py comparison --state ...` for `feature_comparison_result`. The service extracts features internally; do not submit feature arrays. Verify consistency with Step 2.

Local structure: `final_res=[{patent_id,PN_STR,TITLE,features,status,error?}]`. Features retain `feature_id`, `feature_num`, `feature_text_original`, `comparison_feature`, `type`, `reason`, `patent_evidence` and original `comparisons`. Align by actual IDs plus text verification, never position. Renumbered but uniquely identical texts may align deterministically; uncertain matches stay unknown with disclosure. Join metadata by ID/publication number, never another patent’s array position.

| Tool result | Local result | Meaning |
| --- | --- | --- |
| `disclosed` | `public` / Disclosed | Supported disclosure |
| `partially_disclosed` | `partial` / Partially disclosed | Not full disclosure, common knowledge or nondisclosure |
| `not_disclosed` | `not_public` / Not disclosed | Only this document and actual scope |
| `unknown` / missing / error | `unknown` / Pending verification | Never nondisclosure or low risk |

Importance does not establish disclosure. The tool does not establish common knowledge; do not invent that label for the template. Affirmative disclosure without original evidence stays pending. Nondisclosure does not establish novelty or inventive step. Use `fetch_patent` where needed to verify descriptions, dates and locations, retaining sources without rewriting original responses.

Keep failed patents as columns with pending/incomplete features and original reasons. Do not use proposal text as missing patent content. Retain expandable quotes, section/start/end, pages/paragraphs. Empty `final_res` or no usable per-feature comparison cannot support a definitive report.

Show a horizontal Markdown matrix, with a/b/c… for reading only: Proposal feature | Comparison document 1 | Comparison document 2… . Include a document metadata row with title, publication number, actual URL and available dates/applicants; feature cells show disclosure status, content and evidence location.

### 7. Assess and export the report

Produce a brief novelty/inventive-step review and improvement suggestions locally from the original proposal, actual retrieval scope and per-feature original evidence. Do not call a separate review API. Save the **local** `novelty_review_with_suggestions_result`, with `source="local_analysis"` and `evidence_refs`; the field name is not an MCP tool.

- `novelty_conclusion`, `creativity_conclusion`: Yes/No only when supported, otherwise Pending verification. No-hit samples, partial disclosure or absent web search do not establish a positive conclusion.
- `reviews=[{review_type,content}]`: novelty and inventive-step reviews.
- `summary` and `suggestions=[{title,content}]`: main risks, improvement directions and technical value.
- Novelty asks whether a single document disclosed every necessary feature and combination at the relevant date; do not combine multiple documents as one disclosure. State date conditions if publication dates or the user’s cutoff are unverified.
- Inventive step addresses closest prior art, differences, technical problem, combination motivation and evidence limits. Disclosure labels are not inventive-step conclusions; nondisclosure is not non-obviousness.
- Cover only actual retrieval and the default five/user-selected documents. Record three-round statuses, unread full text, absent web search and feature unknowns; conclusions affected by gaps remain pending.

Missing reviews/suggestions display “Review/suggestions not available” with the evidence gap. Empty comparisons cannot be wrapped in prose as a complete report. Cite publication numbers rather than internal UUIDs.

Show **Novelty-search conclusion:** Novelty: …; Inventive step: … (local preliminary assessment with scope/evidence limits), a Type | Content review table, a Suggestion | Content table for main risks, improvement directions and technical value, and this disclaimer:

Part of this report is automatically generated by AI and is for reference only. This report is only used as a reference material for preliminary patent search and cannot be used as legal advice without confirmation by professionals. The report provider does not assume any direct, indirect or special losses caused by the use, misuse or reliance on this report. The technical analysis framework, algorithm models and related data assets in the report are protected by copyright law and trade secrets. Reverse engineering, commercial dissemination or use for derivative development is prohibited without the written permission of the authorized party.

#### Export

After the above, automatically export HTML to finish Step 7; no additional request is needed. Add Word only if separately requested.

- Read final saved state with `scripts/render_html_report.py`, using `references/report_template.html` and `references/report_style.css`; do not manually assemble HTML or substitute placeholders in this instruction file. Inline CSS for a single file.
- The template is English. The shared renderer includes Chinese generated labels and fallback copy and does not translate the complete report automatically. Locally translate all generated copy and headers to `WORKFLOW_STATE.language` and set HTML `lang` before delivery, preserving source titles, quotations and provenance. Do not send language fields to analysis tools or claim localization completed before checking the generated file.
- Export is local only. Store local reviews as structured fields; adaptation/rendering scripts do not upload reports or create online report URLs.
- Cover: title, risk summary, search metrics, and three cards: Closest prior art / Key differences / Recommended next steps.
- Closest prior art uses only existing applicant, application/publication dates and feature results; omit missing metadata. Disclosed feature names come only from aligned extraction/comparison rows.
- Differences come only from features marked not disclosed, constrained by final novelty/inventive-step conclusions. Disclose insufficient support; never invent differences.
- Suggestions prioritize `novelty_review_with_suggestions_result.suggestions` and distinguish supported filing directions from difference-strengthening work. Without key differences, do not directly recommend filing.
- Support both three-round `search_results.boolean` objects and `boolean_per_query` plus flat Boolean results. Show only executed strategies; do not fabricate web queries from keywords. Retain full result details and capability gaps.
- Expansion buttons read “Show full list / Collapse list”, without hidden-item counts.
- Write `novelty_report.html` beside state, or `/tmp/novelty_search/<TASK_ID>/novelty_report.html` if unwritable. Give the user the file path.

```bash
python3 <SKILL_DIR>/scripts/render_html_report.py --state <STATE_PATH>/workflow_state.json --out <STATE_PATH>/novelty_report.html --print-path
```

If the renderer rejects process wording such as “marked as”, “labeled as” or “the comparison table shows”, mark Step 7 export failed and regenerate formal review prose; do not bypass the check. Metadata-only comparisons without feature rows display Pending verification / No comparison result, never Not disclosed.

Word is additional only on request, with matching content in `novelty_search_report_<TASK_ID>.docx`. If unavailable, export HTML first and explain the Word capability gap.

## Prohibitions

- Use the bundled fusion script directly on state; do not replace it with temporary extraction/reordering scripts or manually assembled intermediate JSON.
- Do not expose internal preparation: sample loading, MCP checks, `list_tools`, tool counts, schemas or state writes.
- Do not send literature/web materials to patent-feature comparison or encode object/array MCP parameters as strings.
- Do not misrepresent local summaries, keywords, round rationales, fusion scores or reviews as original service fields. Store originals separately.
- Use only currently available configured tools. Disclose unavailable web search without fabricated results.
- Never persist display slices, table summaries or truncated conversational raw responses as full state. Stop if complete structured results cannot be obtained.
- Never generate an apparently complete definitive report from empty `final_res`.
