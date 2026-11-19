---
name: ip-fto-search
description: "Use for FTO research on a single confirmed product configuration and specified manufacturing, sales or use countries. Bind the separate fto-search service, run official screening, preserve client-selected claim-analysis scope and produce the actual official report plus evidence review. Disclose coverage and product gaps; do not guarantee non-infringement or exhaustive retrieval. Proposed workflow; apply the local MC/Skill/ip-fto-search execution contract. Runtime binding and channel availability remain unverified."
metadata:
  version: "2.0.0"
---

# FTO Search

## MCP protocol boundary

The runtime MCP protocol is the sole source of truth for inputs, outputs, enums, limits and response structure. This Skill defines business orchestration, decision rules and evidence boundaries. It does not copy tool schemas, fix parameter names, assume response paths or turn current capability limits into permanent rules.

Read the current protocol before each call and use only declared inputs. Save complete raw receipts and check completion, object coverage and evidence identity against the actual response structure. Follow protocol changes at runtime; parameter changes alone do not require rewriting the Skill unless business semantics also change.

## Tool routing

| Stage | A1 tool | Responsibility |
|---|---|---|
| Technical features | `extract_technical_features` | Extract traceable features from text and attachments |
| Keyword expansion | `keyword_expansion` | Expand synonyms, related terms, broader terms and target-language expressions |
| Boolean construction | `build_patent_boolean_query` | Convert frozen technical concepts and combination logic into a patent query |
| Patent retrieval | `search_patent` | Execute Boolean, semantic, keyword and structured-scope retrieval |
| Patent full text | `fetch_patent` | Obtain originals, bibliography and relationship evidence |
| Lifecycle | `fetch_patent_lifecycle` | Check current claim versions, legal events and ownership records |
| Screening | `fto_patent_screening` | Screen candidates by whether claims may cover the solution |
| Claim Chart | `claim_chart` | Compare claim limitations with target-solution facts item by item |

If a necessary tool is missing or its current protocol cannot support the step, record the specific gap and stop the affected dependency chain. Do not guess or fabricate results using another tool. See [Tool usage](references/tool-usage.md) for calls and handoffs.

## Scope and entry points

Default path: **input card → technical features and retrieval units → keyword groups → independent Boolean and semantic retrieval → candidate union → FTO Screening → client selects CC scope and full-text strategy → Claim Chart → local report.**

| Existing material / objective | Entry |
|---|---|
| Technical solution | Begin with feature extraction and search planning |
| Executable query | Check technical logic and scope, then execute and retrieve |
| Client patent/application-number list | Build an exact OR query from original numbers and verify identity; fetch full text when requested, or enter Screening for FTO |
| Direct comparison of specified patents | Verify identities and originals, then enter Claim Chart; disclose that Screening was not run |
| Existing CC | Verify solution, identities, versions and evidence; redo only missing or changed objects |
| Existing FTO report | First list assertions and evidence; pure review does not automatically expand into a fresh search |

For client lists preserve original rows, column names, order and file version. OR the numbers; do not expand terms, substitute families by default, or add unauthorized jurisdiction, status, date, assignee or technical conditions. Count only actually returned, identity-verified objects as imported. Disclose blanks, malformed entries, duplicates, unresolved identities, version mappings and out-of-input objects separately. Original-text delivery must come from the full-text tool; search abstracts/snippets are not originals.

## Stage 0: Input card and scope

Read the [input card](references/input.md). Fix a single product/configuration, assessed activities, manufacturing/sales/use countries, search authorities, assessment date, input/output/search languages, existing assets, CC scope and full-text strategy status.

If the user only says “Europe/EU/EP/EPO,” distinguish actual operating countries from document authorities. Searching EP documents alone does not cover every European market or replace national-route, unitary-effect or UPC checks. Chinese input, user location, historical cases and initial hits do not default scope to CN.

Generate a local case ID and associate complete requests, receipts, input versions and identities with it. It is for audit only and does not automatically become an MCP input.

## Rules throughout

- Version solution, query, scope, candidate window and client selections; downstream uses frozen versions only.
- Separate language and geography. Regional preferences in synonym expansion do not define search scope.
- Execute Boolean, semantic and keyword routes independently according to their meanings, without score fusion. Use current structured search scope for jurisdiction, legal status and dates, outside the technical Boolean.
- New queries first require retrieval units and combination logic. Do not AND all product features or flatten unrelated concepts into one OR.
- Record search hits, retrieved patents, Screening returns and CC selections separately; do not infer one from another.
- Nonreturned, unresolved, failed and unselected objects are not low risk.
- CC covers every client-adopted object. Local verification batches are allowed; a default top-N cutoff is not.
- Tool judgments are not final legal opinions; verify original claims, product facts, adopted versions and lifecycle.
- Stop dependent work on tool errors, business failures, partial returns or unparseable structures; failure is not an empty result.

## Step 1: Organize the solution (local, as needed)

For difficult material, images or multiple configurations, organize “use/object—components and relationships—operation/conditions—problem/effect—unknowns and alternatives.” Preserve originals, locations and fact nature; image interpretation is not verbatim evidence. Use clear text directly, without a separate polishing tool.

## Step 2: Extract technical features

Call `extract_technical_features`. Check objects, actions/relationships, conditions, configurations, structure, algorithms, materials, processes and applications against the original solution. Every adopted feature must trace to text or an attachment location. Resolve untraceable features, incomplete analysis or missing decisive dimensions without inventing features.

Maintain a local retrieval-unit table: `unit ID | source location | feature pointer | object/relationship/condition | domain/core/implementation/support | linked units/incompatible configurations | retrieval purpose`. Treat independently protectable components, relationships, methods, materials or algorithms as independent risk directions. Tool scores do not automatically establish globally mandatory features.

## Step 3: Expand keywords

Call `keyword_expansion`. Check meaning, entity roles and provenance against original features; expanded terms do not become product facts. OR synonyms within a concept, AND distinct concepts needed for one unit's technical meaning, and normally OR independent risk directions. Do not combine independent roots into a nonexistent exact long phrase.

Perform one targeted language-expansion round for confirmed markets. For each priority search language check roots, synonyms, broader terms and decisive relationships. EP document retrieval prioritizes English/German/French; supplement for actual countries using local languages and verified index coverage. Do not infer regional preferences before geography is confirmed.

See [Query construction](references/query-construction.md).

## Step 4: Boolean and semantic retrieval

Freeze a local search plan first. Technical baseline:

```text
K = K1 OR K2 OR ... (independent risk directions)
Q_tech = (D AND K) OR (C_cls AND (D OR K))
SCOPE = confirmed jurisdiction, legal-status and date scope
```

Without confirmed scope, execute technical queries only. Do not default to CN or replace “global” with a finite country list. Classification is a technically constrained supplementary branch, not a global AND gate or bare classification route.

Send frozen term groups, intra/intergroup logic, text fields and classification systems to `build_patent_boolean_query`. Do not have it encode jurisdiction, legal status or dates into the technical Boolean. Check generated Boolean semantics, phrases, systems and languages; correct natural-language intent if it drifts, rather than editing opaque references.

Execute the technical Boolean and confirmed scope with `search_patent`. Distinguish normal zero hits, syntax errors and service failures. Do not remove scope or OR every term to force hits. For separately executed branches, deduplicate complete patent identities and preserve provenance, original ranks and reachable windows; overlapping counts cannot be added as a union total.

Generate single-focus natural-language semantic queries using [Semantic retrieval](references/semantic-retrieval.md). Execute independently and merge with Boolean results by identity only. Generation may use solution facts, features and receipted public-patent probes, never GT, missed-document titles, target patent numbers or client conclusions. Runtime MCP defines retrieval windows and pagination. When the actual union exceeds Screening resources, use frozen tiers and round-robin routes within tiers to select the submission pool; retain the remainder as unsubmitted.

Read [Query iteration](references/query-iteration.md) only when optimization is explicitly requested. Fixed-sample metrics are local diagnostics, not true database recall.

## Step 5.5: Field prefiltering (optional)

Use explicit client assignee, classification, authority, status or date conditions to control Screening inputs. Separate hard restrictions from priority groups; retain remaining groups and do not treat missing metadata or AI inference as failure to qualify. Apply only structured capabilities explicitly supported by the current search protocol. See [Scope and selection](references/screening-selection.md).

## Step 6: FTO Screening

Submit actually retrieved and identity-verified search/list candidates to `fto_patent_screening` under its current protocol. Do not present opaque Boolean-builder references as raw screening queries or fabricate fields absent from the protocol.

Reconcile submitted, returned, unresolved, nonreturned and out-of-input objects, version substitutions and many-input collapses. For each candidate check adopted document version, claim basis, missing product facts, rationale stability and processing completeness. Mark unavailable tool content as not obtained, without fabricating it locally.

## Step 6.5: Client selects CC scope and full-text strategy

After Screening succeeds and the complete candidate catalog is fixed, obtain two independent client decisions:

1. CC for all candidates or a subset selected by conditions/manually;
2. Whether to obtain and analyze selected patents' complete descriptions before CC.

Do not call Claim Chart without a client decision. Do not default to all, top-N, silence or timeout. Local `scripts/select_cc.py` can freeze catalogs, choices and batches; it validates local records, not the MCP protocol or authentic human authorization.

## Step 7: Claim Chart

Call `claim_chart` in frozen-list order using the current protocol. Preserve each batch's complete raw receipt and verify completion or explicit errors for every adopted object. Stop dependent batches on partial returns, timeout or identity mismatch; a receipt ID or download link does not prove analysis completion.

Also use `fetch_patent` for complete adopted claims and necessary descriptions, and `fetch_patent_lifecycle` for current legal/procedural status. For selected full-text enhancement, first read [Full-text review](references/fulltext-review.md). Follow [Strong-evidence CC](references/claim-chart.md) to retain originals, dependencies, complete translations, product evidence, interpretation conditions, unknowns and local review. Separate tool results from local legal/technical opinions.

## Step 8: Local report

Generate Markdown/HTML using the [unified template](assets/report-template.md). If Word is requested, use available document capabilities and actually open the result for verification. Cite the adopted solution, final query/scope, actual candidate window, complete Screening receipts, client choices, all CC batches, full-text and lifecycle evidence.

Identify unsearched, unretrieved, nonreturned, unselected, CC-failed and evidence-pending objects. “All selected CCs complete” does not mean all search hits, worldwide markets or products are cleared.

## Failure and recovery

- Missing tools or unsupported steps: record facts and stop affected chains; do not substitute another stage.
- Retry side-effect-free reads once with the original request. If Screening/CC status is unknown, inspect saved receipts before resubmitting.
- Reuse completed nodes with identical inputs. Redo only affected downstream work after solution, jurisdiction, query or candidate-version changes.
- Label each step complete, reused, not run, awaiting selection or blocked. Technical analysis is not a final legal opinion.
