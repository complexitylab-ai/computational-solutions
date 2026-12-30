"""L->A arm: A-surrogate starts from L's first-round designs (instead of 10 random ones) and spends the rest of the budget.
  python3 lseed.py <shape> <pilot_jsonl> <seeds> [B=50] [nL=10]
Writes results/<shape>_lseed<nL>_<B>_<seed>.json  (curve = best-so-far at 10,20,30,40,50, counting L's designs).
"""
import sys, json, time, numpy as np
shape, PJ, seeds = sys.argv[1], sys.argv[2], [int(s) for s in sys.argv[3].split(",")]
B = int(sys.argv[4]) if len(sys.argv) > 4 else 50; nL = int(sys.argv[5]) if len(sys.argv) > 5 else 10
sys.argv = ["fusion.py", "x", shape]
import fusion as Fu
R = Fu.R
L0 = [json.loads(l) for l in open(PJ)][:nL]
for seed in seeds:
    t0 = time.time(); rng = np.random.default_rng(seed)
    hist = [{k: h[k] for k in ("x", "pt_frac", "surf_pt", "strain", "dE", "min_dE", "feasible", "obj")} for h in L0]
    seen = {tuple(h["x"]) for h in hist}
    while len(hist) < B:
        x = Fu.propose(hist, seen, rng); seen.add(tuple(x)); hist.append(R.evaluate(x))
    objs = np.minimum.accumulate([h["obj"] for h in hist])
    curve = {str(k): float(objs[k - 1]) for k in (10, 20, 30, 40, 50, 60, 70, 80) if k <= B}
    json.dump({"shape": shape, "seed": seed, "nL": nL, "curve": curve, "hist": hist, "time_s": time.time() - t0},
              open(f"results/{shape}_lseed{nL}_{B}_{seed}.json", "w"))
    print(shape, seed, curve, round(time.time() - t0, 1), flush=True)
