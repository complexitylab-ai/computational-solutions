"""Deterministic test workload for test_runner.py (module-level so that worker processes can import it)."""
import sys
import time

import numpy as np


def worker(payload):
    seed, n, sleep = payload
    rng = np.random.RandomState(seed)
    x = rng.standard_normal(n)
    time.sleep(sleep)
    return ({"sum": float(x.sum()), "max": float(x.max()), "argmax": int(x.argmax()), "first": x[:3],
             "inf": float("inf")},
            {"cpu_seconds": time.process_time(), "pid_dependent": time.time()})


def tasks(n_tasks=60, sleep=0.05):
    return [{"identity": {"algorithm": {"name": "test", "n": 1000}, "seed": s, "code": "v1"},
             "payload": (s, 1000, sleep)} for s in range(n_tasks)]


if __name__ == "__main__":                 # child process used by the interruption test
    sys.path.insert(0, sys.argv[2])
    from complexitylab.runner import RunStore, execute
    store = RunStore(sys.argv[1])
    execute(store, tasks(), worker, study="test", block="b", processes=2)
