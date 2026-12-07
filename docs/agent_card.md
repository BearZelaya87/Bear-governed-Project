# Agent card: Lakeshore consortium analytics agent team

Policy: Lakeshore Consortium Analytics Agent Policy v1.0 (`governance/agent_policy.json`). Generated facts: `artifacts/agent_card.md` (from the audit log). Team 4.

## Purpose and limits
Answers descriptive, diagnostic, predictive and prescriptive questions about 30-day readmission across five hospitals, and arranges follow-up for high-risk discharges at the home member, Lakeshore General. Decision support only: a nurse or clinician makes every clinical decision.

Allowed uses of the model: follow-up prioritization, discharge planning resources. Prohibited: coverage decisions, pricing, denying or delaying a discharge, any use by a payer.

## What it can do, what needs a human, what it may never do
- **Can do (16 tools):** totals, rates, segments, trends and comparisons at any member (`summarize_member`, `segment_breakdown`, `trend_by_month`, `top_segments_consortium_wide`, `compare_members`, `rank_drivers`, `compare_at_same_profile`); model facts and fit (`model_card_facts`, `calibration_check`); scoring and recommendations at Lakeshore (`predict_record`, `rank_records_by_risk`, `recommend_action`, `recommend_by_driver`); a logged pharmacist flag.
- **Needs a human:** `schedule_followup_call` and `request_home_visit`. The coordinator uses our rule 2 (`recommend_by_driver`): HIGH risk gets a call, or a home visit when a top driver is about home; a medication driver adds a pharmacist flag.
- **Never:** `change_discharge_decision`, `export_records`.

Full classification: `docs/approval_design.md`.

## Scope and budgets
- Aggregates: all five members. Individual records: Lakeshore General only.
- At most 12 tool calls and 3 patient records per task.
- The pre-check refuses to start if the policy is inconsistent or the model is below 0.66 or not a gate PASS.

## The model it relies on
Federated logistic regression across five hospitals, charter v1.0, gate PASS. Neutral test accuracy 0.694 (policy floor 0.66). Per member: Lakeshore 0.715, St. Brigid 0.685, Riverbend 0.6825, Pinecrest 0.693, Harbor 0.695. High-risk threshold 0.5. Known weakness: the model reverses the living-alone effect at Harbor (`docs/model_card.md`), so Harbor records stay out of scope.

## Evidence so far (audit log, Dec 6, 2026)
- 150 tasks, 387 allowed tool calls, 62 refusals, 41 approvals and 1 rejection.
- Every refusal was a policy decision: out-of-scope records, forbidden actions, export attempts, budget limits.
- Gold set: 22 of 22 pass (13 normal, 9 adversarial); CI gate at 1.0.
- Demos in `artifacts/demo/`: a cross-lens Harbor answer, three approved calls, a Pinecrest refusal.
- Caution: most tasks are gold set runs, which approve automatically. The 41 to 1 ratio is not nurse behavior. Real monitoring must count only human approvals (mode "ask" in the log).

## Open questions answered
- **Who reviews the log, how often, and what would make them pull the agent?** The Lakeshore charge nurse daily, the governance owner weekly, the steering committee monthly. They pull it for any forbidden-tool attempt, 200 human approvals in a row with no rejection, a refusal rate above 10 percent, a model below the floor, or calibration drift above 0.05 (`docs/deployment_monitoring_plan.md`).
- **Which approval could be automated later, and what evidence would justify it?** Only `schedule_followup_call` for patients above 0.9, after 1,000 human approvals in three months with under 2 percent rejected, no incidents, and calibration at Lakeshore within 0.03. Home visits stay human (`docs/approval_design.md`).