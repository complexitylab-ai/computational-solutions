"""
Series-B tuning (Step 1.2b; grid of Amendment 2): select alpha for every (base, kernel, dimension) from the training
instances 6-10. Rule: highest total number of reached targets (integer) over 24 functions x 5 instances; ties ->
highest total AUC; then the smallest alpha.

    python tune.py            compute with the computational identity of this machine; writes
                              results/step1_2/tuned_alpha.json and tuning_report.md
    python tune.py --check    rebuild the selection from the store with the identity RECORDED in tuned_alpha.json
                              (works on another machine) and compare with the file; writes nothing
"""
import json
import os
import sys

import config  # noqa: F401
from analysis_lib import counts_and_auc, select_alpha
from complexitylab.runner import RunStore, run_key
from config import (BASES, DIMS, FUNCTIONS, INITIAL_TUNING_GRID, KERNELS, N_TARGETS, RESULTS, STORE, TRAINING,
                    TUNED_ALPHA, TUNING_GRID)
from tasks import current_computation, load_tuned_document, qpso, use_computation

RULE = "max total targets (int); ties: max total AUC; then smallest alpha"


def compute(store, grid):
    """Table of all (base, kernel, dimension, alpha), selection per configuration, digest of the runs used."""
    table, selected, keys = [], [], []
    for d in DIMS:
        for b in BASES:
            for k in range(len(KERNELS)):
                rows = []
                for a in grid:
                    ks = [[run_key(qpso(b, k, a, f, d, i)["identity"]) for i in TRAINING] for f in FUNCTIONS]
                    flat = [x for row in ks for x in row]
                    got = store.get_many(flat)
                    missing = [x for x in flat if x not in got]
                    if missing:
                        raise SystemExit(f"tuning incomplete: {len(missing)} runs missing for base {b} kernel {k} "
                                         f"d {d} alpha {a}; run: python run_block.py tuning")
                    keys += flat
                    counts, aucs = counts_and_auc([[got[x] for x in row] for row in ks], d)
                    rows.append(dict(base=b, kernel=k, dimension=d, alpha=a, targets=int(counts.sum()),
                                     auc=float(sum(float(v) for v in aucs.ravel()))))
                table += rows
                selected.append(dict(select_alpha(rows)))
    digest, n = store.scientific_digest(set(keys))
    return table, selected, digest, n


def _initial(table):
    """Selection restricted to the grid of Amendment 1 (for the report only)."""
    out = {}
    for d in DIMS:
        for b in BASES:
            for k in range(len(KERNELS)):
                rows = [r for r in table if (r["base"], r["kernel"], r["dimension"]) == (b, k, d)
                        and r["alpha"] in INITIAL_TUNING_GRID]
                out[(b, k, d)] = select_alpha(rows)["alpha"]
    return out


def check():
    """(ok, report lines): the stored selection is reproduced from the store with the recorded identity."""
    doc = load_tuned_document()
    if "computation" not in doc:
        return False, ["tuned_alpha.json records no computational identity"]
    use_computation(doc["computation"])
    try:
        table, selected, digest, n = compute(RunStore(STORE), tuple(doc["grid"]))
    finally:
        use_computation(None)
    core = ("base", "kernel", "dimension", "alpha", "targets", "auc")
    stored_sel = [{k: s[k] for k in core} for s in doc["selected"]]
    rep = []
    for name, mine, theirs in (("grid", list(TUNING_GRID), doc["grid"]), ("selected", selected, stored_sel),
                               ("table", table, doc["table"]), ("runs_used", n, doc["runs_used"]),
                               ("tuning_results_digest", digest, doc["tuning_results_digest"])):
        rep.append(f"{'OK  ' if mine == theirs else 'DIFF'} {name}")
    return all(r.startswith("OK") for r in rep), rep


def main():
    if "--check" in sys.argv[1:]:
        ok, rep = check()
        print("\n".join(rep))
        print("TUNING REPRODUCED" if ok else "TUNING NOT REPRODUCED")
        sys.exit(0 if ok else 1)
    store = RunStore(STORE)
    table, selected, digest, n = compute(store, TUNING_GRID)
    init = _initial(table)
    edges = (TUNING_GRID[0], TUNING_GRID[-1])
    for s in selected:
        s["on_grid_edge"] = s["alpha"] in edges
        s["alpha_with_initial_grid"] = init[(s["base"], s["kernel"], s["dimension"])]
    out = dict(rule=RULE, grid=list(TUNING_GRID), initial_grid=list(INITIAL_TUNING_GRID),
               training_instances=TRAINING, functions=FUNCTIONS, runs_used=n, tuning_results_digest=digest,
               computation=current_computation(), selected=selected, table=table)
    os.makedirs(RESULTS, exist_ok=True)
    with open(TUNED_ALPHA, "w") as fh:
        json.dump(out, fh, indent=1)
    maxt = len(FUNCTIONS) * len(TRAINING) * N_TARGETS
    n_edge = sum(s["on_grid_edge"] for s in selected)
    n_changed = sum(s["alpha"] != s["alpha_with_initial_grid"] for s in selected)
    L = ["# Series-B tuning on the training instances 6–10 (Step 1.2b, grid of Amendment 2)\n",
         f"Rule: highest total number of reached targets over 24 functions × 5 instances (maximum {maxt}); ties → "
         "highest total AUC → smallest α. Cells: fraction of reached targets; the selected α is in bold. Training "
         f"results only; {n} runs, scientific digest `{digest[:16]}…`.\n",
         f"Grid {list(TUNING_GRID)} (Amendment 2; the values 0.3 and 1.35 were added to the grid of Amendment 1). "
         f"Selected α on an edge of the extended grid: {n_edge} of {len(selected)} configurations"
         + (" — reported as a limitation (Amendment 2, item 4)." if n_edge else ".")
         + f" Selection changed by the extension: {n_changed} of {len(selected)} configurations.\n"]
    for d in DIMS:
        for b in BASES:
            L += [f"## {BASES[b]}, d = {d}\n",
                  "| kernel | " + " | ".join(f"α = {a}" for a in TUNING_GRID) + " | selected | with grid of Am. 1 |",
                  "|---|" + "---|" * (len(TUNING_GRID) + 2)]
            for k in range(len(KERNELS)):
                rows = [r for r in table if r["base"] == b and r["kernel"] == k and r["dimension"] == d]
                sel = [s for s in selected if s["base"] == b and s["kernel"] == k and s["dimension"] == d][0]
                cells = [(f"**{r['targets'] / maxt:.3f}**" if r["alpha"] == sel["alpha"] else f"{r['targets'] / maxt:.3f}")
                         for r in rows]
                mark = " (edge)" if sel["on_grid_edge"] else ""
                L.append(f"| {KERNELS[k]} | " + " | ".join(cells) + f" | {sel['alpha']}{mark} | "
                         f"{sel['alpha_with_initial_grid']} |")
            L.append("")
    with open(os.path.join(RESULTS, "tuning_report.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
