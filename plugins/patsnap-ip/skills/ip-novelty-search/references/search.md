# Search methods

## Organize queries and converge

Investigate decisive structures, connections, positions, action conditions and process relationships of the complete solution. Consider the primary combination, independent methods and valuable alternatives separately; verify disclosure assertions about existing art. Local queries may be compressed but do not represent the whole disclosure.

Select semantic discovery, exact terms, field filters, Boolean queries, further original reading or citation expansion according to uncertainties, without fixed three-round or Top5 rules. If a leading conclusion depends on another document lacking a relationship, seek the counterexample most likely to change it. Do not add fixed recheck rounds once evidence is sufficient.

Retrieval and reading are not limited to five documents. Rank strong candidates by decisive-relationship coverage, evidence adequacy, complementary differences and independent-method value; this order is not the service's original ranking. Check other strong candidates after identifying a source family. Converge when remaining uncertainties are unlikely to change the main judgment, without filling a quota.

## Key `search_patent` bindings

| Value in `search_strategy` | Required parameter |
| --- | --- |
| `semantic` | `semantic_query` |
| `keyword` | `keywords` |
| `filter` | `filters` with at least one actual field, or supported `domain_filters` |
| `boolean` | `boolean_query`, with strategy exactly `["boolean"]` |

Do not pass parameters for unselected strategies. Boolean mode must not mix semantic, keyword, filter or domain parameters.
For ordinary technical topics prefer semantic plus keyword retrieval: preserve complete intent in semantic text and complete concepts/necessary limitations in each keyword, rather than broad component words that retrieve independently. Without language restrictions, supply core-concept equivalents in Chinese, English and Japanese as the tool requires.

Semantic and keyword routes may retrieve independently; one is not a hard constraint on the other. Put metadata restrictions in actual `filters`; assignee/date/IPC prose in semantic text is not a filter.

```json
{
  "search_strategy": ["semantic", "keyword", "filter"],
  "semantic_query": "Brackets on the left and right sides of a tray jointly support an open lid to prevent it from sagging",
  "keywords": ["托架承托开启盖板", "brackets supporting an open lid", "開いた蓋を支持するブラケット"],
  "filters": {"date_type": "publication", "date_to": 20201231},
  "limit": 20,
  "offset": 0,
  "collapse_family": false
}
```

The example date illustrates a user-supplied cutoff, not a default. Paginate with `limit` and `offset` under the current definition and record actual returned scope; one page is not the full set. Normally rank by relevance; switch to dates/citation counts when requested.

## Fields and Boolean queries

Construct executable Patsnap expressions using current field documentation, without requiring another query-builder tool. Use verified fields/syntax only; preserve user-provided executable queries. Pass pregenerated opaque references completely unchanged, without parsing or concatenation.

- Use publication dates through `filters.date_type=publication` or Boolean `PBD`; filing/priority dates do not replace publication eligibility.
- For unresolved names use supported name fields; do not invent `assignee_ids` or company trees.
- `ANC` is current-assignee name; `ANCS` and `ANCS_ID` require resolved identities. Use supported `TREE@` only for confirmed group scope.
- IPC and CPC differ. Use only allowed classification restrictions; do not narrow all retrieval independently.
- For zero hits, first check terminology, entity scope and fields; do not silently drop hard restrictions.
- If the current tool requires describing domain capabilities first but the target MCP exposes no corresponding tool, do not construct `domain_filters`. Use supported ordinary retrieval and disclose specialized-filter coverage limits.

## Backward and forward citations

Use `search_patent` directly, with direction relative to the seed:

```json
{"search_strategy":["boolean"],"boolean_query":"B_CITES:(US6394621B1)","limit":20,"offset":0,"collapse_family":false}
```

`B_CITES` returns documents cited by the seed; `F_CITES` returns documents citing the seed. Put publication cutoffs in the same Boolean, e.g. `B_CITES:(US6394621B1) AND PBD:[* TO 20000101]`. Keep `*` unrestricted below, without inventing a lower date boundary.

Save seed, direction, expression, date handling and pagination. Later forward citations are leads, not automatically prior evidence. Read candidates with `fetch_patent`; citation-count thresholds, topical similarity or shared assignees do not establish citation relationships. There is no need to obtain citation lists through `fetch_patent.relations`.

Field directions: [Patsnap Types of Citation](https://help.patsnap.com/hc/en-us/articles/12479407137949-Types-of-Citation).

## Reading and process records

`fetch_patent` returns text/bibliography by default; include `media` only for original images/PDFs. Media URLs are source leads; obtain, read and save actual material before using it as visual evidence. Technical summaries are not originals; do not measure ratios from undimensioned schematic drawings.

Each round states “verification objective → actual retrieval/reading → findings and next step.” Preserve real requests, complete structured receipts and failures. Count total hits, current-page returns, deduplicated candidates and formal comparisons separately. Failure is not zero hits; unknown counts remain unknown.
