"""
Per-function table of the NO-QPSO confirmatory results (descriptive). Outside the frozen scope.

    python tables.py     writes results/step2/confirmatory/per_function.md
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "step2"))
import config  # noqa: E402,F401
import freeze_guard  # noqa: E402
import tasks  # noqa: E402
import numpy as np  # noqa: E402
from complexitylab.runner import RunStore, run_key  # noqa: E402
from config import CONFIRMATORY, DIMS, FUNCTIONS, GROUPS, RESULTS, STORE  # noqa: E402

COLS = ["historical", "V1", "V2", "V3", "V4", "final", "final-E2-as-E2-control", "IPOP-CMA-ES"]
HEAD = ["historical", "V1", "V2", "V3", "V4", "final", "E2→control", "CMA-ES"]


def main():
    tasks.use_computation(freeze_guard.frozen_computation())
    design = tasks.design()
    store = RunStore(STORE)
    L = ["# NO-QPSO: Per-Function Scores", "", "BBOB test instances 111–125.", "",
         "Percentage of the 51 targets reached, mean over 15 instances. Descriptive; the tests are in "
         "`confirmatory_report.md`. 'E2→control' = final architecture with E2 replaced by its classical control.", ""]
    summary = {}
    for d in DIMS:
        S = {}
        for lab in COLS:
            ts = tasks.config_tasks(design[d][lab], d, FUNCTIONS, CONFIRMATORY)
            got = store.get_many([run_key(t["identity"]) for t in ts])
            h = np.array([got[run_key(t["identity"])]["hits"] for t in ts]).reshape(len(FUNCTIONS), len(CONFIRMATORY), 51)
            S[lab] = 100 * (h >= 0).mean(axis=(1, 2))
        better = int((S["V4"] > S["V2"]).sum()); worse = int((S["V4"] < S["V2"]).sum())
        summary[d] = (better, worse, len(FUNCTIONS) - better - worse)
        L += [f"## d = {d}", "", "| f | group | " + " | ".join(HEAD) + " |", "|---|---|" + "---|" * len(HEAD)]
        for k, f in enumerate(FUNCTIONS):
            g = [g for g, fs in GROUPS.items() if f in fs][0]
            L.append(f"| f{f} | {g} | " + " | ".join(f"{S[c][k]:.1f}" for c in COLS) + " |")
        L.append("| **mean** | | " + " | ".join(f"**{S[c].mean():.1f}**" for c in COLS) + " |")
        L += ["", f"V4 vs V2 by function: higher on {summary[d][0]}, lower on {summary[d][1]}, equal on "
              f"{summary[d][2]} of 24 functions.", ""]
    with open(os.path.join(RESULTS, "confirmatory", "per_function.md"), "w") as fh:
        fh.write("\n".join(L))
    print(summary)


if __name__ == "__main__":
    main()
