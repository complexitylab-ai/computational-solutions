"""
Tests of the Step 1.2 analysis pipeline (experiments/step1_2).

  1. tuning rule: total targets, then total AUC, then the smallest alpha;
  2. a Holm family on synthetic counts with known effects (sign-flip p-values, score units, Holm decisions);
  3. counts and AUC from run results;
  4. guard: blocks on the holdout or historical instances are refused without the approved freeze;
  5. guard on the real tree (Amendment 3): a forged freeze (empty manifest, invalid checksum) is refused with and
     without an approval document; a proposal of the current state, approved into TEMPORARY files, passes (the real
     manifest is complete) and fails for another environment; the real freeze files are never written (changes of
     frozen files: shared/tests/test_freeze.py);
  6. run keys from a recorded computational identity: another machine (other environment, other COCO binary) finds
     the same stored runs only through the recorded identity.

Run: python tests/test_step1_2_analysis.py
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.join(HERE, "..", "experiments", "step1_2")
sys.path.insert(0, STEP)
import config  # noqa: E402,F401
from analysis_lib import counts_and_auc, family, select_alpha  # noqa: E402


def test_tuning_rule():
    rows = [dict(alpha=0.4, targets=100, auc=5.0), dict(alpha=0.5, targets=120, auc=4.0),
            dict(alpha=0.6, targets=120, auc=4.5), dict(alpha=0.75, targets=120, auc=4.5)]
    assert select_alpha(rows)["alpha"] == 0.6                       # tie on targets -> AUC -> smallest alpha
    assert select_alpha(rows[:2])["alpha"] == 0.5


def test_family_known_effects():
    rng = np.random.default_rng(3)
    ref = rng.integers(5, 45, size=(24, 15))
    better = ref + 1                                                 # every instance +1 target
    same = ref.copy()
    noise = ref + rng.choice([-1, 1], size=(24, 15))                 # symmetric noise
    rows = family(ref, [better, same, noise], ["better", "same", "noise"], n_boot=2000)
    r = {x["label"]: x for x in rows}
    assert r["better"]["p_signflip"] == 2 / 2 ** 24 and r["better"]["significant"]
    assert abs(r["better"]["mean_diff"] - 1 / 51) < 1e-15
    assert r["same"]["p_signflip"] == 1.0 and not r["same"]["significant"]
    assert not r["noise"]["significant"]
    assert r["better"]["p_holm"] == min(1.0, 3 * 2 / 2 ** 24)       # smallest p, family of 3


def test_counts_and_auc():
    res = [[{"hits": [1] * 10 + [-1] * 41}, {"hits": [5000] * 51}]]
    c, u = counts_and_auc(res, 5)
    assert c.tolist() == [[10, 51]] and abs(u[0, 0] - 10 / 51) < 1e-15 and abs(u[0, 1] - (1 - 3 / 4)) < 1e-15


def test_holdout_guard():
    freeze = os.path.join(STEP, "freeze.json")
    if os.path.exists(freeze):
        test_holdout_guard.report = "SKIPPED: freeze already in place"
        return
    for block in ("A-holdout", "B-historical", "cma-holdout"):
        p = subprocess.run([sys.executable, "run_block.py", block], cwd=STEP, capture_output=True, text=True)
        assert p.returncode != 0 and "refused" in (p.stdout + p.stderr), block


def test_guard_real_tree():
    import freeze_guard
    from complexitylab import freeze
    from config import FREEZE_SCOPE, LAB
    from tasks import current_computation
    d = tempfile.mkdtemp()
    fz, ap, pr = (os.path.join(d, n) for n in ("freeze.json", "freeze_approval.json", "freeze_proposed.json"))
    with open(fz, "w") as fh:                                         # the reviewer's forged freeze
        json.dump({"created_utc": "2026-12-04", "manifest_sha256": "invalid", "files": {}}, fh)
    assert freeze_guard.problems(True, fz, ap)
    with open(fz, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    with open(ap, "w") as fh:
        json.dump({"format": freeze.APPROVAL_FORMAT, "freeze_sha256": sha}, fh)
    assert freeze_guard.problems(True, fz, ap)
    os.remove(fz), os.remove(ap)
    comp = current_computation()
    sha, doc = freeze.propose(pr, LAB, FREEZE_SCOPE, comp, "test")
    freeze.approve(pr, fz, ap, sha, "test only", LAB, FREEZE_SCOPE, comp)
    assert freeze_guard.problems(True, fz, ap) == []
    assert "benchmark_library" in doc["computation"]["qpso"]["code"] and doc["computation"]["cma"]["environment"]["cma"]
    for must in ("requirements-lock.txt", "shared/src/complexitylab/runner.py", "shared/src/complexitylab/freeze.py",
                 "research/qpso/01_quantum_inspired/src/qiopt/kernels.py",
                 "research/qpso/01_quantum_inspired/experiments/step1_2/make_freeze.py",
                 "research/qpso/01_quantum_inspired/results/step1_2/tuned_alpha.json",
                 "research/qpso/01_quantum_inspired/protocol.md"):
        assert must in doc["files"], must
    assert not any("freeze" in f and f.endswith(".json") for f in doc["files"])  # freeze files outside the scope
    other = json.loads(json.dumps(comp))
    other["qpso"]["environment"]["numpy"] = "0.0"
    assert any("numpy" in x for x in freeze.verify(fz, ap, LAB, FREEZE_SCOPE, other))
    shutil.rmtree(d)


def test_keys_from_recorded_identity():
    from complexitylab import runner as R
    from complexitylab.runner import run_key
    from qiopt import experiment as X
    from tasks import cma_tasks, current_computation, qpso, use_computation
    recorded = current_computation()
    here = run_key(qpso(1, 3, 0.75, 7, 20, 8)["identity"]), run_key(cma_tasks([8], (20,))[0]["identity"])
    env, code = R.environment, X.code_identity()
    other_code = json.loads(json.dumps(code))
    other_code["benchmark_library"]["binary"] = "0" * 64
    R.environment = lambda packages=("numpy",): {"python": "3.14.4", "system": "Windows", "numpy": "2.5.5"}
    X._CODE = other_code
    try:
        other = run_key(qpso(1, 3, 0.75, 7, 20, 8)["identity"]), run_key(cma_tasks([8], (20,))[0]["identity"])
        assert other[0] != here[0] and other[1] != here[1]           # without the recorded identity: other keys
        use_computation(recorded)
        again = run_key(qpso(1, 3, 0.75, 7, 20, 8)["identity"]), run_key(cma_tasks([8], (20,))[0]["identity"])
        assert again == here                                          # with it: the stored runs are found
    finally:
        R.environment, X._CODE = env, code
        use_computation(None)


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS ", name, getattr(fn, "report", ""))
            except AssertionError as e:
                failed += 1
                print("FAIL ", name, "->", e)
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
