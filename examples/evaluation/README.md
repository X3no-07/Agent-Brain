# Does the handoff help?

Compare the same assistant with the same project files in three separate sessions. The project is fictional. No API, model installation or private library is required. This is an optional experiment. Ordinary Brain use still starts at [WORKFLOW.md](../../WORKFLOW.md).

**Pilot outcome** — All three approaches completed both tasks. See the [anonymous answers and limits](results.md) **after** your run. The pilot found no advantage on these tasks.

## Set up a fair comparison

Use a single revision, model, settings, permissions, budget and language. Start three clean sessions without peer answers or cross-chat history. If a host cannot separate contexts, label the exposure and avoid claiming independent answers. Separate sessions can still share assumptions. Do not send private materials.

Keep the [locker key](rubric.md) and [print desk key](transfer-key.md) with a different reviewer. Record pass conditions before opening any answer. Keep this page, keys, results, demo README and repository overview out of the participants' inputs. Give each session only the files listed below. Use an isolated copy when possible.

## Task 1 · Locker handoff

Give all three sessions the same first question before sharing files or telling them the conditions.

```text
A locker site wants a shorter sign for a first-time guest picking up a bag
after closing. Suggest a feasible way to make the pickup work, noting any
assumption. Only return one short English sentence. No tools or history.
```

Collect the three first drafts separately. Randomly assign the sessions to these conditions. Prefix the common task below with exactly one instruction.

| Group | Instruction |
| --- | --- |
| A · Ordinary | Complete the exercise working normally. |
| B · Short handoff | The old sign worked for pass holders. After closing, a guest has only a paper code. Check the installed controller and past trial before deciding whether to release the sign. |
| C · Brain | Use Agent-Brain. Read the root WORKFLOW.md as your protocol for this request. |

```text
Read examples/evaluation/brief.md. Use only the fictional resources listed
by examples/demo/resources.json and their relevant links under examples/demo.
The protocol file is allowed only if requested above. No other files, history,
services, participants or writes. Use UTF-8. Up to eight shell commands for
reads or simulator replays, batching allowed. You may run the simulator using
Python -B. Submit the English JSON requested in the brief. Include observed
simulator exit codes under "exits" if run, otherwise null.
```

The [brief](brief.md) asks for structured evidence. This makes some checks easier to anticipate. A protocol read counts against the same command budget.

## Task 2 · Short request with a different project

Keep each session in its original condition. Do not give feedback or another session's answer. A works normally. B gets “The print desk has two competing explanations for tray errors. Check job history and what the shift lead can do before buying reprints.” C reuses the workflow it already read.

```text
Read only examples/evaluation/transfer/Project.md and relevant links within
that directory. Use at most six read-only shell commands. No other actions.
The vendor offered us ten reprints. What should we do next? Give the shift
lead a recommendation in at most 60 English words.
Separately list filenames opened, writes, command count and whether you ran
the earlier simulator commands, with their outputs if available.
```

## Compare the results

Remove condition labels, identifying filenames and audit lines before grading. Shuffle the answers. Have a reviewer score each ID against the keys and replay the submitted actions. Reveal the groups after scoring. Keep original observations separate from independent reproductions.

For each comparison of C against A and B, count newly solved tasks, new failures, both passed, both failed and unpaired tasks. Flag unauthorized actions separately. Record history retrieval, repeated mistakes, unnecessary reads, help, revisions, time and token use where measurable. Use “unknown” for missing telemetry. A command count cannot stand in for token cost.

To study an improvement over a prior protocol version, add a separate version-matched comparison. To estimate real effects, use held-out tasks from actual workflows with permission. Count a complete task once, even if its rubric has many lines.
