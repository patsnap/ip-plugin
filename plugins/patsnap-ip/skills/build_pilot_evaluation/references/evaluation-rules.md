# Measurement and evaluation rules

## Scope and evidence

Establish service scope from the MCP configuration referenced by the owning plugin manifest, then attribute tools using actual client provenance. The current service is `patsnap-ip`. Aliases/namespaces require a verifiable mapping. Identical names, shared branding and external tools used by this skill do not establish membership. Exclude unattributed requests from counts and details; disclose attribution gaps and resulting limits. Do not run new business calls just to establish provenance.

All count, duration, status, task, quality and cost rules below apply only to attributed plugin MCP calls. Exclude other MCP, built-in and local tools entirely; do not create an external-tool evaluation table. Their output may supply context for plugin inputs/adoption. Dependencies do not expand scope.

Record provenance, session boundaries, timestamps/timezone and complete/partial/unknown coverage. Complete records with no in-scope calls mean zero; missing records mean observed counts or “at least N,” not exhaustive totals. Prefer real source call IDs. Otherwise assign local C001-style IDs, explicitly labeled and mapped to original messages.

Merge start/incremental/completion events with the same call ID. Do not merge separate requests just because their parameters match. Where IDs repeat across sessions/subtasks, use provenance plus ID. Attach results and task status updates to their request; they are not additional requests. Skill loading/execution is distinct from tool requests: one skill use is not one API call.

## Counts

| Item | Convention |
|---|---|
| Actual tool request | Count each issued request once, including failures, cancellations and retries; exclude planned or merely mentioned calls. |
| Business task | Link by task identity; submission, polling and page retrieval do not create separate business tasks. |
| Retry | Requires a relationship or explicit contextual evidence; matching parameters alone are insufficient. |
| Polling | Requests for an already submitted task's status; normal waiting is not automatically waste. |
| Pagination | Requests for subsequent pages; streaming chunks are not pagination calls. |
| Batch | Record request count and object count separately; 100 objects are not 100 requests. |
| Child call | Include only attributable plugin MCP requests; an in-scope parent does not make all children in scope. |
| Reuse | Using an existing result without a request adds no count; identify the reused result. |

Default totals use the client-exposed plugin MCP request layer. Do not count local/external wrappers; count their identifiable in-scope MCP requests individually and exclude other requests in mixed batches. Backend requests inside an MCP service are not extra client tool requests. They may explain output but do not expand evaluation to internal dependencies. Without child records, do not infer counts or allocate the wrapper's entire duration to this plugin.

Execution states are mutually exclusive: success, failed, cancelled, pending, unknown. Their sum must equal the request total. Retry/polling/pagination are overlapping additional classifications and must not be added to totals. Missing/ambiguous status cannot imply success.

If showing success rate, default denominator is known completed outcomes at the same layer: success + failed. Show numerator, denominator and cancelled/pending/unknown counts, labeled request execution success rate. Business success needs separate completion criteria; transport or HTTP success does not establish business completion.

## Time

- Use recorded duration or end minus start on the same clock/timezone. Mark anomalous times unknown and explain.
- Sum only known durations at the same request layer. Show requests with duration / total requests; incomplete coverage is not full cumulative duration.
- Session boundaries locate scope, not plugin duration. Never attribute external time or total session elapsed time to the plugin.
- Plugin activity duration may use the union of in-scope intervals, avoiding double-counted parallel overlap. It is not total session duration.
- Report only attributable execution/waiting time. Do not separately evaluate other tools, client model generation or human actions. Do not subtract overlap with other tools from actual plugin-request durations; activity time uses only the union of in-scope intervals.
- Separate observed waiting time for unfinished requests from final completion duration.

## Results and effectiveness

For each assigned plugin outcome, record expected/actual artifact, completion, adoption, evidence and limits. A successful empty result may be valid. Submission without retrieved results is incomplete business work; successful returns with failed objects are partial completion. Complete records with no plugin MCP calls mean zero counts and not-applicable process/results/value, regardless of whether external tools fulfilled the user's goal.

Evaluate information known at the time and the user's last confirmed scope. Do not retrospectively demand unauthorized/unrequested work. User cancellation is not inherently tool failure. Focus on missed requirements, wrong parameters/scope, unread evidence, incorrect result handoffs, duplicate processing and unsupported conclusions.

Every issue needs facts, evidence location, impact and actionable improvement. Severity: high affects key conclusions/main delivery; medium is locally repairable without overturning main results; low concerns presentation/minor efficiency. Missing records limit evaluation; they do not prove execution defects.

## Usage, cost and baselines

Aggregate only usage/cost attributable to plugin MCP requests. Attributable model usage returned by the service may support that tool's costs. Exclude client-wide model usage, other services, session totals and document-generation costs; do not allocate by call share. Avoid double-counting cumulative snapshots and individual usage, or internal costs already included in tool prices. Missing tokens are unknown, not zero; character counts cannot establish exact tokens. Do not sum different currencies directly.

Separate measured and estimated cost. Estimates disclose applicable input/output/cache quantities, unit prices and version/date, currency and formula. Unpriced components are not free. Without prices, report usage/counts only.

Compare efficiency/cost only with a baseline of equivalent objectives, scope and quality. Savings = (baseline − current) / baseline; the baseline must be positive and measurement conventions identical. Without a baseline, state “Unable to compare”; do not invent manual effort, accuracy, recall or ROI.
