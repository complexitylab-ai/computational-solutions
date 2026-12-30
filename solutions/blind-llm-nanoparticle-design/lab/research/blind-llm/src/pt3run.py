"""Open-representation Pt probe runner (see GATE.md). Resumable: every (shape, mode, seed) result is saved to results/ and skipped if present.
Usage: python3 pt3run.py <shape> concepts|sur|tpe|ref <seeds comma-separated> [budget]
"""
import sys, os, json, time, numpy as np, asap3
from ase.optimize import FIRE
from ase.data import atomic_numbers
import pt3geo
os.makedirs("results", exist_ok=True)
ELS = ["Pt", "Ni", "Cu", "Pd", "Au"]; Z = np.array([atomic_numbers[e] for e in ELS]); TARGET, W = -0.02, 2.0
shape = sys.argv[1]; G = pt3geo.analyse(shape)
N, orb, NO = G["N"], G["orb"], G["NO"]; o_layer, o_cn, o_size = G["o_layer"], G["o_cn"], G["o_size"]
SURF = np.flatnonzero(G["surf"]); NSURF = len(SURF); pos0 = G["atoms"].positions.copy(); PAIRS = G["pairs"]; SP = G["surf_pairs"]
SURF_ORB = np.flatnonzero(o_layer == 0)
atoms = G["atoms"].copy(); atoms.set_atomic_numbers(Z[np.arange(N) % 5]); atoms.calc = asap3.EMT()
STATS = {"relax": 0, "noconv": 0}

def relax(numbers):
    atoms.set_atomic_numbers(numbers); atoms.positions = pos0
    o = FIRE(atoms, logfile=None); o.run(fmax=0.02, steps=800); STATS["relax"] += 1
    if np.linalg.norm(atoms.get_forces(), axis=1).max() > 0.02: STATS["noconv"] += 1
    return atoms.get_potential_energy(), atoms.positions.copy()

def surf_d(numbers, pos):
    m = (numbers[SP[:, 0]] == 78) & (numbers[SP[:, 1]] == 78)
    return np.linalg.norm(pos[SP[m, 0]] - pos[SP[m, 1]], axis=1).mean() if m.any() else np.nan
_, p_ref = relax(np.full(N, 78)); D_REF = surf_d(np.full(N, 78), p_ref)

def surf_pt_of(x): return float(sum(o_size[o] for o in SURF_ORB if x[o] == 0) / NSURF)
def pt_frac_of(x): return float(sum(o_size[o] for o in range(NO) if x[o] == 0) / N)
FLOOR = None
def repair(x):
    """Make the analytic surface constraint hold: turn the largest non-Pt surface orbits into Pt until surf_pt >= 0.9."""
    x = list(x)
    while surf_pt_of(x) < 0.9 - 1e-12:
        cand = [o for o in SURF_ORB if x[o] != 0]; o = max(cand, key=lambda o: o_size[o]); x[o] = 0
    return x
def analytic_floor():
    # smallest Pt fraction with surf_pt >= 0.9: interior all non-Pt, the largest set of small surface orbits non-Pt
    best = 1.0; sizes = sorted([(o_size[o], o) for o in SURF_ORB])
    from itertools import combinations
    for r in range(len(sizes) + 1):
        for comb in combinations([o for _, o in sizes], r):
            if sum(o_size[o] for o in comb) <= 0.1 * NSURF + 1e-9:
                best = min(best, (NSURF - sum(o_size[o] for o in comb)) / N)
    return best
FLOOR = analytic_floor()

def evaluate(x):
    x = [int(v) for v in x]; numbers = Z[np.array(x)[orb]]
    E, pos = relax(numbers); d = surf_d(numbers, pos); strain = float(d / D_REF - 1) if np.isfinite(d) else np.nan
    dE = {}
    for (o, k), (s, j) in PAIRS.items():
        if x[o] != 0 or x[k] == 0: continue
        sw = numbers.copy(); sw[s], sw[j] = sw[j], sw[s]; dE[f"{o}-{k}"] = float(relax(sw)[0] - E)
    stab = min(dE.values()) if dE else np.inf
    sp = surf_pt_of(x); pf = pt_frac_of(x)
    viol = max(0.0, 0.9 - sp) + (1.0 if not np.isfinite(strain) else max(0.0, strain + 0.01) / 0.01 + max(0.0, -0.03 - strain) / 0.01) \
           + max(0.0, 0.05 - stab) / 0.1
    feas = viol == 0.0
    obj = pf + W * abs(strain - TARGET) if feas else 1.0 + viol
    return {"x": x, "pt_frac": pf, "surf_pt": sp, "strain": strain, "dE": dE, "min_dE": float(stab), "feasible": bool(feas), "obj": float(obj)}

# ---------------- generic multi-channel surrogate A ----------------
CNS = sorted(set(o_cn[SURF_ORB].tolist()))
def feats(x):
    x = np.asarray(x); f = np.zeros(NO * 5); f[np.arange(NO) * 5 + x] = 1.0
    g = np.zeros(3 * 5)
    for o in range(NO): g[o_layer[o] * 5 + x[o]] += o_size[o] / N
    h = np.zeros(len(CNS) * 5)
    for o in SURF_ORB: h[CNS.index(o_cn[o]) * 5 + x[o]] += o_size[o] / NSURF
    return np.concatenate([f, g, h])

def fit_ens(F, y, rng, K=8):
    from sklearn.linear_model import RidgeCV, Ridge
    F, y = np.asarray(F), np.asarray(y)
    alpha = RidgeCV(alphas=np.logspace(-4, 3, 15)).fit(F, y).alpha_ if len(y) >= 5 else 10.0
    W_, b_ = [], []
    for _ in range(K):
        idx = rng.integers(0, len(y), len(y)); m = Ridge(alpha=alpha).fit(F[idx], y[idx]); W_.append(m.coef_); b_.append(m.intercept_)
    full = Ridge(alpha=alpha).fit(F, y); resid = float(np.std(y - full.predict(F))) if len(y) > 2 else 0.1
    return np.array(W_), np.array(b_), resid

def run_sur(B, seed, n0=10):
    from scipy.stats import norm
    rng = np.random.default_rng(seed); hist, seen = [], set()
    def rand_valid(): return repair(list(rng.integers(0, 5, NO)))
    def add(x):
        seen.add(tuple(x)); hist.append(evaluate(x))
    while len(hist) < n0:
        x = rand_valid()
        if tuple(x) not in seen: add(x)
    while len(hist) < B:
        F = np.array([feats(h["x"]) for h in hist])
        ys = np.array([h["strain"] if np.isfinite(h["strain"]) else 0.0 for h in hist])
        Ws, bs, rs = fit_ens(F, ys, rng)
        ch = {}
        for key in PAIRS:
            kk = f"{key[0]}-{key[1]}"; rows = [i for i, h in enumerate(hist) if kk in h["dE"]]
            if len(rows) >= 4: ch[key] = fit_ens(F[rows], np.array([min(hist[i]["dE"][kk], 1.0) for i in rows]), rng)
        alld = [min(v, 1.0) for h in hist for v in h["dE"].values()]
        prior = (np.mean(alld) if alld else 0.0, np.std(alld) + 0.1 if alld else 0.5)
        def score(x):
            f = feats(x); ps = f @ Ws.T + bs; mu, sd = ps.mean(), np.sqrt(ps.std() ** 2 + rs ** 2) + 1e-4
            p = norm.cdf((-0.01 - mu) / sd) - norm.cdf((-0.03 - mu) / sd)
            for (o, k) in PAIRS:
                if x[o] != 0 or x[k] == 0: continue
                if (o, k) in ch:
                    Wd, bd, rd = ch[(o, k)]; pd_ = f @ Wd.T + bd; m_, s_ = pd_.mean(), np.sqrt(pd_.std() ** 2 + rd ** 2) + 1e-4
                else: m_, s_ = prior
                p *= norm.cdf((m_ - 0.05) / s_)
            return (pt_frac_of(x) + W * abs(mu - TARGET)) if p >= 0.5 else 1.0 + (1.0 - p)
        feas = [h for h in hist if h["feasible"]]
        starts = ([min(feas, key=lambda h: h["obj"])["x"]] if feas else []) + [min(hist, key=lambda h: h["obj"])["x"]] + [rand_valid() for _ in range(2)]
        best_x, best_s = None, np.inf
        for st in starts:
            x = list(st); sx = score(x)
            for step in range(1200):
                T = 0.05 * (0.001 / 0.05) ** (step / 1200)
                y = list(x); o = int(rng.integers(0, NO)); y[o] = int((y[o] + rng.integers(1, 5)) % 5)
                if rng.random() < 0.3:
                    o2 = int(rng.integers(0, NO)); y[o2] = int((y[o2] + rng.integers(1, 5)) % 5)
                y = repair(y); sy = score(y)
                if sy <= sx or rng.random() < np.exp(-(sy - sx) / T): x, sx = y, sy
                if sx < best_s and tuple(x) not in seen: best_x, best_s = list(x), sx
        if best_x is None:
            best_x = rand_valid()
            while tuple(best_x) in seen: best_x = rand_valid()
        add(best_x)
    return hist

def run_tpe(B, seed):
    import optuna; optuna.logging.set_verbosity(optuna.logging.WARNING); hist = []
    st = optuna.create_study(sampler=optuna.samplers.TPESampler(seed=seed, n_startup_trials=min(15, B // 3), multivariate=True))
    def f(tr):
        x = repair([ELS.index(tr.suggest_categorical(f"o{o}", ELS)) for o in range(NO)]); r = evaluate(x); hist.append(r); return r["obj"]
    st.optimize(f, n_trials=B); return hist

def concepts():
    P_, Ni, Cu, Pd, Au = range(5); out = {}
    low = min(SURF_ORB, key=lambda o: (o_cn[o], o_size[o]))
    def by_layer(l0, l1, l2, low_el=None):
        x = [[l0, l1, l2][o_layer[o]] for o in range(NO)]
        if low_el is not None: x[low] = low_el
        return repair(x)
    defs = {"Pt1@Ni": (P_, Ni, Ni), "Pt1@Cu": (P_, Cu, Cu), "Pt1@Pd": (P_, Pd, Pd), "Pt2@Ni": (P_, P_, Ni), "Pt2@Cu": (P_, P_, Cu),
            "Pt1/Pd-buffer@Ni": (P_, Pd, Ni), "Pt1/Ni-sub@Pd": (P_, Ni, Pd), "Pt1@Ni+Au-low": (P_, Ni, Ni, Au), "Pt1/Pd-buffer@Ni+Au-low": (P_, Pd, Ni, Au)}
    for k, v in defs.items(): out[k] = evaluate(by_layer(*v))
    return out

if __name__ == "__main__":
    mode = sys.argv[2]; t0 = time.time()
    meta = {"shape": shape, "N": N, "orbits": int(NO), "pairs": len(PAIRS), "floor": FLOOR, "D_REF": float(D_REF)}
    if mode == "concepts":
        fn = f"results/{shape}_concepts.json"
        if not os.path.exists(fn):
            c = concepts(); json.dump({"meta": meta, "concepts": c, "stats": STATS}, open(fn, "w"), indent=1)
        print(shape, "concepts done", meta, flush=True); sys.exit()
    B = int(sys.argv[4]) if len(sys.argv) > 4 else (300 if mode == "ref" else 50)
    for seed in map(int, sys.argv[3].split(",")):
        fn = f"results/{shape}_{mode}_{B}_{seed}.json"
        if os.path.exists(fn): print("skip", fn, flush=True); continue
        STATS["relax"] = STATS["noconv"] = 0; t1 = time.time()
        hist = run_tpe(B, seed) if mode == "tpe" else run_sur(B, seed)
        curve = {n: min(h["obj"] for h in hist[:n]) for n in (10, 20, 30, 50, 100, 200, 300) if n <= len(hist)}
        best = min(hist, key=lambda h: h["obj"])
        json.dump({"meta": meta, "mode": mode, "B": B, "seed": seed, "curve": curve, "best": best, "hist": hist, "stats": dict(STATS),
                   "time_s": time.time() - t1}, open(fn, "w"))
        print(f"{shape} {mode} B={B} seed {seed}: best {best['obj']:.4f} feasible {best['feasible']} | FIRE noconv {STATS['noconv']}/{STATS['relax']} | {time.time()-t1:.0f}s", flush=True)
