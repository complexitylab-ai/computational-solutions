"""
Figures of the NO-QPSO confirmatory results (descriptive; after the frozen analysis). Outside the frozen scope.
Reads the confirmatory runs by run key with the computational identity recorded in freeze.json.

    python figures.py     writes results/step2/confirmatory/ablation_scores.png and ecdf.png
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "step2"))
import config  # noqa: E402,F401
import freeze_guard  # noqa: E402
import tasks  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from complexitylab.plotting import PALETTE, REFERENCE_GREY, plot_ecdf  # noqa: E402
from complexitylab.runner import RunStore, run_key  # noqa: E402
from config import CONFIRMATORY, DIMS, FUNCTIONS, RESULTS, STORE  # noqa: E402

OUT = os.path.join(RESULTS, "confirmatory")
NAMES = {"V1": "V1  canonical, sign per particle", "V2": "V2  canonical, sign per coordinate",
         "V3": "V3  natural orbitals", "V4": "V4  adaptive (NO-QPSO)", "final": "V4 + E2  (extended configuration)"}
SHORT = {"V1": "V1\ncanonical,\none sign", "V2": "V2\ncanonical,\nsign per coord.", "V3": "V3\nnatural\norbitals",
         "V4": "V4\nNO-QPSO\n(adaptive)", "final": "V4 + E2\n(extended)"}


def hits_of(store, spec, d):
    ts = tasks.config_tasks(spec, d, FUNCTIONS, CONFIRMATORY)
    got = store.get_many([run_key(t["identity"]) for t in ts])
    return np.array([got[run_key(t["identity"])]["hits"] for t in ts], dtype=np.int64)


def main():
    tasks.use_computation(freeze_guard.frozen_computation())
    design = tasks.design()
    store = RunStore(STORE)
    H = {d: {lab: hits_of(store, design[d][lab], d) for lab in
             ("V1", "V2", "V3", "V4", "final", "historical", "IPOP-CMA-ES")} for d in DIMS}
    score = {d: {k: 100 * float((v >= 0).mean()) for k, v in H[d].items()} for d in DIMS}

    # ---- Figure 1: ablation staircase (emphasis: classical variants grey, natural-orbital variants slot 1)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.9), sharey=True)
    order = ["V1", "V2", "V3", "V4", "final"]
    for ax, d in zip(axes, DIMS):
        cols = ["#b5b5b5", "#b5b5b5", PALETTE[0], PALETTE[0], "#a8cdf5"]   # extended configuration: tint
        vals = [score[d][k] for k in order]
        bars = ax.bar(range(5), vals, width=0.62, color=cols, edgecolor="white", linewidth=2)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.1f}", ha="center", va="bottom", fontsize=9,
                    color="#333333")
        for ref, ls, lab in (("historical", ":", "historical QPSO (N = 100)"), ("IPOP-CMA-ES", "--", "IPOP-CMA-ES")):
            y = score[d][ref]
            ax.axhline(y, color=REFERENCE_GREY, ls=ls, lw=1.4)
            ax.text(4.42, y, f"{lab}\n{y:.1f}", ha="left", va="center", fontsize=8, color="#555555",
                    linespacing=1.1)
        ax.set_xticks(range(5), [SHORT[k] for k in order], fontsize=8.5)
        ax.set_ylim(0, 100)
        ax.set_xlim(-0.5, 5.75)
        ax.set_title(f"d = {d}", loc="left", fontsize=10)
        ax.grid(True, axis="y", color="#eeeeee", lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axes[0].set_ylabel("targets reached, %")
    fig.suptitle("NO-QPSO: Ablation Study", x=0.01, y=0.985, ha="left", va="top", fontsize=12, fontweight="bold")
    fig.text(0.01, 0.915, va="top", s="Share of the 51 targets reached, mean over 24 BBOB functions × 15 test instances "
             "(111–125); α = 0.75, N = 40, budget 10⁴·d", ha="left", fontsize=9, color="#444444")
    fig.tight_layout(rect=(0, 0, 1, 0.895))
    fig.savefig(os.path.join(OUT, "ablation_scores.png"), dpi=150)
    plt.close(fig)

    # ---- Figure 2: ECDF
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.1), sharey=True)
    for ax, d in zip(axes, DIMS):
        series = [(NAMES[k], H[d][k], PALETTE[i], "-") for i, k in enumerate(order)]
        series += [("historical QPSO (N = 100)", H[d]["historical"], "#555555", ":"),
                   ("IPOP-CMA-ES (reference)", H[d]["IPOP-CMA-ES"], REFERENCE_GREY, "--")]
        plot_ecdf(ax, series, d, title=f"d = {d}")
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    axes[1].set_ylabel("")
    fig.suptitle("NO-QPSO: Runtime Distributions", x=0.01, y=0.985, ha="left", va="top", fontsize=12, fontweight="bold")
    fig.text(0.01, 0.915, va="top", s="Fraction of (problem, target) pairs reached vs evaluations; 24 BBOB functions × 15 test "
             "instances (111–125), 51 targets", ha="left", fontsize=9, color="#444444")
    fig.tight_layout(rect=(0, 0, 1, 0.895))
    fig.savefig(os.path.join(OUT, "ecdf.png"), dpi=150)
    plt.close(fig)
    print("wrote", OUT, {d: {k: round(v, 1) for k, v in score[d].items()} for d in DIMS})


if __name__ == "__main__":
    main()
