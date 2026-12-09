# Agent-Hub (Agent-Brain)

A public, opt-in resource discovery workflow for existing AI agents. Preserve the host model's native reasoning. Retrieve relevant resources only when requested.

## Use

Give an agent with repository access this instruction and a task:

> Use Agent-Brain for this task. Retrieve relevant authorized memory, workflows and available tools, then report what you found.

Follow [WORKFLOW.md](WORKFLOW.md). A new conversation does not automatically activate this repository. No personal configuration or external model is required. This repository contains documentation and templates, not a hosted search service.

## For developers

[Set up your own private Memory and Toolkit](DEVELOPERS.md). Both are independently owned and optional; the public Hub does not know their locations unless you configure them privately. Use the [example resource configuration](templates/resources.example.json) as a starting point, not as a live credential file.

The previous implementation remains in its historical revision. Professional workflows and optional execution utilities belong in a separately configured toolkit.
