# Decisions log (unattended final run, 2026-12-13)
The lead was away; where a question would have been asked, a pre-made decision (D1-D9) was applied and is logged here.

| ID | Decision applied | Why | Alternatives not taken |
|---|---|---|---|
| D1 | Gate 0 closed as PASS WITH DISCLOSED DEVIATION. Cause search finished (repeat-run, 3 hash seeds, 3.13.18 and 3.13.15 containers, random-import test) in PUBLISHED_PROTOCOL_GAP.md. | The patch version explains only `res_object_pool`. `ds_hash_table`, `file_config_parser` (call-level score) and two single pairs remain unexplained on every tested interpreter, including 3.13.15. D1's conditional "if the patch version explains the differences" is therefore not met. D1 also says the frozen run used 3.13.5; the lockfile header and docs say 3.13.15 and 3.13.15 was tested, so that premise was NOT adopted. | Declaring the cause found (not supported by the data). |
| D2 | ALIASING_IMPACT.json complete. V10 and V9c-val move by 0.0 (no pair changed), well inside the tolerance. No STOP. | Measured. | - |
| D3 | Numbers stay in the ledger with artifact path and key (`supporting` citation form added to check_claims.py). | Rule. | Deleting numbers (rejected). |
| D4 | CLAIM_DECISION.md written with the default framing, marked PENDING HUMAN SIGN-OFF. | See file. | - |
| D5 | Phase 4: preparation only; the single scoring run is not executed. | Irreversible run waits for the lead. | - |
| D6-D9 | Applied as stated in each phase report. Ambiguities: both readings reported, the less favourable to SBG adopted. | - | - |

Further entries are appended below as decisions arise.
