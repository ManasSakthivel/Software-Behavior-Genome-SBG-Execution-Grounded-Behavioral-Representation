# Software Behavior Genome (SBG)

> **Target venue: IEEE Access. Status: prepared for submission (not yet submitted).** Contribution framing: an empirical evaluation study and reproducibility record (the framing is pending human sign-off of [`reports/readiness/CLAIM_DECISION.md`](reports/readiness/CLAIM_DECISION.md)). Results are on same-author synthetic benchmarks plus two real-bug corpora where SBG V5 scores below 0.5. The independent-software set is built and preregistered but **not scored**: a blind audit found its labels unreliable (see below).

SBG builds a behavioural profile of a Python program from execution traces on a set of declared inputs (call graph, call-order
patterns, exception structure, temporal ordering, abstract value-state transitions) and scores the distance between two
versions of the program. The score does not read return values, printed output, expected outputs or labels. The tracer is
Python-only (CPython, `sys.settrace`). This repository is the evaluation record for that score: the benchmarks, the frozen
evaluators, the baselines, a claim ledger that ties every reported number to an artifact, and the analyses of where the
reported numbers stop being informative.

Start at [`docs/INDEX.md`](docs/INDEX.md). Every number below is generated from [`claims.yaml`](claims.yaml) by
`experiments/readiness/build_readme.py`; claim IDs are given so each can be looked up in [`CLAIMS.md`](CLAIMS.md).

## How SBG works

```mermaid
flowchart LR
    A["Program pair: base and variant"] --> B["Execute both on the declared inputs, tracing with sys.settrace"]
    B --> C1["Call component: call graph, call-order bigrams, exceptions"]
    B --> C2["Temporal component: ordering patterns of calls"]
    B --> C3["State component: abstract value-state transitions"]
    C1 --> D["Fixed hand-weighted combination"]
    C2 --> D
    C3 --> D
    D --> E["Distance score; zero means no observed trace difference"]
```

## Evaluation design

```mermaid
flowchart LR
    P["Base programs, same-author synthetic"] --> T["Transformations: behaviour-preserving and behaviour-changing"]
    T --> M["Composed matched sets: one CHANGED and one EQUIVALENT variant of the same program"]
    O["Dynamic oracle: output comparison on the declared inputs"] -->|"labels"| M
    M --> F["Frozen test: models, weights and thresholds fixed before scoring"]
    B1["Baselines: edit size, execution statistics, static distances, tuned forest"] --> F
    S["SBG V5 distance score"] --> F
    F --> H["Pre-declared tests with Holm correction"]
    F --> Z["AUROC with program-cluster bootstrap interval"]
```

Labels are equivalence on the declared protocol inputs, not semantic equivalence. All positive results below are on
same-author synthetic benchmarks. A single frozen run on a withheld same-author set is called a "single-frozen-run" in this
repository; its ordering is attested only by file-internal timestamps ([`docs/INDEX.md`](docs/INDEX.md), terminology note).

## Headline results

AUROC with 95 % program-cluster bootstrap interval. Source artifacts and scripts are named in the ledger entry of each ID.

| Result | Dataset | Labels | AUROC [95 % CI] | Ledger | Status |
|---|---|---|---|---|---|
| SBG V5 above chance (H1, Holm-adjusted p 0.003) | V10 (638 pairs, 19 programs) | equivalence on declared inputs | 0.897 [0.863, 0.922] | A1, A1h | FROZEN |
| SBG V5, validation split | V9c-val (432 pairs, 11 programs) | equivalence on declared inputs | 0.751 [0.706, 0.794] | A2 | FROZEN |
| Forward edit size alone | V10 | same | 0.616 [0.606, 0.628] | A7 | FROZEN |
| Execution statistics from the same traces (frozen model) | V10 | same | 0.791 [0.718, 0.851] | A9 | FROZEN |
| Pre-declared H2: edit size plus SBG V5, minus edit size alone | V10 | same | +0.254 [0.218, 0.285] | A3 | FROZEN |
| Pre-declared H3: SBG V5 minus forward edit size | V10 | same | +0.281 [0.244, 0.308] | A4 | FROZEN |

### Sensitivity of each headline

The headline is not stable under the checks below. Rows other than the first are exploratory (run after the frozen result was
seen); where a result admits two readings, the less favourable one is shown.

| Check | V10 | V9c-val | Ledger (V10; V9c-val) |
|---|---|---|---|
| SBG V5 headline | 0.897 [0.863, 0.922] | 0.751 [0.706, 0.794] | A1; A2 |
| Ties counted pessimistically / optimistically | 0.879 to 0.915 | 0.706 to 0.797 | P24a, P24b; P24h, P24i |
| Pairs with an exact-zero score excluded | 0.811 [0.722, 0.879] | 0.597 [0.533, 0.667] | P24f; P24j |
| Binary indicator "score above zero" | 0.790 [0.758, 0.813] | 0.718 [0.686, 0.743] | P216a; P216b |
| Tuned random forest on execution statistics plus edit size | 0.947 [0.921, 0.968] | 0.843 [0.793, 0.889] | R1; P21a |

Matched sets (V10, one CHANGED and one EQUIVALENT member each): forward edit size orders the pair correctly in 0.9545
[0.934, 0.972] of sets against 0.931 [0.897, 0.957] for SBG V5 (ledger M1, M2); the difference 0.024 [-0.011, 0.062] includes zero, so SBG V5 does not
beat edit size on matched sets, and the CHANGED variant has the larger edit in 91.5% of the sets (P25c). Of the CHANGED pairs
in V10, 5.6% have an exact-zero SBG V5 score, against 63.6% of the EQUIVALENT pairs (Z2, Z3).

![AUROC with 95% intervals for SBG V5 and baselines on V10 and V9c-val](docs/figures/readme_fig1_baselines.svg)

![Headline AUROC against tie handling, exact-zero exclusion, binary indicator and tuned random forest](docs/figures/readme_fig2_sensitivity.svg)

![Per-program AUROC of SBG V5 on V10](docs/figures/readme_fig3_per_program.svg)

Figures are written by `experiments/readiness/make_figures_readme.py` from `artifacts/readiness/P2_1_baselines.json`,
`P2_4_METRIC_ROBUSTNESS.json`, `P2_16_binary_indicator.json` and the V10 pair files; no plotted value is typed by hand.

## Negative and null results

Original negative results stay in the main tables.

| Result | Dataset | Value | Ledger | Status |
|---|---|---|---|---|
| H4: adding SBG V5 to edit size plus execution statistics | V10 | +0.006 [-0.069, 0.068], raw p 0.809, Holm p 1.000; minimum detectable effect about 0.100 | A8, A8p, A8h, P29a | NEGATIVE |
| H4 on the validation split | V9c-val | +0.021 [-0.005, 0.048] | A8b | NEGATIVE |
| V8: reversed edit size against SBG V5 | V8 test (956 pairs, 22 programs) | 0.876 [0.859, 0.892] against 0.694 [0.659, 0.727] | A6, A6b | NEGATIVE |
| H5: V6 minus V5 | V10 | +0.0029 [0.0003, 0.0060], not rejected after correction | A11 | NEGATIVE |
| QuixBugs, canonical inputs (primary) | QuixBugs canonical (152 pairs, 40 programs) | 0.388 [0.285, 0.503]; the interval includes 0.5 | Q1 | NEGATIVE |
| QuixBugs, declared inputs (reported alongside the primary) | QuixBugs declared (99 evaluated of 152) | 0.702 [0.584, 0.817] | P3e2 | EXPLORATORY |
| BugsInPy | BugsInPy (147 pairs, 39 bugs) | 0.410 [0.326, 0.494] | BP1 | NEGATIVE |
| Hard negatives, SBG V5 accuracy at the pre-fixed threshold | hard negatives, 12 pairs, canonical inputs | 0.417; output-reading reference 1.000 (a ceiling that reads outputs, not an SBG result) | N1a, N1b | NEGATIVE |
| Regression corpus, detection rate | regression corpus, 15 pairs | 0.467 [0.248, 0.699]; output-reading reference 0.867 | N2 | NEGATIVE |
| Silent bugs, detection rate | silent-bug subset, 9 pairs | 0.333 [0.121, 0.646] | N3 | NEGATIVE |
| Published protocol, pooled AUROC | published test, 643 evaluated pairs | 0.546 (no interval stored); the protocol traced a self-test driver for 47 of 64 base programs | N5, N4 | NEGATIVE |
| output_free_v6 protocol, pooled AUROC | output_free_v6 test, 378 evaluated pairs | 0.502 (chance) | N6 | NEGATIVE |
| Value-only mutations (SC-6): share of CHANGED pairs scoring exactly zero | V10 SC-6 CHANGED pairs (n=23) | 73.9% | A12 | FROZEN |
| Matched sets: edit size minus SBG V5 | V10 | +0.024 [-0.011, 0.062] | M3 | EXPLORATORY |
| Tuned random forest, SBG V5 minus forest (exploratory) | V10 | -0.050 [-0.084, -0.017]; the earlier hand-typed forest value did not reproduce (R1x) | R2, R1x | EXPLORATORY |

Reporting rule for QuixBugs: the canonical-input result is primary and the declared-input result is reported alongside it,
never instead of it. The H4 null does not show equivalence: the interval leaves roughly 0.05 to 0.07 AUROC open and the test
cannot separate a small gain from none. Equivalence labels hold only on the declared inputs: 41.8% of V10 CHANGED
pairs would lose their label with one input only (P28.flip.1).

## Evidence map

Each node is a ledger claim; the group is the ledger status. The independent-software set is NOT RUN.

```mermaid
flowchart TB
    subgraph g0["FROZEN: pre-declared, frozen before scoring"]
        direction LR
        n_A1["V10 headline, H1 (A1)"]
        n_A2["V9c-val headline (A2)"]
        n_A3["H2, edit size plus SBG V5 (A3)"]
        n_A4["H3, SBG V5 against edit size (A4)"]
        n_A7["forward edit size, V10 (A7)"]
        n_A9["execution statistics, frozen model (A9)"]
        n_A12["value-only mutations score zero (A12)"]
        n_A15a["state component alone (A15a)"]
    end
    subgraph g1["NEGATIVE: original null or below-chance result, kept in main tables"]
        direction LR
        n_A8["H4 null, V10 (A8)"]
        n_A8b["H4 null, V9c-val (A8b)"]
        n_A6["V8 edit-size confound (A6)"]
        n_A11["H5 not rejected (A11)"]
        n_M1["matched sets, edit size ahead (M1)"]
        n_Q1["QuixBugs original (Q1)"]
        n_BP1["BugsInPy original (BP1)"]
        n_N1a["hard negatives (N1a)"]
        n_N2["regression corpus (N2)"]
        n_N3["silent bugs (N3)"]
        n_N5["published-protocol pooled AUROC (N5)"]
        n_N6["output_free_v6 pooled AUROC (N6)"]
    end
    subgraph g2["EXPLORATORY: run after the frozen result was seen"]
        direction LR
        n_R1["tuned random forest (R1)"]
        n_P24a["tie handling (P24a)"]
        n_P24f["exact zeros excluded (P24f)"]
        n_P216a["binary score above zero (P216a)"]
        n_P28_flip_1["label fragility under one input (P28.flip.1)"]
        n_P26_M0["fixed against learned weights (P26.M0)"]
        n_P22a["output-differential score (P22a)"]
        n_AL3a["aliasing-fix consistency check (AL3a)"]
    end
    subgraph g3["FROZEN-CODE-LIMITATION: disclosed non-reproduction"]
        direction LR
        n_AL2["published-protocol artifact gap (AL2)"]
    end
    subgraph g9["NOT RUN"]
        direction LR
        n_indep["Independent-software evaluation: prepared and pre-registered, not scored. No result exists."]
    end
    g0 ~~~ g1 ~~~ g2 ~~~ g3 ~~~ g9
    classDef frozen fill:#dbe9f6,stroke:#1f5fa8,color:#111;
    classDef neg fill:#f8dcd8,stroke:#c0392b,color:#111;
    classDef expl fill:#fdf0d0,stroke:#b7791f,color:#111;
    classDef lim fill:#e8e8e8,stroke:#6b6b6b,color:#111;
    classDef notrun fill:#ffffff,stroke:#222222,stroke-dasharray:4 3,color:#111;
    class n_A1,n_A2,n_A3,n_A4,n_A7,n_A9,n_A12,n_A15a frozen;
    class n_A8,n_A8b,n_A6,n_A11,n_M1,n_Q1,n_BP1,n_N1a,n_N2,n_N3,n_N5,n_N6 neg;
    class n_R1,n_P24a,n_P24f,n_P216a,n_P28_flip_1,n_P26_M0,n_P22a,n_AL3a expl;
    class n_AL2 lim;
    class n_indep notrun;
```

## Label validity and the independent set

Labels are equivalence on a declared set of inputs, produced by an oracle that runs one entry function per program. An AI-assisted blind audit (not an independent human audit) of 60 pairs from the independent set reported 10 disagreements with the oracle labels, 7 of them in one stratum, so that set is **not scored** and any future scoring needs rebuilt labels and a disclosed plan amendment first. See [`reports/readiness/P4_LABEL_AUDIT_REPORT.md`](reports/readiness/P4_LABEL_AUDIT_REPORT.md) (ledger entry LV1), [`docs/current/EVALUATION_PLAN_INDEPENDENT_STATUS.md`](docs/current/EVALUATION_PLAN_INDEPENDENT_STATUS.md) and [`reports/readiness/V10_LABEL_COVERAGE.md`](reports/readiness/V10_LABEL_COVERAGE.md).

## What this does not show

From the MAY NOT list of [`reports/readiness/CLAIM_DECISION.md`](reports/readiness/CLAIM_DECISION.md) (pending sign-off):

- No claim of priority or uniqueness is made.
- It does not show added value of SBG over execution statistics: H4 is null and a tuned random forest is higher.
- A null result here is not evidence that an effect is absent.
- It does not show that SBG finds bugs in real software; the two real-bug corpora have point estimates below 0.5.
- It does not show performance on independent software: the independent set is prepared and has not been scored.
- It does not show that V6 differs from V5 after correction.
- It does not show effects on developers or on review effort in practice; effort fractions are offline orderings of synthetic pairs.
- It covers Python only; there is no result for any other language.
- It makes no ranking claim against output-reading oracles; on V10 they are circular with the labels.
- No result is described as final acceptance of the method, and the package carries no claim of readiness beyond its preparation status above.

## Withdrawn claims

An earlier README comparison of SBG V5 with a structural AST baseline on the V6 test split is withdrawn: the AST baseline falls
below chance by construction of that benchmark and edit size alone dominates it (`docs/CLAIMS_REGISTRY.yaml`, claim C021).

## How to reproduce

Podman only. Work on a scratch copy: `reproduce-*` targets overwrite artifacts in place. Full instructions, resource
requirements and expected outcomes: [`REPRODUCE.md`](REPRODUCE.md).

```
SNAP=$(mktemp -d); git archive HEAD | tar -x -C "$SNAP"
make container-build-local                      # arm64 image sbg-repro:local; s390x: make container-build
podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:local make verify-artifacts PYTHON=python
podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:local make check PYTHON=python
podman run --rm --user 0 -v "$SNAP":/work:Z sbg-repro:local make reproduce-fast PYTHON=python
python3 scripts/check_claims.py                 # ledger gate: sources hash-checked, numbers traced, no forbidden claim
python3 experiments/final/consistency_check.py  # consistency gate
python3 experiments/readiness/build_readme.py   # regenerate this README from the ledger
```

Runtimes: CPython 3.13 only (`sys.settrace` is required); set `PYTHONHASHSEED=0`; the system Python 3.9.6 of macOS is not used
for results. Recorded interpreters: `3.13.15` (September artifacts per `requirements-lock.txt`), `3.13.5` (V8 and V10 freeze records;
the V10 and V9c-val scores re-extract identically on it) and `3.13.18` (container default).

Known deviations, stated in [`REPRODUCE.md`](REPRODUCE.md) and [`reports/readiness/PUBLISHED_PROTOCOL_GAP.md`](reports/readiness/PUBLISHED_PROTOCOL_GAP.md):
- The published-protocol pair file does not reproduce bit for bit on any tested interpreter, seed or host (cause only partly
  found); it is accepted within a tolerance chosen after the data were seen (ledger AL1, AL1b, AL2).
- The output_free_v6 pair file is reproduced exactly only by pre-fix code (input-aliasing fix); V10 and V9c-val are unchanged by it (AL3a, AL3b).
- Interpreter patch versions change some scores; x86_64 was not tested; a full `make reproduce-all` has not completed inside a container.

## Repository map

```mermaid
flowchart LR
    ROOT["repository root"]
    subgraph code["Code"]
        sbg["sbg/ (library and tracer, FROZEN)"]
        base["baselines/"]
    end
    subgraph data["Data"]
        bench["benchmark/ (datasets, generators)"]
        indep["benchmark/independent/ (FROZEN, not scored)"]
        ext["external/ (third-party, labelled)"]
    end
    subgraph run["Experiments and checks"]
        expf["experiments/final/ (FROZEN evaluators)"]
        expr["experiments/readiness/ (analyses, builders)"]
        scr["scripts/ (claims gate)"]
        tst["tests/"]
    end
    subgraph evid["Evidence"]
        artf["artifacts/final/ (FROZEN)"]
        artr["artifacts/readiness/ (exploratory)"]
        artp["artifacts/paper_evidence/"]
        led["claims.yaml and CLAIMS.md (ledger)"]
    end
    subgraph docs["Documentation"]
        dcur["docs/ (INDEX, REPO_MAP, current/)"]
        rrep["reports/readiness/"]
        arch["archive/ (superseded)"]
    end
    ROOT --> code
    ROOT --> data
    ROOT --> run
    ROOT --> evid
    ROOT --> docs
    classDef frozen fill:#dbe9f6,stroke:#1f5fa8,color:#111;
    class sbg,indep,expf,artf frozen;
```

Directory by directory, with frozen status and how to reproduce each: [`docs/REPO_MAP.md`](docs/REPO_MAP.md). Superseded and
workspace material is in [`archive/`](archive/INDEX.md).

## Licence and data notes

Repository code is MIT ([`LICENSE`](LICENSE)). Third-party material under `external/` and `benchmark/independent/` keeps its own
licence: see [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md), [`NOTICE.md`](NOTICE.md) and
[`reports/readiness/LICENSES_PROVENANCE.md`](reports/readiness/LICENSES_PROVENANCE.md).

**OPEN LICENCE RISK.** Six GPL-3.0 ansible units sit inside `external/bugsinpy/units/` in an otherwise MIT tree. They are
test data, are not imported by SBG code and are kept as a labelled third-party aggregate, because frozen hash records and
tests reference their paths ([`reports/readiness/LICENSING_DECISIONS.md`](reports/readiness/LICENSING_DECISIONS.md), R1). Some
corpora have unknown provenance (`THIRD_PARTY_NOTICES.md`, section 4) and are treated as repository-authored pending author confirmation.

## How to cite

See [`CITATION.cff`](CITATION.cff). There is no DOI yet.
