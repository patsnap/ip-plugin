# Changelog

## v1.0.3

- **Plugin discovery.** In marketplaces that index plugin keywords, you can find the Patsnap IP Plugin by searching for terms such as `novelty search`, `patent portfolio` or `FTO`.
- **Novelty reports.** Publication links and comparison views now use the spelling “Patsnap” consistently.

## v1.0.2

- **Offline novelty reports.** Generate a single HTML file from the bundled template without installing additional packages. Open the report offline to review findings alongside their supporting evidence.

## v1.0.1

- **QwenWork support.** Import the ZIP into QwenWork to use the seven skills. If you need to configure the `patsnap-ip` connection manually, use the included JSON example.
- **Multilingual novelty reports.** The HTML report cover shows the publication cutoff date and its inclusive boundary in the report language. If no date is set, the cover displays a reminder in that language. The evidence reader now falls back to English for unrecognized language codes in the English edition.
- **FTO screening.** The workflow checks extracted features against the source and flags missing details that affect the search. It also accounts for submitted patent numbers individually and flags incomplete results when a response is truncated.

## v1.0.0 (2026-12-03)

The initial release brings patent and scientific literature research to Claude Code, Codex and WorkBuddy. The plugin is available in English and Chinese. Users authorize the Patsnap MCP connection in their browser.

- **Search and read sources.** Find patents and papers, read claims and descriptions, and look up patent families, legal status, assignments and licenses.
- **Check an invention or product.** Run a novelty search with separate assessments of novelty and inventive step, screen patents for freedom to operate (FTO), or investigate evidence of use by mapping product evidence to claim features.
- **Plan and review research.** Analyze a competitor’s technology, plan a patent portfolio, identify potential inventions in R&D material, or review a search report against its cited sources.
- **Inspect the evidence.** Novelty reports link findings to passages or figures and identify missing evidence. FTO searches provide an HTML preview of the claim chart before the user chooses a final format.

See the [installation instructions](README.md#installation) and [skill guide](README.md#which-skill-should-i-use).
