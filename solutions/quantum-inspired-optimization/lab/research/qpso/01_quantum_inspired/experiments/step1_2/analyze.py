"""
Step 1.2 analysis (part of the freeze, Amendment 3). Results are fetched by run key only.

    python analyze.py holdout      primary analysis: series A and B on the holdout 81-95 (+ IPOP-CMA-ES)
    python analyze.py historical   secondary, descriptive: series B (tuned alpha) on 1-5, 71-80 (+ IPOP-CMA-ES)
    python analyze.py training     PIPELINE TEST on the training instances 6-10 (in-sample, tuning data; series A
                                   only at alpha 0.5 and 0.75, which are on the tuning grid). Not a result.

Writes results/step1_2/<mode>/report.md, tables.json and figures.

Run keys are built with a RECORDED computational identity, not with the one of the machine running the analysis
(Amendment 3, item 6): holdout and historical use freeze.json (and require the approved freeze with unchanged files);
training uses the identity recorded in tuned_alpha.json. The analysis can therefore be repeated on another machine.
"""
import json
import os
import sys

import numpy as np

import config  # noqa: F401
from analysis_lib import counts_and_auc, family
from complexitylab.analysis import auc
from complexitylab.benchmarks.bbob import FUNCTION_GROUPS
from complexitylab.runner import RunStore, run_key
from config import (BASES, DIMS, FUNCTIONS, HISTORICAL, HOLDOUT, KERNELS, LAPLACE, N_TARGETS, RESULTS,
                    SERIES_A_ALPHAS, STORE, TRAINING)
import freeze_guard
from config import FREEZE
from complexitylab.freeze import sha256_file
from tasks import cma_tasks, load_tuned, load_tuned_document, qpso, use_computation

MODES = {"holdout": dict(instances=HOLDOUT, alphas_a=SERIES_A_ALPHAS, tests=True, cma=True,
                         banner="Primary analysis on the holdout instances 81–95."),
         "historical": dict(instances=HISTORICAL, alphas_a=(), tests=False, cma=True,
                            banner="Secondary, descriptive: series B (tuned α) on the historical instances 1–5, 71–80 "
                                   "(used earlier to develop NO-QPSO; no inference)."),
         "training": dict(instances=TRAINING, alphas_a=(0.5, 0.75), tests=True, cma=False,
                          banner="**PIPELINE TEST — training instances 6–10, in-sample (the same data were used to tune "
                                 "α). These numbers are not results of the study.**")}


class Data:
    def __init__(self, store, instances):
        self.store, self.inst, self.used = store, instances, set()

    def _fetch(self, tasks_by_f):
        keys = [[run_key(t["identity"]) for t in row] for row in tasks_by_f]
        flat = [k for row in keys for k in row]
        got = self.store.get_many(flat)
        miss = [k for k in flat if k not in got]
        if miss:
            raise SystemExit(f"{len(miss)} runs missing; compute the corresponding block first")
        self.used.update(flat)
        return [[got[k] for k in row] for row in keys], [[self.store.meta(k)["cpu_seconds"] for k in row] for row in keys]

    def qpso(self, b, k, a, d):
        res, cpu = self._fetch([[qpso(b, k, a, f, d, i) for i in self.inst] for f in FUNCTIONS])
        c, u = counts_and_auc(res, d)
        hits = np.array([[r["hits"] for r in row] for row in res])
        return dict(counts=c, auc=u, hits=hits, cpu=np.array(cpu))

    def cma(self, d):
        tasks = {(f, i): t for t in cma_tasks(self.inst, (d,)) for f, i in [t["payload"][0:1] + t["payload"][2:3]]}
        res, cpu = self._fetch([[tasks[(f, i)] for i in self.inst] for f in FUNCTIONS])
        c, u = counts_and_auc(res, d)
        return dict(counts=c, auc=u, hits=np.array([[r["hits"] for r in row] for row in res]), cpu=np.array(cpu))


def fmt_p(p):
    return "—" if p is None else (f"{p:.2e}" if p < 1e-3 else f"{p:.3f}")


def family_table(rows):
    L = ["| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |",
         "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['label']} | {r['mean_diff']:+.4f} | [{r['ci_low']:+.4f}, {r['ci_high']:+.4f}] | "
                 f"{fmt_p(r['p_signflip'])} | {fmt_p(r['p_holm'])} | {'yes' if r['significant'] else 'no'} | "
                 f"{fmt_p(r['p_wilcoxon'])} | {r['n_better']} / {r['n_worse']} |")
    return L


def figures(out, B, cma, tests_B):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from complexitylab.plotting import PALETTE, REFERENCE_GREY, plot_ecdf
    fig, axs = plt.subplots(2, 2, figsize=(12, 8.5), sharey=True)
    for (bi, b), row in zip(enumerate(BASES), axs):
        for d, ax in zip(DIMS, row):
            series = [(f"{KERNELS[k]} (α={B[(b, k, d)]['alpha']})", B[(b, k, d)]["hits"], PALETTE[k], "-")
                      for k in range(len(KERNELS))]
            if cma:
                series.append(("IPOP-CMA-ES", cma[d]["hits"], REFERENCE_GREY, "--"))
            plot_ecdf(ax, series, d, title=f"{BASES[b]}, d = {d} (series B, tuned α)")
    axs[0][0].legend(fontsize=8, loc="upper left", frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "ecdf_series_B.png"), dpi=120, facecolor="white")
    plt.close(fig)
    if tests_B:
        fig, axs = plt.subplots(1, 4, figsize=(14, 3.8), sharex=True)
        for ax, ((b, d), rows) in zip(axs, tests_B.items()):
            y = np.arange(len(rows))[::-1]
            for yy, r, k in zip(y, rows, range(1, len(KERNELS))):
                ax.errorbar(r["mean_diff"], yy, xerr=[[r["mean_diff"] - r["ci_low"]], [r["ci_high"] - r["mean_diff"]]],
                            fmt="o" if r["significant"] else "o", mfc=PALETTE[k] if r["significant"] else "white",
                            color=PALETTE[k], ms=7, capsize=3)
            ax.axvline(0, color="#999999", lw=1)
            ax.set_yticks(y); ax.set_yticklabels([r["label"] for r in rows])
            ax.set_title(f"{BASES[b]}, d = {d}", fontsize=10, loc="left")
            ax.set_xlabel("Δ score vs Laplace (filled: Holm-significant)")
            ax.grid(True, axis="x", color="#eeeeee")
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "effects_series_B.png"), dpi=120, facecolor="white")
        plt.close(fig)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "holdout"
    M = MODES[mode]
    out = os.path.join(RESULTS, mode)
    os.makedirs(out, exist_ok=True)
    if mode == "training":
        use_computation(load_tuned_document()["computation"])
        identity_note = "Computational identity of the run keys: recorded in tuned_alpha.json."
    else:
        problems = freeze_guard.problems(with_computation=False)
        if problems:
            sys.exit("refused: the analysis of holdout/historical results needs the approved freeze with unchanged "
                     "files:\n  " + "\n  ".join(problems))
        use_computation(freeze_guard.frozen_computation())
        identity_note = f"Computational identity of the run keys: freeze.json (SHA-256 `{sha256_file(FREEZE)}`)."
    store = RunStore(STORE)
    D = Data(store, M["instances"])
    tuned = load_tuned()
    L = [f"# Step 1.2 — analysis ({mode})\n", M["banner"] + "\n",
         f"Instances: {M['instances'][0]}–{M['instances'][-1]} ({len(M['instances'])} per function), 24 BBOB functions, "
         "budget 10⁴·d. Score = fraction of the 51 targets reached. Primary test: exact sign-flip over the 24 functions "
         "(Holm within each family of 6 comparisons with Laplace); Wilcoxon over all instances is secondary. "
         "Δ = mean paired score difference (kernel − Laplace) with a function-cluster bootstrap 95% CI.\n"]
    tables = dict(mode=mode, instances=M["instances"], series_A={}, series_B={}, descriptive={})

    # ---------- series B (tuned alpha) ----------
    B = {(b, k, d): dict(alpha=tuned[(b, k, d)], **D.qpso(b, k, tuned[(b, k, d)], d))
         for d in DIMS for b in BASES for k in range(len(KERNELS))}
    cma = {d: D.cma(d) for d in DIMS} if M["cma"] else {}
    L += ["## Mean score, series B (tuned α)\n",
          "| base | d | " + " | ".join(KERNELS) + (" | IPOP-CMA-ES |" if cma else " |"),
          "|---|---|" + "---|" * (len(KERNELS) + (1 if cma else 0))]
    for b in BASES:
        for d in DIMS:
            cells = [f"{B[(b, k, d)]['counts'].mean() / N_TARGETS:.3f} (α={B[(b, k, d)]['alpha']})" for k in range(len(KERNELS))]
            if cma:
                cells.append(f"{cma[d]['counts'].mean() / N_TARGETS:.3f}")
            L.append(f"| {BASES[b]} | {d} | " + " | ".join(cells) + " |")
    L.append("")
    tests_B = {}
    if M["tests"]:
        L.append("## Series B: tuned kernel vs tuned Laplace (4 families)\n")
        for b in BASES:
            for d in DIMS:
                rows = family(B[(b, LAPLACE, d)]["counts"], [B[(b, k, d)]["counts"] for k in range(1, len(KERNELS))],
                              KERNELS[1:])
                tests_B[(b, d)] = rows
                tables["series_B"][f"{BASES[b]}|d{d}"] = rows
                L += [f"### {BASES[b]}, d = {d}\n"] + family_table(rows) + [""]

    # ---------- series A (common alpha) ----------
    if M["alphas_a"]:
        L.append(f"## Series A: kernel vs Laplace at a common α ({len(M['alphas_a']) * 4} families)\n")
        for b in BASES:
            for d in DIMS:
                for a in M["alphas_a"]:
                    A = [D.qpso(b, k, a, d)["counts"] for k in range(len(KERNELS))]
                    rows = family(A[LAPLACE], A[1:], KERNELS[1:])
                    tables["series_A"][f"{BASES[b]}|d{d}|alpha{a}"] = rows
                    means = " · ".join(f"{KERNELS[k]} {A[k].mean() / N_TARGETS:.3f}" for k in range(len(KERNELS)))
                    L += [f"### {BASES[b]}, d = {d}, α = {a}\n", f"Mean scores: {means}\n"] + family_table(rows) + [""]

    # ---------- descriptive ----------
    L += ["## Function groups, series B (mean score; descriptive)\n"]
    for b in BASES:
        for d in DIMS:
            L += [f"### {BASES[b]}, d = {d}\n", "| group | " + " | ".join(KERNELS) + (" | IPOP-CMA-ES |" if cma else " |"),
                  "|---|" + "---|" * (len(KERNELS) + (1 if cma else 0))]
            for g, fr in FUNCTION_GROUPS.items():
                idx = [f - 1 for f in fr]
                cells = [f"{B[(b, k, d)]['counts'][idx].mean() / N_TARGETS:.3f}" for k in range(len(KERNELS))]
                if cma:
                    cells.append(f"{cma[d]['counts'][idx].mean() / N_TARGETS:.3f}")
                L.append(f"| {g} | " + " | ".join(cells) + " |")
            L.append("")
    L += ["## AUC and CPU time per run, series B (descriptive)\n",
          "| base | d | " + " | ".join(KERNELS) + " |", "|---|---|" + "---|" * len(KERNELS)]
    for b in BASES:
        for d in DIMS:
            L.append(f"| {BASES[b]} | {d} | " + " | ".join(
                f"AUC {B[(b, k, d)]['auc'].mean():.3f} · {B[(b, k, d)]['cpu'].mean():.2f} s" for k in range(len(KERNELS))) + " |")
    digest, n = store.scientific_digest(D.used)
    L += ["", f"Runs used: {n}; scientific digest `{digest}`. {identity_note}", ""]
    tables["descriptive"] = {f"{BASES[b]}|d{d}|{KERNELS[k]}": dict(alpha=B[(b, k, d)]["alpha"],
                                                                     mean_score=float(B[(b, k, d)]["counts"].mean() / N_TARGETS),
                                                                     mean_auc=float(B[(b, k, d)]["auc"].mean()))
                             for b in BASES for d in DIMS for k in range(len(KERNELS))}
    tables["runs_used"], tables["digest"] = n, digest
    figures(out, B, cma, tests_B)
    L += ["Figures: `ecdf_series_B.png`" + (", `effects_series_B.png`" if tests_B else "") + "."]
    with open(os.path.join(out, "report.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.join(out, "tables.json"), "w") as fh:
        json.dump(tables, fh, indent=1, default=float)
    print("\n".join(L[:40]))
    print(f"... written to {out}")


if __name__ == "__main__":
    main()
