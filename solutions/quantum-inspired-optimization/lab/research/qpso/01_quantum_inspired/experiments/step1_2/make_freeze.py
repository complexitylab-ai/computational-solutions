"""
Freeze of Step 1.2 (protocol, Amendment 3).

    python make_freeze.py --propose
        Checks that the tuning is complete and reproducible from the store (tune.py --check), that the store holds no
        run on the holdout (81-95) or historical (1-5, 71-80) instances and that tuned_alpha.json was computed with
        the current computational identity; then writes freeze_proposed.json and prints its SHA-256. The team reviews
        the proposal and approves this SHA-256.

    python make_freeze.py --approve <SHA-256> --by "<who approved; which decision>"
        Accepts only freeze_proposed.json with exactly this SHA-256 that still matches the current state; copies it
        byte for byte to freeze.json and writes freeze_approval.json. Only after the team's approval.

    python make_freeze.py --verify
        Prints whether the approved freeze is in place (the same check run_block.py makes before holdout blocks).

    python make_freeze.py --check-proposal
        For reviewers, on any machine: prints the SHA-256 of freeze_proposed.json and checks its self-hash, scope and
        that the local files are exactly the proposed ones (the computational identity is compared only with
        --with-computation, since another machine has another environment).

Scope of the freeze: config.FREEZE_SCOPE (lock file, shared package sources and tests, qiopt sources, Step 1.2
scripts, tests, tuned_alpha.json, protocol). The computational identity (code hashes including the COCO binary,
environment) is part of the freeze. The three freeze files themselves are outside the scope.
"""
import argparse
import sys

import config  # noqa: F401
from complexitylab import freeze
from complexitylab.runner import RunStore
from config import FREEZE, FREEZE_APPROVAL, FREEZE_PROPOSED, FREEZE_SCOPE, LAB, STORE
import freeze_guard
from tasks import current_computation, load_tuned_document

STUDY = "qpso-step1.2 (Quantum-Inspired Optimization, series A and B, holdout 81-95)"


def propose():
    import tune
    ok, report = tune.check()
    if not ok:
        sys.exit("refused: tuning is not reproducible from the store:\n  " + "\n  ".join(report))
    comp = current_computation()
    tuned = load_tuned_document()
    if tuned.get("computation") != comp:
        sys.exit("refused: tuned_alpha.json was computed with another computational identity")
    ctx = freeze_guard.store_context(RunStore(STORE))
    if ctx["runs_on_holdout_instances"] or ctx["runs_on_historical_instances"]:
        sys.exit(f"refused: the store already holds runs on holdout/historical instances: {ctx}")
    ctx.update(tuning_runs=tuned["runs_used"], tuning_results_digest=tuned["tuning_results_digest"],
               tuning_grid=tuned["grid"])
    sha, doc = freeze.propose(FREEZE_PROPOSED, LAB, FREEZE_SCOPE, comp, STUDY, ctx)
    print(f"freeze_proposed.json: {len(doc['files'])} files; content_sha256 {doc['content_sha256']}")
    print(f"SHA-256 of freeze_proposed.json (to be approved): {sha}")


def approve(sha, by, decision):
    try:
        a = freeze.approve(FREEZE_PROPOSED, FREEZE, FREEZE_APPROVAL, sha, by, LAB, FREEZE_SCOPE,
                           current_computation(), decision)
    except ValueError as e:
        sys.exit(f"refused: {e}")
    print(f"freeze.json approved (SHA-256 {a['freeze_sha256']}); approval recorded in freeze_approval.json")


def verify():
    p = freeze_guard.problems(with_computation=True)
    print("FREEZE IN PLACE" if not p else "NOT FROZEN:\n  " + "\n  ".join(p))
    return 0 if not p else 1


def check_proposal(with_computation):
    import hashlib
    with open(FREEZE_PROPOSED, "rb") as fh:
        data = fh.read()
    doc = freeze.load(FREEZE_PROPOSED)
    p = freeze.check_document(doc, LAB, FREEZE_SCOPE, current_computation() if with_computation else None)
    print(f"SHA-256 of freeze_proposed.json: {hashlib.sha256(data).hexdigest()}")
    print(f"{len(doc['files'])} files; context: {doc['context']}")
    print("PROPOSAL MATCHES THE LOCAL FILES" if not p else "DIFFERENCES:\n  " + "\n  ".join(p))
    return 0 if not p else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--propose", action="store_true")
    g.add_argument("--approve", metavar="SHA256")
    g.add_argument("--verify", action="store_true")
    g.add_argument("--check-proposal", action="store_true")
    ap.add_argument("--with-computation", action="store_true")
    ap.add_argument("--by", default="")
    ap.add_argument("--decision", default="")
    a = ap.parse_args()
    if a.propose:
        propose()
    elif a.approve:
        approve(a.approve, a.by, a.decision)
    elif a.check_proposal:
        sys.exit(check_proposal(a.with_computation))
    else:
        sys.exit(verify())


if __name__ == "__main__":
    main()
