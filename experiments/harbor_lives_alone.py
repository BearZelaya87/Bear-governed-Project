"""Step 2 member difference: living alone means the opposite thing at Harbor.
(Written with Claude's help. Uses the professor's rank_drivers tool and the saved federated model.)
Run: python experiments/harbor_lives_alone.py
"""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from specialists import diagnostic  # noqa: E402

MEMBERS = ["Lakeshore General", "St. Brigid", "Riverbend", "Pinecrest Rural", "Harbor Children's and Adults"]

# Part 1: inside each hospital, does living alone go with MORE or FEWER readmissions?
print("Part 1: lives_alone vs readmission, inside each hospital (its own data)")
for m in MEMBERS:
    drivers = diagnostic.rank_drivers(member=m, top_k=14)["drivers"]
    corr = next(d["correlation_with_outcome"] for d in drivers if d["feature"] == "lives_alone")
    print(f"  {m:30} {corr:+.3f}  {'raises risk' if corr > 0 else 'LOWERS risk'}")

# Part 2: what does the shared (federated) model do with Harbor's patients?
model = json.loads((ROOT / "models" / "federated_model.json").read_text())
feats, w, b, ref = model["features"], model["weights"], model["bias"], model["human_units_mean_sd"]
print(f"\nPart 2: the federated model's weight on lives_alone is {w[feats.index('lives_alone')]:+.3f} (raises risk for everyone)")


def prob(row):
    z = sum(wi * (float(row[f]) - ref[f][0]) / ref[f][1] for f, wi in zip(feats, w)) + b
    return 1 / (1 + math.exp(-z))


rows = list(csv.DictReader(open(ROOT / "data" / "consortia" / "hospitals" / "neutral_eval.csv")))
print("Harbor's 400 neutral evaluation patients:")
print(f"  {'group':18} {'patients':>8} {'actual':>8} {'model says':>11} {'flagged HIGH':>13}")
for la, name in [("1", "lives alone"), ("0", "does not")]:
    grp = [r for r in rows if r["source_member"] == "Harbor Children's and Adults" and r["lives_alone"] == la]
    actual = sum(int(r["readmitted_30d"]) for r in grp) / len(grp)
    p = [prob(r) for r in grp]
    high = sum(x >= model["threshold_high_risk"] for x in p) / len(grp)
    print(f"  {name:18} {len(grp):8} {actual:8.2f} {sum(p) / len(p):11.2f} {high:13.2f}")