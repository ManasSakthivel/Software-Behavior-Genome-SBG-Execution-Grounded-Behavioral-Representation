# SBG reproducibility image (built and tested with podman on linux/s390x).
# Base pinned by digest of the s390x manifest. Tag python:3.13-slim resolved to
# CPython 3.13.18 on 2026-12-12; artifacts were produced on 3.13.15 (patch drift recorded
# in reports/readiness/PHASE0_5_container.md). For amd64 use Containerfile.amd64.
# Default base: the s390x digest used for the original build. Override per platform with --build-arg BASE=...
ARG BASE=docker.io/library/python@sha256:55995204cad597dab4d625d0e998ed2be982d0df9f57308569a78d0f3f006cf8
FROM ${BASE}
ENV PYTHONHASHSEED=0 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONUNBUFFERED=1
WORKDIR /work
COPY requirements-lock.txt /tmp/requirements-lock.txt
RUN apt-get update && apt-get install -y --no-install-recommends make \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r /tmp/requirements-lock.txt \
    && useradd --create-home --uid 1000 sbg \
    && chown sbg /work
USER sbg
CMD ["python", "-m", "pytest", "sbg/", "tests/", "-q"]
