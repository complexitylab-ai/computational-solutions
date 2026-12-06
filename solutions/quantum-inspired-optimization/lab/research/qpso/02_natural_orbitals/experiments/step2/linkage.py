"""
Linkage tests of Step 2 (protocol revision 3, Section 5, step 1; no inference).

Compares the linkage block of the Step 2 store with the Step 1 store (read only), field by field and bit for bit:
  V4 (alpha 0.75, no add-ons)         = Step 1 NO-QPSO (kernel laplace, alpha 0.75, N = 40)
  historical (alpha 0.75, N = 100)    = Step 1 historical QPSO (kernel laplace, alpha 0.75)
  on the training instances 6-10, 24 functions, d = 5 and 20; and
  IPOP-CMA-ES                         = Step 1.2 runs on instance 81, 24 functions, d = 5 and 20.
Compared: hits (51 evaluation counts), evaluations used, final f - f_opt (exact floating-point value).

    python linkage.py          writes results/step2/linkage.json; exit code 1 on any difference
"""
import json
import os
import sqlite3
import sys

import config  # noqa: F401
from complexitylab.runner import RunStore, canonical, decode_result, run_key
from config import ALPHA, CMA_LINK_INSTANCE, DIMS, FUNCTIONS, LINKAGE, STEP1_STORE, STORE, TRAINING
from tasks import cma, current_computation, qpso


def step1_index():
    """{(kind, f, d, inst): [result, ...]} for the Step 1 runs that the linkage needs."""
    con = sqlite3.connect(f"file:{STEP1_STORE}?mode=ro", uri=True)
    out = {}
    for ident, res in con.execute("SELECT identity, result FROM runs"):
        I = json.loads(ident); a = I["algorithm"]; p = I["problem"]
        if a.get("name", "").startswith("ipop"):
            kind = "cma"
        elif a.get("kernel") == "laplace" and a.get("alpha") == ALPHA:
            kind = a["base"]
        else:
            continue
        out.setdefault((kind, p["function"], p["dimension"], p["instance"]), []).append(decode_result(res))
    con.close()
    return out


def build():
    """The linkage document (recomputed from both stores)."""
    ref = step1_index()
    store = RunStore(STORE)
    plan = ([("noqpso", f, d, i, qpso("V4", ALPHA, f, d, i)) for d in DIMS for f in FUNCTIONS for i in TRAINING]
            + [("historical", f, d, i, qpso("historical", ALPHA, f, d, i)) for d in DIMS for f in FUNCTIONS
               for i in TRAINING]
            + [("cma", f, d, CMA_LINK_INSTANCE, cma(f, d, CMA_LINK_INSTANCE)) for d in DIMS for f in FUNCTIONS])
    got = store.get_many([run_key(t["identity"]) for *_, t in plan])
    checked, identical, mismatches, missing, ambiguous = 0, 0, [], [], []
    for kind, f, d, i, t in plan:
        k = run_key(t["identity"])
        if k not in got:
            missing.append([kind, f, d, i]); continue
        old = ref.get((kind, f, d, i), [])
        if len(old) != 1:
            ambiguous.append([kind, f, d, i, len(old)]); continue
        new, old = got[k], old[0]
        checked += 1
        ok = (list(new["hits"]) == list(old["hits"]) and new["evaluations"] == old["evaluations"]
              and float(new["final_error"]).hex() == float(old["final_error"]).hex())
        identical += ok
        if not ok:
            mismatches.append([kind, f, d, i])
    by_kind = {}
    for kind, *_ in plan:
        by_kind[kind] = by_kind.get(kind, 0) + 1
    doc = dict(stage="linkage tests", compared_fields=["hits", "evaluations", "final_error (bit for bit)"],
               runs_per_kind=by_kind, checked=checked, identical=identical, mismatches=mismatches, missing=missing,
               step1_entries_not_unique=ambiguous, passed=checked == len(plan) == identical,
               step2_results_digest=store.scientific_digest({run_key(t["identity"]) for *_, t in plan})[0],
               computation=current_computation())
    return json.loads(canonical(doc))


def main():
    doc = build()
    with open(LINKAGE, "w") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"linkage: {doc['identical']}/{sum(doc['runs_per_kind'].values())} identical; mismatches "
          f"{len(doc['mismatches'])}, missing {len(doc['missing'])}, Step 1 entries not unique "
          f"{len(doc['step1_entries_not_unique'])} -> {'PASSED' if doc['passed'] else 'FAILED'}")
    sys.exit(0 if doc["passed"] else 1)


if __name__ == "__main__":
    main()
