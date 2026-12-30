"""Quick approximate L-loop on TO: evaluate designs given as JSON {orbit: element}, default element for the rest; prints diagnostics.
Every evaluation is appended to results/lprobe_TO.jsonl (budget accounting)."""
import sys, json
sys.argv = ["pt3run.py", "TO"]
import pt3run as R
def show_orbits():
    for o in range(R.NO):
        nb = sorted({int(R.orb[j]) for s in R.np.flatnonzero(R.orb == o) for j in R.G["nbrs"][s]})
        print(f"orbit {o:2d}: layer {R.o_layer[o]} CN {R.o_cn[o]:2d} size {R.o_size[o]:3d} radius {R.G['o_rad'][o]:.2f}  neighbours {nb}")
    print("swap pairs (surface orbit, subsurface orbit):", sorted(R.PAIRS)); print("floor", R.FLOOR)
def run(designs):
    for name, d in designs.items():
        x = [R.ELS.index(d.get(str(o), d.get("default", "Pt"))) for o in range(R.NO)]
        x = R.repair(x); r = R.evaluate(x)
        bad = {k: round(v, 3) for k, v in r["dE"].items() if v <= 0.05}
        print(f"{name:28s} obj {r['obj']:.3f} Pt {r['pt_frac']:.3f} surfPt {r['surf_pt']:.2f} strain {r['strain']*100:+.2f}% min_dE {r['min_dE']:+.3f} feas {r['feasible']} failing {bad}")
        with open("results/lprobe_TO.jsonl", "a") as f: f.write(json.dumps({"name": name, **r}) + "\n")
if __name__ == "__main__":
    if sys.argv[-1] == "orbits": show_orbits()
