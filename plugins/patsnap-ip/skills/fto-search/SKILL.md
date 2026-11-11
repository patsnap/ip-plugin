---
name: fto-search
description: "Conduct FTO searches, preliminary patent-risk filtering, Screening, claim comparisons and reports for products or technical proposals, including reviews of existing FTO reports. Use for freedom to operate, infringement risk, searches before design-around and supply-chain FTO reviews; continue from queries, candidate patents or existing claim charts. Excludes single-patent summaries, statistics alone and final legal opinions."
metadata:
  version: "3.0.0"
---

# FTO search and analysis

## Applicability

**Objective:** Search, preliminarily filter patent risks, screen, compare claims, report or review existing reports for product/proposal freedom to operate, infringement risk, pre-design-around searches and supply-chain FTO reviews.

**Entry material:** Technical proposals, executable queries, candidate lists, specified patents, existing claim charts or reports. Choose steps using the Stage 0 entry table. Exploration and single-step outputs do not establish completion of a full FTO.

**Report-review boundary:** Reviewing existing facts, logic and citations does not automatically authorize a new search. For independent FTO analysis, additional candidates or product reanalysis, enter the relevant analytical steps.

**Exclusions:** Single-patent summaries, statistics alone and final legal opinions. The selected task still requires the relevant inputs, jurisdictions, evidence and human choices.

**Delivery chain:** confirm countries/search languages → search → optional Step 5.5 field prefilter → Screening → Step 6.5 user choice of all/some candidates and full-description analysis → optional full-description review → batched CC → report. Step 5.5 is optional orchestration; 6.5 is a separate interaction. The user determines total CC scope. Ten per batch is a local verification convention, not a declared tool limit. “All” means the complete returned Screening catalogue, not all search hits. Unselected objects remain unanalyzed, not low-risk or excluded.

[Workflow overview](assets/workflow-public.html).

## Rules and resources

| User value | Stage | Required reading |
|---|---|---|
| Clarify decisions/facts and reuse input | 0, 1 | [Input card](references/input.md) at startup |
| Correct handoffs and original receipts | Every call, 9 | [Tool usage](references/tool-usage.md) before first/relevant calls |
| Jurisdictions, languages, prefilters, windows and choice | 4–7 | [Screening and selection](references/screening-selection.md) before 4–6.5; [iteration](references/query-iteration.md) if 5 is enabled |
| Traceable originals/translations/versions and evidence gaps | 7 | [Strong-evidence CC](references/claim-chart.md) before CC |
| Optional description review with quoted locations | 6.5–7 | [Full-text review](references/fulltext-review.md) when selected |
| Stable review draft from adopted results | 8 | [Report template](assets/report-template.md) before reporting |

Default dialogue, reports, labels and templates to English; honor explicit output-language requests. Keep evidence originals with required translations. Search language is independent. Explain objectives, entry point, deliverables and limits initially; after each step give results, material gaps and next action rather than asking users to read reference files.

## Stage 0 — Input and entry path

Read the input card and actually accessible proposals/attachments, extract existing facts, then ask only path-changing questions. Incomplete input may need 3–5 short exchanges; do not force a quota. Company/supply-chain context informs questions, not automatic product facts/exclusive filters. Check runtime parameters/results before calling tools. Handle connection issues under stage 9; do not request credentials inside technical proposals.

1. Lock one product/configuration, activity, jurisdiction and date. Separate independent proposals and mutually exclusive implementations. Unknowns may inform exploration but are neither implementation facts nor absent elements.
2. Separately establish input/output/search languages and jurisdictions under the [language rules](references/input.md#language-and-jurisdiction-are-independent). Analysis output language is determined by the deployment environment, not an input.language parameter or search/CN-only scope. Preserve/translate foreign evidence. Include manufacturing and sales/use countries. “Made in China, sold worldwide” cannot become CN only. Before Step 4, resolve actual markets or an explicitly accepted limited stage if global coverage cannot be executed under available capabilities; do not choose a few countries to represent the world. Technical preparation can continue, but do not first finish CN CC while overseas scope is unresolved. Legal-status filters need current interface/evidence support; retain unknowns.
3. If EP appears, clarify actual countries before Step 4 unless already explicit: which manufacturing/sales/use countries, or EP documents only? Add country search routes under [scope rules](references/screening-selection.md#1-confirm-jurisdictions-while-preparing-technical-input). EP is not all European countries; reuse existing choices.
4. Choose and record entry, endpoint and optional steps. Distinguish not executed/reused/completed/blocked; partial paths are not all eight steps.
5. Check required search, screening, CC and text capabilities. Proposal preparation, iteration metrics and report generation are local. Do not start a chain with missing dependencies or claim unexecuted work is verified.

| Existing input / objective | Route |
|---|---|
| Technical proposal, new analysis | Default simplified: 0 → 2 → 3 → 4 → 6 → 6.5 → 7 → 8. Enable 1 for rough/image input; 5 is off by default. |
| Explicit full workflow / optimization | 0 → 1 → 2 → 3 → 4 → 5 → 6 → 6.5 → 7 → 8; optimization-only starts at 5 with a qualified query. |
| Executable query | Step 4 existing-query route → optional 5.5 → 6; do not re-extract features to create another query. |
| Candidate PN list | Verify scope → optional 5.5 → Step 6 list route. |
| Specified patents / existing CC | Verify product/text then 7; validate old CC and rerun official analysis only for changed/missing objects. |
| Old/supplier report | Distinguish quality review from independent FTO. Facts/logic/citation review does not automatically authorize new search. For explicit independent search/new candidates/product reanalysis, enter 4/6/7 as needed; independent FTO Review is not confined to the old list. |
| Exploration / single step | Execute only that step. Auxiliary semantic search follows tool rules and does not replace Screening/CC. |

Every search route may use 5.5 before 6. Reuse field constraints already applied in 4; do not duplicate them or reconfirm default branches. Continuing from 6 to CC always requires 6.5 strategy. Reuse an explicit “all candidates” choice without individual checkboxes; do not re-ask known scope/full-text decisions. “Full workflow” alone does not answer either strategy question.

## Global constraints and initialization

- Create local case ID `fto-{YYYYMMDD}-{8-random-characters}`. Link batches of the same adopted proposal/version; record actual result IDs separately. New proposals/analysis versions get new chains with old receipts retained.
- Preserve complete official responses. Unwrap/extract/select only as tool rules allow. Store the Step 6.5 selected list separately, retaining selected objects' original fields and the full Screening response. Do not summarize/rewrite other official business objects.
- Freeze adopted path/parameters. Without explicit change, do not regenerate queries or switch modes, sorting or pools. Pass declared parameters only.
- Prefilter only by adopted scope/explicit fields. Priorities group rather than automatically exclude. AI inference/missing metadata do not prove noncompliance. Save original pool, conditions and filtered pool; prefiltering is not Screening.
- Retain sources/receipts; separate requirements, facts, inference and process comments. Missing fields are unknown; counts require actual fields/complete visible sets. Windows are not the database.
- New search routes require actual successful Screening or valid reuse before strategy selection. Users choose all/some of the complete catalogue and independently full-description analysis yes/no. No fixed total, default first ten or automatic all-candidate CC while strategy is unresolved. Silence/timeouts are not choices.
- Errors, business failures and unknown structures stop dependent steps under stage 9. Empty candidates do not establish no infringement risk.

Save input card, route, step states, adopted files, changes and next action in `case.md`, honoring project directory rules. Local orchestration variables are **not new MCP parameters**:

`T` case ID; `L` actual environment-selected tool language (not an input parameter); `P` adopted proposal string; `C` confirmed search authorities, recorded separately from countries; `LS` evidence-supported legal-status filter; `CC_selected` frozen internal IDs; `B=10` local batch size; `E=claims/fulltext` optional pre-CC description analysis. Save complete requests, actual result IDs and T associations without passing T as an API parameter.

R2/R6/R7 denote actual results; K is the local keyword table, Q/N adopted query/actual hits. Analysis tools receive `input` and return synchronously. Verify state, coverage and evidence identity before handoff. `patents` contains actual UUIDs/publication numbers; `text`/`attachments` contain the adopted customer proposal. Do not pass result references or extracted features as downstream inputs. Show case ID, objective/mode, entry, countries/authorities, gaps, date, languages, image count and known/pending CC/full-text choices at startup.

## Step 1 — Prepare the proposal

Enter for full mode, difficult material or text/image preparation; clear text in simplified mode may be reused as P with this step marked not executed. Organize locally under the input card, preserving originals/locations. Unread images stay unverified, not guessed. Check materials, quantities, conditions and unknowns against originals; inference must not become fact. Correct decisive distortions before adopting P. Save the draft-to-original mapping, not fabricated tool receipts. Deliver proposal, image count and adopted/pending facts → 2.

## Step 2 — Extract technical features

For a new search with adopted P, prefer actual originals; preserve mappings for prepared text.

```python
feature_extract(input={"purpose": "fto", "text": P})
```

Read actual completion state/traceable features; check IDs, quotes and locations without assuming a container path. Follow tool evidence/handoff rules. Check all structures, algorithms, materials, processes and applications actually described. Record missing dimensions without editing the tool array. If coverage is affected, supplement input and redo affected steps or obtain explicit acceptance of the gap. Do not proceed on incomplete/unread results. Preserve original features and gaps → 3. purpose="fto" extracts actual implementation features from the proposal. The public interface accepts no mode or patent-claim extraction request; search features are not claim limitations.

## Step 3 — Expand keywords

From qualified features, build local K: concept, Chinese/English/other terms, synonyms, sources and corresponding feature_id. Existing patent/literature searches may support terminology; do not invent a keyword-expansion receipt. Prioritize objects, actions/relationships and conditions; problems/effects may supplement retrieval. Do not AND all unknowns or alternatives as mandatory facts. Check language mappings and actual query use; English in a vocabulary table does not prove English in Q. Do not write synonyms back into original features/product facts. Deliver grouped terms/gaps → 4 without an unnecessary complex terminology graph.

## Step 4 — Build/execute the query

For new queries, use P/K/confirmed scope and `search_patent`'s field guide, or give complete natural-language intent to `build_patent_boolean_query`. Pass its `data.boolean_query` unchanged to search; `data.reference_query` is readable reference, not automatically executable. Opaque handles cannot be edited or combined for sample tests; for Step 5, independently construct an executable query from verified fields and record provenance/scope checks.

Verify scope, key features and actual query languages under [screening rules](references/screening-selection.md), not just the vocabulary table. Equivalent language variants normally use OR; not all features require AND. Reuse existing executable queries without sending them to the builder.

Save original Q0 and candidate Qcandidate separately (equal for unchanged reuse). Check parentheses, technical meaning and fixed scope on every OR branch before execution:

```python
search_patent(search_strategy=["boolean"], boolean_query=Qcandidate, collapse_family=False, limit=1, offset=0)
```

Adopt only after successful execution and scope checks. N comes from actual `data.total_hits`; missing is not zero. Correct explicit syntax errors only; outside optimization allow at most one correction, otherwise count it within Step 5's cap. Execution does not prove intent/scope correctness. Save actual query/handle, readable reference, parameters, receipts and local history; do not fabricate builder arrays/validation fields. Deliver Q/scope/count/version/gaps → 5/5.5 as applicable, then paginate actual candidates for 6. For N=0, distinguish normal empty results from errors; do not infer no risk.

## Step 5 — Optional query optimization

Enable only by route/request; otherwise record “Not executed; Step 4 reused” without sample-recall claims. Read [iteration rules](references/query-iteration.md). Use `search_patent` for a fixed semantic sample, queries/intersections and `fetch_patent` for missed-record verification. Compute coverage/diagnostics/history/stopping locally, never as tool-returned recall. Keep sample/scope fixed, change one variable at a time, allow five main attempts plus one separately recorded final recall expansion. Small/failed samples cannot justify edits; sample coverage is not true recall. Deliver adopted Q/N, metrics, changes and stop reason → optional 5.5 → 6; follow failure/acceptance rules and never overwrite valid adopted data with failures.

## Step 5.5 — Optional field prefilter (independent of Step 5)

For executable queries/candidate lists with assignee/standard assignee, IPC, authority, legal-status or date conditions, reuse the input card and distinguish “only” from “prioritize.” With no new conditions, proceed to 6 without forced confirmation. Read [field prefilter](references/screening-selection.md#field-prefilter).

Append legal conditions locally to query input, recheck scope under 4, execute and save new Q/N. Structured/semantic/keyword routes use the current schema to retrieve verifiable PNs for the list route. Bind parameters to selected strategies. Boolean is exclusive: no filters/domain/other strategies. For non-`general` domains, call `describe_search_capability` first and use declared domains/fields only. This workflow passes verified UUID/publication-number lists in bulk_filter.patents; alternative search-entry conditions are in tool usage. There is no input.filters parameter; apply other conditions in a verified search query or local review and retain unknowns. Priority grouping retains the remainder and official order; a first grouped window is not complete coverage.

Save rule version, original query/pool, field conditions/provenance, hard-limit/priority distinction, adopted Q or PNs, unknowns, window and receipts. Q/N must share a query; old sample metrics do not transfer to new pools. Disclose excluded scope. Rule changes restart affected retrieval/screening, not proposal preparation. Proceed to 6, never directly to CC.

## Step 6 — Patent Screening

Resolve search results or supplied PNs to identity-verified patent materials D, preserving original scope/hits/pagination/unretrieved objects. Read [screening rules](references/screening-selection.md). Local planning window W=1000: if N>W or unknown, adopt an explicit limited review scope or verifiable coverage plan first. A search window is not exhaustive; do not silently launch unlimited shards.

```python
bulk_filter(input={"purpose": "fto", "text": P, "patents": PNs})
```

PNs contains identity-verified UUIDs/publication numbers from D. Put the proposal in text/attachments. purpose="fto" fixes screening to all claims; do not send documents, reference, instruction, scope, filters, features or top_k. Apply additional conditions in search or local evidence review, retaining unknowns. Recommendations do not automatically authorize CC.

Read the complete synchronous response and downloadable results if needed. Verify each submitted identity, judgment and evidence. Material/model failures are not low relevance; separate unprocessed, unknown and evidenced exclusions. The patents list does not retrieve outside-window objects and has no result polling/pagination endpoint. A response does not mean all objects succeeded.

Save all originals and sourced local normalized screening records. Retain relevant/recommended and unknown/pending candidates, explicitly identify evidenced exclusions, and resolve unparsed/failed objects first. After all adopted jurisdictions/groups are covered, form the complete catalogue → 6.5. An empty catalogue ends locally without padding or a no-risk conclusion.

## Step 6.5 — User chooses CC scope and full-description strategy

After successful Screening and a fixed complete catalogue, follow the [interaction rules](references/screening-selection.md#5-step-65--independent-strategy-interaction). Show stable ID, PN, title, assignee, jurisdiction/status and provenance. Resolve two independent choices together: all or some candidates (assignee/status/manual criteria), and whether to retrieve/analyze selected descriptions before CC. Reuse existing answers.

Do not call CC while `awaiting_user_strategy`. All freezes the whole catalogue; partial freezes criteria, matches/unknowns and actual IDs without changing receipts. Show selected count, batches of ≤10 and full-text workload; do not invent costs/durations. Clarify a real adopted-budget conflict without truncating to ten. Use `scripts/select_cc.py confirm` to save actual choice/version/hash; the script cannot authenticate human action.

Save `cc-selection.json`, unselected objects/reasons and E. For fulltext, retrieve/analyze this batch under [full-text rules](references/fulltext-review.md), retaining evidence/gaps. For claims, skip advance per-document description analysis but preserve complete claims and necessary supporting evidence. Ready batch → 7. Changed choices create a new version and redo only affected work.

## Step 7 — Claim Chart analysis

Use only strategy-confirmed CC_selected or a list explicitly designated for direct comparison; a generic candidate list does not authorize skipping Screening. Read CC rules, verify scope/window/E/readiness. Preserve frozen order and run serial batches ≤10. An adopted set of 150 means 15 batches, not ten selected patents.

```python
claim_chart(input={"purpose": "fto", "text": P, "patents": PN_batch})
```

PN_batch contains actual patent UUIDs/publication numbers from the validated current batch; text/attachments contain the customer proposal. Never mix patent originals into proposal facts. Run `validate --batch N` first; fulltext also needs complete batch acquisition/analysis records. Iterate only frozen IDs, reuse completed objects and do not substitute objects/skip failed batches. B=10 is local; respect actual runtime limits. Save each request, actual result identity and objects; do not assume idempotent retries.

Verify completion, object/feature identity, both sides' evidence and scope. The tool compares independent claims only; scope cannot select all or particular claims. All-claim screening is not all-claim CC. For dependent or particular claims, obtain originals through fetch_patent and separately record local analysis and remaining gaps; do not claim server-side comparison. When all claims or particular dependent claims were requested, independent-claim CC is partial fulfillment: complete sourced local supplemental review or retain partial/pending status. Interface adaptation does not authorize reduced scope. Identical/possibly equivalent/uncertain/different are not similarity scores or automatic high/medium/low legal risks. Risk opinions are separately labeled local evidence-based judgments; insufficient material stays pending. Missing/failed objects stop later batches/dependent reports.

Preserve official originals separately from local review. Obtain complete adopted claims via `fetch_patent`, decompose originals first, then translate every item into output language. No abbreviations, paraphrases or ellipses in place of originals/translations; preserve dependency and moderate FWR granularity. Four columns: claim limitation (original/translation) | interpretive evidence | customer implementation | comparison opinion. Mark application-to-grant differences; post-grant changes need procedural evidence. Expandable notes/full-text provenance are permitted; gaps remain pending.

HTML containers are not technical units. Verify verbatim anchors by actual IDs/quotes/locations, never array positions; store locally derived locations separately. Complete reconstruction, inherited limitations and itemwise translation must pass before “complete.” Check supporting/counterevidence, unknowns, interpretation conditions, concrete FWR way and label/conclusion consistency. Numbers and missing evidence are not interchangeable. Under [CC rules](references/claim-chart.md), ordinary gaps remain pending; unresolved decisive errors/contradictions suspend affected conclusions and formal dependent reports while independent checks/issues may continue.

Show CC and complete/pending state for every selected patent, regardless of risk opinion. Apply the same evidence rules to every judgment. Separate official and local verification scope → 8; local additions are not server adoption/writeback.

## Step 8 — Generate the FTO report

Enter after official CC completeness checks with no unresolved major contradiction contaminating conclusions, or produce an explicitly bounded local review draft listing gaps. Read the fixed six-part template. Reuse adopted row-level opinions/interpretation conditions; do not rejudge or summarize claims. Keep official success and local review states separate; missing evidence is not low risk.

Generate Markdown/HTML locally; for Word use available document capabilities and inspect the artifact. Join every completed batch by ID from the frozen list and corresponding official/local records. Include all selected complete/pending objects, never omit by recommendation/risk. Exclude other tasks and unadopted historical objects. Preserve tool results unchanged and label local opinions.

Reference available feature originals, local terms, actual builder/search receipts; mark absent material not executed/unavailable. After query changes use final query/history, not invented fields. Include full prose, row-level CC, description interpretation and evidence appendix. File creation is not server adoption/writeback.

Read actual files and verify full list/counts/scope/risk summaries/originals/translations/references; inspect Word pages/tables. Unread files are unverified. If generation fails, retain usable formats and explain gaps, without fake links/report IDs/receipts. Deliver accessible actual files.

Disclose search/prefilter scope and exclusions, screening coverage, all/partial CC strategy and description acquisition/analysis coverage. Independent-claim CC on all Screening candidates does not mean dependent claims, the whole search pool or worldwide risk were assessed. Explain every unfinished object; gaps are never automatically low risk.

## Stage 9 — Errors, recovery and reuse

- Missing tools/call errors/approval blocks: preserve exact errors, objects/batches and completed/pending stages; stop dependent work. Do not bypass approvals or relabel semantic candidates as Screening/CC. Continue independent preparation separately.
- Temporary reads: at most one identical retry for clearly side-effect-free reads, then stop. Analysis timeout/unknown state requires saving receipts and coverage and stopping dependencies; no invented get endpoint, assumed background continuation or idempotence. Verify saved evidence and redo scope before recovery, avoiding full-batch duplication. Do not hide business failures/missing fields/unknown structures with retries.
- Incomplete business work: missing counts are not zero; successful subsets are not everyone. Explicit gap acceptance is the user's decision and every later output retains gaps. Do not back-translate invented originals or fabricate interpretation sources.
- Pending judgments: separate insufficient evidence from call failure. Disclose unresolved evidence/interpretation. Unsupported decisive judgments or label/conclusion contradictions cannot support formal reports. Acceptance of material gaps does not make errors correct; bounded drafts remain possible.
- Recovery: reuse completed unchanged nodes; redo changed downstream work only. Technical/scope changes create versioned chains; styling changes rerender only. Do not resample fixed demonstrations or repeatedly select the best run.
- Delivery states: completed/reused/not executed under mode/blocked; 6.5 also awaiting strategy/confirmed/not analyzing now, with acquisition and analysis states separate. Claim only verified completion within scope. Honor commission/project limits; technical searches/demos are not final legal conclusions.
