#!/usr/bin/env python3
"""Regenerate claims.yaml (JSON syntax) and CLAIMS.md from frozen artifacts.

Every value/CI is read from a source artifact by json_path (or a declared CSV cell);
nothing is typed by hand. A claim whose number cannot be located is emitted with
value null and status NOT_FOUND. Run from anywhere:  python3 experiments/readiness/build_claims.py
"""
import csv, hashlib, json, os
from decimal import Decimal, ROUND_HALF_UP

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PE = "artifacts/paper_evidence/"
V10 = PE + "V10_INDEPENDENT_EVALUATION.json"
V9 = PE + "V9_VAL_EVALUATION.json"
V8 = PE + "V8_TEST_EVALUATION.json"
INC = PE + "INCREMENTAL_CONTRIBUTION_ANALYSIS_main.json"
LOPO = PE + "INCREMENTAL_CONTRIBUTION_ANALYSIS_lopo.json"
POST = PE + "V10_POSTHOC_SUPPLEMENT.json"
PRAC = PE + "PRACTICAL_SIGNIFICANCE_ANALYSIS.json"
EXTR = PE + "EXTERNAL_RESCORE_V8.json"
DEXT = PE + "DIAGNOSTIC_EXTERNAL.json"
QREC = "reports/external_validation/quixbugs_full_recomputation_summary.json"
MATRIX = "reports/external_validation/SBG_UPDATED_EXTERNAL_RESULTS_MATRIX.csv"
GEN = "reports/external_validation/generate_updated_manifest_and_matrix.py"
AUDIT = INC  # S1_verification: 42 checks, 0 mismatches (also FINAL_SPRINT_REPORT.md)
CODE = "sbg/v5/temporal_genome_v5.py"
RB = "experiments/readiness/build_claims.py"

_cache = {}


def sha(rel):
    return hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()


def load(rel):
    if rel not in _cache:
        _cache[rel] = json.load(open(os.path.join(ROOT, rel)))
    return _cache[rel]


def resolve(obj, path):
    """Dotted path; keys may themselves contain dots (e.g. '0.8') -- try longest join first."""
    toks = path.split(".")

    def rec(o, i):
        if i == len(toks):
            return o
        for j in range(len(toks), i, -1):
            key = ".".join(toks[i:j])
            if isinstance(o, dict) and key in o:
                return rec(o[key], j)
            if isinstance(o, list) and key.isdigit() and int(key) < len(o):
                return rec(o[int(key)], j)
        raise KeyError(path)

    return rec(obj, 0)


def csv_cell(rel, bench, col):
    for r in csv.DictReader(open(os.path.join(ROOT, rel))):
        if r["benchmark"] == bench:
            return float(r[col])
    raise KeyError(bench)


def fmt4(x):
    """Round half up at 4 dp on the shortest repr (matches scripts/check_claims.py)."""
    return str(Decimal(repr(float(x))).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def s1_frozen():
    return {round(v["frozen"], 6) for v in load(AUDIT)["S1_verification"]["checks"].values()}


C = []


def add(id, text, source, status, dataset, metric, vpath=None, cipath=None, regen=None,
        repro="NOT_REPRODUCED", audit=None, note="", csv=None, value_override="__none__",
        ci_paths=None):
    """cipath: path to a [lo,hi] list; ci_paths: (lo_path, hi_path)."""
    C.append(dict(id=id, text=text, source=source, status=status, dataset=dataset, metric=metric,
                  vpath=vpath, cipath=cipath, ci_paths=ci_paths, regen=regen, repro=repro,
                  audit=audit, note=note, csv=csv, vo=value_override))


# ---------------------------------------------------------------- A1..A16
add("A1", "SBG V5 separates behaviour-changing from behaviour-preserving transformations above chance (H1)", V10, "FROZEN",
    "V10 (638 pairs, 19 programs)", "AUROC (cluster bootstrap 95% CI)", "predictors.sbg_v5.auroc",
    "predictors.sbg_v5.ci95_cluster_bootstrap", repro="AUDIT", note="Holm-adjusted p-value is claim A1h. Synthetic; same author/procedure as development; labels = equivalence on protocol inputs.")
add("A2", "SBG V5 above chance on the validation split", V9, "FROZEN", "V9c-val (432 pairs, 11 programs)",
    "AUROC", "v9c_matched.predictors.sbg_v5.auroc", "v9c_matched.predictors.sbg_v5.ci95_cluster_bootstrap", repro="AUDIT")
add("A3", "Adding SBG V5 to edit size changes AUROC (H2: E+V5 minus E)", V10, "FROZEN", "V10", "paired AUROC delta",
    "pre_declared_tests.deltas.H2_E+V5_minus_E.delta",
    ci_paths=("pre_declared_tests.deltas.H2_E+V5_minus_E.ci_lower", "pre_declared_tests.deltas.H2_E+V5_minus_E.ci_upper"), repro="AUDIT",
    note="Holm-adjusted p-value is claim A3h.")
add("A4", "SBG V5 versus forward edit size alone (H3: V5 minus edit)", V10, "FROZEN", "V10", "paired AUROC delta",
    "pre_declared_tests.deltas.H3_V5_minus_edit_forward.delta",
    ci_paths=("pre_declared_tests.deltas.H3_V5_minus_edit_forward.ci_lower", "pre_declared_tests.deltas.H3_V5_minus_edit_forward.ci_upper"),
    repro="AUDIT", note="Holm-adjusted p-value is claim A4h. Edit-size AUROC itself is entry A7.")
add("A5", "Discrimination persists with edit size exactly matched (stratified AUROC)", V10, "FROZEN", "V10",
    "edit-size-exact stratified AUROC (SBG V5)", "edit_size_exact_stratified.sbg_v5.auroc", None,
    note="No CI in the frozen output; edit size is at chance in this stratification (claim A5b). Not among the audited numbers (claim AUD1).")
add("A5b", "Forward edit-size AUROC within the edit-size-exact stratification (chance by construction)", V10, "FROZEN", "V10", "AUROC (edit size, exact stratification)",
    "edit_size_exact_stratified.edit.auroc", None, note="Companion to A5.")
add("A6", "Edit-size/label confound in V8 benchmark: reversed edit-size AUROC exceeds SBG V5", V8, "NEGATIVE",
    "V8 test (956 pairs, 22 programs)", "AUROC of reversed edit size", "VALID.predictors.edit_size_reversed.auroc",
    "VALID.predictors.edit_size_reversed.ci95_cluster_bootstrap", repro="PENDING",
    note="Pre-declared verdict: NOT DEMONSTRATED (VALID.pre_declared_success_criterion.verdict). Design artefact, not a code defect. SBG V5 value is entry A6b.")
add("A6b", "SBG V5 on V8 test (compare with reversed edit size, A6)", V8, "NEGATIVE", "V8 test", "AUROC",
    "VALID.predictors.sbg_v5.auroc", "VALID.predictors.sbg_v5.ci95_cluster_bootstrap", repro="PENDING")
add("A7", "Forward edit-size AUROC on V10 (confound reduced, not removed)", V10, "FROZEN", "V10", "AUROC (forward edit size)",
    "predictors.edit.auroc", "predictors.edit.ci95_cluster_bootstrap", repro="AUDIT",
    note="Changed variant has the larger edit in 91.5% of V10 matched sets (V10_POSTHOC_SUPPLEMENT fraction_sets_changed_edit_gt_equivalent_edit); the matrix text quotes 92%.")
add("A8", "H4 null: no statistically established gain from adding SBG V5 to edit size + execution statistics (V10)", V10, "NEGATIVE",
    "V10", "paired AUROC delta (EX+V5 minus EX)", "pre_declared_tests.deltas.H4_EX+V5_minus_EX.delta",
    ci_paths=("pre_declared_tests.deltas.H4_EX+V5_minus_EX.ci_lower", "pre_declared_tests.deltas.H4_EX+V5_minus_EX.ci_upper"), repro="AUDIT",
    note="Raw and Holm-adjusted p-values are claims A8p and A8h. Does not show equivalence: the CI leaves roughly 0.05-0.07 AUROC open.")
add("A8b", "H4 null on the validation split", V9, "NEGATIVE", "V9c-val", "paired AUROC delta (ESX minus EX)",
    "v9c_matched.pre_declared_tests.H4.delta",
    ci_paths=("v9c_matched.pre_declared_tests.H4.ci_lower", "v9c_matched.pre_declared_tests.H4.ci_upper"), repro="AUDIT",
    note="Raw p-value is claim A8bp (not rejected). Does not show equivalence.")
add("A9", "Execution statistics (M_EX) from the same traces: frozen-model AUROC", V10, "FROZEN", "V10", "AUROC (M_EX)",
    "predictors.M_EX.auroc", "predictors.M_EX.ci95_cluster_bootstrap", repro="AUDIT")
add("A9b", "Execution statistics with leave-one-program-out refit (LOPO M_EX)", LOPO, "EXPLORATORY", "V10", "AUROC (LOPO M_EX)",
    "V10.auroc_LOPO_EX.auroc", "V10.auroc_LOPO_EX.ci95", note="LOPO fits use same-set programs, never the scored one.")
add("A10", "SBG V5 alone minus frozen M_EX (nominally better)", POST, "EXPLORATORY", "V10", "paired AUROC delta",
    "deltas.V5_minus_M_EX.delta", ci_paths=("deltas.V5_minus_M_EX.ci_lower", "deltas.V5_minus_M_EX.ci_upper"),
    note="Post hoc, uncorrected p. Narrower after in-distribution refit (A10b).")
add("A10b", "SBG V5 alone minus LOPO M_EX (V10): interval includes zero", LOPO, "EXPLORATORY", "V10", "paired AUROC delta",
    "V10.delta_sbg_v5_minus_LOPO_EX.delta", ci_paths=("V10.delta_sbg_v5_minus_LOPO_EX.ci_lower", "V10.delta_sbg_v5_minus_LOPO_EX.ci_upper"),
    note="Not significant.")
add("A10c", "SBG V5 alone minus LOPO M_EX (V9c-val)", LOPO, "EXPLORATORY", "V9c-val", "paired AUROC delta",
    "V9c_val.delta_sbg_v5_minus_LOPO_EX.delta", ci_paths=("V9c_val.delta_sbg_v5_minus_LOPO_EX.ci_lower", "V9c_val.delta_sbg_v5_minus_LOPO_EX.ci_upper"))
add("A11", "V6 is not shown to improve on V5 (H5: V6 minus V5)", V10, "NEGATIVE", "V10", "paired AUROC delta",
    "pre_declared_tests.deltas.H5_V6_minus_V5.delta",
    ci_paths=("pre_declared_tests.deltas.H5_V6_minus_V5.ci_lower", "pre_declared_tests.deltas.H5_V6_minus_V5.ci_upper"), repro="AUDIT",
    note="Raw and Holm-adjusted p-values are claims A11p and A11h (not rejected). Effect about 0.003 AUROC. Depends on V6 definition, which is in the published-protocol lineage; point value matched by audit.")
add("A12", "Value-only mutations (SC-6): SBG V5 scores exactly 0 on this share of CHANGED pairs", V10, "FROZEN", "V10 SC-6 CHANGED pairs (n=23)",
    "exact-zero rate of SBG V5", "changed_zero_rate_by_sc_family.SC-6.sbg_v5", None,
    note="Rate over the SC-6 CHANGED pairs (n from changed_zero_rate_by_sc_family.SC-6.n). Single mutation family; mechanism verified for one case in REPRESENTATION_CASE_STUDIES.md.")
add("A13a", "BugsInPy rescored, all pairs (real bugs)", EXTR, "NEGATIVE", "BugsInPy", "AUROC (SBG V5)",
    "corpora.bugsinpy.rescored_all.auroc", "corpora.bugsinpy.rescored_all.ci95_cluster_bootstrap", repro="PENDING",
    note="CI includes 0.5. The count of real-bug pairs scoring exactly 0 is claim A13e (see also REAL_BUG_GENERALISATION_AUDIT.md).")
add("A13b", "BugsInPy rescored, excluding SP-2", EXTR, "NEGATIVE", "BugsInPy", "AUROC (SBG V5)",
    "corpora.bugsinpy.rescored_excluding_SP2.auroc", "corpora.bugsinpy.rescored_excluding_SP2.ci95_cluster_bootstrap", repro="PENDING", note="CI includes 0.5.")
add("A13c", "QuixBugs (canonical inputs) rescored, all pairs", EXTR, "NEGATIVE", "QuixBugs canonical", "AUROC (SBG V5)",
    "corpora.quixbugs_canonical.rescored_all.auroc", "corpora.quixbugs_canonical.rescored_all.ci95_cluster_bootstrap", repro="PENDING", note="CI includes 0.5.")
add("A13d", "QuixBugs (canonical inputs) rescored, excluding SP-2", EXTR, "NEGATIVE", "QuixBugs canonical", "AUROC (SBG V5)",
    "corpora.quixbugs_canonical.rescored_excluding_SP2.auroc", "corpora.quixbugs_canonical.rescored_excluding_SP2.ci95_cluster_bootstrap", repro="PENDING", note="CI includes 0.5.")
add("A13e", "BugsInPy: real-bug pairs (41 evaluated) on which SBG V5 scores exactly 0", EXTR, "NEGATIVE", "BugsInPy (41 real-bug pairs, 147 pairs, 39 bugs)",
    "count of real-bug pairs with SBG V5 exactly 0", "corpora.bugsinpy.real_bug_pairs_sbg_v5_exactly_zero", None, repro="PENDING")
P = "pre_declared_tests.holm."
add("A1h", "Holm-adjusted p-value, H1 (V10)", V10, "FROZEN", "V10", "Holm-adjusted p", P + "H1_sbg_v5_above_chance.p_adjusted", None)
add("A3h", "Holm-adjusted p-value, H2 (V10)", V10, "FROZEN", "V10", "Holm-adjusted p", P + "H2_E+V5_minus_E.p_adjusted", None)
add("A4h", "Holm-adjusted p-value, H3 (V10)", V10, "FROZEN", "V10", "Holm-adjusted p", P + "H3_V5_minus_edit_forward.p_adjusted", None)
add("A8p", "Raw p-value, H4 (V10): not rejected", V10, "NEGATIVE", "V10", "raw p", P + "H4_EX+V5_minus_EX.p_raw", None)
add("A8h", "Holm-adjusted p-value, H4 (V10): not rejected", V10, "NEGATIVE", "V10", "Holm-adjusted p", P + "H4_EX+V5_minus_EX.p_adjusted", None)
add("A8bp", "Raw p-value, H4 on the validation split: not rejected", V9, "NEGATIVE", "V9c-val", "raw p", "v9c_matched.pre_declared_tests.H4.p_two_sided", None)
add("A11p", "Raw p-value, H5 (V6 minus V5, V10): not rejected after correction", V10, "NEGATIVE", "V10", "raw p", P + "H5_V6_minus_V5.p_raw", None)
add("A11h", "Holm-adjusted p-value, H5 (V6 minus V5, V10): not rejected", V10, "NEGATIVE", "V10", "Holm-adjusted p", P + "H5_V6_minus_V5.p_adjusted", None)
add("A14a", "Review-effort fraction needed for 80% recall, SBG V5 order (V10)", PRAC, "EXPLORATORY", "V10", "fraction of list reviewed for 80% recall",
    "v10.point.sbg_v5.effort_for_recall.0.8", note="50% prevalence by construction; precision not interpretable. Compare A14b (edit order).")
add("A14b", "Review-effort fraction for 80% recall, edit-size order (V10)", PRAC, "EXPLORATORY", "V10", "fraction of list reviewed for 80% recall",
    "v10.point.edit.effort_for_recall.0.8")
add("A14c", "Paired difference in effort for 80% recall, SBG V5 minus edit (V10)", PRAC, "EXPLORATORY", "V10", "paired delta in review fraction",
    "v10.paired_diff_ci95.sbg_v5_minus_edit.effort_for_recall_0.8.point", "v10.paired_diff_ci95.sbg_v5_minus_edit.effort_for_recall_0.8.ci95")
add("A14d", "Review-effort fraction for 80% recall, SBG V5 order (V9c-val)", PRAC, "EXPLORATORY", "V9c-val", "fraction of list reviewed for 80% recall",
    "v9c_val.point.sbg_v5.effort_for_recall.0.8")
add("A14e", "Review-effort fraction for 80% recall, edit-size order (V9c-val)", PRAC, "EXPLORATORY", "V9c-val", "fraction of list reviewed for 80% recall",
    "v9c_val.point.edit.effort_for_recall.0.8")
add("A15a", "State-transition component alone (V10)", V10, "FROZEN", "V10", "AUROC (sbg_state)", "predictors.sbg_state.auroc",
    "predictors.sbg_state.ci95_cluster_bootstrap", note="Descriptive; no leave-one-component-out ablation; V5 weights unchanged.")
add("A15b", "State-transition component alone (V9c-val)", V9, "FROZEN", "V9c-val", "AUROC (sbg_state)", "v9c_matched.predictors.sbg_state.auroc",
    "v9c_matched.predictors.sbg_state.ci95_cluster_bootstrap")
add("A16", "The COBOL corpus provided no evaluation (no COBOL AUROC exists)", PE + "COBOL_EVALUATION_REPORT.md", "QUALITATIVE",
    "COBOLSRC (95 files)", "none", note="Qualitative/negative; tracer is Python-only. No numeric value by design.")

# ---------------------------------------------------------------- additions
add("AUD1", "Audit of frozen numbers: number of checks in S1_verification (42 checks)", INC, "FROZEN", "S1_verification (42 checks)", "count of checks",
    "S1_verification.n_checks", None, note="Recomputed values match the frozen values in every check (claim AUD2).")
add("AUD2", "Audit of frozen numbers: mismatches in S1_verification", INC, "FROZEN", "S1_verification (42 checks)", "count of mismatches",
    "S1_verification.n_mismatch", None)
add("R1", "Random-forest baseline AUROC on V10 (no artifact-backed random-forest score exists yet)", MATRIX, "NOT_FOUND", "V10", "AUROC (random forest)",
    note="No computed artifact found. The only random-forest-labelled V10 value is a hand-typed literal in "
         + GEN + " (auroc_rf_conv_exec_edit, 'Synthetic V10 Headline') copied into the CSV; the repo's RandomForest code (evaluate_bugsjar.py, evaluate_codeflaws.py) never scores V10, and the H4 values in the same CSV row disagree with the frozen V10 JSON (see claims A8, A8p and H4). Numerically identical hits elsewhere in the artifacts are unrelated (V4_DEV zero-rate; an SC-11 concordance in INCREMENTAL main.json). Not reported until reproduced by a script.")
add("R2", "Gap between SBG V5 and the random-forest baseline on V10", MATRIX, "NOT_FOUND", "V10", "AUROC difference",
    note="Depends on R1, which has no computed source; no difference is computed or reported.")
add("M1", "Matched-set concordance on V10: forward edit size beats SBG V5 (edit value)", V10, "NEGATIVE", "V10 (319 matched sets)",
    "matched-set concordance (edit size)", "matched_set_concordance.edit.concordance", "matched_set_concordance.edit.ci95_cluster_bootstrap",
    note="Edit size 0.9545 vs SBG V5 0.931 (M2); the changed variant has the larger edit in 91.5% of sets, so this is the residual confound. Not a pre-declared test.")
add("M2", "Matched-set concordance on V10: SBG V5", V10, "EXPLORATORY", "V10 (319 matched sets)", "matched-set concordance (SBG V5)",
    "matched_set_concordance.sbg_v5.concordance", "matched_set_concordance.sbg_v5.ci95_cluster_bootstrap")
add("M3", "Matched-set concordance difference, edit minus SBG V5 (V10); interval includes zero", POST, "EXPLORATORY", "V10", "paired concordance delta",
    "matched_concordance_edit_minus_sbg_v5.delta", "matched_concordance_edit_minus_sbg_v5.ci95")
add("Z1", "Exact-zero rate of SBG V5, all V10 pairs", V10, "FROZEN", "V10 (638 pairs)", "exact-zero rate", "predictors.sbg_v5.exact_zero_rate", None,
    note="221/638 per reports/sprint2/05_DUPLICATE_EXACTZERO_MATCHEDPAIR_INTEGRITY.md. Many ties; AUROC uses expected value under random tie order.")
add("Z2", "Exact-zero rate of SBG V5 on EQUIVALENT pairs", V10, "FROZEN", "V10 EQUIVALENT (319)", "exact-zero rate", "predictors.sbg_v5.exact_zero_rate_equivalent", None)
add("Z3", "Exact-zero rate of SBG V5 on CHANGED pairs", V10, "FROZEN", "V10 CHANGED (319)", "exact-zero rate", "predictors.sbg_v5.exact_zero_rate_changed", None,
    note="Almost all CHANGED pairs scoring 0 are SC-6 (claim A12; PRACTICAL_SIGNIFICANCE_ASSESSMENT.md).")
add("Z4", "Exact-zero rate of SBG V5 on SC-6 CHANGED pairs (73.9%)", V10, "FROZEN", "V10 SC-6 CHANGED (n=23)", "exact-zero rate",
    "changed_zero_rate_by_sc_family.SC-6.sbg_v5", None, note="Same cell as A12; listed separately because the task asks for it explicitly.")
add("S1", "SeqCoBench (e<=2 stratum) SBG V5 AUROC", MATRIX, "EXPLORATORY", "SeqCoBench e<=2 (1364 pairs, 486 clusters)", "AUROC (SBG V5 raw)",
    csv=("SeqCoBench (e <= 2 stratum)", "auroc_sbg_v5_raw"),
    note="CSV is generated by " + GEN + " from hand-typed literals; no per-pair score file or recomputation found in the repo. Its CI appears only in the same CSV (ci_sbg_95 column). Provenance unverified; independent replication of the generation procedure only.")
add("S2", "SeqCoBench (e<=2 stratum): static token-bag baseline AUROC", MATRIX, "EXPLORATORY", "SeqCoBench e<=2", "AUROC (token bag, per matrix verdict)",
    csv=("SeqCoBench (e <= 2 stratum)", "auroc_rf_conv_exec_edit"),
    note="Column header is auroc_rf_conv_exec_edit but the verdict text says 'static token bag reaches 0.824'; ambiguous labelling in the source. Same provenance caveat as S1. The baseline exceeds SBG V5 (S1).")
add("S3", "BugsInPy formatting/format shortcut AUROC (RF on conventional+exec+edit features per matrix column)", MATRIX, "EXPLORATORY",
    "BugsInPy (147 pairs, 39 clusters)", "AUROC (baseline column)", csv=("BugsInPy (In-Repo Evaluated)", "auroc_rf_conv_exec_edit"),
    note="The matrix verdict text quotes counts of bases raising on all inputs. Hand-typed in generator script; no recomputation found. Exploratory task mismatch.")
add("Q1", "QuixBugs original (published, canonical inputs) SBG V5 AUROC", DEXT, "NEGATIVE", "QuixBugs canonical (152 pairs, 40 programs)", "AUROC (SBG V5)",
    "quixbugs_canonical.0.auroc", "quixbugs_canonical.0.ci95_cluster_bootstrap", repro="PENDING",
    note="Negative result; stays in the main table. Value 0.3877 (0.388).")
add("Q2", "QuixBugs repaired-harness SBG V5 AUROC", QREC, "EXPLORATORY", "QuixBugs repaired native, all (152 pairs, 40 programs)", "AUROC (SBG V5 raw)",
    "repaired_native_all.auroc_sbg_raw", "repaired_native_all.ci_sbg",
    note="The harness was changed after the negative result Q1 was observed; this is exploratory and must not replace Q1. CI includes 0.5.")
add("BP1", "BugsInPy (published headline) SBG V5 AUROC", DEXT, "NEGATIVE", "BugsInPy (147 pairs, 39 bugs)", "AUROC (SBG V5)",
    "bugsinpy.0.auroc", "bugsinpy.0.ci95_cluster_bootstrap", repro="PENDING", note="Negative; CI includes 0.5.")
add("V8", "V8 test: SBG V5 AUROC (0.694) is below reversed edit size (0.876), see A6", V8, "NEGATIVE", "V8 test (956 pairs)", "AUROC (SBG V5)",
    "VALID.predictors.sbg_v5.auroc", "VALID.predictors.sbg_v5.ci95_cluster_bootstrap", repro="PENDING",
    note="Duplicate of A6b kept for the explicit request; reversed edit size value in A6.")
add("H4", "H4 null (V10, V9c-val): see A8 and A8b", V10, "NEGATIVE", "V10", "paired AUROC delta (EX+V5 minus EX)",
    "pre_declared_tests.deltas.H4_EX+V5_minus_EX.delta",
    ci_paths=("pre_declared_tests.deltas.H4_EX+V5_minus_EX.ci_lower", "pre_declared_tests.deltas.H4_EX+V5_minus_EX.ci_upper"), repro="AUDIT",
    note="Duplicate of A8 kept for the explicit request.")
add("L1", "Frozen-code limitation: temporal_genome_v5.py lines 374-382 compute pairwise ordering counts in pure Python with cost O(U^2 * L^2); pair test__ds_hash_table__sp-1_s0 (call_count 3325, 75 functions) exceeded the runtime budget on a 14-core Mac (measurement recorded in reports/readiness/PAIR112_PROVENANCE.md) and did not finish on the s390x VM",
    CODE, "FROZEN-CODE-LIMITATION", "published protocol, test split, pair test__ds_hash_table__sp-1_s0", "runtime (not a numeric result)",
    note="No numeric value. Frozen file, not modified. The observation is recorded in reports/readiness/PAIR112_PROVENANCE.md (long per-program runtime on the 14-core Mac; effectively unbounded for the base on s390x, U=75, L=3325). Documented ~25 s per variant in docs/current/REPRODUCTION.md is inconsistent with this.",
    repro="PENDING")

FORBIDDEN = [
    ("B1", "SBG is the first / a novel / a unique dynamic approach to behaviour comparison or equivalence"),
    ("B2", "SBG adds predictive value beyond edit size + execution statistics (gain beyond execution statistics)"),
    ("B3", "The H4 null proves SBG and execution statistics are redundant / equivalent (null = equivalence)"),
    ("B4", "SBG alone is better than execution statistics (unqualified)"),
    ("B5", "V6 is better than V5 (V6 superiority)"),
    ("B6", "SBG detects real bugs / regressions (real-bug detection)"),
    ("B7", "V10 demonstrates generalisation to independently authored software (independent-software generalisation)"),
    ("B8", "Equivalence labels are semantic equivalence (they are equivalence on protocol inputs only)"),
    ("B9", "SBG improves developer productivity, saves cost, or has realistic precision (developer productivity)"),
    ("B10", "SBG works on COBOL / any other language (COBOL/other-language results)"),
    ("B11", "SBG is better than output-based differential testing (output-differential superiority)"),
    ("B12", "Any COBOL AUROC, or comparing COBOL with V10"),
]
FORBIDDEN_WORDS = ["first / novel / unique", "recovery", "ready for submission", "validated"]

PREFIX = ("PENDING", "AUDIT")


def build():
    s1 = s1_frozen()
    out = []
    for c in C:
        value, ci = None, None
        if c["csv"]:
            value = csv_cell(c["source"], *c["csv"])
            ci = None
        elif c["vpath"]:
            value = resolve(load(c["source"]), c["vpath"])
            if c["cipath"]:
                ci = list(resolve(load(c["source"]), c["cipath"]))
            elif c["ci_paths"]:
                ci = [resolve(load(c["source"]), p) for p in c["ci_paths"]]
        repro, audit, note = c["repro"], None, c["note"]
        if repro == "PENDING":
            repro = "PENDING_GATE0"
        elif repro == "AUDIT":
            if isinstance(value, float) and round(value, 6) in s1:
                repro, audit = "AUDIT_REDERIVED", AUDIT
            else:
                repro = "NOT_REPRODUCED"
        if repro == "AUDIT_REDERIVED" and ci and not c["ci_paths"]:
            note += " Audit (S1_verification, claims AUD1 and AUD2) covers the point value; the CI is not among the audited checks."
        if c["status"] == "NOT_FOUND":
            repro = "NOT_REPRODUCED"
        out.append({
            "id": c["id"], "text": c["text"], "value": value, "ci": ci, "dataset": c["dataset"],
            "metric": c["metric"], "status": c["status"], "source": c["source"],
            "json_path": c["vpath"], "sha256": sha(c["source"]),
            "regen_script": RB, "reproduction_status": repro, "audit_file": audit, "note": note.strip()})
    return out


def md(claims):
    L = ["# CLAIMS ledger", "",
         "Generated from `claims.yaml` by `experiments/readiness/build_claims.py`. Do not edit by hand.",
         "Every number is read from the cited artifact; NOT_FOUND means no computed artifact contains it.",
         "Negative results stay in this main table. `reproduction_status`: PENDING_GATE0 = depends on the published protocol / v6-v8 reproduction;",
         "AUDIT_REDERIVED = point value among the numbers re-derived (claim AUD1) in `INCREMENTAL_CONTRIBUTION_ANALYSIS_main.json` (S1_verification); NOT_REPRODUCED = otherwise.", "",
         "| ID | Claim | Value | CI | Dataset | Metric | Status | Source | Reproduction |", "|---|---|---|---|---|---|---|---|---|"]
    for c in claims:
        v = "null" if c["value"] is None else (fmt4(c["value"]) if isinstance(c["value"], float) else str(c["value"]))
        ci = "-" if not c["ci"] else f"[{fmt4(c['ci'][0])}, {fmt4(c['ci'][1])}]"
        L.append("| {} | {} | {} | {} | {} | {} | {} | `{}` | {} |".format(
            c["id"], c["text"].replace("|", "/"), v, ci, c["dataset"], c["metric"], c["status"], c["source"], c["reproduction_status"]))
    L += ["", "## Notes per entry", ""]
    for c in claims:
        if c["note"]:
            L.append(f"- **{c['id']}**: {c['note']}")
    L += ["", "## Forbidden claims (must not appear in the manuscript)", "", "<!-- FORBIDDEN-LIST-BEGIN -->", "",
          "The following statements are quoted only to prohibit them; see `artifacts/paper_evidence/CLAIM_TO_EVIDENCE_MATRIX.md` section B for reasons.", "",
          "| ID | Forbidden statement |", "|---|---|"]
    for i, t in FORBIDDEN:
        L.append(f"| {i} | {t} |")
    L += ["", "Also prohibited wording: " + "; ".join(f'"{w}"' for w in FORBIDDEN_WORDS) + ".", "",
          "<!-- FORBIDDEN-LIST-END -->", ""]
    return "\n".join(L)


def main():
    claims = build()
    doc = {"schema_version": 1, "claims": claims, "forbidden": [{"id": i, "text": t} for i, t in FORBIDDEN]}
    json.dump(doc, open(os.path.join(ROOT, "claims.yaml"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(ROOT, "CLAIMS.md"), "w").write(md(claims))
    from collections import Counter
    print("status", dict(Counter(c["status"] for c in claims)))
    print("repro", dict(Counter(c["reproduction_status"] for c in claims)))
    print("NOT_FOUND", [c["id"] for c in claims if c["status"] == "NOT_FOUND"])


if __name__ == "__main__":
    main()
