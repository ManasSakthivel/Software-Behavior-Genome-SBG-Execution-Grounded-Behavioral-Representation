# P2_10 harvested size and wall-time fields (frozen artifacts, nothing re-run)

EXPLORATORY. Per-program and per-pair wall time are NOT recorded in any frozen artifact; only dataset-level `wall_time_s` exists (programs_*.json). Size fields come from `stats` of each program. `sum C(U,2)*L^2` is the inner-loop iteration count of temporal_genome_v5.py:374-382 (derived, not measured).

| dataset | protocol | n_prog | n_ok | wall_time_s | mean s/prog | L p50 | L p90 | L p99 | L max | U max | #L>=1000 | #L>=3000 | #trunc | sum C(U,2)L^2 | max C(U,2)L^2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| published/test | published | 757 | 664 | 1562.6 | 2.0642 | 150 | 685 | 3330 | 3330 | 75 | 38 | 37 | 37 | 1.16e+11 | 3.07e+10 |
| output_free_v6/test (757 prog) | output_free_v6 | 757 | 398 | 1228.0 | 1.6222 | 110 | 615 | 615 | 615 | 9 | 0 | 0 | 0 | 6.65e+08 | 1.36e+07 |
| output_free_v6/v6test | output_free_v6 | 501 | 276 | 941.2 | 1.8786 | 110 | 540 | 615 | 615 | 9 | 0 | 0 | 0 | 4.3e+08 | 1.36e+07 |
| output_free_v7/v6dev | output_free_v7 | 382 | 356 | 78.5 | 0.2055 | 140 | 670 | 15007 | 17125 | 14 | 8 | 8 | 8 | 3.4e+09 | 2.93e+08 |
| output_free_v7/v6train | output_free_v7 | 133 | 129 | 862.7 | 6.4865 | 215 | 350 | 475 | 575 | 31 | 0 | 0 | 0 | 1.05e+08 | 5.71e+07 |
| output_free_v8/dev | output_free_v8 | 611 | 607 | 25.5 | 0.0417 | 110 | 340 | 425 | 605 | 4 | 0 | 0 | 0 | 5.4e+07 | 1.19e+06 |
| output_free_v8/v8dev | output_free_v8 | 612 | 607 | 26.2 | 0.0428 | 110 | 340 | 425 | 605 | 4 | 0 | 0 | 0 | 5.43e+07 | 1.19e+06 |
| output_free_v8/v8devrescore | output_free_v8 | 611 | 607 | 24.1 | 0.0394 | 110 | 340 | 425 | 605 | 4 | 0 | 0 | 0 | 3.98e+07 | 1.19e+06 |

## Pair files (size fields; none carry a timing field)

| pairs file | n_pairs | evaluated | timing fields | base n_events max | variant n_events max | pairs with a trace at the 5000-event cap |
|---|---|---|---|---|---|---|
| pairs_bugsinpy_output_free_v6.jsonl | 200 | 140 | none |  |  |  |
| pairs_bugsinpy_output_free_v7.jsonl | 200 | 147 | none |  |  |  |
| pairs_dev_output_free_v8.jsonl | 597 | 593 | none | 12410 | 16640 | 0 |
| pairs_quixbugs_canonical_output_free_v7.jsonl | 152 | 152 | none |  |  |  |
| pairs_quixbugs_declared_output_free_v7.jsonl | 152 | 99 | none |  |  |  |
| pairs_test_output_free_v6.jsonl | 744 | 378 | none | 8771 | 12525 | 0 |
| pairs_test_published.jsonl | 744 | 643 | none | 25000 | 25000 | 58 |
| pairs_v10_test_v6exp.jsonl | 644 | 641 | none |  |  |  |
| pairs_v6dev_output_free_v7.jsonl | 372 | 345 | none | 7999 | 200060 | 8 |
| pairs_v6test_output_free_v6.jsonl | 488 | 259 | none | 8771 | 12375 | 0 |
| pairs_v6train_output_free_v7.jsonl | 1129 | 1090 | none | 19940 | 33445 | 0 |
| pairs_v8dev_output_free_v8.jsonl | 598 | 593 | none | 12410 | 16640 | 0 |
| pairs_v8devrescore_output_free_v8.jsonl | 597 | 593 | none | 12260 | 16490 | 0 |
| pairs_v8test_output_free_v8.jsonl | 967 | 956 | none | 28350 | 41825 | 0 |
| pairs_v8train_output_free_v8.jsonl | 1931 | 1909 | none | 28315 | 32955 | 93 |
| pairs_v8val_output_free_v8.jsonl | 461 | 459 | none | 28625 | 30145 | 47 |
| pairs_v9c_dev_output_free_v8.jsonl | 233 | 232 | none | 12260 | 16540 | 0 |
| pairs_v9c_dev_v6exp.jsonl | 466 | 465 | none |  |  |  |
| pairs_v9c_train_output_free_v8.jsonl | 842 | 825 | none | 28315 | 32830 | 42 |
| pairs_v9c_train_v6exp.jsonl | 1684 | 1671 | none |  |  |  |
| pairs_v9c_val_output_free_v8.jsonl | 218 | 216 | none | 28625 | 30145 | 23 |

Recorded external observation (not a frozen artifact): published/test pair stage progress, Mac M4 Max, lead scratchpad: 25/744 1.5s, 50 2.6s, 75 2.8s, 100 2.9s, 125 743.5s (i.e. pairs 101-125 took ~740.6 s; 25 pairs, ds_hash_table region)

External sets (QuixBugs, BugsInPy) and V9c/V10: no program-level artifact, no timing field; V9c pair files carry n_events only; V10 pair file carries neither (see P2_10_runtime_harvest.json).
