#!/usr/bin/env python3
"""Writes README.md from the template in this file. Every number is read from claims.yaml (the ledger) by claim ID.

Same approach as build_claim_decision.py. Placeholder forms (ID = ledger claim id):
  {ID}       value, 3 decimals (integers as integers)      {ID.f4}  value, 4 decimals
  {ID.ci}    [lo, hi] 3 decimals ({ID.ci4}, {ID.pm4}: 4 decimals)                          {ID.pm}  value with explicit sign
  {ID.neg}   negated value                                 {ID.pct} value as a percentage, 1 decimal
  {ID.d}     the ledger `dataset` string                   {ID.st}  the ledger `status`
  {ID.sN}    supporting[N].value, 3 decimals (integers as integers)
The evidence-map diagram is grouped by the ledger status of each listed claim (read, not typed).
After writing, the script runs scripts/check_claims.py's checks on README.md and reports unfilled placeholders.

Usage: python3 experiments/readiness/build_readme.py
"""
from __future__ import annotations

import json
import pathlib
import re

R = pathlib.Path(__file__).resolve().parents[2]
C = {c["id"]: c for c in json.load(open(R / "claims.yaml"))["claims"]}


def val(i, mode):
    c = C[i]
    v = c["value"]
    if mode == "d":
        return c["dataset"]
    if mode == "st":
        return c["status"]
    if mode and mode[0] == "s" and mode[1:].isdigit():
        v = c["supporting"][int(mode[1:])]["value"]
        return str(int(v)) if float(v).is_integer() and abs(v) >= 2 else "%.3f" % v
    if mode == "ci":
        return "[%.3f, %.3f]" % tuple(c["ci"])
    if mode == "ci4":
        return "[%.4f, %.4f]" % tuple(c["ci"])
    if mode == "pm4":
        return "%+.4f" % v
    if mode == "neg":
        return "%.3f" % -v
    if mode == "pm":
        return "%+.3f" % v
    if mode == "pct":
        return "%.1f%%" % (100 * v)
    if mode == "f4":
        return "%.4f" % v
    return str(int(v)) if float(v).is_integer() and abs(v) >= 2 else "%.3f" % v


def fill(t):
    def sub(m):
        if m.group(1) not in C:
            raise KeyError("unknown claim id in template: " + m.group(1))
        return val(m.group(1), m.group(2))
    # a claim id may itself contain dots (e.g. P28.flip.1); the lazy match then peels off a trailing mode suffix
    return re.sub(r"\{([A-Za-z0-9_.]+?)(?:\.(ci4|ci|neg|pm4|pm|pct|f4|d|st|s\d))?\}", sub, t)


# ----------------------------------------------------------------------------------------------------------------
# Evidence map: (claim id, short label without numbers). Group = ledger status of the claim.
EVIDENCE = [
    ("A1", "V10 headline, H1"), ("A2", "V9c-val headline"), ("A3", "H2, edit size plus SBG V5"),
    ("A4", "H3, SBG V5 against edit size"), ("A7", "forward edit size, V10"), ("A9", "execution statistics, frozen model"),
    ("A12", "value-only mutations score zero"), ("A15a", "state component alone"),
    ("A8", "H4 null, V10"), ("A8b", "H4 null, V9c-val"), ("A6", "V8 edit-size confound"), ("A11", "H5 not rejected"),
    ("M1", "matched sets, edit size ahead"), ("Q1", "QuixBugs original"), ("BP1", "BugsInPy original"),
    ("N1a", "hard negatives"), ("N2", "regression corpus"), ("N3", "silent bugs"), ("N5", "published-protocol pooled AUROC"),
    ("N6", "output_free_v6 pooled AUROC"),
    ("R1", "tuned random forest"), ("P24a", "tie handling"), ("P24f", "exact zeros excluded"), ("P216a", "binary score above zero"),
    ("P28.flip.1", "label fragility under one input"), ("P26.M0", "fixed against learned weights"), ("P22a", "output-differential score"),
    ("AL3a", "aliasing-fix consistency check"),
    ("AL2", "published-protocol artifact gap"),
]
ORDER = ["FROZEN", "NEGATIVE", "EXPLORATORY", "FROZEN-CODE-LIMITATION"]
TITLES = {"FROZEN": "FROZEN: pre-declared, frozen before scoring", "NEGATIVE": "NEGATIVE: original null or below-chance result, kept in main tables",
          "EXPLORATORY": "EXPLORATORY: run after the frozen result was seen",
          "FROZEN-CODE-LIMITATION": "FROZEN-CODE-LIMITATION: disclosed non-reproduction"}


def evidence_map():
    out = ["flowchart TB"]
    nid = lambda i: "n_" + re.sub(r"\W", "_", i)
    for k, st in enumerate(ORDER):
        members = [(i, lab) for i, lab in EVIDENCE if C[i]["status"] == st]
        if not members:
            continue
        out.append('    subgraph g%d["%s"]' % (k, TITLES[st]))
        out.append("        direction LR")
        for i, lab in members:
            out.append('        %s["%s (%s)"]' % (nid(i), lab, i))
        out.append("    end")
    out.append('    subgraph g9["NOT RUN"]')
    out.append("        direction LR")
    out.append('        n_indep["Independent-software evaluation: prepared and pre-registered, not scored. No result exists."]')
    out.append("    end")
    out.append("    g0 ~~~ g1 ~~~ g2 ~~~ g3 ~~~ g9")
    out.append("    classDef frozen fill:#dbe9f6,stroke:#1f5fa8,color:#111;")
    out.append("    classDef neg fill:#f8dcd8,stroke:#c0392b,color:#111;")
    out.append("    classDef expl fill:#fdf0d0,stroke:#b7791f,color:#111;")
    out.append("    classDef lim fill:#e8e8e8,stroke:#6b6b6b,color:#111;")
    out.append("    classDef notrun fill:#ffffff,stroke:#222222,stroke-dasharray:4 3,color:#111;")
    cls = {"FROZEN": "frozen", "NEGATIVE": "neg", "EXPLORATORY": "expl", "FROZEN-CODE-LIMITATION": "lim"}
    for st in ORDER:
        ids = [nid(i) for i, _ in EVIDENCE if C[i]["status"] == st]
        if ids:
            out.append("    class %s %s;" % (",".join(ids), cls[st]))
    out.append("    class n_indep notrun;")
    return "\n".join(out)


PIPELINE = '''flowchart LR
    A["Program pair: base and variant"] --> B["Execute both on the declared inputs, tracing with sys.settrace"]
    B --> C1["Call component: call graph, call-order bigrams, exceptions"]
    B --> C2["Temporal component: ordering patterns of calls"]
    B --> C3["State component: abstract value-state transitions"]
    C1 --> D["Fixed hand-weighted combination"]
    C2 --> D
    C3 --> D
    D --> E["Distance score; zero means no observed trace difference"]'''

DESIGN = '''flowchart LR
    P["Base programs, same-author synthetic"] --> T["Transformations: behaviour-preserving and behaviour-changing"]
    T --> M["Composed matched sets: one CHANGED and one EQUIVALENT variant of the same program"]
    O["Dynamic oracle: output comparison on the declared inputs"] -->|"labels"| M
    M --> F["Frozen test: models, weights and thresholds fixed before scoring"]
    B1["Baselines: edit size, execution statistics, static distances, tuned forest"] --> F
    S["SBG V5 distance score"] --> F
    F --> H["Pre-declared tests with Holm correction"]
    F --> Z["AUROC with program-cluster bootstrap interval"]'''

REPOMAP = '''flowchart LR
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
    class sbg,indep,expf,artf frozen;'''

TEMPLATE = r"""# Software Behavior Genome (SBG)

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
@@PIPELINE@@
```

## Evaluation design

```mermaid
@@DESIGN@@
```

Labels are equivalence on the declared protocol inputs, not semantic equivalence. All positive results below are on
same-author synthetic benchmarks. A single frozen run on a withheld same-author set is called a "single-frozen-run" in this
repository; its ordering is attested only by file-internal timestamps ([`docs/INDEX.md`](docs/INDEX.md), terminology note).

## Headline results

AUROC with 95 % program-cluster bootstrap interval. Source artifacts and scripts are named in the ledger entry of each ID.

| Result | Dataset | Labels | AUROC [95 % CI] | Ledger | Status |
|---|---|---|---|---|---|
| SBG V5 above chance (H1, Holm-adjusted p {A1h}) | {A1.d} | equivalence on declared inputs | {A1} {A1.ci} | A1, A1h | {A1.st} |
| SBG V5, validation split | {A2.d} | equivalence on declared inputs | {A2} {A2.ci} | A2 | {A2.st} |
| Forward edit size alone | {A7.d} | same | {A7} {A7.ci} | A7 | {A7.st} |
| Execution statistics from the same traces (frozen model) | {A9.d} | same | {A9} {A9.ci} | A9 | {A9.st} |
| Pre-declared H2: edit size plus SBG V5, minus edit size alone | {A3.d} | same | {A3.pm} {A3.ci} | A3 | {A3.st} |
| Pre-declared H3: SBG V5 minus forward edit size | {A4.d} | same | {A4.pm} {A4.ci} | A4 | {A4.st} |

### Sensitivity of each headline

The headline is not stable under the checks below. Rows other than the first are exploratory (run after the frozen result was
seen); where a result admits two readings, the less favourable one is shown.

| Check | V10 | V9c-val | Ledger (V10; V9c-val) |
|---|---|---|---|
| SBG V5 headline | {A1} {A1.ci} | {A2} {A2.ci} | A1; A2 |
| Ties counted pessimistically / optimistically | {P24a} to {P24b} | {P24h} to {P24i} | P24a, P24b; P24h, P24i |
| Pairs with an exact-zero score excluded | {P24f} {P24f.ci} | {P24j} {P24j.ci} | P24f; P24j |
| Binary indicator "score above zero" | {P216a} {P216a.ci} | {P216b} {P216b.ci} | P216a; P216b |
| Tuned random forest on execution statistics plus edit size | {R1} {R1.ci} | {P21a} {P21a.ci} | R1; P21a |

Matched sets (V10, one CHANGED and one EQUIVALENT member each): forward edit size orders the pair correctly in {M1.f4}
{M1.ci} of sets against {M2} {M2.ci} for SBG V5 (ledger M1, M2); the difference {M3} {M3.ci} includes zero, so SBG V5 does not
beat edit size on matched sets, and the CHANGED variant has the larger edit in {P25c.pct} of the sets (P25c). Of the CHANGED pairs
in V10, {Z3.pct} have an exact-zero SBG V5 score, against {Z2.pct} of the EQUIVALENT pairs (Z2, Z3).

![AUROC with 95% intervals for SBG V5 and baselines on V10 and V9c-val](docs/figures/readme_fig1_baselines.svg)

![Headline AUROC against tie handling, exact-zero exclusion, binary indicator and tuned random forest](docs/figures/readme_fig2_sensitivity.svg)

![Per-program AUROC of SBG V5 on V10](docs/figures/readme_fig3_per_program.svg)

Figures are written by `experiments/readiness/make_figures_readme.py` from `artifacts/readiness/P2_1_baselines.json`,
`P2_4_METRIC_ROBUSTNESS.json`, `P2_16_binary_indicator.json` and the V10 pair files; no plotted value is typed by hand.

## Negative and null results

Original negative results stay in the main tables.

| Result | Dataset | Value | Ledger | Status |
|---|---|---|---|---|
| H4: adding SBG V5 to edit size plus execution statistics | {A8.d} | {A8.pm} {A8.ci}, raw p {A8p}, Holm p {A8h}; minimum detectable effect about {P29a} | A8, A8p, A8h, P29a | {A8.st} |
| H4 on the validation split | {A8b.d} | {A8b.pm} {A8b.ci} | A8b | {A8b.st} |
| V8: reversed edit size against SBG V5 | {A6.d} | {A6} {A6.ci} against {A6b} {A6b.ci} | A6, A6b | {A6.st} |
| H5: V6 minus V5 | {A11.d} | {A11.pm4} {A11.ci4}, not rejected after correction | A11 | {A11.st} |
| QuixBugs, canonical inputs (primary) | {Q1.d} | {Q1} {Q1.ci}; the interval includes 0.5 | Q1 | {Q1.st} |
| QuixBugs, declared inputs (reported alongside the primary) | {P3e2.d} | {P3e2} {P3e2.ci} | P3e2 | {P3e2.st} |
| BugsInPy | {BP1.d} | {BP1} {BP1.ci} | BP1 | {BP1.st} |
| Hard negatives, SBG V5 accuracy at the pre-fixed threshold | {N1a.d} | {N1a}; output-reading reference {N1a.s0} (a ceiling that reads outputs, not an SBG result) | N1a, N1b | {N1a.st} |
| Regression corpus, detection rate | {N2.d} | {N2} {N2.ci}; output-reading reference {N2.s1} | N2 | {N2.st} |
| Silent bugs, detection rate | {N3.d} | {N3} {N3.ci} | N3 | {N3.st} |
| Published protocol, pooled AUROC | {N5.d} | {N5} (no interval stored); the protocol traced a self-test driver for {N4} of {N4.d} | N5, N4 | {N5.st} |
| output_free_v6 protocol, pooled AUROC | {N6.d} | {N6} (chance) | N6 | {N6.st} |
| Value-only mutations (SC-6): share of CHANGED pairs scoring exactly zero | {A12.d} | {A12.pct} | A12 | {A12.st} |
| Matched sets: edit size minus SBG V5 | {M3.d} | {M3.pm} {M3.ci} | M3 | {M3.st} |
| Tuned random forest, SBG V5 minus forest (exploratory) | {R2.d} | {R2.pm} {R2.ci}; the earlier hand-typed forest value did not reproduce (R1x) | R2, R1x | {R2.st} |

Reporting rule for QuixBugs: the canonical-input result is primary and the declared-input result is reported alongside it,
never instead of it. The H4 null does not show equivalence: the interval leaves roughly 0.05 to 0.07 AUROC open and the test
cannot separate a small gain from none. Equivalence labels hold only on the declared inputs: {P28.flip.1.pct} of V10 CHANGED
pairs would lose their label with one input only (P28.flip.1).

## Evidence map

Each node is a ledger claim; the group is the ledger status. The independent-software set is NOT RUN.

```mermaid
@@EVIDENCE@@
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
@@REPOMAP@@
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
"""


def main():
    t = TEMPLATE
    for k, v in (("PIPELINE", PIPELINE), ("DESIGN", DESIGN), ("EVIDENCE", evidence_map()), ("REPOMAP", REPOMAP)):
        t = t.replace("@@%s@@" % k, v)
    # fill placeholders only outside mermaid blocks (diagram text contains no ledger placeholders)
    out = fill(t)
    (R / "README.md").write_text(out)
    left = re.findall(r"\{[A-Za-z0-9_.]+\}", out)
    print("wrote README.md; unfilled placeholders:", left)


if __name__ == "__main__":
    main()
