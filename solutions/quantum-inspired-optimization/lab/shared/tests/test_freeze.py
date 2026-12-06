"""
Tests of complexitylab.freeze (research freeze standard) and complexitylab.snapshots (restore from snapshots).

Freeze: the full life cycle; every defect found in the review of Step 1.2b is checked explicitly:
  - approval must accept exactly the reviewed proposal (SHA-256 of the file), not re-create a manifest;
  - verification must check completeness of the manifest, its self-hash and the declared scope (a forged freeze.json
    with an empty file list and an invalid checksum must be refused, with or without an approval document);
  - the computational identity (code hashes incl. the benchmark binary, environment) is part of the freeze.
Snapshots: verification against .sha256, refusal on corruption, restore through the backup API with identical digest,
protection of runs that exist only in the working store.

Run: python tests/test_freeze.py
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from complexitylab import freeze, snapshots  # noqa: E402
from complexitylab.runner import RunStore, encode_result  # noqa: E402

SCOPE = {"patterns": ["src/**/*.py", "protocol.md", "results/tuned.json"], "exclude": ["*/__pycache__/*"]}
COMP = {"qpso": {"code": {"algorithm": "a1", "benchmark_library": {"binary": "b1"}}, "environment": {"numpy": "2.5"}}}


def _tree():
    root = tempfile.mkdtemp()
    for rel, text in {"src/pkg/a.py": "x = 1\n", "src/pkg/sub/b.py": "y = 2\n", "protocol.md": "# P\n",
                      "results/tuned.json": "{}\n", "src/pkg/__pycache__/a.cpython.pyc": "junk",
                      "notes.txt": "outside the scope\n"}.items():
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
    return root, {n: os.path.join(root, n) for n in ("proposed.json", "freeze.json", "approval.json")}


def _approved():
    root, P = _tree()
    sha, _ = freeze.propose(P["proposed.json"], root, SCOPE, COMP, "test")
    freeze.approve(P["proposed.json"], P["freeze.json"], P["approval.json"], sha, "team (test)", root, SCOPE, COMP)
    return root, P, sha


def _refused(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def test_life_cycle():
    root, P = _tree()
    sha, doc = freeze.propose(P["proposed.json"], root, SCOPE, COMP, "test")
    assert sorted(doc["files"]) == ["protocol.md", "results/tuned.json", "src/pkg/a.py", "src/pkg/sub/b.py"]
    assert freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, COMP)        # nothing approved yet
    assert _refused(lambda: freeze.approve(P["proposed.json"], P["freeze.json"], P["approval.json"], "0" * 64,
                                           "team", root, SCOPE, COMP))                    # not the reviewed file
    assert _refused(lambda: freeze.approve(P["proposed.json"], P["freeze.json"], P["approval.json"], sha, " ",
                                           root, SCOPE, COMP))                            # approver required
    a = freeze.approve(P["proposed.json"], P["freeze.json"], P["approval.json"], sha, "team (test)", root, SCOPE, COMP)
    with open(P["proposed.json"], "rb") as f1, open(P["freeze.json"], "rb") as f2:
        assert f1.read() == f2.read()                                                     # byte-for-byte copy
    assert a["freeze_sha256"] == sha and a["content_sha256"] == doc["content_sha256"]
    assert freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, COMP) == []
    assert freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, None) == []
    assert _refused(lambda: freeze.approve(P["proposed.json"], P["freeze.json"], P["approval.json"], sha, "again",
                                           root, SCOPE, COMP))                            # a freeze exists already


def test_changed_missing_extra_files():
    for change in ("modify", "delete", "add"):
        root, P, _ = _approved()
        if change == "modify":
            with open(os.path.join(root, "src/pkg/a.py"), "a") as f:
                f.write("x = 2\n")
            key = "files changed"
        elif change == "delete":
            os.remove(os.path.join(root, "src/pkg/sub/b.py"))
            key = "missing"
        else:
            with open(os.path.join(root, "src/pkg/sub/new.py"), "w") as f:
                f.write("z = 3\n")
            key = "incomplete manifest"
        p = freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, COMP)
        assert any(key in x for x in p), (change, p)
    root, P, _ = _approved()
    with open(os.path.join(root, "notes.txt"), "a") as f:                                  # outside the scope
        f.write("more\n")
    assert freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, COMP) == []


def test_forged_empty_manifest_is_refused():
    """The case found in the review: freeze.json with an empty file list and an invalid checksum."""
    root, P = _tree()
    forged = {"format": freeze.FORMAT, "created_utc": "2026-12-04", "manifest_sha256": "invalid", "files": {}}
    with open(P["freeze.json"], "w") as f:
        json.dump(forged, f)
    assert freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, COMP)          # no approval document
    with open(P["freeze.json"], "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    with open(P["approval.json"], "w") as f:                                               # forged approval too
        json.dump({"format": freeze.APPROVAL_FORMAT, "freeze_sha256": sha}, f)
    p = freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, COMP)
    assert any("content_sha256" in x for x in p) and any("lists no files" in x for x in p)
    assert any("incomplete manifest" in x for x in p)


def test_forged_narrow_scope_is_refused():
    root, P = _tree()
    narrow = {"patterns": ["protocol.md"], "exclude": []}
    sha, _ = freeze.propose(P["proposed.json"], root, narrow, COMP, "test")               # self-consistent, approved
    freeze.approve(P["proposed.json"], P["freeze.json"], P["approval.json"], sha, "x", root, narrow, COMP)
    p = freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, COMP)            # study declares SCOPE
    assert any("scope differs" in x for x in p)


def test_edited_freeze_or_wrong_approval():
    root, P, _ = _approved()
    with open(P["freeze.json"]) as f:
        doc = json.load(f)
    doc["files"]["src/pkg/a.py"] = "0" * 64
    with open(P["freeze.json"], "w") as f:
        json.dump(doc, f)
    p = freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, COMP)
    assert any("not the approved file" in x for x in p) and any("content_sha256" in x for x in p)


def test_computational_identity():
    root, P, _ = _approved()
    other = json.loads(json.dumps(COMP))
    other["qpso"]["code"]["benchmark_library"]["binary"] = "b2"
    other["qpso"]["environment"]["numpy"] = "2.6"
    p = freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, other)
    assert any("qpso.code.benchmark_library.binary" in x and "qpso.environment.numpy" in x for x in p), p
    assert freeze.verify(P["freeze.json"], P["approval.json"], root, SCOPE, None) == []   # analysis elsewhere


def test_stale_proposal_cannot_be_approved():
    root, P = _tree()
    sha, _ = freeze.propose(P["proposed.json"], root, SCOPE, COMP, "test")
    with open(os.path.join(root, "protocol.md"), "a") as f:
        f.write("late change\n")
    assert _refused(lambda: freeze.approve(P["proposed.json"], P["freeze.json"], P["approval.json"], sha, "team",
                                           root, SCOPE, COMP))
    assert not os.path.exists(P["freeze.json"]) and not os.path.exists(P["approval.json"])


def _store(path, n, start=0):
    s = RunStore(path)
    for i in range(start, start + n):
        s.put(f"k{i:04d}", "{}", encode_result({"v": i * 0.1}), "{}")
    return s


def test_snapshot_restore():
    d = tempfile.mkdtemp()
    s = _store(os.path.join(d, "work.sqlite"), 50)
    snap, sha = s.snapshot(os.path.join(d, "snaps"), label="t")
    full = s.scientific_digest()
    s.close()
    info = snapshots.verify(snap)
    assert info["runs"] == 50 and info["digest"] == full[0] and info["sha256"] == sha
    # restore into a missing store, and over an older store (subset of the snapshot)
    r = snapshots.restore(snap, os.path.join(d, "new", "step.sqlite"))
    assert r["runs"] == 50 and r["digest"] == full[0] and r["previous_store_saved_as"] is None
    older = os.path.join(d, "older.sqlite")
    _store(older, 20).close()
    r = snapshots.restore(snap, older)
    assert r["digest"] == full[0] and os.path.exists(r["previous_store_saved_as"])
    # a working store with runs that the snapshot lacks is protected
    ahead = os.path.join(d, "ahead.sqlite")
    _store(ahead, 60).close()
    assert _refused(lambda: snapshots.restore(snap, ahead))
    assert RunStore(ahead).count() == 60
    r = snapshots.restore(snap, ahead, force=True)
    assert r["runs"] == 50 and RunStore(r["previous_store_saved_as"]).count() == 60
    # corruption is detected
    bad = os.path.join(d, "bad.sqlite")
    shutil.copy(snap, bad)
    shutil.copy(snap + ".sha256", bad + ".sha256")
    with open(bad, "r+b") as f:
        f.seek(5000)
        f.write(b"\xff\xff")
    assert _refused(lambda: snapshots.verify(bad))
    os.remove(bad + ".sha256")
    assert _refused(lambda: snapshots.verify(bad))


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS ", name)
            except AssertionError as e:
                failed += 1
                print("FAIL ", name, "->", e)
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)
