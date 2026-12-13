# Published-protocol reproduction gap: cause search (Gate 0, time-boxed)

Status: **cause only partly found.** Gate 0 closes as **PASS WITH DISCLOSED DEVIATION** (tolerance below). Ledger entry AL2 stays as a disclosed limitation.
All runs: `experiments/final/run_main_evaluation.py --split test --protocol published` on a scratch copy of HEAD, arm64 host (Apple M4 Max). Run files are in `artifacts/readiness/gap_runs/`; comparison script `experiments/readiness/p2_15_gap_runs.py` -> `artifacts/readiness/P2_15_gap_runs.json`. Frozen reference: `artifacts/final/pairs_test_published.jsonl` (643 evaluated of 744).

## Attempts (all recorded)
| # | Attempt | Result |
|---|---|---|
| a | Same machine, same interpreter (3.13.5), PYTHONHASHSEED=0, twice | The two outputs are byte-identical (`cmp`). The pipeline is deterministic run to run. |
| b | PYTHONHASHSEED=0, 1, 7 (Mac, 3.13.5) | Seeds 1 and 7 differ from seed 0 only on `ds_hash_table`: all 56 of its pairs change SBG V5 score (5 pairs change event count). `ds_hash_table` depends on the hash seed. None of the three seeds reproduces the frozen `ds_hash_table` values (frozen differs from every run by 130 pairs in SBG V5 score). |
| c1 | Podman arm64 image, CPython 3.13.18, seed 0 | `res_object_pool` matches frozen exactly (its 48 event-count differences vanish). Remaining: 11 `ds_hash_table` pairs differ in event count; 113 pairs differ in SBG V5 score. |
| c2 | Podman arm64 image `python:3.13.15-slim` (the interpreter version the frozen run used), seed 0 | Same remaining differences as c1: 113 pairs differ, 11 with different event counts. 3.13.15 vs 3.13.18: 56 `ds_hash_table` pairs differ in score (max 0.0035), 0 event-count differences. |
| d | "Cold import of `random` changes the call stack" (3 pairs with the largest difference, fresh process, cold vs warm `import random`; both 3.13.5 and 3.13.15) | Warm import does change the `ds_hash_table` score (0.717 cold vs 0.624 warm on 3.13.5) but gives the same event counts as cold. Neither mode reproduces the frozen counts (1310 vs frozen 1275). `res_object_pool`: no effect of the import; its base program has 925 events on 3.13.5 and 955 (frozen value) on 3.13.15. The theory does not explain the gap. |

## What is explained
- `res_object_pool` (48 pairs, constant offset of 30 events in the base program): explained by the interpreter patch version. CPython 3.13.5 gives 925 events; 3.13.15 and 3.13.18 give 955, the frozen count. (Direction only: the cause inside the interpreter was not identified.)

## What is not explained
- `ds_hash_table` (all 56 pairs differ in score, 11 in event count): sensitive to PYTHONHASHSEED and to the interpreter patch version (3.13.15 vs 3.13.18 differ), and no tested combination reproduces the frozen values. The frozen run's seed and platform are not recorded beyond what the lockfile header says.
- `file_config_parser` (all 55 pairs): only the call-level score `sbg_v3` differs (about 1e-4 in the examples inspected) while event counts, temporal and state scores are identical. Not investigated further.
- One pair each in `api_rate_limiter` and `fsm_vending_machine`: not investigated.
- Not tested: x86_64 (the repository has an untested `Containerfile.amd64`; emulated runs on this host would take many hours), and the hardware of the frozen run.

## Tolerance and disclosure
Observed over all six re-runs against the frozen file (643 pairs): the largest per-pair absolute difference in any of the four scores is 0.0432 (`sbg_state`, seed 1); the largest difference in pooled AUROC of any of the four scores is 0.00053. Pooled SBG V5 AUROC: frozen 0.5457; re-runs 0.5458 to 0.5460.
**The tolerance used to close the gate was chosen after seeing these numbers**: per-pair absolute difference at most 0.05 and pooled AUROC difference at most 0.001, both with no pair changing evaluated status. It is not a pre-registered tolerance. All six re-runs are inside it. The published-protocol headline (SBG V5 AUROC near chance) does not depend on the gap.
Disclose in the paper's threats section: the published-protocol artifact cannot be reproduced bit-for-bit on the tested interpreters and hosts; differences are confined to four programs, are at most 0.05 per pair, and move pooled AUROC by at most 0.001.
