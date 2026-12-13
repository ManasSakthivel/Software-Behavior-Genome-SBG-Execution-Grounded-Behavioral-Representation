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
AR = "artifacts/readiness/"
P21, P22, P23, P24, P25, P26 = (AR + n for n in ("P2_1_baselines.json", "P2_2_output_diff.json", "P2_3_COMPONENT_ABLATION.json",
                                                 "P2_4_METRIC_ROBUSTNESS.json", "P2_5_EDIT_SIZE.json", "P2_6_LOPO.json"))
P28, P29, P210M, P210X, P210F, P27 = (AR + n for n in ("P2_8_input_sufficiency.json", "P2_9_POWER.json", "P2_10_measurements.json",
                                                       "P2_10_extras.json", "P2_10_fits.json", "P2_7_multiplicity.json"))
S21, S22, S23, S24, S25, S26, S27, S28, S29, S210 = (
    "experiments/readiness/" + n for n in ("p2_1_baselines.py", "p2_2_output_diff.py", "p2_3_ablation.py", "p2_4_metrics.py", "p2_5_edit_size.py",
                                           "p2_6_lopo.py", "p2_7_multiplicity.py", "p2_8_input_sufficiency.py", "p2_9_power.py", "p2_10_runtime_profile.py"))
ALIAS_DOC = "docs/current/INPUT_ALIASING_DEFECT.md"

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
        ci_paths=None, supporting=None):
    """cipath: path to a [lo,hi] list; ci_paths: (lo_path, hi_path).
    supporting: list of (source, json_path) whose current values back extra numbers quoted in text/note;
    written to claims.yaml as {source, json_path, value, sha256} and verified by scripts/check_claims.py."""
    C.append(dict(id=id, text=text, source=source, status=status, dataset=dataset, metric=metric,
                  vpath=vpath, cipath=cipath, ci_paths=ci_paths, regen=regen, repro=repro,
                  audit=audit, note=note, csv=csv, vo=value_override, supporting=supporting))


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
add("R1", "Random-forest baseline (tuned on development programs, execution statistics plus edit size) AUROC on V10", P21, "EXPLORATORY", "V10 (638 pairs, 19 programs)",
    "AUROC (random forest, cluster bootstrap 95% CI)", "datasets.V10.methods.RF_EX_tuned.auroc", "datasets.V10.methods.RF_EX_tuned.ci95", regen=S21,
    note="Script-backed (P2_1_baselines.json; scikit-learn random forest, hyperparameters chosen by program-grouped cross-validation on development programs only; scored sets never used for tuning). "
         "Replaces the earlier NOT_FOUND status. The earlier hand-typed random-forest value in the matrix generator did not reproduce (claim R1x). Exploratory and uncorrected; see P71a to P71c for the multiplicity-corrected verdict of the gap R2.")
add("R1x", "Hand-typed random-forest V10 value in the external-matrix generator: not computed by any script and not reproduced by R1", MATRIX, "NOT_FOUND", "V10", "AUROC (hand-typed, source unknown)",
    csv=("Synthetic V10 Headline", "auroc_rf_conv_exec_edit"), regen=GEN,
    note="Kept only so the discrepancy is visible. Its feature set and training data are undocumented, and the H4 values in the same CSV row disagree with the frozen V10 JSON. Do not use.")
add("R2", "Gap between SBG V5 and the tuned random-forest baseline on V10 (SBG V5 minus random forest)", P21, "EXPLORATORY", "V10", "paired AUROC delta (SBG V5 minus RF)",
    "datasets.V10.SBG_V5_minus_RF_EX.delta", ci_paths=("datasets.V10.SBG_V5_minus_RF_EX.ci_lower", "datasets.V10.SBG_V5_minus_RF_EX.ci_upper"), regen=S21,
    note="Raw verdict: the interval excludes zero, random forest above SBG V5. Corrected verdict: borderline and dependent on how the family is drawn. NOT significant after Holm over the pooled baseline-comparison family (claim P71b, fixed before results were seen); "
         "significant if Holm is applied within the V10 baselines alone (claim P71q) and under Benjamini-Hochberg (claim P71c). "
         "Treat as suggestive; the validation-split gap (P21b) is significant after correction. Does not change a frozen conclusion; see CONCLUSION_CHANGES.md.")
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
add("S1", "SeqCoBench (e<=2 stratum) SBG V5 AUROC (hand-typed value, no script computes it; WITHDRAWN, do not cite)", MATRIX, "WITHDRAWN", "SeqCoBench e<=2 (1364 pairs, 486 clusters)", "AUROC (SBG V5 raw)",
    csv=("SeqCoBench (e <= 2 stratum)", "auroc_sbg_v5_raw"),
    note="CSV is generated by " + GEN + " from hand-typed literals; no per-pair score file or recomputation found in the repo. Its CI appears only in the same CSV (ci_sbg_95 column). Provenance unverified; independent replication of the generation procedure only.")
add("S2", "SeqCoBench (e<=2 stratum): static token-bag baseline AUROC (hand-typed value, no script computes it; WITHDRAWN, do not cite)", MATRIX, "WITHDRAWN", "SeqCoBench e<=2", "AUROC (token bag, per matrix verdict)",
    csv=("SeqCoBench (e <= 2 stratum)", "auroc_rf_conv_exec_edit"),
    note="Column header is auroc_rf_conv_exec_edit but the verdict text says 'static token bag reaches 0.824'; ambiguous labelling in the source. Same provenance caveat as S1. The baseline exceeds SBG V5 (S1).")
add("S3", "BugsInPy formatting/format shortcut AUROC (RF on conventional+exec+edit features per matrix column; hand-typed value, no script computes it; WITHDRAWN, do not cite)", MATRIX, "WITHDRAWN",
    "BugsInPy (147 pairs, 39 clusters)", "AUROC (baseline column)", csv=("BugsInPy (In-Repo Evaluated)", "auroc_rf_conv_exec_edit"),
    note="The matrix verdict text quotes counts of bases raising on all inputs. Hand-typed in generator script; no recomputation found. Exploratory task mismatch.")
add("Q1", "QuixBugs original (published, canonical inputs) SBG V5 AUROC", DEXT, "NEGATIVE", "QuixBugs canonical (152 pairs, 40 programs)", "AUROC (SBG V5)",
    "quixbugs_canonical.0.auroc", "quixbugs_canonical.0.ci95_cluster_bootstrap", repro="PENDING",
    note="Negative result; stays in the main table. Value 0.3877 (0.388). The 95% interval includes 0.5, so the result is consistent with no detection, not proof of below-chance behaviour.")
add("Q2", "QuixBugs repaired-harness SBG V5 AUROC", QREC, "EXPLORATORY", "QuixBugs repaired native, all (152 pairs, 40 programs)", "AUROC (SBG V5 raw)",
    "repaired_native_all.auroc_sbg_raw", "repaired_native_all.ci_sbg",
    note="The harness was changed after the negative result Q1 was observed; this is exploratory and must not replace Q1. CI includes 0.5.")
add("BP1", "BugsInPy (published headline) SBG V5 AUROC", DEXT, "NEGATIVE", "BugsInPy (147 pairs, 39 bugs)", "AUROC (SBG V5)",
    "bugsinpy.0.auroc", "bugsinpy.0.ci95_cluster_bootstrap", repro="PENDING", note="Negative result. The 95% interval lies below 0.5 (upper bound 0.494).")
add("V8", "V8 test: SBG V5 AUROC (0.694) is below reversed edit size (0.876), see A6", V8, "NEGATIVE", "V8 test (956 pairs)", "AUROC (SBG V5)",
    "VALID.predictors.sbg_v5.auroc", "VALID.predictors.sbg_v5.ci95_cluster_bootstrap", repro="PENDING",
    note="Duplicate of A6b kept for the explicit request; reversed edit size value in A6.")
add("H4", "H4 null (V10, V9c-val): see A8 and A8b", V10, "NEGATIVE", "V10", "paired AUROC delta (EX+V5 minus EX)",
    "pre_declared_tests.deltas.H4_EX+V5_minus_EX.delta",
    ci_paths=("pre_declared_tests.deltas.H4_EX+V5_minus_EX.ci_lower", "pre_declared_tests.deltas.H4_EX+V5_minus_EX.ci_upper"), repro="AUDIT",
    note="Duplicate of A8 kept for the explicit request.")
add("L1", "Frozen-code limitation: temporal_genome_v5.py lines 374-382 compute pairwise ordering counts in pure Python with cost O(U^2 * L^2); pair test__ds_hash_table__sp-1_s0 (call_count 3325, 75 functions) exceeded the runtime budget on a 14-core Mac (measurement recorded in reports/readiness/PAIR112_PROVENANCE.md) and did not finish on the s390x VM",
    CODE, "FROZEN-CODE-LIMITATION", "published protocol, test split, pair test__ds_hash_table__sp-1_s0", "runtime (not a numeric result)",
    note="No numeric value. Frozen file, not modified. The observation is recorded in reports/readiness/PAIR112_PROVENANCE.md. "
         "Phase 2 item 10 (P2_10) found the slowness is STATE DEPENDENT: the traced entry function does a lazy import of `random`; if `random` is not yet loaded (cold process) importlib frames enter the call trace, "
         "giving many more distinct functions (claims P210c and P210d) than in a warm process (claims P210e and P210f). The frozen records match a serial run in which the base was traced cold (claims P210g and P210h) and every variant warm. "
         "A warm variant extraction takes tens of seconds (claims P210i and P210j), so the documented figure of roughly 25 s per variant is plausible for a warm older interpreter; the cold base is far more expensive "
         "(timeouts in the same run) and the interpreter used by the frozen run is unrecorded. Cost model: extraction scales with the square of call count and the square of function count (claims P210a and P210b)."
         " Documented per-variant time in docs/current/REPRODUCTION.md is therefore narrowed, not closed.",
    repro="PENDING")

# ---------------------------------------------------------------- Phase 2 (EXPLORATORY): every value is read from artifacts/readiness/P2_*.json
EXPL = "EXPLORATORY"


def tix(test_id):
    for i, t in enumerate(load(P27)["tests"]):
        if t["id"] == test_id:
            return i
    raise KeyError(test_id)


def fam_key(prefix):
    return [k for k in load(P27)["summary"] if k.startswith(prefix)][0]


# 2.1 baselines
add("P21a", "Tuned random forest on execution statistics plus edit size, V9c-val", P21, EXPL, "V9c-val (432 pairs, 11 programs)", "AUROC (random forest)",
    "datasets.V9c-val.methods.RF_EX_tuned.auroc", "datasets.V9c-val.methods.RF_EX_tuned.ci95", regen=S21,
    note="Same recipe as R1; hyperparameters from development programs only.")
add("P21b", "SBG V5 minus tuned random forest, V9c-val", P21, EXPL, "V9c-val", "paired AUROC delta (SBG V5 minus RF)",
    "datasets.V9c-val.SBG_V5_minus_RF_EX.delta", ci_paths=("datasets.V9c-val.SBG_V5_minus_RF_EX.ci_lower", "datasets.V9c-val.SBG_V5_minus_RF_EX.ci_upper"), regen=S21,
    note="Random forest above SBG V5 on the validation split; remains significant after Holm correction over the baseline-comparison family (claims P71d).")
add("P21c", "Tuned logistic regression on execution statistics plus edit size, V10", P21, EXPL, "V10 (638 pairs, 19 programs)", "AUROC (tuned logistic M_EX)",
    "datasets.V10.methods.M_EX_tuned_logistic.auroc", "datasets.V10.methods.M_EX_tuned_logistic.ci95", regen=S21,
    note="Compare the frozen M_EX (A9) and the leave-one-program-out refit (A9b).")
# 2.2 output differential
add("P22a", "Output-differential oracle (fraction of the 11 protocol inputs on which base and variant outputs differ), V9c-val", P22, EXPL, "V9c-val (432 pairs, 11 programs)",
    "AUROC (output differential)", "datasets.V9c-val.predictors.out_diff.auroc", "datasets.V9c-val.predictors.out_diff.ci95", regen=S22,
    note="Non-circular: V9c-val labels come from the transformation family, not from this oracle. Limited by CHANGED pairs invisible on the protocol inputs; depends on those inputs. Not a claim of general superiority.")
add("P22b", "Output-differential oracle minus SBG V5, V9c-val", P22, EXPL, "V9c-val", "paired AUROC delta (oracle minus SBG V5)",
    "datasets.V9c-val.out_diff_minus_sbg_v5.delta", ci_paths=("datasets.V9c-val.out_diff_minus_sbg_v5.ci_lower", "datasets.V9c-val.out_diff_minus_sbg_v5.ci_upper"), regen=S22,
    note="Single comparison in its own family, so the within-family corrected verdict equals the raw verdict; under the global exploratory correction it is not significant (claim P71e).")
add("P22c", "Output-differential AUROC on V10 is circular: V10 labels are defined by the same oracle, so this value is the ceiling of the construction, not a measured advantage", P22, "QUALITATIVE",
    "V10 (638 pairs, 19 programs)", "AUROC (output differential, circular)", "datasets.V10.predictors.out_diff.auroc", None, regen=S22,
    note="Excluded from every multiplicity family and from any comparison with SBG V5.")
# 2.3 ablation
cfgs = [("full", "full_recombined", "Full SBG V5 recombined from its three components (check against A1 and A2)"),
        ("single_v3", "single_v3", "Call-level component alone"), ("single_temporal", "single_temporal", "Temporal component alone"),
        ("single_state", "single_state", "State-transition component alone"),
        ("loo_no_v3", "loo_drop_v3(temporal+state)", "Leave-one-out: drop the call-level component"),
        ("loo_no_temporal", "loo_drop_temporal(v3+state)", "Leave-one-out: drop the temporal component"),
        ("loo_no_state", "loo_drop_state(v3+temporal)", "Leave-one-out: drop the state-transition component")]
for dsk, dsn, dsl in (("V9c", "V9c-val", "V9c-val (432 pairs, 11 programs)"), ("V10", "V10", "V10 (638 pairs, 19 programs)")):
    for ck, cn, ct in cfgs:
        add(f"P23.{dsk}.{ck}", f"{ct}, {dsn}", P23, EXPL, dsl, "AUROC (cluster bootstrap 95% CI)", f"{dsn}.configs.{cn}.auroc",
            f"{dsn}.configs.{cn}.ci95_cluster_bootstrap", regen=S23,
            note="No refit; frozen weights unchanged. " + ("Matches the frozen headline (A1 or A2)." if ck == "full" else
                 "Paired delta against full SBG V5 and its multiplicity-corrected verdict are in the P2_7 table (re-derived p-values; ablation family)."))
# 2.4 ties and zeros
T = "V10.sbg_v5."
add("P24a", "V10 SBG V5 AUROC with ties counted pessimistically (tied cross-label pairs score zero)", P24, EXPL, "V10 (638 pairs, 19 programs)", "AUROC (pessimistic ties)",
    T + "tie_handling.pessimistic_ties_count_0.auroc", T + "tie_handling.pessimistic_ties_count_0.ci", regen=S24, note="Headline A1 uses average ranks for ties.")
add("P24b", "V10 SBG V5 AUROC with ties counted optimistically (tied cross-label pairs score one)", P24, EXPL, "V10 (638 pairs, 19 programs)", "AUROC (optimistic ties)",
    T + "tie_handling.optimistic_ties_count_1.auroc", T + "tie_handling.optimistic_ties_count_1.ci", regen=S24, note="Ties move the headline by under two points of AUROC either way.")
add("P24c", "Zero-dependence of the V10 headline: share of AUROC from CHANGED pairs with a nonzero score against EQUIVALENT pairs scoring exactly zero", P24, EXPL,
    "V10 (638 pairs, 19 programs)", "AUROC contribution", T + "cross_label_pair_decomposition.by_zero_status.pos>0_vs_neg=0.auroc_contribution", None, regen=S24,
    note="Contributions P24c, P24d, P24e and the loss category sum to the pooled AUROC; about two thirds of the headline is the zero versus nonzero indicator.")
add("P24d", "Zero-dependence: AUROC contribution of tied both-zero cross-label pairs", P24, EXPL, "V10 (638 pairs, 19 programs)", "AUROC contribution",
    T + "cross_label_pair_decomposition.by_zero_status.both_zero.auroc_contribution", None, regen=S24)
add("P24e", "Zero-dependence: AUROC contribution of cross-label pairs where both scores are nonzero", P24, EXPL, "V10 (638 pairs, 19 programs)", "AUROC contribution",
    T + "cross_label_pair_decomposition.by_zero_status.both_nonzero.auroc_contribution", None, regen=S24)
add("P24f", "V10 SBG V5 AUROC excluding every pair with an exact-zero score", P24, EXPL, "V10 nonzero pairs only (417 pairs, 19 programs)", "AUROC (zeros excluded)",
    T + "auroc_excluding_exact_zero_pairs.auroc", T + "auroc_excluding_exact_zero_pairs.ci", regen=S24,
    note="Conditioning on score above zero removes most EQUIVALENT pairs and few CHANGED pairs, so prevalence shifts; descriptive only.")
add("P24g", "V10 SBG V5 AUROC on matched sets whose two members are both nonzero", P24, EXPL, "V10 matched sets with both members nonzero (116 sets, 19 programs)", "AUROC",
    T + "auroc_matched_sets_with_both_members_nonzero.auroc", T + "auroc_matched_sets_with_both_members_nonzero.ci", regen=S24)
V = "V9c-val.sbg_v5."
add("P24h", "V9c-val SBG V5 AUROC with ties counted pessimistically", P24, EXPL, "V9c-val (432 pairs, 11 programs)", "AUROC (pessimistic ties)",
    V + "tie_handling.pessimistic_ties_count_0.auroc", V + "tie_handling.pessimistic_ties_count_0.ci", regen=S24)
add("P24i", "V9c-val SBG V5 AUROC with ties counted optimistically", P24, EXPL, "V9c-val (432 pairs, 11 programs)", "AUROC (optimistic ties)",
    V + "tie_handling.optimistic_ties_count_1.auroc", V + "tie_handling.optimistic_ties_count_1.ci", regen=S24, note="On the validation split ties matter more than on V10.")
add("P24j", "V9c-val SBG V5 AUROC excluding every pair with an exact-zero score", P24, EXPL, "V9c-val nonzero pairs only", "AUROC (zeros excluded)",
    V + "auroc_excluding_exact_zero_pairs.auroc", V + "auroc_excluding_exact_zero_pairs.ci", regen=S24, note="Descriptive; prevalence shifts under this conditioning.")
# 2.5 edit size
add("P25a", "V10 SBG V5 AUROC within exact edit-size strata, with a cluster-bootstrap interval (A5 has none)", P25, EXPL, "V10 (638 pairs, 19 programs)", "stratified AUROC",
    "exact_stratified.sbg_v5.stratified_auroc", "exact_stratified.sbg_v5.ci95_cluster_bootstrap", regen=S25, note="Edit size is at chance by construction in this stratification (claim A5b).")
add("P25b", "V10 SBG V5 AUROC under the edit-balanced resample (larger class subsampled to the smaller within each exact edit value)", P25, EXPL, "V10 (638 pairs, 19 programs)", "mean AUROC",
    "edit_balanced_resample.predictors.sbg_v5.mean_auroc", "edit_balanced_resample.predictors.sbg_v5.ci95", regen=S25)
add("P25c", "Fraction of V10 matched sets in which the changed variant has a strictly larger edit than its equivalent partner", P25, EXPL, "V10 (319 matched sets)", "fraction",
    "larger_variant_fact.fraction_strictly_larger", "larger_variant_fact.ci95_strictly_larger", regen=S25,
    note="Reproduces the 91.5% of A7; the matrix text rounds it to an integer percentage.")
# 2.6 LOPO and provenance
L6 = "A_v9c_train_LOPO_scored_on_V10."
add("P26a", "Leave-one-program-out refit of the V5-plus-execution combiners: smallest H4 point delta over folds (V10)", P26, EXPL, "V10, 46 refits on v9c-train programs", "H4 point delta (minimum)",
    L6 + "H4_point_delta_range.min", None, regen=S26, note="Frozen H4 delta is claim A8.")
add("P26b", "Leave-one-program-out refit: largest H4 point delta over folds (V10)", P26, EXPL, "V10, 46 refits on v9c-train programs", "H4 point delta (maximum)",
    L6 + "H4_point_delta_range.max", None, regen=S26, note="The refit range stays near zero.")
add("P26c", "tau* (v6 development threshold) under leave-one-program-out: smallest value", P26, EXPL, "v6 development, 9 folds", "threshold (minimum)",
    "C_tau_star_LOPO_v6_dev.tau_range.min", None, regen=S26, note="Frozen threshold value recorded in the same artifact.")
add("P26d", "tau* under leave-one-program-out: largest value", P26, EXPL, "v6 development, 9 folds", "threshold (maximum)",
    "C_tau_star_LOPO_v6_dev.tau_range.max", None, regen=S26)
add("P26e", "SBG V5 Youden threshold under leave-one-program-out (v9c-train): smallest value", P26, EXPL, "v9c-train, 46 folds", "threshold (minimum)",
    L6 + "sbg_v5_youden_threshold.range.min", None, regen=S26, note="Unstable across folds: this threshold is not a stable operating point.")
add("P26f", "SBG V5 Youden threshold under leave-one-program-out (v9c-train): largest value", P26, EXPL, "v9c-train, 46 folds", "threshold (maximum)",
    L6 + "sbg_v5_youden_threshold.range.max", None, regen=S26)
add("P26g", "V10 leave-one-cluster-out SBG V5 AUROC: smallest value (no refit)", P26, EXPL, "V10, 19 leave-one-program-out folds", "AUROC (minimum)",
    "D_V10_leave_one_cluster_out_no_refit.sbg_v5_range.min", None, regen=S26)
add("P26h", "V10 leave-one-cluster-out SBG V5 AUROC: largest value (no refit)", P26, EXPL, "V10, 19 leave-one-program-out folds", "AUROC (maximum)",
    "D_V10_leave_one_cluster_out_no_refit.sbg_v5_range.max", None, regen=S26)
for m_, lab in (("M0", "SBG V5 fixed weights"), ("M1", "learned three-feature weights"), ("M2", "learned nine-feature weights")):
    add(f"P26.{m_}", f"Out-of-fold AUROC on v6 train, leave-one-program-out: {lab}", P26, EXPL, "v6 train (1033 pairs, 28 programs)", "pooled out-of-fold AUROC",
        f"B_v6_train_LOPO_weights_M1_M2.train_out_of_fold_pooled_auroc.{m_}.auroc", f"B_v6_train_LOPO_weights_M1_M2.train_out_of_fold_pooled_auroc.{m_}.ci95", regen=S26,
        note="Learned weights do not generalise out of fold; the V5 weights themselves are hand-set constants, never fitted (E_frozen_choices in the artifact)." if m_ == "M0" else "")
# 2.8 input sufficiency
for k in (1, 2, 3, 5, 7, 9):
    add(f"P28.flip.{k}", f"Share of CHANGED V10 pairs whose label would be lost (no oracle difference) if only {k} protocol inputs were used (mean over draws)", P28, EXPL,
        f"V10 CHANGED pairs (319 pairs, 19 programs), k={k} of 11 inputs", "label flip rate", f"label_flip.{k}.mean", None, regen=S28,
        note="EQUIVALENT labels cannot flip by construction. Inputs-only labels are exact relative to the battery only." if k == 1 else "")
for k in (1, 2, 3, 5, 7, 9):
    add(f"P28.A.{k}", f"SBG V5 AUROC with scores from {k} of the 11 inputs and full-input labels (mean over draws)", P28, EXPL, f"V10 (638 pairs, 19 programs), k={k} of 11 inputs", "AUROC (mean over draws)",
        f"auroc_summary.full_labels.sbg_v5.{k}.auroc.mean", None, regen=S28)
for k in (1, 2, 3, 5, 7, 9):
    add(f"P28.B.{k}", f"SBG V5 AUROC with scores and labels both re-derived from {k} of the 11 inputs (mean over draws)", P28, EXPL, f"V10 (638 pairs, 19 programs), k={k} of 11 inputs", "AUROC (mean over draws)",
        f"auroc_summary.subset_oracle_labels.sbg_v5.{k}.auroc.mean", None, regen=S28)
add("P28.single", "V10 CHANGED pairs detected by exactly one of the 11 protocol inputs", P28, EXPL, "V10 CHANGED pairs (319 pairs)", "count of pairs",
    "changed_pairs_by_number_of_differing_inputs_of_11.1", None, regen=S28, note="Such pairs are labelled CHANGED only because of that single input; equivalence labels hold on the protocol inputs only.")
# 2.9 power
add("P29a", "Minimum detectable H4 effect at 80% power, analytic normal approximation from the observed bootstrap SE (conventional level)", P29, EXPL, "V10 H4 (319 matched sets, 19 programs)", "minimum detectable paired AUROC delta",
    "M1_analytic_normal.alpha_0.05.mde_power80", None, regen=S29)
add("P29b", "Minimum detectable H4 effect at 80% power at the Holm worst-case level (six hypotheses)", P29, EXPL, "V10 H4", "minimum detectable paired AUROC delta",
    "M1_analytic_normal.alpha_0.05_over_6_holm_worst_case.mde_power80", None, regen=S29)
add("P29c", "Bootstrap standard error of the observed H4 delta", P29, EXPL, "V10 H4", "standard error", "bootstrap_se_of_delta", None, regen=S29,
    note="Frozen H4 delta and raw / Holm p-values: claims A8, A8p, A8h. Not an equivalence test.")
add("P29d", "Effect size excluded by the observed H4 95% interval (upper side)", P29, EXPL, "V10 H4", "paired AUROC delta", "observed_interval_exclusions.excludes_true_delta_ge", None, regen=S29,
    note="Descriptive percentile interval, no pre-declared margin. The dev and validation H4 values are inside the interval.")
add("P29e", "Effect size excluded by the observed H4 interval at the Holm worst-case level (upper side)", P29, EXPL, "V10 H4", "paired AUROC delta", "observed_interval_exclusions.holm_level_excludes_true_delta_ge", None, regen=S29,
    note="At the Holm level only large effects are excluded, which is weaker than the statement in A8 and the README that the interval leaves a band of effects open.")
# 2.10 runtime
add("P210a", "Runtime scaling of the temporal extractor in call count L: log-log exponent (synthetic grid)", P210F, EXPL, "synthetic grid (19 cells above 0.05 s)", "fitted exponent on L",
    "synthetic_extractor_only.A_lnt=a+b*lnL+c*lnU.exp_L", None, regen=S210, note="Real sampled programs give a similar exponent (claim P210k). Timings are load-sensitive; ratios are the robust part.")
add("P210b", "Runtime scaling of the temporal extractor in function count U: log-log exponent (synthetic grid)", P210F, EXPL, "synthetic grid (19 cells above 0.05 s)", "fitted exponent on U",
    "synthetic_extractor_only.A_lnt=a+b*lnL+c*lnU.exp_U", None, regen=S210)
add("P210k", "Runtime scaling of the temporal extractor in call count L: exponent on real sampled programs", P210F, EXPL, "real sampled programs (8 points)", "fitted exponent on L",
    "real_programs_extractor_only.A_lnt=a+b*lnL+c*lnU.exp_L", None, regen=S210)
add("P210c", "ds_hash_table cold-import state: distinct traced functions U (standalone process, `random` not yet imported)", P210M, EXPL, "published/test ds_hash_table, cold", "function count U",
    "results.0.U", None, regen=S210, note="importlib frames from the lazy import of `random` enter the call trace.")
add("P210d", "ds_hash_table cold-import state: call count L", P210M, EXPL, "published/test ds_hash_table, cold", "call count L", "results.0.L", None, regen=S210)
add("P210e", "ds_hash_table warm-import state: distinct traced functions U (`random` already imported)", P210X, EXPL, "published/test ds_hash_table, warm", "function count U",
    "results.3.U", None, regen=S210)
add("P210f", "ds_hash_table warm-import state: call count L", P210X, EXPL, "published/test ds_hash_table, warm", "call count L", "results.3.L", None, regen=S210)
add("P210g", "Recorded frozen statistics for the ds_hash_table base program: function count U (consistent with a cold trace)", P210M, EXPL, "published/test ds_hash_table base, frozen record", "function count U",
    "results.0.rec_U", None, regen=S210)
add("P210h", "Recorded frozen statistics for the ds_hash_table base program: call count L", P210M, EXPL, "published/test ds_hash_table base, frozen record", "call count L", "results.0.rec_L", None, regen=S210)
add("P210i", "Warm ds_hash_table variant, temporal extraction only: seconds on CPython `3.11`", P210X, EXPL, "ds_hash_table sp-1_s0 variant, warm, loaded machine", "seconds (load-inflated)",
    "results.4.t_extract_s", None, regen=S210, note="Order of magnitude of the documented per-variant figure.")
add("P210j", "Warm ds_hash_table variant, temporal extraction only: seconds on CPython `3.13`", P210X, EXPL, "ds_hash_table sp-1_s0 variant, warm, loaded machine", "seconds (load-inflated)",
    "results.8.t_extract_s", None, regen=S210, note="Slower than the older interpreter on the same program.")
# input-aliasing limitation on frozen artifacts and Gate 0 reproduction
P211 = "artifacts/readiness/P2_11_repro_compare.json"
P212 = "artifacts/readiness/P2_12_repro_auroc.json"
S212 = "experiments/readiness/p2_12_repro_auroc.py"
add("AL1", "Frozen-code limitation: current frozen-hash code does not reproduce the output_free_v6 pair file because the artifact predates the October 2026 input-aliasing fix; the pre-fix code (commit dc09fe40) reproduces all 378 evaluated pairs",
    P212, "FROZEN-CODE-LIMITATION", "output_free_v6 test, pre-fix code re-run on Mac (378 evaluated pairs)", "AUROC difference, re-run minus frozen (SBG V5)",
    "3.auroc.sbg_v5.diff", None, regen=S212,
    note="Value 0.0 for the pre-fix re-run. The post-fix re-run differs by the amount in claim AL1b. Event-count and score differences per pair come from experiments/readiness/p2_11_repro_compare.py (artifacts/readiness/P2_11_repro_compare.json). No frozen artifact was changed.")
add("AL1b", "Same comparison with the current frozen-hash (post-fix) code on output_free_v6: SBG V5 AUROC differs from the frozen value; 45 pairs differ in event count and in SBG V5 score", P212, "FROZEN-CODE-LIMITATION",
    "output_free_v6 test, post-fix code re-run on Mac", "AUROC difference, re-run minus frozen (SBG V5)", "2.auroc.sbg_v5.diff", None, regen=S212,
    supporting=[(P211, "comparisons.0.event_count_differing_pairs"), (P211, "comparisons.0.scores.sbg_v5.n_differing"),
                (P211, "comparisons.0.scores.sbg_v5.n"), (P211, "comparisons.0.scores.sbg_v5.max_abs_diff")],
    note="Caused by the input-aliasing defect: 45 of 378 evaluated pairs differ in event count and in SBG V5 score; the maximum absolute SBG V5 difference is 0.0020. Counts and maximum are cited as supporting values.")
P213 = "artifacts/readiness/ALIASING_IMPACT.json"
S213 = "experiments/readiness/p2_13_aliasing_impact.py"
add("AL3a", "Input-aliasing fix (commit d9d6380c): maximum per-pair SBG V5 score difference on V10 between the frozen file and a re-run with the fix reverted (zero: no V10 score changed)", P213, "EXPLORATORY", "V10 test (641 evaluated pairs), scratch re-run on Mac", "max abs per-pair difference, SBG V5",
    "datasets.0.frozen_vs_revert.max_abs_diff.sbg_v5", None, regen=S213, supporting=[(P213, "datasets.0.frozen_vs_revert.auroc.sbg_v5.a"), (P213, "datasets.0.frozen_vs_revert.auroc.sbg_v5.b"), (P213, "datasets.0.n_evaluated.common")],
    note="V10 artifacts were produced after the fix (2026-10-29/30), so this is a consistency check, not a correction.")
add("AL3b", "Input-aliasing fix: maximum per-pair SBG V5 score difference on V9c-val between the frozen file and a re-run with the fix reverted (zero)", P213, "EXPLORATORY", "V9c-val (434 evaluated pairs), scratch re-run on Mac", "max abs per-pair difference, SBG V5",
    "datasets.1.frozen_vs_revert.max_abs_diff.sbg_v5", None, regen=S213, supporting=[(P213, "datasets.1.frozen_vs_revert.auroc.sbg_v5.a"), (P213, "datasets.1.n_evaluated.common")])
add("AL3c", "Input-aliasing fix: QuixBugs canonical (v7) SBG V5 AUROC on the common evaluated pairs, frozen vs re-run with the fix reverted; the evaluated sets differ because of load-dependent 1 s trace timeouts", P213, "EXPLORATORY", "QuixBugs canonical v7 (151 common pairs), scratch re-run on Mac", "SBG V5 AUROC, re-run with fix reverted",
    "datasets.2.frozen_vs_revert.auroc.sbg_v5.b", None, regen=S213, supporting=[(P213, "datasets.2.frozen_vs_revert.auroc.sbg_v5.a"), (P213, "datasets.2.frozen_vs_fixed.auroc.sbg_v5.b"), (P213, "datasets.2.n_evaluated.common")],
    note="The original headline (claim Q1) stays in the main tables; below chance in every variant.")
add("AL3d", "Input-aliasing fix: BugsInPy v7 SBG V5 AUROC, re-run with the fix reverted (equal to the post-fix re-run); the frozen-vs-re-run differences are not caused by aliasing", P213, "EXPLORATORY", "BugsInPy v7 (147 pairs), scratch re-run on Mac", "SBG V5 AUROC, re-run with fix reverted",
    "datasets.4.frozen_vs_revert.auroc.sbg_v5.b", None, regen=S213, supporting=[(P213, "datasets.4.frozen_vs_revert.auroc.sbg_v5.a"), (P213, "datasets.4.fixed_vs_revert.max_abs_diff.sbg_v5")])
# restored negative results (readiness audit finding C2): older checked-in artifacts, original numbers
HN = "artifacts/final/HARD_NEGATIVE_V5_RESULTS.json"
RG = "artifacts/final/REGRESSION_V5_RESULTS.json"
LK = "artifacts/final/OUTPUT_ORACLE_LEAK_AUDIT.json"
NR = "experiments/final/hard_negative_evaluation.py, experiments/final/regression_evaluation.py, experiments/final/output_oracle_leak_audit.py (frozen evaluators, not re-run in readiness)"
add("N1a", "Hard negatives (12 pairs, canonical inputs): SBG V5 classifies 5 of 12 correctly at the pre-fixed threshold; the output-reading reference classifies all 12 (a ceiling that reads outputs, not an SBG result)", HN, "NEGATIVE", "hard negatives, 12 pairs, canonical inputs", "accuracy at tau* (SBG V5)",
    "regimes.canonical.metrics.sbg_v5_output_free.accuracy", None, regen=NR, supporting=[(HN, "regimes.canonical.metrics.output_reading_reference.accuracy"), (HN, "regimes.canonical.n_pairs"), (HN, "regimes.canonical.threshold_tau_star")],
    note="The threshold tau* provenance is unverified in the archive (see docs/current/THRESHOLD_PROVENANCE.md).")
add("N1b", "Hard negatives (12 pairs, declared inputs): SBG V5 accuracy at the pre-fixed threshold", HN, "NEGATIVE", "hard negatives, 12 pairs, declared inputs", "accuracy at tau* (SBG V5)",
    "regimes.declared.metrics.sbg_v5_output_free.accuracy", None, regen=NR, supporting=[(HN, "regimes.declared.metrics.output_reading_reference.accuracy")])
add("N2", "Regression corpus (15 bug/fix pairs): SBG V5 detection rate; the output-reading reference reaches a higher rate (a ceiling that reads outputs)", RG, "NEGATIVE", "regression corpus, 15 pairs", "detection rate at tau* (SBG V5)",
    "all_pairs.sbg_v5_output_free.detection_rate", "all_pairs.sbg_v5_output_free.detection_rate_95ci_wilson", regen=NR, supporting=[(RG, "all_pairs.sbg_v5_output_free.n_detected"), (RG, "all_pairs.output_reading_reference_full_behaviour.detection_rate"), (RG, "all_pairs.output_reading_reference_full_behaviour.n_detected"), (RG, "n_pairs")])
add("N3", "Silent bugs (9 regression pairs invisible to exception and volume shortcuts): SBG V5 detection rate", RG, "NEGATIVE", "silent-bug subset, 9 pairs", "detection rate at tau* (SBG V5)",
    "silent_bugs_only.sbg_v5_output_free.detection_rate", "silent_bugs_only.sbg_v5_output_free.detection_rate_95ci_wilson", regen=NR, supporting=[(RG, "silent_bugs_only.sbg_v5_output_free.n_detected"), (RG, "silent_bugs_only.output_reading_reference.n_detected")])
add("N4", "Published-protocol entry discovery selected a self-test driver in most base programs, so the published protocol violated the output-free constraint (static audit)", LK, "NEGATIVE", "64 base programs", "programs whose traced entry is a self-test driver",
    "corpus_summary.n_entry_is_self_test_driver", None, regen=NR, supporting=[(LK, "corpus_summary.n_programs"), (LK, "corpus_summary.total_assert_statements_traced"), (LK, "corpus_summary.fraction_leaking")])
add("N5", "Published protocol, pooled SBG V5 AUROC over the 643 evaluated test pairs (frozen file)", "artifacts/readiness/P2_12_repro_auroc.json", "NEGATIVE", "published test, 643 evaluated pairs", "AUROC (SBG V5)",
    "0.auroc.sbg_v5.frozen", None, regen="experiments/readiness/p2_12_repro_auroc.py", note="No CI is stored with this recomputation; the older report quoted an interval that is not reproduced here.")
add("N6", "output_free_v6 protocol, pooled SBG V5 AUROC over the 378 evaluated test pairs (frozen file): at chance", "artifacts/readiness/P2_12_repro_auroc.json", "NEGATIVE", "output_free_v6 test, 378 evaluated pairs", "AUROC (SBG V5)",
    "2.auroc.sbg_v5.frozen", None, regen="experiments/readiness/p2_12_repro_auroc.py")
# Phase 5 (real-bug experiments, EXPLORATORY)
P5R = "artifacts/readiness/P5_RERUN_COMPARE.json"
P5S = "artifacts/readiness/P5_SUBSET.json"
QK = "datasets.QuixBugs canonical v7 (headline)"
BK = "datasets.BugsInPy v7 (headline)"
add("P5a", "QuixBugs canonical v7 re-run on the Mac (CPython 3.13.5, loaded machine): SBG V5 AUROC on the re-run's own evaluated set (151 pairs, one fewer than the frozen 152 because of a load-dependent trace timeout); the frozen headline Q1 stays in the main tables", P5R, "EXPLORATORY", "QuixBugs canonical v7, Mac re-run", "AUROC (SBG V5)",
    f"runs.mac_3.13.5.{QK}.rerun_own_set.auroc", None, regen="experiments/readiness/p5_rerun_compare.py",
    supporting=[(P5R, f"runs.mac_3.13.5.{QK}.frozen_own_set.auroc"), (P5R, f"runs.mac_3.13.5.{QK}.frozen_common.auroc"), (P5R, f"runs.mac_3.13.5.{QK}.evaluated_rerun"), (P5R, f"runs.mac_3.13.5.{QK}.evaluated_frozen")],
    note="Below 0.5 in every re-run variant; the evaluated set differs from the frozen set. Not a replacement for Q1.")
add("P5b", "QuixBugs canonical v7 re-run in the arm64 container (CPython 3.13.18): SBG V5 AUROC on the re-run's own evaluated set", P5R, "EXPLORATORY", "QuixBugs canonical v7, container re-run", "AUROC (SBG V5)",
    f"runs.container_3.13.18.{QK}.rerun_own_set.auroc", None, regen="experiments/readiness/p5_rerun_compare.py", supporting=[(P5R, f"runs.container_3.13.18.{QK}.evaluated_rerun")])
add("P5c", "BugsInPy v7 re-run on the Mac (3.13.5) reproduces the frozen SBG V5 AUROC; the container re-run (3.13.18) gives the same value", P5R, "EXPLORATORY", "BugsInPy v7, 147 pairs, Mac re-run", "AUROC (SBG V5)",
    f"runs.mac_3.13.5.{BK}.rerun_own_set.auroc", None, regen="experiments/readiness/p5_rerun_compare.py", supporting=[(P5R, f"runs.container_3.13.18.{BK}.rerun_own_set.auroc"), (P5R, f"runs.mac_3.13.5.{BK}.frozen_own_set.auroc")])
add("P5d", "QuixBugs, subset of buggy/fixed pairs on which the protocol inputs expose an output difference (8 buggy programs): SBG V5 AUROC; EXPLORATORY, adopted reading is the least favourable to SBG, very small subset", P5S, "EXPLORATORY", "QuixBugs, exposed subset (8 positive pairs) against all negatives", "AUROC (SBG V5)",
    "datasets.quixbugs.adopted_reading.exposed_sbg_v5.auroc", "datasets.quixbugs.adopted_reading.exposed_sbg_v5.ci95", regen="experiments/readiness/p5_subset.py",
    supporting=[(P5S, "datasets.quixbugs.adopted_reading.exposed_sbg_v5.n_pos"), (P5S, "datasets.quixbugs.adopted_reading.complement_sbg_v5.auroc")],
    note="Harness-change disclosure: this partitions frozen pairs by an execution-based exposure definition chosen before any subset AUROC was computed; exposure is related to trace differences, so this is not an estimate of performance on all bugs and must not be read as bug detection. The complement is below 0.5.")
add("P5e", "BugsInPy, subset exposed by the protocol inputs (2 positive pairs): SBG V5 AUROC; EXPLORATORY, uninformative interval", P5S, "EXPLORATORY", "BugsInPy, exposed subset (2 positive pairs)", "AUROC (SBG V5)",
    "datasets.bugsinpy.adopted_reading.exposed_sbg_v5.auroc", "datasets.bugsinpy.adopted_reading.exposed_sbg_v5.ci95", regen="experiments/readiness/p5_subset.py",
    supporting=[(P5S, "datasets.bugsinpy.adopted_reading.exposed_sbg_v5.n_pos"), (P5S, "datasets.bugsinpy.adopted_reading.complement_sbg_v5.auroc")])
add("P5f", "QuixBugs: SBG V5 minus the best shortcut baseline (call count): negative", P5S, "EXPLORATORY", "QuixBugs canonical (152 pairs)", "paired AUROC difference",
    "datasets.quixbugs.sbg_v5_minus_best_shortcut.delta", None, regen="experiments/readiness/p5_subset.py", ci_paths=("datasets.quixbugs.sbg_v5_minus_best_shortcut.ci_lower", "datasets.quixbugs.sbg_v5_minus_best_shortcut.ci_upper"),
    supporting=[(P5S, "datasets.quixbugs.full.call_count.auroc")])
add("P5g", "BugsInPy: SBG V5 minus the best shortcut baseline (static AST edit distance): negative", P5S, "EXPLORATORY", "BugsInPy (147 pairs)", "paired AUROC difference",
    "datasets.bugsinpy.sbg_v5_minus_best_shortcut.delta", None, regen="experiments/readiness/p5_subset.py", ci_paths=("datasets.bugsinpy.sbg_v5_minus_best_shortcut.ci_lower", "datasets.bugsinpy.sbg_v5_minus_best_shortcut.ci_upper"),
    supporting=[(P5S, "datasets.bugsinpy.full.static_ast.auroc")])
P216 = "artifacts/readiness/P2_16_binary_indicator.json"
S216 = "experiments/readiness/p2_16_binary_indicator.py"
add("P216a", "V10: AUROC of the binary indicator 'SBG V5 score is greater than zero' (red-team follow-up): a large share of the V10 headline is carried by whether the trace changed at all", P216, "EXPLORATORY", "V10 (638 pairs, 19 programs)", "AUROC of 1[score>0]",
    "V10.binary_indicator_score_gt_0.auroc", "V10.binary_indicator_score_gt_0.ci", regen=S216, supporting=[(P216, "V10.sbg_v5_pooled_auroc")])
add("P216b", "V9c-val: AUROC of the binary indicator 'SBG V5 score is greater than zero'", P216, "EXPLORATORY", "V9c-val (432 pairs, 11 programs)", "AUROC of 1[score>0]",
    "V9c_val.binary_indicator_score_gt_0.auroc", "V9c_val.binary_indicator_score_gt_0.ci", regen=S216, supporting=[(P216, "V9c_val.sbg_v5_pooled_auroc")])
add("P216c", "V10: mean over programs of the within-program SBG V5 AUROC (19 programs with both classes)", P216, "EXPLORATORY", "V10", "mean within-program AUROC",
    "V10.mean_within_program_auroc.value", None, regen=S216)
add("P216d", "V9c-val: mean over programs of the within-program SBG V5 AUROC (11 programs with both classes)", P216, "EXPLORATORY", "V9c-val", "mean within-program AUROC",
    "V9c_val.mean_within_program_auroc.value", None, regen=S216)
P3F = "artifacts/readiness/P3F_v10_container.json"
add("P3F", "V10 re-extracted in the arm64 container (CPython 3.13.18, PYTHONHASHSEED=0, the interpreter planned for the independent run) with unchanged frozen code: maximum absolute difference of any score field against the frozen pair file (zero: all fields identical on every evaluated pair)", P3F, "EXPLORATORY",
    "V10 test, 641 evaluated pairs, container re-run", "max abs per-pair score difference", "max_abs_diff_any_score", None, regen="experiments/readiness/p3f_v10_container_compare.py",
    supporting=[(P3F, "pooled_auroc_sbg_v5.frozen"), (P3F, "pooled_auroc_sbg_v5.container"), (P3F, "n_both_evaluated")],
    note="Re-run output kept in artifacts/readiness/v10_container/; nothing under artifacts/final was overwritten.")
# close-out analyses 3a to 3e (EXPLORATORY)
P3A = "artifacts/readiness/P3_3a_trace_hash_baseline.json"; P3B = "artifacts/readiness/P3_3b_silent_exclusion.json"
P3C = "artifacts/readiness/P3_3c_dropped_pairs.json"; P3D = "artifacts/readiness/P3_3d_bootstrap_sim.json"; P3E = "artifacts/readiness/P3_quixbugs_rule.json"
add("P3a1", "Trace-hash inequality baseline (base and variant event-sequence hashes differ) on V10: AUROC, below the binary score>0 indicator and SBG V5", P3A, "EXPLORATORY", "V10 (638 pairs, 19 programs)", "AUROC of 1[trace hash differs]",
    "V10.trace_hash_inequality.auroc", "V10.trace_hash_inequality.ci", regen="experiments/readiness/p3_3a_trace_hash.py", supporting=[(P3A, "V10.trace_hash_inequality.frac_differs_CHANGED"), (P3A, "V10.trace_hash_inequality.frac_differs_EQUIVALENT")],
    note="The hash differs on almost every CHANGED pair and also on about half of EQUIVALENT pairs.")
add("P3a2", "Trace-hash inequality baseline on V9c-val: AUROC", P3A, "EXPLORATORY", "V9c-val (432 pairs, 11 programs)", "AUROC of 1[trace hash differs]",
    "V9c_val.trace_hash_inequality.auroc", "V9c_val.trace_hash_inequality.ci", regen="experiments/readiness/p3_3a_trace_hash.py")
add("P3b1", "V9c-val: CHANGED pairs with no output difference on any of the 11 protocol inputs (output-silent CHANGED class)", P3B, "EXPLORATORY", "V9c-val CHANGED pairs (216)", "count of output-silent CHANGED pairs",
    "V9c_val.n_output_silent_changed", None, regen="experiments/readiness/p3_3b_silent_exclusion.py", note="Roughly three in ten V9c-val CHANGED pairs; labels there are assigned by transformation family.")
add("P3b2", "V9c-val SBG V5 AUROC after dropping the output-silent CHANGED pairs; the pooled value with all pairs (claim A2) is adopted as the less favourable reading", P3B, "EXPLORATORY", "V9c-val without output-silent CHANGED pairs (365 pairs)", "AUROC (SBG V5)",
    "V9c_val.A_drop_silent.auroc", "V9c_val.A_drop_silent.ci", regen="experiments/readiness/p3_3b_silent_exclusion.py", supporting=[(P3B, "V9c_val.B_drop_sets.auroc")])
add("P3c1", "V10 headline when the 3 dropped non-terminating CHANGED pairs and their matched partners are restored with the lowest possible score (worst case)", P3C, "EXPLORATORY", "V10, 644 pairs", "AUROC (SBG V5), worst-case bound",
    "worst_case_below_all.auroc", "worst_case_below_all.ci", regen="experiments/readiness/p3_3c_dropped_pairs.py", supporting=[(P3C, "best_case_above_all.auroc")], note="Bounds, not estimates: a non-terminating variant has no score.")
add("P3d1", "Simulated null: share of 95% program-cluster bootstrap intervals that exclude 0.5 with 19 clusters and the V10 score structure (nominal 5 percent): the interval is anticonservative", P3D, "EXPLORATORY", "simulation, 19 clusters", "Type I error",
    "cells.0.p_ci_excludes_0.5", None, regen="experiments/readiness/p3_3d_bootstrap_sim.py", supporting=[(P3D, "cells.0.coverage_of_true_auroc"), (P3D, "cells.0.mc_se_excl")], note="Parametric simulation; heterogeneity parameters are assumptions documented in the script.")
add("P3d2", "Simulated null with 11 clusters and the V9c-val score structure: share of 95% intervals that exclude 0.5 (nominal 5 percent)", P3D, "EXPLORATORY", "simulation, 11 clusters", "Type I error",
    "cells.5.p_ci_excludes_0.5", None, regen="experiments/readiness/p3_3d_bootstrap_sim.py", supporting=[(P3D, "cells.5.coverage_of_true_auroc")])
add("P3e1", "QuixBugs canonical-input SBG V5 AUROC (primary under the stated rule); the declared-input value is always reported alongside (claim P3e2)", P3E, "NEGATIVE", "QuixBugs canonical (152 pairs, 40 programs)", "AUROC (SBG V5)",
    "canonical.sbg_v5.auroc", "canonical.sbg_v5.ci", regen="experiments/readiness/p3_3e_quixbugs_rule.py", supporting=[(P3E, "canonical.pairs_evaluated")])
add("P3e2", "QuixBugs declared-input SBG V5 AUROC, reported alongside the canonical value; only 99 of 152 pairs are evaluated under declared inputs", P3E, "EXPLORATORY", "QuixBugs declared (99 evaluated of 152)", "AUROC (SBG V5)",
    "declared.sbg_v5.auroc", "declared.sbg_v5.ci", regen="experiments/readiness/p3_3e_quixbugs_rule.py", supporting=[(P3E, "declared.pairs_evaluated"), (P3E, "declared.pairs_total")],
    note="Rule: canonical (primary) and declared (alongside), always together with the evaluated-pair counts.")
add("LV1", "Label validity: an AI-assisted blind audit (not an independent human audit) of 60 independent-set pairs found the oracle labels unreliable for that set (10 disagreements as provided by the owner; result files pending), so the independent set is built and preregistered but not scored", "reports/readiness/P4_LABEL_AUDIT_REPORT.md", "QUALITATIVE", "independent set, 60-pair audit sample", "label agreement (not a numeric ledger value)",
    None, None, regen=None, repro="PENDING",
    note="Figures are as stated by the owner; the auditor result CSV, key and labels were not available in the repository when this was written. 19 rows are PENDING HUMAN REVIEW.")
P5B = "artifacts/readiness/P5B_V10_LABEL_COVERAGE.json"
add("VC1", "V10 label coverage (report only): CHANGED pairs whose whole difference lies in a function the oracle never calls (zero: each V10 program defines one function, which is the oracle entry)", P5B, "EXPLORATORY", "V10, 322 CHANGED pairs, 19 programs", "count of CHANGED pairs with the change entirely outside the exercised functions",
    "totals.class_counts_CHANGED.OUTSIDE_ALL", None, regen="experiments/readiness/p5b_v10_label_coverage.py", supporting=[(P5B, "totals.n_public_total"), (P5B, "totals.n_exercised_public_total"), (P5B, "totals.class_counts_EQUIVALENT.OUTSIDE_ALL")],
    note="Function-level coverage is uninformative with one function per program; statement coverage of the base programs is partial (see V10_LABEL_COVERAGE.md). No label was changed.")
add("VC2", "V10 label coverage: CHANGED pairs with at least one differing helper that the traced run never calls (each also has an exercised differing unit)", P5B, "EXPLORATORY", "V10, 322 CHANGED pairs", "count of CHANGED pairs",
    "totals.any_outside_CHANGED", None, regen="experiments/readiness/p5b_v10_label_coverage.py", supporting=[(P5B, "totals.any_outside_EQUIVALENT")])
P215 = "artifacts/readiness/P2_15_gap_runs.json"
add("AL2", "Published-protocol reproduction does NOT match the frozen pair file on any tested interpreter, seed or host: 113 of 643 evaluated pairs differ in SBG V5 score even on CPython 3.13.15 (the frozen run's interpreter); cause only partly found. Gate 0 closed as PASS WITH DISCLOSED DEVIATION (tolerance chosen after seeing the data)",
    P215, "FROZEN-CODE-LIMITATION", "published test, 643 evaluated pairs, container re-run CPython 3.13.15", "SBG V5 pooled AUROC, re-run (frozen value is in the supporting values)",
    "runs.ctr_py31315_seed0.auroc.sbg_v5", None, regen="experiments/readiness/p2_15_gap_runs.py",
    supporting=[(P215, "runs.frozen.auroc.sbg_v5"), (P215, "pairwise.frozen__vs__ctr_py31315_seed0.n_differing.sbg_v5"),
                (P215, "pairwise.frozen__vs__ctr_py31315_seed0.n"), (P215, "pairwise.frozen__vs__ctr_py31315_seed0.event_count_differing_pairs"),
                (P215, "summary_vs_frozen.max_abs_per_pair_score_diff"), (P215, "summary_vs_frozen.max_abs_pooled_auroc_diff"),
                (P215, "summary_vs_frozen.closing_tolerance_chosen_after_seeing_data.per_pair_abs_diff"), (P215, "summary_vs_frozen.closing_tolerance_chosen_after_seeing_data.pooled_auroc_abs_diff")],
    note="Explained: res_object_pool (interpreter patch version; 3.13.5 differs, 3.13.15 and 3.13.18 reproduce frozen). Not explained: ds_hash_table (depends on PYTHONHASHSEED and patch version; no tested combination matches frozen), file_config_parser (call-level score only) and two single pairs. "
         "Two seed-0 runs on the same machine are byte-identical. The largest per-pair score difference against frozen over six re-runs is 0.0432 (sbg_state, seed 1) and pooled AUROC differs by at most 0.0005. The closing tolerance (0.05 per pair, 0.001 pooled AUROC; all cited as supporting values) was set after seeing these numbers. See reports/readiness/PUBLISHED_PROTOCOL_GAP.md.")
# 2.7 multiplicity
i_rf = tix("2.1/V10/RF_EX_tuned")
add("P71a", "Raw bootstrap p-value of the V10 SBG V5 minus random-forest gap (R2)", P27, EXPL, "V10", "raw p", f"tests.{i_rf}.p_raw", None, regen=S27, note="Bootstrap p has a floor near one in a thousand.")
add("P71b", "Holm-adjusted p-value of the V10 SBG V5 minus random-forest gap over the baseline-comparison family: not significant", P27, EXPL, "V10", "Holm-adjusted p (family)",
    f"tests.{i_rf}.p_holm_family", None, regen=S27, note="Corrected verdict differs from the raw verdict (raw: interval excludes zero).")
add("P71q", "Holm-adjusted p-value of the same V10 gap when Holm is applied within the V10 baselines only (secondary view): significant", P27, EXPL, "V10", "Holm-adjusted p (within dataset)",
    f"tests.{i_rf}.p_holm_family_dataset", None, regen=S27, note="Secondary view declared after the pooled family; shows the verdict depends on the family definition.")
add("P71c", "Benjamini-Hochberg-adjusted p-value of the same gap: significant", P27, EXPL, "V10", "BH-adjusted p (family)", f"tests.{i_rf}.p_bh_family", None, regen=S27)
add("P71d", "Holm-adjusted p-value of the V9c-val SBG V5 minus random-forest gap: significant", P27, EXPL, "V9c-val", "Holm-adjusted p (family)",
    f"tests.{tix('2.1/V9c-val/RF_EX_tuned')}.p_holm_family", None, regen=S27)
add("P71e", "Globally Holm-adjusted p-value of the V9c-val output-differential minus SBG V5 comparison: not significant under the all-exploratory correction", P27, EXPL, "V9c-val", "Holm-adjusted p (global)",
    f"tests.{tix('2.2/V9c-val/out_diff')}.p_holm_global", None, regen=S27)
add("P71f", "Number of exploratory tests with a p-value corrected together in the global family", P27, EXPL, "Phase 2 exploratory tests", "count of tests",
    f"summary.GLOBAL.m", None, regen=S27)
add("P71g", "Baseline-comparison family: number of tests", P27, EXPL, "P2_1 baselines (11 baselines, 2 datasets)", "count of tests", f"summary.{fam_key('F2.1')}.m", None, regen=S27)
add("P71h", "Baseline-comparison family: tests significant on the raw p-value", P27, EXPL, "P2_1 baselines", "count of tests", f"summary.{fam_key('F2.1')}.raw_significant", None, regen=S27)
add("P71i", "Baseline-comparison family: tests significant after Holm", P27, EXPL, "P2_1 baselines", "count of tests", f"summary.{fam_key('F2.1')}.holm_significant", None, regen=S27,
    note="Four verdicts change from significant to not significant under Holm (listed in the P2_7 table); none changes under Benjamini-Hochberg.")
add("P71j", "Ablation family: tests significant on the raw p-value", P27, EXPL, "P2_3 ablation (6 configurations, 2 datasets)", "count of tests", f"summary.{fam_key('F2.3')}.raw_significant", None, regen=S27,
    note="p-values re-derived by re-running the frozen paired bootstrap; deltas and intervals asserted equal to the stored P2_3 values.")
add("P71k", "Ablation family: tests significant after Holm", P27, EXPL, "P2_3 ablation", "count of tests", f"summary.{fam_key('F2.3')}.holm_significant", None, regen=S27,
    note="On V9c-val the temporal-component removal and state-component removal lose significance after Holm.")
i_t = tix("2.3/V9c-val/loo_drop_temporal(v3+state)")
add("P71l", "Ablation V9c-val, drop temporal minus full SBG V5: raw p-value (interval just above zero)", P27, EXPL, "V9c-val", "raw p", f"tests.{i_t}.p_raw", None, regen=S27)
add("P71m", "Ablation V9c-val, drop temporal minus full SBG V5: Holm-adjusted p-value (not significant)", P27, EXPL, "V9c-val", "Holm-adjusted p (family)", f"tests.{i_t}.p_holm_family", None, regen=S27)
i_s = tix("2.3/V10/single_state")
add("P71n", "Ablation V10, state component alone minus full SBG V5 (survives Holm)", P27, EXPL, "V10", "paired AUROC delta", f"tests.{i_s}.delta", f"tests.{i_s}.ci", regen=S27,
    note="State alone is nominally above the full score on V10 and remains significant after Holm over the ablation family; not significant on V9c-val. Weights are unchanged and no refit is implied.")
add("P71o", "Ablation V10, state component alone minus full SBG V5: Holm-adjusted p-value", P27, EXPL, "V10", "Holm-adjusted p (family)", f"tests.{i_s}.p_holm_family", None, regen=S27)
add("P71p", "Edit-size AUROC stratification noise-floor flags and AUROC-versus-inputs confidence-interval screens: number of CI-versus-chance comparisons left UNCORRECTED (no p-value stored)", P27, EXPL,
    "P2_8 draw-configurations", "count of comparisons", f"uncorrected_families.1.n_comparisons", None, regen=S27,
    note="UNCORRECTED: only per-draw confidence intervals are stored. An approximate normal screen from the stored intervals (labelled approximate in the P2_7 artifact) clears a Bonferroni threshold for every configuration.")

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
        if c["status"] in ("NOT_FOUND", "WITHDRAWN"):
            repro = "NOT_REPRODUCED"
        if c["status"] in ("FROZEN", "NEGATIVE") and (c["regen"] is None or c["regen"] == RB):
            note += " regen_script re-reads the frozen artifact into the ledger only; the frozen evaluator was not re-run in the readiness work (audit F2)."
        out.append({
            "id": c["id"], "text": c["text"], "value": value, "ci": ci, "dataset": c["dataset"],
            "metric": c["metric"], "status": c["status"], "source": c["source"],
            "json_path": c["vpath"], "ci_json_path": c["cipath"], "sha256": sha(c["source"]),
            "regen_script": c["regen"] or RB, "reproduction_status": repro, "audit_file": audit, "note": note.strip(),
            **({"supporting": [{"source": sp, "json_path": jp, "value": resolve(load(sp), jp), "sha256": sha(sp)}
                               for sp, jp in c["supporting"]]} if c.get("supporting") else {})})
    return relabel(out)


REGEN_SOURCES = {  # sources regenerated by the independent auditor (reports/readiness/AUDIT_LEDGER.md) to identical values
    "artifacts/readiness/P2_1_baselines.json", "artifacts/readiness/P2_2_output_diff.json", "artifacts/readiness/P2_3_COMPONENT_ABLATION.json",
    "artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json", "artifacts/readiness/P2_5_EDIT_SIZE.json", "artifacts/readiness/P2_6_LOPO.json",
    "artifacts/readiness/P2_7_multiplicity.json", "artifacts/readiness/P2_9_POWER.json", "artifacts/readiness/P2_12_repro_auroc.json"}
OVERRIDE = {"Q1": "REGENERATED_WITH_DEVIATION", "BP1": "REGENERATED_IDENTICAL"}   # Phase 5 re-runs (P5_RERUN_COMPARE.json): QuixBugs 0.3846/0.3810 vs frozen 0.3877; BugsInPy 0.4099 identical


def relabel(out):
    """Close-out vocabulary: AUDIT_REDERIVED (frozen number re-derived by the audit), REGENERATED_IDENTICAL (re-run from the script to an
    identical value), REGENERATED_WITH_DEVIATION (re-run, value differs within the stated tolerance), NOT_REGENERATED (no independent
    re-run recorded; this does not mean a re-run failed). PENDING_GATE0 no longer exists: Gate 0 is closed."""
    for c in out:
        rs = c["reproduction_status"]
        if c["id"] in OVERRIDE:
            c["reproduction_status"] = OVERRIDE[c["id"]]
        elif rs == "PENDING_GATE0":
            c["reproduction_status"] = "NOT_REGENERATED"
        elif rs == "NOT_REPRODUCED":
            c["reproduction_status"] = "REGENERATED_IDENTICAL" if (c["source"] in REGEN_SOURCES and c["status"] in ("EXPLORATORY", "FROZEN-CODE-LIMITATION", "QUALITATIVE")) else "NOT_REGENERATED"
    return out


def md(claims):
    L = ["# CLAIMS ledger", "",
         "Generated from `claims.yaml` by `experiments/readiness/build_claims.py`. Do not edit by hand.",
         "Every number is read from the cited artifact; NOT_FOUND means no computed artifact contains it.",
         "Negative results stay in this main table. `reproduction_status`: (PENDING_GATE0 no longer used; Gate 0 is closed);",
         "AUDIT_REDERIVED = point value among the numbers re-derived (claim AUD1) in `INCREMENTAL_CONTRIBUTION_ANALYSIS_main.json` (S1_verification); REGENERATED_IDENTICAL = re-run from the script to an identical value by the independent audit; REGENERATED_WITH_DEVIATION = re-run, value differs (see the note); NOT_REGENERATED = no independent re-run recorded (this does NOT mean a re-run failed).", "",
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
