# Agent-Brain

**Give your AI the right resources, only when it needs them.**

Agent-Brain is a lightweight, opt-in resource discovery protocol for AI assistants. It helps an agent find relevant project memory, workflows, skills, tools, references and regression checks while leaving its native reasoning and everyday behavior intact.

It is not a new model, an agent runtime, or a hosted memory service.

## Why Agent-Brain?

As projects grow, decisions, useful tools and lessons from previous attempts become scattered across chats, repositories and documents. Loading every instruction and historical record into every task can introduce irrelevant context, conflicting rules and unnecessary overhead.

Agent-Brain takes a different approach: discover the resources relevant to the current task, then let the host AI decide how to use them within your authorization. Any improvement in context usage or task quality should be measured in the host, not assumed.

## Try it in 30 seconds

Use an AI assistant that can read GitHub repositories or local files. Give it a task and ask it to read the [AI workflow](WORKFLOW.md):

```text
Use Agent-Brain for this task.
Read the repository's WORKFLOW.md and find the resources
needed to fix a PDF export bug.
Return a short progress snapshot.
```

Provide this repository's URL or an authorized local copy if your assistant cannot already locate it. For your own memory or toolkit, supply authorized private source locators. Without those libraries, the assistant can still discover resources available in its host and project, and report what is missing.

No Agent-Brain service, API key or installation is required. Your assistant still needs the relevant access and execution tools.

## Architecture

```text
                         User task
                             |
                             v
                       Agent-Brain
                    (opt-in protocol)
                             |
                   Relevant resources only
                       /            \
                      v              v
              Agent-Memory       Agent-Toolkit
              private libraries  private libraries
              project knowledge  reusable capabilities
                       \            /
                        v          v
                     Host AI + project
                  native reasoning and tools
                             |
                             v
                      Progress snapshot
```

Memory and Toolkit are optional libraries under your control, not shared databases provided by this repository. Existing project files, authorized connectors and installed host skills can also serve as resource sources. The public protocol contains no personal configuration.

## Six resource categories

| Resource | What the AI looks for |
| --- | --- |
| Memory | Project state, prior decisions, preferences and relevant experience |
| Workflow | A suitable procedure for the task |
| Skill | Specialized capabilities or instructions |
| Tool | Actual execution tools, project dependencies and available entrypoints |
| Reference | Source code, documentation, examples and evidence |
| Regression | Known failures, existing test lists and expected behavior |

These are discovery categories, not six mandatory databases. A resource may serve several roles; irrelevant categories need not be loaded.

## Three operations

| Operation | Example request | Behavior |
| --- | --- | --- |
| Retrieve | Use Brain to find resources for this task. | Read relevant resources; return a concise snapshot. |
| Update | Use Brain to save this new project decision. | Update only the explicitly authorized resource; verify the write. |
| Check memory | Use Brain to check this project's memory against the source. | Compare stored information with evidence; report differences without writing. |

For explicit full retrieval, the [workflow](WORKFLOW.md) defines a project-memory table and a six-category resource report. Ordinary retrieval stays concise. A snapshot displayed in a reply is not automatically saved.

## Example: fixing a PDF export bug

**Illustrative scenario, not a measured benchmark.** Imagine a project whose PDF exporter already has a rendering pipeline and a test for long Chinese tables. The first page of a newly exported report has clipped text.

Without project context, an assistant might propose replacing the PDF library or investigating the layout from scratch. An assistant with good native tools could also find the same resources on its own.

With Agent-Brain, an example discovery result could be:

| Resource | Example finding |
| --- | --- |
| Memory | Preserve the current PDF library; a previous fix addressed page breaks. |
| Workflow | Reproduce the clipping, isolate the cause, make a small change. |
| Skill | PDF layout and visual inspection. |
| Tool | The existing exporter and an available page renderer, if verified. |
| Reference | Exporter source and a failing synthetic document. |
| Regression | Long tables, Chinese glyph coverage and multipage export. |

A concise reply might be:

> Found the existing exporter and three relevant regression cases. The reported clipping still needs reproduction. Next: inspect the rendered failing page before choosing a fix. No files or memory changed.

The result is a resource map, not a forced implementation plan or proof of a successful fix. Actual availability and test results must be established by the host.

## Set up your own resources

1. Use existing authorized resources or create private Memory and Toolkit libraries.
2. Start with the [Memory index template](templates/memory/INDEX.md) and [Toolkit index template](templates/toolkit/INDEX.md).
3. Configure private locators using the [example configuration](templates/resources.example.json), or provide them directly when invoking the AI.
4. Follow the [developer setup](DEVELOPERS.md) to verify discovery, read-only behavior and explicit writes in your environment.

## Privacy and scope

- Opt-in: no automatic startup or mandatory global prompts.
- Read-only discovery by default; saving and updating require explicit requests.
- Memory checking is read-only unless correction is separately authorized.
- Use only authorized sources. A known repository name or URL does not grant access.
- Keep credentials, personal records and private source locators out of public repositories.
- Resource discovery does not authorize installations, external model calls, test execution or public sharing.

These are documented expectations, not a security sandbox. Host access controls remain essential.

## Project status

Agent-Brain is an early beta protocol. Repository tests check documentation, links and the declared operation contract. They do not prove universal agent compatibility, automatic retrieval, reduced token usage or improved task success.

- Human-facing overview: this README.
- AI entrypoint: [WORKFLOW.md](WORKFLOW.md).
- Repository maintenance: [AGENTS.md](AGENTS.md).
- Developer setup: [DEVELOPERS.md](DEVELOPERS.md).
- Versioned releases: [Releases](https://github.com/X3no-07/Agent-Brain/releases).

## License

[MIT](LICENSE). The license applies to this repository's original material, not private libraries or independently licensed third-party tools.
