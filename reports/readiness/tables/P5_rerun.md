| Dataset | Run | Interpreter | Evaluated frozen / rerun | Only-frozen / only-rerun | Frozen AUROC (own set) | Rerun AUROC (own set) | Frozen / rerun AUROC on common pairs | sbg_v5 pairs changed (common) | max abs diff sbg_v5 |
|---|---|---|---|---|---|---|---|---|---|
| QuixBugs canonical v7 (headline) | mac | Mac pyenv CPython 3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)] | 152 / 151 | 1 / 0 | 0.3877 [0.2847, 0.5034] | 0.3846 [0.2834, 0.4950] | 0.3720 / 0.3846 (n=151) | 6 | 0.027032326 |
| QuixBugs declared v7 | mac | Mac pyenv CPython 3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)] | 99 / 100 | 2 / 3 | 0.7022 [0.5836, 0.8166] | 0.7007 [0.5817, 0.8162] | 0.6957 / 0.6957 (n=97) | 1 | 0.03979998399999998 |
| BugsInPy v7 (headline) | mac | Mac pyenv CPython 3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)] | 147 / 147 | 0 / 0 | 0.4099 [0.3262, 0.4939] | 0.4099 [0.3262, 0.4939] | 0.4099 / 0.4099 (n=147) | 0 | 0.0 |

Run metadata (from P5_META.json of each scratch copy):

- mac: {"interpreter": "Mac pyenv CPython 3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)]", "git_head": "f9a0b2ff27b88a4af4fac2e9231831f6c23a558a", "PYTHONHASHSEED": "0", "host": "macOS-26.6.2-arm64-arm-64bit-Mach-O", "host_cores": 14, "start_epoch": 1797136183, "end_epoch": 1797154779, "wall_s": 18596, "load_1min_samples": 34, "load_1min_min": 3.65, "load_1min_max": 10.51, "load_1min_mean": 5.4, "loaded_note": "other agents' jobs ran concurrently; not an idle machine"}
