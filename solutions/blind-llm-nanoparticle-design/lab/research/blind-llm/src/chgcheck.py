"""CHGNet cross-check of an EMT winner: strain vs pure-Pt particle and selected swap tests.
  python3 chgcheck.py <shape> <x as comma list of ELS indices> <pairs like 9-5,10-6>
"""
import sys, json, time, numpy as np, torch
torch.set_num_threads(1)
shape, xs, prs = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = ["pt3run.py", shape]
import pt3run as R
from chgnet.model import CHGNet, StructOptimizer
from pymatgen.io.ase import AseAtomsAdaptor
from pymatgen.core import Lattice, Structure
model = CHGNet.load(); opt = StructOptimizer(model=model)
x = [int(v) for v in xs.split(",")]

def crelax(numbers):
    a = R.G["atoms"].copy(); a.set_atomic_numbers(numbers); a.positions = R.pos0.copy()
    a.set_cell([60, 60, 60]); a.center(); a.pbc = True
    s = AseAtomsAdaptor.get_structure(a)
    r = opt.relax(s, fmax=0.05, steps=400, verbose=False)
    fs = r["final_structure"]; pos = np.array([site.coords for site in fs]); E = float(r["trajectory"].energies[-1])
    return E, pos

t0 = time.time(); out = {"shape": shape, "x": x}
_, p0 = crelax(np.full(R.N, 78)); d0 = R.surf_d(np.full(R.N, 78), p0)
num = R.Z[np.array(x)[R.orb]]; E, p = crelax(num); d = R.surf_d(num, p)
out["strain_chgnet"] = float(d / d0 - 1); out["t_relax"] = time.time() - t0
print("strain CHGNet", out["strain_chgnet"], flush=True)
out["dE_chgnet"] = {}
for pr in prs.split(","):
    o, k = map(int, pr.split("-")); s, j = R.PAIRS[(o, k)]
    sw = num.copy(); sw[s], sw[j] = sw[j], sw[s]; Es, _ = crelax(sw)
    out["dE_chgnet"][pr] = Es - E; print(pr, Es - E, flush=True)
out["emt"] = R.evaluate(x); out["time_s"] = time.time() - t0
json.dump(out, open(f"results/chgnet_{shape}{__import__("os").environ.get("CHG_TAG","")}.json", "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "emt"}))
