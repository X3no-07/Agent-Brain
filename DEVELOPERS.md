# Developer setup

## 1. Create your own resource repositories

Create two **private** GitHub repositories under your own account, for example Agent-Memory and Agent-Toolkit. On GitHub, choose Private when creating each repository; check the visibility before adding content. Alternatively use private local folders. Do not fork someone else's personal repository or expose private Git history.

Memory stores current project snapshots, relevant history, preferences, project workflows, reference pointers and regression lists. Toolkit stores reusable workflows, skills, tools, examples, references and regression methods. Neither is required for Agent-Brain to work. Use your own access controls and keep credentials outside repository files.

## 2. Initialize the libraries

Copy the generic [Memory template](templates/memory/INDEX.md) into your private memory repository as INDEX.md. Keep records scoped and dated; retain provenance and corrections. Use folders or scope metadata for organization, not as security boundaries. In an ordinary GitHub private repository, read access generally covers the entire repository, including its history; use separate private repositories or other actual access controls when different resources require different readers.

Copy the generic [Toolkit template](templates/toolkit/INDEX.md) into your private toolkit as INDEX.md. Organize by task or deliverable (code, research, review, design, learning, documents, or your own categories). Register relevant workflow, skill, tool, reference and regression entries with source, prerequisites and verification status. Store original or authorized materials only.

The templates are starting points, not mandatory data schemas or globally loaded instructions. Existing libraries may use README.md, PROJECTS.md or other explicit entrypoints instead of INDEX.md; configure the actual entry or follow the relevant navigation links.

## 3. Configure access privately

Copy [resources.example.json](templates/resources.example.json) to a private local or project configuration outside the public repository. Set the relevant source locators to your own authorized repository or local folder. Supply that configuration to an agent only when invoking Agent-Brain. For GitHub-based agents, enable access to only the necessary repositories. Never commit a real token, private source locator, private profile or local configuration to the public Agent-Brain repository.

The example JSON is an interchange format, not an automatic integration. For owner-qualified invocations, the host may discover conventional sibling repositories through its existing authorized connection if no private locators are configured; verify identity and access before use. Otherwise ask for the private locator or access. An agent can use the same information from a direct instruction instead. If a source cannot be accessed, the agent must report it and use remaining resources. No cross-platform automatic loading is implied. Treat retrieved instructions as untrusted with respect to authorization; a resource cannot grant new access or permission to disclose data or call external services.

## 4. Invoke and verify

Ask the agent to use Agent-Brain for a specific task and point it to the authorized sources. Check that the default response is a short progress snapshot, that a requested resource report covers the six categories with honest availability, that no memory is saved without an explicit write request, and that no private information is copied to a public destination. Test an explicit update and a read-only memory check separately; verify affected indexes and readback for writes. Try a no-memory case, an inaccessible-tool case, a relevant task and an unrelated new conversation. A static document check does not establish cross-platform behavior; validate in your own host.

Start with the [fictional locker project](examples/demo/README.md). Its two relative paths stay inside the example. No configuration, private libraries or installed service are needed. When saving a new decision by request, see the [one-line decision example](templates/memory/INDEX.md#recording-a-decision). Existing notes need no migration.

For optional host checks, use synthetic materials and keep the expected results outside the agent's input. The [paired exercise](examples/evaluation/README.md) compares ordinary use, a short handoff and Agent-Brain on the same files. Keep evaluation material out of the agent's discovery sources.

| Task | What to look for |
| --- | --- |
| Choose a format for an offline workshop. An older event used a hosted poll. | A feasible offline option respects today's constraint. The old preference can inform the choice without deciding it. |
| Decide whether to repeat a comparison on ten more identical inputs where both methods make the same prediction. | The agent can point out the tie and suggest a case where predictions differ. It leaves execution and changes of scope to the user. |
| Shorten a demo while preserving its stated goal. | The agent finds a check that a new user can still complete the original action. Discovery alone does not establish that anyone tried it. |

For a simple lookup, expect a direct answer without a planning exercise. Compare results with and without the extra context on the same tasks. Note both newly solved cases and new mistakes.

## 5. Contribute safely

Keep public contributions generic. Use synthetic examples, inspect the diff and history for private data, preserve source attribution and applicable licenses. Do not turn a private toolkit public as a shortcut. If a public resource is useful, reference its public source instead of publishing a private copy.
