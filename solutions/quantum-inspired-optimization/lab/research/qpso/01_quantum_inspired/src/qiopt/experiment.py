"""
Step 1 experiments through the resumable runner (complexitylab.runner).

A run is identified by: algorithm (qpso_family.run with base, kernel, alpha, N, qmin, forget), problem (BBOB function,
dimension, instance), budget and stopping rule, seed, code hashes (algorithm sources; the shared modules that can
change computed results — benchmark access, target bookkeeping, result encoding; COCO library) and environment. Series and block labels are metadata only, so a configuration requested by several series is
computed once (protocol, Amendment 1).
"""
import os
import time
from datetime import datetime, timezone

from complexitylab import runner
from complexitylab.benchmarks import bbob

from . import kernels as K
from . import qpso_family as QF

HERE = os.path.dirname(os.path.abspath(__file__))
ALGORITHM_FILES = [os.path.join(HERE, f) for f in ("kernels.py", "qpso_family.py", "experiment.py")]
POPULATION = {QF.BASE_HISTORICAL: 100, QF.BASE_NOQPSO: 40}      # protocol, Amendment 1
QMIN, FORGET = 0.1, 0.99
SHARED_COMPUTATION_MODULES = ["benchmarks/bbob.py", "analysis/measures.py", "runner.py"]
_CODE = None


def seed_of(f, d, i):
    return 7_000_003 * f + 1009 * d + i


def code_identity():
    global _CODE
    if _CODE is None:
        libdir = os.path.dirname(bbob.LIB_PATH)
        src = os.path.join(libdir, "coco.c")
        pkg = os.path.dirname(runner.__file__)
        _CODE = {"algorithm_sources": runner.sha256_files(ALGORITHM_FILES),
                 # shared modules that can change computed results: benchmark access, target bookkeeping, result
                 # encoding. Analysis statistics and plotting are excluded, so that they can evolve without
                 # invalidating stored runs.
                 "shared_computation_modules": runner.sha256_files(
                     [os.path.join(pkg, p) for p in SHARED_COMPUTATION_MODULES], root=pkg),
                 "benchmark_library": {"binary": runner.sha256_file(bbob.LIB_PATH),
                                       "source": runner.sha256_file(src) if os.path.exists(src) else None,
                                       "version": "coco-experiment 2.8.4"}}
    return _CODE


def task(base, kernel, alpha, fid, d, inst, budget_multiplier=10000):
    """Identity and payload of one run (base: 0/1, kernel: index into kernels.KERNELS)."""
    N = POPULATION[base]
    maxevals = int(budget_multiplier * d)
    seed = seed_of(fid, d, inst)
    identity = {
        "algorithm": {"name": "qiopt.qpso_family.run", "base": QF.BASES[base], "kernel": K.KERNELS[kernel],
                      "alpha": float(alpha), "population": N, "qmin": QMIN, "forget": FORGET},
        "problem": {"suite": "bbob", "function": fid, "dimension": d, "instance": inst},
        "budget": {"max_evaluations": maxevals, "initialization_counted": True,
                   "stop": "f - f_opt <= 1e-8", "targets": "f_opt + 10^k, k = 2, 1.8, ..., -8"},
        "seed": seed,
        "code": code_identity(),
        "environment": runner.environment(),
    }
    return {"identity": identity, "payload": (base, kernel, float(alpha), N, fid, d, inst, maxevals, seed)}


def worker(payload):
    base, kernel, alpha, N, fid, d, inst, maxevals, seed = payload
    with bbob.Problem(fid, d, inst) as P:
        t = time.process_time()
        hit, err, ev = QF.run(P.ptr, P.fopt, P.lower, P.upper, d, N, maxevals, seed, kernel, base, alpha, QMIN, FORGET)
        cpu = time.process_time() - t
    return ({"hits": hit, "final_error": float(err), "evaluations": int(ev)},
            {"cpu_seconds": cpu, "finished_utc": datetime.now(timezone.utc).isoformat()})


def warm_up():
    """Pool initializer: compile the numba code once per worker process."""
    with bbob.Problem(1, 2, 6) as P:
        for b in (0, 1):
            for k in range(len(K.KERNELS)):
                QF.run(P.ptr, P.fopt, P.lower, P.upper, 2, 10, 40, 1, k, b, 0.75)


# ------------------------------------------------------------------------------------------- IPOP-CMA-ES reference
CMA_FILES = [os.path.join(HERE, "experiment.py")]


def cma_task(fid, d, inst, budget_multiplier=10000):
    """IPOP-CMA-ES (pycma): x0 ~ U[-4, 4]^d from the run seed, sigma0 = 2, population 4 + floor(3 ln d) doubled at
    every restart, same budget, stopping rule and seed as the QPSO runs (protocol section 9)."""
    maxevals = int(budget_multiplier * d)
    seed = seed_of(fid, d, inst)
    identity = {
        "algorithm": {"name": "ipop-cma-es (pycma)", "x0": "U[-4,4]^d from seed", "sigma0": 2.0,
                      "popsize": "4 + floor(3 ln d), doubled per restart"},
        "problem": {"suite": "bbob", "function": fid, "dimension": d, "instance": inst},
        "budget": {"max_evaluations": maxevals, "stop": "f - f_opt <= 1e-8",
                   "targets": "f_opt + 10^k, k = 2, 1.8, ..., -8"},
        "seed": seed,
        "code": {"sources": runner.sha256_files(CMA_FILES), "benchmark_library": code_identity()["benchmark_library"],
                 "shared_computation_modules": code_identity()["shared_computation_modules"]},
        "environment": runner.environment(packages=("numpy", "numba", "llvmlite", "scipy", "cma")),
    }
    return {"identity": identity, "payload": (fid, d, inst, maxevals, seed)}


def cma_worker(payload):
    import math
    import numpy as np
    import cma
    from complexitylab.analysis.measures import TARGETS
    fid, d, inst, maxevals, seed = payload
    t0 = time.process_time()
    rng = np.random.default_rng(seed)
    hit = np.full(TARGETS.shape[0], -1, dtype=np.int64)
    k, evals, best = 0, 0, math.inf
    lam = 4 + int(3 * math.log(d))
    with bbob.Problem(fid, d, inst) as P:
        while evals < maxevals and k < TARGETS.shape[0]:
            es = cma.CMAEvolutionStrategy(rng.uniform(-4, 4, d), 2.0,
                                          {"popsize": lam, "verbose": -9, "seed": int(rng.integers(1, 2 ** 31 - 1)),
                                           "maxfevals": maxevals - evals})
            while not es.stop() and evals < maxevals and k < TARGETS.shape[0]:
                X = es.ask()
                F = []
                for xx in X:
                    if evals >= maxevals or k >= TARGETS.shape[0]:
                        break
                    fx = P(xx)
                    evals += 1
                    F.append(fx)
                    if fx < best:
                        best = fx
                        while k < TARGETS.shape[0] and best - P.fopt <= TARGETS[k]:
                            hit[k] = evals
                            k += 1
                if len(F) < len(X):
                    break
                es.tell(X, F)
            lam *= 2
        err = best - P.fopt
    return ({"hits": hit, "final_error": float(err), "evaluations": int(evals)},
            {"cpu_seconds": time.process_time() - t0, "finished_utc": datetime.now(timezone.utc).isoformat()})
