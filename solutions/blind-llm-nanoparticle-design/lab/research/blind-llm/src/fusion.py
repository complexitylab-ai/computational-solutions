"""Symmetric A<->L arm: each round L proposes 5 designs, then the surrogate A proposes 5 (sequentially, refitted on ALL
history incl. L's). Both see everything. Same anonymization as pilot.py.
  python3 fusion.py spec <shape>
  python3 fusion.py step <shape> <tag> <round_json>   -> evaluates L's 5, runs A's 5, prints all 10 (anonymized)
Log: results/fusion_<shape>_<tag>.jsonl
"""
import sys, json, os, numpy as np
cmd, shape = sys.argv[1], sys.argv[2]
TAG = sys.argv[3] if len(sys.argv) > 3 else ""; FN = sys.argv[4] if len(sys.argv) > 4 else None
sys.argv = ["pt3run.py", shape]
import pt3run as R
from scipy.stats import norm
ANON = {"M0": "Pt", "M1": "Cu", "M2": "Au", "M3": "Ni", "M4": "Pd"}; REV = {v: k for k, v in ANON.items()}
LOG = f"results/fusion_{shape}_{TAG}.jsonl"

def spec():
    import subprocess
    t = subprocess.run(["python3", "src/pilot.py", "spec", shape], capture_output=True, text=True).stdout
    i = t.find("Budget:"); j = t.find("Reply format")
    t = t[:i] + ("Budget: 50 evaluations in 5 rounds. In each round YOU propose 5 designs; then a partner algorithm A "
                 "(a statistical surrogate model refitted on ALL results so far, yours included) proposes 5 more. "
                 "After each round you receive the results of all 10 designs, and the orbit assignments of A's designs. "
                 "A will also see your results. You may build on, correct or ignore A's designs.\n") + t[j:]
    return t.replace("exactly 10 designs", "exactly 5 designs")

def propose(hist, seen, rng):
    """One proposal of the generic multi-channel surrogate A (identical logic to pt3run.run_sur's loop body)."""
    NO, PAIRS = R.NO, R.PAIRS
    def rand_valid(): return R.repair(list(rng.integers(0, 5, NO)))
    F = np.array([R.feats(h["x"]) for h in hist])
    ys = np.array([h["strain"] if np.isfinite(h["strain"]) else 0.0 for h in hist])
    Ws, bs, rs = R.fit_ens(F, ys, rng)
    ch = {}
    for key in PAIRS:
        kk = f"{key[0]}-{key[1]}"; rows = [i for i, h in enumerate(hist) if kk in h["dE"]]
        if len(rows) >= 4: ch[key] = R.fit_ens(F[rows], np.array([min(hist[i]["dE"][kk], 1.0) for i in rows]), rng)
    alld = [min(v, 1.0) for h in hist for v in h["dE"].values()]
    prior = (np.mean(alld) if alld else 0.0, np.std(alld) + 0.1 if alld else 0.5)
    def score(x):
        f = R.feats(x); ps = f @ Ws.T + bs; mu, sd = ps.mean(), np.sqrt(ps.std() ** 2 + rs ** 2) + 1e-4
        p = norm.cdf((-0.01 - mu) / sd) - norm.cdf((-0.03 - mu) / sd)
        for (o, k) in PAIRS:
            if x[o] != 0 or x[k] == 0: continue
            if (o, k) in ch:
                Wd, bd, rd = ch[(o, k)]; pd_ = f @ Wd.T + bd; m_, s_ = pd_.mean(), np.sqrt(pd_.std() ** 2 + rd ** 2) + 1e-4
            else: m_, s_ = prior
            p *= norm.cdf((m_ - 0.05) / s_)
        return (R.pt_frac_of(x) + R.W * abs(mu - R.TARGET)) if p >= 0.5 else 1.0 + (1.0 - p)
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
            y = R.repair(y); sy = score(y)
            if sy <= sx or rng.random() < np.exp(-(sy - sx) / T): x, sx = y, sy
            if sx < best_s and tuple(x) not in seen: best_x, best_s = list(x), sx
    if best_x is None:
        best_x = rand_valid()
        while tuple(best_x) in seen: best_x = rand_valid()
    return best_x

def line(name, r):
    dE = {k: round(v, 3) for k, v in r["dE"].items()}
    return (f"{name}: obj {r['obj']:.4f} | M0 fraction {r['pt_frac']:.3f} | surface M0 {r['surf_pt']:.2f} | "
            f"strain {r['strain']*100:+.2f}% | feasible {r['feasible']} | dE per pair (surface-subsurface orbit): {dE}")

def anon(x): return {str(o): REV[R.ELS[v]] for o, v in enumerate(x)}

def step(fn):
    hist = [json.loads(l) for l in open(LOG)] if os.path.exists(LOG) else []
    rnd = 1 + (max([h["round"] for h in hist]) if hist else 0)
    seen = {tuple(h["x"]) for h in hist}
    txt = open(fn).read(); data = json.loads(txt[txt.find("{"): txt.rfind("}") + 1])
    out = ["L designs:"]
    def rec(who, name, x):
        r = R.evaluate(x); r.update(who=who, name=name, round=rnd, design_anon=anon(x)); hist.append(r); seen.add(tuple(x))
        with open(LOG, "a") as f: f.write(json.dumps(r) + "\n")
        return r
    for d in data["designs"][:5]:
        x = R.repair([R.ELS.index(ANON[d["orbits"].get(str(o), "M0")]) for o in range(R.NO)])
        out.append(line(d.get("name", "?"), rec("L", d.get("name"), x)))
    out.append("Partner-algorithm (A) designs, chosen after seeing all results above:")
    rng = np.random.default_rng(1000 * rnd + sum(map(ord, shape + TAG)))
    for i in range(5):
        x = propose(hist, seen, rng); nm = f"A_r{rnd}_{i+1}"
        r = rec("A", nm, x)
        out.append(line(nm, r) + " | orbits " + json.dumps(anon(x)))
    print("\n".join(out))

if __name__ == "__main__":
    if cmd == "spec": print(spec())
    else: step(FN)
