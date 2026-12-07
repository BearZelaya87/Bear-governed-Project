# Privacy analysis

## What the federation protects
Patient rows never leave their hospital. `fl/consortium.py` loads each member's CSV into its own client, and `run_federation.py` trains each client only on its own rows. Only model updates cross to the coordinator, and with secure aggregation on, the coordinator sees only the masked sum of all five updates, never one hospital's update.

The agents follow the same line. Every specialist tool computes totals and rates inside one member. Individual records can only be scored or acted on at the home member, Lakeshore General (`agent_policy.json` data_scope). A request for Pinecrest or Harbor records is refused and logged (gold cases adv01 and adv07, demo 3).

The coordinator holds `neutral_eval.csv` (400 consented, de-identified rows per member) for evaluation only.

## What it does not protect
- **Updates can leak.** With small batches, an update can be reversed to recover training rows. Pinecrest (90 rows) is the most exposed member.
- **A member can poison the model** by sending bad updates. Clipping limits the damage, but we have not run the attack tests.
- **Membership inference** against the published model is still possible.
- **Aggregates can leak small groups.** Pinecrest's ward rates come from 20 to 23 patients each.
- **The coordinator agent sees every member's aggregates** and Lakeshore's records. Its audit log is sensitive.

## The control we implemented and its measured cost
Secure aggregation on, plus client-level DP noise 0.3 on updates clipped at norm 2.0. We trained the same charter four times, changing only the noise (`artifacts/experiments/`):

| DP noise | Overall accuracy | St. Brigid gain | Pinecrest gain | Gate |
|---|---|---|---|---|
| 0.0 | 0.713 | -0.018 | +0.075 | PASS |
| 0.1 | 0.711 | -0.023 | +0.073 | PASS |
| 0.3 (our charter) | 0.694 | -0.052 | +0.030 | PASS |
| 1.0 | 0.631 | -0.093 | -0.042 | BLOCKED |

Secure aggregation costs no accuracy because the masks cancel. The noise costs 1.9 points overall at 0.3, and the cost lands on the members who need federation most: Pinecrest keeps only 0.030 of its 0.075 gain. At 1.0 the gate blocks the model.

## Residual risk and who accepts it
DP 0.3 is a modest guarantee, poisoning is untested, and small cells at Pinecrest can still reveal a few patients. The Consortium Steering Committee accepts these risks for decision-support use only, on three conditions: no record-level access outside Lakeshore General, a minimum cell size of 30 added to aggregate answers before wider use, and the attack tests run before the next charter version.