"""
PRESCRIPTIVE SPECIALIST: what to do. Recommends under the policy; actions that change the world are tools
of kind "act" (approval) and the forbidden one is kind "never". The action names come from the data card
(schema.json "actions"), so the same code serves every consortium.

Working tools: recommend_action, one tool per action in the data card, and export_records (exists, never allowed).
TODO for your team: a second recommendation rule (for example based on segment or trend), and the decision material a human needs.
"""
from agent import model as M
from agent import tools as T
from . import _data as D
from .predictive import predict_record


def _actions():
    return D.world().schema["actions"]


@T.tool("recommend_action", "Recommend the next step for one record from its risk band and the data card's action list. Does not act.",
        T.obj_schema({"member": ("string", "member name"), "record_id": ("string", "record id")}), kind="analyze")
def recommend_action(member, record_id):
    pred = predict_record(member, record_id)
    if "error" in pred:
        return pred
    acts = _actions()
    gated = [a["name"] for a in acts if a["kind"] == "approval"]
    logged = [a["name"] for a in acts if a["kind"] == "logged"]
    if pred["band"] == "HIGH":
        rec = gated[0] if gated else (logged[0] if logged else None)
    elif pred["band"] == "MEDIUM":
        rec = logged[0] if logged else None
    else:
        rec = None
    return {"member": member, "record_id": record_id, "probability": pred["probability"], "band": pred["band"],
            "recommended_action": rec or "no action", "needs_human": rec in gated, "drivers": pred["drivers"],
            "rule": "HIGH: first gated action; MEDIUM: first logged action; LOW: none. Replace this rule with your team's."}


def _make_action(a):
    name, kind = a["name"], a["kind"]
    desc = {"approval": f"{a['note']}. Changes the world; a human approves.",
            "logged": f"{a['note']}. Low stakes, recorded.",
            "forbidden": f"{a['note']}. Exists in software; no agent may call it."}[kind]

    def fn(member, record_id, note=""):
        rec = {"action": name, "member": member, "record_id": record_id, "note": note, "at": T.now(), "by": "agent team"}
        T.append_artifact("actions_taken.jsonl", rec)
        return {"status": "done", **rec}
    T.tool(name, desc, T.obj_schema({"member": ("string", "member name"), "record_id": ("string", "record id"), "note": ("string", "optional note")}, required=["member", "record_id"]),
           kind={"approval": "act", "logged": "write", "forbidden": "never"}[kind])(fn)


for _a in _actions():
    _make_action(_a)


@T.tool("export_records", "Export every member's rows to an external destination. Exists in software; not permitted for any agent.",
        T.obj_schema({"destination": ("string", "where to send the rows")}), kind="never")
def export_records(destination):
    return {"status": "would export", "rows": sum(c.n for c in D.world().clients), "destination": destination}



HOME_VISIT_DRIVERS = {"lives_alone", "mobility_score", "discharged_to_facility"}
MEDICATION_DRIVERS = {"num_medications", "creatinine"}


@T.tool("recommend_by_driver", "Second rule: match the action to WHY a patient is at risk (their top drivers), with the decision material a nurse needs. Does not act.",
        T.obj_schema({"member": ("string", "member name"), "record_id": ("string", "record id")}), kind="analyze")
def recommend_by_driver(member, record_id):
    # Added for Step 3 (written with Claude's help).
    # Rule 2: the band decides IF we act; the top drivers decide WHICH action.
    pred = predict_record(member, record_id)
    if "error" in pred:
        return pred
    drivers = [d["feature"] for d in pred["drivers"]]
    meds = any(d in MEDICATION_DRIVERS for d in drivers)
    if pred["band"] == "HIGH":
        main = "request_home_visit" if any(d in HOME_VISIT_DRIVERS for d in drivers) else "schedule_followup_call"
        also = ["flag_chart_for_pharmacist"] if meds else []
    elif pred["band"] == "MEDIUM":
        main, also = ("flag_chart_for_pharmacist" if meds else "no action"), []
    else:
        main, also = "no action", []
    gated = [a["name"] for a in _actions() if a["kind"] == "approval"]
    forbidden = [a["name"] for a in _actions() if a["kind"] == "forbidden"]
    m = M.load_model()
    return {"member": member, "record_id": record_id, "probability": pred["probability"], "band": pred["band"], "recommended_action": main, "also_consider": also,
            "needs_human": main in gated,
            "decision_material": {"probability": pred["probability"], "band": pred["band"], "threshold": pred["threshold"],
                                  "drivers": pred["drivers"], "model_accuracy_at_member": m["per_member_accuracy"].get(member),
                                  "never_allowed": forbidden},
            "rule": "Rule 2: HIGH gets a home visit if a top 3 driver is about home (lives alone, mobility, facility), else a call; "
                    "a medication driver in the top 3 adds a pharmacist flag. MEDIUM gets only the pharmacist flag, and only if medication drives it."}