"""
Step 2 runs through the resumable runner (complexitylab.runner).

A run is identified by: variant (layout, basis, population), alpha, the enabled add-ons with their parameters,
problem (BBOB function, dimension, instance), budget and stopping rule, seed, code hashes (natorb sources; the shared
modules that can change computed results; COCO library) and environment. Study and block labels are metadata only.
Seeds as in Step 1: they depend only on (function, dimension, instance), so all variants are paired (common random
numbers as far as the random streams coincide; see qpso_no).

IPOP-CMA-ES runs use the Step 1 task and worker unchanged (qiopt.experiment.cma_task / cma_worker): same identity,
hence the same run keys as in Step 1.
"""
import os
import time
from datetime import datetime, timezone

from complexitylab import runner
from complexitylab.benchmarks import bbob

from . import qpso_no as NO

HERE = os.path.dirname(os.path.abspath(__file__))
ALGORITHM_FILES = [os.path.join(HERE, f) for f in ("qpso_no.py", "experiment.py")]
SHARED_COMPUTATION_MODULES = ["benchmarks/bbob.py", "analysis/measures.py", "runner.py"]
QMIN, FORGET = 0.1, 0.99

VARIANTS = {                                   # protocol, Section 2
    "V1": dict(layout=NO.LAYOUT_HISTORICAL, basis=NO.BASIS_CANONICAL, population=40),
    "V2": dict(layout=NO.LAYOUT_ORBITAL, basis=NO.BASIS_CANONICAL, population=40),
    "V3": dict(layout=NO.LAYOUT_ORBITAL, basis=NO.BASIS_NATURAL, population=40),
    "V4": dict(layout=NO.LAYOUT_ORBITAL, basis=NO.BASIS_ADAPTIVE, population=40),
    "historical": dict(layout=NO.LAYOUT_HISTORICAL, basis=NO.BASIS_CANONICAL, population=100),
}
LAYOUT_NAMES = {NO.LAYOUT_HISTORICAL: "historical (one sign per particle)", NO.LAYOUT_ORBITAL: "orbital (sign per coordinate)"}
BASIS_NAMES = {NO.BASIS_CANONICAL: "canonical", NO.BASIS_NATURAL: "natural", NO.BASIS_ADAPTIVE: "adaptive"}
E1_MODES = {1: "excited-state (quantum)", 2: "gaussian (classical control)"}
E2_MODES = {1: "natural orbitals (quantum)", 2: "canonical axes (classical control)"}
E3_MODES = {1: "kinetic hbar^2/kappa^2 (quantum)", 2: "entropy -T ln kappa (classical control 1)",
            3: "R = 0 (classical control 2)"}
_CODE = None


def seed_of(f, d, i):
    return 7_000_003 * f + 1009 * d + i              # as in Step 1


def code_identity():
    global _CODE
    if _CODE is None:
        libdir = os.path.dirname(bbob.LIB_PATH)
        src = os.path.join(libdir, "coco.c")
        pkg = os.path.dirname(runner.__file__)
        _CODE = {"algorithm_sources": runner.sha256_files(ALGORITHM_FILES),
                 "shared_computation_modules": runner.sha256_files(
                     [os.path.join(pkg, p) for p in SHARED_COMPUTATION_MODULES], root=pkg),
                 "benchmark_library": {"binary": runner.sha256_file(bbob.LIB_PATH),
                                       "source": runner.sha256_file(src) if os.path.exists(src) else None,
                                       "version": "coco-experiment 2.8.4"}}
    return _CODE


def addons(e1=0, p_e=0.0, e2=0, p_f=0.0, e3=0, e3_par=0.0):
    """Normalised add-on specification (only enabled add-ons appear)."""
    a = {}
    if e1:
        a["E1"] = {"mode": E1_MODES[e1], "p": float(p_e)}
    if e2:
        a["E2"] = {"mode": E2_MODES[e2], "p": float(p_f)}
    if e3:
        a["E3"] = {"mode": E3_MODES[e3], "parameter": float(e3_par) if e3 != 3 else None}
    return a


def task(variant, alpha, fid, d, inst, e1=0, p_e=0.0, e2=0, p_f=0.0, e3=0, e3_par=0.0, budget_multiplier=10000):
    """Identity and payload of one run."""
    v = VARIANTS[variant]
    if (e1 or e2 or e3) and v["layout"] != NO.LAYOUT_ORBITAL:
        raise ValueError("add-ons need the orbital layout")
    if e3 == 3:
        e3_par = 0.0
    maxevals = int(budget_multiplier * d)
    seed = seed_of(fid, d, inst)
    identity = {
        "algorithm": {"name": "natorb.qpso_no.run", "variant": variant, "layout": LAYOUT_NAMES[v["layout"]],
                      "basis": BASIS_NAMES[v["basis"]], "population": v["population"], "kernel": "laplace",
                      "alpha": float(alpha), "qmin": QMIN, "forget": FORGET,
                      "addons": addons(e1, p_e, e2, p_f, e3, e3_par)},
        "problem": {"suite": "bbob", "function": fid, "dimension": d, "instance": inst},
        "budget": {"max_evaluations": maxevals, "initialization_counted": True,
                   "stop": "f - f_opt <= 1e-8", "targets": "f_opt + 10^k, k = 2, 1.8, ..., -8"},
        "seed": seed,
        "code": code_identity(),
        "environment": runner.environment(),
    }
    payload = (v["layout"], v["basis"], v["population"], float(alpha), fid, d, inst, maxevals, seed,
               int(e1), float(p_e), int(e2), float(p_f), int(e3), float(e3_par))
    return {"identity": identity, "payload": payload}


def worker(payload):
    layout, basis, N, alpha, fid, d, inst, maxevals, seed, e1, p_e, e2, p_f, e3, e3_par = payload
    with bbob.Problem(fid, d, inst) as P:
        t = time.process_time()
        hit, err, ev, diag = NO.run(P.ptr, P.fopt, P.lower, P.upper, d, N, maxevals, seed, alpha, layout, basis,
                                    QMIN, FORGET, e1, p_e, e2, p_f, e3, e3_par)
        cpu = time.process_time() - t
    return ({"hits": hit, "final_error": float(err), "evaluations": int(ev),
             "diagnostics": {"e1_moves": int(diag[0]), "e2_moves": int(diag[1]), "kappa_final": float(diag[2]),
                             "kappa_min": float(diag[3]), "kappa_max": float(diag[4])}},
            {"cpu_seconds": cpu, "finished_utc": datetime.now(timezone.utc).isoformat()})


def warm_up():
    """Pool initializer: compile the numba code once per worker process."""
    with bbob.Problem(1, 2, 6) as P:
        for layout, basis in ((0, 0), (1, 0), (1, 1), (1, 2)):
            NO.run(P.ptr, P.fopt, P.lower, P.upper, 2, 10, 40, 1, 0.75, layout, basis, QMIN, FORGET,
                   0, 0.0, 0, 0.0, 0, 0.0)
        NO.run(P.ptr, P.fopt, P.lower, P.upper, 2, 10, 60, 1, 0.75, 1, 2, QMIN, FORGET, 1, 0.5, 1, 0.5, 1, 0.3)
