# Writing the changelog

[CHANGELOG.md](CHANGELOG.md) is for people who use or integrate the plugin. For each entry, ask what readers can now do, what change they will notice, or what they need to do when upgrading. If none of these applies, the entry can usually be omitted.

## Choosing entries

| Include | Usually omit |
| --- | --- |
| A new client, workflow or deliverable, with any conditions for using it | Files added or configuration fields edited to implement the same feature |
| Changes to search, analysis, reports or authorization. For a fix, describe when the problem occurred and what changed | Refactoring, moving reference material, updating tests, packaging or tagging |
| Breaking changes, new defaults or removals, with the action affected users should take | Routine icon updates, listing links, a license file bundled with the ZIP or the language of setup instructions |

Make exceptions when the impact warrants it. A change in license terms or a fix for a broken link that prevented authorization is worth reporting. Moving a file or adding a listing link rarely needs its own entry.

## Evidence and language editions

- Compare the previous release tag for the same language with the commit being delivered. Use commit messages to locate changes, then check the resulting diff. Exclude changes that were reverted or left out of the delivery.
- Write in English on `main` and `release-en`, and in Chinese on `release-cn`. Localize shared changes. Report edition-specific behavior only in the edition where it changed. Claims about performance, search quality or compatibility need supporting tests or measurements.

## Format and wording

1. Put the newest version first under a level-two heading such as `## v1.0.1`. Once the release date is confirmed, it can be added in the existing format, as in `## v1.0.0 (2026-12-03)`. Leave temporary status labels and placeholder dates out of release copy.
2. Write one bullet per user-visible change. Start with a short bold label, followed by one or two sentences describing the behavior. Combine changes that serve the same purpose. For example, QwenWork support and its manual connection example belong in one bullet.
3. Include the shortest useful action when setup or migration is required. Keep detailed steps in the installation or upgrade guide. Use “ZIP” for the file format and backticks for exact tool or connection identifiers.

Example:

```markdown
## v1.0.1

- **QwenWork support.** Import the ZIP into QwenWork to use the seven skills. If you need to configure the `patsnap-ip` connection manually, use the included JSON example.
```

Before finalizing, check the version, applicable edition, evidence and user action for each entry. Remove duplicates and preserve the historical record for earlier releases.
