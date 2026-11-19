# Tool usage and handoffs

Read before first calls and after protocol changes. The runtime MCP protocol is the sole source for inputs, outputs, enums, limits and response structures. This document defines routing, evidence and handoff boundaries, not tool schemas.

## Routing

| A1 name | Responsibility |
|---|---|
| `extract_technical_features` | Extract traceable technical features |
| `keyword_expansion` | Expand keywords, synonyms and target-language terms |
| `build_patent_boolean_query` | Convert frozen technical concepts and logic into queries |
| `search_patent` | Search and obtain actual candidate identities |
| `fetch_patent` | Obtain originals and necessary relationship evidence |
| `fetch_patent_lifecycle` | Check current claims, procedures, legal events and ownership clues |
| `fto_patent_screening` | Screen FTO candidates by potential claim coverage |
| `claim_chart` | Compare claim limitations with solution facts item by item |

## Calls

- Read current protocol before calling; use declared inputs only. Do not infer parameter names, defaults or limits from this Skill.
- Preserve complete requests and raw receipts. Local case IDs, retrieval units, selection manifests and review opinions are not automatically MCP inputs.
- Check business completion, object coverage, identity and errors against actual response structure. Do not recursively guess values from hardcoded paths.
- Tool errors, business failures, partial returns, unparseable structures and missing decisive evidence are not empty results. Stop dependent work and disclose specific gaps.
- Follow changed protocols. Update the Skill only when business semantics, routing or evidence boundaries change.

## Handoffs

- Reuse upstream results only through a handoff supported by both tools' current protocols. If lossless transfer is impossible, stop; do not reconstruct fabricated inputs from display summaries or local inference.
- Use opaque query references only through allowed paths, without parsing, concatenation or presenting them as raw queries.
- Before Screening/CC, verify complete identity, document version, source branch and actual retrieval window.
- Claims, descriptions and other originals require the full-text tool. Search snippets, Screening summaries and third-party paraphrases are not originals.
- Legal-status abbreviations do not replace lifecycle checks. Judge current claims, version changes and procedural events from actual tool evidence.

## Business boundaries

- Keyword-expansion regional preferences do not define search geography. Without confirmed geography, do not infer it from language, location or hits.
- Execute Boolean, semantic and keyword routes independently and merge by identity only. Use structured scope for jurisdiction, legal status and dates.
- Import client number lists by exact OR and identity verification, without term expansion, default family substitution or unauthorized scope.
- After Screening, obtain client CC-scope and full-text choices; do not default to all or a top-N subset.
- Claim Chart covers the frozen list and retains original claims, product evidence, dependencies, interpretation conditions and unknowns. Tool judgments are not final legal risk.
