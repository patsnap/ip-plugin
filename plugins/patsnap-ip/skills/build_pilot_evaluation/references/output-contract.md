# Word output contract

## Template and input

Deliver a real editable `.docx` with chart images derived from actual calls. `assets/report-template.json` is the sole structural definition of the title, eight sections, captions and column order. `assets/report-template.docx` is its generated blank preview, with no illustrative numbers. Use `evals/sample-session.json` for a synthetic chart example. Regenerate and visually inspect the preview whenever its template changes.

Input contract version is `1.3`. Top-level fields: `template_version`, `subtitle` (null if absent), `chart_data`, `sections`. All eight sections contain `paragraphs` and `tables`; only the conclusion requires prose.

### One source of call facts

`chart_data` contains `coverage` (complete/partial/unknown), `reason` (required for incomplete coverage), and `calls`. Store each included request once:

```json
{
  "id": "C001", "server": "patsnap-ip", "tool": "search_patent",
  "status": "success", "duration_seconds": 2.5,
  "operation": "Search; task T01", "time": "2026-11-06T10:00:00+08:00",
  "business_status": "complete", "adoption": "adopted",
  "result_summary": "Candidates retrieved for subsequent verification.",
  "evidence": "Original call ID or message location"
}
```

- `status`: request execution only; success/failed/cancelled/pending/unknown.
- `business_status`: evidence-supported associated business state; queued/running/complete/partial/failed/unknown/not_applicable. A successful request with queued business work retains both layers. A failed read does not erase a verified business state.
- `adoption`: adopted/partial/not_adopted/pending/unknown/not_applicable, supported by actual adoption evidence. Retrieval is not adoption.
- `duration_seconds`: finite nonnegative number or null; unknown is not zero. `time` preserves available time/timezone or unknown; never infer absent timestamps from duration. Keep essential operation/task and result facts without repeating structured status/duration.
- `server` requires plugin attribution; IDs must be unique and evidence retrievable. Map local IDs to original messages when no native ID exists; do not fabricate native IDs.

Generate charts, tool statistics and individual details from `calls`. `sections.appendix.tables` must be `{}`; do not supply separate `tools` or `calls` tables. Tool names, durations, states and evidence all come from call records. See `evals/sample-session.json` for a complete example.

Other tables use strings with the template's column counts. `statistics.metrics` may be empty; other non-generated tables need at least one row. Unknown/not-applicable facts need an explanation. Do not duplicate all automatic statistics in supplementary metrics. Complete zero-call scope uses `coverage=complete,calls=[]` and generates “No calls”; empty incomplete records show insufficient records, not zero calls.

The generator checks structure, provenance, unique IDs, values and enums and generates factual columns consistently. It cannot authenticate source records or understand contradictions in summaries/judgments. The Agent must verify prose against original evidence; file validation is not business acceptance.

## Charts and concise reporting

- Section 3 embeds one dashboard with total requests, execution-status distribution, calls by tool and known cumulative durations. Horizontal bars start at zero and show counts/seconds and values. Duration coverage is known records / requests. Partial duration data cannot establish a complete time ranking.
- Use short tool labels in charts and a label-to-MCP/tool-name mapping below. Count and duration charts each show their top six tools, aggregating the remainder under the same convention. Do not drop hidden entries. Preserve every tool/request and accessible numeric tables plus image alternative text in the appendix.
- Chart states indicate execution, not business quality. Do not invent radar scores, quality percentages, benefit charts or 3D charts. Unknown costs belong in the evaluation table, not a fabricated pie chart.
- Section 1 usually combines metadata into 3–5 rows; section 2 usually has 1–3 short conclusions. Other sections primarily use tables, without filler introductions. Each cell contains one necessary fact/action and relevant qualifications.
- Individual C001-style IDs normally appear only in the issue table's facts/evidence column and the call appendix. Elsewhere use tool, stage, task or outcome names, e.g. “Search and material retrieval.” Refer to issues by name so readers need not decode IDs. Short chart tool labels are distinct from individual call IDs.
- State scope/counting conventions once in section 1, captions or appendix notes. Expand each issue in the improvement list; elsewhere reference evidence without repeating causes/actions. Let length follow facts; never remove details to meet a fixed page count.

## Required section content

| Section | Required prose and tables |
|---|---|
| Session overview | Objectives/audience; session identity, user and plugin objectives, boundaries/times/timezone, cutoff, included MCP services and attribution evidence, exclusions, source/coverage, skill/tool/workflow versions (unknown if unavailable), evaluation time and template version. |
| Evaluation conclusions | Completion of assigned plugin objectives, key findings and whether plugin results support the decision. No calls means not applicable. Use Met/Partly met/Not met/Unable to evaluate/Not applicable with evidence; no default aggregate score. |
| Call statistics | Plugin MCP counts, states, calls by tool, known cumulative durations and coverage in charts. Supplement only task counts/retries/polling/pagination not already shown. Session elapsed time is not a metric. |
| Execution process | Readable stages explaining objectives, actual sequence/dependencies and recovery; explain justified repetition and changing requirements. Individual links stay in the appendix. |
| Results | Expected/actual plugin tasks/artifacts, business completion, adoption and evidence; separately identify unread results, partial failures and unknowns. |
| Quality, efficiency and cost | At least these three plugin dimensions. Attributable costs need source, currency and measured/estimated labels. No baseline means unable to compare. Exclude external/client-wide costs. |
| Issues and improvements | Only plugin tool/use issues, ordered by impact, with facts/evidence/impact/action. If no issues are found, qualify the reviewed scope; do not invent issues to fill a table. |
| Call details | Complete generated tool statistics followed by one row per attributed in-scope request, reconciling with totals. First cell starts with unique ID, then MCP/tool; retain operation/task links, time/duration/state, result/adoption and original evidence ID/message. Explain local IDs. Mark unknowns. A zero-call explanatory row is not a request. |

Retain the template's opening scope notice. Exclude external/unattributed calls from details. Disclose uncertain attribution only in coverage; do not add such calls as unknown execution states.

Paginate all details within the same Word file, repeating headers. Do not substitute sampling. Reference long raw outputs through retrievable evidence locations rather than copying them into prose; redact sensitive parameters. Every cited issue call ID must resolve to the appendix or separately identified supplementary evidence.

## Generation and acceptance

Requires Python 3, `python-docx` and Pillow; no network, API key or remote write. Prose/charts use the same preflighted font supporting the requested language. If discovery fails, pass `--chart-font /actual/path/font.ttf` (OTF/TTC also supported). Output must end in `.docx`; directories may be created, existing files are not overwritten. Use a new filename. Other Word/chart tools may reproduce the same structure and counting conventions if dependencies are unavailable.

Maintenance command for a blank preview (move the old preview first to avoid overwrite):

```bash
python "$SKILL_DIR/scripts/build_report.py" --template --output "$WORK_DIR/report-template.docx"
```

Never use `--template` for a real report. Defaults: Letter portrait, black headings, 11-point body text, light table headers and gray borders. Allow rows to grow and flow across pages; do not delete content or make text illegible to reduce pages.

English is the default for fixed labels and authored content. For explicitly requested other languages, localize fixed labels, chart messages and prose together while preserving schema keys/enums and evidence originals. Validate the resulting language and font coverage; translating only input prose is insufficient.

Acceptance: reconcile original records/statistics → generate → reopen/check prose and tables → render every page → inspect/fix → deliver Word. Use available rendering tools without requiring a client-specific renderer. If unavailable, disclose incomplete visual review. Structural validation is not validation of real business data.
