# Phase 2.1 / 2.2 notes (EXPLORATORY, not preregistered)

All numbers come from scripts reading frozen artifacts. Bootstrap: program-cluster percentile, seed 42, 2000 resamples, via the frozen
`evaluate_v9.ci` / `evaluate_v9.delta` (-> `sbg.statistics.cluster_bootstrap_ci`, `paired_cluster_bootstrap_delta`), imported, not reimplemented.
Populations: `sprint_common.load_v9c_population("val")` (432 pairs, 11 programs) and `load_v10_population()` (638 pairs, 19 programs); every method
is scored on exactly those pairs (pair-id hash in the JSON). No threshold, protocol or exclusion was changed.

## Commands, runtimes, versions
- 2.1: `cd experiments/readiness && python3.13 -m venv .venv_rf && .venv_rf/bin/pip install scikit-learn==1.7.2` (pulls numpy 2.5.5, scipy 1.18.1, joblib 1.6.0, threadpoolctl 3.8.0, cloudpickle 3.1.3; venv is git-ignored by `.venv*/`).
  Run: `PYTHONHASHSEED=0 experiments/readiness/.venv_rf/bin/python experiments/readiness/p2_1_baselines.py` (58 s, 1 process). CPython 3.13.5, macOS arm64.
- 2.2: `PYTHONHASHSEED=0 python3.13 experiments/readiness/p2_2_output_diff.py` (14 s, stdlib only).
- Outputs: `artifacts/readiness/P2_1_baselines.json`, `P2_2_output_diff.json`; `reports/readiness/tables/P2_1_baselines.md`, `P2_2_output_diff.md`.

## 2.1 design
- Reused frozen: edit size (`edit_size_analysis._edit_size`), token bag and AST distance (`static_baselines`), SBG V5 / state-only scores (frozen scored files),
  frozen logistic M_X / M_EX (V10: `V10_MODELS_FROZEN.json`; V9c-val: `V9_MODELS_FROZEN.json` M_EX; M_X is not in the V9 model file, so it was refit with the frozen
  `fit_logistic` recipe on v9c train only). No frozen random forest existed for V9c/V10 (only evaluate_bugsjar/codeflaws RF code, which never scores these sets); RF written here with scikit-learn 1.7.2 (RandomForestClassifier, 300 trees, random_state 42).
- Tuning (development programs only: v9c train+dev matched-complete, 2114 pairs, 59 programs; scored sets never used): program-grouped 5-fold CV (fold = sorted program index % 5), 6 configs per tuned family,
  identical folds. Tuned families: RF (depth/min-leaf grid; chosen max_depth=None, min_samples_leaf=5 for both X and EX) and sklearn logistic (C grid; chosen C=0.01 for both). Frozen logistic M_X/M_EX are also shown (fixed L2=1, train-only, untuned).
  Parameter-free methods (edit size, token bag, AST distance, SBG V5, state-only) had no tuning; SBG V5 weights were frozen earlier and not re-tuned here, which is a design asymmetry in SBG's disfavour only if one thinks SBG could be re-tuned.
- Features: X = exception_fraction, call_count, coverage_size; EX = X + edit size.

## 2.1 results (AUROC [cluster 95% CI]; delta = SBG V5 minus method)
| Method | V9c-val | delta | V10 | delta |
|---|---|---|---|---|
| edit size (forward) | 0.6111 | +0.140 [+0.092,+0.180] | 0.6160 | +0.281 [+0.244,+0.308] |
| M_X frozen logistic | 0.6673 | +0.084 [+0.015,+0.165] | 0.7929 | +0.104 [+0.031,+0.183] |
| M_EX frozen logistic | 0.6903 | +0.061 [-0.011,+0.144] | 0.7908 | +0.106 [+0.033,+0.186] |
| M_EX tuned logistic | 0.7034 | +0.048 [-0.005,+0.109] | 0.8051 | +0.092 [+0.035,+0.154] |
| RF on X | 0.7473 | +0.004 [-0.034,+0.041] | 0.9092 | -0.012 [-0.043,+0.025] |
| RF on exec+edit (EX) | 0.8435 [0.793,0.889] | -0.092 [-0.136,-0.050] | 0.9472 [0.921,0.968] | -0.050 [-0.084,-0.017] |
| token bag | 0.5644 | +0.187 | 0.5816 | +0.315 |
| structural AST distance | 0.5969 | +0.154 | 0.5915 | +0.305 |
| SBG V5 state-only | 0.7624 | -0.011 [-0.040,+0.024] | 0.9171 | -0.020 [-0.039,-0.007] |
| SBG V5 | 0.7514 [0.706,0.794] | reference | 0.8968 [0.863,0.922] | reference |

Plain reading: a tuned random forest on execution statistics plus edit size beats SBG V5 on both sets, with CIs excluding zero (gap SBG-RF: V9c-val -0.092, V10 -0.050).
SBG V5 beats edit size, token and AST baselines and the linear execution models on V10 (CI > 0), but not the linear M_EX on V9c-val (CI includes 0) and not RF.
State-only SBG matches or exceeds full V5 (V10 state-only is higher, CI of V5 minus state excludes 0 in state's favour). The RF is a tuned nonlinear learner; SBG V5 is a fixed score that was not re-tuned here.

Reproduction checks (ledger vs this script): sbg_v5 V10 0.896768 (A1), V9c-val 0.751372 (A2), frozen M_EX V10 0.790789 (A9), state-only 0.9171 / 0.762367 (A15a/b),
edit 0.616046 (A7), V5-minus-edit +0.280721 (A4): all match to the 6 printed decimals. No ledger claim is contradicted.

Random forest on V10 (ledger R1/R2, currently NOT_FOUND): this script gives 0.9472 [0.9210, 0.9678] (RF on exec+edit features, dev-tuned) and SBG V5 minus RF = -0.0505 [-0.0836, -0.0170].
The earlier hand-typed 0.9552 in `reports/external_validation/generate_updated_manifest_and_matrix.py` is NOT reproduced (difference -0.0080; its feature set and training data are undocumented, and the H4 values in that row also disagree with the frozen JSON). Do not use 0.9552. R1/R2 may be filled from P2_1_baselines.json as EXPLORATORY.
Sensitivity caution: RF AUROC varies with the CV-selected configuration (RF EX CV AUROC on dev by config: 0.787 to 0.850); chosen config was the best of 6 on dev, not on scored data.

## 2.2 results (oracle = frozen label-defining comparison on 11 protocol inputs; score = fraction of inputs with base/variant behaviour difference)
| Set | oracle AUROC | SBG V5 | oracle minus V5 | CHANGED with diff | EQUIVALENT with diff |
|---|---|---|---|---|---|
| V10 | 1.0000 [1.0,1.0] | 0.8968 | +0.103 [+0.078,+0.137] | 319/319 | 0/319 |
| V9c-val | 0.7966 [0.730,0.856] (any-diff binary 0.8079) | 0.7514 | +0.045 [+0.011,+0.081] | 149/216 | 16/216 |

- V10: AUROC 1.0 is circular (the oracle defines the labels), so it is the ceiling of the construction, not a measured advantage. It only confirms the oracle is deterministic and reproducible.
- V9c-val labels come from the mutation/rewrite construction, not from this oracle, so 0.797 is a non-circular figure. It is limited because 67/216 CHANGED pairs are invisible on the 11 protocol inputs (concentrated in graph_word_ladder 18, math_perfect_numbers 9, str_interleave_check 9) and 16/216 EQUIVALENT pairs differ in output (benchmark label noise or oracle sensitivity, e.g. repr/stdout). On this set the oracle exceeds SBG V5 by 0.045 (CI excludes 0) but remains well below the RF baseline's 0.844. Not claimed as general superiority; it depends on the 11 inputs.
- No unusable oracle outputs (0 timeouts/None) on either set.

### What output-free buys (argument, and its limits)
- SBG still executes both programs on the same inputs, so "output-free" does not mean execution-free or cheaper in tracing; it means the score does not read return values, stdout or exceptions' payloads as a comparison.
- Honest use cases: (1) outputs unavailable or unreadable to the analyst (the program runs in a sandbox that only exports traces/coverage; privacy-sensitive return values or stdout that cannot leave the environment); (2) outputs non-deterministic or noisy (timestamps, hash ordering, floating-point, concurrency) where an equality oracle yields false "changed" and a fixed tolerance is needed; (3) no reference oracle for the inputs exist but traces are logged.
- Not demonstrated here: no experiment in this repo measures SBG under noisy or non-deterministic outputs, and the V9c-val oracle false-positive rate (16/216 EQUIVALENT differing) was not shown to be nondeterminism. So use cases (1)-(3) are stated as motivation, not as results. Where outputs are available, deterministic and the oracle inputs expose the change, output-differential is at least as good on these data (V10 by construction; V9c-val +0.045 over SBG V5). If the paper needs a quantified benefit of output-freeness, a noise-injection experiment would be needed (not run).

## Contradictions with claims.yaml
None found. Reproduced ledger values match (see above). R1/R2 (NOT_FOUND) now have script-backed EXPLORATORY candidates: 0.947249 and -0.050481; 0.9552 does not reproduce.
