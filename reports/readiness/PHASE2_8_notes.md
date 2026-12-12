# Phase 2.8 notes: input sufficiency of inputs-only equivalence (EXPLORATORY)

Status: exploratory, not frozen, not confirmatory. Nothing in sbg/, benchmark/, artifacts/final/, experiments/final/, claims.yaml, CLAIMS.md or README.md was modified. Extraction runs in memory only (no cache written anywhere); outputs are `artifacts/readiness/P2_8_*.json`, `reports/readiness/tables/P2_8_input_sufficiency.md`, and this file.

## What was possible and how labels are produced
- V10 labels are produced by a dynamic oracle (`benchmark/scripts/generate_v10_independent.py::oracle`: return value, exception type, in-place argument mutation, stdout of the structurally selected entry, per protocol input). EQUIVALENT = oracle equal on all 11 inputs; CHANGED = oracle differs on at least one input (and the CHANGED variant preserves its mutant's behaviour). Inputs are the fixed 11-element battery synthesised per entry signature (`experiments/final/protocol.py`, `entry_policy.py`), zipped per parameter.
- The frozen oracle is imported unchanged and run once per file on all 11 inputs (663 files, 3 s). A k-input label is derived from that run by restricting to the k positions (exact, no approximation). The 11-position subsets are positional and applied identically to base and variant.
- SBG scores are recomputed by re-tracing every file on only the k selected inputs with the frozen extraction/scoring code (`extraction._trace_and_record`, `score_pair`, protocol `output_free_v8`, same budgets, 5 runs). Only the input list varies. Sizes k in {1,2,3,5,7,9} x 5 random draws (seed 42, `random.Random("42:k:draw")`), plus a full-input run (k=11) as a control.
- V9c-val NOT done: its labels come from the transformation family (SP = EQUIVALENT, SC = CHANGED), not from an oracle, so "re-running the oracle labels" is not defined for it without writing a new oracle-validation pass that the protocol does not contain. V10 only.
- Not varied: input values themselves (only which of the 11 are used), run count, the 11-element battery design.

## Commands and runtimes (Mac, PYTHONHASHSEED=0, python3.13, PYTHONDONTWRITEBYTECODE=1)
```
python3.13 experiments/readiness/p2_8_input_sufficiency.py oracle    # 3 s
python3.13 experiments/readiness/p2_8_input_sufficiency.py score     # 755 s wall, 4 worker processes (spawn), 19 programs x 31 configs
python3.13 experiments/readiness/p2_8_input_sufficiency.py analyze   # 51 s (cluster bootstrap, 2000 resamples, seed 42, sbg.statistics.cluster_bootstrap_ci)
```
Per-program scoring seconds are in `P2_8_input_sufficiency.json` (`program_seconds`; slowest math_coin_change 564 s, sort_stooge_sort 367 s). Raw per-pair per-config scores: `P2_8_raw_scores.json`; full oracle: `P2_8_oracle_full.json`.

## Runtime-cap rule and exclusion list
Rule fixed before running: the temporal component (O(U^2 L^2), `sbg/v5/temporal_genome_v5.py:374-382`) is computed only when a record's call_count (frozen stats field) is <= 6000 (largest V10 base program is 5520, extracted in 0.6 s); a pair with any record above the cap would be dropped from the sbg_v5/sbg_temporal tier only (cheap components sbg_v3, sbg_state and shortcut baselines kept) and listed. Result: 0 pairs excluded by the cap; the V5 tier is the full 638-pair population in every configuration. Programs picked: all 19 V10 programs (the ds_hash_table-type problem programs are not in V10). No protocol constant was changed.

Exclusions (all pre-existing, from the frozen evaluation, not from this task): 3 CHANGED pairs were `nonterminating` in the frozen scoring and are unevaluated there (test__math_fib_matrix__sc4+sp2_s0, test__math_fib_matrix__sc5+sp2_s1, test__sort_stooge_sort__sc3+sp1_s2), so they and their 3 matched EQUIVALENT partners are outside the frozen 638-pair matched population (644 - 6). The same population is used here. At every subset configuration all 638 pairs evaluated (0 failures).

## Integrity checks
- Oracle consistency at 11 inputs: 0 EQUIVALENT pairs with any differing input; 0 CHANGED pairs with none (matches generator's labels exactly).
- Frozen reproduction at k=11: recomputed sbg_v5, sbg_v3, sbg_state, sbg_temporal equal the frozen `pairs_v10_test_v6exp.jsonl` scores on 638/638 pairs, max abs diff 0.0. Recomputed AUROC sbg_v5 = 0.896768, CI [0.862918, 0.921553].
- Contradictions with claims.yaml: none. A1 (V10 sbg_v5 AUROC 0.896768, CI [0.862918, 0.921553]) is reproduced exactly from the frozen scores and from the re-extraction.

## Findings (labels flip often; this is a validity finding)
Label flip = a CHANGED pair that shows no oracle difference on the k inputs seen (it would be labelled equivalent by an inputs-only oracle). EQUIVALENT labels cannot flip by construction.

| k | CHANGED flip rate, mean (sd over 5 draws) | exact expectation over all subsets |
|--:|--:|--:|
| 1 | 0.418 (0.062) | 0.427 |
| 2 | 0.298 (0.058) | 0.269 |
| 3 | 0.199 (0.056) | 0.196 |
| 5 | 0.130 (0.062) | 0.111 |
| 7 | 0.048 (0.018) | 0.058 |
| 9 | 0.014 (0.014) | 0.024 |

- Differing-input counts of the 319 CHANGED pairs out of 11: 1: 39, 2: 28, 3: 50, 4: 9, 5: 1, 6: 2, 7: 19, 8: 67, 9: 12, 10: 75, 11: 17. 39 pairs (12%) are detected by a single input; with full 11 inputs the label is certain only relative to those inputs, so CHANGED/EQUIVALENT labels on V10 are exact for "equivalent on the 11 battery inputs" and cannot show equivalence in general. The tail (single-input pairs) suggests a nonzero residual of CHANGED pairs that a 12th input might also reveal, and, in the other direction, EQUIVALENT labels that a larger input set could flip (not measurable here; the EQUIVALENT side can only flip upward when inputs are added, which this design cannot test). Flip rate by SC type at k=5 ranges from 0.01 (SC-11, SC-6) to 0.42 (SC-1); by program from 0 to 0.48 (sort_pancake); see JSON.
- AUROC, scheme A (full-input labels, scores from k inputs), sbg_v5 mean over draws: k=1 0.816, 2 0.846, 3 0.857, 5 0.873, 7 0.885, 9 0.894, full 0.897. Monotone loss with fewer inputs; draw sd 0.005-0.018; cluster-bootstrap CI excludes 0.5 in 5/5 draws at every k (mean CI at k=1 [0.770, 0.860]; at k=5 [0.833, 0.907]).
- AUROC, scheme B (labels re-derived from the same k inputs, i.e. the experiment an inputs-only benchmark with k inputs would have run), sbg_v5: k=1 0.871, 2 0.859, 3 0.890, 5 0.889, 7 0.902, 9 0.895, full 0.897; sd 0.003-0.017. Scheme B AUROC is not lower than A and is within about 0.01 of the full value from k=3: the pairs that flip are mostly low-score pairs, so SBG scores track the input-observed behaviour and the flip mostly removes pairs SBG could not separate. Population size is unchanged in B (flipped pairs are relabelled 0, not dropped).
- sbg_state (state-only, cheap): A: 0.820 (k=1) to 0.914 (k=9), full 0.917; B: 0.887 (k=1) to 0.919 (k=7), full 0.917. sbg_v3, sbg_temporal and shortcut baselines (exception_fraction, call_count, coverage_size) are in the tables; coverage_size is nearly flat in k (0.78-0.82), exception_fraction/call_count rise with k in A.
- Caveats: only 5 draws per size (spread estimates are rough); subsets are positional across heterogeneous programs (positions mean different things for different type families); the 19 programs are siblings of development programs and the CHANGED/EQUIVALENT matched design is the V10 one; CIs treat the draw as fixed and resample base programs only; all of this is exploratory and should not enter claims.yaml.
