# Repository instructions

This repository contains the Patsnap plugin marketplace and the `patsnap-ip` plugin, including skills, client configuration, templates and local scripts. Each skill defines its own workflow in its `SKILL.md` and references.

## Using the plugin

- Follow the [installation steps for the user's client](README.md#installation). Install `patsnap-ip-plugin` from the `patsnap-plugins` marketplace, enable it, and complete OAuth in the browser. In a new session, verify that the requested skill is available. If checking the MCP connection, use a read-only tool with a public example and report its actual result.
- For a workflow such as novelty search, freedom to operate (FTO), or evidence of use, choose the [skill that matches the task](README.md#which-skill-should-i-use) and follow its `SKILL.md`, including user confirmation points. For a single record or fact, use the relevant MCP tool. For example, use `fetch_patent` for a known publication and `search_patent` to find publications.
- If a step fails, tell the user which step failed, what the client or tool reported, what evidence is missing, and how to resume. If access requires OAuth, ask the user to authorize in their browser. An unavailable service is not evidence of zero hits.
- Cite the publication and the passage or figure you actually checked. Never invent a publication number, search result, or citation. Distinguish research findings from legal opinions and flag conclusions that need professional review.

## Working in the repository

- See the [README](README.md) for layout, installation and client checks. Before editing a skill, tool integration, template, script or plugin configuration, read [Skill maintenance](SKILL_MAINTENANCE.md) and the affected files. Business tasks only need the resources for the selected skill.
- Distribute plugin content from `plugins/patsnap-ip/`. Keep each skill's runtime resources in its own directory under `skills/`.
- Preserve scope, workflow, confirmation steps, methods and deliverables when adapting tools. Change business behavior only for an explicit requirement. Check runtime definitions before changing a tool call. Distinguish raw results, samples, local calculations and analysis, and explain the impact of missing evidence.
- Keep client manifests, MCP settings and marketplace entries consistent across clients. Share business content between adapters. Before deleting or renaming a file, check links, scripts, templates and examples. Update the relevant guidance when capabilities change. Keep credentials, tokens and personal client settings out of Git.

## Languages and releases

- `main` and `release-en` provide the same English edition. `release-cn` provides Chinese. Honor explicit output-language requests. Use English for English-edition guidance and ordinary examples. Retain original-language text when checking a source, identifying an actual interface or demonstrating a Chinese search.
- Apply shared changes to `main` first, copy the English content to `release-en`, then localize the same changes for `release-cn`. Follow the localization exceptions in the maintenance guide. Preserve steps, order, conditions, thresholds and the distinction between required, recommended and optional actions. Check commands, parameters and example data against the source.
- Report errors, ambiguities or omissions found in the source. Make any necessary correction in `main` before synchronizing the translation. Routine documentation edits do not require a version bump. Release, tag, push and synchronize externally within the user's authorization.

## Verification and handoff

- Follow the [changelog guide](CHANGELOG_GUIDE.md) when selecting entries and checking edition-specific changes.
- Run the applicable maintenance checks and `git diff --check`. Wording or link changes alone do not require a new patent search. Distinguish static checks, installation, tool calls and business validation in the handoff.
- Preserve unrelated changes and stage only the intended files. Avoid bulk staging, automatic stash, force pushes and replacing existing tags. Report the actual changes, checks and outstanding items.
- Keep this file limited to enduring repository-wide decisions. Link to specialized procedures, consolidate existing guidance where possible, and keep temporary tasks, personnel, version details and activity logs elsewhere.
