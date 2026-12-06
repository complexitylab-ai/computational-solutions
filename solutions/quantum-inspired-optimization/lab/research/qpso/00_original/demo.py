# demo.py
"""
Demonstration of QPSO (QPSO.py) on the two-dimensional Rastrigin function with a shifted minimum.

Frame k (k = 0 ... iters) shows one recorded run after k completed iterations (k = 0: after initialization):
  left          the swarm: positions, personal bests (pbest), mean best position (mbest), global best (gbest),
                the true minimum, and a frame marking the region enlarged in the upper-right panel;
  upper right   the empirical distribution of the NEXT move of particle 0 (iteration k + 1), obtained by
                sampling the ACTUAL update rule of QPSO.py (QPSO.propose and QPSO.restrict) many times with
                the recorded state. Samples inside the search scope are unchanged by the restriction; samples
                outside are shown both before (grey) and after (orange) clipping. Particle 0 is the first
                particle updated in an iteration, so with asynchronous gbest updates its distribution is exact
                for the recorded state. The cross marks where particle 0 actually moved in the run (not shown
                in the final frame). The axes of this panel are rescaled in every frame;
  lower right   convergence: f(gbest) - f* after 0 ... k completed iterations.

The visual sampling uses its own random generator, so it never changes the optimization run.

Usage:
  python demo.py                         interactive animation
  python demo.py --save qpso_demo.gif    save a GIF (needs Pillow) instead of showing a window
  python demo.py --shift 0 0             minimum at the centre of the scope
"""
import argparse

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle

import QPSO

C_PART = "#257de0"     # particles
C_MBEST = "#f47230"    # mbest, clipped samples
C_GBEST = "#00b894"    # gbest, actual move
C_PBEST = "#7a7a7a"    # pbest, raw samples outside the scope
C_INK = "#191919"


def make_rastrigin(shift):
    sx, sy = shift

    def rastrigin(X):
        x = X[0] - sx
        y = X[1] - sy
        return 20 + x**2 - 10*np.cos(2*np.pi*x) + y**2 - 10*np.cos(2*np.pi*y)
    return rastrigin


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shift", type=float, nargs=2, default=[1.5, -2.2], metavar=("X", "Y"),
                    help="location of the global minimum (default: 1.5 -2.2)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--popsize", type=int, default=20)
    ap.add_argument("--iters", type=int, default=40)
    ap.add_argument("--alpha", type=float, default=0.75)
    ap.add_argument("--samples", type=int, default=3000, help="samples of the next-position distribution")
    ap.add_argument("--fps", type=float, default=3.0)
    ap.add_argument("--save", metavar="FILE.gif", help="save a GIF instead of opening a window")
    ap.add_argument("--dpi", type=int, default=90)
    a = ap.parse_args()

    lo, hi = -5.12, 5.12
    func = make_rastrigin(a.shift)
    fstar = 0.0
    res = QPSO.qpso(func, popsize=a.popsize, maxiter=a.iters, dimension=2, irange_l=lo, irange_r=hi,
                    xmin=lo, xmax=hi, alpha=a.alpha, seed=a.seed, record=True)
    states = [res.initial] + res.trace               # states[k]: swarm after k completed iterations
    fvals = np.array([res.initial["f_gbest"]] + list(res.history))

    # ---------- static layout ----------
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#bbbbbb", "xtick.color": "#666666",
                         "ytick.color": "#666666", "axes.labelcolor": "#444444"})
    fig = plt.figure(figsize=(12, 6.4))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.15, 1], height_ratios=[1.6, 1], wspace=0.22, hspace=0.38)
    ax = fig.add_subplot(gs[:, 0]); axc = fig.add_subplot(gs[0, 1]); axf = fig.add_subplot(gs[1, 1])

    g = np.linspace(lo, hi, 400)
    GX, GY = np.meshgrid(g, g)
    Z = func(np.array([GX, GY]))
    ax.contourf(GX, GY, np.sqrt(Z), levels=30, cmap="Greys", alpha=0.32)
    ax.plot(*a.shift, marker="x", ms=10, mew=2, color=C_INK, ls="none")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
    ax.set_ylabel("y")
    ax.text(1.0, -0.035, "x", transform=ax.transAxes, ha="right", va="top", color="#444444")
    s_pbest = ax.scatter([], [], s=30, facecolors="none", edgecolors=C_PBEST, lw=1)
    s_x = ax.scatter([], [], s=22, color=C_PART, edgecolors="white", lw=0.6, zorder=3)
    s_p0 = ax.scatter([], [], s=120, facecolors="none", edgecolors=C_INK, lw=1.4, zorder=4)
    s_mbest = ax.scatter([], [], s=90, marker="D", color=C_MBEST, edgecolors="white", lw=1, zorder=5)
    s_gbest = ax.scatter([], [], s=260, marker="*", color=C_GBEST, edgecolors="white", lw=1, zorder=6)
    title = ax.set_title("", loc="left", fontsize=11, color=C_INK)
    zoom = Rectangle((0, 0), 1, 1, fill=False, lw=1.2, ls="-", ec=C_INK, alpha=0.7, zorder=7)
    ax.add_patch(zoom)

    hist = fvals - fstar
    axf.set_yscale("log")
    axf.set_xlim(0, a.iters); axf.set_ylim(max(hist.min(), 1e-12) / 3, max(hist.max(), 1e-11) * 3)
    axf.set_xlabel("completed iterations"); axf.set_ylabel("f(gbest) − f*")
    axf.grid(True, color="#eeeeee", lw=0.8)
    for s in ["top", "right"]: axf.spines[s].set_visible(False)
    l_hist, = axf.plot([], [], color=C_GBEST, lw=2)
    m_hist, = axf.plot([], [], marker="o", color=C_GBEST, ls="none")

    legend = [plt.Line2D([], [], marker="o", color=C_PART, ls="none", label="particles"),
              plt.Line2D([], [], marker="o", mfc="none", mec=C_PBEST, ls="none", label="pbest"),
              plt.Line2D([], [], marker="D", color=C_MBEST, ls="none", label="mbest"),
              plt.Line2D([], [], marker="*", color=C_GBEST, ms=12, ls="none", label="gbest"),
              plt.Line2D([], [], marker="o", mfc="none", mec=C_INK, ms=10, ls="none", label="particle 0"),
              plt.Line2D([], [], marker="x", color=C_INK, ls="none", label="true minimum"),
              plt.Line2D([], [], marker="s", mfc="none", mec=C_INK, ms=9, ls="none", label="enlarged region")]
    ax.legend(handles=legend, loc="upper center", bbox_to_anchor=(0.5, -0.07), fontsize=8, frameon=False, ncol=4,
              handletextpad=0.3, columnspacing=1.0)

    def draw(k):
        st = states[k]
        x, pbest, gbest = st["x"], st["pbest"], st["gbest"]
        mbest = sum(pbest)/a.popsize                        # mbest of the next iteration (same formula as QPSO.py)
        if k < a.iters:
            assert np.array_equal(mbest, res.trace[k]["mbest"])
        s_x.set_offsets(x); s_pbest.set_offsets(pbest); s_p0.set_offsets(x[:1])
        s_mbest.set_offsets(mbest.reshape(1, 2)); s_gbest.set_offsets(gbest.reshape(1, 2))
        title.set_text(f"QPSO on shifted Rastrigin 2D — after {k} of {a.iters} iterations"
                       f"   (N = {a.popsize}, α = {a.alpha})")

        # ---- next-position distribution of particle 0 from the actual update rule ----
        rng_vis = np.random.RandomState(1_000_000 + k)
        raw = np.vstack([QPSO.propose(x[0], pbest[0], gbest, mbest, a.alpha, rng_vis) for _ in range(a.samples)])
        clipped = QPSO.restrict(raw, lo, hi)
        out = np.any(raw != clipped, axis=1)
        moved_to = res.trace[k]["x"][0] if k < a.iters else None
        axc.cla()
        key = [x[0], pbest[0], gbest] + ([moved_to] if moved_to is not None else [])
        key = np.array(key)
        q0, q1 = np.percentile(raw, [1, 99], axis=0)
        x0 = min(q0[0], key[:, 0].min()); x1 = max(q1[0], key[:, 0].max())
        y0 = min(q0[1], key[:, 1].min()); y1 = max(q1[1], key[:, 1].max())
        span = max(x1 - x0, y1 - y0, 1e-9) * 0.6
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        axc.set_xlim(cx - span, cx + span); axc.set_ylim(cy - span, cy + span); axc.set_aspect("equal")
        zoom.set_xy((cx - span, cy - span)); zoom.set_width(2 * span); zoom.set_height(2 * span)
        axc.add_patch(Rectangle((lo, lo), hi - lo, hi - lo, fill=False, ls="--", lw=1, ec="#999999"))
        b0 = np.minimum(pbest[0], gbest); b1 = np.maximum(pbest[0], gbest)
        axc.add_patch(Rectangle(b0, *(b1 - b0), fill=False, lw=1, ec=C_GBEST, alpha=0.8))
        axc.scatter(raw[~out, 0], raw[~out, 1], s=3, color=C_PART, alpha=0.35, lw=0)
        axc.scatter(raw[out, 0], raw[out, 1], s=3, color=C_PBEST, alpha=0.35, lw=0)
        axc.scatter(clipped[out, 0], clipped[out, 1], s=5, color=C_MBEST, alpha=0.6, lw=0)
        axc.scatter(*x[0], s=90, facecolors="none", edgecolors=C_INK, lw=1.4, zorder=4)
        axc.scatter(*pbest[0], s=40, marker="s", facecolors="none", edgecolors=C_INK, lw=1.2, zorder=4)
        axc.scatter(*gbest, s=200, marker="*", color=C_GBEST, edgecolors="white", lw=1, zorder=5)
        axc.scatter(*mbest, s=70, marker="D", color=C_MBEST, edgecolors="white", lw=1, zorder=5)
        if moved_to is not None:
            axc.scatter(*moved_to, s=90, marker="X", color=C_INK, edgecolors="white", lw=0.8, zorder=6)
            head = f"Next move of particle 0 (iteration {k + 1}): {a.samples} samples of the update rule"
        else:
            head = f"Next move of particle 0 after the run (not executed): {a.samples} samples"
        axc.set_title(f"{head}\naxes rescaled every frame; view width {2 * span:.3g}; "
                      f"outside scope {100 * out.mean():.0f}%", loc="left", fontsize=8.5, color=C_INK)
        axc.tick_params(labelsize=7)
        for s in ["top", "right"]: axc.spines[s].set_visible(False)
        axc.legend(handles=[
            plt.Line2D([], [], marker="o", mfc="none", mec=C_INK, ms=8, ls="none", label="particle 0 (current)"),
            plt.Line2D([], [], marker="*", color=C_GBEST, ms=11, ls="none", label="gbest"),
            plt.Line2D([], [], marker="D", color=C_MBEST, ms=6, ls="none", label="mbest"),
            plt.Line2D([], [], marker="o", color=C_PART, ls="none", ms=4, label="sample (inside scope)"),
            plt.Line2D([], [], marker="o", color=C_PBEST, ls="none", ms=4, label="sample before clipping"),
            plt.Line2D([], [], marker="o", color=C_MBEST, ls="none", ms=4, label="after clipping"),
            plt.Line2D([], [], marker="s", mfc="none", mec=C_INK, ls="none", label="pbest of particle 0"),
            plt.Line2D([], [], color=C_GBEST, lw=1, label="range of attractor p"),
            plt.Line2D([], [], marker="X", color=C_INK, ls="none", label="actual move in the run")],
            loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=7, frameon=False)

        l_hist.set_data(np.arange(k + 1), np.maximum(hist[:k + 1], 1e-300))
        m_hist.set_data([k], [max(hist[k], 1e-300)])
        return s_x, s_pbest, s_p0, s_mbest, s_gbest, l_hist, m_hist

    fig.subplots_adjust(left=0.05, right=0.84, top=0.93, bottom=0.1)
    frames = list(range(a.iters + 1)) + [a.iters] * int(2 * a.fps)    # hold the final state for ~2 s
    anim = FuncAnimation(fig, draw, frames=frames, interval=1000 / a.fps, blit=False, repeat=True)
    if a.save:
        anim.save(a.save, writer=PillowWriter(fps=a.fps), dpi=a.dpi)
        print(f"saved {a.save}; final f(gbest) - f* = {res.f_gbest - fstar:.3e} at {res.gbest}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
