"""Figures of the QVIT-H9 case, drawn from the numbers computed in reproduce.py (static PNG, light background)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, BLUE_LIGHT, GREY, INK, MUTED, GRID = "#1f6fd1", "#8ab8f0", "#5f6670", "#14181f", "#4a5260", "#e3e6ea"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": "#8a929c", "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})


def _title(fig, title, subtitle):
    fig.text(0.017, 0.965, title, fontsize=17, fontweight="bold", color=INK, va="top")
    fig.text(0.017, 0.885, subtitle, fontsize=11.5, color=MUTED, va="top")


def budget(curves, path):
    fig, axes = plt.subplots(1, 2, figsize=(12, 6.2))
    _title(fig, "Targets reached as the evaluation budget grows",
           "Mean over 24 BBOB functions, 15 held-out instances per function and two runs per instance")
    for ax, d in zip(axes, (5, 20)):
        x, q, i, cx = curves[d]
        ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
        ax.plot(x, i, color=GREY, lw=2.2, ls=(0, (5, 3)), label="IPOP-CMA-ES")
        ax.plot(x, q, color=BLUE, lw=2.4, label="QVIT-H9")
        ax.axvline(cx, color="#9aa1ab", lw=1, ls=":")
        ax.text(cx + x[-1] * 0.015, 6, f"QVIT-H9 ahead\nfrom ≈{round(cx, -4):,.0f}", ha="left", va="bottom", fontsize=9.5, color=MUTED)
        for y, c, w in ((q[-1], BLUE, "bold"), (i[-1], GREY, "bold")):
            ax.plot(x[-1], y, "o", color=c, ms=7, mec="white", mew=1.5, clip_on=False)
        dy = 2.2 if q[-1] - i[-1] < 5 else 0
        ax.text(x[-1] * 1.02, q[-1] + dy, f"{q[-1]:.1f}%", color=INK, fontweight="bold", va="center")
        ax.text(x[-1] * 1.02, i[-1] - dy, f"{i[-1]:.1f}%", color=MUTED, fontweight="bold", va="center")
        ax.set_xlim(0, x[-1]); ax.set_ylim(0, 100); ax.set_xlabel("Function evaluations")
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1000:.0f}k" if v else "0"))
        ax.set_title(f"d = {d}", loc="left", fontweight="bold", color=INK, pad=24)
    axes[0].set_ylabel("Targets reached (%)")
    h, l = axes[1].get_legend_handles_labels()
    fig.legend(h[::-1], l[::-1], ncol=2, frameon=False, loc="upper right", bbox_to_anchor=(0.985, 0.83), handlelength=2.6)
    fig.subplots_adjust(left=0.07, right=0.93, top=0.7, bottom=0.11, wspace=0.28)
    fig.savefig(path, dpi=140); plt.close(fig)


def groups(diff, names, path):
    fig, ax = plt.subplots(figsize=(12, 6.6))
    _title(fig, "Where QVIT-H9 gained and lost ground",
           "Difference in targets reached at the full budget, percentage points (QVIT-H9 − IPOP-CMA-ES)")
    labels = [n.replace(" (", "\n(") for n in names]; n = len(names); h = 0.34
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for gi in range(n):
        for j, (d, col) in enumerate(((5, BLUE_LIGHT), (20, BLUE))):
            v = diff[(d, gi + 1)]; y = n - 1 - gi + (h / 2 + 0.02) * (1 if j == 0 else -1)
            if abs(v) < 1e-9:
                ax.plot(0, y, "o", color=col, ms=7, mec="white", mew=1.2)
            else:
                ax.barh(y, v, height=h, color=col, edgecolor="white", lw=1)
            ax.text(v + (0.5 if v >= 0 else -0.4), y, (f"{v:+.2f}".replace("-", "−")) if abs(v) > 1e-9 else "0.00",
                    va="center", ha="left" if v >= 0 else "right", fontsize=10.5, color=INK)
    ax.axvline(0, color="#6b7280", lw=1)
    ax.set_yticks(range(n)); ax.set_yticklabels(labels[::-1], color=INK); ax.tick_params(axis="y", length=0)
    ax.set_xlim(-9, 35); ax.set_xlabel("Percentage points"); ax.spines["left"].set_visible(False)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=BLUE_LIGHT, label="d = 5"), Patch(color=BLUE, label="d = 20")], frameon=False, ncol=2, loc="upper right", bbox_to_anchor=(0.985, 0.83))
    fig.subplots_adjust(left=0.3, right=0.97, top=0.76, bottom=0.1)
    fig.savefig(path, dpi=140); plt.close(fig)


def ablation(diff, variants, path):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6), sharey=True)
    _title(fig, "What changed when we modified one mechanism at a time",
           "Gallagher functions, development instances 11–30 · change versus full QVIT-H9, percentage points")
    keys = list(variants); labels = [variants[k].replace(" instead of", "\ninstead of").replace(" restart", "\nrestart") for k in keys]
    for ax, (f, d) in zip(axes, ((21, 20), (22, 5))):
        ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True); ax.axvline(0, color="#6b7280", lw=1)
        for r, k in enumerate(keys):
            m, lo, hi = diff[(k, f, d)]; y = len(keys) - 1 - r
            ax.plot([lo, hi], [y, y], color=BLUE, lw=2.4, solid_capstyle="round")
            ax.plot(m, y, "o", color=BLUE, ms=8, mec="white", mew=1.5)
            ax.text(13.5, y, f"{m:+.1f}".replace("-", "−") if abs(m) > 1e-9 else "0.0", va="center", fontsize=10.5, color=INK)
        ax.set_xlim(-32, 12); ax.set_title(f"f{f}, d = {d}", fontweight="bold", color=INK)
        ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(keys))); axes[0].set_yticklabels(labels[::-1], color=INK)
    fig.text(0.017, 0.03, "Dots: mean change. Lines: paired 95% bootstrap intervals over 20 instances, one run each.", color=MUTED, fontsize=10)
    fig.subplots_adjust(left=0.22, right=0.95, top=0.74, bottom=0.17, wspace=0.3)
    fig.savefig(path, dpi=140); plt.close(fig)
