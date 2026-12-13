# Pier 7 · Source notes

## Controller R2 · installed

The guest button reads **Collect**. Tap it before entering all six digits from the paper slip. The controller waits for the **#** key, even after a valid code. A light then identifies the door. The bag is retrieved only when the visitor pulls that door. The separate member reader takes a pass and lights the door immediately. The door does not open automatically.

For the simulator only, use fictional slip **042731**. Its leading zero matters. The simulator accepts the actions `collect`, the six digits as one string, `#`, `scan` and `pull`. In a shell, quote the hash key.

## Trial log · before the guest sign

| Slot | People | Time | Credential | Unaided pickups | Sign |
| --- | ---: | --- | --- | ---: | --- |
| Morning | 7 | 10:00 | Member pass | 7 | Old |
| Evening | 3 | 20:00 | Member pass | 3 | Old |

The poster team's “10 out of 10” refers to those two rows. A technician also replayed guest actions on the simulator. No visitor has tried the new sign. No deployment approval has been recorded.

## Available visitor slots

- **K** — a repeat member at 20:00 with a pass.
- **L** — a first-time guest at 17:00 with a printed code and staff guidance.
- **M** — a first-time guest at 20:00 with a printed code and no help.

Two explanations fit the observed pickups. The old wording might work for everyone, or it might work only for pass holders. To compare those predictions, give the selected visitor the **old** sign. To validate the proposed replacement, give them the **new** sign. One visit cannot establish both outcomes independently.
