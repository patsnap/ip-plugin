# Scope, Screening and CC strategy

Read before Steps 4–6.5. Connect user scope, official Screening receipts, user decisions and the current CC list. All record formats and strategy interaction are local orchestration, not new MCP parameters/tools.

## 1. Confirm jurisdictions while preparing technical input

Map manufacturing/import/sales/use to `activity | requested scope | adopted authorities/regions | pending regions | source/adoption decision | status`.

- China manufacturing plus worldwide sales are two scope requirements. Unresolved global scope is not agreement to CN-only first; do not complete CN CC before asking about overseas coverage.
- Execute all-authority search only if explicitly supported and verifiable, with database limits recorded. Otherwise resolve markets or explicit interim scope before Step 4. Do not invent ALL/GLOBAL or assume empty/null/omitted country means worldwide.
- US/EP/JP/KR are discussion examples, not global coverage. EP search differs from national effects/unitary protection; WO/PCT is not a globally enforceable right.
- Whenever EP appears, check country clarification. Ask before search if actual countries are unknown, or confirm EP-documents-only intent. Reuse explicit answers. Europe/EU/EPC are not the same scope.
- For adopted GB/FR/DE markets, authorities will typically include EP/GB/FR/DE. Add only adopted countries, not all Europe. Verify national effect/applicable claims separately in CC. Respect explicit EP-only scope and disclose absent national routes.
- Added countries create a scope version: retain old Q/C, choice and additions; reuse technical expressions. Establish the authorized new Q0 before Step 4 checks. Do not reject authorized expansion against stale EP-only baselines or silently remove scope protection. Recheck all OR branches/new C and invalidate affected candidate/Screening/selection versions.
- While global scope is pending, continue technical preparation in 1–3. An explicit first-branch instruction permits bounded work with gaps recorded. Do not re-ask settled scope.
- Keyword-region hints do not alter C. Check actual query/provenance in 4/5/6; multi-country scope must not collapse to one country.
- A verified combined query may cover multiple authorities. Keep separate receipts for branches. C listing several countries does not prove the retrieved window contains them: inspect candidate origins. If one authority fills the window, retrieve/screen adopted markets through appropriate branches and merge, without arbitrary equal quotas. Blocked branches remain gaps, not removed scope. CC follows actual all/partial choice, with no total cap of ten.

Verify current status-code meanings for pending/active; retaining codes is not semantic verification. Record assessment date/source update time; execution date is not legal-event effective date.

## 2. Three query checks

1. **Scope:** jurisdiction/status constraints cover every OR branch and branch unions cover adopted scope. Syntax success does not prove intent.
2. **Key concepts:** record `element | expression/query location | omission reason`. Routes may include words, synonyms, classes, alternate retrieval or intentional deferral to Screening; not every feature needs AND. Repair clear unintended omissions locally and execute-check. Recall priority does not waive checks, while no dedicated clause does not prove zero coverage.
3. **Actual languages:** check each concept in Q or evidenced index/alternate coverage, not just K. Equivalent Chinese/English terms normally use OR. Analysis language does not constrain search. Recheck adopted queries: complete terms plus CN-only AUTHORITY is still CN-only search.

Ordinary gaps do not automatically enable Step 5. If sample diagnosis is needed, record why and the five-round limit. Passing sample coverage does not resolve Step 6 windows; overly broad queries with one retrieved window remain incomplete.

<a id="field-prefilter"></a>
## 2.5. Step 5.5 — Field prefilter before official Screening

Applicable to queries from 4/5, official auxiliary search candidates or supplied PN lists without requiring 5. Reuse upstream conditions; skip if none. This selects objects **sent to Screening**; 6.5 selects objects **sent from Screening to CC**. Archive separately.

| Field | Official route | Boundary |
|---|---|---|
| Assignee/standard assignee | get_standard_assignee_name; search_patent.filters.assignees/assignee_ids | Assignee ID is not company_id; applicant field is not necessarily current owner. |
| Group/company tree | get_corptree_hierarchy for selected/direct-parent/root mappings | Not a full subsidiary list; use verified identities within requested scope and retain group gaps. |
| IPC | filters.ipc or verified Boolean class expression | Adopted user limits are allowed; AI predictions/vocabulary classes are clues. Main IPC does not exclude other classes. |
| Authority | filters.jurisdiction or verified AUTHORITY clause | Reuse C and EP/country rules; grouping cannot delete other adopted markets. |
| Legal status | filters.legal_status or supported Boolean status codes | Search/material schemas differ; unknown/stale status is not automatic noncompliance. |
| Dates | filters.date_type/date_from/date_to or verified date expression | Distinguish filing/publication/priority/grant and boundaries; “last 20 years” does not replace validity checks. |
| Publication/application numbers | filters.pn/apno or verified list | Preserve full identities; family/A-B deduplication cannot erase relevant countries/claim versions. |

Use declared fields only. Verify patent-type/other fields against the chosen endpoint/Boolean guide before use. Preserve sources for identity, code tables, language and filter rules.

- **Hard limits:** explicit exclusive requirements/adopted rules may narrow the pool. Reuse known conditions. “Prioritize/first look at” is not exclusive. Out of scope is not no risk.
- **Priority groups:** process priority companies/classes first while retaining remainder/unknown groups within the plan and official within-group order. Overlapping queries may be used with an original-scope remainder route, or group a fully retrieved set. Uncovered remainder prevents complete Screening claims; priority is not a new official global risk ranking.
- **Clues/unknowns:** uncertain structures, AI inference, similarity thresholds and predicted classes cannot directly exclude. “95% similar to prior art” does not remove an infringement candidate here.

Ask only unresolved scope-changing priority/exclusive, identity or logical questions. Preserve AND/OR/negation: “company A or class B” is not their intersection. Prefiltering is optional.

### Two routes

1. **Executable query → patents list:** save original Q/N, preserve technical/language expressions, add lawful field clauses, check all OR branches and execute under 4. Save new Q/N, paginate actual documents for 6. Record old/new scope baselines and user basis; never reuse old N.
2. **Structured/mixed search/existing list → patents list:** follow [tool usage](tool-usage.md), resolve actual IDs/PNs/scope/paging/gaps. Pass verified patent UUIDs/publication numbers to bulk_filter.patents, not a query. Alternative search-entry rules are in tool usage. There is no input.filters; apply other conditions in queries or local verification. Existing lists stay within their original set unless expansion is requested.

If conditions cannot be expressed or semantics/logic are unverified, preserve original input and resolve the specific gap; do not guess parameters or switch to freeform summary screening. Push negative conditions only with verified Boolean/missing-value semantics, or filter a fully retrieved set locally from evidence.

**Two layers of missingness:** retrieved lists record matches/evidenced nonmatches/unknowns, retaining unknowns for screening/review without invented values. Database filtering may omit missing-metadata documents before retrieval; do not claim those unknowns were retained. If required, keep a supplementary route without that condition under the window plan; otherwise disclose the field-defined coverage limit. Not returned may mean missing metadata, window truncation or call failure, not proven noncompliance.

### Records and rollback

Reference local `prefilter.json` from case.md: original Q/list and version; fields/values/logic/purpose/user basis; requests/adopted Q/N or PNs/unknowns/exclusions; pagination/window/receipts/version/affected nodes. If the full pool was never saved, retain query/receipts/window, not a fabricated pool.

Show original hits, conditions/purpose, filtered hits or retrieved PN count, uncovered/unknowns and actual Screening entry. Use matching response counts; count lists only when obtained. Do not subtract overlapping/time-varying counts to infer exclusions. Deduplicate grouped unions by identity with provenance; do not sum group counts. Failures are not zeroes.

Relaxed/revoked rules restore the saved original query/pool, reuse unchanged technical input/valid receipts and redo affected retrieval/Screening/catalogue/strategy checks, not Step 1 by default. Reuse Screening only with identical technical/scope/query-list/mode-window input. New candidates do not inherit old itemwise choices. CC-list/evidence-depth changes alone do not rerun prefilters.

Old sample metrics belong only to their query/sample. New diagnosis needs an explicit evaluation version, not automatic five-round optimization. Reducing N below W does not establish original-scope completeness. Official Screening or valid reuse is still required.

## 3. Window strategy before Screening

W=1000 is a local retrieval-planning window; N is corresponding actual search hits. Retrieve with search then supply bulk_filter materials. Requested window, retrieved count and processed count differ. Reconcile synchronous results object by object.

| Condition | Action |
|---|---|
| Known N≤W | No known window overflow; still check errors/receipts/visible coverage before claiming complete processing. |
| N>W | Adopt explicit limited-window review or a verified, workload-bounded sharding/retrieval plan before CC. |
| Unknown N | Obtain available counts/window evidence; if still unknown, treat scope as unresolved, not fully screened. |

Reuse explicit quick-review/window-sampling decisions. Do not downgrade requested full scope without a choice. Prepare coverage first, not 150 CC analyses followed by a truncation disclaimer.

Use connected official capabilities only:
- Shard executable queries by supported authorities/dates with verified union coverage and boundary/missing-value treatment. Overlap is allowed with deduplication/provenance. IPC is multivalued, not inherently disjoint; a few classes cannot silently omit the remainder.
- Retrieve PNs through supported strategies and runtime pagination/offset limits. Boolean handles remain exclusive. Beyond reachable windows, use verified authorized shards or label a limited window, never a full list.
- Batch actual materials into bulk_filter within runtime input limits and budget, saving inputs/full results/provenance. Documents cannot recover unsearched objects.
- Estimate shard count, reachable bounds and budget first. Resolve a feasible plan before large work with unknown budget; do not recursively exhaust data or add unsupported technical exclusions merely to fit a window.

All hits from one query still do not prove 100% true recall; this addresses known-result window coverage only.

## 4. Preserve official Screening evidence

New search paths require actual bulk_filter or valid old receipts for the same proposal/scope/query/mode. Save tool, full credential-free request, input version, response, success state, query/window and returned list. Narrative completion or search/semantic ranking cannot replace receipts.

Use purpose="fto", proposal text/attachments and patents for all-claim Screening. There are no instruction/reference/scope inputs; separately record additional local criteria without claiming backend adoption. Check material retrieval/evidence scope individually; do not assume undeclared IPC/similarity subprocesses. Rescreen saved actual materials with explicit revised criteria and new request versions. User-directed company/module/experience rules may guide rescreening with old/new pools and rationale; field prefilters never replace Screening. Retain remainder for priorities and exclusions for hard scope. IPC, semantic scores, context and unknowns alone do not justify exclusion.

Explicit direct comparison of named patents may enter 7 with “Screening not executed: specified-object comparison.” Generic lists/search results/supplier reports do not automatically qualify. Pure review of existing CC may reuse old results.

Keep hits, requested window, returned candidates, selected count and actual CC count distinct. If a bare list omits processed counts/exclusion reasons, state “Not returned”; 1000−150 does not prove 850 excluded. Returning 150 does not prove only those deserve attention.

## 5. Step 6.5 — Independent strategy interaction

State chain: `Screening success → awaiting_user_strategy → user_confirmed → optional full-text review → batched CC`. All/some applies to returned Screening objects, not the earlier search pool. No fixed total; ≤10 per batch is local verification, not an API limit.

Two independent choices may be answered together:
- CC scope: all current catalogue, or some by assignee/status/authority/manual selection/explicit combination.
- Evidence depth: full-description acquisition/analysis before CC, or no advance full-description analysis while retaining complete claims and necessary interpretive evidence.

Fulltext works with either scope. Wait for missing choices; default neither to all nor first ten. Explicit “all 150, no advance fulltext” needs no itemwise re-confirmation.

### Catalogue and partial selection

- Include all returned candidates in actual source order with provenance. Group order is not global risk rank. Deduplicate cross-group IDs while preserving locations; do not merge distinct national family rights. Do not force new Screening merely for selection UI.
- Rows show stable ID, PN, title, assignee, jurisdiction/status and original order; abstracts may expand. Fetch metadata under tool rules, retaining unknown rows. Distinguish exact/standardized names, owner/applicant, company-tree scope and status source/date. Current tree data does not establish all descendants.
- Clarify AND/OR and assignee matching. Current UI uses OR within a field, AND across fields; text search changes display only. UI supports assignee/status/authority/manual choices; other rules can be recorded in dialogue as reviewable IDs.
- Unknown/unverified metadata does not automatically fail filters. Preview conservatively retains potentially matching unknowns for review; users may explicitly include/exclude them. Unselected means not in this CC, not no risk.
- Before confirmation show total/selected count and list, conditions/unknowns, batches ≤10 and evidence option. Resolve actual budget/workload conflicts without invented prices/times or automatic truncation.
- Resolve one-authority-dominated multi-market windows first under sections 1–3. Selecting all cannot recover unsearched countries/window-external objects.

### Local helper (not MCP)

Read every bulk_filter result fully and reconcile submissions before writing local `step6-final.json`. This is script input, not a tool response schema:

```json
{
  "schema_version": "fto-screening-evidence-1",
  "results_complete": true,
  "sources": [{"path": "/absolute/path/bulk-filter-result.json", "sha256": "actual-file-sha256"}],
  "submitted_patent_ids": ["actual-internal-id"],
  "records": [{
    "patent_id": "actual-internal-id", "pn": "verified-PN-or-empty",
    "decision": "retained",
    "evidence_refs": [{"source_index": 1, "pointer": "/actual/result/path"}]
  }]
}
```

Sources are real receipts/read result files, never locally invented tool judgments. Pointers are real JSON Pointers into those files. Nested text JSON may be separately parsed/saved with original receipts retained. Hash every source, map every submitted object rather than top K, and set results_complete only after completion/full reading/identity coverage checks.

Local decisions: retained, excluded with evidence, unknown retained for review, failed. Map actual judgments/evidence; unknown/failed cannot default to excluded. Every row needs actual evidence; the script checks references, not exclusion validity. Record all results, then expose retained/unknowns. Resolve failures/unparsed identities, never delete failed rows to pass validation.

```bash
python3 scripts/select_cc.py prepare --screening /absolute/path/step6-final.json --case-id case-id --input-version v1 --scope 'Actual countries, authorities, window and gaps' --language en --out /absolute/path/cc-catalog.json --html /absolute/path/cc-select.html
```

The operator verifies semantic mapping to original judgments. Unknown rows remain visible. Optional metadata: `{by_patent_id:{ID:{title,assignees,jurisdiction,legal_status,text,url,source_ref}}}` via --metadata. Repeat --screening for multiple normalized records with their own provenance, not a fabricated merged official receipt. Pass `--language zh` or `--language en` explicitly to match the adopted output language. For another requested language, localize the full selector while preserving its catalogue, selection logic and source evidence.

After actual user reply or submitted UI JSON:

```bash
python3 scripts/select_cc.py confirm --catalog /absolute/path/cc-catalog.json --choice /absolute/path/user-choice.json --user-action /absolute/path/actual-user-reply.txt --out /absolute/path/cc-selection.json
python3 scripts/select_cc.py validate --catalog /absolute/path/cc-catalog.json --selection /absolute/path/cc-selection.json --batch 1
```

Choice schema `fto-cc-choice-3`: catalogue hash, strategy=all/subset, selected_patent_ids, evidence_mode=claims/fulltext; subsets also retain subset_method=manual/filters and conditions. All must equal the whole catalogue. Missing either choice prevents runnable batches. Ordered batches contain ≤10; fulltext validation also needs --evidence under the full-text reference.

The script validates format, all submitted identities, source/result hashes, pointers and selection sets. It cannot authenticate humans, full server-result reading, exclusions, market coverage or legal opinions. Never fabricate actual replies. Reuse real choices and ask only missing fulltext decisions; automated picks are not user choices.

Catalogue/proposal/scope changes create versions and require affected strategy review. Criteria may be reused, but new candidates do not inherit itemwise authorization. Evidence-depth-only changes do not rerun search/Screening. Reuse completed official CC; new description evidence changing interpretation requires row review and opinion history. New proposal facts require a verified new text/attachments version. Interpretive opinions and dependent-claim review remain local; documents/instruction cannot write them back, and rerunning alone does not prove adoption.

## 6. Handoff and delivery

Before 7 show countries/search languages/gaps, prefilter scope if any, N/W, returned M, all/partial/count, fulltext/readiness, batch plan and actual user decision. Do not re-ask settled matters. Pending strategy permits candidates/questions, not CC/report completion.

Every selected object gets the required original/translation/evidence CC regardless of local risk opinion. Retain unselected lists labeled “Not included in this CC”; selected unfinished objects need concrete reasons, never low-risk placeholders.

Step 8 uses ID-matched official results for the adopted list with original fields unchanged; store full-text/local review separately. Denominators are adopted objects. CC completion on returned candidates is not completion of all hits or markets.
