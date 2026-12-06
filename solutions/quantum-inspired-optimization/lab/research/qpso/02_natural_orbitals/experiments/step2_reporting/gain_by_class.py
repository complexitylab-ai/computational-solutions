"""
Figure: gain of NO-QPSO (V4) over the canonical-axes comparator (V2) by BBOB function group (F3 of the frozen
analysis; descriptive figure, outside the frozen scope).

    python gain_by_class.py     writes results/step2/confirmatory/gain_by_class.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "shared", "src"))
from complexitylab.plotting import PALETTE  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CONF = os.path.join(ROOT, "results", "step2", "confirmatory")
NAMES = {1: "Separable\n(f1–f5)", 2: "Low / moderate conditioning\n(f6–f9)",
         3: "High conditioning, unimodal\n(f10–f14)", 4: "Multimodal, global structure\n(f15–f19)",
         5: "Multimodal, weak structure\n(f20–f24)"}


def main():
    A = json.load(open(os.path.join(CONF, "analysis.json")))
    rows = {(r["dimension"], r["group"]): r for r in A["F3"]}
    groups = [1, 2, 3, 4, 5]
    fig, ax = plt.subplots(figsize=(10, 5.6))
    h = 0.36
    shades = {5: 0.45, 20: 1.0}
    for k, d in enumerate((5, 20)):
        for i, g in enumerate(groups):
            r = rows[(d, g)]
            v = 100 * r["mean_diff"]
            yy = i + (k - 0.5) * (h + 0.04)
            sig = r["significant"]
            ax.barh(yy, v, height=h, color=PALETTE[0] if sig else "none", alpha=shades[d] if sig else 1.0,
                    edgecolor=PALETTE[0], linewidth=1.2)
            label = f"{v:+.1f}" + ("" if sig else "  n.s.")
            ax.text(v + (1.0 if v >= 0 else -1.0), yy, label, va="center", ha="left" if v >= 0 else "right",
                    fontsize=9, color="#333333")
    ax.axvline(0, color="#888888", lw=1)
    ax.set_yticks(range(len(groups)), [NAMES[g] for g in groups], fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlim(-10, 82)
    ax.set_xlabel("change in targets reached, percentage points (NO-QPSO − canonical axes)", fontsize=9.5)
    ax.grid(True, axis="x", color="#eeeeee", lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    from matplotlib.patches import Patch
    handles = [Patch(facecolor=PALETTE[0], alpha=shades[5], edgecolor=PALETTE[0], label="d = 5"),
               Patch(facecolor=PALETTE[0], alpha=shades[20], edgecolor=PALETTE[0], label="d = 20"),
               Patch(facecolor="none", edgecolor=PALETTE[0], label="not significant (Holm)")]
    ax.legend(handles=handles, frameon=False, fontsize=9, loc="lower right")
    fig.suptitle("NO-QPSO helps where variables are correlated and ill-conditioned", x=0.01, y=0.985, ha="left",
                 va="top", fontsize=12, fontweight="bold")
    fig.text(0.01, 0.915, "Gain over the same algorithm in canonical axes, by BBOB function group; 15 test instances "
             "(111–125) per function, α = 0.75", ha="left", va="top", fontsize=9, color="#444444")
    fig.tight_layout(rect=(0, 0, 1, 0.895))
    out = os.path.join(CONF, "gain_by_class.png")
    fig.savefig(out, dpi=150)
    print("wrote", out)


if __name__ == "__main__":
    main()
