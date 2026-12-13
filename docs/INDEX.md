# Documentation index

Single entry point. Status of this package: prepared for submission to IEEE Access (not yet submitted). The contribution
framing (evaluation methodology and negative-finding study) is pending human sign-off.

## Claims and framing

| Document | What it is |
|---|---|
| [`../CLAIMS.md`](../CLAIMS.md), [`../claims.yaml`](../claims.yaml) | The claim ledger: every reported number, its artifact, hash, status and reproduction status. `python3 scripts/check_claims.py` verifies it |
| [`../reports/readiness/CLAIM_DECISION.md`](../reports/readiness/CLAIM_DECISION.md) | Contribution framing, sentences the manuscript MAY and MAY NOT say. PENDING HUMAN SIGN-OFF |
| [`../README.md`](../README.md) | Generated from the ledger by `experiments/readiness/build_readme.py` |
| [`../reports/readiness/FINAL_READINESS_REPORT.md`](../reports/readiness/FINAL_READINESS_REPORT.md) | Status of the readiness work, residual risks, human actions |
| [`../reports/readiness/HUMAN_ACTIONS.md`](../reports/readiness/HUMAN_ACTIONS.md) | What a human must still do |

## Protocol and preregistration

| Document | What it is |
|---|---|
| [`current/EVALUATION_PLAN_INDEPENDENT.md`](current/EVALUATION_PLAN_INDEPENDENT.md) | Preregistration of the independent-software evaluation (hash-listed in `benchmark/independent/FREEZE_MANIFEST.json`). NOT RUN |
| [`current/EVALUATION_PLAN_V9.md`](current/EVALUATION_PLAN_V9.md), [`current/EVALUATION_PLAN_V8.md`](current/EVALUATION_PLAN_V8.md), [`current/EVALUATION_PROTOCOL.md`](current/EVALUATION_PROTOCOL.md) | Plans and protocol for the V8, V9 and V10 evaluations |
| [`current/STATISTICAL_PROTOCOL.md`](current/STATISTICAL_PROTOCOL.md), [`../reports/readiness/STATISTICS_APPENDIX.md`](../reports/readiness/STATISTICS_APPENDIX.md) | Statistical procedures and the appendix |
| [`current/TEST_SET_CHRONOLOGY.md`](current/TEST_SET_CHRONOLOGY.md) | What is and is not held out |
| [`current/LIMITATIONS.md`](current/LIMITATIONS.md), [`../reports/readiness/THREATS_TO_VALIDITY.md`](../reports/readiness/THREATS_TO_VALIDITY.md) | Limitations and threats to validity |
| [`../reports/readiness/KNOWN_ISSUES.md`](../reports/readiness/KNOWN_ISSUES.md), [`../reports/readiness/PUBLISHED_PROTOCOL_GAP.md`](../reports/readiness/PUBLISHED_PROTOCOL_GAP.md) | Known issues and the published-protocol reproduction gap |

Other protocol notes are in [`current/`](current/) (benchmark, entry points, class drivers, input aliasing, freeze readiness, fresh programs).

## Reproduction

| Document | What it is |
|---|---|
| [`../REPRODUCE.md`](../REPRODUCE.md) | Podman commands, interpreters, runtimes, expected outcomes and deviations |
| [`current/REPRODUCTION.md`](current/REPRODUCTION.md), [`current/PYTHON_VERSIONS.md`](current/PYTHON_VERSIONS.md) | Earlier reproduction notes and interpreter sensitivity (partly superseded by `REPRODUCE.md`) |
| [`REPO_MAP.md`](REPO_MAP.md) | Directory-by-directory map with frozen status |

## Licences and provenance

| Document | What it is |
|---|---|
| [`../THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md), [`../NOTICE.md`](../NOTICE.md), [`../LICENSE`](../LICENSE) | Notices and licences |
| [`../reports/readiness/LICENSES_PROVENANCE.md`](../reports/readiness/LICENSES_PROVENANCE.md), [`../reports/readiness/LICENSING_DECISIONS.md`](../reports/readiness/LICENSING_DECISIONS.md) | Provenance table and licensing decisions, including the open GPL-3.0 aggregate risk |

## Archive

[`../archive/INDEX.md`](../archive/INDEX.md) lists superseded and workspace material (nothing deleted).

## Terminology

**single-frozen-run**: a single frozen run on a withheld same-author set, with ordering attested only by file-internal
timestamps. It is not a claim of an externally verifiable hold-out; see `current/TEST_SET_CHRONOLOGY.md`.

**FROZEN, NEGATIVE, EXPLORATORY** (ledger statuses): FROZEN = pre-declared and frozen before scoring; NEGATIVE = original
null or below-chance result, kept in the main tables; EXPLORATORY = analysis run after the frozen result was seen.

**NOT RUN**: the independent-software evaluation is prepared and preregistered but has not been scored; no result exists.

## History note (2026-12-14)
`main` and `ieee-access-readiness` were rewritten to remove AI-tool trailer lines from commit messages. Commit hashes cited in older documents refer to the pre-rewrite history; `reports/readiness/COMMIT_MAP_MAIN_SCRUB.csv` maps old to new. File contents are unchanged.

## Independent-set status (2026-12-14)
The independent-software set is built and preregistered but not scored; its labels were found unreliable in a blind audit. See [`docs/current/EVALUATION_PLAN_INDEPENDENT_STATUS.md`](current/EVALUATION_PLAN_INDEPENDENT_STATUS.md) and [`reports/readiness/P4_LABEL_AUDIT_REPORT.md`](../reports/readiness/P4_LABEL_AUDIT_REPORT.md).
