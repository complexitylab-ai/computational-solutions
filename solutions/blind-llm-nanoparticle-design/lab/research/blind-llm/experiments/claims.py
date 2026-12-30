"""Check the numbers quoted on the two README pages against results/summary_tables.json.
Run from the research folder after experiments/reproduce.py:  python3 experiments/claims.py
Part 1 asserts the recomputed values; part 2 checks that each value appears, formatted, on the pages.
Register new numerical claims here when editing the pages."""
import json
T = json.load(open("results/summary_tables.json"))
def ok(name, got, want, tol=6e-4):
    assert abs(got - want) <= tol, f"{name}: got {got}, README says {want}"; print(f"ok  {name}: {got:.4f}")
for s, a, b in (("TO", "L_pilot_TO", 0.622), ("TO", "L_pilot_TO_b2", 0.622), ("Ih", "L_pilot_Ih", 0.4858), ("Ih", "L_pilot_Ih_b2", 0.4858),
                ("Dh", "L_pilot_Dh_b1", 0.660), ("Dh", "L_pilot_Dh_b2", 0.739), ("Dh", "L_pilot_Dh_b3", 0.544),
                ("Dh", "F_fusion2_Dh_v2a", 0.604), ("Dh", "F_fusion2_Dh_v2b", 0.571), ("Dh", "F_fusion2_Dh_v2c", 0.573),
                ("TO", "F_fusion_TO_f1", 0.688), ("Ih", "F_fusion_Ih_f1", 0.783), ("Ih", "F_fusion_Ih_f2", 0.4857)):
    ok(f"{a} final", T[s][a]["final"], b)
for s, m, med, best in (("TO", "A_sur_50", 0.773, 0.690), ("TO", "A_tpe_50", 0.782, 0.692), ("Ih", "A_sur_50", 0.615, 0.4855),
                        ("Ih", "A_tpe_50", 0.555, 0.526), ("Dh", "A_sur_50", 0.702, 0.677)):
    ok(f"{s} {m} median", T[s][m]["median"], med); ok(f"{s} {m} best", T[s][m]["best"], best)
assert T["TO"]["A_tpe_50"]["n_infeasible"] == 4 and T["Dh"]["A_tpe_50"]["n_infeasible"] == 9; print("ok  infeasible counts 4 (TO TPE), 9 (Dh TPE)")
ok("Dh TPE best", T["Dh"]["A_tpe_50"]["best"], 0.770)
ok("TO TPE300 #1", T["TO"]["TO_tpe_300_101"]["final"], 0.689); ok("TO TPE300 #2", T["TO"]["TO_tpe_300_102"]["final"], 0.688)
ok("TO sur150", T["TO"]["TO_sur_150_101"]["final"], 0.774); ok("Dh sur150", T["Dh"]["Dh_sur_150_101"]["final"], 0.767)
ok("Ih TPE300 #1", T["Ih"]["Ih_tpe_300_101"]["final"], 0.499); ok("Ih TPE300 #2", T["Ih"]["Ih_tpe_300_102"]["final"], 0.486)
ok("Ih concepts", T["Ih"]["concepts_best"], 0.825); assert T["TO"]["concepts_best"] > 1; print("ok  TO concepts infeasible")
assert sum(v <= 0.4858 for v in T["Ih"]["A_sur_50"]["per_seed"]) == 3; print("ok  3/10 Ih surrogate seeds <= 0.4858")
assert sum(v > 0.739 for v in T["Dh"]["A_sur_50"]["per_seed"]) == 1; print("ok  0.739 worse than 9/10 Dh surrogate seeds")
for v, w in zip(sorted(T["TO"]["LtoA_50"]), (0.774, 0.775, 0.779)): ok("TO L->A", v, w)
assert all(abs(v - 0.783) < 6e-4 for v in T["Ih"]["LtoA_50"]) and len(T["Ih"]["LtoA_50"]) == 5; print("ok  Ih L->A 0.783 x5")
d = [T["Dh"][k]["final"] for k in ("F_fusion2_Dh_v2a", "F_fusion2_Dh_v2b", "F_fusion2_Dh_v2c")]
c = [T["Dh"][k]["final"] for k in ("L_pilot_Dh_b1", "L_pilot_Dh_b2", "L_pilot_Dh_b3")]
ok("v2 spread", max(d) - min(d), 0.033); ok("L spread", max(c) - min(c), 0.196)
g = [a - b for a, b in zip(c, d)]; ok("mean gain", sum(g) / 3, 0.065); ok("pair3 gain", g[2], -0.030)
print("all README numbers verified")
C = T["chgnet"]
for k, n, mn, st in (("chgnet_full_Dh_v2b", 18, 0.074, -1.44), ("chgnet_full_Dh_b3", 20, 0.056, -1.51)):
    assert C[k]["done"] and C[k]["n_pairs"] == n and C[k]["n_fail_chgnet"] == 0; ok(f"{k} min dE", C[k]["min_dE_chgnet"], mn); ok(f"{k} strain %", 100 * C[k]["strain_chgnet"], st, 6e-3)
for k, st in (("chgnet_TO", -1.20), ("chgnet_Ih", -1.49), ("chgnet_Dh_v2a", -1.73)): ok(f"{k} strain %", 100 * C[k]["strain_chgnet"], st, 6e-3)
ok("TO 6-10", C["chgnet_TO"]["dE_chgnet"]["6-10"], 0.020); ok("Ih 9-5", C["chgnet_Ih"]["dE_chgnet"]["9-5"], -0.185); ok("Ih 8-5", C["chgnet_Ih"]["dE_chgnet"]["8-5"], -0.083)
ok("v2a 8-5", C["chgnet_Dh_v2a"]["dE_chgnet"]["8-5"], -0.056); ok("v2a 17-12", C["chgnet_Dh_v2a"]["dE_chgnet"]["17-12"], 0.004)
print("CHGNet numbers verified")
ELS = ["Pt", "Ni", "Cu", "Pd", "Au"]; SUB = [1, 5, 9, 12, 15, 16, 18, 23, 25]; DEEP = [2, 3, 6, 7, 10, 13, 19]
for k, nosub, extra in (("chgnet_full_Dh_b3", {1, 12}, {}), ("chgnet_full_Dh_v2b", {5, 12}, {19: "Pd"})):
    x = json.load(open(f"results/{k}.json"))["x"]; e = {o: ELS[v] for o, v in enumerate(x)}
    assert {o for o in SUB if e[o] == "Pt"} == nosub and all(e[o] == "Ni" for o in SUB if o not in nosub)
    assert all(e[o] == extra.get(o, "Au") for o in DEEP) and e[0] == "Ni" and e[21] == "Ni"
    assert all(e[o] == "Pt" for o in range(30) if o not in SUB + DEEP + [0, 21])
print("Dh compositions in README verified")
V = T["v3"]
want = {"t1": (0.602, 0.598, 0.544), "t2": (0.616, 0.573, 0.609), "t3": (0.585, 0.573, 0.604), "t4": (0.585, 0.542, 0.544),
        "t5": (0.544, 0.585, 0.610), "t6": (0.544, 0.574, 0.586), "t7": (0.608, 0.543, 0.593), "t8": (0.573, 0.573, 0.573),
        "t9": (0.598, 0.572, 0.617), "t10": (0.573, 0.610, 0.573)}
for t, w in want.items():
    for a, v in zip("LFR", w): ok(f"v3 {t}{a}", V["final"][t + a], v)
for n, h, mean, wins, ps, pw, lo, hi in (("v3", "H1", 0.012, 4, 0.19, 0.16, -0.012, 0.035), ("v3", "H2", 0.008, 4, 0.19, 0.31, -0.020, 0.030),
                                         ("v3b", "H1", 0.005, 3, 0.50, 0.50, -0.022, 0.034), ("v3b", "H2", 0.014, 4, 0.19, 0.16, -0.011, 0.039),
                                         ("pooled", "H1", 0.009, 7, 0.17, 0.19, -0.009, 0.027), ("pooled", "H2", 0.011, 8, 0.055, 0.16, -0.007, 0.028)):
    x = V[n][h]; ok(f"{n} {h} mean", x["mean"], mean); assert x["wins"] == wins and not x["GO"]
    ok(f"{n} {h} sign p", x["p_sign"], ps, 6e-3); ok(f"{n} {h} wilcoxon p", x["p_wilcoxon"], pw, 6e-3)
    ok(f"{n} {h} ci lo", x["ci90"][0], lo); ok(f"{n} {h} ci hi", x["ci90"][1], hi)
for a, med, lo, hi in (("L", 0.585, 0.544, 0.616), ("F", 0.573, 0.542, 0.610), ("R", 0.590, 0.544, 0.617)):
    m = V["pooled"]["arms"][a]; ok(f"median {a}", m["median"], med); ok(f"min {a}", m["min"], lo); ok(f"max {a}", m["max"], hi)
P = V["partner_summary"]; assert (P["A_feasible"], P["A_n"], P["R_feasible"], P["R_n"], P["F_best_by_A"]) == (77, 160, 9, 160, 2); print("ok  partner 77/160, 9/160, A best 2/10")
D = T["Dh"]; ok("Dh sur300", D["Dh_sur_300_301"]["final"], 0.730); ok("Dh tpe500 #1", D["Dh_tpe_500_201"]["final"], 0.658); ok("Dh tpe500 #2", D["Dh_tpe_500_202"]["final"], 0.606)
assert sum(v > D["Dh_tpe_500_202"]["final"] for v in V["final"].values()) == 6; print("ok  TPE-500 #2 beats 6/30 runs")
ok("best v3", min(V["final"].values()), 0.5416)
print("v3 numbers verified")
B = V["chgnet_by_arm"]; U = V["chgnet_unique"]
assert (B["L"]["pass"], B["F"]["pass"], B["R"]["pass"]) == (8, 7, 4) and all(B[a]["n"] == 10 for a in "LFR")
assert (U["pass"], U["n"], U["A_seeds_pass"], U["A_seeds_n"]) == (9, 19, 0, 3); print("ok  CHGNet v3: L 8/10, F 7/10, R 4/10, distinct 9/19, A seeds 0/3")
c = V["chgnet"]; assert c["v3t4F"]["passes"] and abs(min(c["v3t4F"]["dE"].values()) - 0.051) < 6e-4; print("ok  0.5416 passes, margin 0.001")
f = V["final"]; Lv = [f[f"t{t}L"] for t in range(1, 11)]; Fv = [f[f"t{t}F"] for t in range(1, 11)]
ok("L spread v3", max(Lv) - min(Lv), 0.072); ok("F spread v3", max(Fv) - min(Fv), 0.069); ok("all runs min", min(f.values()), 0.542); ok("all runs max", max(f.values()), 0.617)
D = [(min(f[r] for r in d["runs"]), d["passes"]) for d in V["chgnet"].values() if d["runs"]]
lo = [p for o, p in D if o < 0.575]; hi = [p for o, p in D if o >= 0.575]
assert (sum(lo), len(lo), sum(hi), len(hi)) == (6, 7, 3, 12); print("ok  CHGNet: 6/7 below 0.575, 3/12 above")
assert all(d["passes"] for d in V["chgnet"].values() if len(d["runs"]) >= 3); print("ok  converged designs (>= 3 runs) all pass")
print("review fixes verified")

# ---------- part 2: the values appear on the pages ----------
CASE = open("../../../README.md").read(); TECH = open("README.md").read()
def on(page, name, *frags):
    for fr in frags: assert fr in page, f"{name}: '{fr}' not found"
    print(f"ok  page: {name}")
f3 = lambda x: f"{x:.3f}"; d = lambda x: f"{x:+.3f}".replace("-", "−")
Dh, TO, Ih = T["Dh"], T["TO"], T["Ih"]; P = V["pooled"]; L = P["arms"]["L"]
on(CASE, "case table", f"**{f3(TO['L_pilot_TO']['final'])}** (2 of 2 runs", f"**{Ih['L_pilot_Ih']['final']:.4f}** (2 of 2 runs",
   f"**{f3(L['median'])}**, median of 10 runs ({f3(L['min'])}–{f3(L['max'])})",
   *[f"{f3(t[m]['median'])} ({t[m]['best']:.{4 if t is Ih and m == 'A_sur_50' else 3}f})" for t, m in ((TO, 'A_sur_50'), (TO, 'A_tpe_50'), (Ih, 'A_sur_50'), (Ih, 'A_tpe_50'), (Dh, 'A_sur_50'))],
   f"{Dh['A_tpe_50']['n_infeasible']} of 10 infeasible", f"TPE, 300: {f3(TO['TO_tpe_300_101']['final'])} and {f3(TO['TO_tpe_300_102']['final'])}",
   f"TPE, 300: {f3(Ih['Ih_tpe_300_101']['final'])} and {f3(Ih['Ih_tpe_300_102']['final'])}",
   f"surrogate, 300: {f3(Dh['Dh_sur_300_301']['final'])}; TPE, 500: {f3(Dh['Dh_tpe_500_201']['final'])} and {f3(Dh['Dh_tpe_500_202']['final'])}")
nL = sum(V["final"][f"t{t}L"] > Dh["Dh_tpe_500_202"]["final"] for t in range(1, 11))
on(CASE, "case figure note", f"beat {nL} of the 10 language-model runs", f"{sum(v <= 0.4858 for v in Ih['A_sur_50']['per_seed'])} of 10 surrogate seeds reached")
h = P["H1"]; on(CASE, "case coupling", f"| 10 triples | {h['mean']:+.3f} | {h['wins']} of 10 | {d(h['ci90'][0])} to {d(h['ci90'][1])} |",
                  f"{V['partner_summary']['A_feasible']} of its {V['partner_summary']['A_n']} designs were feasible, against {V['partner_summary']['R_feasible']} of {V['partner_summary']['R_n']}")
B = V["chgnet_by_arm"]; on(CASE, "case CHGNet", f"10 runs | {B['L']['pass']} of 10 |", f"with the surrogate, 10 runs | {B['F']['pass']} of 10 |",
                           f"with random designs, 10 runs | {B['R']['pass']} of 10 |", f"| The 3 best surrogate seeds | {V['chgnet_unique']['A_seeds_pass']} of 3 |",
                           "6 of the 7 distinct designs below 0.575 passed, 3 of 12 above", "(0.544, found by four independent runs)")
on(CASE, "case floors", "0.535, 0.4854 and 0.503")
for t in range(1, 11):
    row = next(l for l in TECH.splitlines() if l.startswith(f"| t{t} |"))
    for a in "LFR": assert f3(V["final"][f"t{t}{a}"]) in row, (t, a, row)
print("ok  page: technical, 10 triple rows")
for n, lab in (("v3", "t1–t5"), ("v3b", "t6–t10"), ("pooled", "pooled 10")):
    for hh, nm in (("H1", "F vs L"), ("H2", "F vs R")):
        x = V[n][hh]; row = next(l for l in TECH.splitlines() if l.startswith(f"| {nm}, {lab} |"))
        for fr in (f"{x['mean']:+.3f}", f"{x['wins']}/{x['n']}", f"{d(x['ci90'][0])} … {d(x['ci90'][1])}"): assert fr in row, (n, hh, fr, row)
print("ok  page: technical, 6 test rows")
X = T["relaxations_Dh"]; INFO = open("information.md").read()
m = X["median"]; lg = X["long"]; assert max(X["max"][a] for a in "LFR") < min(lg.values())
fm = lambda v: f"{int(round(v)):,}"
on(CASE, "case relaxations", f"{fm(m['L'])} relaxations for the language model alone, {fm(m['sur'])} for the surrogate and {fm(m['tpe'])} for TPE",
   f"({fm(lg['Dh_sur_300_301'])} for the surrogate with 300 evaluations, about {fm(round((lg['Dh_tpe_500_201'] + lg['Dh_tpe_500_202']) / 2, -2))} for TPE with 500)")
on(INFO, "information relaxations", f"L alone {fm(m['L'])}; L + A-surrogate {fm(m['F'])}; L + random {fm(m['R'])}; A-surrogate {fm(m['sur'])}; A-TPE {fm(m['tpe'])}",
   f"used {fm(lg['Dh_sur_300_301'])}", f"about {fm(round((lg['Dh_tpe_500_201'] + lg['Dh_tpe_500_202']) / 2, -2))} (TPE")
print("claims on both pages verified")
