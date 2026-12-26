"""Rebuild every published number and figure of the QVIT-H9 case from the two stored run databases.

    python reproduce.py [--data DIR]          (DIR defaults to ../../../../data/runs)

No optimizer is run and no benchmark library is needed. The script
  1. verifies the databases against data/SHA256SUMS,
  2. verifies the frozen files against FREEZE_H9.txt,
  3. checks that every stored run was produced by the published source files (the `code.sources` hash in each
     run's identity covers file names and contents, so it does not depend on where the files are placed),
  4. recomputes the held-out comparison, budget curves, crossover points and Gallagher diagnostics,
  5. writes results/blind_h9.md, results/ablation_f21_f22.md, results/reproduce_check.json and the figures in
     ../../../../docs and results/,
  6. checks the table headers, rows and sentence fragments listed in claims.py against the two README pages.
Exit status 0 means every check passed.

Runs are selected by the fields stored in their identities, not by recomputed run keys: a run key also hashes the
computational environment, which differs from machine to machine.
"""
import argparse, hashlib, json, os, sqlite3, sys
from collections import defaultdict
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
QVIT = os.path.dirname(HERE)
CASE = os.path.abspath(os.path.join(QVIT, "..", "..", ".."))
sys.path.insert(0, os.path.join(QVIT, "src"))
from complexitylab.runner import sha256_files            # noqa: E402  (shared package of the first case)
from complexitylab.analysis.measures import score, auc   # noqa: E402

F = list(range(1, 25)); DIMS = (5, 20)
GROUPS = {"Separable (f1–f5)": range(1, 6), "Low or moderate conditioning (f6–f9)": range(6, 10),
          "High conditioning, unimodal (f10–f14)": range(10, 15),
          "Multimodal, adequate global structure (f15–f19)": range(15, 20),
          "Multimodal, weak global structure (f20–f24)": range(20, 25)}
H9_NAME = "qcore_h9.QVIT-H9 (H7 + ensemble-dependent decoherence)"
IPOP_NAME = "ipop-cma-es (pycma)"
ABL_NAME = "qcore_abl (H9 ablation)"
VARIANTS = {"V1_rank": "Rank weights instead of Boltzmann weights", "V2_nochirp": "No Heller chirp",
            "V3_nomedian": "No median-stagnation restart", "V4_noexc": "No few-mode excitations"}
CELLS = [(21, 5), (22, 5), (21, 20), (22, 20)]

CLAIMS_FILE = os.path.join(HERE, "claims.py")    # claim templates for the README pages


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(path):
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    rows = [(json.loads(i), json.loads(r)) for i, r in con.execute("select identity, result from runs")]
    con.close()
    return rows


def sg(x, nd=2):
    """Signed number with a typographic minus, as written on the pages."""
    return f"{x:+.{nd}f}".replace("-", "−")


def boot(x, n=10000, seed=0):
    """Mean and paired 95% bootstrap interval over instances (same procedure as blind9_analyze.py)."""
    rng = np.random.default_rng(seed); idx = rng.integers(0, x.size, size=(n, x.size))
    b = x[idx].mean(axis=1); return float(x.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def coverage(H, B):
    """Fraction of (run, target) pairs reached within B evaluations, %."""
    return 100.0 * float(((H >= 0) & (H <= B)).mean())


def crossover(Hq, Hi, bmax):
    """Smallest budget from which H9 stays strictly ahead of IPOP up to bmax (curves are step functions)."""
    steps = np.unique(np.concatenate([Hq[Hq >= 0], Hi[Hi >= 0], [bmax]]))
    steps = steps[steps <= bmax]
    q = np.searchsorted(np.sort(Hq[Hq >= 0]), steps, side="right") / Hq.size
    i = np.searchsorted(np.sort(Hi[Hi >= 0]), steps, side="right") / Hi.size
    behind = np.nonzero(q <= i)[0]
    return int(steps[behind[-1] + 1]) if behind.size else int(steps[0])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--data", default=os.path.join(CASE, "data", "runs"))
    a = ap.parse_args()
    checks = {}

    # 1. databases
    sums = dict(reversed(l.split()) for l in open(os.path.join(CASE, "data", "SHA256SUMS")) if l.strip())
    for name in ("runs/blind9.sqlite", "runs/abl.sqlite"):
        checks[f"checksum {name}"] = sha256(os.path.join(a.data, os.path.basename(name))) == sums[name]

    # 2. frozen files (the manifest lists the paths of the original working folder; files are matched by name)
    where = {"run_blind9.py": os.path.join(HERE, "run_blind9.py"),
             "experiment.py": os.path.join(CASE, "..", "quantum-inspired-optimization", "lab", "research", "qpso",
                                           "01_quantum_inspired", "src", "qiopt", "experiment.py")}
    for line in open(os.path.join(QVIT, "FREEZE_H9.txt")):
        p = line.split()
        if len(p) == 2 and len(p[0]) == 64:
            base = os.path.basename(p[1]); path = where.get(base, os.path.join(QVIT, "src", base))
            checks[f"frozen {base}"] = os.path.exists(path) and sha256(path) == p[0]

    blind = load(os.path.join(a.data, "blind9.sqlite")); abl = load(os.path.join(a.data, "abl.sqlite"))

    # 3. stored runs were produced by the published sources
    src = lambda *names: sha256_files([os.path.join(QVIT, "src", n) for n in names])
    h9_src = src("qcore_h9.py", "qcore_h2.py", "qcore_h.py", "qcore.py")
    abl_src = src("qcore_abl.py", "qcore_h2.py", "qcore_h.py", "qcore.py")
    checks["blind runs: H9 source hash"] = all(i["code"]["sources"] == h9_src for i, _ in blind if i["algorithm"]["name"] == H9_NAME)
    checks["ablation runs: source hash"] = all(i["code"]["sources"] == abl_src for i, _ in abl if i["algorithm"]["name"] == ABL_NAME)
    ipop_src = sha256_files([where["experiment.py"]])
    checks["IPOP-CMA-ES runs (both databases): source hash"] = all(
        i["code"]["sources"] == ipop_src for i, _ in blind + abl if i["algorithm"]["name"] == IPOP_NAME)
    import complexitylab
    pkg = os.path.dirname(complexitylab.__file__)
    shared = sha256_files([os.path.join(pkg, p) for p in ("benchmarks/bbob.py", "analysis/measures.py", "runner.py")], root=pkg)
    checks["all runs: shared computation modules hash"] = all(i["code"]["shared_computation_modules"] == shared for i, _ in blind + abl)
    checks["all runs: one of the three algorithms"] = all(i["algorithm"]["name"] in (H9_NAME, IPOP_NAME, ABL_NAME) for i, _ in blind + abl)

    # 4a. held-out comparison
    runs = defaultdict(list)                                   # (alg, d, f, inst) -> [(seed, hits)]
    for i, r in blind:
        alg = "h9" if i["algorithm"]["name"] == H9_NAME else ("ipop" if i["algorithm"]["name"] == IPOP_NAME else None)
        p = i["problem"]; runs[(alg, p["dimension"], p["function"], p["instance"])].append((i["seed"], np.array(r["hits"])))
    INST = sorted({k[3] for k in runs})
    checks["blind design: 2,880 runs, 15 instances, 2 seeds"] = (len(blind) == 2880 and INST == list(range(171, 186))
                                                                 and all(len(v) == 2 for v in runs.values()))
    val = {}; rep = ["# Held-out comparison: QVIT-H9 vs IPOP-CMA-ES", "",
                     "Rebuilt by `experiments/reproduce.py` from `blind9.sqlite`. 24 BBOB functions, instances 171–185, "
                     "two seeds per instance for both algorithms, budget 10⁴·d evaluations, 51 targets per run. "
                     "Scores are percentages of targets reached; differences are in percentage points with paired 95% "
                     "bootstrap intervals over the 15 instances (10,000 resamples). Protocol: Amendment 16.", ""]
    curves = {}; group_diff = {}
    for d in DIMS:
        S = {alg: np.array([[np.mean([100 * score(h) for _, h in sorted(runs[(alg, d, f, i)], key=lambda t: t[0])])
                             for i in INST] for f in F]) for alg in ("h9", "ipop")}
        q, ip = S["h9"], S["ipop"]
        m, lo, hi = boot((q - ip).mean(axis=0))
        val.update({f"mean_h9_d{d}": q.mean(), f"mean_ipop_d{d}": ip.mean(), f"gain_d{d}": m, f"ci_lo_d{d}": lo, f"ci_hi_d{d}": hi})
        rep += [f"## d = {d}", "", "| | QVIT-H9 | IPOP-CMA-ES | Difference [95% CI] | Pre-set criterion | Met |", "|---|---:|---:|---|---|---|",
                f"| **Mean, 24 functions** | {q.mean():.2f}% | {ip.mean():.2f}% | **{m:+.2f}** [{lo:+.2f}, {hi:+.2f}] | {'≥ +2' if d == 20 else '> 0'} | {'yes' if (m >= 2 if d == 20 else m > 0) else 'no'} |"]
        for gi, (g, fs) in enumerate(GROUPS.items(), 1):
            ix = [f - 1 for f in fs]; gm, glo, ghi = boot((q[ix] - ip[ix]).mean(axis=0))
            group_diff[(d, gi)] = gm; val[f"worst_d{d}"] = min(val.get(f"worst_d{d}", 1e9), gm)
            if gi in (4, 5):
                val.update({f"g{gi}_d{d}": gm, f"g{gi}_lo_d{d}": glo, f"g{gi}_hi_d{d}": ghi})
            rep.append(f"| {g} | {q[ix].mean():.2f}% | {ip[ix].mean():.2f}% | {gm:+.2f} [{glo:+.2f}, {ghi:+.2f}] | ≥ −2 | {'yes' if gm >= -2 else '**no**'} |")
        keep = [f - 1 for f in F if f not in (3, 4)]; rm_, rlo, rhi = boot((q[keep] - ip[keep]).mean(axis=0))
        val.update({f"rest22_d{d}": rm_, f"rest22_lo_d{d}": rlo, f"rest22_hi_d{d}": rhi})
        rep += ["", "Per function (QVIT-H9 / IPOP-CMA-ES, % of targets):", "",
                "| " + " | ".join(f"f{f}" for f in F[:12]) + " |", "|" + "---:|" * 12,
                "| " + " | ".join(f"{q[f-1].mean():.0f} / {ip[f-1].mean():.0f}" for f in F[:12]) + " |", "",
                "| " + " | ".join(f"f{f}" for f in F[12:]) + " |", "|" + "---:|" * 12,
                "| " + " | ".join(f"{q[f-1].mean():.0f} / {ip[f-1].mean():.0f}" for f in F[12:]) + " |", ""]
        for f in (3, 4, 21):
            val[f"f{f}_h9_d{d}"] = q[f - 1].mean(); val[f"f{f}_ipop_d{d}"] = ip[f - 1].mean()
        # budget curves, crossover, speed, AUC
        Hall = {alg: np.array([h for (al, dd, f, i), v in runs.items() if al == alg and dd == d for _, h in v]) for alg in ("h9", "ipop")}
        bmax = 10000 * d; cx = crossover(Hall["h9"], Hall["ipop"], bmax)
        val[f"cross_d{d}"] = cx; val[f"cross_d{d}_round"] = int(round(cx, -4)); val[f"cross_pct_d{d}"] = 100 * cx / bmax
        if d == 20:
            val["at20k_h9_d20"] = coverage(Hall["h9"], 20000); val["at20k_ipop_d20"] = coverage(Hall["ipop"], 20000)
        grid = np.unique(np.linspace(0, bmax, 801).astype(int))
        curves[d] = (grid, [coverage(Hall["h9"], b) for b in grid], [coverage(Hall["ipop"], b) for b in grid], cx)
        hf = lambda alg, f: np.array([h for i in INST for _, h in sorted(runs[(alg, d, f, i)], key=lambda t: t[0])])
        ratios = []
        rep += [f"Cost (d = {d}): QVIT-H9 overtakes IPOP-CMA-ES at {cx:,} evaluations ({100 * cx / bmax:.0f}% of the budget) "
                f"and stays ahead to the end. At 20,000 evaluations: QVIT-H9 {coverage(Hall['h9'], 20000):.1f}%, "
                f"IPOP-CMA-ES {coverage(Hall['ipop'], 20000):.1f}%.", ""]
        for f in (1, 10, 12):
            lq = np.median(np.where(hf("h9", f)[:, -1] >= 0, hf("h9", f)[:, -1], np.inf))
            li = np.median(np.where(hf("ipop", f)[:, -1] >= 0, hf("ipop", f)[:, -1], np.inf))
            ratios.append(lq / li); rep.append(f"- f{f}: median evaluations to 10⁻⁸ — QVIT-H9 {lq:,.0f}, IPOP-CMA-ES {li:,.0f} (ratio {lq / li:.2f})")
        aq = np.mean([auc(hf("h9", f), d).mean() for f in F]); ai = np.mean([auc(hf("ipop", f), d).mean() for f in F])
        val[f"auc_h9_d{d}"] = aq; val[f"auc_ipop_d{d}"] = ai; val.setdefault("_ratios", []).extend(ratios)
        rep += [f"- Mean AUC over 24 functions (log budget scale): QVIT-H9 {aq:.3f}, IPOP-CMA-ES {ai:.3f}", ""]
    val["speed_min"] = min(val["_ratios"]); val["speed_max"] = max(val.pop("_ratios"))
    rep += ["## Post hoc diagnostic: the 22 functions other than f3 and f4", "",
            "Not specified in the protocol; added after review. Mean difference over the 22 functions other than "
            "Rastrigin (f3) and Büche–Rastrigin (f4), same bootstrap:", "",
            f"- d = 5: {sg(val['rest22_d5'])} [{sg(val['rest22_lo_d5'])}, {sg(val['rest22_hi_d5'])}]",
            f"- d = 20: {sg(val['rest22_d20'])} [{sg(val['rest22_lo_d20'])}, {sg(val['rest22_hi_d20'])}]", "",
            "Both intervals include zero. This comparison does not establish equivalence.", "",
            "## Verdict on the pre-set criteria (Amendment 16)", "",
            "- Mean gain: met in both dimensions.",
            "- Every group ≥ −2 points: not met — group f15–f19 in both dimensions.",
            "- Second instance seed: the seed of instance i with offset +1 equals the seed of instance i+1 with offset 0. "
            "The problems differ, but the bootstrap does not model this possible dependence.", ""]
    open(os.path.join(QVIT, "results", "blind_h9.md"), "w").write("\n".join(rep) + "\n")

    # 4b. Gallagher diagnostics (same resampling order as abl_analyze.py)
    A = defaultdict(dict); AH = {}                               # (f, d, variant) -> {inst: score}; raw hits
    for i, r in abl:
        v = i["algorithm"].get("variant", "ipop") if i["algorithm"]["name"] == ABL_NAME else "ipop"
        p = i["problem"]; A[(p["function"], p["dimension"], v)][p["instance"]] = 100 * score(np.array(r["hits"]))
        AH[(p["function"], p["dimension"], v, p["instance"])] = np.array(r["hits"])
    AI = sorted(A[(21, 5, "V0")]); T = {k: np.array([v[i] for i in AI]) for k, v in A.items()}
    checks["ablation design: 480 runs, instances 11–30"] = len(abl) == 480 and AI == list(range(11, 31))
    rng = np.random.default_rng(0)
    def ci(x):
        b = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)]; return np.percentile(b, [2.5, 97.5])
    names = ["ipop", "V0"] + list(VARIANTS); diff = {}
    for v in names:
        for f, d in CELLS:
            if v != "V0":
                dd = T[(f, d, v)] - T[(f, d, "V0")]; lo, hi = ci(dd); diff[(v, f, d)] = (dd.mean(), lo, hi)
    gap0 = sum(T[(f, d, "V0")].mean() - T[(f, d, "ipop")].mean() for f, d in CELLS)
    same = lambda f, d, v, how: sum(how(AH[(f, d, "V0", k)], AH[(f, d, v, k)]) for k in AI)
    val["f21_noexc_same_count"] = same(21, 20, "V4_noexc", lambda x, y: (x >= 0).sum() == (y >= 0).sum())
    val["f21_noexc_identical"] = same(21, 20, "V4_noexc", np.array_equal)
    val["f21_nomedian_identical"] = same(21, 20, "V3_nomedian", np.array_equal)
    val["f22_nomedian_identical"] = same(22, 5, "V3_nomedian", np.array_equal) + same(22, 20, "V3_nomedian", np.array_equal) \
        + same(21, 5, "V3_nomedian", np.array_equal)
    val.update({"abl_v0_f21_d20": T[(21, 20, "V0")].mean(), "abl_ipop_f21_d20": T[(21, 20, "ipop")].mean(),
                "abl_rank_f21_d20": diff[("V1_rank", 21, 20)][0], "abl_chirp_f21_d20": diff[("V2_nochirp", 21, 20)][0],
                "abl_exc_f22_d5": diff[("V4_noexc", 22, 5)][0], "abl_exc_lo_f22_d5": diff[("V4_noexc", 22, 5)][1],
                "abl_exc_hi_f22_d5": diff[("V4_noexc", 22, 5)][2]})
    for v in VARIANTS:
        val[f"abl_share_{v}"] = 100 * (gap0 - sum(T[(f, d, v)].mean() - T[(f, d, "ipop")].mean() for f, d in CELLS)) / gap0
    ab = ["# Gallagher diagnostics: one mechanism at a time (exploratory)", "",
          "Rebuilt by `experiments/reproduce.py` from `abl.sqlite`. Development instances 11–30 (not held out), one run per "
          "instance, budget 10⁴·d. Each variant changes one mechanism of QVIT-H9. Change versus full H9 in percentage points, "
          "with paired 95% bootstrap intervals over 20 instances. Protocol: Amendment 17.", "",
          "| | " + " | ".join(f"f{f}, d = {d}" for f, d in CELLS) + " | Share of the summed H9 lead removed |", "|---|" + "---|" * (len(CELLS) + 1),
          "| QVIT-H9 (full) | " + " | ".join(f"**{T[(f, d, 'V0')].mean():.1f}%**" for f, d in CELLS) + " | — |",
          "| IPOP-CMA-ES | " + " | ".join(f"{T[(f, d, 'ipop')].mean():.1f}%" for f, d in CELLS) + " | — |"]
    for v, label in VARIANTS.items():
        g = sum(T[(f, d, v)].mean() - T[(f, d, "ipop")].mean() for f, d in CELLS)
        ab.append(f"| {label} | " + " | ".join(f"{diff[(v, f, d)][0]:+.1f} [{diff[(v, f, d)][1]:+.1f}, {diff[(v, f, d)][2]:+.1f}]" for f, d in CELLS)
                  + f" | {100 * (gap0 - g) / gap0:.0f}% |")
    ab += ["", f"Reading: on f21 in 20 dimensions, switching off the excitations left the number of targets reached unchanged in "
           f"{val['f21_noexc_same_count']} of 20 instances, though the evaluation counts at which targets were reached differed in "
           f"{20 - val['f21_noexc_identical']} of 20; switching off the median-stagnation restart gave identical runs in all 80 "
           f"instance pairs of the four cells ({val['f21_nomedian_identical'] + val['f22_nomedian_identical']} of 80). Replacing Boltzmann weights with rank weights or removing the Heller chirp each lowers the score "
           "by about 13 points, with intervals that include zero. On f22 in 5 dimensions the few-mode excitations carry the lead. "
           "These are separate comparisons and their effects cannot be added.", ""]
    open(os.path.join(QVIT, "results", "ablation_f21_f22.md"), "w").write("\n".join(ab) + "\n")

    # 5. figures and comparison with quoted numbers
    import figures
    figures.budget(curves, os.path.join(CASE, "docs", "targets_by_budget.png"))
    figures.groups(group_diff, list(GROUPS), os.path.join(CASE, "docs", "blind_by_group.png"))
    figures.ablation(diff, VARIANTS, os.path.join(QVIT, "results", "gallagher_diagnostics.png"))
    val.update(n_blind=len(blind), n_abl=len(abl), n_instances=len(INST),
               first_instance=INST[0], last_instance=INST[-1])
    ns = {}; exec(open(CLAIMS_FILE).read(), ns)
    for page, claims in ns["claims"](val, sg).items():
        text = open(os.path.join(CASE, page)).read()
        for c in claims:
            checks[f"claim in {page}: {c[:70]}"] = c in text
    out = {"checks": checks, "values": {k: (round(float(v), 4) if not isinstance(v, int) else v) for k, v in val.items()},
           "all_passed": all(checks.values())}
    json.dump(out, open(os.path.join(QVIT, "results", "reproduce_check.json"), "w"), indent=1, ensure_ascii=False)
    for k, ok in checks.items():
        print(("PASS " if ok else "FAIL ") + k)
    print(f"crossover: d=5 {val['cross_d5']:,} evaluations, d=20 {val['cross_d20']:,} evaluations")
    print("ALL CHECKS PASSED" if out["all_passed"] else "SOME CHECKS FAILED")
    return 0 if out["all_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
