# Reproducing the results (draft replacement for REPRODUCE.md)

Status: PROPOSAL for the lead to merge. The live `REPRODUCE.md`, `Containerfile`, `Containerfile.amd64` and `Makefile` were not edited. Everything below is taken from files in the repository; items not established are marked UNKNOWN and listed in `reports/readiness/PHASE7_notes.md`. Podman only; no Docker; no sudo.

## 1. What this package can and cannot reproduce

Read this section before running anything. Details and evidence: `reports/readiness/PUBLISHED_PROTOCOL_GAP.md`, `PHASE_0_REPORT.md`, `STATISTICS_APPENDIX.md`.

| Result | Expected outcome | Evidence |
|---|---|---|
| Static audits, manifest, generated tables, consistency checks (`make verify-artifacts`, `make check`) | Deterministic and byte-identical | `docs/current/REPRODUCTION.md`; `PHASE_1_REPORT.md` (11 of 11 checks, 18 of 18 frozen hashes) |
| Unit and integration tests (`pytest sbg/ tests/`) | 803 passed, 4 skipped on arm64 and s390x containers (CPython 3.13.18). Not expected to pass on macOS system Python 3.9.6: `tests/test_tracer_isolation.py` aborts (rc 134) | `PHASE0_5_container.md`, `PHASE0_6_mac_container.md`, `KNOWN_ISSUES.md` KI-1 |
| V10 (638 matched pairs) and V9c-val frozen scores, re-extracted | Match the frozen scores exactly on the Mac, CPython 3.13.5: 0 pairs changed (V10 641 evaluated, V9c-val 434 common), full-input control 638 of 638 pairs, max abs diff 0.0 | `artifacts/readiness/ALIASING_IMPACT.json`; `artifacts/readiness/P2_8_input_sufficiency.json` `frozen_reproduction_at_full_inputs` |
| `output_free_v6` test | Matches the frozen pair file on all 378 evaluated pairs only with the pre-fix code (commit `dc09fe40`); the current frozen-hash code differs on 45 pairs (input-aliasing fix, 2026-10-25). The frozen file also carries two extra score fields that `run_main_evaluation.py` does not write | `PHASE_2_REPORT.md` reproduction status; `artifacts/readiness/P2_12_repro_auroc.json`; claims AL1, AL1b |
| **Published protocol** (`make reproduce-v5`) | **Does NOT match bit for bit** on any tested interpreter, seed or host. Same-machine reruns are byte-identical | `PUBLISHED_PROTOCOL_GAP.md`; `artifacts/readiness/P2_15_gap_runs.json`; claim AL2 |
| Hard-negative and regression experiments (`make reproduce-fast`, `make check-reproduction`) | Counts identical on any interpreter; per-pair distances bit-identical only on CPython 3.13; the container uses 3.13.18 and this was run (outputs written) on s390x, but a bit-for-bit comparison against the frozen files on 3.13.15 was not recorded | `docs/current/REPRODUCTION.md`; `PHASE_0_REPORT.md` row `make reproduce-fast` |

### 1.1 The published-protocol gap, stated plainly

* A re-run of `run_main_evaluation.py --split test --protocol published` is compared with `artifacts/final/pairs_test_published.jsonl` (643 evaluated of 744 pairs). On the Mac (CPython 3.13.5), 130 pairs differ in SBG V5 score with a maximum absolute difference 0.009674; 113 pairs still differ on CPython 3.13.15 (`P2_15_gap_runs.json`).
* Explained: `res_object_pool` (48 pairs), by the interpreter patch version (3.13.5 gives 925 base events; 3.13.15 and 3.13.18 give 955, the frozen count).
* Not explained: `ds_hash_table` (depends on `PYTHONHASHSEED` and on the patch version; no tested seed, interpreter or host reproduces the frozen values), `file_config_parser` (call-level score only), and one pair each in `api_rate_limiter` and `fsm_vending_machine`.
* Gate 0 was closed as PASS WITH DISCLOSED DEVIATION with a tolerance (at most 0.05 absolute per pair, at most 0.001 pooled AUROC, no change in evaluated status) that was **chosen after seeing the data** (observed maxima 0.0432 and 0.00053 over six re-runs). It is not a pre-registered tolerance.
* The published-protocol headline is near chance (pooled SBG V5 AUROC frozen 0.545743, re-runs 0.545801 to 0.545985; `P2_15_gap_runs.json` `runs.<name>.auroc.sbg_v5`), so it does not depend on the gap.
* Not tested: any x86_64 host, and the hardware and seed of the original run.

A reproducer should therefore treat `make reproduce-v5` as "reproduces within the disclosed tolerance", not as bit-identical.

## 2. Interpreters

| Interpreter | Where it appears | Note |
|---|---|---|
| CPython 3.13.15 | `requirements-lock.txt` header ("artifacts were produced on 3.13.15"); published and BugsInPy/QuixBugs artifacts (`external/bugsinpy/manifest.json` `built_with_python`) | The frozen interpreter for the September artifacts |
| CPython 3.13.5 | `artifacts/final/FREEZE_V8.json` and `FREEZE_V10.json` `python` fields; Mac pyenv | Recorded for the V8 and V10 runs; the headline V10 numbers reproduce exactly on it |
| CPython 3.13.18 | `python:3.13-slim` as of 2026-12-12, arm64 and s390x images | Default container interpreter |

No environment matches 3.13.15 in the committed `Containerfile`. To use 3.13.15 use `docker.io/library/python:3.13.15-slim` through Podman (used for gap-run c2; its digest was not recorded, so pin it by digest the first time you pull it and record it).

CPython only (`sys.settrace` is required). The pipeline is standard-library only; pytest and its dependencies are pinned in `requirements-lock.txt`. Always set `PYTHONHASHSEED=0` (the images set it; set it explicitly for native runs, `MAC_ENV.md`). Do not use Apple's system Python 3.9.6 for results.

## 3. Resources and runtimes

| Item | Requirement or measurement | Source |
|---|---|---|
| Light tests | arm64 container, 2 CPUs and 2 GiB podman machine: 803 passed, 4 skipped in 654.92 s (slowed by a concurrent job); s390x 1-CPU VM, 1.7 GB: 152 s | `PHASE0_6_mac_container.md`, `PHASE0_5_container.md` |
| Heavy extraction (`make reproduce-all`) | Use a multi-core host. The repository documents about 45 to 60 minutes; the heavy container run was never completed on the Mac. The Mac used for the readiness gap runs is an Apple M4 Max with 14 cores and 36 GiB | `docs/current/REPRODUCTION.md`, `REPRODUCE.md`, `MAC_ENV.md`. Measured wall time of a completed Mac `reproduce-v5` run: UNKNOWN (not recorded in the files read) |
| 1-CPU VM | **Too slow.** Pair `test__ds_hash_table__sp-1_s0` does not finish on 1 CPU; use the VM for build and light tests only | `PHASE_0_REPORT.md`; `PAIR112_PROVENANCE.md` |
| Podman machine default | 2 CPUs, 2 GiB, 20 GiB disk; raise before heavy runs: `podman machine set --cpus 8 --memory 8192` | `MAC_ENV.md`, `REPRODUCE.md` |
| The slow pair | The temporal extractor is O(U^2 L^2) (`sbg/v5/temporal_genome_v5.py:374-382`); fitted exponents about 2.0 on L and on U (`artifacts/readiness/P2_10_fits.json`). Runtime for `ds_hash_table` is state dependent (cold vs warm `import random`, U 69 vs 21). Expect minutes per variant and do not treat it as a hang | `PAIR112_PROVENANCE.md`; `CONCLUSION_CHANGES.md` item 8 |
| Memory | Peak RSS under 500 MB per the repository's own note (not re-measured here) | `docs/current/REPRODUCTION.md` |

The documented "single core is enough" statement in `docs/current/REPRODUCTION.md` is superseded: it is true for light tests only.

## 4. Build

### 4.1 Current state

The committed `Containerfile` pins the s390x base by digest (`docker.io/library/python@sha256:55995204...3006cf8`, CPython 3.13.18). It cannot run on arm64. The arm64 image `sbg-repro:local` was built by replacing the `FROM` line with the arm64 digest `docker.io/library/python@sha256:23b1477718ab33f0a4ce93553ba085a09ac7ea65171c7f4af028a9aca223ab5d` (CPython 3.13.18); `make container-build-local` does that substitution with `sed` into a temporary `.Containerfile.local` (`Makefile`, `container-build-local`). `Containerfile.amd64` uses the floating tag `python:3.13-slim`, is untested, and is not pinned.

### 4.2 Proposed: one Containerfile, a BASE build argument

Replace the first lines of `Containerfile` (proposal, not applied):

```
# Default base: the s390x digest used for the original build. Override per platform.
ARG BASE=docker.io/library/python@sha256:55995204cad597dab4d625d0e998ed2be982d0df9f57308569a78d0f3f006cf8
FROM ${BASE}
```

Everything after `FROM` stays unchanged. Then no file needs to be edited per architecture:

```
# arm64 (Apple silicon Mac), CPython 3.13.18
podman build \
  --build-arg BASE=docker.io/library/python@sha256:23b1477718ab33f0a4ce93553ba085a09ac7ea65171c7f4af028a9aca223ab5d \
  -t sbg-repro:arm64 .

# s390x (default BASE)
podman build -t sbg-repro:s390x .

# x86_64 (UNTESTED): choose and record a digest first
podman pull --platform linux/amd64 docker.io/library/python:3.13-slim
podman image inspect docker.io/library/python:3.13-slim --format '{{.Digest}}'   # record this value
podman build --platform linux/amd64 --build-arg BASE=docker.io/library/python@sha256:<recorded digest> -t sbg-repro:amd64 .

# exact frozen interpreter (3.13.15), any architecture the tag supports; pin by digest after the first pull
podman build --build-arg BASE=docker.io/library/python:3.13.15-slim -t sbg-repro:py31315 .
```

Corresponding `Makefile` change (proposal): `container-build-local` becomes `podman build --build-arg BASE=$(LOCAL_BASE) -t sbg-repro:local .` and the `sed` step and `.Containerfile.local` file disappear. `Containerfile.amd64` then becomes redundant.

Notes:
* The per-architecture digests above are not interchangeable. A multi-architecture index digest would be the better single pin; its value is UNKNOWN (not recorded) and must be read from the registry the first time (`podman manifest inspect`).
* Record `podman image inspect <image> --format '{{.Digest}} {{.Architecture}}'` with every result. A locally built image's own digest is build specific; the base digest is the identity (`PHASE0_6_mac_container.md`). The values recorded so far: arm64 `sbg-repro:local` `sha256:0810388095f40e58c3d5a04012d7aa660e0be263e1b7fcfdb43fb26504535cfc`; s390x `sbg-repro:latest` `sha256:570575793a97e281589b4a03fcc7ee1d01b589fb43afa852981cc1f4c7d53ddf`.
* The image installs `make` with apt at build time, so two builds on different dates can differ in Debian package versions even with the same base digest.
* The image runs as uid 1000 `sbg`. Use `--user 0` with bind mounts so the mounted tree is writable under rootless Podman (`Makefile`).

## 5. Commands

All commands are Podman. Work on a scratch copy, never on the live checkout: the `reproduce-*` targets **overwrite** frozen artifacts in place (`docs/current/REPRODUCTION.md`: "A `reproduce-*` target overwrites the artifact it produces").

```
# 0. clean snapshot of the committed tree (scratch directory outside the repository)
SNAP=$(mktemp -d)
git archive HEAD | tar -x -C "$SNAP"

# 1. verification only (no experiment runs; deterministic)
podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:arm64 make verify-artifacts PYTHON=python
podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:arm64 make check PYTHON=python

# 2. light tests (about 11 minutes on a 2-CPU podman machine)
podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:arm64 \
  python -m pytest sbg/ tests/ -q -p no:cacheprovider

# 3. fast experiments (hard-negative and regression), then compare with the frozen counts
podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:arm64 make reproduce-fast PYTHON=python
podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:arm64 make check-reproduction PYTHON=python

# 4. heavy: raise the machine first, run in the background
podman machine set --cpus 8 --memory 8192        # then restart the machine
nohup podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:arm64 \
  make reproduce-all PYTHON=python < /dev/null > "$SNAP/../reproduce_all.log" 2>&1 &
```

Equivalent `Makefile` targets exist: `container-build-local`, `container-test-local`, `container-reproduce-local`, and for s390x `container-build`, `container-test`, `container-reproduce-all`. `reproduce-all` is `reproduce-fast reproduce-v5 reproduce-output-free verify-artifacts` (`Makefile` line 156).

Native Mac run (no container), stdlib only:

```
PYTHONHASHSEED=0 ~/.pyenv/versions/3.13.5/bin/python3.13 experiments/final/run_main_evaluation.py --split test --protocol output_free_v6
```

(run inside a scratch copy; this is how the readiness Mac runs were made.)

### 5.1 Reading the outcome

After a run in the snapshot, compare every produced artifact with the committed one:

```
diff -r <checkout>/artifacts/final "$SNAP"/artifacts/final   # <checkout> = the committed tree, untouched
```

Interpretation (from section 1):
* `verify-artifacts`, `check`: must pass with no diff.
* `reproduce-v5` (published): differences in `res_object_pool`, `ds_hash_table`, `file_config_parser` and two single pairs are the known gap. Accept only within the tolerance of section 1.1 and state that the tolerance was chosen after the data were seen. Use `experiments/readiness/p2_15_gap_runs.py` to compare (output `artifacts/readiness/P2_15_gap_runs.json`).
* `reproduce-output-free` (`output_free_v6`): differences on 45 pairs (event count and score; `sort_heapsort` dominates) are the known aliasing effect of the current code; the frozen file additionally has `static_ast` and `static_token` fields that the run does not write.
* `ALIASING_IMPACT.json` was produced with `experiments/readiness/p2_13_aliasing_impact.py` and shows V10 and V9c-val unchanged by the fix.
* A diff in `HARD_NEGATIVE_V5_RESULTS.json` limited to the free-text `threshold_provenance` line is expected (`docs/current/REPRODUCTION.md`, strict mode).
* `artifacts/v5/REGRESSION_EVALUATION_RESULTS.json` is documented as not reproducing (wall-clock volume feature); use `artifacts/final/REGRESSION_V5_RESULTS.json`.

## 6. Readiness-phase analyses (Phase 2, exploratory)

Each script is in `experiments/readiness/`, takes the form `PYTHONHASHSEED=0 python experiments/readiness/p2_<n>_<name>.py` (stdlib only), writes `artifacts/readiness/P2_*.json` and `reports/readiness/tables/P2_*.md`. `p2_7_multiplicity.py` (about 15 s, script docstring) re-reads those artifacts. `p2_8_input_sufficiency.py` has three stages (`oracle`, `score`, `analyze`; score was 755 s of wall time on 4 worker processes, `PHASE2_8_notes.md`). `p2_6_lopo.py` has stages `fits 0`, `fits 1`, `report`. These are exploratory and not part of the frozen reproduction; run them in the snapshot, not in the live tree.

## 7. Checklist for a reproducer

1. Record host architecture, `podman --version`, base-image digest and `python -VV` inside the container.
2. Use `PYTHONHASHSEED=0` (and note that `ds_hash_table` published-protocol values change with the seed).
3. Run on a multi-core host; do not run heavy extraction on a 1-CPU machine.
4. Work on a scratch snapshot; never on the checkout whose frozen artifacts you will compare against.
5. Report differences against section 1; do not describe the published-protocol run as bit-identical.
