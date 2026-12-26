"""Amendment 17: one-at-a-time ablation of H9 on f21/f22, working instances 11-30, one seed. store/abl.sqlite."""
import time, numpy as np
from complexitylab import runner
from qiopt import experiment as E
import qcore_abl as A
INST = list(range(11, 31)); CELLS = [(21, 5), (22, 5), (21, 20), (22, 20)]
if __name__ == "__main__":
    store = runner.RunStore("store/abl.sqlite")
    for f, d in CELLS:
        st = runner.execute(store, [E.cma_task(f, d, i) for i in INST], E.cma_worker, study="abl", block=f"f{f}d{d}_ipop", processes=2)
        for v in A.VARIANTS:
            st = runner.execute(store, [A.task(f, d, i, variant=v) for i in INST], A.worker, study="abl", block=f"f{f}d{d}_{v}", processes=2)
        print(time.strftime("%H:%M:%S"), f"f{f} d{d} done", flush=True)
    store.snapshot("snapshots", label="abl"); print("total", store.count(), store.integrity_ok())
