#!/usr/bin/env python3
"""P5 helper: write ROOT/P5_META.json (interpreter build string, image id/digest, HEAD sha, load stats from a 30 s uptime sampler log).
Usage: p5_meta.py ROOT INTERPRETER_LABEL START_EPOCH END_EPOCH LOADLOG [IMAGE_ID IMAGE_DIGEST] [PY_VERSION_STRING]"""
import json, pathlib, platform, sys
root, label, t0, t1, log = pathlib.Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
l1 = []; allts = [int(l.split()[0]) for l in pathlib.Path(log).read_text().splitlines() if l.split()]
for ln in pathlib.Path(log).read_text().splitlines():
    p = ln.split()
    if len(p) >= 2 and t0 <= int(p[0]) <= t1:
        try: l1.append(float(p[1].strip(",")))
        except ValueError: pass
meta = {"interpreter": label, "git_head": "f9a0b2ff27b88a4af4fac2e9231831f6c23a558a", "PYTHONHASHSEED": "0", "host": platform.platform(),
        "host_cores": 14, "start_epoch": t0, "end_epoch": t1, "wall_s": t1 - t0,
        "load_1min_samples": len(l1), "load_1min_min": min(l1, default=None), "load_1min_max": max(l1, default=None),
        "load_1min_mean": round(sum(l1) / len(l1), 2) if l1 else None, "load_sampler_first_epoch": min(allts), "load_sampler_last_epoch": max(allts), "loaded_note": "other agents' jobs ran concurrently; not an idle machine"}
if len(sys.argv) > 7: meta["image_id"], meta["image_digest"] = sys.argv[6], sys.argv[7]
if len(sys.argv) > 8: meta["python_version_string"] = sys.argv[8]
(root / "P5_META.json").write_text(json.dumps(meta, indent=1) + "\n")
