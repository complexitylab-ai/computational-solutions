"""
Confirmatory analysis of Step 2 (protocol revision 3, Sections 4 and 6). Frozen with the protocol; run once, after the
confirmatory block.

    python analyze.py                  needs the approved freeze; builds the run keys with the computational identity
                                       recorded in freeze.json; writes results/step2/confirmatory/analysis.json and
                                       confirmatory_report.md

Families (holdout 111-125, 24 functions, d = 5 and 20; score = fraction of the 51 targets):
  F1  V3 vs V2 and V4 vs V2 (alpha 0.75), per dimension: 2 families x 2 tests, exact two-sided sign-flip over
      functions, Holm within each family                                                           (primary)
  F2  final architecture vs historical QPSO (Step 0 configuration), per dimension (one test per family)
  F3  V4 vs V2 in each of the 5 BBOB groups and both dimensions: one family of 10 tests, two-sided Monte Carlo
      sign-flip over instances stratified by function (10^6 draws), Holm
  F4  for each passed add-on: final vs final without it (leave-one-out), per dimension (Holm within the dimension)
  F5  for each passed add-on and each of its classical controls: final vs final with the add-on replaced by the
      control, per dimension (Holm within the dimension)
  Secondary, descriptive (no multiplicity adjustment): V2 vs V1, V4 vs V3, S1 = V4 vs V2 at its tuned alpha (where
  it differs from 0.75), final vs IPOP-CMA-ES, V4 vs IPOP-CMA-ES; mean scores and AUC of all configurations, by group.
Differences are 'second minus first' as named (e.g. V4 vs V2 = V4 - V2).
"""
import json
import os
import sys

import numpy as np

import config  # noqa: F401
from analysis_lib import counts_and_auc, family, stratified_signflip_mc
from complexitylab.analysis import compare_paired
from complexitylab.runner import RunStore, canonical, run_key
from config import (ADDONS, CONFIRMATORY, CONFIRMATORY_FWER, CONTROLS_OF, DIMS, F3_DRAWS, F3_SEED, FUNCTIONS, GROUPS,
                    N_TARGETS, RESULTS, STORE)
from complexitylab.analysis import holm

OUT = os.path.join(RESULTS, "confirmatory")


def load(store, design, instances):
    """{d: {label: (counts F x I, auc F x I)}} for every configuration of the design; refuses if any run is missing."""
    import tasks
    C = {}
    for d, cfg in design.items():
        C[d] = {}
        for label, spec in cfg.items():
            ts = tasks.config_tasks(spec, d, FUNCTIONS, instances)
            ks = [run_key(t["identity"]) for t in ts]
            got = store.get_many(ks)
            if len(got) != len(ks):
                raise SystemExit(f"incomplete: {len(ks) - len(got)} runs missing for {label}, d = {d}")
            n = len(instances)
            grid = [[got[ks[fi * n + ii]] for ii in range(n)] for fi in range(len(FUNCTIONS))]
            C[d][label] = counts_and_auc(grid, d)
    return C


def _mean_auc_diff(A, a, b):
    return float(np.mean(A[b][1]) - np.mean(A[a][1]))


def _single(C, d, a, b):
    """One descriptive paired comparison b vs a (two-sided exact sign-flip, no adjustment)."""
    c = compare_paired(C[d][a][0], C[d][b][0])
    return dict(label=f"{b} vs {a}", mean_diff=c["mean_diff"] / N_TARGETS, ci_low=c["ci_low"] / N_TARGETS,
                ci_high=c["ci_high"] / N_TARGETS, p_signflip=c["p_signflip"], p_wilcoxon=c["p_wilcoxon"],
                mean_auc_diff=_mean_auc_diff(C[d], a, b))


def _with_auc(rows, Cd, ref, labels):
    for r, lab in zip(rows, labels):
        r["mean_auc_diff"] = _mean_auc_diff(Cd, ref, lab)
    return rows


def analyze_counts(C, passed, fwer=CONFIRMATORY_FWER, draws=F3_DRAWS, seed=F3_SEED):
    """Pure analysis of the loaded counts (see the module docstring). passed: add-ons in the final architecture."""
    doc = {"passed_addons": list(passed), "F1": {}, "F2": {}, "F4": {}, "F5": {}, "secondary": {}, "scores": {}}
    fidx = {f: k for k, f in enumerate(FUNCTIONS)}
    for d in DIMS:
        Cd = C[d]
        doc["F1"][d] = _with_auc(family(Cd["V2"][0], [Cd["V3"][0], Cd["V4"][0]], ["V3 vs V2", "V4 vs V2"], fwer),
                                 Cd, "V2", ["V3", "V4"])
        doc["F2"][d] = _with_auc(family(Cd["historical"][0], [Cd["final"][0]], ["final vs historical"], fwer),
                                 Cd, "historical", ["final"])
        if passed:
            labs = [f"final-without-{n}" for n in passed]
            rows = []
            for n, lab in zip(passed, labs):
                c = compare_paired(Cd[lab][0], Cd["final"][0])
                rows.append(dict(label=f"final vs {lab}", mean_diff=c["mean_diff"] / N_TARGETS,
                                 ci_low=c["ci_low"] / N_TARGETS, ci_high=c["ci_high"] / N_TARGETS,
                                 p_signflip=c["p_signflip"], p_wilcoxon=c["p_wilcoxon"],
                                 mean_auc_diff=_mean_auc_diff(Cd, lab, "final")))
            adj, rej = holm([r["p_signflip"] for r in rows], alpha=fwer)
            for r, p, j in zip(rows, adj, rej):
                r["p_holm"], r["significant"] = float(p), bool(j)
            doc["F4"][d] = rows
            rows = []
            for n in passed:
                for ctl in CONTROLS_OF[n]:
                    lab = f"final-{n}-as-{ctl}"
                    c = compare_paired(Cd[lab][0], Cd["final"][0])
                    rows.append(dict(label=f"final ({n}) vs {lab}", addon=n, control=ctl,
                                     mean_diff=c["mean_diff"] / N_TARGETS, ci_low=c["ci_low"] / N_TARGETS,
                                     ci_high=c["ci_high"] / N_TARGETS, p_signflip=c["p_signflip"],
                                     p_wilcoxon=c["p_wilcoxon"], mean_auc_diff=_mean_auc_diff(Cd, lab, "final")))
            adj, rej = holm([r["p_signflip"] for r in rows], alpha=fwer)
            for r, p, j in zip(rows, adj, rej):
                r["p_holm"], r["significant"] = float(p), bool(j)
            doc["F5"][d] = rows
        sec = [_single(C, d, "V1", "V2"), _single(C, d, "V3", "V4"), _single(C, d, "IPOP-CMA-ES", "final"),
               _single(C, d, "IPOP-CMA-ES", "V4")]
        if "V2-alpha-tuned" in Cd:
            sec.insert(2, _single(C, d, "V2-alpha-tuned", "V4"))
        doc["secondary"][d] = sec
        doc["scores"][d] = {lab: dict(mean_score=float(Cd[lab][0].mean() / N_TARGETS),
                                      mean_auc=float(Cd[lab][1].mean()),
                                      by_group={g: float(Cd[lab][0][[fidx[f] for f in fs]].mean() / N_TARGETS)
                                                for g, fs in GROUPS.items()})
                            for lab in Cd}
    rows = []
    for d in DIMS:
        for g, fs in GROUPS.items():
            rows_idx = [fidx[f] for f in fs]
            a, b = C[d]["V2"][0][rows_idx], C[d]["V4"][0][rows_idx]
            rows.append(dict(label=f"V4 vs V2, group {g}, d = {d}", dimension=d, group=g, functions=fs,
                             mean_diff=float((b - a).mean() / N_TARGETS),
                             p_mc=stratified_signflip_mc(a, b, draws, seed + 100 * d + g)))
    adj, rej = holm([r["p_mc"] for r in rows], alpha=fwer)
    for r, p, j in zip(rows, adj, rej):
        r["p_holm"], r["significant"] = float(p), bool(j)
    doc["F3"] = rows
    return doc


def _fmt(r, p="p_holm"):
    s = f"{r['mean_diff'] * 100:+.2f} pp"
    if "ci_low" in r:
        s += f" [{r['ci_low'] * 100:+.2f}, {r['ci_high'] * 100:+.2f}]"
    pv = r.get(p, r.get("p_signflip"))
    s += f"; p = {pv:.3g}" + (" (Holm)" if p in r else "")
    if "significant" in r:
        s += "; significant" if r["significant"] else "; not significant"
    return s


def report(doc):
    L = ["# Step 2 — confirmatory analysis (instances 111–125, 24 functions)", "",
         "Score = fraction of the 51 targets; differences in percentage points (pp), 95 % function-cluster bootstrap "
         "CI in brackets. 'No statistically significant difference was detected' is never a claim of equivalence.", ""]
    for fam, title in (("F1", "F1 — natural-orbital basis (primary, α = 0.75)"),
                       ("F2", "F2 — final architecture vs historical QPSO"),
                       ("F4", "F4 — add-ons, leave-one-out"), ("F5", "F5 — add-ons vs classical controls")):
        L += [f"## {title}", ""]
        if not doc[fam]:
            L += ["No add-on passed the gate; not applicable.", ""]
            continue
        for d in sorted(doc[fam], key=int):
            for r in doc[fam][d]:
                L.append(f"- d = {d}: {r['label']}: {_fmt(r)}; ΔAUC {r['mean_auc_diff']:+.4f}")
        L.append("")
    L += ["## F3 — V4 vs V2 by BBOB group (stratified sign-flip, Holm over 10)", ""]
    for r in doc["F3"]:
        L.append(f"- {r['label']}: {r['mean_diff'] * 100:+.2f} pp; p = {r['p_holm']:.3g} (Holm); "
                 + ("significant" if r["significant"] else "not significant"))
    L += ["", "## Secondary (descriptive, unadjusted)", ""]
    for d in sorted(doc["secondary"], key=int):
        for r in doc["secondary"][d]:
            L.append(f"- d = {d}: {r['label']}: {r['mean_diff'] * 100:+.2f} pp [{r['ci_low'] * 100:+.2f}, "
                     f"{r['ci_high'] * 100:+.2f}]; p = {r['p_signflip']:.3g}")
    L += ["", "## Mean scores", "", "| configuration | d = 5 | d = 20 |", "|---|---|---|"]
    ds = sorted(doc["scores"], key=int)
    labs = []
    for d in ds:
        labs += [x for x in doc["scores"][d] if x not in labs]
    for lab in labs:
        cells = [f"{doc['scores'][d][lab]['mean_score'] * 100:.1f} %" if lab in doc["scores"][d] else "—"
                 for d in ds]
        L.append(f"| {lab} | " + " | ".join(cells) + " |")
    L.append("")
    if doc["F5"]:
        L += ["Interpretation rule (protocol, F5): an add-on that improves V4 (F4) but does not beat its classical "
              "control (F5) is reported as an engineering improvement, not as evidence for the quantum construction.",
              ""]
    return "\n".join(L)


def main():
    import freeze_guard
    import tasks
    problems = freeze_guard.problems(with_computation=False)
    if problems:
        sys.exit("refused: the analysis needs the approved freeze in place:\n  " + "\n  ".join(problems))
    tasks.use_computation(freeze_guard.frozen_computation())
    design = tasks.design()
    C = load(RunStore(STORE), design, CONFIRMATORY)
    doc = analyze_counts(C, tasks.passed_addons())
    doc["design"] = {d: {lab: list(spec) for lab, spec in cfg.items()} for d, cfg in design.items()}
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "analysis.json"), "w") as fh:
        json.dump(json.loads(canonical(doc)), fh, indent=1, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(OUT, "confirmatory_report.md"), "w") as fh:
        fh.write(report(json.loads(canonical(doc))))
    print(f"wrote {OUT}/analysis.json and confirmatory_report.md")


if __name__ == "__main__":
    main()
