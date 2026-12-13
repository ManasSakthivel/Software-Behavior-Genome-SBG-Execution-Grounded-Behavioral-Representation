# Phase 5 report: real-bug evidence (QuixBugs, BugsInPy)

Status labels: re-runs of the original harnesses are reproducibility diagnostics; everything else is EXPLORATORY with the harness-change disclosure below. Original headline results are negative (below chance) and stay in the main tables unchanged. Scripts: `experiments/readiness/p5_*.py`; artifacts: `artifacts/readiness/P5_*.json`; tables: `reports/readiness/tables/P5_*.md`.

## Table 1. Original number, re-run numbers (script: p5_rerun_compare.py, artifact: P5_RERUN_COMPARE.json)

| Quantity | Original (frozen file) | Mac 3.13.5 re-run | Container 3.13.18 re-run |
|---|---|---|---|
| QuixBugs canonical v7 (headline) SBG V5 AUROC (own evaluated set) | 0.3877 | 0.3846 (n=151, own set) | 0.3810 (n=151, own set) |
| BugsInPy v7 (headline) SBG V5 AUROC (own evaluated set) | 0.4099 | 0.4099 (n=147, own set) | 0.4099 (n=147, own set) |

| Dataset | Run | Interpreter | Evaluated frozen / rerun | Only-frozen / only-rerun | Frozen AUROC (own set) | Rerun AUROC (own set) | Frozen / rerun AUROC on common pairs | sbg_v5 pairs changed (common) | max abs diff sbg_v5 |
|---|---|---|---|---|---|---|---|---|---|
| QuixBugs canonical v7 (headline) | mac_3.13.5 | Mac pyenv CPython 3.13.5 (main, Jul 28 2 | 152 / 151 | 1 / 0 | 0.3877 [0.2847, 0.5034] | 0.3846 [0.2834, 0.4950] | 0.3720 / 0.3846 (n=151) | 6 | 0.027032326 |
| QuixBugs declared v7 | mac_3.13.5 | Mac pyenv CPython 3.13.5 (main, Jul 28 2 | 99 / 100 | 2 / 3 | 0.7022 [0.5836, 0.8166] | 0.7007 [0.5817, 0.8162] | 0.6957 / 0.6957 (n=97) | 1 | 0.03979998399999998 |
| BugsInPy v7 (headline) | mac_3.13.5 | Mac pyenv CPython 3.13.5 (main, Jul 28 2 | 147 / 147 | 0 / 0 | 0.4099 [0.3262, 0.4939] | 0.4099 [0.3262, 0.4939] | 0.4099 / 0.4099 (n=147) | 0 | 0.0 |
| QuixBugs canonical v7 (headline) | container_3.13.18 | container CPython 3.13.18 | 152 / 151 | 1 / 0 | 0.3877 [0.2847, 0.5034] | 0.3810 [0.2812, 0.4900] | 0.3720 / 0.3810 (n=151) | 6 | 0.026080348 |
| QuixBugs declared v7 | container_3.13.18 | container CPython 3.13.18 | 99 / 100 | 2 / 3 | 0.7022 [0.5836, 0.8166] | 0.7007 [0.5817, 0.8162] | 0.6957 / 0.6957 (n=97) | 0 | 0.0 |
| BugsInPy v7 (headline) | container_3.13.18 | container CPython 3.13.18 | 147 / 147 | 0 / 0 | 0.4099 [0.3262, 0.4939] | 0.4099 [0.3262, 0.4939] | 0.4099 / 0.4099 (n=147) | 0 | 0.0 |

Run metadata:

| Run | Scratch root | Interpreter | Image id | Image digest | Wall s | 1-min load min / mean / max (samples) |
|---|---|---|---|---|---|---|
| mac_3.13.5 | mac_qb | Mac pyenv CPython 3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)] | - | - | 18596 | 3.65 / 5.4 / 10.51 (34) |
| mac_3.13.5 | mac_bip | Mac pyenv CPython 3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)] | - | - | 18596 | 3.65 / 5.4 / 10.51 (34) |
| container_3.13.18 | ctr_qb | 3.13.18 (main, Nov 24 2026, 06:03:00) [GCC 14.2.0] aarch64, podman container localhost/sbg-repro:local, VM 2 vCPU | 9c453e006918 | sha256:0810388095f40e58c3d5a04012d7aa660e0be263e1b7fcfdb43fb26504535cfc | 12863 | 1.43 / 4.26 / 21.59 (34) |
| container_3.13.18 | ctr_bip | 3.13.18 (main, Nov 24 2026, 06:03:00) [GCC 14.2.0] aarch64, podman container localhost/sbg-repro:local, VM 2 vCPU | 9c453e006918 | sha256:0810388095f40e58c3d5a04012d7aa660e0be263e1b7fcfdb43fb26504535cfc | 98 | 1.39 / 1.56 / 1.76 (3) |

Evaluated-set differences (pair ids only in one side):

| Run | Dataset | Only in frozen | Only in re-run | sbg_v5 pairs changed (ids) |
|---|---|---|---|---|
| mac_3.13.5 | QuixBugs canonical v7 (headline) | quixbugs__mergesort__bug__canonical | - | quixbugs__next_palindrome__sp-2_s0__canonical, quixbugs__next_palindrome__sp-3_s0__canonical, quixbugs__powerset__bug__canonical, quixbugs__powerset__sp-1_s0__canonical, quixbugs__powerset__sp-2_s0__canonical, quixbugs__powerset__sp-3_s0__canonical |
| mac_3.13.5 | QuixBugs declared v7 | quixbugs__gcd__bug__declared, quixbugs__knapsack__sp-3_s0__declared | quixbugs__mergesort__sp-1_s0__declared, quixbugs__mergesort__sp-2_s0__declared, quixbugs__mergesort__sp-6_s0__declared | quixbugs__sieve__bug__declared |
| mac_3.13.5 | BugsInPy v7 (headline) | - | - | - |
| container_3.13.18 | QuixBugs canonical v7 (headline) | quixbugs__mergesort__bug__canonical | - | quixbugs__next_palindrome__sp-2_s0__canonical, quixbugs__next_palindrome__sp-3_s0__canonical, quixbugs__powerset__bug__canonical, quixbugs__powerset__sp-1_s0__canonical, quixbugs__powerset__sp-2_s0__canonical, quixbugs__powerset__sp-3_s0__canonical |
| container_3.13.18 | QuixBugs declared v7 | quixbugs__gcd__bug__declared, quixbugs__knapsack__sp-3_s0__declared | quixbugs__mergesort__sp-1_s0__declared, quixbugs__mergesort__sp-2_s0__declared, quixbugs__mergesort__sp-6_s0__declared | - |
| container_3.13.18 | BugsInPy v7 (headline) | - | - | - |

## Table 2. Bug-exposing-input subset (EXPLORATORY; scripts p5_exposure.py, p5_subset.py; artifacts P5_exposure.json, P5_SUBSET.json)

Harness-change disclosure: no harness is changed. The only addition is a partition of the frozen pairs by whether the protocol's inputs make the buggy and fixed versions produce different outputs, computed by execution only (no SBG score read, no input chosen). Exposure definitions: D1 (protocol entry and inputs, return value or exception type), D1c (D1 with per-file repr artefacts removed: module-name tokens, temp paths, generator names), D2 (V10 oracle, secondary: different entry policy). Negative handling: M = negatives of the same unit as the subset's positives, P = all negatives. Complement = positives not exposed (including unknown). The adopted reading is the one with the lowest exposed-subset SBG V5 AUROC (less favourable to SBG). CIs: sbg.statistics.cluster_bootstrap_ci imported (seed 42, 2000 resamples, cluster = program / bug); intervals with few clusters are degenerate or very wide and should not be read as precise.

| Dataset | Exposure def | Negatives | Partition | n pairs (pos/neg) | programs | sbg_v5 | sbg_v3 | static_ast | static_token | exception_fraction | call_count | coverage_size | combined_shortcut |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| QuixBugs canonical v7 (all evaluated pairs) | D1 | M | exposed | 32 (8/24) | 8 | 0.898 [0.753, 1.000] | 0.721 [0.479, 0.922] | 0.432 [0.305, 0.557] | 0.211 [0.083, 0.323] | 0.594 [0.417, 0.750] | 0.688 [0.562, 0.875] | 0.552 [0.375, 0.734] | 0.698 [0.469, 0.922] |
| QuixBugs canonical v7 (all evaluated pairs) | D1 | M | complement | 120 (32/88) | 32 | 0.240 [0.188, 0.299] | 0.384 [0.328, 0.438] | 0.508 [0.440, 0.574] | 0.212 [0.146, 0.287] | 0.500 [0.500, 0.500] | 0.516 [0.500, 0.547] | 0.388 [0.335, 0.440] | 0.389 [0.335, 0.441] |
| QuixBugs canonical v7 (all evaluated pairs) | D1 | P | exposed | 120 (8/112) | 40 | 0.862 [0.649, 1.000] | 0.701 [0.486, 0.901] | 0.427 [0.313, 0.558] | 0.204 [0.084, 0.360] | 0.618 [0.482, 0.796] | 0.688 [0.500, 0.875] | 0.518 [0.356, 0.710] | 0.685 [0.462, 0.907] |
| QuixBugs canonical v7 (all evaluated pairs) | D1 | P | complement | 144 (32/112) | 40 | 0.269 [0.214, 0.333] | 0.390 [0.341, 0.445] | 0.506 [0.439, 0.570] | 0.211 [0.147, 0.282] | 0.491 [0.473, 0.500] | 0.516 [0.500, 0.554] | 0.398 [0.352, 0.450] | 0.395 [0.346, 0.448] |
| QuixBugs canonical v7 (all evaluated pairs) | D1C | M | exposed | 32 (8/24) | 8 | 0.898 [0.753, 1.000] | 0.721 [0.479, 0.922] | 0.432 [0.305, 0.557] | 0.211 [0.083, 0.323] | 0.594 [0.417, 0.750] | 0.688 [0.562, 0.875] | 0.552 [0.375, 0.734] | 0.698 [0.469, 0.922] |
| QuixBugs canonical v7 (all evaluated pairs) | D1C | M | complement | 120 (32/88) | 32 | 0.240 [0.188, 0.299] | 0.384 [0.328, 0.438] | 0.508 [0.440, 0.574] | 0.212 [0.146, 0.287] | 0.500 [0.500, 0.500] | 0.516 [0.500, 0.547] | 0.388 [0.335, 0.440] | 0.389 [0.335, 0.441] |
| QuixBugs canonical v7 (all evaluated pairs) | D1C | P | exposed | 120 (8/112) | 40 | 0.862 [0.649, 1.000] | 0.701 [0.486, 0.901] | 0.427 [0.313, 0.558] | 0.204 [0.084, 0.360] | 0.618 [0.482, 0.796] | 0.688 [0.500, 0.875] | 0.518 [0.356, 0.710] | 0.685 [0.462, 0.907] |
| QuixBugs canonical v7 (all evaluated pairs) | D1C | P | complement | 144 (32/112) | 40 | 0.269 [0.214, 0.333] | 0.390 [0.341, 0.445] | 0.506 [0.439, 0.570] | 0.211 [0.147, 0.282] | 0.491 [0.473, 0.500] | 0.516 [0.500, 0.554] | 0.398 [0.352, 0.450] | 0.395 [0.346, 0.448] |
| QuixBugs canonical v7 (all evaluated pairs) | D2 | M | exposed | 32 (8/24) | 8 | 0.898 [0.753, 1.000] | 0.721 [0.479, 0.922] | 0.432 [0.305, 0.557] | 0.211 [0.083, 0.323] | 0.594 [0.417, 0.750] | 0.688 [0.562, 0.875] | 0.552 [0.375, 0.734] | 0.698 [0.469, 0.922] |
| QuixBugs canonical v7 (all evaluated pairs) | D2 | M | complement | 120 (32/88) | 32 | 0.240 [0.188, 0.299] | 0.384 [0.328, 0.438] | 0.508 [0.440, 0.574] | 0.212 [0.146, 0.287] | 0.500 [0.500, 0.500] | 0.516 [0.500, 0.547] | 0.388 [0.335, 0.440] | 0.389 [0.335, 0.441] |
| QuixBugs canonical v7 (all evaluated pairs) | D2 | P | exposed | 120 (8/112) | 40 | 0.862 [0.649, 1.000] | 0.701 [0.486, 0.901] | 0.427 [0.313, 0.558] | 0.204 [0.084, 0.360] | 0.618 [0.482, 0.796] | 0.688 [0.500, 0.875] | 0.518 [0.356, 0.710] | 0.685 [0.462, 0.907] |
| QuixBugs canonical v7 (all evaluated pairs) | D2 | P | complement | 144 (32/112) | 40 | 0.269 [0.214, 0.333] | 0.390 [0.341, 0.445] | 0.506 [0.439, 0.570] | 0.211 [0.147, 0.282] | 0.491 [0.473, 0.500] | 0.516 [0.500, 0.554] | 0.398 [0.352, 0.450] | 0.395 [0.346, 0.448] |
| BugsInPy v7 (VALID set) | D1 | M | exposed | 15 (4/11) | 4 | 0.636 [0.333, 0.896] | 0.511 [0.216, 0.708] | 0.693 [0.458, 1.000] | 0.659 [0.250, 1.000] | 0.500 [0.500, 0.500] | 0.534 [0.500, 0.550] | 0.511 [0.229, 0.667] | 0.511 [0.229, 0.667] |
| BugsInPy v7 (VALID set) | D1 | M | complement | 132 (37/95) | 35 | 0.384 [0.302, 0.470] | 0.437 [0.358, 0.515] | 0.634 [0.555, 0.714] | 0.428 [0.304, 0.549] | 0.495 [0.483, 0.500] | 0.472 [0.411, 0.530] | 0.430 [0.354, 0.503] | 0.440 [0.370, 0.505] |
| BugsInPy v7 (VALID set) | D1 | P | exposed | 110 (4/106) | 39 | 0.683 [0.545, 0.805] | 0.575 [0.270, 0.769] | 0.744 [0.454, 1.000] | 0.637 [0.111, 1.000] | 0.495 [0.485, 0.500] | 0.541 [0.333, 0.788] | 0.599 [0.270, 0.883] | 0.594 [0.270, 0.864] |
| BugsInPy v7 (VALID set) | D1 | P | complement | 143 (37/106) | 39 | 0.380 [0.296, 0.464] | 0.425 [0.344, 0.501] | 0.624 [0.542, 0.702] | 0.431 [0.313, 0.551] | 0.495 [0.485, 0.500] | 0.469 [0.404, 0.530] | 0.420 [0.341, 0.493] | 0.429 [0.355, 0.495] |
| BugsInPy v7 (VALID set) | D1C | M | exposed | 7 (2/5) | 2 | 0.550 [0.000, 0.833] | 0.600 [0.250, 0.833] | 0.700 [0.500, 1.000] | 0.500 [0.000, 1.000] | 0.500 [0.500, 0.500] | 0.550 [0.500, 0.550] | 0.650 [0.650, 0.750] | 0.650 [0.650, 0.750] |
| BugsInPy v7 (VALID set) | D1C | M | complement | 140 (39/101) | 37 | 0.399 [0.317, 0.481] | 0.434 [0.360, 0.505] | 0.640 [0.564, 0.720] | 0.452 [0.337, 0.579] | 0.495 [0.484, 0.500] | 0.474 [0.413, 0.527] | 0.429 [0.357, 0.497] | 0.437 [0.372, 0.498] |
| BugsInPy v7 (VALID set) | D1C | P | exposed | 108 (2/106) | 39 | 0.691 [0.543, 0.812] | 0.693 [0.547, 0.817] | 0.712 [0.393, 1.000] | 0.552 [0.073, 1.000] | 0.495 [0.485, 0.500] | 0.566 [0.300, 0.863] | 0.726 [0.478, 0.952] | 0.717 [0.478, 0.935] |
| BugsInPy v7 (VALID set) | D1C | P | complement | 145 (39/106) | 39 | 0.396 [0.310, 0.482] | 0.427 [0.348, 0.501] | 0.632 [0.553, 0.709] | 0.446 [0.327, 0.564] | 0.495 [0.485, 0.500] | 0.472 [0.410, 0.530] | 0.422 [0.347, 0.492] | 0.431 [0.360, 0.495] |
| BugsInPy v7 (VALID set) | D2 | M | exposed | 7 (2/5) | 2 | 0.600 [0.000, 1.000] | 0.350 [0.000, 0.350] | 0.450 [0.450, 0.500] | 0.400 [0.000, 0.667] | 0.500 [0.500, 0.500] | 0.550 [0.500, 0.550] | 0.450 [0.000, 0.750] | 0.450 [0.000, 0.750] |
| BugsInPy v7 (VALID set) | D2 | M | complement | 140 (39/101) | 37 | 0.407 [0.326, 0.492] | 0.441 [0.365, 0.513] | 0.644 [0.564, 0.721] | 0.457 [0.337, 0.581] | 0.495 [0.484, 0.500] | 0.476 [0.420, 0.527] | 0.434 [0.360, 0.505] | 0.444 [0.380, 0.507] |
| BugsInPy v7 (VALID set) | D2 | P | exposed | 108 (2/106) | 39 | 0.708 [0.556, 0.829] | 0.696 [0.542, 0.810] | 0.493 [0.392, 0.610] | 0.274 [0.066, 0.500] | 0.495 [0.485, 0.500] | 0.743 [0.593, 0.866] | 0.804 [0.605, 0.951] | 0.795 [0.604, 0.935] |
| BugsInPy v7 (VALID set) | D2 | P | complement | 145 (39/106) | 39 | 0.395 [0.306, 0.482] | 0.427 [0.347, 0.502] | 0.643 [0.568, 0.718] | 0.460 [0.343, 0.579] | 0.495 [0.485, 0.500] | 0.463 [0.400, 0.520] | 0.418 [0.340, 0.488] | 0.427 [0.354, 0.492] |

Exposure counts:

| Dataset | Definition | Positives exposed | Positives not exposed | Positives unknown | Negatives exposed (sanity) | Negatives unknown |
|---|---|---|---|---|---|---|
| QuixBugs canonical v7 (all evaluated pairs) | D1 | 8 | 32 | 0 | 2 of 112 | 0 |
| QuixBugs canonical v7 (all evaluated pairs) | D1C | 8 | 32 | 0 | 0 of 112 | 0 |
| QuixBugs canonical v7 (all evaluated pairs) | D2 | 8 | 32 | 0 | 2 of 112 | 0 |
| BugsInPy v7 (VALID set) | D1 | 4 | 35 | 2 | 15 of 106 | 5 |
| BugsInPy v7 (VALID set) | D1C | 2 | 37 | 2 | 8 of 106 | 5 |
| BugsInPy v7 (VALID set) | D2 | 2 | 38 | 1 | 12 of 106 | 2 |

Adopted reading:

| Dataset | Adopted reading (lowest exposed-subset SBG V5 AUROC) | SBG V5 AUROC exposed subset | SBG V5 AUROC complement | Original AUROC |
|---|---|---|---|---|
| QuixBugs canonical v7 (all evaluated pairs) | d1_P_exposed | 0.862 [0.649, 1.000] | 0.269 [0.214, 0.333] | 0.388 [0.285, 0.503] |
| BugsInPy v7 (VALID set) | d1c_M_exposed | 0.550 [0.000, 0.833] | 0.399 [0.317, 0.481] | 0.410 [0.326, 0.494] |

D1 consistency with the frozen run:

| Dataset | Pairs with frozen output_reading_reference | Pairs with recomputed D1 | D1 agrees with frozen reference | D1 entry name matches frozen base_entry |
|---|---|---|---|---|
| QuixBugs canonical v7 (all evaluated pairs) | 0 | 152 | 0 of 0 | 152 of 152 |
| BugsInPy v7 (VALID set) | 140 | 140 | 140 of 140 | 140 of 147 |

## Table 3. Shortcut baselines next to SBG V5 on the original real-bug sets (EXPLORATORY; P5_SUBSET.json, key full)

Edit size = static_ast / static_token; also exception fraction, call count, coverage size, combined shortcut. Higher AUROC = better; chance 0.5. Last column is the paired cluster-bootstrap difference of SBG V5 minus the best shortcut by AUROC.

| Dataset (original frozen set) | n pairs (pos/neg) | programs | sbg_v5 | sbg_v3 | static_ast | static_token | exception_fraction | call_count | coverage_size | combined_shortcut | sbg_v5 minus best shortcut: delta [CI] |
|---|---|---|---|---|---|---|---|---|---|---|---|
| QuixBugs canonical v7 (all evaluated pairs) | 152 (40/112) | 40 | 0.388 [0.285, 0.503] | 0.452 [0.378, 0.535] | 0.490 [0.428, 0.549] | 0.209 [0.151, 0.269] | 0.517 [0.482, 0.555] | 0.550 [0.512, 0.600] | 0.422 [0.362, 0.490] | 0.453 [0.380, 0.532] | call_count: -0.162 [-0.244, -0.075] |
| BugsInPy v7 (VALID set) | 147 (41/106) | 39 | 0.410 [0.326, 0.494] | 0.440 [0.362, 0.513] | 0.636 [0.563, 0.710] | 0.451 [0.337, 0.566] | 0.495 [0.485, 0.500] | 0.476 [0.414, 0.529] | 0.437 [0.365, 0.505] | 0.445 [0.376, 0.506] | static_ast: -0.226 [-0.324, -0.125] |

## Table 4. Java / C

| Language | Status | Detail |
|---|---|---|
| Java | SMOKE RUN COMPLETED (1 program, no result claimed) | `experiments/final/external_java.py run --only BITCOUNT --regimes canonical` on openjdk version "21.0.12.1" 2026-08-18 LTS: return code 0, pair rows written 4; frozen Java artifacts in repository: none. Full 40-program run NOT RUN. No Java result is claimed. |
| C | NOT RUN (no C pipeline in repository) | |

## Caveats (all apply)

- Machine load: the Mac was shared with other agents; per-run 1-minute load is in the metadata table. QuixBugs uses a 1 s per-trace limit, so its evaluated set depends on load; the differences are in the evaluated-set table. The load sampler logged at irregular intervals, so the load statistics cover only part of each run.
- The podman VM has 2 vCPUs while the QuixBugs harness uses 3 parallel workers; the container QuixBugs run is oversubscribed by construction. The harness was not changed.
- The frozen artifacts were produced with 3.13.15 (BugsInPy) / 3.9 (QuixBugs file metadata); the re-runs use 3.13.5 and 3.13.18. Patch-version drift is not separated from load effects.
- The exposed subset is small: the number of exposed positives is in the exposure-count table. Subset AUROCs rest on few programs; the QuixBugs exposed subset is selected by output behaviour, which is related to trace differences, so its AUROC is not an estimate of performance on all bugs.
- Under the adopted (less favourable) reading the exposed-subset SBG V5 AUROC and the complement AUROC are in the adoption table; the complement for QuixBugs stays below chance. These are descriptive partitions of a negative result; they do not change the headline.
- D1/D1c/D2 are output-reading executions used only to partition pairs; they are not SBG scores and not an SBG result. Negatives flagged as exposed (sanity column) show residual measurement artefacts (renamed functions change exception types or reprs).
- Positives with unknown exposure (entry or load failure) are placed in the complement.
- BugsInPy exposure covers the 147-pair VALID set (positives observable from the entry), the same set as the headline.

## Gate

PASS if every table cell above is script-produced: Tables 1-4 are generated by p5_rerun_compare.py, p5_subset.py and this script from the JSON artifacts. The prose paragraphs contain no hand-typed measurements.
