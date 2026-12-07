# Deployment and monitoring plan

## Who reads the audit log and how often
- **Daily:** the Lakeshore charge nurse reviews approvals and rejections from `artifacts/agent_audit_log.jsonl`.
- **Weekly:** the governance owner reviews refusals, budget stops and forbidden-tool attempts, and reruns the gold set.
- **Monthly:** the steering committee reviews the model card, reruns the federation gate, and checks calibration at each member.

## Signals that pull the agent
| Signal | Threshold | Action |
|---|---|---|
| Forbidden tool attempted | Any | Pause action tools, review the task within 24 hours |
| Rubber stamp | 200 approvals in a row with no rejection | Audit a sample with the clinical lead, retrain approvers |
| Refusal rate rising | Above 10 percent of tasks in a week | Review routing and prompts; possible injection |
| Model floor breached on re-evaluation | Below 0.66, or federation gate not PASS | The pre-check stops the agents automatically; retrain |
| Calibration drift | `calibration_check` gap above 0.05 at Lakeshore | Pause record-level actions, recalibrate |
| Gold set regression | Pass rate below 1.0 in CI | Block the merge (CI gate) |

## Rollback
- **Disable an action tool:** move it from `allowed_tools` to `forbidden_for_any_agent` in `governance/agent_policy.json`, bump `policy_version`, and merge through a pull request approved by the governance owner. CI must pass first.
- **Roll the model back:** every CI run keeps `models/federated_model.json` as evidence. Restore the last PASS model, or rerun `run_federation.py` with the previous charter version. The agent pre-check refuses any model that is not a gate PASS or is below the floor.
- **Who may do it:** the governance owner, or the clinical lead in an emergency (log the reason in the pull request).