# Agent-Brain

On-demand resource discovery for AI agents.

Find relevant memory, workflows, skills, tools, references and regression checks without changing the AI's default behavior.

## Quick start

> Use Agent-Brain for this task: [your task].

[Workflow](WORKFLOW.md): task → relevant resources → concise progress snapshot. Ask for full retrieval to receive the project-memory table (when applicable) and six-category resource table. Read-only by default. Explicitly ask to update resources or check memory against evidence when needed; checking does not authorize writing.

## Developer setup

Use your own authorized private [Memory](templates/memory/INDEX.md) and [Toolkit](templates/toolkit/INDEX.md) or existing resources. See the [setup guide](DEVELOPERS.md) and [generic configuration](templates/resources.example.json). Use privately configured locators or authorized same-namespace resource discovery. No private source locators or credentials belong in this public repository.

This is a documented protocol; actual retrieval depends on host access and must be tested in the target environment.
