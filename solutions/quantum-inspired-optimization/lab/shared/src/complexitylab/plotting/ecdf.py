"""ECDF plots of (run, target) pairs, COCO style."""
import numpy as np

from ..analysis.measures import ecdf_curve

# categorical slots in fixed order (validated for colour-vision deficiency on a light surface);
# an external reference algorithm is drawn in neutral grey with a dashed line
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
REFERENCE_GREY = "#8a8a8a"


def plot_ecdf(ax, series, d, budget_multiplier=1e4, title=None):
    """series: list of (label, hits array (..., 51), colour or None, linestyle). Colours default to PALETTE order."""
    xs = np.linspace(0, np.log10(budget_multiplier), 400)
    for k, (label, hits, colour, ls) in enumerate(series):
        _, y = ecdf_curve(hits, d, xs)
        ax.plot(xs, y, lw=2, ls=ls or "-", color=colour or PALETTE[k % len(PALETTE)], label=label)
    ax.set_xlim(0, np.log10(budget_multiplier))
    ax.set_ylim(0, 1)
    ax.set_xlabel("log10(evaluations / d)")
    ax.set_ylabel("fraction of (problem, target) pairs")
    ax.grid(True, color="#eeeeee", lw=0.8)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    if title:
        ax.set_title(title, loc="left", fontsize=10)
    return ax
