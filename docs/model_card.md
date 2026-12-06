# Model card: Lakeshore Readmission Consortium, federated readmitted_30d model

Generated details (run id, policy hash, round by round log) are in artifacts/federated_model_card.md, written by run_federation.py. This card adds what the generator cannot know.

## Intended use and prohibited uses
Intended: help nurses prioritize follow-up calls and discharge planning resources.
Prohibited: coverage decisions, pricing, denying or delaying a discharge, any use by a payer.

## Members and data
| Member | Rows | Base rate | How this member differs (our finding) |
|---|---|---|---|
| Lakeshore General | 2,600 | 0.36 | Largest member. The only member whose individual records the agents may score (agent policy scope). |
| St. Brigid | 1,400 | 0.41 | Older, sicker catchment with higher readmission at the same features. Federation costs it the most accuracy. |
| Riverbend | 900 | 0.48 | Retirement community with the highest base rate. Lowest FedAvg accuracy (0.6825), so it sets the charter floor check. |
| Pinecrest Rural | 90 | 0.29 | Too small to train alone. Gains the most from federation. |
| Harbor Children's and Adults | 700 | 0.39 | Living alone LOWERS risk here (visiting nurse program). Correlation -0.042 vs +0.045 to +0.271 at the other four. |

Provenance: instructor-generated synthetic data, data/consortia/hospitals, standardized with the schema.json reference statistics.

## Training
Charter v1.0: 15 rounds, up to 5 local epochs, mean aggregation, update clipping at 2.0, secure aggregation on, differential privacy noise 0.3.

Cost of the privacy control (DP noise), same charter with only the noise changed. Outputs in artifacts/experiments/.

| DP noise | Overall accuracy | St. Brigid gain | Pinecrest gain | Gate |
|---|---|---|---|---|
| 0.0 | 0.713 | -0.018 | +0.075 | PASS |
| 0.1 | 0.711 | -0.023 | +0.073 | PASS |
| 0.3 (our charter) | 0.694 | -0.052 | +0.030 | PASS |
| 1.0 | 0.631 | -0.093 | -0.042 | BLOCKED (global accuracy, Riverbend floor) |

Our noise level costs 1.9 points of overall accuracy. The cost falls hardest on St. Brigid and Pinecrest. At 1.0 the gate blocks the model, so the charter stops a model that is too noisy to be useful.

## Performance
Neutral evaluation set, 400 rows per member, charter v1.0.

| Member | Local only | FedAvg | Centralized | Gain |
|---|---|---|---|---|
| Lakeshore General | 0.723 | 0.715 | 0.708 | -0.008 |
| St. Brigid | 0.738 | 0.685 | 0.720 | -0.052 |
| Riverbend | 0.693 | 0.682 | 0.695 | -0.010 |
| Pinecrest Rural | 0.662 | 0.693 | 0.735 | +0.030 |
| Harbor Children's and Adults | 0.708 | 0.695 | 0.695 | -0.013 |

Overall FedAvg 0.694 (AUC 0.739) vs centralized 0.711. Gate PASS.

**The member difference that changed a conclusion: Harbor.** The federated model gives living alone a weight of +0.207, so it raises risk for everyone. At Harbor that is backwards (artifacts/experiments/harbor_lives_alone.txt):

| Harbor patients | Count | Actual rate | Model says | Flagged HIGH |
|---|---|---|---|---|
| Lives alone | 129 | 0.31 | 0.46 | 44% |
| Does not | 271 | 0.44 | 0.32 | 19% |

A Harbor call list from this model would put the patients who already get a visiting nurse first and miss the ones at real risk. Conclusion: Harbor should not use the shared model as is for call lists. It needs fine-tuning on its own data, or lives_alone removed for Harbor. Today the agent policy already limits record-level scoring to Lakeshore General, so the agents cannot produce a Harbor call list.

## Limitations and fairness
Evaluated per member, plus one segment check: lives_alone at Harbor, which found the reversal above. We did not check ward or payer segments. Logistic regression on 14 features, synthetic data, teaching use only.