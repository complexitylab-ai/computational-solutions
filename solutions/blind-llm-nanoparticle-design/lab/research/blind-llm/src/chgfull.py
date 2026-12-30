"""Full CHGNet cross-check: ALL swap pairs that EMT tested for the design (surface orbit M0, subsurface orbit non-M0).
Reuses strain and already-computed pairs from results/chgnet_Dh_<tag>.json (same deterministic procedure),
saves after every pair (resumable) and writes relaxed structures (extxyz, with orbit index per atom).
  python3 chgfull.py <tag>      # tag in {v2b, b3}
"""
import sys, json, os, time, numpy as np, torch
torch.set_num_threads(1)
tag = sys.argv[1]; shape = "Dh"
sys.argv = ["pt3run.py", shape]
import pt3run as R
from chgnet.model import CHGNet, StructOptimizer
from pymatgen.io.ase import AseAtomsAdaptor
from ase.io import write
prev = json.load(open(f"results/chgnet_Dh_{tag}.json"))
x = prev["x"]; OUT = f"results/chgnet_full_Dh_{tag}.json"
out = json.load(open(OUT)) if os.path.exists(OUT) else {"shape": shape, "tag": tag, "x": x, "strain_chgnet": prev["strain_chgnet"],
                                                       "dE_chgnet": dict(prev["dE_chgnet"]), "reused_pairs": list(prev["dE_chgnet"])}
model = CHGNet.load(); opt = StructOptimizer(model=model)

def crelax(numbers):
    a = R.G["atoms"].copy(); a.set_atomic_numbers(numbers); a.positions = R.pos0.copy()
    a.set_cell([60, 60, 60]); a.center(); a.pbc = True
    r = opt.relax(AseAtomsAdaptor.get_structure(a), fmax=0.05, steps=400, verbose=False)
    at = AseAtomsAdaptor.get_atoms(r["final_structure"]); return float(r["trajectory"].energies[-1]), at

emt = R.evaluate(x); out["emt_dE"] = emt["dE"]; out["emt_strain"] = emt["strain"]; out["emt_obj"] = emt["obj"]
num = R.Z[np.array(x)[R.orb]]
t0 = time.time(); E, at = crelax(num)
at.set_array("orbit", np.array(R.orb, dtype=int)); write(f"results/structure_Dh_{tag}_chgnet.extxyz", at)
a0 = R.G["atoms"].copy(); a0.set_atomic_numbers(num); a0.set_array("orbit", np.array(R.orb, dtype=int))
write(f"results/structure_Dh_{tag}_ideal.extxyz", a0)
out["E_design"] = E
for pr in emt["dE"]:
    if pr in out["dE_chgnet"]: continue
    o, k = map(int, pr.split("-")); s, j = R.PAIRS[(o, k)]
    sw = num.copy(); sw[s], sw[j] = sw[j], sw[s]; Es, _ = crelax(sw)
    out["dE_chgnet"][pr] = Es - E; print(pr, round(Es - E, 4), flush=True)
    json.dump(out, open(OUT, "w"), indent=1)
out["n_pairs"] = len(emt["dE"]); out["n_fail_chgnet"] = sum(v <= 0.05 for v in out["dE_chgnet"].values())
out["min_dE_chgnet"] = min(out["dE_chgnet"].values()); out["time_s"] = time.time() - t0; out["done"] = True
json.dump(out, open(OUT, "w"), indent=1); print("DONE", tag, out["n_pairs"], out["n_fail_chgnet"], out["min_dE_chgnet"])
