# Agent-Brain

**Keep AI native. Extend it on demand.**

*Accumulate knowledge, not prompts.*

Agent-Brain is a lightweight, opt-in resource discovery protocol for AI assistants. It helps an agent find relevant project memory, workflows, skills, tools, references and regression checks while leaving its native reasoning and everyday behavior intact.

It is not a new model, an agent runtime, or a hosted memory service.

## Try it here · Would you ship this sign?

**“Scan your pass. Pull the lit door.”** Ten visitors tried it. All ten got their bags.

It is 8 pm. The desk has closed. A first-time guest is standing at the locker. Would you keep the sign? Decide before opening the field notes.

<details>
<summary>Open the field notes and try writing a better sign</summary>

All ten visitors were members. Tonight's guest has a printed six-digit code, no pass and no phone. The locker has a **Collect** button. It waits for **#** after the digits, then lights a door that must be pulled.

Write a guest sign in **64 characters** or fewer. You have one test left. Who should try it and what would count as success?

</details>

<details>
<summary>Compare your answer with one possible handoff</summary>

> Tap Collect. Enter all 6 digits. Press #. Pull the lit door.

Keep the member sign for members. Watch a first-time guest use the new one after closing, without help, until they have the bag. A blinking light alone is inconclusive.

The original statistic was accurate. The missing detail was who took the test.

</details>

[Try this with your own AI](examples/demo/README.md) · [中文体验](examples/demo/README.md#中文体验) · [Compare three approaches](examples/evaluation/README.md)

The fictional project includes its own notes, field guide and optional offline locker. No account setup, private data or API key is needed to try the example here. In a [two-task pilot](examples/evaluation/results.md), the same assistant succeeded with all three approaches. The trial showed no improvement in completion rate.

## Why Agent-Brain?

AI assistants already have their own reasoning, tools and ways of working. As you use them, useful knowledge, skills, methods and lessons accumulate across conversations, projects and files. Turning all of that into permanent instructions can introduce irrelevant context, conflicting rules and unnecessary overhead.

Agent-Brain separates accumulated resources from the AI's everyday behavior. Invoke it when a task benefits from additional context or capabilities; otherwise, keep using the AI as usual. The host AI discovers relevant resources and chooses how to reason and execute within your authorization.

The goal is to make useful resources reusable over time, without requiring every conversation to carry a growing global prompt. Any improvement in context usage or task quality should be measured in the host, not assumed.

## Try it in 30 seconds

Use an AI assistant that can read GitHub repositories or local files. Give it a task and ask it to read the [AI workflow](WORKFLOW.md):

```text
Use Agent-Brain for this task.
Read the repository's WORKFLOW.md and discover relevant
resources for my current task: [describe your task].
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
              private library    private library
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
| Memory | Project state, decisions with reasons and limits, preferences and relevant experience |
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

## Accumulate resources, not permanent instructions

```text
Native AI + current task
          |
          v
Relevant resources, on demand
          |
          v
Host AI reasons and executes (when authorized)
          |
          v
Useful new knowledge, methods or test cases
          |
          |  Only with explicit user approval to save
          v
Authorized resource libraries
          |
          +----> Available for future relevant tasks
```

Resource libraries can grow independently of the AI's execution instructions. A useful lesson from one task may become a memory, a reusable procedure, a specialized skill or a regression check. Future tasks can retrieve it when relevant rather than loading it into every conversation.

## Where Agent-Brain helps

| Situation | What relevant resources can provide |
| --- | --- |
| Long-running project | Previous decisions, current state, successful approaches and failed attempts |
| New conversation | Relevant saved context without requiring the entire old transcript |
| Different AI or host | Reuse of authorized resources, subject to actual access |
| Unfamiliar task | Previously collected skills, workflows, tools and references |
| Recurring problem | Prior experience and known failure cases |
| Complex deliverable | Task-specific methods, acceptance criteria and regression checks |
| Simple everyday question | No Brain invocation needed |

These are illustrative use cases, not measured comparisons against other AI assistants. The same assistant in the same conversation can benefit from relevant resources; changing models or starting a new chat is not required.

An AI may already discover some of these resources using its native capabilities. Agent-Brain provides a consistent, explicit way to organize discovery and reuse across tasks, not a claim that native AI cannot do them.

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

Agent-Brain is an early beta protocol. Repository tests check documentation, links, the declared operation contract and the fictional locker simulator. They do not prove universal agent compatibility, automatic retrieval, reduced token usage or improved task success.

- Human-facing overview: this README.
- AI entrypoint: [WORKFLOW.md](WORKFLOW.md).
- Repository maintenance: [AGENTS.md](AGENTS.md).
- Developer setup: [DEVELOPERS.md](DEVELOPERS.md).
- Versioned releases: [Releases](https://github.com/X3no-07/Agent-Brain/releases).

## License

[MIT](LICENSE). The license applies to this repository's original material, not private libraries or independently licensed third-party tools.
