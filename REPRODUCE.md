# Reproducing the results

All commands use podman (not docker). The image is `sbg-repro`; Python 3.13 slim, `PYTHONHASHSEED=0`, stdlib-only pipeline plus pinned pytest.

## Where to run what

- Heavy extraction (`make reproduce-all`, about 60 min on a fast multi-core host) should run on a multi-core machine (Apple Silicon Mac or x86-64) through the container.
- The s390x VM (1 CPU, 1.7 GB) is used only for container build and light tests. Do not run heavy extraction there.
- The Mac podman machine (2 CPUs, 2 GiB) is sized for build and light tests too. For heavy runs, raise it first (`podman machine set --cpus 8 --memory 8192`) or run natively with `PYTHONHASHSEED=0`.

## Build

- arm64 (Mac): `make container-build-local` (tag `sbg-repro:local`; same Containerfile with the base pinned to the arm64 python:3.13-slim digest).
- x86-64: `podman build --platform linux/amd64 -f Containerfile.amd64 -t sbg-repro:amd64 .` (untested).
- s390x: `make container-build`.

## Light tests

    make container-test-local

Equivalent: `podman run --rm --user 0 -v <snapshot>:/work:Z sbg-repro:local python -m pytest sbg/ tests/ -q -p no:cacheprovider`.

## Heavy reproduction (pending: not yet run on the Mac)

    make container-reproduce-local

Equivalent: `podman run --rm --user 0 -v "$(pwd)":/work:Z sbg-repro:local make reproduce-all PYTHON=python`

This writes into the mounted tree; run it on a clean checkout or snapshot. Then `make verify-artifacts` compares against the frozen artifacts.

## Known slow pair

`test__ds_hash_table__sp-1_s0` is far slower than the rest. `sbg/v5/temporal_genome_v5.py` (lines ~374-382) has O(U^2 * L^2) loops with no cap on `call_seq`; here L is about 3325 to 3330 calls (U=75 base, 21 variant). Expect that single pair to dominate runtime and do not treat it as a hang. See `reports/readiness/PAIR112_PROVENANCE.md`.

## Python version drift

Frozen artifacts: 3.13.15; image: 3.13.18; Mac pyenv: 3.13.5. See `reports/readiness/MAC_ENV.md`.
