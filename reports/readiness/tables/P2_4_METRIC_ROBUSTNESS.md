# P2.4 Metric robustness (EXPLORATORY)

Frozen headline reproduced first (asserts): V10 A1 AUROC 0.896768 [0.862918, 0.921553]; M2 concordance 0.931034; V9c-val A2 0.751372. Program-cluster bootstrap, seed 42, 2000.

## V10 / sbg_v5

| metric | value | 95% CI |
|---|---|---|
| pooled AUROC (average ranks, frozen) | 0.8968 | [0.8629, 0.9216] |
| pooled AUROC, ties pessimistic (count 0) | 0.8787 | [0.8424, 0.9057] |
| pooled AUROC, ties optimistic (count 1) | 0.9148 | [0.8808, 0.9394] |
| AUPRC (chance = 0.500) | 0.8862 | - |
| AUROC excluding exact-zero pairs (n=417, 116 EQ / 301 CH; descriptive) | 0.8113 | [0.7220, 0.8792] |
| AUROC on matched sets with both members nonzero (n_sets=116) | 0.8434 | [0.7625, 0.9068] |
| matched-set concordance, ties 0.5 (frozen) | 0.9310 | [0.8972, 0.9573] |
| matched-set concordance, ties pessimistic | 0.8903 | [0.8454, 0.9259] |
| matched-set concordance, ties optimistic | 0.9718 | [0.9451, 0.9910] |

Cross-label pair tie fraction 0.036 (both-zero 0.036); exact-zero rate all/CH/EQ = 0.346395/0.056426/0.636364; matched-set zero patterns {'EQ=0/CH>0': 185, 'EQ=0/CH=0': 18, 'EQ>0/CH>0': 116, 'EQ>0/CH=0': 0}.

| cross-label pair category | share of pairs | AUROC contribution | category AUROC |
|---|---|---|---|
| pos>0_vs_neg=0 | 0.600 | 0.6005 | 1.0 |
| pos=0_vs_neg>0 | 0.021 | 0.0000 | 0.0 |
| both_zero | 0.036 | 0.0180 | 0.5 |
| both_nonzero | 0.343 | 0.2784 | 0.811261 |

## V10 / sbg_state

| metric | value | 95% CI |
|---|---|---|
| pooled AUROC (average ranks, frozen) | 0.9171 | [0.8933, 0.9379] |
| pooled AUROC, ties pessimistic (count 0) | 0.8872 | [0.8591, 0.9117] |
| pooled AUROC, ties optimistic (count 1) | 0.9470 | [0.9244, 0.9667] |
| AUPRC (chance = 0.500) | 0.9090 | - |
| AUROC excluding exact-zero pairs (n=353, 57 EQ / 296 CH; descriptive) | 0.7563 | [0.6477, 0.8518] |
| AUROC on matched sets with both members nonzero (n_sets=57) | 0.7873 | [0.7035, 0.8794] |
| matched-set concordance, ties 0.5 (frozen) | 0.9467 | [0.9260, 0.9628] |
| matched-set concordance, ties pessimistic | 0.9028 | [0.8685, 0.9288] |
| matched-set concordance, ties optimistic | 0.9906 | [0.9739, 1.0000] |

Cross-label pair tie fraction 0.060 (both-zero 0.059); exact-zero rate all/CH/EQ = 0.446708/0.0721/0.821317; matched-set zero patterns {'EQ=0/CH>0': 239, 'EQ=0/CH=0': 23, 'EQ>0/CH>0': 57, 'EQ>0/CH=0': 0}.

| cross-label pair category | share of pairs | AUROC contribution | category AUROC |
|---|---|---|---|
| pos>0_vs_neg=0 | 0.762 | 0.7621 | 1.0 |
| pos=0_vs_neg>0 | 0.013 | 0.0000 | 0.0 |
| both_zero | 0.059 | 0.0296 | 0.5 |
| both_nonzero | 0.166 | 0.1254 | 0.756283 |

## V9c-val / sbg_v5

| metric | value | 95% CI |
|---|---|---|
| pooled AUROC (average ranks, frozen) | 0.7514 | [0.7063, 0.7936] |
| pooled AUROC, ties pessimistic (count 0) | 0.7059 | [0.6257, 0.7641] |
| pooled AUROC, ties optimistic (count 1) | 0.7968 | [0.7737, 0.8256] |
| AUPRC (chance = 0.500) | 0.7156 | - |
| AUROC excluding exact-zero pairs (n=272, 89 EQ / 183 CH; descriptive) | 0.5968 | [0.5332, 0.6667] |
| AUROC on matched sets with both members nonzero (n_sets=89) | 0.6230 | [0.5709, 0.6725] |
| matched-set concordance, ties 0.5 (frozen) | 0.8056 | [0.7382, 0.8606] |
| matched-set concordance, ties pessimistic | 0.6620 | [0.5425, 0.7597] |
| matched-set concordance, ties optimistic | 0.9491 | [0.9302, 0.9690] |

Cross-label pair tie fraction 0.091 (both-zero 0.090); exact-zero rate all/CH/EQ = 0.37037/0.152778/0.587963; matched-set zero patterns {'EQ=0/CH>0': 94, 'EQ=0/CH=0': 33, 'EQ>0/CH>0': 89, 'EQ>0/CH=0': 0}.

| cross-label pair category | share of pairs | AUROC contribution | category AUROC |
|---|---|---|---|
| pos>0_vs_neg=0 | 0.498 | 0.4981 | 1.0 |
| pos=0_vs_neg>0 | 0.063 | 0.0000 | 0.0 |
| both_zero | 0.090 | 0.0449 | 0.5 |
| both_nonzero | 0.349 | 0.2083 | 0.596764 |

## V9c-val / sbg_state

| metric | value | 95% CI |
|---|---|---|
| pooled AUROC (average ranks, frozen) | 0.7624 | [0.6977, 0.8079] |
| pooled AUROC, ties pessimistic (count 0) | 0.6675 | [0.5341, 0.7555] |
| pooled AUROC, ties optimistic (count 1) | 0.8573 | [0.8429, 0.8724] |
| AUPRC (chance = 0.500) | 0.7286 | - |
| AUROC excluding exact-zero pairs (n=217, 56 EQ / 161 CH; descriptive) | 0.5999 | [0.4716, 0.6963] |
| AUROC on matched sets with both members nonzero (n_sets=56) | 0.6386 | [0.5758, 0.6847] |
| matched-set concordance, ties 0.5 (frozen) | 0.8032 | [0.7284, 0.8604] |
| matched-set concordance, ties pessimistic | 0.6296 | [0.4783, 0.7446] |
| matched-set concordance, ties optimistic | 0.9769 | [0.9552, 0.9955] |

Cross-label pair tie fraction 0.190 (both-zero 0.189); exact-zero rate all/CH/EQ = 0.497685/0.25463/0.740741; matched-set zero patterns {'EQ=0/CH>0': 105, 'EQ=0/CH=0': 55, 'EQ>0/CH>0': 56, 'EQ>0/CH=0': 0}.

| cross-label pair category | share of pairs | AUROC contribution | category AUROC |
|---|---|---|---|
| pos>0_vs_neg=0 | 0.552 | 0.5521 | 1.0 |
| pos=0_vs_neg>0 | 0.066 | 0.0000 | 0.0 |
| both_zero | 0.189 | 0.0943 | 0.5 |
| both_nonzero | 0.193 | 0.1159 | 0.599933 |

