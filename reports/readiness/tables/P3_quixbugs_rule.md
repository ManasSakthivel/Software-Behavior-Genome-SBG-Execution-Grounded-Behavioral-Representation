# P3 QuixBugs reporting rule

Rule: The canonical-input AUROC (0.388) is the primary QuixBugs result; the declared-input AUROC (0.7022) is always reported alongside it, with its evaluated-pair count (99 of 152).

Script experiments/readiness/p3_3e_quixbugs_rule.py; artifact artifacts/readiness/P3_quixbugs_rule.json. Program-cluster bootstrap, seed 42, 2000 resamples.

| regime | role | pairs evaluated / total | CHANGED / EQUIVALENT evaluated | programs | SBG V5 AUROC [95% CI] |
|---|---|---|---|---|---|
| canonical | PRIMARY | 152 / 152 | 40 / 112 | 40 | 0.3877 [0.285, 0.503] |
| declared | secondary, alongside | 99 / 152 | 24 / 75 | 28 | 0.7022 [0.584, 0.817] |
