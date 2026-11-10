# Public three-tool contract

Read before the first relevant FTO or project-novelty call. Runtime schemas are the invocation source of truth; this reference describes the current public interface only. Even if a client still advertises legacy compatibility, use the purpose-based input below. If the current form is missing or actually rejected, record the environment, definitions and receipt, then stop affected steps. Do not revert to legacy fields or change identity to bypass controls. Verify service deployment, Hub definitions, business behavior and downloads separately.

## Inputs and purposes

All three tools have one top-level input. purpose is required: novelty for novelty analysis, fto for FTO. At least one of text/attachments must be nonempty and describe the same actual proposal. Attachments use authorized readable HTTP(S) URLs with order, source and version retained.

- feature_extract accepts purpose/text/attachments and extracts proposal features, with no public patent-claim decomposition mode.
- bulk_filter also accepts exactly one of search or patents. search contains an actual query and optional jurisdictions/legal_statuses. patents contains real UUIDs/publication numbers or objects containing exactly one of patent_id/publication_number.
- claim_chart also requires patents. The service obtains patent content and extracts features internally; it does not require an earlier feature_extract call. When the workflow needs a feature table, still extract it at the business step and check actual downstream content.

Do not submit documents/reference/mode/scope/language/instruction/extraction_instruction/features/filters/top_k, result_id or collection. The new service also rejects mixed old/new fields. Apply custom filters, jurisdictional interpretation and supplemental opinions in search or local review, never control instructions/candidate originals disguised as proposal facts.

novelty screens full-text technical relevance and compares proposal features with patent descriptions for disclosure. fto conservatively screens all claims for possible coverage of actual implementation, but CC compares independent claims only. All objects, all Screening claims and all CC claims are different scopes. Keep sourced local dependent/particular-claim, article and project analysis with unfinished gaps; never claim the tool completed unsupported scope. If a user requested all claims or particular dependent claims, official independent-claim CC is partial fulfillment until sourced local supplemental review is complete. Interface adaptation does not authorize narrower scope.

## Outputs and evidence

One synchronous response. Check status=completed/partial/failed, errors, per-object coverage and unknowns. A successful receipt does not prove business completeness. Read structuredContent or a unique parseable JSON text payload; unfamiliar wrappers stop dependent work.

- feature_extract: data.items[].data={subject,features,warnings}; features contain feature_id/text/importance/evidence, with importance core/general/support. A textual quote is source evidence; an image description is model interpretation.
- claim_chart: data={purpose,proposal_features,patents}; proposal_features appears once, each patent retains comparisons or explicit error. Join proposal_feature_ids/patent_feature/patent_evidence/comparison_result/reason; FTO also needs claim numbers and dependency relationships.
- bulk_filter: read every candidate judgment, evidence, recommendation and itemwise failure. Unknown is not excluded; recommendations are neither all processed results, CC authorization nor legal-risk conclusions.

result_id identifies evidence and complete downloads only, never downstream input. Preserve originals; read actual download_url for complete JSON if needed and separately disclose download_error. Keep finer source locations and local evidence additions separate without rewriting originals. Analysis success does not establish downloadable delivery.

prod_us generates English, other environments Simplified Chinese; fields/enums/original quotations retain their form. Convert local delivery to the user's requested language with labeled translation provenance; do not pass language. Cache behavior is service-configured, and a cache hit does not prove scope/evidence verification.
