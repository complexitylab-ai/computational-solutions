"""
Tests of the computation standard (complexitylab.runner).

  atomic persistence + checkpointing: a block is killed with SIGKILL while running; the database stays intact,
      keeps only complete runs, and a second execution completes the remaining runs;
  deterministic replay: the scientific digest of the interrupted-and-resumed database equals that of an
      uninterrupted run (timings and timestamps excluded);
  idempotency: executing a finished block again computes nothing and adds no rows;
  time limit: a block stopped by its time limit resumes correctly;
  snapshots: the backup copy is self-contained, has the same digest, and its SHA-256 file is correct;
  identity: keys do not depend on study/block labels; exact float round trip.

Run: python tests/test_runner.py   (POSIX: uses SIGKILL)
"""
import os
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _runner_work as W  # noqa: E402
from complexitylab.runner import RunStore, decode_result, encode_result, execute, run_key, sha256_file  # noqa: E402

TMP = tempfile.mkdtemp(prefix="runner_test_")


def _reference():
    ref = RunStore(os.path.join(TMP, "reference.sqlite"))
    s = execute(ref, W.tasks(), W.worker, processes=2)
    assert s["computed"] == 60
    return ref


def test_kill_resume_replay_idempotent():
    ref = _reference()
    path = os.path.join(TMP, "killed.sqlite")
    pkg = os.path.abspath(os.path.join(HERE, "..", "src"))
    child = subprocess.Popen([sys.executable, os.path.join(HERE, "_runner_work.py"), path, pkg],
                             start_new_session=True)
    time.sleep(1.2)
    os.killpg(child.pid, signal.SIGKILL)               # kill the block and its worker processes
    child.wait()
    st = RunStore(path)
    assert st.integrity_ok()
    n_killed = st.count()
    assert 0 < n_killed < 60, n_killed                  # interrupted in the middle, only complete runs kept
    s = execute(st, W.tasks(), W.worker, processes=2)
    assert s["already_done"] == n_killed and s["computed"] == 60 - n_killed
    assert st.scientific_digest() == ref.scientific_digest()
    s2 = execute(st, W.tasks(), W.worker, processes=2)  # idempotency
    assert s2["computed"] == 0 and st.count() == 60
    test_kill_resume_replay_idempotent.report = f"killed after {n_killed}/60 runs"


def test_time_limit_resume():
    ref = RunStore(os.path.join(TMP, "reference.sqlite"))
    st = RunStore(os.path.join(TMP, "limited.sqlite"))
    s = execute(st, W.tasks(sleep=0.1), W.worker, processes=2, time_limit=0.8)
    assert s["stopped_by_time_limit"] and 0 < st.count() < 60
    execute(st, W.tasks(sleep=0.1), W.worker, processes=2)
    assert st.scientific_digest() == ref.scientific_digest()   # sleep is not part of the identity


def test_in_process_equals_pool():
    ref = RunStore(os.path.join(TMP, "reference.sqlite"))
    st = RunStore(os.path.join(TMP, "inprocess.sqlite"))
    execute(st, W.tasks(sleep=0.0), W.worker, processes=0)
    assert st.scientific_digest() == ref.scientific_digest()


def test_snapshot():
    ref = RunStore(os.path.join(TMP, "reference.sqlite"))
    path, digest = ref.snapshot(os.path.join(TMP, "snapshots"), label="block1")
    assert sha256_file(path) == digest
    assert open(path + ".sha256").read().split()[0] == digest
    snap = RunStore(path)
    assert snap.integrity_ok() and snap.scientific_digest() == ref.scientific_digest()


def test_identity_and_encoding():
    a = {"algorithm": {"alpha": 0.75, "N": 40}, "seed": 3}
    b = {"seed": 3, "algorithm": {"N": 40, "alpha": 0.75}}
    assert run_key(a) == run_key(b)
    r = {"x": [0.1, 1e-300, -2.5e17, float("inf")], "n": 5}
    assert decode_result(encode_result(r)) == r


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
