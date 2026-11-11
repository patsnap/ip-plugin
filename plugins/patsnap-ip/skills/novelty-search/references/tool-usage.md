# Tool usage

Read when first using adaptation scripts in Steps 2, 4 and 6. This file defines handoffs and local mappings; runtime schemas govern full parameters. Analysis tools also follow the [public contract](analysis-tools.md).

## Originals, adapted data and local analysis

Save complete requests, responses and sources before converting report fields. Scripts use only the Python 3 standard library, require no extra dependencies and connect to no service. They read `structuredContent`, a unique JSON text payload or an already parsed business object. Unknown structures, failed responses and missing required fields fail rather than guessing.

`raw_results` stores complete originals. `feature_extract_result`, `search_results` and `feature_comparison_result` are local adaptations. Summaries, keywords, Boolean-round rationales and reviews are sourced local analysis, not tool output. Write state with `workflow_state.py set` without overwriting originals.

Replace path placeholders with actual absolute paths. Prefer UTF-8 files and `--text-file` for multiline proposals; never interpolate unescaped user text into shell commands.

```bash
python3 <SKILL_DIR>/scripts/workflow_state.py init <STATE_PATH>/workflow_state.json --task-id <TASK_ID> --text-file <TECH_TEXT_FILE> --language EN
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json raw_results.feature_extract <RAW_RESPONSE_JSON>
python3 <SKILL_DIR>/scripts/adapt_mcp.py feature --response <RAW_RESPONSE_JSON> --out <FEATURES_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json feature_extract_result <FEATURES_JSON>
```

For `partial` responses, adapters process returned usable objects only. Also preserve `errors`, item failures and coverage limits in original state and `failed_searches`. Successful conversion does not erase partial execution. Download URLs retrieve complete evidence from that call; they are not downstream result-set references.

## Search and three-round Boolean fusion

`search_patent` returns `data.docs/total_hits/returned_count`. Totals may be null; never substitute list length. Follow current pagination limits and record actual coverage. Defaults of 50 semantic patents, 50 patents per Boolean round and 30 papers are lightweight samples, not exhaustive retrieval. Use consistent publication counting with `collapse_family=false`; if family collapse is needed, state the convention without calling a sample all families.

```bash
python3 <SKILL_DIR>/scripts/adapt_mcp.py search --response <SEARCH_RAW_JSON> --out <PATENTS_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json search_results.semantic <PATENTS_JSON>
```

Construct and execute each of three rounds sequentially. Pass the actual `data.boolean_query` unchanged to the exclusive Boolean strategy. `reference_query` is display-only. Local request record:

```json
{
  "round_no": 1,
  "query": {
    "query_no": "BQ1",
    "query": "actual returned reference_query",
    "boolean_query": "complete actual returned boolean_query",
    "reason": "local adjustment rationale based on prior hits and samples",
    "source": "local_analysis"
  }
}
```

```bash
python3 <SKILL_DIR>/scripts/adapt_mcp.py boolean --response <ROUND_SEARCH_RAW_JSON> --state <STATE_PATH>/workflow_state.json --request <ROUND_REQUEST_JSON> --out <ALL_ROUNDS_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json search_results.boolean <ALL_ROUNDS_JSON>
```

Save a successfully converted round before starting the next. Deduplicate across rounds by real ID; rank using local `sum(1/(60+rank))`, breaking ties by ID. Preserve full per-round `patents`; store cumulative results in the current round’s `merged_patents`. On failure, save `status="failed"`, empty `patents`, error and the prior `merged_patents`, with `hit_count=null` and returned count 0. Write the complete array through the state script; do not fabricate a success response for the adapter.

Step 5 uses weighted fusion of semantic and Boolean results, selecting Top50 by default without replacing originals. When service scores are absent, use ranks. `final_score` and `boolean_fusion_score` are local ranking values, not technical similarity or grant probabilities.

## Feature disclosure comparison

Save complete selected patent objects in `comparison_patents` first. Default to five; the actual user selection takes precedence. Call `claim_chart(input={purpose:"novelty",text:<original proposal>,patents:<actual UUID/publication-number array>})`, optionally with authorized attachments for that proposal. Do not submit papers, keyword lists, control instructions disguised as proposal facts or undeclared parameters.

```bash
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json comparison_patents <SELECTED_PATENTS_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json raw_results.claim_chart <COMPARISON_RAW_JSON>
python3 <SKILL_DIR>/scripts/adapt_mcp.py comparison --response <COMPARISON_RAW_JSON> --state <STATE_PATH>/workflow_state.json --out <COMPARISON_JSON>
python3 <SKILL_DIR>/scripts/workflow_state.py set <STATE_PATH>/workflow_state.json feature_comparison_result <COMPARISON_JSON>
```

The tool extracts `proposal_features` internally. The adapter verifies full feature text, normalizing whitespace only, and aligns through `proposal_feature_ids`, never array position or model estimation. Rewritten, split/merged or duplicated features that cannot be uniquely matched retain originals and remain pending in the report for human review. Different IDs with uniquely identical text may align deterministically.

Mappings: `disclosed → public`, `partially_disclosed → partial`, `not_disclosed → not_public`, `unknown → unknown`. Conflicting rows, missing verifiable affirmative quotations, missing documents and document errors stay unknown. Keep failed-document columns and original `patent_evidence`, `comparisons` and reasons. Do not turn `general` importance into common knowledge. Abstract search snippets do not replace description evidence.

## Report

Include proposal summary, review, suggestions, evidence map, matrix, search overview, references and disclaimer. Separate partial disclosure and unknowns. Empty/all-unknown comparisons block export of a complete novelty/inventive-step report. Show only actually executed queries and returned URLs. Retain web nonexecution reasons; user-supplied materials are not search hits.

HTML inlines CSS and the logo for offline reading and provides expandable source evidence. The template is English, while the shared renderer also contains Chinese generated labels and fallback copy. It does not automatically translate the complete report: locally translate generated prose, labels and HTML lang to the adopted delivery language and verify before delivery. Preserve source titles, quotations and provenance.
