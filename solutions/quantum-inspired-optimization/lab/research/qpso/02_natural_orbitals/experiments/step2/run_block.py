"""
Execute one block of Step 2 through the resumable runner, then snapshot the store.

    python run_block.py linkage [--time-limit 3300] [--processes 2]
    python run_block.py alpha-v2 | screening | gate | controls
    python run_block.py confirmatory        (refused unless the team-approved freeze is in place)

Re-running a block continues where it stopped; finished runs are never recomputed. Every task of a block must lie on
the instances allowed for that block (tasks.BLOCKS); the confirmatory instances 111-125 are used only by the
confirmatory block, after the approved freeze.
"""
import argparse
import json
import os
import sys
import time

import config  # noqa: F401  (sets sys.path)
import freeze_guard
import workers
from complexitylab.runner import RunStore, execute
from config import CONFIRMATORY, SNAPSHOTS, STORE, STUDY
from tasks import BLOCKS


def check_freeze():
    problems = freeze_guard.problems(with_computation=True)
    if problems:
        sys.exit("refused: the confirmatory block needs the approved freeze in place:\n  " + "\n  ".join(problems))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("block", choices=sorted(BLOCKS))
    ap.add_argument("--time-limit", type=float, default=3300)
    ap.add_argument("--processes", type=int, default=2)
    a = ap.parse_args()
    make, needs_freeze, allowed = BLOCKS[a.block]
    if needs_freeze:
        check_freeze()
    tasks = make()
    bad = sorted({t["identity"]["problem"]["instance"] for t in tasks} - allowed)
    if bad:
        sys.exit(f"refused: block {a.block} would use instances {bad}")
    if not needs_freeze and any(t["identity"]["problem"]["instance"] in CONFIRMATORY for t in tasks):
        sys.exit("refused: confirmatory instances outside the confirmatory block")
    store = RunStore(STORE)
    t0 = time.time()
    s = execute(store, tasks, workers.worker, study=STUDY, block=a.block, processes=a.processes,
                time_limit=a.time_limit, initializer=workers.warm_up, log=print)
    snap, digest = store.snapshot(SNAPSHOTS, label=f"step2-{a.block}")
    s.update(block=a.block, store_runs=store.count(), snapshot=os.path.basename(snap), sha256=digest,
             wall_seconds=round(time.time() - t0))
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
