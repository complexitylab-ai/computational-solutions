"""Round-1 designs of triples 2-5 transcribed from the agents' replies (all are regular core/sub/deep patterns)."""
import json
L1 = [1, 5, 9, 12, 15, 16, 18, 23, 25]; L2 = [2, 3, 6, 7, 10, 13, 19]
def d(name, sub, deep, surf=(), sm=None):
    o = {str(i): "M0" for i in range(30)}
    for i in L1: o[str(i)] = sub
    for i in L2: o[str(i)] = deep
    for i in surf: o[str(i)] = sm
    return {"name": name, "orbits": o}
core = [d(f"core_M{k}", f"M{k}", f"M{k}") for k in range(1, 5)]
sd = lambda a, b: d(f"sub_M{a}_deep_M{b}", f"M{a}", f"M{b}")
T = {2: core + [sd(1, 2), sd(2, 1), sd(3, 4), sd(4, 3), sd(1, 3), sd(2, 4)],
     3: core + [sd(1, 2), sd(2, 3), sd(3, 4), sd(4, 1), d("core_M2_surfdope_0_21", "M2", "M2", (0, 21), "M2"), d("core_M4_surfdope_0_21", "M4", "M4", (0, 21), "M4")],
     4: core + [sd(1, 3), sd(2, 4), sd(3, 1), sd(4, 2), d("core_M1_surf0_20_M1", "M1", "M1", (0, 20), "M1"), d("core_M2_surf0_27_M2", "M2", "M2", (0, 27), "M2")],
     5: core + [sd(1, 3), sd(2, 4), sd(3, 1), sd(4, 2), d("core_M1_surf0_21", "M1", "M1", (0, 21), "M1"), d("core_M3_surf0_21", "M3", "M3", (0, 21), "M3")]}
for t, ds in T.items(): json.dump({"designs": ds}, open(f"transcripts/rounds4/t{t}_r1.json", "w"), indent=0)
