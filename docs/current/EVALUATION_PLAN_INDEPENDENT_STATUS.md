# Status of the independent-software evaluation plan (companion note, 2026-12-14)

The plan `docs/current/EVALUATION_PLAN_INDEPENDENT.md` is hash-frozen (its hash is in `benchmark/independent/FREEZE_MANIFEST.json` and the tag `independent-freeze-v2` points at it), so its body is not edited; this companion records the current status.

- **Status: NOT SCORED.** No SBG or baseline score exists on `benchmark/independent/`, and `artifacts/independent/` does not exist.
- **Labels found unreliable.** An AI-assisted blind audit (not an independent human audit) of 60 pairs found 10 disagreements with the oracle labels, 7 of them in the S2 EQUIVALENT stratum; the oracle exercises one entry function per program with 11 generic inputs. See `reports/readiness/P4_label_audit_sample.csv` and `reports/readiness/P4_LABEL_AUDIT_REPORT.md` (figures as provided by the owner; result files pending).
- **Condition for any future scoring.** Rebuilt labels and a disclosed plan amendment (dated, before scoring) are required first. The existing freeze tag and manifest describe the set as built; they do not authorise a scoring run on these labels.
- **Hash note.** Commit hashes on `main` changed on 2026-12-14 (messages scrubbed; trees identical). The freeze tags were re-pointed to the rewritten commits with the same tree; mapping in `reports/readiness/COMMIT_MAP_MAIN_SCRUB.csv`.
