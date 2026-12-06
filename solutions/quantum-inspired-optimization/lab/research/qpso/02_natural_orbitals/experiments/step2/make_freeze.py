"""
Freeze of Step 2 (protocol revision 3, Section 5, step 6).

    python make_freeze.py --propose
        Checks that the linkage tests passed and are reproducible from both stores, that every selection file
        (alpha_v2.json, screening.json, gate.json, controls.json) is reproducible from the store and was computed with
        the current computational identity, and that the store holds no run on the confirmatory instances 111-125;
        then writes freeze_proposed.json and prints its SHA-256. The team reviews the proposal and approves this
        SHA-256.

    python make_freeze.py --approve <SHA-256> --by "<who approved; which decision>" [--decision "..."]
        Accepts only freeze_proposed.json with exactly this SHA-256 that still matches the current state; copies it
        byte for byte to freeze.json and writes freeze_approval.json. Only after the team's approval.

    python make_freeze.py --verify
        Prints whether the approved freeze is in place (the same check run_block.py makes before the confirmatory
        block).

    python make_freeze.py --check-proposal [--with-computation]
        For reviewers, on any machine: SHA-256 of freeze_proposed.json, its self-hash, scope, and whether the local
        files are exactly the proposed ones (the computational identity only with --with-computation).

Scope: config.FREEZE_SCOPE (lock file, shared package, qiopt sources (IPOP-CMA-ES worker), natorb sources, Step 2
scripts, tests, results/step2/*.json, protocol). The computational identity is part of the freeze. The three freeze
files are outside the scope.
"""
import argparse
import hashlib
import json
import sys

import config  # noqa: F401
from complexitylab import freeze
from complexitylab.runner import RunStore, canonical
from config import (ALPHA_V2, CONTROLS, FREEZE, FREEZE_APPROVAL, FREEZE_PROPOSED, FREEZE_SCOPE, GATE, LAB, LINKAGE,
                    SCREENING, STORE)
import freeze_guard
from tasks import current_computation, design

STUDY = "qpso-step2 (natural orbitals; protocol revision 3; confirmatory instances 111-125)"
FILES = {"alpha": ALPHA_V2, "screening": SCREENING, "gate": GATE, "controls": CONTROLS}


def _read(path):
    with open(path) as fh:
        return json.load(fh)


def propose():
    import linkage
    import selection
    problems = []
    lk = linkage.build()
    if not lk["passed"]:
        problems.append("linkage tests did not pass")
    old = _read(LINKAGE)
    if {k: v for k, v in lk.items() if k != "computation"} != {k: v for k, v in old.items() if k != "computation"}:
        problems.append("linkage.json differs from the recomputed linkage")
    comp = current_computation()
    for stage, path in FILES.items():
        doc = _read(path)
        if doc["computation"] != comp:
            problems.append(f"{stage}: computed with another computational identity")
        if canonical(selection.build(stage, doc["computation"])) != canonical(doc):
            problems.append(f"{stage}: not reproducible from the store")
    store = RunStore(STORE)
    ctx = freeze_guard.store_context(store)
    if ctx["runs_on_confirmatory_instances"]:
        problems.append(f"the store already holds {ctx['runs_on_confirmatory_instances']} runs on 111-125")
    if problems:
        sys.exit("refused:\n  " + "\n  ".join(problems))
    dsg = design()
    gate = _read(GATE)
    ctx.update(linkage=f"{lk['identical']}/{lk['checked']} bit for bit",
               alpha_v2={d: v["alpha"] for d, v in _read(ALPHA_V2)["selected"].items()},
               screening_selected=_read(SCREENING)["selected"], gate_passed=gate["passed"],
               controls_selected=_read(CONTROLS)["selected"],
               confirmatory_design={str(d): {lab: list(spec) for lab, spec in cfg.items()} for d, cfg in dsg.items()},
               selection_digests={stage: _read(p)["results_digest"] for stage, p in FILES.items()})
    sha, doc = freeze.propose(FREEZE_PROPOSED, LAB, FREEZE_SCOPE, comp, STUDY, json.loads(canonical(ctx)))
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
    with open(FREEZE_PROPOSED, "rb") as fh:
        data = fh.read()
    doc = freeze.load(FREEZE_PROPOSED)
    p = freeze.check_document(doc, LAB, FREEZE_SCOPE, current_computation() if with_computation else None)
    print(f"SHA-256 of freeze_proposed.json: {hashlib.sha256(data).hexdigest()}")
    print(f"{len(doc['files'])} files")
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
