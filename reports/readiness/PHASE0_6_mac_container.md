# Phase 0.6: Mac (arm64) container build and light tests (2026-12-12)

Host details: see MAC_ENV.md. Runtime: podman 6.0.0, machine 2 CPUs / 2 GiB.

## Build

- The committed `Containerfile` pins the s390x base digest (sha256:5599...f8cd), which cannot run on arm64. The build used the same Containerfile with only the `FROM` line replaced by the arm64 digest of `python:3.13-slim`: `docker.io/library/python@sha256:23b1477718ab33f0a4ce93553ba085a09ac7ea65171c7f4af028a9aca223ab5d` (arm64, CPython 3.13.18, GCC 14.2.0). The Containerfile itself is unchanged; `make container-build-local` automates the substitution.
- Command: `podman build -f <Containerfile with arm64 FROM> -t sbg-repro:local .`
- `podman image inspect sbg-repro:local --format '{{.Digest}} {{.Architecture}}'` gives `sha256:0810388095f40e58c3d5a04012d7aa660e0be263e1b7fcfdb43fb26504535cfc arm64` (image ID 9c453e006918). Local digest of an unpushed image is build-specific, not a reproducible identity; the base digest above is the pin.
- In-image Python: 3.13.18.

## Python patch versions

| Environment | CPython |
|---|---|
| Frozen artifacts (requirements-lock.txt header) | 3.13.15 |
| Mac pyenv | 3.13.5 |
| VM / container image (s390x and arm64) | 3.13.18 |

## Light tests

- Source: `git archive HEAD` extracted to a scratch dir (not the live tree), mounted at /work.
- Command: `podman run --rm --user 0 -v <snapshot>:/work:Z sbg-repro:local python -m pytest sbg/ tests/ -q -p no:cacheprovider`
- Result: **803 passed, 4 skipped, 0 failed**, 7 warnings, 654.92 s (10:55 wall; slowed by a concurrent Python 3.13 job on the host and the 2-CPU VM).

## Heavy reproduction: pending

Not run (2 GiB / 2 CPU machine; about 60 min plus the known slow pair test__ds_hash_table__sp-1_s0). Exact command:

    podman run --rm --user 0 -v <clean-snapshot>:/work:Z sbg-repro:local make reproduce-all PYTHON=python

(or `make container-reproduce-local`). See REPRODUCE.md.
