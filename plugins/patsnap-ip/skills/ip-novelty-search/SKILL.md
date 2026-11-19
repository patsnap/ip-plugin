---
name: ip-novelty-search
description: "Assess a complete technical disclosure against prior patents, compare its features, verify decisive evidence, and report novelty and inventive step separately in a traceable HTML report. Supports continuation of an existing search."
---

# Novelty Search

Start with complete technical relationships, find the most useful prior documents, verify differences, and then form conclusions.
Use the user's requested language for conversation and reports; default to English. Preserve evidence quotations in their original language.

## Tools and materials

Use these four tools. Their current definitions govern parameters.

| Tool | Purpose |
| --- | --- |
| `extract_technical_features` | Extract features and source locations from the original disclosure |
| `search_patent` | Semantic, keyword, filter, Boolean and citation retrieval |
| `fetch_patent` | Read bibliography, full text and media as needed for known patents |
| `compare_technical_disclosure_to_solution` | Compare individually or in batches using the same disclosure and features |

Use materials returned by these tools for patent searches, text, drawings and PDFs. Local scripts only organize records and generate reports.
If a required tool is unavailable, identify the blocked step. Do not invent legacy tool names or switch to another patent service.

## 1. Understand the disclosure and assessment boundary

Read current and earlier messages, accessible attachments and existing task records to identify:

- Components, positions, connections and interactions, or method actions, sequence and conditions.
- The problem or technical effect; either is sufficient, without requiring quantitative experiments.
- The solution to assess, publication cutoff and explicit search scope.

Extract information already supplied. Do not always display scope selectors or require internal forms.
Ask the necessary questions together and wait before dependent steps only when implementation details are missing, attachments cannot be read, or ambiguity changes the assessment subject. A name, use or expected effect alone cannot support a complete novelty search.

Check for a concrete, inevitable conflict with established natural laws. Explain and stop if one exists; if a decisive condition is missing, clarify only that condition. Incomplete parameters, missing experiments and engineering difficulty alone are not conflicts.
If no cutoff was set, state that no publication cutoff applies; do not substitute today, a filing date or a priority date.
For insufficient input or multiple solutions, read [Intake and assessment subjects](references/intake.md).

## 2. Organize technical features

When extraction is needed, call `extract_technical_features` with the original disclosure and actual drawings. Read the complete structured result and address clarification questions. An existing valid feature list may be reused.

- Preserve each complete technical relationship and its disclosure location; do not fragment features for scores or counts.
- Separate the primary solution, optional improvements and alternative implementations; assess products and methods separately.
- Check for omitted necessary limitations, optional conditions mixed in, or requirements absent from the disclosure.
- Use the same list throughout retrieval, comparison, verification and reporting; revise only when understanding or scope changes.

Do not require itemwise confirmation of an unambiguous list. Save the original disclosure, features, sources and solution scope for later checks.

## 3. Search and select

Read [Search methods](references/search.md) before retrieval. Organize queries around decisive relationships and uncertainties that could change the judgment, without fixed rounds, tool ratios or candidate counts.

- Discover candidates with `search_patent`; semantic queries express complete technical intent and keywords preserve complete concepts.
- Apply user-specified scope and dates in actual requests; reference fields or IPC codes do not automatically become hard filters.
- For strong candidates, use `fetch_patent` to verify text, exact publication number and publication date; request `media` only when visual evidence is needed.
- Extend citations through `search_patent`: `B_CITES:(publication number)` for backward citations and `F_CITES:(publication number)` for forward citations.
- Retain complementary strong candidates based on evidence actually read; explain relevance, key differences and reading depth.

One successful call, an absent word in an abstract, or repeated old candidates does not establish completion. Converge when remaining uncertainties are unlikely to change the main judgment; retain decisive counterexamples.
Normally select no more than 10 documents for formal comparison, without filling a quota. Explain and batch any justified larger set.
Briefly state each round's verification objective, findings and next action. Save actual requests and receipts; tool failures are not zero hits.

## 4. Formal comparison

First read [Disclosure judgments and fact verification](references/comparison.md).
Call `compare_technical_disclosure_to_solution` with the original disclosure and the same features. Reuse actual text/drawings already obtained; otherwise provide a patent ID or complete publication number as the tool defines.
Batch 1–10 documents, associate requests/results by original index, retain successful items and recover only failures.

Check each relationship's status, reason, quotation, figure number, reading scope and overall arrangement. Distinguish explicit disclosure, necessary inherency, explicit differences and silence in the material read; keep evidence gaps unresolved. Retrieval-stage relevance analysis is not complete comparison. Do not repeat the whole comparison without cause after formal results are available.

## 5. Verify decisive facts and form conclusions

Separately verify “not mentioned” findings decisive to a positive novelty conclusion and “necessarily inherent” findings decisive to a negative one.
The Agent actually rereads originals/drawings or recalculates derivations. Save the original judgment, material, rationale and outcome with `method: agent`. Obtain more material, run targeted retrieval or call the existing comparison tool again as needed; this is not an independent review tool.
When facts or evidence change, update affected differences, overall arrangements and conclusions, preserving the original record.

Read [Analysis and reporting requirements](references/report.md) before concluding:

- For novelty, check whether one date-eligible document completely corresponds to the solution in one arrangement; do not combine documents.
- For inventive step, analyze closest art, actual differences, effects, the objective problem and a complete modification or combination path.
- Ease of modification is not disclosure; a partial teaching does not make the complete solution obvious.
- If decisive evidence remains unresolved, state that assessment of the solution is incomplete. Hit ratios or missing material cannot replace judgment.

## 6. Generate the report and continue existing work

Read [Report data and commands](references/report-data.md) and use the existing template to generate a standalone HTML report.
Retain the complete matrix, originals, actual drawings, Agent checks and search appendices. User templates must retain the same evidence and judgments.
The report scripts require Python 3, `markdown-it-py` and `Pillow`; check dependencies first.

Open the finished report and check conclusions, dates, counts, evidence navigation, images and unresolved issues. Deliver an accessible report file. Briefly state the principal conclusions and decisive evidence in conversation rather than pasting the HTML.

For continuation, first read saved disclosure, features, requests, receipts, checks and reports. Reuse unchanged evidence; update only parts affected by changed input, scope, material or judgment. Distinguish reused work from new work. A previous check cannot be reused when it no longer matches current facts.
