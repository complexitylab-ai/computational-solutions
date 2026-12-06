"""
Deterministic replay of real Step 1 runs: a block of QPSO-family runs is killed in the middle and resumed; its
scientific digest must equal that of an uninterrupted computation of the same block (timings excluded).

Run: python tests/test_resume_qpso.py   (POSIX: uses SIGKILL)
"""
import os
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from complexitylab.runner import RunStore, execute  # noqa: E402
from qiopt import experiment as X  # noqa: E402


def block():
    return [X.task(b, k, 0.75, f, 5, 6, budget_multiplier=2000)
            for b in (0, 1) for k in range(7) for f in (1, 8, 15, 21)]


def run_block(path, processes=2):
    st = RunStore(path)
    s = execute(st, block(), X.worker, study="test", block="resume", processes=processes, initializer=X.warm_up)
    return st, s


if __name__ == "__main__" and len(sys.argv) > 1:          # child: compute the block into sys.argv[1]
    run_block(sys.argv[1])
    sys.exit(0)


def test_resume_qpso():
    tmp = tempfile.mkdtemp(prefix="resume_qpso_")
    ref, _ = run_block(os.path.join(tmp, "reference.sqlite"))
    path = os.path.join(tmp, "killed.sqlite")
    child = subprocess.Popen([sys.executable, os.path.abspath(__file__), path], start_new_session=True)
    st = None
    for _ in range(600):                                  # kill once some, but not all, runs are stored
        time.sleep(0.05)
        if os.path.exists(path):
            n = RunStore(path).count()
            if n >= 10:
                break
    os.killpg(child.pid, signal.SIGKILL)
    child.wait()
    st = RunStore(path)
    n_killed = st.count()
    assert st.integrity_ok() and 0 < n_killed < 56, n_killed
    _, s = run_block(path)
    assert s["computed"] == 56 - n_killed
    assert st.scientific_digest() == ref.scientific_digest()
    test_resume_qpso.report = f"killed after {n_killed}/56 runs; resumed digest identical"


if __name__ == "__main__":
    try:
        test_resume_qpso()
        print("PASS  test_resume_qpso", test_resume_qpso.report)
        print("ALL PASSED")
    except AssertionError as e:
        print("FAIL  test_resume_qpso ->", e)
        sys.exit(1)
