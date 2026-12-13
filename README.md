# Software Behavior Genome (SBG)

SBG is an execution-grounded behavioural representation. It builds a profile of a Python program from execution traces
(call-graph topology, call-order bigrams, exception structure, temporal patterns, abstract value-state transitions) and
scores the distance between two versions of a program. The representation does not read return values, printed output,
expected outputs or labels. The tracer is Python-only (CPython, `sys.settrace`).

This README describes the current state of the evidence. It makes no claim that the work is finished or accepted anywhere.

## Contribution framing

1. **Evaluation methodology.** A size-aware evaluation design: composed pairs, labels from a dynamic oracle on protocol
   inputs, frozen models and thresholds, pre-declared hypotheses with Holm correction, cluster bootstrap over programs.
   See `docs/current/EVALUATION_PLAN_V9.md` and `docs/current/EVALUATION_PROTOCOL.md`.
2. **Empirical findings.**
   - An edit-size confound existed in the V8 benchmark.
   - The composed, size-aware benchmark (V9c, V10) reduces that confound but does not remove it.
   - A strong-baseline null: adding SBG to edit size plus execution statistics gives no statistically established gain.
   - A characterised failure profile: real-bug corpora, and value-only mutations.
3. **SBG as the instrument.** SBG is the representation used to run these experiments. It is not presented as a
   solution to behavioural-change detection.

## Headline results

AUROC, 95 % cluster-bootstrap CI over programs. "Changed" vs "equivalent" labels are equivalence on protocol inputs only.
Sources are in `artifacts/paper_evidence/` and listed in `reports/readiness/PHASE0_3_readme.md`.

| Result | Dataset | Value | Source |
|---|---|---|---|
| SBG V5 above chance (H1, Holm p = 0.003) | V10: 638 pairs, 19 programs | 0.897 [0.863, 0.922] | `V10_INDEPENDENT_EVALUATION.json` |
| SBG V5, validation split | V9c-val: 432 pairs, 11 programs | 0.751 [0.706, 0.794] | `V9_VAL_EVALUATION.json` |
| Edit size alone, forward | V10 | 0.616 [0.606, 0.628] | `V10_INDEPENDENT_EVALUATION.json` |
| SBG V5 with edit size exactly matched (no CI in frozen output) | V10 | 0.875 (edit size 0.500) | `V10_INDEPENDENT_EVALUATION.json` |
| Adding SBG V5 to edit size (H2) | V10 | +0.254 [+0.218, +0.285] | `V10_INDEPENDENT_EVALUATION.json` |
| SBG V5 minus edit size (H3) | V10 | +0.281 [+0.244, +0.308] | `V10_INDEPENDENT_EVALUATION.json` |
| Execution statistics from the same traces (`M_X`/`M_EX`) | V10 | 0.791 [0.718, 0.851] (`M_EX`) | `V10_INDEPENDENT_EVALUATION.json` |

### Negative and null results

| Result | Dataset | Value | Source |
|---|---|---|---|
| H4 null: SBG added to edit size + execution statistics | V10 | +0.006 [-0.069, +0.068], Holm p = 1.0 | `V10_INDEPENDENT_EVALUATION.json` |
| H4 null | V9c-val | +0.021 [-0.005, +0.048], raw p = 0.117 | `V9_VAL_EVALUATION.json` |
| Edit-size confound: SBG V5 vs reversed edit size | V8 test: 956 pairs, 22 programs | 0.694 [0.659, 0.727] vs 0.876 [0.859, 0.892] | `V8_TEST_EVALUATION.json` |
| QuixBugs (real bugs) | 152 pairs, 40 programs | 0.388 [0.285, 0.503] (interval includes 0.5) | `DIAGNOSTIC_REPORT.md` |
| BugsInPy (real bugs) | 147 pairs, 39 bugs | 0.410 [0.326, 0.494] | `DIAGNOSTIC_REPORT.md` |
| SBG V6 minus V5 (H5) | V10 | +0.0029 [+0.0003, +0.0060], Holm p = 0.090, not rejected | `V10_INDEPENDENT_EVALUATION.json` |
| Hard negatives (12 pairs): correct at the pre-fixed threshold | canonical inputs | 0.417 (5 of 12); output-reading reference 1.000 | `HARD_NEGATIVE_V5_RESULTS.json` (claim N1a) |
| Regression corpus (15 bug/fix pairs): detection rate | SBG V5 at the pre-fixed threshold | 0.467 [0.248, 0.699]; output-reading reference 0.867 | `REGRESSION_V5_RESULTS.json` (claim N2) |
| Silent bugs (9 pairs): detection rate | SBG V5 | 0.333 [0.121, 0.646]; output-reading reference 9 of 9 | `REGRESSION_V5_RESULTS.json` (claim N3) |
| Published-protocol pooled AUROC | 643 evaluated test pairs | 0.546 (no interval stored with this recomputation) | `P2_12_repro_auroc.json` (claim N5) |
| output_free_v6 pooled AUROC | 378 evaluated test pairs | 0.502 (chance) | `P2_12_repro_auroc.json` (claim N6) |

The H4 null does not show equivalence: the intervals leave roughly 0.05 to 0.07 AUROC open. An exploratory, script-backed
random forest on execution statistics plus edit size (tuned on development programs only) reaches 0.947 [0.921, 0.968] on V10
(claim R1), above SBG V5: SBG V5 minus random forest is -0.050 [-0.084, -0.017] (claim R2). That gap is borderline after
multiplicity correction (claims P71b and P71c); the earlier hand-typed random-forest value did not reproduce (claim R1x).

## Limitations

- Labels are equivalence on protocol inputs, not semantic equivalence.
- V10 programs share author and generation procedure with the development programs.
- The benchmark is synthetic with 50 % prevalence by construction, so precision is not interpretable.
- The size-aware design reduces the edit-size confound; it does not eliminate it (the changed variant has the larger edit in 92 % of V10 matched sets).
- Value-only mutations (SC-6) are invisible to the output-free representation: SBG V5 scores exactly 0 on 73.9% of the 23 such changed pairs.
- Real-bug corpora: the fixed inputs rarely exercise the bug (26 of 41 BugsInPy real-bug pairs score exactly 0); after removing two measurement artefacts the AUROCs are about 0.45 to 0.51 with intervals that include 0.5.
- The tracer is Python-only. Nothing is claimed for other languages.
- Reported numbers depend on the CPython version; the committed artifacts were produced on CPython 3.13 (see `docs/current/REPRODUCTION.md`).
- Claims the evidence does not support are listed as forbidden in `artifacts/paper_evidence/CLAIM_TO_EVIDENCE_MATRIX.md` (section B).

## Withdrawn claims

- An earlier README reported that SBG V5 reached AUROC 0.601 against 0.105 for a structural AST baseline on the V6 test
  split (259 evaluable pairs, 7 programs), as strong evidence that execution beats structure. This is withdrawn. The AST
  baseline falls below 0.5 by construction of that benchmark, and edit size alone reaches 0.967 reversed on the same
  split, so the comparison does not show that execution evidence adds value over cheap shortcuts
  (`docs/CLAIMS_REGISTRY.yaml`, claim C021).

## Reproduce

```
make setup                 # .venv on CPython 3.13 from requirements-lock.txt
make test                  # test suite
make quickstart            # small smoke test
make verify-artifacts      # audits, manifest, tables, figures, consistency gate
make check                 # verify-artifacts plus integrity tests
make reproduce-fast        # hard negatives and regression corpus
make check-reproduction    # re-run those and compare with stored artifacts
make reproduce-real        # QuixBugs and BugsInPy
make gate                  # evidence-driven gate -> artifacts/final/STANFORD_GATE.json
```

Container targets, added separately: `make container-build`, `make container-test`, `make reproduce-all`.
`make help` lists everything; details and run times are in `docs/current/REPRODUCTION.md`.

## Layout

`sbg/` library and tracer; `benchmark/` generators and datasets; `experiments/final/` evaluation scripts;
`artifacts/final/` frozen run outputs; `artifacts/paper_evidence/` evidence files and the claim-to-evidence matrix;
`docs/current/` protocols and limitations; `tests/`. License: MIT.
