
## Phase 0.5 (container) VM commands
VM: IBM Z (s390x) Linux VM, 1 vCPU, 1.7 GB RAM, 232 GB disk, Red Hat Enterprise Linux 9.9, Podman 5.8.2; key-based SSH (BatchMode). Work dir /root/sbg_work/.
| # | Command (abridged) | Exit |
|---|---|---|
| 1 | `uname -m; free -m; podman pull --arch s390x docker.io/library/python:3.13-slim` | 0 (s390x, 1731 MB total) |
| 2 | `podman run --rm python:3.13-slim python -VV` -> Python 3.13.18 (Nov 24 2026, GCC 14.2.0); base digest sha256:55995204cad597dab4d625d0e998ed2be982d0df9f57308569a78d0f3f006cf8 s390x | 0 |
| 3 | `git archive HEAD (bff881fb) \| ssh tar -x -C /root/sbg_work/repo`, plus overlay of Containerfile, Containerfile.amd64, .containerignore, Makefile | 0 |
| 4 | `nohup podman build -t sbg-repro:latest .` (log /root/sbg_work/build.log) | 0 (Successfully tagged) |
| 5 | `podman image inspect sbg-repro:latest --format '{{.Digest}} {{.Architecture}}'` -> sha256:570575793a97e281589b4a03fcc7ee1d01b589fb43afa852981cc1f4c7d53ddf s390x (image id 898b2c6dd63b) | 0 |
| 6 | `podman run --rm sbg-repro:latest python -VV; id -u; echo $PYTHONHASHSEED` -> 3.13.18, uid 1000, 0 | 0 |
| 7 | `make container-test` (log /root/sbg_work/test.log): 803 passed, 4 skipped, 8 warnings in 152 s | 0 |
