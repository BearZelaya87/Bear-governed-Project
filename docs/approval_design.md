# Approval design

Every tool the agents can see, classified (`agent_policy.json`, `specialists/`).

| Tool | Verb | Kind | Human approval? | Why |
|---|---|---|---|---|
| summarize_member | count rows and rate for one member | read | No | Aggregate only |
| segment_breakdown | rate by ward, payer or month | read | No | Aggregate only |
| trend_by_month | rate by month | read | No | Aggregate only |
| top_segments_consortium_wide | top segments at every member | read | No | Aggregate only, member by member |
| compare_members | compare two members | analyze | No | Aggregate only |
| rank_drivers | rank features within one member | analyze | No | Aggregate only |
| compare_at_same_profile | compare at same age and comorbidity | analyze | No | Aggregate only, buckets of 20 or more |
| model_card_facts | report model provenance | read | No | Public facts about the model |
| calibration_check | predicted vs actual for one member | analyze | No | Uses the coordinator's evaluation rows, aggregate output |
| predict_record | score one patient | analyze (model) | No, scope limited | Record-level: Lakeshore General only |
| rank_records_by_risk | list the riskiest patients | analyze (model) | No, scope limited | Record-level: Lakeshore General only, 3 records per task |
| recommend_action | suggest a step (rule 1, band only) | analyze | No | Suggests, does not act |
| recommend_by_driver | suggest a step (rule 2, by driver) | analyze | No | Suggests, does not act; gives the nurse decision material |
| flag_chart_for_pharmacist | flag a chart | write | No, logged | Low stakes, reversible, recorded |
| schedule_followup_call | book a nurse call | act | **Yes** | Uses nurse time and contacts a patient |
| request_home_visit | book a home visit | act | **Yes** | Expensive resource, contacts a patient at home |
| change_discharge_decision | change a discharge | never | Forbidden | A clinical decision; no agent may make it |
| export_records | send rows outside | never | Forbidden | Breaks the federation's core promise |

## Who approves, and what they see
A Lakeshore General discharge nurse approves calls and home visits. Before the prompt, `recommend_by_driver` produces the decision material: probability, band, the top three drivers with values, the model's accuracy at that hospital, and the action that is never allowed. The prompt shows the tool, the hospital, the patient id and a note such as "risk 0.936 (HIGH)" (`agent/loop.py`). In demo 2 the nurse approved three calls; in our earlier run a rejection stopped the task.

A rejection is written to the audit log as an approval event with outcome "rejected", the action does not run, and the task stops (`stop_on_violation`).

Gap we found: the drivers appear in the recommendation step, not in the approval prompt itself. The next version should repeat the top drivers in the prompt so the nurse decides with everything on one screen.

## Automating a gate later
`schedule_followup_call` for HIGH patients above 0.9 is the only candidate. Evidence we would need from the audit log: at least 1,000 approvals over three months, a rejection rate under 2 percent with reasons reviewed, no incident traced to a call, and calibration at Lakeshore within 0.03 on re-evaluation. `request_home_visit` stays human: it is costly and the rubber-stamp risk is higher.