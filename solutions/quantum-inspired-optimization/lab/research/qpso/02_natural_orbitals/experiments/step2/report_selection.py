"""
Selection report of Step 2 (team checkpoint before the freeze): tables built from results/step2/*.json and from the
store (timings, add-on diagnostics). Exploratory remarks are labelled as such.

    python report_selection.py        writes results/step2/selection_report.md
"""
import json
import os
import sqlite3

import numpy as np

import config  # noqa: F401
from config import (ADDONS, ALPHA_V2, CONTROLS, DIMS, GATE, LINKAGE, N_TARGETS, RESULTS, SCREENING,
                    SCREENING_FUNCTIONS, STORE)
import tasks
from complexitylab.runner import run_key


def _read(p):
    with open(p) as fh:
        return json.load(fh)


def _pct(targets, runs):
    return 100.0 * targets / (runs * N_TARGETS)


def block_stats():
    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    out = {}
    for block, meta in con.execute("SELECT block, meta FROM runs"):
        m = json.loads(meta)
        s = out.setdefault(block, [0, 0.0])
        s[0] += 1
        s[1] += m["cpu_seconds"]
    con.close()
    return out


def e3_diagnostics():
    con = sqlite3.connect(f"file:{STORE}?mode=ro", uri=True)
    acc = {}
    for ident, res in con.execute("SELECT identity, result FROM runs WHERE block = 'screening'"):
        I = json.loads(ident); a = I["algorithm"]["addons"]
        if "E3" not in a:
            continue
        R = json.loads(res)["diagnostics"]
        kmin = float.fromhex(R["kappa_min"]["f"]); kfin = float.fromhex(R["kappa_final"]["f"])
        acc.setdefault((a["E3"]["parameter"], I["problem"]["dimension"]), []).append((kmin, kfin))
    con.close()
    return {k: (float(np.median([x[0] for x in v])), float(np.median([x[1] for x in v]))) for k, v in acc.items()}


def main():
    lk, al, sc, gt, ct = (_read(p) for p in (LINKAGE, ALPHA_V2, SCREENING, GATE, CONTROLS))
    L = ["# Step 2 — selection before the freeze (team checkpoint)", "",
         "Protocol revision 3, Section 5, steps 1–5. Instances used: training 6–10, validation 141–155. "
         "No run on the confirmatory instances 111–125. All tables are rebuilt from the run store "
         "(`selection.py <stage> --check`, `linkage.py`). Score = percentage of the 51 targets reached.", ""]
    # 1. linkage
    L += ["## 1. Linkage tests", "",
          f"{lk['identical']} of {lk['checked']} runs identical bit for bit with the Step 1 store "
          f"(hits, evaluations, final f − f_opt): V4 = Step 1 NO-QPSO ({lk['runs_per_kind']['noqpso']} runs), "
          f"historical reference = Step 1 historical QPSO ({lk['runs_per_kind']['historical']}), "
          f"IPOP-CMA-ES = Step 1.2 on instance 81 ({lk['runs_per_kind']['cma']}). Result: "
          + ("**passed**." if lk["passed"] else "**FAILED**."), ""]
    # 2. alpha check
    L += ["## 2. α check for V2 (24 functions × 5 training instances)", "",
          "| α | " + " | ".join(f"d = {d}" for d in DIMS) + " |", "|---|" + "---|" * len(DIMS)]
    grid = [r["value"] for r in al["table"][str(DIMS[0])]]
    for k, a in enumerate(grid):
        cells = []
        for d in DIMS:
            r = al["table"][str(d)][k]
            mark = " **(selected)**" if al["selected"][str(d)]["alpha"] == a else ""
            cells.append(f"{_pct(r['targets'], 120):.1f} %{mark}")
        L.append(f"| {a} | " + " | ".join(cells) + " |")
    s1 = [d for d in DIMS if al["selected"][str(d)]["differs_from_common_alpha"]]
    L += ["", f"α_V2 differs from 0.75 in d = {', '.join(map(str, s1)) or 'none'}: the secondary comparison S1 "
          "(V4 vs V2 at α_V2) is added to the confirmatory runs there.", ""]
    # 3. screening
    L += ["## 3. Add-on screening (screening set: 12 functions × 5 training instances, one pass)", "",
          "| configuration | value | " + " | ".join(f"d = {d}" for d in DIMS) + " |", "|---|---|" + "---|" * len(DIMS)]
    L.append("| V4 (reference) | — | " + " | ".join(f"{_pct(sc['baseline_V4'][str(d)]['targets'], 60):.1f} %"
                                                    for d in DIMS) + " |")
    for name in ADDONS:
        for k, r0 in enumerate(sc["table"][name][str(DIMS[0])]):
            v = r0["value"]
            cells = []
            for d in DIMS:
                r = sc["table"][name][str(d)][k]
                mark = " **(sel.)**" if sc["selected"][name][str(d)] == v else ""
                cells.append(f"{_pct(r['targets'], 60):.1f} %{mark}")
            L.append(f"| V4 + {name} | {v} | " + " | ".join(cells) + " |")
    L.append("")
    # 4. gate
    L += ["## 4. Gate (screening set × validation instances 141–155; each add-on at its selected setting vs V4)", "",
          "| add-on | d | setting | mean change | 95 % CI | functions +/−/= | p one-sided | p Holm (3 × 2) |",
          "|---|---|---|---|---|---|---|---|"]
    for name in ADDONS:
        for d in DIMS:
            t = gt["tests"][f"{name} d{d}"]
            L.append(f"| {name} | {d} | {gt['decision'][name]['settings'][str(d)]} | {t['mean_diff'] * 100:+.2f} pp "
                     f"| [{t['ci_low'] * 100:+.2f}, {t['ci_high'] * 100:+.2f}] | {t['functions_better']}/"
                     f"{t['functions_worse']}/{t['functions_equal']} | {t['p_one_sided']:.4f} | {t['p_holm']:.4f}"
                     + (" (significant)" if t["significant"] else "") + " |")
    L += ["", "Decision (pass rule of Section 5, step 4): " + "; ".join(
        f"{n} {'**passed**' if gt['decision'][n]['passed'] else 'not passed'}" for n in ADDONS) + ".", ""]
    for name in gt["passed"]:
        L += [f"Per-function totals of reached targets on 141–155, V4 → V4 + {name}:", ""]
        for d in DIMS:
            pf = gt["totals_per_function_V4_vs_addon"][f"{name} d{d}"]
            L.append(f"- d = {d}: " + ", ".join(f"f{f} {pf[f'f{f}'][0]}→{pf[f'f{f}'][1]}" for f in SCREENING_FUNCTIONS))
        L.append("")
    # 5. controls
    L += ["## 5. Classical controls of the passed add-ons (screening set × training instances)", ""]
    if not gt["passed"]:
        L += ["No add-on passed; no controls.", ""]
    for c, tab in ct["table"].items():
        for k, r0 in enumerate(tab[str(DIMS[0])]):
            cells = []
            for d in DIMS:
                r = tab[str(d)][k]
                mark = " **(sel.)**" if ct["selected"][c][str(d)] == r["value"] else ""
                cells.append(f"{_pct(r['targets'], 60):.1f} %{mark}")
            L.append(f"- V4 + {c}, value {r0['value']}: " + ", ".join(f"d = {d}: {x}" for d, x in zip(DIMS, cells)))
    L.append("")
    # 6. confirmatory design
    dsg = tasks.design()
    ts = tasks.confirmatory_tasks()
    n_unique = len({run_key(t["identity"]) for t in ts})
    L += ["## 6. Confirmatory design proposed for the freeze (111–125, 24 functions)", ""]
    for d in DIMS:
        L.append(f"- d = {d}: " + "; ".join(
            f"{lab} = " + ("IPOP-CMA-ES" if spec[0] == "cma" else
                           f"{spec[1]}, α {spec[2]}" + (f", {spec[3]}" if spec[3] else ""))
            for lab, spec in dsg[d].items()))
    L += ["", f"{n_unique} distinct runs (`final-without-<add-on>` coincides with V4 when one add-on passed).", ""]
    # 7. exploratory remarks
    L += ["## 7. Exploratory remarks (not tests)", ""]
    e3 = e3_diagnostics()
    L.append("- E3: the two-point width rule contracts the jumps; median of the smallest width per run "
             + ", ".join(f"ħ₀ = {h}, d = {d}: κ_min {v[0]:.2f}" for (h, d), v in sorted(e3.items()))
             + ". The rule prefers the half with the lower mean f of the new samples, which favours narrower jumps; "
               "the kinetic term weakens but does not remove this. Not refined further (protocol).")
    if "E2-control" in ct.get("selected", {}):
        rows = []
        for d in DIMS:
            q = [r for r in sc["table"]["E2"][str(d)] if r["value"] == sc["selected"]["E2"][str(d)]][0]
            c = [r for r in ct["table"]["E2-control"][str(d)] if r["value"] == ct["selected"]["E2-control"][str(d)]][0]
            rows.append(f"d = {d}: E2 {_pct(q['targets'], 60):.1f} % vs control {_pct(c['targets'], 60):.1f} %")
        L.append("- E2 vs its classical control at the selected settings on the training instances: " + "; ".join(rows)
                 + ". On these data the canonical few-coordinate move is at least as good as the natural-orbital "
                   "one; whether the gain of E2 is due to the natural basis is decided only by F5 on 111–125.")
    L.append("")
    # 8. computation
    bs = block_stats()
    L += ["## 8. Computation (2 processes)", "", "| block | runs | CPU s |", "|---|---|---|"]
    for b in ("linkage", "alpha-v2", "screening", "gate", "controls"):
        if b in bs:
            L.append(f"| {b} | {bs[b][0]} | {bs[b][1]:.0f} |")
    L.append("")
    with open(os.path.join(RESULTS, "selection_report.md"), "w") as fh:
        fh.write("\n".join(L))
    print("wrote", os.path.join(RESULTS, "selection_report.md"))


if __name__ == "__main__":
    main()
