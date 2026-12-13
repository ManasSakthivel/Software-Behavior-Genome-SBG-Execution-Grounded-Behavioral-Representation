# Rules for every subagent (copy of the master-prompt rules that apply)
- Repo: /Users/manassakthivel/Desktop/SBGFINAL/sbg, branch ieee-access-readiness. Do NOT run git commit/push/checkout/stash/reset; the lead commits. Write only the files in your assigned ownership list.
- Frozen, read-only: everything in EXPERIMENT_MANIFEST_V4.json (18 SHA-256 hashes, reports/readiness/hashes_start.json), artifacts/final/*.json frozen files, sbg/, benchmark/ (existing files), experiments/final/extraction.py, evaluate_v9.py, evaluate_v10.py, fit_weights.py. Do not edit sbg/ at all. New files may be created in new directories.
- Never tune, filter, re-threshold, re-split or change a harness to improve a number. Report what comes out, including losses to baselines. Original negative results stay in main tables (QuixBugs 0.388, BugsInPy 0.410, V8 0.694 vs reversed edit 0.876, H4 null). Repaired/post-hoc numbers are labelled EXPLORATORY with a harness-change disclosure.
- Every number in any document must come from a script reading an artifact. State script and artifact path next to each number.
- Forbidden claims (never write them as claims): first/novel/unique; gain beyond execution statistics; null = equivalence; real-bug detection; independent-software generalisation; V6 superiority; developer productivity; COBOL or other-language results; output-differential superiority; "recovery"; "ready for submission"; "validated".
- Never write the VM password (vm.txt) anywhere. Do not use the VM unless your task says so. Podman only, never Docker. No sudo. Do not delete files (move to archive/). Never force-push.
- Do not edit README.md, CLAIMS.md, claims.yaml, scripts/check_claims.py, experiments/final/consistency_check.py (the lead owns the ledger). Report numbers that should become ledger entries in your final message.
- Heavy runs: Mac native with /Users/manassakthivel/.pyenv/versions/3.13.5/bin/python3.13 (stdlib only, PYTHONHASHSEED=0) in a scratch copy (git archive HEAD into the scratchpad dir), or the arm64 container image localhost/sbg-repro:local, or docker.io/library/python:3.13.15-slim via podman. Record interpreter build string and image digest with every result. System python3 is Apple 3.9.6 (do not use for results). Background long jobs with nohup and < /dev/null; do not use setsid (absent on macOS); no foreground sleep over a few seconds.
- Ambiguity in a result's interpretation: report both readings, adopt the one less favourable to SBG.
- Final message: list files written, key results with artifact paths, anything blocked, anything a human must do.

## Close-out run additions (2026-12-14)
- Do NOT add any attribution trailer (no co-author, session or tool-credit lines) to anything; agents do not commit anyway.
- Never write the VM host name, domain, user@host strings, IP addresses, SSH key paths or the password anywhere. Describe the VM by spec only: "IBM Z (s390x) Linux VM, 1 vCPU, 1.7 GB RAM, 232 GB disk, RHEL 9.9, Podman 5.8.2". Do not use the VM at all in this run.
- The branch history was rewritten on 2026-12-14 (hashes of the 20 branch-only commits changed; `main` untouched). Do not run git commands that write.
- Never commit a PDF of a paywalled paper.
- Do NOT move, rename or edit anything referenced by a frozen manifest, hash record, Makefile target or test path; if a move would break a check, describe it instead and report it.
- Vocabulary for ledger-ready numbers: report candidates as (id suggestion, text, artifact path, json key, script); the lead adds them.
