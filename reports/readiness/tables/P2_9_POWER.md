# P2.9 power and minimum detectable effect for H4 (V10, 19 programs) -- EXPLORATORY

H4: AUROC(M_EX+V5) - AUROC(M_EX) on V10 matched sets, two-sided paired program-cluster bootstrap (2000, seed 42), Holm over H1-H6; evaluate_v10.py docstring; FREEZE_V10.json pins the script.

Observed: delta 0.006299 [-0.068992, 0.068029], p 0.808596 (reproduced exactly). Bootstrap SE of delta 0.035724, 19 clusters.

## Analytic MDE (normal approximation, SE fixed)

| alpha | MDE at 80% power | MDE at 90% power |
|---|---|---|
| 0.05 (alpha_0.05) | 0.1001 | 0.1158 |
| 0.008333 (alpha_0.05_over_6_holm_worst_case) | 0.1243 | 0.14 |

Power at selected true effects (alpha 0.05 / Holm worst case): d=0.006299: 0.054 / 0.009; d=0.02: 0.087 / 0.02; d=0.03: 0.134 / 0.036; d=0.05: 0.288 / 0.108; d=0.07: 0.5 / 0.249; d=0.1: 0.799 / 0.564

## Simulation (200 studies per effect, inner bootstrap 400, seed 42)

| true delta | power (alpha 0.05) | power (alpha 0.05/6) | mean est. | sd est. |
|---|---|---|---|---|
| 0.02 | 1.0 | 0.94 | 0.0195 | 0.0069 |
| 0.03 | 1.0 | 1.0 | 0.0291 | 0.0092 |
| 0.05 | 1.0 | 1.0 | 0.0502 | 0.0113 |
| 0.07 | 1.0 | 1.0 | 0.0674 | 0.0147 |
| 0.1 | 0.84 | 0.485 | 0.0992 | 0.0375 |
| 0.12 | unreachable (max 0.1014) | | | |
| 0.15 | unreachable (max 0.1014) | | | |

CAVEAT: the simulated sd of the estimate is far below the observed bootstrap SE (0.035724) because the generator injects a homogeneous signal; the simulation is an OPTIMISTIC lower bound. The primary MDE is the analytic one (SE from the observed H4 bootstrap).

Smallest simulated target with power >= 0.8: 0.02 (alpha 0.05), 0.02 (Holm worst case).

## What the observed interval excludes

95% CI [-0.068992, 0.068029] excludes true delta >= 0.068 and <= -0.069. Holm-worst-case-level interval [-0.101308, 0.07632] excludes >= 0.0763 and <= -0.1013.

| effect | excluded by 95% CI | excluded by Holm-level CI |
|---|---|---|
| 0.006299 | False | False |
| 0.019 | False | False |
| 0.021 | False | False |
| 0.03 | False | False |
| 0.05 | False | False |
| 0.07 | True | False |
| 0.1 | True | True |

those values are inside the observed interval, so they are NOT excluded no equivalence margin was pre-declared; exclusion statements are descriptive of the percentile interval.
