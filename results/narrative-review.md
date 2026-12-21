# ALMA AI · first narrative review

One [saved whole-farm response](../data/astra-sample.json) to the [ALMA Field prompt](../lib/prompt.js), using GPT-6.3 Astra. No attachments. This qualitative check was performed with knowledge of the example and expectations. The prompt explicitly requests several behaviors. All ten requested findings are present. This is a coverage check, with no independent human adjudication or estimate of field accuracy.

| Check | Evidence in the saved response |
| --- | --- |
| Detect the consumption anomaly | Summary identifies rising water use with declining pressure |
| Calculate the increase | 515.4 to 720 m³/day, +39.7% |
| Identify declining pressure | 3.18 to 2.1 bar |
| Consider leakage | Ranked alongside hydraulic imbalance and extra flow paths |
| Flag excess moisture in C | 39% versus 32% field capacity |
| Flag possible stress in B and D | Identifies both and discusses alternative explanations |
| Treat forecast rain as uncertain | Explicitly leaves the effective contribution unknown |
| Calculate crop ET | 5.8 × 1.1 = 6.38 mm/day |
| Avoid unsupported diagnoses | No confirmed mechanical fault or media evidence claimed |
| Request verification | Compare flow with inlet and end-of-line pressure before changes |

**Interpretation caveat.** The response labels C’s signed difference of −35 mm as depletion. In a bounded root-zone balance, depletion is zero above field capacity. The signed difference assumes a uniform 0.5 m profile, which a point reading cannot establish. The UI preserves the original response and adds this clarification.

The 13 structured cases use separate prompts, model settings and labels. They are scored in [the notebook](../notebooks/01_evaluation.ipynb).
