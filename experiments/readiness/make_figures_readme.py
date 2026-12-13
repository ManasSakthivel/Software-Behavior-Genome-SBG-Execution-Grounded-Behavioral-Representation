#!/usr/bin/env python3
"""Writes the three README figures to docs/figures/readme_fig*.svg.

Standard library only (SVG is written directly; matplotlib is not required). No number is typed by hand: every plotted
value is read from an artifact at run time, and the source files are printed in each figure's <desc> element.

  readme_fig1_baselines.svg     AUROC with 95 % cluster-bootstrap CI per predictor (V10, V9c-val)
                                source: artifacts/readiness/P2_1_baselines.json
  readme_fig2_sensitivity.svg   headline AUROC against tie handling, exact-zero exclusion, binary score>0 indicator and the
                                tuned random forest (V10, V9c-val)
                                sources: artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json, P2_16_binary_indicator.json, P2_1_baselines.json
  readme_fig3_per_program.svg   per-program AUROC of SBG V5 on V10 (same population rule as load_v10 in p2_3_ablation.py)
                                sources: artifacts/final/pairs_v10_test_v6exp.jsonl, benchmark/datasets/v10_independent/pairs_test.jsonl

Usage: python3 experiments/readiness/make_figures_readme.py
"""
from __future__ import annotations

import collections
import json
import pathlib
from xml.sax.saxutils import escape

R = pathlib.Path(__file__).resolve().parents[2]
ART = R / "artifacts"
OUT = R / "docs" / "figures"

C_SBG, C_OTHER, C_RULE, C_TXT, C_GRID = "#1f5fa8", "#6b6b6b", "#c0392b", "#222222", "#d9d9d9"


def jl(p):
    with open(p) as f:
        return [json.loads(x) for x in f if x.strip()]


def auroc(scores, labels):
    """Pooled AUROC with ties counted 1/2 (same convention as the frozen evaluator)."""
    pos = [s for s, y in zip(scores, labels) if y == 1]
    neg = [s for s, y in zip(scores, labels) if y == 0]
    if not pos or not neg:
        return None
    neg_sorted = sorted(neg)
    import bisect
    tot = 0.0
    for p in pos:
        lo, hi = bisect.bisect_left(neg_sorted, p), bisect.bisect_right(neg_sorted, p)
        tot += lo + 0.5 * (hi - lo)
    return tot / (len(pos) * len(neg))


class Svg:
    def __init__(self, w, h, title, desc):
        self.w, self.h, self.parts = w, h, []
        self.head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" '
                     'aria-labelledby="t d" font-family="Helvetica, Arial, sans-serif">'
                     '<title id="t">%s</title><desc id="d">%s</desc><rect width="100%%" height="100%%" fill="#ffffff"/>'
                     % (w, h, w, h, escape(title), escape(desc)))

    def text(self, x, y, s, size=12, anchor="start", weight="normal", fill=C_TXT):
        self.parts.append('<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" font-weight="%s" fill="%s">%s</text>'
                          % (x, y, size, anchor, weight, fill, escape(s)))

    def line(self, x1, y1, x2, y2, stroke=C_TXT, width=1, dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>' % (x1, y1, x2, y2, stroke, width, d))

    def circle(self, x, y, r, fill):
        self.parts.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s"/>' % (x, y, r, fill))

    def render(self):
        return self.head + "".join(self.parts) + "</svg>\n"


def dotplot(svg, x0, y0, width, rows, title, xmin=0.3, xmax=1.0, label_w=215):
    """rows: list of (label, point, lo, hi, colour). lo/hi may be None."""
    svg.text(x0, y0 - 14, title, 13, weight="bold")
    px0, px1 = x0 + label_w, x0 + width
    rh = 26
    def X(v):
        return px0 + (v - xmin) / (xmax - xmin) * (px1 - px0)
    ticks = [round(xmin + 0.1 * k, 1) for k in range(int(round((xmax - xmin) / 0.1)) + 1)]
    bottom = y0 + rh * len(rows)
    for t in ticks:
        svg.line(X(t), y0 - 4, X(t), bottom, C_GRID, 1)
        svg.text(X(t), bottom + 16, "%.1f" % t, 11, "middle")
    svg.line(X(0.5), y0 - 4, X(0.5), bottom, C_RULE, 1, "4,3")
    for i, (lab, pt, lo, hi, col) in enumerate(rows):
        y = y0 + rh * i + rh / 2
        svg.text(x0, y + 4, lab, 12)
        if lo is not None:
            svg.line(X(lo), y, X(hi), y, col, 2)
            svg.line(X(lo), y - 4, X(lo), y + 4, col, 2)
            svg.line(X(hi), y - 4, X(hi), y + 4, col, 2)
        svg.circle(X(pt), y, 4.5, col)
        svg.text(X(max(hi if hi is not None else pt, pt)) + 8, y + 4, "%.3f" % pt, 11, fill=col)
    svg.text((px0 + px1) / 2, bottom + 34, "AUROC (dashed line = chance, 0.5)", 11, "middle")
    return bottom


def two_panel(fname, title, desc, panels, xmin):
    rowsmax = max(len(p[1]) for p in panels)
    pw, gap = 640, 30
    w = 2 * pw + gap + 40
    h = 110 + 26 * rowsmax + 60
    svg = Svg(w, h, title, desc)
    svg.text(20, 26, title, 15, weight="bold")
    for k, (ptitle, rows) in enumerate(panels):
        dotplot(svg, 20 + k * (pw + gap), 80, pw - 40, rows, ptitle, xmin=xmin)
    (OUT / fname).write_text(svg.render())
    print("wrote", (OUT / fname).relative_to(R))


NAMES = [  # (artifact key, label)
    ("edit_size_forward", "edit size, forward"),
    ("edit_size_reversed", "edit size, reversed"),
    ("token_bag", "token bag"),
    ("structural_AST_distance", "structural AST distance"),
    ("M_X_frozen_logistic", "logistic, exec. stats (frozen)"),
    ("M_EX_frozen_logistic", "logistic, exec. stats + edit (frozen)"),
    ("M_EX_tuned_logistic", "logistic, exec. stats + edit (tuned)"),
    ("RF_EX_tuned", "random forest, exec. stats + edit (tuned)"),
    ("SBG_V5_state_only", "SBG V5 state component only"),
    ("SBG_V5", "SBG V5 (fixed combiner)"),
]


def fig1():
    d = json.load(open(ART / "readiness" / "P2_1_baselines.json"))
    panels = []
    for ds in ("V10", "V9c-val"):
        m = d["datasets"][ds]["methods"]
        rows = []
        for key, lab in NAMES:
            v = m[key]
            rows.append((lab, v["auroc"], v["ci95"][0], v["ci95"][1], C_SBG if key == "SBG_V5" else C_OTHER))
        n = d["datasets"][ds]
        panels.append(("%s (%d pairs, %d programs)" % (ds, n["n_pairs"], n["n_programs"]), rows))
    two_panel("readme_fig1_baselines.svg", "AUROC with 95% cluster-bootstrap interval, SBG V5 and baselines",
              "Source: artifacts/readiness/P2_1_baselines.json (exploratory baselines; SBG V5 values are the frozen headline). "
              "Same-author synthetic benchmarks; labels are equivalence on declared protocol inputs.", panels, 0.3)


def fig2():
    p24 = json.load(open(ART / "readiness" / "P2_4_METRIC_ROBUSTNESS.json"))
    p216 = json.load(open(ART / "readiness" / "P2_16_binary_indicator.json"))
    p21 = json.load(open(ART / "readiness" / "P2_1_baselines.json"))
    panels = []
    for ds, k216 in (("V10", "V10"), ("V9c-val", "V9c_val")):
        s = p24[ds]["sbg_v5"]
        th = s["tie_handling"]
        ex = s["auroc_excluding_exact_zero_pairs"]
        bi = p216[k216]["binary_indicator_score_gt_0"]
        rf = p21["datasets"][ds]["methods"]["RF_EX_tuned"]
        rows = [
            ("SBG V5 headline (ties averaged)", th["average"]["auroc"], *th["average"]["ci"], C_SBG),
            ("ties counted pessimistically", th["pessimistic_ties_count_0"]["auroc"], *th["pessimistic_ties_count_0"]["ci"], C_OTHER),
            ("ties counted optimistically", th["optimistic_ties_count_1"]["auroc"], *th["optimistic_ties_count_1"]["ci"], C_OTHER),
            ("pairs with exact-zero score excluded", ex["auroc"], *ex["ci"], C_OTHER),
            ("binary indicator: score > 0", bi["auroc"], *bi["ci"], C_OTHER),
            ("tuned random forest (reference)", rf["auroc"], *rf["ci95"], C_OTHER),
        ]
        panels.append((ds, rows))
    two_panel("readme_fig2_sensitivity.svg", "Headline AUROC and its sensitivity to ties, exact zeros and baselines",
              "Sources: artifacts/readiness/P2_4_METRIC_ROBUSTNESS.json, P2_16_binary_indicator.json, P2_1_baselines.json. "
              "All rows other than the headline are exploratory (computed after the frozen result was seen).", panels, 0.3)


def fig3():
    """Per-program AUROC for V10; population rule identical to load_v10 in p2_3_ablation.py."""
    V10 = R / "benchmark" / "datasets" / "v10_independent"
    meta = {m["pair_id"]: m for m in jl(V10 / "pairs_test.jsonl")}
    scored = {r["pair_id"]: r for r in jl(ART / "final" / "pairs_v10_test_v6exp.jsonl")}
    ok = collections.defaultdict(list)
    for pid, m in meta.items():
        r = scored[pid]
        if not r["evaluated"]:
            continue
        g = m["pair_id"] if m["semantic_relation"] == "EQUIVALENT" else m["matched_pair_id"]
        ok[g].append({"base_id": m["base_id"], "label": int(m["semantic_relation"] == "CHANGED"), "s": r["scores"]["sbg_v5"]})
    pop = [x for g in ok.values() if len(g) == 2 and {y["label"] for y in g} == {0, 1} for x in g]
    pooled = auroc([x["s"] for x in pop], [x["label"] for x in pop])
    frozen = json.load(open(ART / "paper_evidence" / "V10_INDEPENDENT_EVALUATION.json"))["predictors"]["sbg_v5"]["auroc"]
    assert abs(pooled - frozen) < 1e-5, (pooled, frozen)       # same population as the frozen headline
    byp = collections.defaultdict(list)
    for x in pop:
        byp[x["base_id"]].append(x)
    rows = []
    for b, xs in byp.items():
        a = auroc([x["s"] for x in xs], [x["label"] for x in xs])
        if a is not None:
            rows.append((b, a, len(xs)))
    rows.sort(key=lambda r: r[1])
    mean_within = json.load(open(ART / "readiness" / "P2_16_binary_indicator.json"))["V10"]["mean_within_program_auroc"]["value"]
    w, rh, top = 760, 24, 80
    h = top + rh * len(rows) + 70
    svg = Svg(w, h, "Per-program AUROC of SBG V5 on V10",
              "Sources: artifacts/final/pairs_v10_test_v6exp.jsonl and benchmark/datasets/v10_independent/pairs_test.jsonl; same population as "
              "load_v10 in experiments/readiness/p2_3_ablation.py. Mean within-program AUROC from artifacts/readiness/P2_16_binary_indicator.json. "
              "No interval is shown: per-program intervals were not computed.")
    svg.text(20, 26, "Per-program AUROC of SBG V5 on V10 (%d programs, %d pairs)" % (len(rows), len(pop)), 15, weight="bold")
    svg.text(20, 46, "Solid blue = pooled AUROC; dashed red = chance. Mean within-program AUROC %.3f (P2_16)." % mean_within, 12)
    px0, px1, xmin, xmax = 250, w - 60, 0.4, 1.0
    X = lambda v: px0 + (v - xmin) / (xmax - xmin) * (px1 - px0)
    bottom = top + rh * len(rows)
    for t in [0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
        svg.line(X(t), top - 4, X(t), bottom, C_GRID)
        svg.text(X(t), bottom + 16, "%.1f" % t, 11, "middle")
    svg.line(X(0.5), top - 4, X(0.5), bottom, C_RULE, 1, "4,3")
    svg.line(X(pooled), top - 4, X(pooled), bottom, C_SBG, 1.5)
    for i, (b, a, n) in enumerate(rows):
        y = top + rh * i + rh / 2
        svg.text(20, y + 4, "%s (%d pairs)" % (b, n), 11)
        svg.circle(X(max(a, xmin)), y, 4.5, C_SBG)
        svg.text(X(max(a, xmin)) + 9, y + 4, "%.3f" % a, 11)
    svg.text((px0 + px1) / 2, bottom + 36, "AUROC within program (CHANGED vs EQUIVALENT pairs of the same base program)", 11, "middle")
    (OUT / "readme_fig3_per_program.svg").write_text(svg.render())
    print("wrote docs/figures/readme_fig3_per_program.svg", "pooled=%.6f" % pooled, "programs=%d" % len(rows))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fig1()
    fig2()
    fig3()
