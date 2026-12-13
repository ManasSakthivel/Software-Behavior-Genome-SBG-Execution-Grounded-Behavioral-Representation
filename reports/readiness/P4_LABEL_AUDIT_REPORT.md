# Label audit of the independent set (AI-assisted blind audit)

**What this is.** An AI-assisted blind audit of 60 independent-set pairs (the audit sample in `reports/readiness/P4_label_audit_sample.csv`, seed 42), spot-checked by a human. **It is not an independent human audit.** The auditor is from the model family that helped build the pipeline, and some variants carry telltale text (for example comments or names that reveal a rewrite). The `human_glance` column is left as provided and the 19 rows marked CHECK are **PENDING HUMAN REVIEW**.

**Status of the evidence in this repository (read first).** The 60 label-free cases are committed in `reports/readiness/label_audit/blind_cases/` (60 base programs and 60 diffs, no labels). The auditor's result CSV, the key file and the auditor label file were **not available** when this report was written (the input folder named in the instructions did not exist and the files were not found on the machine). The figures below are therefore **as stated by the owner in the close-out instructions and have not been re-derived or verified here**; the oracle labels needed to re-check agreement are in `P4_label_audit_sample.csv`, but the auditor labels are not. Once the three missing files are placed in `reports/readiness/label_audit/` the counts should be recomputed by a script and this report regenerated.

## Method (as described)
1. A single AI auditor labelled each of the 60 pairs EQUIVALENT or CHANGED from the base program and the diff alone, without seeing the oracle label.
2. For the 10 disagreements, differential execution of base and variant was run to see which side was right.

## Result (as stated, unverified here)
- 50 of 60 labels agree; 10 disagree.
- By stratum, disagreements: S1 CHANGED 2 of 15; S1 EQUIVALENT 1 of 15; S2 EQUIVALENT 7 of 15; S2 CHANGED 0 of 15.
- Cases 5, 18, 26, 28, 44, 54 and 58 are labelled EQUIVALENT by the oracle but differ on valid inputs. Case 40 differs only by sorting the caller's list in place. Cases 48 and 49 differ only on an out-of-contract input.

## Root causes
- The oracle runs one entry function per program, so mutations or rewrites in other public functions are never exercised (see `reports/readiness/V10_LABEL_COVERAGE.md` for the same question on V10).
- Its 11 generic inputs often ignore type contracts and miss mutations (or exercise out-of-contract inputs).

## Decision and limitation
The independent set is built and preregistered but **not scored**. The labels are not reliable enough, especially for the S2 EQUIVALENT stratum (7 of 15 disagreements). Any future scoring requires rebuilt labels and a disclosed plan amendment first (see `docs/current/EVALUATION_PLAN_INDEPENDENT_STATUS.md`). This is stated as a limitation in `THREATS_TO_VALIDITY.md` (T-26), `CLAIM_DECISION.md` (section 4b) and the README.

## Pending human review
The 19 CHECK rows (human_glance column) remain open. This does not block any other task.
