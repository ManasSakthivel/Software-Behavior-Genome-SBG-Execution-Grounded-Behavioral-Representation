# Phase 2 report: Gate 2 = PASS; Gate 0 still OPEN on the published protocol

Date: 2026-12-12. All Phase 2 results are EXPLORATORY (not preregistered). Bootstraps: program-cluster, seed 42, 2000 resamples, frozen helper.

## Items and artifacts
| Item | Script | Artifact |
|---|---|---|
| 2.1 baselines, 2.2 output-differential | experiments/readiness/p2_1_baselines.py, p2_2_output_diff.py | artifacts/readiness/P2_1_baselines.json, P2_2_output_diff.json |
| 2.3 ablation, 2.4 metric robustness | p2_3_ablation.py, p2_4_metrics.py | P2_3_COMPONENT_ABLATION.json, P2_4_METRIC_ROBUSTNESS.json |
| 2.5 edit size, 2.6 LOPO, 2.9 power | p2_5_edit_size.py, p2_6_lopo.py, p2_9_power.py | P2_5_EDIT_SIZE.json, P2_6_LOPO.json, P2_9_POWER.json |
| 2.7 multiplicity | p2_7_multiplicity.py | P2_7_multiplicity.json |
| 2.8 input sufficiency | p2_8_input_sufficiency.py | P2_8_*.json |
| 2.10 runtime profile | p2_10_runtime_profile.py | P2_10_*.json |
| 2.11 Mac re-run comparison (added) | p2_11_repro_compare.py | P2_11_repro_compare.json, artifacts/readiness/repro_mac/ |
Tables: reports/readiness/tables/P2_*.md. Notes: reports/readiness/PHASE2_*_notes.md.

## Gate 2
- Every table cell is produced by a script: yes. The one exception found (aliasing counts quoted from an ad-hoc check) is now covered by p2_11_repro_compare.py.
- Ledger updated: claims.yaml has 157 claims; check_claims.py exit 0; consistency_check 11/11; 18/18 frozen hashes unchanged.
- No frozen conclusion changed silently: changes are listed in reports/readiness/CONCLUSION_CHANGES.md.

## Findings that change how conclusions must be stated
1. A tuned random forest on exec+edit features beats SBG V5 on V10 (0.9472 vs 0.8968) and V9c-val (0.8435 vs 0.7514). V10 gap is borderline after pooled Holm (adjusted p 0.054) and significant under BH; V9c-val survives Holm. The earlier hand-typed 0.9552 does not reproduce.
2. The 0.897 headline depends on exact-zero scores and ties: pessimistic 0.879, optimistic 0.915, excluding exact-zero pairs 0.811 [0.722, 0.879]. V9c-val falls to 0.597 [0.533, 0.667] without zero pairs.
3. The state component alone (0.917 on V10) is stronger than the full V5 combiner; the temporal component does not help.
4. Label validity: 12% of CHANGED pairs differ on only 1 of 11 protocol inputs; label flip rate 0.42 with 1 input, 0.20 with 3, 0.01 with 9. Equivalence is only established on the declared inputs.
5. H4 has low power: minimum detectable delta about 0.100 (alpha 0.05) and 0.124 (Holm worst case) with 19 clusters.
6. Scalability: extractor cost is C(U,2)*L^2 (fitted exponents 2.02 on L, 1.95 on U, R2 0.9999). ds_hash_table is state dependent: cold import of random adds importlib frames (U about 70 vs 21), so a fresh-process extraction takes minutes.

## Reproduction status (Gate 0 evidence from P2_11)
- Cause of the Mac differences: the committed output_free_v6 and published artifacts predate the 2026-10-25 input-aliasing fix (docs/current/INPUT_ALIASING_DEFECT.md); the frozen-hash extraction.py is the post-fix code.
- output_free_v6, current (post-fix) code: 45 pairs differ in event count, sort_heapsort 45 of 51 evaluated pairs, sbg_v5 differs on 45 of 378 pairs (max 0.0020).
- output_free_v6, pre-fix code (commit dc09fe40): 378 of 378 evaluated pairs identical on every score and event count (max abs diff 0.0). The file is not byte-equal only because the frozen file carries extra static_ast and static_token score fields that run_main_evaluation.py does not write (a later augmentation step); with those two fields removed, the normalised files are identical. This closes the output-free half of Gate 0 with a documented cause.
- published, current code: 59 pairs differ in event count (res_object_pool and ds_hash_table), sbg_v5 differs on 130 of 643 pairs (max 0.0097).
- published, pre-fix code: RUNNING at the time of writing (slow ds_hash_table pairs). Gate 0 closes when it matches the frozen file.

## Open items
- Gate 0 (published protocol, pre-fix run) pending.
- The AL1 ledger entry is qualitative; it can be upgraded to numeric by json_path into P2_11_repro_compare.json.
- Phase 3 needs the lead's confirmation.
