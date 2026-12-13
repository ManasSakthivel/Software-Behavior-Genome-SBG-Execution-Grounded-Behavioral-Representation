# Mac host environment (2026-12-12)

| Item | Value |
|---|---|
| macOS | 26.6.2 (build 25G83), `sw_vers` |
| Arch | arm64 (`uname -m`) |
| CPU | Apple M4 Max, 14 cores (10 P + 4 E), `hw.ncpu`=14 |
| RAM | 38654705664 bytes (36 GiB) |
| Model | MacBook Pro, Mac16,5 |
| Python (pyenv) | 3.13.5, `Python 3.13.5 (main, Jul 28 2026, 11:59:44) [Clang 17.0.0 (clang-1700.0.13.5)]` at `~/.pyenv/versions/3.13.5/bin/python3.13` |
| `PYTHONHASHSEED` | unset in the login shell; the container image sets `PYTHONHASHSEED=0`. Set it explicitly (`PYTHONHASHSEED=0`) for any native run. |
| `python3.13 -m pip freeze` | empty (no packages installed). The pipeline is stdlib-only; pytest pins live in `requirements-lock.txt`. |
| Podman | 6.0.0, machine `podman-machine-default` (applehv), 2 CPUs, 2 GiB, 20 GiB disk |

## Python patch-version drift

| Environment | CPython | Role |
|---|---|---|
| Frozen artifacts (`requirements-lock.txt` header) | 3.13.15 | produced the published numbers |
| Mac pyenv | 3.13.5 | host, native runs only |
| python:3.13-slim image (arm64 and s390x, 2026-12-12) | 3.13.18 | container, VM and Mac |

No environment matches 3.13.15 exactly. Hash-seed pinning and the stdlib-only pipeline are the controls; any numeric difference from the frozen artifacts must be checked by `make verify-artifacts`.

## Container-build VM (spec only; no host names or credentials are recorded in this repository)
IBM Z (s390x) Linux VM, 1 vCPU, 1.7 GB RAM, 232 GB disk, Red Hat Enterprise Linux 9.9, Podman 5.8.2 (read on 2026-12-13). Used for container build and light tests only.
