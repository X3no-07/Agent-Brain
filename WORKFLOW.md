# Agent-Brain

Only run when the user explicitly invokes Agent-Brain for a task.

1. **Receive task.** Identify the objective and scope.
2. **Retrieve relevant resources.** Start with authorized indexes and current project snapshots. Search only what helps this task:
   - **Memory:** current state, relevant decisions and preferences.
   - **Workflow:** project-specific or reusable procedures.
   - **Skill:** reusable specialized capabilities.
   - **Tool:** available execution tools, dependencies and candidates.
   - **Reference:** source material, code, examples and evidence.
   - **Regression:** existing regression checklists, known failures, test commands and expected results.
   Open relevant sections only; expand history or original evidence when needed. Distinguish verified access, candidates and gaps. Do not load whole libraries or force irrelevant categories.
3. **Return a snapshot.** By default, show only current progress, material gaps and the next step when useful; answer the actual question. Keep resource names, source pointers and availability concise when relevant. On request, expand into the full retrieval report below. Never claim retrieval, execution or verification that did not happen.

The host AI chooses how to reason and execute within the user's authorization. Read-only discovery by default. Write memory, snapshots or resource libraries only when the user explicitly requests that write. Task completion, pause, failure or access permission alone is not consent to save. A displayed snapshot is not a saved record. Preserve original history and private access boundaries. No default model calls, installations, autonomous scheduling or public sharing.

This is a documented protocol, not an installed search engine or context-storage mechanism.

## Full retrieval (only on explicit request)

For a project-related full retrieval, return both tables below, populated with task-relevant findings rather than definitions. For other tasks, provide the resource table and mark project memory as not applicable. Missing, inaccessible, unverified and inapplicable information must be identified honestly; do not invent entries.

### Project memory

| Field | Findings |
| --- | --- |
| Goal | Intended outcome |
| Snapshot | Current progress and verified state |
| Decisions | Confirmed design and technical choices |
| History | Relevant previous attempts and changes |
| Experience | What worked, what failed and lessons |
| To-do | Remaining work and blockers |

### Resource retrieval

| Resource | Relevant findings | Source / availability |
| --- | --- | --- |
| Memory | Relevant knowledge and preferences | Actual source and status |
| Workflow | Project or general procedures | Actual source and status |
| Skill | Relevant specialized capabilities | Actual source and status |
| Tool | Execution tools and prerequisites | Actual source and status |
| Reference | Source material, examples and evidence | Actual source and status |
| Regression | Existing test lists, commands and expected results | Actual source and status |

Use concise entries and expand only relevant evidence when necessary. Full retrieval does not imply permission to write, run tests or execute the task. Ordinary invocations still return a short progress snapshot.
