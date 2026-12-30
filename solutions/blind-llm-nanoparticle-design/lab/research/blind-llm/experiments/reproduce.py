"""Recompute every number quoted on the two README pages from the stored runs and draw the figures.
Run from the research folder:  python3 experiments/reproduce.py
  -> results/summary_tables.json, results/figures/*.png; the three figures of the case page are copied to ../../../docs/
"""
import json, glob, os, shutil, numpy as np
os.makedirs("results/figures", exist_ok=True)
R = "results"
FLOOR = {"Ih": 0.4854, "TO": 0.5350, "Dh": 0.5031}           # analytic Pt-fraction floor (GATE.md)

def bsf(objs):
    return np.minimum.accumulate(np.asarray(objs, float))
def jl(fn): return [json.loads(l) for l in open(fn)]
def at(c, k): return float(c[min(k, len(c)) - 1])

T = {}
for s in ("TO", "Ih", "Dh"):
    t = {}
    for m in ("sur", "tpe"):
        C = [bsf([h["obj"] for h in json.load(open(f))["hist"]]) for f in sorted(glob.glob(f"{R}/{s}_{m}_50_*.json"))]
        f50 = [at(c, 50) for c in C]
        t[f"A_{m}_50"] = {"n": len(C), "median": float(np.median(f50)), "best": float(min(f50)), "worst": float(max(f50)),
                          "n_infeasible": int(sum(v >= 1 for v in f50)), "per_seed": sorted(round(v, 4) for v in f50),
                          "median_curve": [float(np.median([at(c, k) for c in C])) for k in range(1, 51)]}
    for f in sorted(glob.glob(f"{R}/{s}_*_1[05]0_*.json")) + sorted(glob.glob(f"{R}/{s}_tpe_300_*.json")) \
             + sorted(glob.glob(f"{R}/{s}_sur_300_*.json")) + sorted(glob.glob(f"{R}/{s}_tpe_500_*.json")):
        d = json.load(open(f)); c = bsf([h["obj"] for h in d["hist"]])
        hit = {str(th): (int(np.argmax(c <= th)) + 1 if (c <= th).any() else None) for th in (0.677, 0.6, 0.5848, 0.5734, 0.5436)}
        t[os.path.basename(f)[:-5]] = {"final": float(c[-1]), "at50": at(c, 50), "B": len(c), "first_hit": hit,
                                       "checkpoints": {k: at(c, k) for k in (50, 100, 150, 200, 300, 500) if k <= len(c)}}
    cj = json.load(open(f"{R}/{s}_concepts.json"))["concepts"]
    t["concepts_best"] = float(min(v["obj"] for v in cj.values()))
    for f in sorted(glob.glob(f"{R}/pilot_{s}*.jsonl")):
        c = bsf([h["obj"] for h in jl(f)])
        t["L_" + os.path.basename(f)[:-6]] = {"n_eval": len(c), "final": float(c[-1]), "curve": [float(v) for v in c],
                                               "checkpoints": {k: at(c, k) for k in (10, 20, 30, 40, 50) if k <= len(c)}}
    for f in sorted(glob.glob(f"{R}/fusion_{s}_*.jsonl")) + sorted(glob.glob(f"{R}/fusion2_{s}_*.jsonl")):
        H = jl(f); c = bsf([h["obj"] for h in H]); b = min(H, key=lambda h: h["obj"])
        t["F_" + os.path.basename(f)[:-6]] = {"n_eval": len(c), "final": float(c[-1]), "curve": [float(v) for v in c],
            "checkpoints": {k: at(c, k) for k in (10, 20, 30, 40, 50) if k <= len(c)},
            "best_by": b.get("who"), "best_name": b.get("name"), "best_round": b.get("round"),
            "best_L": float(min(h["obj"] for h in H if h.get("who") == "L")), "best_A": float(min(h["obj"] for h in H if h.get("who") == "A"))}
    L = [json.load(open(f))["curve"]["50"] for f in sorted(glob.glob(f"{R}/{s}_lseed10_50_*.json"))]
    if L: t["LtoA_50"] = sorted(round(v, 4) for v in L)
    t["floor"] = FLOOR[s]; T[s] = t
CH = {}
for f in sorted(glob.glob(f"{R}/chgnet*.json")):
    d = json.load(open(f)); CH[os.path.basename(f)[:-5]] = {k: d[k] for k in d if k in ("strain_chgnet", "dE_chgnet", "n_pairs", "n_fail_chgnet", "min_dE_chgnet", "done", "reused_pairs", "emt_strain", "emt_obj")}
T["chgnet"] = CH
# ---- confirmatory series v3 (PROTOCOL_V3.md) ----
from math import comb
V = {"final": {}, "best_by": {}, "partner": {}, "curves": {}}
for tt in range(1, 11):
    for a in "LFR":
        H = jl(f"{R}/v3_t{tt}_{a}.jsonl"); c = bsf([h["obj"] for h in H]); b = min(H, key=lambda h: h["obj"])
        V["final"][f"t{tt}{a}"] = float(c[-1]); V["best_by"][f"t{tt}{a}"] = b.get("who"); V["curves"][f"t{tt}{a}"] = [float(v) for v in c]
        if a != "L":
            P = [h for h in H if h.get("who") != "L"]
            V["partner"][f"t{tt}{a}"] = {"n": len(P), "feasible": int(sum(h["feasible"] for h in P)), "best": float(min(h["obj"] for h in P)),
                                         "best_L": float(min(h["obj"] for h in H if h.get("who") == "L"))}
def test(x, need):
    from scipy.stats import wilcoxon
    x = np.asarray(x); n = len(x); k = int((x > 0).sum()); rng = np.random.default_rng(0); m = rng.choice(x, (20000, n)).mean(1)
    return {"gains": [float(v) for v in x], "mean": float(x.mean()), "wins": k, "n": n, "p_sign": sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n,
            "p_wilcoxon": float(wilcoxon(x, alternative="greater").pvalue), "ci90": [float(v) for v in np.percentile(m, [5, 95])],
            "GO": bool(x.mean() >= 0.02 and k >= need)}
fv = V["final"]
for nm, ts, need in (("v3", range(1, 6), 4), ("v3b", range(6, 11), 4), ("pooled", range(1, 11), 8)):
    V[nm] = {"H1": test([fv[f"t{tt}L"] - fv[f"t{tt}F"] for tt in ts], need), "H2": test([fv[f"t{tt}R"] - fv[f"t{tt}F"] for tt in ts], need),
             "arms": {a: {"median": float(np.median([fv[f"t{tt}{a}"] for tt in ts])), "min": float(min(fv[f"t{tt}{a}"] for tt in ts)),
                          "max": float(max(fv[f"t{tt}{a}"] for tt in ts))} for a in "LFR"}}
PA = [V["partner"][f"t{tt}F"] for tt in range(1, 11)]; PR = [V["partner"][f"t{tt}R"] for tt in range(1, 11)]
V["partner_summary"] = {"A_feasible": sum(p["feasible"] for p in PA), "A_n": sum(p["n"] for p in PA), "R_feasible": sum(p["feasible"] for p in PR),
                        "R_n": sum(p["n"] for p in PR), "F_best_by_A": sum(V["best_by"][f"t{tt}F"] == "A" for tt in range(1, 11)),
                        "R_best_by_partner": sum(V["best_by"][f"t{tt}R"] != "L" for tt in range(1, 11))}
# CHGNet re-checks of v3 winners and of the best A seeds (strain + 3 weakest EMT pairs)
emt = {}
for tt in range(1, 11):
    for a in "LFR":
        H = jl(f"{R}/v3_t{tt}_{a}.jsonl"); b = min(H, key=lambda h: h["obj"]); emt.setdefault(tuple(b["x"]), []).append(f"t{tt}{a}")
CV = {}
for f in sorted(glob.glob(f"{R}/chgnet_Dh_v3t*.json")) + sorted(glob.glob(f"{R}/chgnet_Dh_Asur*.json")) + [f"{R}/chgnet_Dh_b3.json"]:
    d = json.load(open(f)); key = os.path.basename(f)[10:-5]
    CV[key] = {"runs": emt.get(tuple(d["x"]), []), "strain": d["strain_chgnet"], "dE": d["dE_chgnet"], "passes": bool(min(d["dE_chgnet"].values()) > 0.05 and -0.03 <= d["strain_chgnet"] <= -0.01)}
V["chgnet"] = CV
run_pass = {r: d["passes"] for d in CV.values() for r in d["runs"]}
V["chgnet_by_arm"] = {a: {"pass": sum(run_pass[f"t{tt}{a}"] for tt in range(1, 11)), "n": sum(f"t{tt}{a}" in run_pass for tt in range(1, 11))} for a in "LFR"}
V["chgnet_unique"] = {"pass": sum(d["passes"] for k, d in CV.items() if d["runs"]), "n": sum(1 for d in CV.values() if d["runs"]),
                      "A_seeds_pass": sum(d["passes"] for k, d in CV.items() if k.startswith("Asur")), "A_seeds_n": sum(1 for k in CV if k.startswith("Asur"))}
T["v3"] = V
# relaxations per Dh run: one per evaluation plus one per triggered swap test
rel = lambda H: sum(1 + len(h["dE"]) for h in H)
RX = {a: [rel(jl(f"{R}/v3_t{tt}_{a}.jsonl")) for tt in range(1, 11)] for a in "LFR"}
for m in ("sur", "tpe"): RX[m] = [rel(json.load(open(f))["hist"][:50]) for f in sorted(glob.glob(f"{R}/Dh_{m}_50_*.json"))]
T["relaxations_Dh"] = {"median": {k: float(np.median(v)) for k, v in RX.items()}, "max": {k: int(max(v)) for k, v in RX.items()},
                       "long": {k: rel(json.load(open(f"{R}/{k}.json"))["hist"]) for k in ("Dh_sur_300_301", "Dh_tpe_500_201", "Dh_tpe_500_202")}}
json.dump(T, open(f"{R}/summary_tables.json", "w"), indent=1)

# ---------------- figures ----------------
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
os.makedirs("../figures", exist_ok=True)
fig, axs = plt.subplots(1, 3, figsize=(15, 4.3))
for ax, s in zip(axs, ("TO", "Ih", "Dh")):
    t = T[s]; x = np.arange(1, 51)
    ax.plot(x, t["A_sur_50"]["median_curve"], color="#7f7f7f", lw=2, label="A-surrogate, median of 10")
    ax.plot(x, t["A_tpe_50"]["median_curve"], color="#bdbdbd", lw=2, ls="--", label="A-TPE, median of 10")
    for k, v in t.items():
        if k.startswith("L_pilot"):
            ax.plot(np.arange(1, v["n_eval"] + 1), v["curve"], color="#1f77b4", lw=1.6, label="blind L alone" if "blind L alone" not in [l.get_label() for l in ax.lines] else None)
        if k.startswith("F_fusion2"):
            ax.plot(np.arange(1, v["n_eval"] + 1), v["curve"], color="#d62728", lw=1.8, label="L + A (v2)" if "L + A (v2)" not in [l.get_label() for l in ax.lines] else None)
    ax.axhline(t["floor"], color="k", lw=0.8, ls=":", label="analytic Pt floor")
    refs = {}
    for k, v in t.items():
        if "_300_" in k or "_150_" in k or "_500_" in k: refs.setdefault(("A-sur" if "_sur_" in k else "A-TPE") + f" @{v['B']}", []).append(v["final"])
    for lab, vals in refs.items():
        for u in vals: ax.axhline(u, color="k", lw=0.9, ls="--", alpha=0.6)
        ax.text(41 if min(vals) < 0.52 else (9 if s == "Dh" else 30), max(vals) + 0.004, f"{lab}: " + " / ".join(f"{u:.3f}" for u in vals), fontsize=7, ha="center", va="bottom",
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5, alpha=0.8))
    for k, v in t.items():
        if k.startswith("L_pilot") and v["n_eval"] < 50:
            ax.plot([v["n_eval"]], [v["curve"][-1]], "o", color="#1f77b4", ms=5)
            ax.annotate(f"stopped at {v['n_eval']}\n(at the floor)", (v["n_eval"], v["curve"][-1]), xytext=(v["n_eval"] - 6, v["curve"][-1] + 0.05), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6))
    if t["A_tpe_50"]["median"] > 0.95:
        ax.text(48, 0.93, f"A-TPE median > 0.95 (off scale):\n{t['A_tpe_50']['n_infeasible']}/10 seeds infeasible", fontsize=7, ha="right", va="top", color="#7f7f7f")
    ax.set_ylim(t["floor"] - 0.02, 0.95); ax.set_xlim(1, 50); ax.set_title(f"{s}{' (pilot)' if s == 'Dh' else ''}  (lower is better)"); ax.set_xlabel("evaluations")
    ax.grid(alpha=0.3)
axs[0].set_ylabel("best objective so far")
h, l = axs[2].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=5, fontsize=9, frameon=False)
plt.tight_layout(rect=(0, 0.07, 1, 1)); plt.savefig("results/figures/fig1_best_so_far.png", dpi=150); plt.close()

t = T["Dh"]; fig, ax = plt.subplots(figsize=(6.5, 4))
Lr = [t[k]["final"] for k in sorted(t) if k.startswith("L_pilot_Dh")]; Vr = [t[k]["final"] for k in sorted(t) if k.startswith("F_fusion2_Dh")]
off = [-0.1, 0.0, 0.1]
v = t["A_sur_50"]["per_seed"]; ax.scatter(np.linspace(-0.12, 0.12, len(v)), v, color="#7f7f7f", s=40, zorder=3); ax.hlines(np.median(v), -0.25, 0.25, color="#7f7f7f", lw=2)
for i, (a, b) in enumerate(zip(Lr, Vr)):
    ax.plot([1 + off[i], 2 + off[i]], [a, b], color="#bdbdbd", lw=0.8, zorder=1)
    ax.scatter([1 + off[i]], [a], color="#1f77b4", s=40, zorder=3); ax.scatter([2 + off[i]], [b], color="#d62728", s=40, zorder=3)
    ax.text(1 + off[i] - 0.05, a, str(i + 1), fontsize=7, ha="right", va="center"); ax.text(2 + off[i], b - 0.008, str(i + 1), fontsize=7, ha="center", va="top")
ax.hlines(np.median(Lr), 0.75, 1.25, color="#1f77b4", lw=2); ax.hlines(np.median(Vr), 1.75, 2.25, color="#d62728", lw=2)
groups = [("A-surrogate\n(10 seeds)",), ("blind L alone\n(3 runs)",), ("L + A v2\n(3 runs)",)]
ax.axhline(t["floor"], color="k", lw=0.8, ls=":"); ax.text(2.35, t["floor"] + 0.003, "analytic floor", fontsize=8, ha="right")
ax.set_xticks(range(3)); ax.set_xticklabels([g[0] for g in groups]); ax.set_ylabel("objective at 50 evaluations (lower is better)")
ax.set_title("Dh (30 orbits): final results; bars = medians, numbers = pairs\n(A-TPE omitted: 9/10 seeds infeasible)", fontsize=10); ax.grid(alpha=0.3, axis="y")
plt.tight_layout(); plt.savefig("results/figures/fig2_dh_spread.png", dpi=150); plt.close()

rows = []
for name, lab in (("chgnet_TO", "TO, L\n3 weakest pairs"), ("chgnet_Ih", "Ih, L\n3 weakest pairs"), ("chgnet_Dh_v2a", "Dh v2 pair 1\n3 weakest pairs"),
                  ("chgnet_full_Dh_v2b", "Dh v2 pair 2\nall 18 pairs"), ("chgnet_full_Dh_b3", "Dh L alone pair 3\nall 20 pairs")):
    if name in CH and CH[name].get("dE_chgnet"): rows.append((lab, CH[name]))
fig, ax = plt.subplots(figsize=(7.5, 4))
for i, (lab, d) in enumerate(rows):
    v = sorted(d["dE_chgnet"].values()); jit = np.array([0.0 if j == 0 or abs(v[j] - v[j - 1]) > 0.006 else 0.06 * (1 if j % 2 else -1) for j in range(len(v))])
    ax.scatter(np.full(len(v), i) + jit, v, color=["#d62728" if u <= 0.05 else "#2ca02c" for u in v], s=25, zorder=3)
ax.axhline(0.05, color="k", lw=1, ls="--"); ax.text(len(rows) - 0.6, 0.02, "stability threshold 0.05 eV", fontsize=8, ha="right")
ax.set_xticks(range(len(rows))); ax.set_xticklabels([r[0] for r in rows], rotation=0, fontsize=8)
ax.set_ylabel("CHGNet swap dE (eV)"); ax.set_title("EMT winners re-checked with CHGNet (one point per swap pair; green = pair passes, dE > 0.05 eV)", fontsize=10); ax.grid(alpha=0.3, axis="y")
plt.tight_layout(); plt.savefig("results/figures/fig3_chgnet_transfer.png", dpi=150); plt.close()
# fig4: v3 + v3b paired results
P = V["pooled"]; fig, ax = plt.subplots(figsize=(7.2, 4.8)); arms = ["L", "F", "R"]; cols = {"L": "#1f77b4", "F": "#d62728", "R": "#9467bd"}
for tt in range(1, 11):
    y = [fv[f"t{tt}{a}"] for a in arms]; xs = np.arange(3) + (tt - 5.5) * 0.025
    ax.plot(xs, y, color="#bdbdbd" if tt <= 5 else "#d9d9d9", lw=0.8, ls="-" if tt <= 5 else "--", zorder=1)
    for i, a in enumerate(arms): ax.scatter([xs[i]], [y[i]], color=cols[a], s=30, zorder=3, marker="o" if tt <= 5 else "s")
for i, a in enumerate(arms): ax.hlines(P["arms"][a]["median"], i - 0.25, i + 0.25, color=cols[a], lw=2)
ax.axhline(0.677, color="#7f7f7f", lw=0.9, ls="--"); ax.text(2.3, 0.679, "best surrogate seed, 50 evaluations (0.677)", fontsize=7, ha="right", va="bottom", color="#555")
ax.set_xticks(range(3)); ax.set_xticklabels(["language model alone\n(10 designs per round)", "with surrogate\n(6 + 4 per round)", "with random designs\n(6 + 4 per round)"])
ax.set_ylabel("objective after 50 design evaluations (lower is better)"); ax.grid(alpha=0.3, axis="y")
gl = lambda h: "GO" if h["GO"] else "NO-GO"
ax.set_title(f"Decahedron, 10 triples of runs (circles, solid: series; squares, dashed: replication); bars = medians\n"
             f"with surrogate vs alone: better in {P['H1']['wins']}/10, mean {P['H1']['mean']:+.3f}\n"
             f"with surrogate vs with random: better in {P['H2']['wins']}/10, mean {P['H2']['mean']:+.3f}; pre-set criterion {'met' if P['H1']['GO'] else 'not met'}", fontsize=9)
plt.tight_layout(); plt.savefig("results/figures/fig4_v3_series.png", dpi=150); plt.close()
# fig5: EMT objective vs CHGNet weakest swap dE for the v3 winners and the best A seeds
CVt = T["v3"]["chgnet"]; Aobj = {f"Asur{os.path.basename(f).split('_')[-1][:-5]}": json.load(open(f))["best"]["obj"] for f in glob.glob(f"{R}/Dh_sur_50_*.json")}
fig, ax = plt.subplots(figsize=(6.8, 4.8))
for k, d in CVt.items():
    mn = min(d["dE"].values()); isA = k.startswith("Asur")
    x = Aobj[k] if isA else min(fv[r] for r in d["runs"]) if d["runs"] else None
    if x is None: continue
    n = max(1, len(d["runs"])); col = "#2ca02c" if d["passes"] else "#d62728"
    ax.scatter([x], [mn], s=30 + 25 * (n - 1), marker="^" if isA else "o", facecolor=col if not isA else "none", edgecolor=col, lw=1.5, zorder=3)
    if n > 1: ax.annotate(f"{n} runs", (x, mn), xytext=(6, 4) if mn > 0 else (-8, -12), textcoords="offset points", fontsize=7, ha="left" if mn > 0 else "right")
ax.axhline(0.05, color="k", lw=1, ls="--"); ax.text(0.69, 0.056, "stability threshold 0.05 eV", fontsize=7, ha="right")
ax.scatter([], [], marker="o", color="#7f7f7f", label="best design of a decahedron run (alone, with surrogate or with random designs); size = number of runs that found it")
ax.scatter([], [], marker="^", facecolor="none", edgecolor="#7f7f7f", label="best design of a surrogate seed (50 evaluations)")
ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=1, frameon=False); ax.set_xlabel("EMT objective (lower is better)"); ax.set_ylabel("CHGNet: weakest of the 3 weakest swaps (eV)")
ax.set_title("Decahedron: EMT → CHGNet re-check (green = strain in window and 3 weakest swaps > 0.05 eV)", fontsize=9.5); ax.grid(alpha=0.3)
plt.tight_layout(); plt.savefig("results/figures/fig5_chgnet_v3.png", dpi=150); plt.close()
# fig6: decahedron main figure
D = T["Dh"]; fig, ax = plt.subplots(figsize=(7, 4.2)); rng = np.random.default_rng(3)
cols = [("surrogate\n50 evaluations\n(10 seeds)", D["A_sur_50"]["per_seed"], "#7f7f7f"),
        ("TPE\n50 evaluations\n(10 seeds)", D["A_tpe_50"]["per_seed"], "#bdbdbd"),
        ("surrogate\n300 evaluations", [D["Dh_sur_300_301"]["final"]], "#7f7f7f"),
        ("TPE\n500 evaluations\n(2 seeds)", [D["Dh_tpe_500_201"]["final"], D["Dh_tpe_500_202"]["final"]], "#bdbdbd"),
        ("language model\n50 evaluations\n(10 runs)", [fv[f"t{tt}L"] for tt in range(1, 11)], "#1f77b4")]
TOP = 0.80
for i, (lab, v, c) in enumerate(cols):
    v = np.asarray(v); off = v > TOP; x = i + (rng.uniform(-0.12, 0.12, len(v)) if len(v) > 1 else np.zeros(len(v)))
    ax.scatter(x[~off], v[~off], color=c, s=40, zorder=3, edgecolor="k", lw=0.4)
    if off.any():
        ax.scatter(x[off], np.full(off.sum(), TOP - 0.004), marker="^", color=c, s=40, zorder=3, edgecolor="k", lw=0.4)
        ax.text(i, TOP - 0.05, f"{off.sum()} of {len(v)} infeasible\n(score > 1, shown at the top)", fontsize=7, ha="center", va="top")
    if len(v) >= 5 and not off.sum() > len(v) / 2: ax.hlines(np.median(v), i - 0.25, i + 0.25, color=c, lw=2)
ax.axhline(D["floor"], color="k", lw=0.8, ls=":"); ax.text(4.45, D["floor"] + 0.004, "analytic Pt floor", fontsize=7, ha="right")
ax.set_xticks(range(len(cols))); ax.set_xticklabels([c[0] for c in cols], fontsize=8); ax.set_ylim(0.49, TOP + 0.005)
ax.set_ylabel("best objective (lower is better)"); ax.grid(alpha=0.3, axis="y")
ax.set_title("Decahedron (318 atoms, 30 orbits): final results; bars = medians", fontsize=10)
plt.tight_layout(); plt.savefig("results/figures/fig6_decahedron_results.png", dpi=150); plt.close()
for a, b in (("fig6_decahedron_results.png", "decahedron_results.png"), ("fig5_chgnet_v3.png", "chgnet_transfer.png"), ("fig4_v3_series.png", "coupling_series.png")):
    shutil.copy(f"results/figures/{a}", f"../../../docs/{b}")
print("ok")
