# Step 5 — Query iteration

Read only when enabled; default simplified mode skips this step. Use `search_patent`/`fetch_patent` for evidence; fixed sampling, coverage and missed-hit diagnosis are local, not returned tool fields.

Reuse T/L/P/C/LS. Q0 is the adopted complete starting query; Q=Q0. Preserve fixed scope F and technical expression B separately when reliably separable. Keep candidates separate from adopted queries.

## 5.0 Initialize one fixed sample

Under current search definitions, create one independent semantic sample from P with fixed scope equivalent to Q0, no family collapse, at most 200 publications under actual pagination capability. Scope includes all adopted authorities/statuses/dates/assignees; do not omit unsupported conditions. If structured filters cannot express equivalent scope, stop with the specific gap rather than evaluating against a broader sample.

Save requests/receipts, exact ID-to-PN mapping, order, time and scope. S is this fixed publication set; never resample to improve metrics. Unresolved identities, partial paging failure, inconsistent counts or fewer than ten samples stop optimization. Users may choose repair or explicitly skip and retain Q0. This is a semantic-search window, not a human-labeled relevance gold standard.

## 5.1 Initial metrics (round 0)

Construct a sample restriction using verified publication-number Boolean fields with full country/kind codes. Execute Boolean-only queries for:

- Fixed scope F intersected with sample restriction → reachable set U.
- Complete Q intersected with sample restriction → hit set H.
- Complete Q alone → available total N.

Sample restrictions are for evaluation only, never final Q. Do not concatenate opaque builder handles. If legal fixed-scope/sample expressions cannot be constructed, stop. Retrieve complete intersections within runtime query-length/page limits; if needed, split into disjoint PN batches, verify identities and merge all batches. Sample-query totals are not N.

Compute `coverage=100×|H|/|U|`, misses `U−H` locally. Require H⊆U⊆S, all batches complete and nonempty U. Partial failures/unresolved identities invalidate the metric. Retry a side-effect-free read once, then stop; failed batches do not supply zeroes.

Save sets, formula, provenance and calculation time. Label “fixed semantic-sample coverage,” not true database recall or legal-risk coverage. Assess query breadth locally from actual technical conditions and N, with reasons; do not invent a tool breadth label.

## 5.2 Convergence and stopping

Stop the main loop after a valid evaluation meets any condition:

- Coverage ≥85% and evidence-based local checks find no overly narrow query.
- Two consecutive valid rounds show no increase.
- Five main query-change attempts are reached.

85 is a working sample threshold, not proof of full recall. Every edit, syntax correction and rejected candidate counts toward five; read retries cannot become unlimited optimization. Partial failures are not valid rounds and cannot justify further changes. Window/workload checks remain independent even after coverage passes.

If the target is unmet, show actual metrics/gaps and let the user accept the current state or revise input. Do not assume remaining misses are legitimate exclusions. Finalization uses only the last adopted, validly evaluated query.

## 5.3 Diagnose misses

Use `fetch_patent` on at most ten valid misses to check actual titles, abstracts, classifications and necessary text. Diagnose terminology/fields/relationships/omissions locally. Test supported clauses only within the same fixed scope and missed set, recording actual queries/hits.

Fixed scope cannot be relaxed as a technical condition. A blocking clause is a diagnostic clue, not proof that the patent should be retrieved. Without misses/evidence, do not invent edits; missing fields are unknown.

## 5.4 Candidate rewrite

Change one supported clause/variable; field edits and synonyms take separate rounds. Preserve every fixed authority/status/type/assignee/date condition. Where domain terms are mandatory, check relevant classification OR fallbacks. Do not promote product names, active ingredients or exploratory alternatives to mandatory AND conditions without basis.

Save complete before/after queries and rationale; Qcandidate does not overwrite Q. Do not reverse-engineer evaluation queries from answer keys or known missed titles; label such runs diagnostic experiments, not independent validation.

## 5.5 Execute and check fixed scope

Under main Step 4, verify parentheses, language and scope on every OR branch, then execute Qcandidate in Boolean-only mode. Only successful, scope-preserving candidates proceed to evaluation. Do not invent auto-repair/validity fields. Preserve errors; failed candidates do not replace adopted Q. Syntax fixes still consume attempts.

## 5.6 Evaluate and adopt

Repeat 5.1 with identical S/F and the candidate. Unexpected U changes require reachability checks, not a new denominator to fake improvement. Stop if comparability cannot be restored. Once valid, record query/sets/N/reasons and decide adoption; do not automatically adopt lower coverage or distorted scope. Update Q/N/metrics only when adopted, then return to 5.2. Failures preserve valid records.

## 5.7 Final recall expansion (once at most)

If valid misses remain, retrieve actual details for at most 15 and identify supported terminology gaps from titles/abstracts/classifications/necessary text. No evidence means no expansion.

With a clear blind spot, create one supplementary candidate. If scope F and technical B are reliably separable, use `F AND (B OR supplementary_technical_conditions)`; never OR an unscoped clause onto the complete query. If separation is unreliable, do not automatically expand.

Apply 5.5/5.6 again. Failure does not replace adopted Q; disclose the gap and stop without a new loop.

## Deliverables

Show rounds, complete-query references, edit reasons, actual total hits, local sample coverage, validity and adoption. Include S/U/H sizes/provenance, final Q/N, stop reason and unresolved gaps. If the target is unmet and no acceptance is recorded, do not automatically start Screening.

Attach final executable query, real search receipts and local iteration history; local history is not a tool-returned field.
