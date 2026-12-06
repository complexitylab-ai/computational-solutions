"""
Task lists of Step 1.2. Results are always looked up by run key (content address), never by block labels.

The computational identity in a run key (code hashes, COCO binary, environment) is by default the one of this machine.
use_computation() fixes it to a recorded identity (from freeze.json or tuned_alpha.json), so that the analysis finds
the stored runs on any machine (Amendment 3, item 6).
"""
import copy
import json

from config import (BASES, DIMS, FUNCTIONS, HISTORICAL, HOLDOUT, KERNELS, SERIES_A_ALPHAS, TRAINING, TUNED_ALPHA,
                    TUNING_GRID)
from qiopt import experiment as X


_FIXED = {}


def use_computation(computation):
    """Build run keys with a recorded computational identity: {"qpso": {"code", "environment"}, "cma": {...}}.
    None returns to the identity of this machine."""
    _FIXED.clear()
    _FIXED.update(copy.deepcopy(computation or {}))


def _fixed(t, kind):
    if kind in _FIXED:
        t["identity"]["code"] = copy.deepcopy(_FIXED[kind]["code"])
        t["identity"]["environment"] = copy.deepcopy(_FIXED[kind]["environment"])
    return t


def current_computation():
    """Computational identity of this machine, as it enters the run keys."""
    q, c = X.task(0, 0, 0.75, 1, 5, 6)["identity"], X.cma_task(1, 5, 6)["identity"]
    return copy.deepcopy({"qpso": {"code": q["code"], "environment": q["environment"]},
                          "cma": {"code": c["code"], "environment": c["environment"]}})


def qpso(base, kernel, alpha, f, d, inst):
    return _fixed(X.task(base, kernel, alpha, f, d, inst), "qpso")


def tuning_tasks(dims=DIMS):
    return [qpso(b, k, a, f, d, i) for d in dims for b in BASES for k in range(len(KERNELS)) for a in TUNING_GRID
            for f in FUNCTIONS for i in TRAINING]


def series_a_tasks(dims=DIMS):
    return [qpso(b, k, a, f, d, i) for d in dims for b in BASES for k in range(len(KERNELS)) for a in SERIES_A_ALPHAS
            for f in FUNCTIONS for i in HOLDOUT]


def load_tuned_document():
    with open(TUNED_ALPHA) as fh:
        return json.load(fh)


def load_tuned():
    t = load_tuned_document()
    return {(int(b), int(k), int(d)): v["alpha"] for b, k, d, v in
            ((x["base"], x["kernel"], x["dimension"], x) for x in t["selected"])}


def series_b_tasks(instances, dims=DIMS):
    tuned = load_tuned()
    return [qpso(b, k, tuned[(b, k, d)], f, d, i) for d in dims for b in BASES for k in range(len(KERNELS))
            for f in FUNCTIONS for i in instances]


def cma_tasks(instances, dims=DIMS):
    return [_fixed(X.cma_task(f, d, i), "cma") for d in dims for f in FUNCTIONS for i in instances]


BLOCKS = {
    "tuning": (lambda: tuning_tasks(), "qpso", False),
    "A-holdout": (lambda: series_a_tasks(), "qpso", True),
    "B-holdout": (lambda: series_b_tasks(HOLDOUT), "qpso", True),
    "B-historical": (lambda: series_b_tasks(HISTORICAL), "qpso", True),
    "cma-holdout": (lambda: cma_tasks(HOLDOUT), "cma", True),
    "cma-historical": (lambda: cma_tasks(HISTORICAL), "cma", True),
}
