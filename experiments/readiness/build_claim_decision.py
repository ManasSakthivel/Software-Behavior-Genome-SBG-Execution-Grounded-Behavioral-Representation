"""Writes reports/readiness/CLAIM_DECISION.md. Every number is read from claims.yaml (ledger) by claim ID.
Placeholders: {ID} -> value to 3 dp (counts as integers); {ID.ci} -> [lo, hi]; {ID.neg} -> -value."""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parents[2]
C = {c["id"]: c for c in json.load(open(R/"claims.yaml"))["claims"]}
def val(i, mode):
    c = C[i]; v = c["value"]
    if mode and mode.startswith("s"):
        sv = c["supporting"][int(mode[1:])]["value"]; return "%.5f" % sv
    if mode == "ci": return "[%.3f, %.3f]" % tuple(c["ci"])
    if mode == "neg": v = -v
    if mode == "pct": return "%.0f%%" % (100*v)
    return str(int(v)) if isinstance(v, int) or float(v).is_integer() and abs(v) > 1 else "%.3f" % v
def fill(t):
    return re.sub(r"\{([A-Za-z0-9_.]+?)(?:\.(ci|neg|pct|s\d))?\}", lambda m: val(m.group(1), m.group(2)) if m.group(1) in C else m.group(0), t)
# (sentence, ledger ids, status-of-evidence)
MAY = [
 ("On the same-author synthetic benchmark V10 (638 pairs, 19 programs) the fixed SBG V5 combiner reaches, on same-author synthetic pairs, a pooled AUROC of {A1} {A1.ci} (Holm-adjusted p {A1h}), the frozen primary result; on the validation split V9c-val it is {A2} {A2.ci}.", "A1, A1h, A2", "FROZEN"),
 ("On V10 matched sets (one CHANGED and one EQUIVALENT member each) the forward edit-size predictor orders the pair correctly in {M1} {M1.ci} of sets against {M2} {M2.ci} for SBG V5; the difference (edit minus SBG V5) is {M3} {M3.ci}, so SBG V5 does not beat edit size on matched sets, and in {P25c} of sets the CHANGED variant has the larger edit.", "M1, M2, M3, P25c", "NEGATIVE"),
 ("In the pre-declared test H4 the gain from adding SBG V5 to edit size plus execution statistics is {A8} {A8.ci} on V10 (raw p {A8p}, Holm p {A8h}); the test did not reject the null and has a minimum detectable effect of about {P29a} AUROC, so it cannot distinguish a small gain from none.", "A8, A8p, A8h, P29a", "NEGATIVE"),
 ("A tuned random forest on execution statistics plus edit size reaches {R1} {R1.ci} on V10, above SBG V5 by {R2.neg}; after a pooled Holm correction the V10 gap is borderline (adjusted p {P71b}) and significant under Benjamini-Hochberg ({P71c}); on V9c-val the forest scores {P21a} against SBG V5, a gap that survives Holm (adjusted p {P71d}).", "R1, R2, P71b, P71c, P21a, P21b, P71d", "EXPLORATORY"),
 ("The V10 headline is sensitive to exact-zero scores and moves by a few hundredths under tie handling: counting ties pessimistically gives {P24a}, optimistically {P24b}, and excluding every pair with an exact-zero score gives {P24f} {P24f.ci}; on V9c-val the same exclusion gives {P24j} {P24j.ci}.", "A1, P24a, P24b, P24f, P24j, Z1, Z2, Z3", "EXPLORATORY"),
 ("A binary indicator of whether the SBG V5 score is nonzero reaches {P216a} {P216a.ci} on V10 against {A1} for the score itself, and {P216b} on V9c-val against {A2}; a substantial part of the headline therefore reflects whether the trace changed at all.", "P216a, P216b, A1, A2", "EXPLORATORY"),
 ("The state-transition component alone scores {A15a} on V10, above the full combiner ({A1}); the leave-one-out and single-component ablations do not show a benefit from the temporal component.", "A15a, A1, P23.V10.single_state, P23.V10.loo_no_temporal, P71n", "EXPLORATORY"),
 ("Edit size is a strong shortcut on the V8 benchmark, where the reversed edit-size predictor reaches {A6} {A6.ci} against {A6b} for SBG V5; on V10 forward edit size alone reaches {A7}, a weaker but non-chance value.", "A6, A6b, A7", "NEGATIVE / FROZEN"),
 ("On two real-bug corpora the SBG V5 AUROC point estimates were below 0.5 under the original protocol: QuixBugs {Q1} {Q1.ci} (the interval includes 0.5) and BugsInPy {BP1} {BP1.ci} (the interval lies below 0.5); neither result is evidence of detection.", "Q1, BP1", "NEGATIVE"),
 ("On the older small corpora the output-reading reference outperformed SBG V5: hard-negative accuracy is {N1a} for SBG V5 against {N1a.s0} for the reference (12 pairs), the regression detection rate is {N2} against {N2.s1} (15 pairs), and the silent-bug detection rate for SBG V5 is {N3} (9 pairs; the reference detects all 9). The reference reads program outputs and is a ceiling, not an SBG result.", "N1a, N2, N3", "NEGATIVE"),
 ("On V9c-val, {P3b1} of the 216 CHANGED pairs show no output difference on any of the 11 protocol inputs (labels there come from the transformation family); dropping them gives {P3b2} {P3b2.ci} instead of the pooled {A2}, and the pooled value is the reading adopted.", "P3b1, P3b2, A2", "EXPLORATORY"),
 ("A trace-hash inequality baseline (event-sequence hash of base differs from variant) reaches {P3a1} {P3a1.ci} on V10 and {P3a2} on V9c-val, below SBG V5 and below the binary nonzero-score indicator.", "P3a1, P3a2, P216a", "EXPLORATORY"),
 ("In a simulation under the null with this score structure, the nominal 95 percent program-cluster bootstrap interval excludes 0.5 in {P3d1} of runs with 19 clusters and {P3d2} with 11 clusters (nominal 0.05), so reported intervals and p-values are somewhat anticonservative.", "P3d1, P3d2", "EXPLORATORY"),
 ("QuixBugs is reported under one rule: the canonical-input AUROC {P3e1} {P3e1.ci} is primary and the declared-input AUROC {P3e2} {P3e2.ci} (99 of 152 pairs evaluated) is always shown beside it.", "P3e1, P3e2", "NEGATIVE / EXPLORATORY"),
 ("Equivalence labels in V10 hold only on the 11 declared protocol inputs: {P28.flip.1.pct} of CHANGED pairs would lose their label if only one input were used, and {P28.single} CHANGED pairs are exposed by exactly one input.", "P28.flip.1, P28.single", "EXPLORATORY"),
 ("The SBG V5 combiner weights are fixed by hand, not fitted; learned weights did not beat them out of fold ({P26.M0} fixed against {P26.M1} learned, leave-one-program-out on the v6 training split).", "P26.M0, P26.M1", "EXPLORATORY"),
 ("The temporal extractor's cost grows roughly with the square of both call count and function count (fitted exponents {P210a} and {P210b} on a synthetic grid), and the cost for one program depends on interpreter state (ds_hash_table: {P210c} traced functions cold, {P210e} warm).", "P210a, P210b, P210c, P210e", "EXPLORATORY"),
 ("An output-differential score computed from the same 11 inputs reaches {P22a} on V9c-val against {A2} for SBG V5 (difference {P22b} {P22b.ci}, not significant after global Holm correction, adjusted p {P71e}); on V10 the same score is circular because V10 labels are defined by the same oracle.", "P22a, P22c", "EXPLORATORY / QUALITATIVE"),
 ("Re-running the extraction with the October 2026 input-aliasing fix reverted changes no V10 or V9c-val score on the evaluated pairs (maximum per-pair difference {AL3a} and {AL3b}); the V10 and V9c files were already produced after the fix, so this is a consistency check.", "AL3a, AL3b", "EXPLORATORY"),
 ("The output_free_v6 pair file predates that fix and is reproduced exactly only by the pre-fix code; the published-protocol pair file is not reproduced bit for bit on any tested interpreter, hash seed or host (cause only partly found); its re-runs differ from the frozen file in pooled AUROC by at most {AL2.s5} (largest per-pair score difference {AL2.s4}); the tolerance used to accept this ({AL2.s7} pooled AUROC) was chosen after the data were seen.", "AL1, AL1b, AL2", "FROZEN-CODE-LIMITATION"),
 ("No COBOL evaluation exists.", "A16", "QUALITATIVE"),
]
NOT = [
 "SBG is first, novel or unique (no claim of priority; use 'differs in X from Y' only after reading Y).",
 "SBG adds information beyond execution statistics (H4 null; random forest above SBG; null is not equivalence).",
 "A null result (H4, H5, the matched-set difference, ledger claim M3) shows equivalence or absence of an effect.",
 "SBG detects real bugs (QuixBugs and BugsInPy are below chance; the bug-triggering-input analysis, if cited, is exploratory).",
 "SBG generalises to independent software (V10 and V9c are same-author synthetic; the independent set is prepared but not scored).",
 "V6 is better than V5 (H5 not rejected after correction).",
 "SBG improves developer productivity or review effort in practice (the effort fractions are offline orderings on synthetic pairs).",
 "Any result for COBOL or any language other than Python.",
 "The output-differential oracle is superior to SBG (it is circular on V10 and nominally above SBG on V9c-val only exploratorily).",
 "SBG 'recovers' anything, or any frozen result is 'validated'.",
 "The package is 'ready for submission'.",
 "Reported intervals are well calibrated (the simulation in the ledger shows they are anticonservative).",
]
CANDIDATES = ("No regime in which SBG robustly beats the stronger baselines was found. The closest cases are recorded as candidates only (not adopted; each needs human sign-off): "
 "(a) V9c-val, SBG V5 minus the leave-one-program-out execution-statistics model is {A10c} {A10c.ci}, whose interval excludes zero, but the tuned random forest on the same features is {P21b.neg} above SBG V5 on that split (so the advantage is over a weak baseline), and on V10 the same difference is {A10b} {A10b.ci} (interval includes zero); "
 "(b) review effort for 80% recall under SBG order against edit-size order on V10 is {A14c} {A14c.ci}, an advantage over edit size only, with forward edit size already reaching {A7}.")
def decorate(may):
    """b. link the anticonservative-bootstrap sentence to every sentence that quotes an interval or p-value; c. cross-reference the
    output-silent-pair note into the output-differential sentence."""
    sim = next(k for k, (t, _i, _s) in enumerate(may, 1) if t.startswith("In a simulation under the null"))
    silent = next(k for k, (t, _i, _s) in enumerate(may, 1) if t.startswith("On V9c-val, {P3b1}"))
    res = []
    for k, (t, ids, st) in enumerate(may, 1):
        if k != sim and ("{" in t and (".ci}" in t or "p {" in t or "Holm" in t or "adjusted p" in t or "raw p" in t)):
            t += f" Intervals and p-values here carry the caveat of CS-M{sim} (the cluster bootstrap is anticonservative)."
        if t.startswith("An output-differential score"):
            t += f" This V9c-val comparison is affected by the output-silent CHANGED pairs described in CS-M{silent}, because the labels there come from the transformation family."
        res.append((t, ids, st))
    return res


def main():
    out = ["# CLAIM DECISION (Phase 3)", "", "**PENDING HUMAN SIGN-OFF.** Draft produced unattended under decision D4. Do not start Phase 4 scoring or write the manuscript's claims from this file until a human has approved it.", "",
           "Generated by `experiments/readiness/build_claim_decision.py` from `claims.yaml`; every number below is read from the ledger by claim ID.", "",
           "## 1. Contribution paragraph (default framing)", "",
           fill("This work is an empirical evaluation study and reproducibility record of the Software Behavior Genome (SBG) score. It reports a pre-declared evaluation of a fixed, hand-weighted runtime-behaviour score on same-author synthetic benchmarks (V10 AUROC {A1}; V9c-val {A2}), and then documents what limits those numbers: a strong edit-size shortcut on one benchmark (V8), a dependence of the headline on exact-zero scores and ties, labels that are equivalence on declared inputs only, a tuned random-forest baseline that is higher, a component ablation in which one component is higher than the combiner, and point estimates below 0.5 on two real-bug corpora (QuixBugs {Q1}, BugsInPy {BP1}; the QuixBugs interval includes 0.5). The pre-declared test of added value over execution statistics is null and under-powered for small effects (minimum detectable effect about {P29a}). The contribution offered is the measured sensitivity of the headline to benchmark, label and metric choices, the failure analyses, the negative results kept in the main tables, and a reproducibility record that discloses where artifacts do not reproduce exactly. An independent-software evaluation is in preparation (Phase 4 of the readiness plan); it has not been scored and no result from it exists."), "",
           "## 2. Sentences the manuscript MAY say (each tied to ledger IDs)", "",
           "| # | Sentence | Ledger IDs | Evidence status |", "|---|---|---|---|"]
    for k, (t, ids, st) in enumerate(decorate(MAY), 1):
        out.append(f"| CS-M{k} | {fill(t)} | {ids} | {st} |")
    out += ["", "## 3. Sentences the manuscript MAY NOT say", ""]
    out += [f"- CS-N{k}. {t}" for k, t in enumerate(NOT, 1)]
    out += ["", "## 4. Candidate regimes where SBG might win (recorded for the record only; NOT adopted; none of these sentences may be used)", "", fill(CANDIDATES), "",
            "## 4b. Limitations that must accompany any claim", "",
            "- Label validity: labels are equivalence on declared inputs only; an AI-assisted blind audit of 60 independent-set pairs (reports/readiness/P4_LABEL_AUDIT_REPORT.md; figures as provided, underlying result files not in the repository) found the oracle labels unreliable for that set, which is therefore not scored; V10 label coverage: reports/readiness/V10_LABEL_COVERAGE.md.",
            "- Cluster bootstrap is anticonservative (CS-M13): every interval and p-value is somewhat too narrow.",
            "- Zero and tie sensitivity: the headline falls to {P24f} without exact-zero pairs and a nonzero-score indicator reaches {P216a} (CS-M5, CS-M6).",
            "- Matched-set edit-size result: forward edit size is not beaten by SBG V5 on V10 matched sets ({M1} against {M2}; CS-M2).",
            "- Licence risks: GPL-3.0 units kept as a labelled aggregate and corpora of unknown provenance (reports/readiness/LICENSING_DECISIONS.md; not legal advice).", "",
            "## 5. Notes", "",
            "- Status words: FROZEN = pre-declared and frozen before scoring; NEGATIVE = original result below chance or null, kept in main tables; EXPLORATORY = analysis run after seeing data (labelled as such in the manuscript); QUALITATIVE/FROZEN-CODE-LIMITATION = no or non-numeric evidence.",
            "- Where a result admits two readings, the less favourable to SBG is used (decision D9). The V10 headline is therefore presented with its tie and zero sensitivity (M4) next to it.",
            "- All numbers in the MAY table trace to `claims.yaml`; reproduction status per ID (REGENERATED_IDENTICAL, REGENERATED_WITH_DEVIATION, AUDIT_REDERIVED, NOT_REGENERATED = no independent re-run recorded) is in the ledger and the reproduction deviations are in `PUBLISHED_PROTOCOL_GAP.md`.",
            "- A human must approve: the framing in section 1, each MAY sentence, the NOT list, and whether any section-4 candidate is adopted."]
    (R/"reports/readiness/CLAIM_DECISION.md").write_text(fill("\n".join(out))+"\n")
    left = re.findall(r"\{[A-Za-z0-9_.]+\}", "\n".join(out))
    print("unfilled placeholders:", left)
main()
