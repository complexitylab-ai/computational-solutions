"""Blind confirmation of QVIT-H9 (PROTOCOL.md, Amendment 16): H9 (with excitations) vs IPOP-CMA-ES, BBOB 24 functions,
d = 5 and 20, instances 171-185, two seeds per instance (repository seed and seed + 1). Resumable; store/blind9.sqlite."""
import copy, time
from complexitylab import runner
from qiopt import experiment as E
import qcore_h9 as H9
INST = list(range(171, 186)); F = list(range(1, 25)); SEEDS = (0, 1)
def ipop_task(f, d, i, s):
    t = copy.deepcopy(E.cma_task(f, d, i)); p = list(t["payload"]); p[-1] += s; t["payload"] = tuple(p); t["identity"]["seed"] += s; return t
def qvit_task(f, d, i, s):
    t = copy.deepcopy(H9.task(f, d, i)); p = list(t["payload"]); p[-1] += s; t["payload"] = tuple(p); t["identity"]["seed"] += s; return t
if __name__ == "__main__":
    store = runner.RunStore("store/blind9.sqlite")
    for d in (5, 20):
        for s in SEEDS:
            for name, mk, wk in (("ipop", ipop_task, E.cma_worker), ("qvit", qvit_task, H9.worker)):
                st = runner.execute(store, [mk(f, d, i, s) for f in F for i in INST], wk, study="blind9", block=f"d{d}_s{s}_{name}", processes=2)
                _, dig = store.snapshot("snapshots", label=f"blind9_d{d}_s{s}_{name}")
                print(time.strftime("%H:%M:%S"), f"d={d} seed+{s} {name}: {st} snapshot {dig[:12]}", flush=True)
    print("total", store.count(), "integrity", store.integrity_ok(), flush=True)
