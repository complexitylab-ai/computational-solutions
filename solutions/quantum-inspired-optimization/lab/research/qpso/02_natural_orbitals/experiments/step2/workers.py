"""Worker dispatch for the runner: payload ("qpso", ...) -> natorb.experiment.worker, ("cma", ...) -> the Step 1
IPOP-CMA-ES worker (qiopt.experiment.cma_worker, unchanged)."""
import config  # noqa: F401  (sets sys.path)
from natorb import experiment as X
from qiopt import experiment as QX


def worker(payload):
    kind, p = payload
    return X.worker(p) if kind == "qpso" else QX.cma_worker(p)


def warm_up():
    X.warm_up()
