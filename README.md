# Agent-Hub (Agent-Brain)

On-demand memory, workflow and tool discovery for AI agents.

Use the Hub to find useful resources for a task without changing the agent's default behavior. It is a documented discovery protocol, not a hosted search engine, model or autonomous scheduler.

## Quick start

Give an agent that can access this repository a task and the following instruction:

> Use Agent-Brain. Find relevant authorized memory, suitable workflows and tools for this task, then tell me what you found and what is actually available.

No automatic startup instructions or installation required. Without access to a resource, the agent reports the gap and continues with available resources.

## How it works

Task → relevant memory → relevant workflows → required tools → resource report.

[Read the workflow](WORKFLOW.md). The host AI decides how to reason and execute within the user's request and permissions.

## Bring your own resources

[Developer setup](DEVELOPERS.md) explains how to create your own private Memory and Toolkit, register resources and grant access privately. Both are optional.

- [Memory template](templates/memory/INDEX.md): project history and preferences.
- [Toolkit template](templates/toolkit/INDEX.md): reusable workflows, skills and tools.
- [Example configuration](templates/resources.example.json): empty, generic source locators.

Do not publish private repositories, credentials, resource locations or personal context.

## Status

Documentation and templates are available. Cross-platform behavior depends on actual agent access and has to be verified in the target host. Static checks do not prove retrieval quality.
