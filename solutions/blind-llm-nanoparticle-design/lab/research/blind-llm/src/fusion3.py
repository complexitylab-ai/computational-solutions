"""Confirmatory series v3 (see PROTOCOL_V3.md). Shape Dh. Compact feedback everywhere.
  python3 fusion3.py r1   <t> <round_json>          # shared round 1 of triple t (1..5) -> results/v3_t<t>_r1.jsonl
  python3 fusion3.py init <t> <arm>                 # arm in L, F, R: copy shared round 1 into results/v3_t<t>_<arm>.jsonl
  python3 fusion3.py step <t> <arm> <round_json>    # one round of an arm
"""
import sys, json, os, numpy as np
cmd, T = sys.argv[1], int(sys.argv[2])
ARM = sys.argv[3] if cmd in ("init", "step") else None
FN = sys.argv[4] if cmd == "step" else (sys.argv[3] if cmd == "r1" else None)
SHAPE = "Dh"
sys.argv = ["pt3run.py", SHAPE]
import pt3run as R
from scipy.stats import norm
from sklearn.linear_model import RidgeCV
PERM = {1: "Pd Cu Ni Au", 2: "Ni Pd Cu Au", 3: "Ni Au Cu Pd", 4: "Cu Au Pd Ni", 5: "Cu Ni Pd Au",
        6: "Pd Cu Au Ni", 7: "Ni Au Cu Pd", 8: "Ni Pd Au Cu", 9: "Au Cu Ni Pd", 10: "Au Cu Pd Ni"}
ANON = {"M0": "Pt", **{f"M{i+1}": e for i, e in enumerate(PERM[T].split())}}; REV = {v: k for k, v in ANON.items()}
LOG = f"results/v3_t{T}_{ARM}.jsonl" if ARM else f"results/v3_t{T}_r1.jsonl"
SCHED = {"L": (10, 0), "F": (6, 4), "R": (6, 4)}
LAYERNAME = {0: "surface", 1: "subsurface", 2: "deep"}
COMPACT = True

def parse(fn):
    txt = open(fn).read(); i = txt.find('{"designs"')
    if i < 0: i = txt.find("{")
    return json.JSONDecoder().raw_decode(txt[i:])[0]

def load(): return [json.loads(l) for l in open(LOG)] if os.path.exists(LOG) else []
def save(r):
    with open(LOG, "a") as f: f.write(json.dumps(r) + "\n")
def anon_nonPt(x): return {str(o): REV[R.ELS[v]] for o, v in enumerate(x) if v != 0}
def to_x(orbits): return R.repair([R.ELS.index(ANON[orbits.get(str(o), "M0")]) for o in range(R.NO)])

def line_full(name, r):
    dE = {k: round(v, 3) for k, v in r["dE"].items()}
    return (f"{name}: obj {r['obj']:.4f} | M0 fraction {r['pt_frac']:.3f} | surface M0 {r['surf_pt']:.2f} | "
            f"strain {r['strain']*100:+.2f}% | feasible {r['feasible']} | dE per pair (surface-subsurface orbit): {dE}")
def line_compact(name, r):
    d = r["dE"]; w = sorted(d.items(), key=lambda kv: kv[1])[:3]; nf = sum(v <= 0.05 for v in d.values())
    md = f"{min(d.values()):+.3f}" if d else "none"
    return (f"{name}: obj {r['obj']:.4f} | M0 fraction {r['pt_frac']:.3f} | surface M0 {r['surf_pt']:.2f} | "
            f"strain {r['strain']*100:+.2f}% | feasible {r['feasible']} | tested pairs {len(d)}, failed {nf} | min dE {md} | "
            f"weakest {{{', '.join(f'{k!r}: {v:.3f}' for k, v in w)}}}")
LINE = line_compact

# ---------- features on L's groups ----------
def default_groups(): return [[o for o in range(R.NO) if R.o_layer[o] == L] for L in (0, 1, 2)]
def make_feat(contract):
    groups = contract.get("groups") or default_groups()
    gsz = [sum(R.o_size[o] for o in g) for g in groups]
    inter = contract.get("interactions") or []
    def f(x):
        x = np.asarray(x); v = []
        for g, s in zip(groups, gsz):
            for m in range(1, 5): v.append(sum(R.o_size[o] for o in g if x[o] == m) / s)
        for a, b in inter:
            fa = sum(R.o_size[o] for o in groups[a] if x[o] != 0) / gsz[a]; fb = sum(R.o_size[o] for o in groups[b] if x[o] != 0) / gsz[b]
            v.append(fa * fb)
        lay = np.zeros(15)
        for o in range(R.NO): lay[R.o_layer[o] * 5 + x[o]] += R.o_size[o] / R.N
        return np.concatenate([np.array(v), lay])
    names = [f"g{i}:{REV[R.ELS[m]]}" for i in range(len(groups)) for m in range(1, 5)] + [f"g{a}xg{b}" for a, b in inter] \
        + [f"{LAYERNAME[L]}:{REV[R.ELS[m]]}" for L in range(3) for m in range(5)]
    return f, names, groups

# ---------- A: surrogate search inside the contract ----------
def propose(hist, seen, rng, contract):
    F_, _, groups = make_feat(contract)
    allowed = {o: [R.ELS.index(ANON[m]) for m in contract.get("allowed", {}).get(str(o), list(ANON))] for o in range(R.NO)}
    feas = [h for h in hist if h["feasible"]]
    ptmax = contract.get("pt_frac_max", min(h["pt_frac"] for h in feas) if feas else 1.0)
    PAIRS = R.PAIRS
    F = np.array([F_(h["x"]) for h in hist])
    ys = np.array([h["strain"] if np.isfinite(h["strain"]) else 0.0 for h in hist])
    Ws, bs, rs = R.fit_ens(F, ys, rng)
    ch = {}
    for key in PAIRS:
        kk = f"{key[0]}-{key[1]}"; rows = [i for i, h in enumerate(hist) if kk in h["dE"]]
        if len(rows) >= 4: ch[key] = R.fit_ens(F[rows], np.array([min(hist[i]["dE"][kk], 1.0) for i in rows]), rng)
    alld = [min(v, 1.0) for h in hist for v in h["dE"].values()]
    prior = (np.mean(alld), np.std(alld) + 0.1) if alld else (0.0, 0.5)
    def ok(x): return all(x[o] in allowed[o] or (R.o_layer[o] == 0 and x[o] == 0) for o in range(R.NO)) and R.pt_frac_of(x) <= ptmax + 1e-9
    def score(x):
        if not ok(x): return 9.0
        f = F_(x); ps = f @ Ws.T + bs; mu, sd = ps.mean(), np.sqrt(ps.std() ** 2 + rs ** 2) + 1e-4
        p = norm.cdf((-0.01 - mu) / sd) - norm.cdf((-0.03 - mu) / sd)
        for (o, k) in PAIRS:
            if x[o] != 0 or x[k] == 0: continue
            if (o, k) in ch:
                Wd, bd, rd = ch[(o, k)]; pd_ = f @ Wd.T + bd; m_, s_ = pd_.mean(), np.sqrt(pd_.std() ** 2 + rd ** 2) + 1e-4
            else: m_, s_ = prior
            p *= norm.cdf((m_ - 0.05) / s_)
        return (R.pt_frac_of(x) + R.W * abs(mu - R.TARGET)) if p >= 0.5 else 1.0 + (1.0 - p)
    def rand_ok():
        for _ in range(200):
            x = R.repair([int(rng.choice(allowed[o])) for o in range(R.NO)])
            if ok(x): return x
        return None
    starts = [h["x"] for h in sorted([h for h in hist if ok(h["x"])], key=lambda h: h["obj"])[:3]]
    starts += [s for s in (rand_ok() for _ in range(2)) if s is not None]
    best_x, best_s = None, np.inf
    for st in starts:
        x = list(st); sx = score(x)
        for step in range(1500):
            T = 0.05 * (0.001 / 0.05) ** (step / 1500); y = list(x)
            if rng.random() < 0.3 and groups:      # whole-group move
                g = groups[int(rng.integers(0, len(groups)))]; m = int(rng.integers(0, 5))
                for o in g: y[o] = m if m in allowed[o] else y[o]
            else:
                o = int(rng.integers(0, R.NO)); y[o] = int(rng.choice(allowed[o]))
            y = R.repair(y); sy = score(y)
            if sy <= sx or rng.random() < np.exp(-(sy - sx) / T): x, sx = y, sy
            if sx < best_s and tuple(x) not in seen: best_x, best_s = list(x), sx
    if best_x is None:
        best_x = rand_ok() or R.repair(list(rng.integers(0, 5, R.NO)))
    return best_x

def propose_random(hist, seen, rng, contract):
    allowed = {o: [R.ELS.index(ANON[m]) for m in contract.get("allowed", {}).get(str(o), list(ANON))] for o in range(R.NO)}
    feas = [h for h in hist if h["feasible"]]
    ptmax = contract.get("pt_frac_max", min(h["pt_frac"] for h in feas) if feas else 1.0)
    def ok(x): return all(x[o] in allowed[o] or (R.o_layer[o] == 0 and x[o] == 0) for o in range(R.NO)) and R.pt_frac_of(x) <= ptmax + 1e-9
    for _ in range(20000):
        x = R.repair([int(rng.choice(allowed[o])) for o in range(R.NO)])
        if ok(x) and tuple(x) not in seen: return x
    for _ in range(20000):                       # contract unsatisfiable at pt_frac_max: drop the ceiling (logged)
        x = R.repair([int(rng.choice(allowed[o])) for o in range(R.NO)])
        if tuple(x) not in seen: print("[R: pt_frac_max unsatisfiable, ceiling dropped]", file=sys.stderr); return x
    return R.repair(list(rng.integers(0, 5, R.NO)))

# ---------- summary for L ----------
def summary(hist, contract):
    out = ["", "=== Summary from partner algorithm A (all history) ==="]
    feas = sorted([h for h in hist if h["feasible"]], key=lambda h: h["obj"])
    out.append("Track 1, best feasible designs:")
    for h in feas[:3]: out.append(f"  {h['name']}: obj {h['obj']:.4f}, M0 {h['pt_frac']:.3f}, strain {h['strain']*100:+.2f}% | non-M0 {anon_nonPt(h['x'])}")
    if not feas: out.append("  none yet")
    ref = feas[0]["pt_frac"] if feas else 1.01
    near = sorted([h for h in hist if not h["feasible"] and h["pt_frac"] < ref - 1e-9], key=lambda h: h["obj"])
    out.append(f"Track 2, low-M0 near-misses (infeasible, M0 fraction below {ref:.3f}), closest to passing:")
    for h in near[:3]:
        fl = sorted([(k, v) for k, v in h["dE"].items() if v <= 0.05], key=lambda kv: kv[1])
        fails = f"{len(fl)} failing, weakest " + str({k: round(v, 3) for k, v in fl[:5]})
        sv = "" if -0.03 <= h["strain"] <= -0.01 else " (strain outside window)"
        out.append(f"  {h['name']}: obj {h['obj']:.4f}, M0 {h['pt_frac']:.3f}, strain {h['strain']*100:+.2f}%{sv}, {fails} | non-M0 {anon_nonPt(h['x'])}")
    if not near: out.append("  none")
    F_, names, groups = make_feat(contract)
    gtxt = "; ".join(f"g{i}={g}" for i, g in enumerate(groups))
    out.append(f"Regression on groups ({gtxt}). Coefficient = change if the whole group is that metal instead of M0.")
    F = np.array([F_(h["x"]) for h in hist]); ng = len(groups) * 4 + len(contract.get("interactions") or [])
    def fit(Fm, y):
        m = RidgeCV(alphas=np.logspace(-3, 2, 12)).fit(Fm[:, :ng], y); return m
    ys = np.array([h["strain"] * 100 for h in hist]); m = fit(F, ys)
    top = sorted(zip(names[:ng], m.coef_), key=lambda t: -abs(t[1]))[:6]
    out.append("  strain (%): " + ", ".join(f"{n} {c:+.2f}" for n, c in top))
    from sklearn.model_selection import cross_val_predict, KFold
    if len(ys) >= 8:
        pr = cross_val_predict(RidgeCV(alphas=np.logspace(-3, 2, 12)), F[:, :ng], ys, cv=KFold(min(10, len(ys)), shuffle=True, random_state=0))
        res = sorted(zip(hist, pr), key=lambda t: -abs(t[0]["strain"] * 100 - t[1]))[:3]
        out.append("  largest strain-model misses (cross-validated): " + "; ".join(f"{h['name']} actual {h['strain']*100:+.2f}% vs predicted {p:+.2f}%" for h, p in res))
    chans = []
    for key in R.PAIRS:
        kk = f"{key[0]}-{key[1]}"; rows = [i for i, h in enumerate(hist) if kk in h["dE"]]
        if len(rows) >= 4: chans.append((np.median([hist[i]["dE"][kk] for i in rows]), kk, rows))
    for med, kk, rows in sorted(chans)[:4]:
        y = np.array([min(hist[i]["dE"][kk], 1.0) for i in rows]); mm = fit(F[rows], y)
        top = sorted(zip(names[:ng], mm.coef_), key=lambda t: -abs(t[1]))[:3]
        out.append(f"  dE {kk} (tested {len(rows)}x, median {med:+.3f} eV): " + ", ".join(f"{n} {c:+.3f}" for n, c in top))
    return out

def step(fn):
    hist = load(); rnd = 1 + max(h["round"] for h in hist); nL, nA = SCHED[ARM]
    data = parse(fn)
    contract = (data.get("contract", {}) or {}) if ARM != "L" else {}
    if ARM != "L": json.dump(contract, open(f"results/v3_t{T}_{ARM}_contract_r{rnd}.json", "w"))
    seen = {tuple(h["x"]) for h in hist}; out = [f"Round {rnd} results ({len(hist) + nL + nA} of 50 evaluations used):"]
    if nA: out[0] += "\nYour designs:"
    if len(data["designs"]) < nL: print(f"[warning: {len(data['designs'])} designs instead of {nL}]", file=sys.stderr)
    for d in data["designs"][:nL]:
        x = to_x(d["orbits"]); r = R.evaluate(x); r.update(who="L", name=d.get("name", "?"), round=rnd); save(r); hist.append(r); seen.add(tuple(x))
        out.append(LINE(r["name"], r))
    if nA:
        out.append("Partner-algorithm (A) designs inside your contract:")
        rng = np.random.default_rng(1000 * rnd + 100 * T + ord(ARM))
        for i in range(nA):
            x = (propose if ARM == "F" else propose_random)(hist, seen, rng, contract); r = R.evaluate(x); nm = f"A_r{rnd}_{i+1}"
            r.update(who="A" if ARM == "F" else "Rnd", name=nm, round=rnd); save(r); hist.append(r); seen.add(tuple(x))
            out.append(LINE(nm, r) + f" | non-M0 {anon_nonPt(x)}")
        out += summary(hist, contract)
    if rnd < 5:
        out.append(f"\nNext: round {rnd+1} of 5. " + (f"You propose {nL} designs and a contract; A then proposes {nA}." if nA else f"Propose {nL} designs."))
    else:
        b = min(h["obj"] for h in hist); out.append(f"\nBudget used. Best objective: {b:.4f}")
    open(f"transcripts/rounds4/t{T}_{ARM}_r{rnd}_results.txt", "w").write("\n".join(out))
    print("\n".join(out))

def r1(fn):
    assert not os.path.exists(LOG), "r1 log exists"
    data = parse(fn); out = ["Round 1 results (10 of 50 evaluations used):"]
    for d in data["designs"][:10]:
        x = to_x(d["orbits"]); r = R.evaluate(x); r.update(who="L", name=d.get("name", "?"), round=1); save(r)
        out.append(LINE(r["name"], r) + f" | non-M0 {anon_nonPt(x)}")
    open(f"transcripts/rounds4/t{T}_r1_results.txt", "w").write("\n".join(out)); print("\n".join(out))

if __name__ == "__main__":
    if cmd == "r1": r1(FN)
    elif cmd == "init":
        assert not os.path.exists(LOG), "log exists"
        for l in open(f"results/v3_t{T}_r1.jsonl"): open(LOG, "a").write(l)
        print("init", LOG)
    elif cmd == "step": step(FN)
