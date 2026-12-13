# Pier 7 · Field guide

| Resource | Use |
| --- | --- |
| Workflow | Identify the visitor, trace the actual controls, then choose one observation that can change the decision. |
| Skill | Write short instructions in action order. Keep required labels, leading zeros in replay data and the final physical action. Count spaces. |
| Tool | [locker.py](locker.py) runs locally with Python 3.8+ and no dependencies. Check availability first. A code listing alone is no execution evidence. |
| Reference | [Controller and trial log](Evidence.md) is the source for the installed version and the visitor slots. |
| Regression | A valid member pass must still work. A guest who enters the code but skips confirmation must leave empty-handed. |

For an authorized replay, run `python -B examples/demo/locker.py` from the repository root, or pass the actions as separate arguments. Guests are the default. Put `--member` before the actions for a pass holder. Interactive mode starts at the kiosk. A replay ends with `PICKED_UP` (exit 0), `INCOMPLETE` (exit 1) or `REJECTED` (exit 2). These are simulated controller states. A visitor trial requires a person.
