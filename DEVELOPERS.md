# Developer setup

## 1. Create your own resource repositories

Create two **private** GitHub repositories under your own account, for example Agent-Memory and Agent-Toolkit. On GitHub, choose Private when creating each repository; check the visibility before adding content. Alternatively use private local folders. Do not fork someone else's personal repository or expose private Git history.

Memory stores project knowledge, preferences, verified experience and personal workflows. Toolkit stores reusable methods, skills, scripts, examples and tool catalogs. Neither is required for Agent-Brain to work. Use your own access controls and keep credentials outside repository files.

## 2. Initialize the libraries

Copy the generic [Memory template](templates/memory/INDEX.md) into your private memory repository as INDEX.md. Keep records scoped and dated; retain provenance and corrections. Use access-limited project folders or metadata rather than a public index.

Copy the generic [Toolkit template](templates/toolkit/INDEX.md) into your private toolkit as INDEX.md. Organize by task or deliverable (code, research, review, design, learning, documents, or your own categories). Register workflow entry paths, relevant tools, prerequisites, versions, license and verification status. Store original or authorized materials only.

The templates are starting points, not mandatory data schemas or globally loaded instructions.

## 3. Configure access privately

Copy [resources.example.json](templates/resources.example.json) to a private local or project configuration outside the public repository. Set the relevant source locators to your own authorized repository or local folder. Supply that configuration to an agent only when invoking Agent-Brain. For GitHub-based agents, enable access to only the necessary repositories. Never commit a real token, private source locator, private profile or local configuration to the public Agent-Brain repository.

The example JSON is an interchange format, not an automatic integration. An agent can use the same information from a direct instruction instead. If a source cannot be accessed, the agent must report it and use remaining resources. No cross-platform automatic loading is implied.

## 4. Invoke and verify

Ask the agent to use Agent-Brain for a specific task and point it to the authorized sources. Check that returned resources are relevant and actually accessible, and that no private information is copied to a public destination. Try a no-memory case, an inaccessible-tool case, a relevant task and an unrelated new conversation. A static document check does not establish cross-platform behavior; validate in your own host.

## 5. Contribute safely

Keep public contributions generic. Use synthetic examples, inspect the diff and history for private data, preserve source attribution and applicable licenses. Do not turn a private toolkit public as a shortcut. If a public resource is useful, reference its public source instead of publishing a private copy.
