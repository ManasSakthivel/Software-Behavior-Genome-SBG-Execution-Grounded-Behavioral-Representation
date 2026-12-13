#!/usr/bin/env python3
"""Phase 4 label-audit sample: seeded (42) stratified random sample of ~60 pairs for a SECOND PERSON to audit by reading the two files.

Strata (cells): S1 EQUIVALENT, S1 CHANGED, S2 EQUIVALENT, S2 CHANGED; target 15 per cell (a cell with fewer pairs gives all of them and the
shortfall goes to the other cells in order of size).  Inside a cell pairs are shuffled with random.Random(42) after sorting by pair_id and picked
round-robin over transformation types so every type present is covered.  human_label and notes are left EMPTY.
Writes reports/readiness/P4_label_audit_sample.csv.
"""
import collections
import csv
import json
import pathlib
import random

REPO = pathlib.Path(__file__).resolve().parents[2]
IND = REPO / "benchmark" / "independent"
TARGET, SEED = 15, 42


def main():
    pairs = [json.loads(l) for l in (IND / "pairs.jsonl").read_text().splitlines() if l.strip()]
    cells = collections.defaultdict(list)
    for p in sorted(pairs, key=lambda x: x["pair_id"]):
        cells[(p["stratum"], p["semantic_relation"])].append(p)
    quota = {k: min(TARGET, len(v)) for k, v in cells.items()}
    short = TARGET * 4 - sum(quota.values())
    for k in sorted(cells, key=lambda k: -len(cells[k])):
        extra = min(short, len(cells[k]) - quota[k])
        quota[k] += max(0, extra)
        short -= max(0, extra)
    rng = random.Random(SEED)
    out = []
    for k in sorted(cells):
        by_t = collections.defaultdict(list)
        for p in cells[k]:
            by_t[p["transformation_type"]].append(p)
        for v in by_t.values():
            rng.shuffle(v)
        order = sorted(by_t)
        rng.shuffle(order)
        picked = []
        while len(picked) < quota[k] and any(by_t.values()):
            for t in order:
                if by_t[t] and len(picked) < quota[k]:
                    picked.append(by_t[t].pop())
        out += picked
    rng.shuffle(out)
    with open(REPO / "reports/readiness/P4_label_audit_sample.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["pair_id", "stratum", "transformation_type", "base_path", "variant_path", "oracle_label", "human_label", "notes"])
        for p in out:
            w.writerow([p["pair_id"], p["stratum"], p["transformation_type"], p["base_path"], p["variant_path"], p["semantic_relation"], "", ""])
    print(len(out), {f"{k[0]}:{k[1]}": quota[k] for k in sorted(cells)})


if __name__ == "__main__":
    main()
