"""
Selections of Step 2 before the freeze (protocol revision 3, Section 5, steps 2-5). Each stage reads its runs from the
store by run key and writes one JSON file in results/step2/; nothing is chosen by hand.

    python selection.py alpha        alpha of V2 (fairness check): grid {0.5, 0.6, 0.75, 0.9, 1.05}, 24 functions,
                                  training instances; Step 1.2 rule (total targets -> total AUC -> smaller alpha)
    python selection.py screening    each add-on over its 3-point grid on the screening set (12 functions), training
                                  instances, per dimension; rule: total targets -> total AUC -> smaller value
    python selection.py gate         each add-on at its selected setting vs V4 on the validation instances 141-155,
                                  screening set; one-sided exact sign-flip over the 12 functions, Holm over 3 x 2;
                                  pass rule of Section 5, step 4
    python selection.py controls     classical controls of the passed add-ons, same grid size and rule as the add-on

    python selection.py <stage> --check   rebuild the file from the store with the computational identity RECORDED in it
                                       (works on another machine) and compare; writes nothing
"""
import argparse
import json
import os
import sys

import config  # noqa: F401
from analysis_lib import counts_and_auc, gate_decision, gate_tests, select_best
from complexitylab.runner import RunStore, canonical, run_key
from config import (ADDONS, ADDON_SPECS, ALPHA, ALPHA_V2, CONTROLS, CONTROLS_OF, DIMS, FUNCTIONS, GATE,
                    GATE_FWER, GATE_MAX_HARM, GATE_MIN_IMPROVEMENT, N_TARGETS, SCREENING, SCREENING_FUNCTIONS,
                    STORE, TRAINING, V2_ALPHA_GRID, VALIDATION)
from tasks import current_computation, passed_addons, qpso, selected_settings, use_computation

RULE = "max total targets (int); ties: max total AUC; then the smaller parameter value"


class Collector:
    def __init__(self, store):
        self.store, self.keys = store, set()

    def grid(self, make, functions, instances, d):
        ks = [[run_key(make(f, i)["identity"]) for i in instances] for f in functions]
        flat = [k for row in ks for k in row]
        got = self.store.get_many(flat)
        missing = [k for k in flat if k not in got]
        if missing:
            raise SystemExit(f"incomplete: {len(missing)} of {len(flat)} runs missing (d = {d}); run the block first")
        self.keys.update(flat)
        return counts_and_auc([[got[k] for k in row] for row in ks], d)

    def row(self, make, functions, instances, d, **extra):
        c, a = self.grid(make, functions, instances, d)
        return dict(extra, targets=int(c.sum()), auc=float(sum(float(v) for v in a.ravel())))

    def digest(self):
        dg, n = self.store.scientific_digest(self.keys)
        return dg, n


def _rows_for(col, name, d, functions, instances):
    rows = []
    for v in ADDON_SPECS[name][1]:
        rows.append(col.row(lambda f, i, v=v: qpso("V4", ALPHA, f, d, i, {name: v}), functions, instances, d,
                            value=v))
    return rows


def stage_alpha(col):
    table, selected = {}, {}
    for d in DIMS:
        rows = [col.row(lambda f, i, a=a: qpso("V2", a, f, d, i), FUNCTIONS, TRAINING, d, value=a)
                for a in V2_ALPHA_GRID]
        table[d] = rows
        best = select_best(rows)
        selected[d] = dict(alpha=best["value"], targets=best["targets"], auc=best["auc"],
                           differs_from_common_alpha=best["value"] != ALPHA)
    return dict(stage="alpha check for V2", grid=list(V2_ALPHA_GRID), functions=FUNCTIONS, instances=TRAINING,
                common_alpha=ALPHA, table=table, selected=selected)


def stage_screening(col):
    table, selected, baseline = {}, {}, {}
    for d in DIMS:
        baseline[d] = col.row(lambda f, i: qpso("V4", ALPHA, f, d, i), SCREENING_FUNCTIONS, TRAINING, d)
    for name in ADDONS:
        table[name], selected[name] = {}, {}
        for d in DIMS:
            rows = _rows_for(col, name, d, SCREENING_FUNCTIONS, TRAINING)
            table[name][d] = rows
            selected[name][d] = select_best(rows)["value"]
    return dict(stage="add-on screening", functions=SCREENING_FUNCTIONS, instances=TRAINING, alpha=ALPHA,
                baseline_V4=baseline, table=table, selected=selected)


def stage_gate(col):
    sel = selected_settings()
    pairs, per_function = {}, {}
    for d in DIMS:
        a, _ = col.grid(lambda f, i: qpso("V4", ALPHA, f, d, i), SCREENING_FUNCTIONS, VALIDATION, d)
        for name in ADDONS:
            b, _ = col.grid(lambda f, i: qpso("V4", ALPHA, f, d, i, {name: sel[name][d]}), SCREENING_FUNCTIONS,
                            VALIDATION, d)
            pairs[(name, d)] = (a, b)
            per_function[f"{name} d{d}"] = {f"f{f}": [int(a[k].sum()), int(b[k].sum())]
                                            for k, f in enumerate(SCREENING_FUNCTIONS)}
    tests = gate_tests(pairs, GATE_FWER)
    decision = {}
    for name in ADDONS:
        ok, dim = gate_decision(tests, name, DIMS, GATE_MIN_IMPROVEMENT, GATE_MAX_HARM)
        decision[name] = dict(passed=ok, decisive_dimension=dim, settings={d: sel[name][d] for d in DIMS})
    return dict(stage="gate", functions=SCREENING_FUNCTIONS, instances=VALIDATION, alpha=ALPHA,
                rule=("pass if in at least one dimension the mean improvement >= 0.02 (score) and Holm-significant "
                      "(one-sided exact sign-flip over the 12 functions, family 3 add-ons x 2 dimensions, FWER 0.05) "
                      "and in the other dimension the observed mean change >= -0.02"),
                tests={f"{k[0]} d{k[1]}": v for k, v in sorted(tests.items())},
                totals_per_function_V4_vs_addon=per_function, decision=decision,
                passed=[n for n in ADDONS if decision[n]["passed"]])


def stage_controls(col):
    table, selected = {}, {}
    for name in passed_addons():
        for c in CONTROLS_OF[name]:
            table[c], selected[c] = {}, {}
            for d in DIMS:
                rows = _rows_for(col, c, d, SCREENING_FUNCTIONS, TRAINING)
                table[c][d] = rows
                selected[c][d] = select_best(rows)["value"]
    return dict(stage="tuning of the classical controls of passed add-ons", passed_addons=passed_addons(),
                functions=SCREENING_FUNCTIONS, instances=TRAINING, alpha=ALPHA, table=table, selected=selected)


STAGES = {"alpha": (stage_alpha, ALPHA_V2), "screening": (stage_screening, SCREENING), "gate": (stage_gate, GATE),
          "controls": (stage_controls, CONTROLS)}


def build(stage, computation):
    use_computation(computation)
    try:
        col = Collector(RunStore(STORE))
        doc = STAGES[stage][0](col)
        dg, n = col.digest()
        doc.update(rule_of_selection=RULE, targets_per_run=N_TARGETS, runs_used=n, results_digest=dg,
                   computation=computation)
        return json.loads(canonical(doc))          # dimension keys become strings, as in the file
    finally:
        use_computation(None)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=sorted(STAGES))
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    path = STAGES[a.stage][1]
    if a.check:
        with open(path) as fh:
            old = json.load(fh)
        new = build(a.stage, old["computation"])
        same = canonical(new) == canonical(old)
        print(f"{os.path.basename(path)}: " + ("REPRODUCED FROM THE STORE" if same else "DIFFERS FROM THE STORE"))
        sys.exit(0 if same else 1)
    doc = build(a.stage, current_computation())
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"wrote {path} ({doc['runs_used']} runs)")
    if a.stage == "gate":
        for k, v in doc["tests"].items():
            print(f"  {k}: mean {v['mean_diff']:+.4f}  p1 {v['p_one_sided']:.4g}  Holm {v['p_holm']:.4g}  "
                  f"{'sig' if v['significant'] else '-'}")
        print("  passed:", doc["passed"])
    elif a.stage != "controls":
        print(json.dumps(doc["selected"]))


if __name__ == "__main__":
    main()
