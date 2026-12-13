"""Stdlib-only predictor for the exported random forests (Phase 4 amendment 1).  No numpy, no scikit-learn.

Mirrors scikit-learn (RandomForestClassifier.predict_proba): features are cast to float32 (as sklearn does), a node sends x to the left child iff
x_f32 <= threshold (float64), each tree returns the class-1 fraction of its leaf, and the forest averages the trees (sum in tree order, then divide by the count).
"""
from __future__ import annotations

import struct


def f32(x: float) -> float:
    return struct.unpack("f", struct.pack("f", float(x)))[0]


def tree_p1(tree: dict, x32: list) -> float:
    left, right, feat, thr, p1 = tree["left"], tree["right"], tree["feature"], tree["threshold"], tree["p1"]
    i = 0
    while left[i] != -1:
        i = left[i] if x32[feat[i]] <= thr[i] else right[i]
    return p1[i]


def forest_p1(forest: dict, x: list) -> float:
    x32 = [f32(v) for v in x]
    acc = 0.0
    for t in forest["trees"]:
        acc += tree_p1(t, x32)
    return acc / len(forest["trees"])
