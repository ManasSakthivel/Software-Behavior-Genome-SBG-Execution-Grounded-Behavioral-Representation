# Phase 0.5: containerization (podman, linux/s390x)

Files: `Containerfile` (built, tested), `Containerfile.amd64` (UNTESTED, not built), `.containerignore`, Makefile targets `container-build`, `container-test`, `container-reproduce-all`.

## Result
- Registry reachable from the VM; `docker.io/library/python:3.13-slim` has an s390x manifest.
- Interpreter obtained: **CPython 3.13.18** (GCC 14.2.0). Frozen artifacts were produced on **3.13.15**: patch-level drift of 3 releases, same minor. Not exactly matched; the Phase 0.6 reproduce comparison must show whether this matters (pipeline is stdlib-only, PYTHONHASHSEED=0 is set).
- Base pinned by digest: `sha256:55995204cad597dab4d625d0e998ed2be982d0df9f57308569a78d0f3f006cf8` (s390x manifest).
- Built image `sbg-repro:latest`: digest `sha256:570575793a97e281589b4a03fcc7ee1d01b589fb43afa852981cc1f4c7d53ddf`, arch s390x, id 898b2c6dd63b. Installs pytest 9.1.1, pluggy 1.6.0 from requirements-lock.txt, plus `make` via apt (needed by reproduce-all). Runs as uid 1000 `sbg`, WORKDIR /work, PYTHONHASHSEED=0.
- Built from `git archive HEAD` (bff881fb) snapshot, not the live working tree.
- `make container-test` on the VM (exit 0): **803 passed, 4 skipped, 8 warnings in 152 s**. Warnings: SyntaxWarning in a benchmark variant file, and PytestCacheWarning (non-root uid cannot write the root-owned bind mount; harmless).
- Memory: 1.7 GB was sufficient for build and tests (about 110 MB free at the end, page cache excluded; no OOM).

## Notes and caveats
- `container-reproduce-all` runs the existing `reproduce-all` target with `PYTHON=python` and `--user 0` so the bind mount is writable; it was NOT run (Phase 0.6).
- Image is only built from the lock file at build time; the repo is bind-mounted at runtime (`:Z`).
- Base digest is s390x-specific; `Containerfile.amd64` uses the floating tag and is untested.
- A newer 3.13.15 interpreter is not available via the floating tag; an exact match would need a specific older tag/digest if still published (not attempted).
