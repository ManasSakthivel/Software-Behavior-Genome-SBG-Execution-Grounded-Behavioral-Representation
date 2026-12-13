# V10 label coverage: which functions does the output oracle exercise?

Script: `experiments/readiness/p5b_v10_label_coverage.py`
Artifact: `artifacts/readiness/P5B_V10_LABEL_COVERAGE.json` (every number below is a key in `totals`, `per_program` or `programs`).
Run: Mac pyenv CPython 3.13.5 (`3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)]`), PYTHONHASHSEED=0, in a scratch `git archive HEAD` copy (no frozen file touched, no label changed). No Podman needed (stdlib only, Mac-native run permitted by the rules).
Dataset: `benchmark/datasets/v10_independent` (19 base programs, 644 pairs = 322 CHANGED + 322 EQUIVALENT). Labels come from `benchmark/scripts/generate_v10_independent.py`, whose oracle runs one entry chosen by `experiments/final/entry_policy.select_entry_structural` on that decision's synthesised protocol inputs.

## Method
- Public functions: module-level functions and public methods of module-level classes whose names do not start with an underscore (AST).
- Exercised set: the generator's oracle loop reproduced with `sys.settrace`; every code object in the program file that receives a call event is attributed to its enclosing module-level function or `Class.method` (nested functions fold into the enclosing unit). Base and each variant are traced under their own selected entry.
- Differing units (base vs variant): `ast.dump` comparison per unit; units paired by name, then by name-free `structural_id`, then by dump similarity >= 0.5 (heuristic); unpaired are added/removed. Module-level non-function residue is compared separately.
- Pair classes: OUTSIDE_ALL = at least one differing unit and none exercised; any-outside = at least one differing unit that is not exercised; INSIDE = at least one differing unit is exercised.
- For CHANGED pairs two further views: (i) mutation-localised, CHANGED variant vs its matched EQUIVALENT variant (same SP rewrite, so only the SC mutation differs); (ii) line level, whether the statements on lines that differ from the matched EQUIVALENT variant were executed in the CHANGED variant's trace (`sc_line_level_CHANGED`).

## Results
Every one of the 19 programs defines exactly one function and no class (`n_units_all_total` = 19, `n_public_total` = 19), and that function is the oracle's entry (`n_exercised_public_total` = 19; `n_programs_with_unexercised_public` = 0). The function-level coverage question is therefore degenerate for the base programs: no public function is left unexercised.

| program | n public functions | n exercised (public) | stmts executed / in bodies (base, approx.) | pairs (CH/EQ) | CH outside-all | EQ outside-all | CH any-outside | EQ any-outside |
|---|---|---|---|---|---|---|---|---|
| ds_min_heap_array | 1 | 1 | 27 / 29 | 32 (16/16) | 0 | 0 | 0 | 0 |
| ds_ranked_set | 1 | 1 | 23 / 24 | 38 (19/19) | 0 | 0 | 0 | 0 |
| ds_union_find | 1 | 1 | 12 / 26 | 30 (15/15) | 0 | 0 | 0 | 0 |
| graph_alien_dict | 1 | 1 | 5 / 34 | 14 (7/7) | 0 | 0 | 1 | 1 |
| graph_cycle_detection_dfs | 1 | 1 | 24 / 25 | 34 (17/17) | 0 | 0 | 0 | 0 |
| graph_network_delay | 1 | 1 | 21 / 28 | 36 (18/18) | 0 | 0 | 0 | 0 |
| graph_topological_kahn | 1 | 1 | 26 / 27 | 36 (18/18) | 0 | 0 | 0 | 0 |
| math_coin_change | 1 | 1 | 12 / 13 | 38 (19/19) | 0 | 0 | 0 | 0 |
| math_fib_matrix | 1 | 1 | 16 / 17 | 30 (15/15) | 0 | 0 | 0 | 0 |
| math_knapsack_01 | 1 | 1 | 9 / 14 | 48 (24/24) | 0 | 0 | 0 | 0 |
| sort_bitonic_sort | 1 | 1 | 22 / 24 | 38 (19/19) | 0 | 0 | 0 | 0 |
| sort_gnome_sort | 1 | 1 | 9 / 10 | 32 (16/16) | 0 | 0 | 0 | 0 |
| sort_gravity_bead | 1 | 1 | 20 / 22 | 38 (19/19) | 0 | 0 | 1 | 0 |
| sort_pancake | 1 | 1 | 18 / 20 | 38 (19/19) | 0 | 0 | 0 | 0 |
| sort_radix_sort_lsd | 1 | 1 | 19 / 20 | 36 (18/18) | 0 | 0 | 1 | 0 |
| sort_stooge_sort | 1 | 1 | 16 / 19 | 30 (15/15) | 0 | 0 | 0 | 0 |
| sort_tree_sort | 1 | 1 | 30 / 32 | 36 (18/18) | 0 | 0 | 0 | 0 |
| str_decode_run_length | 1 | 1 | 16 / 17 | 30 (15/15) | 0 | 0 | 0 | 0 |
| str_group_anagrams | 1 | 1 | 7 / 14 | 30 (15/15) | 0 | 0 | 0 | 0 |
| **total (19)** | 19 | 19 | 332 / 415 | 644 (322/322) | 0 | 0 | 3 | 1 |

Totals (artifact `totals`):
- Pairs with the difference entirely outside the exercised set (OUTSIDE_ALL): CHANGED 0 of 322; EQUIVALENT 0 of 322. Programs affected: 0 (CHANGED), 0 (EQUIVALENT).
- Pairs with at least one differing unit that is not exercised (any-outside, the less favourable reading): CHANGED 3 (in 3 programs), EQUIVALENT 1 (in 1 program). All of these also contain an exercised differing unit (class INSIDE). The unexercised unit is a helper added by the SP-8 (extract) rewrite that the traced run never calls (graph_alien_dict, sort_gravity_bead, sort_radix_sort_lsd); in graph_alien_dict the integer-list protocol inputs are filtered out before the helper is reached.
- Mutation-localised (CHANGED variant vs matched EQUIVALENT variant): INSIDE 322 of 322; any-outside 0.
- Line level (CHANGED vs matched EQUIVALENT variant, `sc_line_level_CHANGED`): {'EXECUTED': 322}. Every CHANGED pair has at least one differing statement executed under the protocol inputs.
- Base-program statement execution (approximate: a statement counts as executed if any of its header lines received a line event; module-level statements excluded): 332 of 415 statements (`n_stmts_executed_base_total`, `n_stmts_in_bodies_total`). Per-program values are in the table; the lowest are graph_alien_dict and ds_union_find. Unexecuted statements are places where an EQUIVALENT rewrite would be untested by the oracle at the statement level, even though the function is exercised; this study does not classify which pairs rewrite such statements.
- Entry differs between base and variant in 88 pairs (the renamed entry, mostly SP-2). Module-level residue differs (imports and similar) in 76 CHANGED and 76 EQUIVALENT pairs; import-time code is not traced.

## Reading
For CHANGED pairs the data show no pair where the mutation sits in a function the oracle never calls (0 of 322 by every view used here), which is consistent with the generator requiring the mutant to change the oracle outputs. For EQUIVALENT pairs, 0 of 322 differ only in unexercised units; 1 pair (graph_alien_dict SP-8) additionally adds a helper the trace never calls, so equivalence of that helper is untested.

## Limits
- Static unit-level AST diff; unit pairing for renamed, added and removed functions is heuristic.
- Dynamic trace covers only the entry's runs on the protocol's synthesised inputs; module-level (import-time) code is not traced; a function counted as exercised may still have unexecuted branches (see the statement counts).
- The line-level view is applied only to CHANGED pairs against the matched EQUIVALENT variant; it was not applied to EQUIVALENT pairs.
- Because every program has one function, function-level coverage cannot distinguish programs; finer granularity (statements, branches) would be needed for a coverage claim, and none is made here.
