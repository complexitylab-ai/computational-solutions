"""
Execute one block of Step 1.2 through the resumable runner, then snapshot the store.

    python run_block.py tuning [--time-limit 3300] [--processes 2]
    python run_block.py A-holdout ...        (refused unless the team-approved freeze is in place)

Re-running a block continues where it stopped; finished runs are never recomputed. Blocks that touch the holdout
or the historical instances are refused unless the team-approved freeze is in place (protocol, Amendment 3; see
freeze_guard.py): holdout results are produced once, after the freeze.
"""
import argparse
import json
import os
import sys
import time

import config  # noqa: F401  (sets sys.path)
import freeze_guard
from config import SNAPSHOTS, STORE
from complexitylab.runner import RunStore, execute
from qiopt import experiment as X
from tasks import BLOCKS


def check_freeze():
    """Amendment 3: approval document, approved SHA-256 of freeze.json, self-hash, declared scope, complete and
    unchanged manifest, and the same computational identity (code hashes, COCO binary, environment) as frozen."""
    problems = freeze_guard.problems(with_computation=True)
    if problems:
        sys.exit("refused: holdout/historical blocks need the approved freeze in place:\n  " + "\n  ".join(problems))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("block", choices=sorted(BLOCKS))
    ap.add_argument("--time-limit", type=float, default=3300)
    ap.add_argument("--processes", type=int, default=2)
    a = ap.parse_args()
    make, kind, needs_freeze = BLOCKS[a.block]
    if needs_freeze:
        check_freeze()
    tasks = make()
    store = RunStore(STORE)
    worker, init = (X.worker, X.warm_up) if kind == "qpso" else (X.cma_worker, None)
    t0 = time.time()
    s = execute(store, tasks, worker, study="qpso-step1", block=a.block, processes=a.processes,
                time_limit=a.time_limit, initializer=init, log=print)
    snap, digest = store.snapshot(SNAPSHOTS, label=a.block)
    s.update(block=a.block, store_runs=store.count(), snapshot=os.path.basename(snap), sha256=digest,
             wall_seconds=round(time.time() - t0))
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
