"""
Freeze guard of Step 2 (protocol revision 3, Section 5, step 6), on top of complexitylab.freeze.

problems()            [] if the approved freeze is in place: approval document, approved SHA-256 of freeze.json,
                      valid self-hash, declared scope, complete and unchanged manifest and (for computations) the
                      same computational identity as frozen
frozen_computation()  the computational identity recorded in freeze.json
store_context()       facts about the run store at proposal time; counts runs on the confirmatory instances
"""
import json

from complexitylab import freeze
from config import CONFIRMATORY, FREEZE, FREEZE_APPROVAL, FREEZE_SCOPE, LAB, VALIDATION


def problems(with_computation=True, freeze_path=FREEZE, approval_path=FREEZE_APPROVAL):
    from tasks import current_computation
    return freeze.verify(freeze_path, approval_path, LAB, FREEZE_SCOPE,
                         current_computation() if with_computation else None)


def frozen_computation(freeze_path=FREEZE):
    return freeze.load(freeze_path)["computation"]


def store_context(store):
    confirmatory = validation = 0
    for (ident,) in store.con.execute("SELECT identity FROM runs"):
        inst = json.loads(ident)["problem"]["instance"]
        confirmatory += inst in CONFIRMATORY
        validation += inst in VALIDATION
    digest, n = store.scientific_digest()
    return dict(store_runs=n, store_scientific_digest=digest, runs_on_confirmatory_instances=confirmatory,
                runs_on_validation_instances=validation)
