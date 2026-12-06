"""
Official BBOB functions (COCO) callable from numba-compiled code.

The COCO C library (built by complexitylab.benchmarks.build_coco from the coco-experiment sdist) is loaded
with ctypes. `feval(prob, x, y)` is a numba function: pointers are passed as 64-bit integers, so optimizers
compiled with numba evaluate BBOB functions without Python overhead.

Any BBOB instance number can be requested (e.g. 6-10 for tuning, 81-95 for a holdout); suites are created
with an explicit instance list, cached per dimension.
"""
import ctypes
import os

import numpy as np
from numba import njit

from .build_coco import LIBDIR, lib_filename

LIB_PATH = os.environ.get("COMPLEXITYLAB_COCO_LIB", os.path.join(LIBDIR, lib_filename()))
if not os.path.exists(LIB_PATH):
    raise ImportError(f"COCO library not found at {LIB_PATH}; build it with: python -m complexitylab.benchmarks.build_coco")
_lib = ctypes.CDLL(LIB_PATH)

_lib.coco_suite.restype = ctypes.c_void_p
_lib.coco_suite.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p]
_lib.coco_suite_get_problem_by_function_dimension_instance.restype = ctypes.c_void_p
_lib.coco_suite_get_problem_by_function_dimension_instance.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
                                                                       ctypes.c_size_t, ctypes.c_size_t]
_lib.coco_problem_get_best_value.restype = ctypes.c_double
_lib.coco_problem_get_best_value.argtypes = [ctypes.c_void_p]
_lib.coco_problem_get_id.restype = ctypes.c_char_p
_lib.coco_problem_get_id.argtypes = [ctypes.c_void_p]
_lib.coco_problem_get_smallest_values_of_interest.restype = ctypes.POINTER(ctypes.c_double)
_lib.coco_problem_get_smallest_values_of_interest.argtypes = [ctypes.c_void_p]
_lib.coco_problem_get_largest_values_of_interest.restype = ctypes.POINTER(ctypes.c_double)
_lib.coco_problem_get_largest_values_of_interest.argtypes = [ctypes.c_void_p]
_lib.coco_problem_free.argtypes = [ctypes.c_void_p]
_lib.coco_set_log_level.argtypes = [ctypes.c_char_p]
_lib.coco_set_log_level.restype = ctypes.c_char_p
_lib.coco_set_log_level(b"error")

_ceval = _lib.coco_evaluate_function
_ceval.argtypes = [ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t]
_ceval.restype = None

# instances that may be requested; COCO generates instances from their numbers, so any positive integer works
INSTANCE_SPEC = "1-200"
_SUITES = {}

# standard instance sets of the QPSO study
TRAINING_INSTANCES = [6, 7, 8, 9, 10]
HOLDOUT_INSTANCES = list(range(81, 96))
HISTORICAL_INSTANCES = [1, 2, 3, 4, 5] + list(range(71, 81))   # cocoex 2.8.4 default for bbob

FUNCTION_GROUPS = {"separable f1-5": range(1, 6), "moderate conditioning f6-9": range(6, 10),
                   "ill-conditioned f10-14": range(10, 15), "multimodal, adequate structure f15-19": range(15, 20),
                   "multimodal, weak structure f20-24": range(20, 25)}


@njit
def feval(prob, x, y):
    """f(x) of COCO problem `prob` (pointer as int). x: contiguous float64 array, y: float64 array of length 1."""
    _ceval(prob, x.ctypes.data, y.ctypes.data)
    return y[0]


class Problem:
    """A BBOB problem: pointer (for feval), f_opt, bounds of the region of interest, id."""

    def __init__(self, fid, dim, inst):
        key = dim
        if key not in _SUITES:
            _SUITES[key] = _lib.coco_suite(b"bbob", f"instances: {INSTANCE_SPEC}".encode(),
                                           f"dimensions: {dim}".encode())
        p = _lib.coco_suite_get_problem_by_function_dimension_instance(_SUITES[key], fid, dim, inst)
        if not p:
            raise ValueError(f"BBOB problem f{fid} d{dim} i{inst} not available")
        self.ptr = p
        self.fid, self.dim, self.inst = fid, dim, inst
        self.fopt = _lib.coco_problem_get_best_value(p)
        self.lower = _lib.coco_problem_get_smallest_values_of_interest(p)[0]
        self.upper = _lib.coco_problem_get_largest_values_of_interest(p)[0]
        self.id = _lib.coco_problem_get_id(p).decode()
        self._y = np.zeros(1)

    def __call__(self, x):
        return feval(self.ptr, np.ascontiguousarray(x, dtype=np.float64), self._y)

    def free(self):
        if self.ptr:
            _lib.coco_problem_free(self.ptr)
            self.ptr = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.free()


def verify_against_cocoex(dims=(5, 20), instances=(1, 6, 81), n_points=3, seed=0):
    """Compare values with the cocoex package on random points. Returns (problems checked, max abs difference)."""
    import cocoex
    rng = np.random.default_rng(seed)
    spec = "instances: " + ",".join(str(i) for i in instances)
    suite = cocoex.Suite("bbob", spec, "dimensions: " + ",".join(str(d) for d in dims))
    n, maxdiff = 0, 0.0
    for P in suite:
        with Problem(P.id_function, P.dimension, P.id_instance) as Q:
            assert Q.id == P.id and Q.fopt == P._best_value, (Q.id, P.id)
            for _ in range(n_points):
                x = rng.uniform(-5, 5, P.dimension)
                maxdiff = max(maxdiff, abs(P(x) - Q(x)))
        n += 1
    return n, maxdiff
