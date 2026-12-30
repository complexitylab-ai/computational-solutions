"""Blind L pilot: neutral spec generation and round evaluation with anonymized metals.
  python3 pilot.py spec <shape>                 -> prints the neutral specification
  python3 pilot.py eval <shape> <round_json>    -> evaluates designs, prints diagnostics, appends to results/pilot_<shape>.jsonl
Anonymization (fixed, never shown to L): M0=Pt, M1=Cu, M2=Au, M3=Ni, M4=Pd.
"""
import sys, json, numpy as np
cmd, shape = sys.argv[1], sys.argv[2]; FN = sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = ["pt3run.py", shape]
import pt3run as R
ANON = {"M0": "Pt", "M1": "Cu", "M2": "Au", "M3": "Ni", "M4": "Pd"}; REV = {v: k for k, v in ANON.items()}

def spec():
    lines = []
    lines.append(f"Nanoparticle with {R.N} atoms on a fixed ideal lattice (it relaxes during each evaluation). Its sites are grouped into {R.NO} symmetry orbits; "
                 f"every orbit gets one metal from M0, M1, M2, M3, M4. M0 is the catalytically active metal that should cover the surface; "
                 f"M1-M4 are other metals whose properties you are not told.")
    lines.append("Orbits (layer 0 = surface, 1 = subsurface, 2 = deeper; CN = coordination number; neighbours = orbits whose atoms touch this orbit):")
    for o in range(R.NO):
        nb = sorted({int(R.orb[j]) for s in np.flatnonzero(R.orb == o) for j in R.G["nbrs"][s]})
        lines.append(f"  orbit {o}: layer {R.o_layer[o]}, CN {R.o_cn[o]}, {R.o_size[o]} atoms, neighbours {nb}")
    lines.append(f"Swap-test pairs (surface orbit, subsurface orbit): {sorted(R.PAIRS)}")
    lines.append("""Requirements for a design to be feasible:
 1. At least 90 % of the surface atoms are M0. (A design that violates this is repaired automatically before evaluation: the largest non-M0 surface orbits are turned into M0 until it holds.)
 2. Surface strain between -3 % and -1 %: the mean distance between neighbouring surface M0 atoms after relaxation, relative to a particle made only of M0, minus 1.
 3. Stability: for every swap-test pair whose surface orbit is M0 and whose subsurface orbit is not M0, one representative surface atom is exchanged with its subsurface neighbour and the particle is relaxed again; the energy change dE must exceed +0.05 eV (the exchange must cost energy). Pairs with M0 on both sides, or with a non-M0 surface orbit, are not tested.
Objective (lower is better): for a feasible design, (fraction of all atoms that are M0) + 2 x |strain - (-0.02)|; an infeasible design scores 1 + its constraint violation.
Budget: 50 evaluations, in 5 rounds of 10 designs. After each round you receive, for every design: objective, M0 fraction, surface M0 share, strain, the dE of every tested pair, and feasibility.
Reply format for each round: a short note on your reasoning, then one JSON block:
{"designs": [{"name": "...", "orbits": {"0": "M0", "1": "M3", ...}}, ...]}  (exactly 10 designs; every orbit 0..LASTORBIT listed; repeated designs waste budget).""".replace("LASTORBIT", str(R.NO - 1)))
    return "\n".join(lines)

import os
def evaluate(fn):
    txt = open(fn).read(); s = txt[txt.find("{"): txt.rfind("}") + 1]; data = json.loads(s)
    out = []
    for dsg in data["designs"][:10]:
        x = [R.ELS.index(ANON[dsg["orbits"].get(str(o), "M0")]) for o in range(R.NO)]
        x = R.repair(x); r = R.evaluate(x)
        dE = {k: round(v, 3) for k, v in r["dE"].items()}
        anon_x = {str(o): REV[R.ELS[v]] for o, v in enumerate(x)}
        if os.environ.get("PILOT_COMPACT"):
            import fusion2_fmt; line = fusion2_fmt.line_compact(dsg.get('name','?'), r)
        else: line = (f"{dsg.get('name','?')}: obj {r['obj']:.4f} | M0 fraction {r['pt_frac']:.3f} | surface M0 {r['surf_pt']:.2f} | "
                f"strain {r['strain']*100:+.2f}% | feasible {r['feasible']} | dE per pair (surface-subsurface orbit): {dE}")
        print(line); out.append(line)
        with open(f"results/pilot_{shape}{os.environ.get('PILOT_TAG','')}.jsonl", "a") as f:
            f.write(json.dumps({"round_file": fn, "name": dsg.get("name"), "design_anon": anon_x, **r}) + "\n")
    return out

if __name__ == "__main__":
    if cmd == "spec": print(spec())
    else: evaluate(FN)
