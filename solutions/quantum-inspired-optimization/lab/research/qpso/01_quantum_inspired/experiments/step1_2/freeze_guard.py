"""
Freeze guard of Step 1.2 (protocol, Amendment 3), on top of complexitylab.freeze.

problems()            [] if the approved freeze is in place: approval document, approved SHA-256 of freeze.json,
                      valid self-hash, declared scope, complete and unchanged manifest and (for computations) the
                      same computational identity as frozen
frozen_computation()  the computational identity recorded in freeze.json (used by the analysis to build run keys)
store_context()       facts about the run store at proposal time; counts runs on the holdout / historical instances
"""
import json

from complexitylab import freeze
from config import FREEZE, FREEZE_APPROVAL, FREEZE_SCOPE, HISTORICAL, HOLDOUT, LAB


def problems(with_computation=True, freeze_path=FREEZE, approval_path=FREEZE_APPROVAL):
    from tasks import current_computation
    return freeze.verify(freeze_path, approval_path, LAB, FREEZE_SCOPE,
                         current_computation() if with_computation else None)


def frozen_computation(freeze_path=FREEZE):
    return freeze.load(freeze_path)["computation"]


def store_context(store):
    holdout = historical = 0
    for (ident,) in store.con.execute("SELECT identity FROM runs"):
        inst = json.loads(ident)["problem"]["instance"]
        holdout += inst in HOLDOUT
        historical += inst in HISTORICAL
    digest, n = store.scientific_digest()
    return dict(store_runs=n, store_scientific_digest=digest, runs_on_holdout_instances=holdout,
                runs_on_historical_instances=historical)
